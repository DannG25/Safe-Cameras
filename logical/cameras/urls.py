"""
cameras/urls.py
═════════════════
Rutas de la aplicación cameras.
"""

from django.urls import path
from . import views

app_name = "cameras"

urlpatterns = [
    # Streaming
    path("<int:pk>/stream/", views.CameraStreamView.as_view(), name="stream"),
    path("<int:pk>/snapshot/", views.CameraSnapshotView.as_view(), name="snapshot"),
    # Estado
    path("<int:pk>/status/", views.CameraStatusView.as_view(), name="status"),
    path("pool/status/", views.CameraPoolStatusView.as_view(), name="pool-status"),
    # Control
    path("<int:pk>/connect/", views.CameraConnectView.as_view(), name="connect"),
    path("<int:pk>/disconnect/", views.CameraDisconnectView.as_view(), name="disconnect"),
    path("<int:pk>/shot/", views.CameraShotView.as_view(), name="shot"),
    path("<int:pk>/record/", views.CameraRecordView.as_view(), name="record"),
]
