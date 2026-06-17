from __future__ import annotations

from typing import Optional

import cv2
import numpy as np

from ..models import Camera, CameraConfiguration


def get_config(camera: Camera) -> Optional[CameraConfiguration]:
    """
    Devuelve el CameraConfiguration asociado al CameraModel de la camara.
    camera_model tiene OneToOne -> configuration (related_name="configuration").
    """
    return getattr(camera.camera_model, "configuration", None)


def build_stream_url(camera: Camera) -> tuple[str, str]:
    """
    Construye la URL de streaming segun la configuracion de la camara.

    Retorna una tupla (url, protocol_group), donde protocol_group es uno de:
    "rtsp", "mjpeg", "snapshot".
    """
    config = get_config(camera)
    protocol = (config.protocol if config else "rtsp").lower()

    if protocol in ("rtsp", "onvif"):
        if config:
            url = config.get_rtsp_url(
                ip=camera.ip_address,
                user=camera.username or config.default_username,
                password=camera.password or config.default_password,
                port=config.rtsp_port,
            )
        else:
            url = (
                f"rtsp://{camera.username}:{camera.password}"
                f"@{camera.ip_address}:554/Streaming/Channels/101"
            )
        return url, "rtsp"

    if protocol in ("http", "https"):
        port = config.http_port if config else 80
        url = f"{protocol}://{camera.ip_address}:{port}/videostream.cgi"
        return url, "mjpeg"

    port = config.http_port if config else 80
    url = f"http://{camera.ip_address}:{port}/snapshot.cgi"
    return url, "snapshot"


def get_auth(camera: Camera) -> tuple[str, str]:
    """Tupla (usuario, contrasena) para requests."""
    config = get_config(camera)
    user = camera.username or (config.default_username if config else "admin")
    pwd = camera.password or (config.default_password if config else "admin12345")
    return user, pwd


_NO_SIGNAL_CACHE: Optional[bytes] = None


def no_signal_jpeg() -> bytes:
    """Genera y cachea una imagen JPEG de respaldo cuando no hay senal."""
    global _NO_SIGNAL_CACHE
    if _NO_SIGNAL_CACHE is None:
        img = np.zeros((360, 640, 3), dtype="uint8")
        img[:] = (18, 22, 26)
        cv2.putText(
            img,
            "Sin senal",
            (190, 165),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.6,
            (160, 160, 160),
            2,
        )
        cv2.putText(
            img,
            "Verificando conexion...",
            (165, 215),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (90, 90, 90),
            1,
        )
        _, buf = cv2.imencode(".jpg", img)
        _NO_SIGNAL_CACHE = buf.tobytes()
    return _NO_SIGNAL_CACHE
