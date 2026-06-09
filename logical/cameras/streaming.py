from __future__ import annotations

import threading
import time
import logging
from queue import Queue, Empty
from typing import Optional

import cv2
import requests

from django.http import StreamingHttpResponse, JsonResponse, Http404
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin

from .models import Camera, CameraConfiguration

logger = logging.getLogger(__name__)

# ──────────────────────────────────────────────────────────────────────────────
# Helpers de URL — leen directamente del modelo
# ──────────────────────────────────────────────────────────────────────────────

def _get_config(camera: Camera) -> Optional[CameraConfiguration]:
    """
    Devuelve el CameraConfiguration asociado al CameraModel de la cámara.
    camera_model tiene OneToOne → configuration (related_name="configuration").
    """
    return getattr(camera.camera_model, "configuration", None)


def _build_stream_url(camera: Camera) -> tuple[str, str]:
    """
    Construye la URL de conexión y retorna (url, protocol_group).

    protocol_group:
      'rtsp'     → OpenCV
      'mjpeg'    → requests streaming HTTP/S
      'snapshot' → requests single-shot polling

    Usa CameraConfiguration.get_rtsp_url() cuando el protocolo es RTSP/ONVIF.
    Para HTTP/HTTPS arma la URL con http_port.
    """
    config   = _get_config(camera)
    protocol = (config.protocol if config else "rtsp").lower()

    # ── RTSP / ONVIF ──────────────────────────────────────────────────────
    if protocol in ("rtsp", "onvif"):
        if config:
            # Usa el método del modelo: rellena rtsp_main_stream con los datos
            # reales de la cámara instancia (ip, user, pass, puerto)
            url = config.get_rtsp_url(
                ip=camera.ip_address,
                user=camera.username or config.default_username,
                password=camera.password or config.default_password,
                port=config.rtsp_port,
            )
        else:
            # Fallback si el CameraModel no tiene configuración
            url = (
                f"rtsp://{camera.username}:{camera.password}"
                f"@{camera.ip_address}:554/Streaming/Channels/101"
            )
        return url, "rtsp"

    # ── HTTP / HTTPS → MJPEG ──────────────────────────────────────────────
    if protocol in ("http", "https"):
        port = config.http_port if config else 80
        url  = f"{protocol}://{camera.ip_address}:{port}/videostream.cgi"
        return url, "mjpeg"

    # ── RTMP u otro → snapshot estático como fallback ─────────────────────
    port = (config.http_port if config else 80)
    url  = f"http://{camera.ip_address}:{port}/snapshot.cgi"
    return url, "snapshot"


def _get_auth(camera: Camera) -> tuple[str, str]:
    """Tupla (usuario, contraseña) para requests."""
    config = _get_config(camera)
    user   = camera.username or (config.default_username if config else "admin")
    pwd    = camera.password or (config.default_password if config else "admin12345")
    return (user, pwd)


# ──────────────────────────────────────────────────────────────────────────────
# CameraConnection — hilo de captura dedicado por cámara
# ──────────────────────────────────────────────────────────────────────────────

