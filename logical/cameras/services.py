"""
cameras/services.py
════════════════════
Capa de lógica de negocio para cámaras.
Reutiliza los modelos de datos y el pool de conexiones de streaming.
"""

from __future__ import annotations

import os
import time
import logging
from datetime import datetime
from typing import Optional

import cv2
import numpy as np

from django.conf import settings
from .streaming import pool, _no_signal_jpeg
from .models import Camera

logger = logging.getLogger(__name__)


def connect_camera(camera_id: int) -> dict:
    """Activa la conexión de streaming con una cámara."""

    camera = Camera.objects.select_related("camera_model__configuration", "camera_model__brand").get(pk=camera_id, status=True)

    conn = pool.get(camera)
    return {
        "camera_id": camera.pk,
        "name": camera.name,
        "ip": camera.ip_address,
        "location": camera.location,
        "connected": conn.is_connected,
        "error": conn.error,
    }


def disconnect_camera(camera_id: int) -> dict:
    """Desconecta una cámara y libera sus recursos del pool.

    Args:
        camera_id: PK del modelo Camera.

    Returns:
        Dict confirmando la desconexión.
    """
    pool.release(camera_id)
    return {"camera_id": camera_id, "connected": False}


def shot_image_camera(camera_id: int) -> bytes:
    """Captura un frame JPEG instantáneo de la cámara.

    Args:
        camera_id: PK del modelo Camera.

    Returns:
        Bytes de la imagen JPEG.
    """

    camera = Camera.objects.get(pk=camera_id, status=True)
    conn = pool.get(camera)

    frame = conn.get_frame()
    if frame is None:
        frame = _no_signal_jpeg()

    return frame


def record_camera_video(camera_id: int, duration: int = 10, output_path: Optional[str] = None,) -> dict:
    """Graba video desde la cámara por una duración determinada.

    Args:
        camera_id: PK del modelo Camera.
        duration: Segundos de grabación (default 10).
        output_path: Ruta completa de salida. Si es None se genera
                     automáticamente en MEDIA_ROOT/recordings/.

    Returns:
        Dict con ruta del archivo, cámara, duración real y frames grabados.

    Raises:
        Camera.DoesNotExist: Si la cámara no existe o está inactiva.
        RuntimeError: Si no se puede obtener el primer frame.
    """

    camera = Camera.objects.get(pk=camera_id, status=True)
    conn = pool.get(camera)

    if output_path is None:
        recordings_dir = os.path.join(settings.MEDIA_ROOT, "recordings")
        os.makedirs(recordings_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        output_path = os.path.join(recordings_dir, f"{camera.name}_{timestamp}.avi")

    # Esperar a que la conexión entregue el primer frame
    time.sleep(1)

    frame = conn.get_frame()
    if frame is None:
        raise RuntimeError(f"No se pudo obtener frame de la cámara {camera.name}")

    frame_arr = cv2.imdecode(np.frombuffer(frame, np.uint8), cv2.IMREAD_COLOR)
    h, w = frame_arr.shape[:2]

    fourcc = cv2.VideoWriter_fourcc(*"XVID")
    out = cv2.VideoWriter(output_path, fourcc, 20.0, (w, h))

    start = time.time()
    frame_count = 0
    while time.time() - start < duration:
        if not conn.is_connected:
            logger.warning("Conexión perdida durante grabación de cam %s", camera.name)
            break

        frame = conn.get_frame()
        if frame is not None:
            frame_arr = cv2.imdecode(np.frombuffer(frame, np.uint8), cv2.IMREAD_COLOR)
            out.write(frame_arr)
            frame_count += 1
        time.sleep(0.033)

    out.release()
    actual_duration = time.time() - start

    logger.info("Grabación completada: %s | %d frames en %.1f s",output_path, frame_count, actual_duration,)

    return {
        "file_path": output_path,
        "camera": camera.name,
        "duration": actual_duration,
        "frames": frame_count,
    }
