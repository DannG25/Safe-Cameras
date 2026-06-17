from __future__ import annotations

import threading
import time
import logging
from queue import Queue, Empty
from typing import Optional

import cv2
import requests

from .models import Camera
from .utils import build_stream_url, get_auth, get_config, no_signal_jpeg

logger = logging.getLogger(__name__)

# ──────────────────────────────────────────────────────────────────────────────
# Helpers de URL — leen directamente del modelo
# ──────────────────────────────────────────────────────────────────────────────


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
        self._config             = get_config(camera)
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
        url, group = build_stream_url(self.camera)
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
        """Para cámaras que ofrecen MJPEG directo, se consume el stream HTTP."""
        auth    = get_auth(self.camera)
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
        """Para cámaras sin streaming, se hace polling cada 2s."""
        auth     = get_auth(self.camera)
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

def _mjpeg_generator(conn: CameraConnection):
    """
    Genera un multipart/x-mixed-replace consumible por <img src="...">.
    Emite no_signal_jpeg() cuando no hay frames disponibles tras 1.5 s.
    """
    empty = 0
    while True:
        frame = conn.get_frame()
        if frame is None:
            empty += 1
            if empty > 30:
                frame = no_signal_jpeg()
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