class CameraConnection:
    """
    Mantiene una conexión activa con una cámara en un hilo daemon.

        conn = CameraConnection(camera)
        conn.start()
        jpeg: bytes | None = conn.get_frame()
        conn.stop()
    """

    def __init__(self, camera: Camera, buffer_size: int = 2):
        self.camera              = camera
        self._config             = _get_config(camera)
        self._buf: Queue[bytes]  = Queue(maxsize=buffer_size)
        self._stop               = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._last_frame: Optional[bytes]        = None
        self._connected          = False
        self._error              = ""

    # ── API pública ─────────────────────────────────────────────────────────

    def start(self):
        if self._thread and self._thread.is_alive():
            return
        self._stop.clear()
        self._thread = threading.Thread(
            target=self._run,
            daemon=True,
            name=f"cam-{self.camera.pk}",
        )
        self._thread.start()
        logger.info("Hilo de streaming iniciado → %s", self._thread.name)

    def stop(self):
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=6)
        self._connected = False

    def get_frame(self) -> Optional[bytes]:
        """Retorna el frame JPEG más reciente en bytes, o None."""
        try:
            frame = self._buf.get_nowait()
            self._last_frame = frame
            return frame
        except Empty:
            return self._last_frame

    @property
    def is_connected(self) -> bool:
        return self._connected

    @property
    def error(self) -> str:
        return self._error

    # ── Dispatcher ──────────────────────────────────────────────────────────

    def _run(self):
        url, group = _build_stream_url(self.camera)
        logger.info(
            "cam pk=%s | protocol_group=%s | url=%s",
            self.camera.pk, group, url,
        )
        if group == "rtsp":
            self._loop_rtsp(url)
        elif group == "mjpeg":
            self._loop_mjpeg(url)
        else:
            self._loop_snapshot(url)

    # ── RTSP vía OpenCV ──────────────────────────────────────────────────────

    def _loop_rtsp(self, url: str):
        retries = 0
        while not self._stop.is_set():
            cap = cv2.VideoCapture(url, cv2.CAP_FFMPEG)
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 2)

            if not cap.isOpened():
                self._connected = False
                self._error     = f"RTSP no disponible: {url}"
                logger.warning(self._error)
                retries += 1
                self._stop.wait(min(2 ** retries, 30))
                continue

            self._connected = True
            self._error     = ""
            retries         = 0
            logger.info("RTSP conectado → cam pk=%s", self.camera.pk)

            while not self._stop.is_set():
                ok, frame = cap.read()
                if not ok:
                    self._connected = False
                    self._error     = "RTSP interrumpido"
                    logger.warning("RTSP interrumpido cam pk=%s", self.camera.pk)
                    break

                ok_enc, buf = cv2.imencode(
                    ".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 80]
                )
                if ok_enc:
                    self._push(buf.tobytes())

            cap.release()

    # ── MJPEG HTTP / HTTPS ───────────────────────────────────────────────────

    def _loop_mjpeg(self, url: str):
        auth    = _get_auth(self.camera)
        retries = 0
        while not self._stop.is_set():
            try:
                r = requests.get(
                    url, auth=auth, stream=True, timeout=12,
                    headers={"Connection": "keep-alive"},
                    verify=False,   # cámaras IP usan certificados auto-firmados
                )
                r.raise_for_status()
                self._connected = True
                self._error     = ""
                retries         = 0
                logger.info("MJPEG conectado → cam pk=%s", self.camera.pk)

                raw = b""
                for chunk in r.iter_content(chunk_size=4096):
                    if self._stop.is_set():
                        break
                    raw += chunk
                    # Detectar marcadores JPEG SOI=FFD8  EOI=FFD9
                    s = raw.find(b"\xff\xd8")
                    e = raw.find(b"\xff\xd9")
                    if s != -1 and e != -1 and e > s:
                        self._push(raw[s: e + 2])
                        raw = raw[e + 2:]

            except Exception as exc:
                self._connected = False
                self._error     = str(exc)
                retries        += 1
                wait            = min(2 ** retries, 30)
                logger.warning("MJPEG error cam pk=%s → %s | retry en %ds",
                               self.camera.pk, exc, wait)
                self._stop.wait(wait)

    # ── Snapshot polling ─────────────────────────────────────────────────────

    def _loop_snapshot(self, url: str):
        auth     = _get_auth(self.camera)
        retries  = 0
        interval = 2.0
        while not self._stop.is_set():
            try:
                r = requests.get(url, auth=auth, timeout=8, verify=False)
                r.raise_for_status()
                self._connected = True
                self._error     = ""
                retries         = 0
                self._push(r.content)
            except Exception as exc:
                self._connected = False
                self._error     = str(exc)
                retries        += 1
                self._stop.wait(min(2 ** retries, 30))
                continue

            self._stop.wait(interval)

    # ── Helpers ──────────────────────────────────────────────────────────────

    def _push(self, jpeg: bytes):
        if self._buf.full():
            try:
                self._buf.get_nowait()
            except Empty:
                pass
        self._buf.put(jpeg)


