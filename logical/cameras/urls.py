"""
cameras/urls.py
═════════════════
Rutas de la aplicación cameras.
"""

from django.urls import path
from . import streaming

app_name = "cameras"

urlpatterns = [
    # Streaming
    path("<int:pk>/stream/", streaming.CameraStreamView.as_view(), name="stream"),
    path("<int:pk>/snapshot/", streaming.CameraSnapshotView.as_view(), name="snapshot"),
    # Estado
    path("<int:pk>/status/", streaming.CameraStatusView.as_view(), name="status"),
    path("pool/status/", streaming.CameraPoolStatusView.as_view(), name="pool-status"),
    # Control
    path("<int:pk>/connect/", streaming.CameraConnectView.as_view(), name="connect"),
    path("<int:pk>/disconnect/", streaming.CameraDisconnectView.as_view(), name="disconnect"),
    path("<int:pk>/shot/", streaming.CameraShotView.as_view(), name="shot"),
    path("<int:pk>/record/", streaming.CameraRecordView.as_view(), name="record"),
]