# ──────────────────────────────────────────────────────────────────────────────
# ConnectionPool — singleton: una conexión por cámara, compartida entre clientes
# ──────────────────────────────────────────────────────────────────────────────

class _ConnectionPool:
    def __init__(self):
        self._pool: dict[int, CameraConnection] = {}
        self._lock = threading.Lock()

    def get(self, camera: Camera) -> CameraConnection:
        with self._lock:
            conn = self._pool.get(camera.pk)
            if conn is None or not (conn._thread and conn._thread.is_alive()):
                if conn:
                    conn.stop()
                conn = CameraConnection(camera)
                conn.start()
                self._pool[camera.pk] = conn
            return conn

    def release(self, camera_pk: int):
        with self._lock:
            conn = self._pool.pop(camera_pk, None)
        if conn:
            conn.stop()

    def status_all(self) -> dict:
        with self._lock:
            snapshot = dict(self._pool)
        return {
            pk: {
                "name":      c.camera.name,
                "ip":        c.camera.ip_address,
                "location":  c.camera.location,
                "protocol":  c._config.protocol if c._config else "rtsp",
                "connected": c.is_connected,
                "error":     c.error,
            }
            for pk, c in snapshot.items()
        }


pool = _ConnectionPool()


# ──────────────────────────────────────────────────────────────────────────────
# Generador MJPEG multipart
# ──────────────────────────────────────────────────────────────────────────────

_BOUNDARY    = b"--frame"
_NO_SIGNAL_CACHE: Optional[bytes] = None


def _no_signal_jpeg() -> bytes:
    global _NO_SIGNAL_CACHE
    if _NO_SIGNAL_CACHE is None:
        import numpy as np
        img = np.zeros((360, 640, 3), dtype="uint8")
        img[:] = (18, 22, 26)
        cv2.putText(img, "Sin señal",         (190, 165),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.6, (160, 160, 160), 2)
        cv2.putText(img, "Verificando conexion...", (165, 215),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (90, 90, 90), 1)
        _, buf = cv2.imencode(".jpg", img)
        _NO_SIGNAL_CACHE = buf.tobytes()
    return _NO_SIGNAL_CACHE


def _mjpeg_generator(conn: CameraConnection):
    """
    Genera un multipart/x-mixed-replace consumible por <img src="...">.
    Emite _no_signal_jpeg() cuando no hay frames disponibles tras 1.5 s.
    """
    empty = 0
    while True:
        frame = conn.get_frame()
        if frame is None:
            empty += 1
            if empty > 30:
                frame = _no_signal_jpeg()
            else:
                time.sleep(0.05)
                continue
        else:
            empty = 0

        yield (
            _BOUNDARY + b"\r\n"
            b"Content-Type: image/jpeg\r\n"
            b"Content-Length: " + str(len(frame)).encode() + b"\r\n\r\n" +
            frame + b"\r\n"
        )
        time.sleep(0.033)   # tope ~30 fps


# ──────────────────────────────────────────────────────────────────────────────
# Django Views
# ──────────────────────────────────────────────────────────────────────────────

def _fetch_camera(pk: int, require_active: bool = True) -> Camera:
    """Carga Camera con los related necesarios en una sola query."""
    qs = Camera.objects.select_related(
        "camera_model__configuration",
        "camera_model__brand",
    )
    filters = {"pk": pk}
    if require_active:
        filters["status"] = True
    try:
        return qs.get(**filters)
    except Camera.DoesNotExist:
        raise Http404("Cámara no encontrada o inactiva.")


class CameraStreamView(LoginRequiredMixin, View):
    """
    GET /cameras/<pk>/stream/
    Stream MJPEG continuo — úsalo directamente en:
        <img src="{% url 'cameras:stream' camera.pk %}">
    """

    def get(self, request, pk: int):
        camera = _fetch_camera(pk)
        conn   = pool.get(camera)
        resp   = StreamingHttpResponse(
            _mjpeg_generator(conn),
            content_type="multipart/x-mixed-replace; boundary=frame",
        )
        resp["Cache-Control"] = "no-cache, no-store, must-revalidate"
        resp["Pragma"]        = "no-cache"
        resp["Expires"]       = "0"
        return resp


class CameraSnapshotView(LoginRequiredMixin, View):
    """
    GET /cameras/<pk>/snapshot/
    Un único JPEG (miniatura / preview).
    """

    def get(self, request, pk: int):
        camera = _fetch_camera(pk)
        conn   = pool.get(camera)
        frame  = conn.get_frame() or _no_signal_jpeg()
        return StreamingHttpResponse(iter([frame]), content_type="image/jpeg")


class CameraStatusView(LoginRequiredMixin, View):
    """
    GET /cameras/<pk>/status/
    JSON con estado de la conexión.

    Respuesta:
    {
        "camera_id":  1,
        "name":       "Entrada principal",
        "ip":         "192.168.1.64",
        "location":   "Recepción",
        "protocol":   "rtsp",
        "stream_url": "rtsp://admin:***@192.168.1.64:554/...",
        "connected":  true,
        "error":      ""
    }
    """

    def get(self, request, pk: int):
        camera = _fetch_camera(pk, require_active=False)
        conn   = pool.get(camera)
        config = _get_config(camera)
        url, _ = _build_stream_url(camera)

        # Ocultar password en la respuesta
        safe_url = url.replace(camera.password or "", "***") if camera.password else url

        return JsonResponse({
            "camera_id":  pk,
            "name":       camera.name,
            "ip":         camera.ip_address,
            "location":   camera.location,
            "zone":       camera.zone,
            "brand":      camera.camera_model.brand.name,
            "model":      camera.camera_model.name,
            "protocol":   config.protocol if config else "rtsp",
            "stream_url": safe_url,
            "connected":  conn.is_connected,
            "error":      conn.error,
        })


class CameraPoolStatusView(LoginRequiredMixin, View):
    """
    GET /cameras/pool/status/
    Estado global del pool (solo staff).
    """

    def get(self, request):
        if not request.user.is_staff:
            return JsonResponse({"error": "Forbidden"}, status=403)
        return JsonResponse({"pool": pool.status_all()}, json_dumps_params={"indent": 2})


# ──────────────────────────────────────────────────────────────────────────────
# Views de control de cámara — conectan con la capa de servicios
# ──────────────────────────────────────────────────────────────────────────────

class CameraConnectView(LoginRequiredMixin, View):
    """
    POST /cameras/<pk>/connect/
    Activa la conexión de streaming con la cámara.
    """

    def post(self, request, pk):
        from .services import connect_camera
        try:
            result = connect_camera(pk)
            return JsonResponse(result)
        except Camera.DoesNotExist:
            return JsonResponse({"error": "Cámara no encontrada"}, status=404)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)


class CameraDisconnectView(LoginRequiredMixin, View):
    """
    POST /cameras/<pk>/disconnect/
    Desconecta la cámara y libera sus recursos.
    """

    def post(self, request, pk):
        from .services import disconnect_camera
        result = disconnect_camera(pk)
        return JsonResponse(result)


class CameraShotView(LoginRequiredMixin, View):
    """
    GET /cameras/<pk>/shot/
    Captura un frame JPEG instantáneo de la cámara.
    """

    def get(self, request, pk):
        from .services import shot_image_camera
        try:
            frame = shot_image_camera(pk)
            return StreamingHttpResponse(iter([frame]), content_type="image/jpeg")
        except Camera.DoesNotExist:
            raise Http404("Cámara no encontrada")


class CameraRecordView(LoginRequiredMixin, View):
    """
    POST /cameras/<pk>/record/
    Graba video desde la cámara.

    Body JSON (opcional):
        { "duration": 10 }
    """

    def post(self, request, pk):
        from .services import record_camera_video
        import json
        try:
            body = json.loads(request.body) if request.body else {}
            duration = body.get("duration", 10)
            result = record_camera_video(pk, duration=duration)
            return JsonResponse(result)
        except Camera.DoesNotExist:
            return JsonResponse({"error": "Cámara no encontrada"}, status=404)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)