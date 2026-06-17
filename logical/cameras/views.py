from django.http import StreamingHttpResponse, JsonResponse, Http404
from django.shortcuts import render
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q, Count
from django.views import View

from .models import Brands, CameraModel, CameraConfiguration, Camera
from .streaming import _mjpeg_generator, pool
from .utils import build_stream_url, get_config, no_signal_jpeg

# def dashboard(request):
#     context = {
#         'total_cameras': Camera.objects.count(),
#         'active_cameras': Camera.objects.filter(status='active').count(),
#         'offline_cameras': Camera.objects.filter(status='offline').count(),
#         'fault_cameras': Camera.objects.filter(status='fault').count(),
#         'maintenance_cameras': Camera.objects.filter(status='maintenance').count(),
#         'total_brands': Brands.objects.filter(is_active=True).count(),
#         'total_models': CameraModel.objects.filter(is_active=True).count(),
#         'brands': Brands.objects.annotate(cam_count=Count('models__cameras')).filter(is_active=True)[:6],
#         'recent_cameras': Camera.objects.select_related('camera_model__brand').order_by('-created_at')[:5],
#     }
#     return render(request, 'cameras/dashboard.html', context)
# Create your views here.


def camera_monitor(request):
    cameras = Camera.objects.filter(status=True).select_related("camera_model__brand")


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
        raise Http404("Camara no encontrada o inactiva.")


class CameraStreamView(LoginRequiredMixin, View):
    """GET /cameras/<pk>/stream/
    Streaming MJPEG continuo."""

    def get(self, request, pk: int):
        camera = _fetch_camera(pk)
        conn = pool.get(camera)
        resp = StreamingHttpResponse(
            _mjpeg_generator(conn),
            content_type="multipart/x-mixed-replace; boundary=frame",
        )
        resp["Cache-Control"] = "no-cache, no-store, must-revalidate"
        resp["Pragma"] = "no-cache"
        resp["Expires"] = "0"
        return resp


class CameraSnapshotView(LoginRequiredMixin, View):
    """
    GET /cameras/<pk>/snapshot/
    Un unico JPEG (miniatura / preview).
    """

    def get(self, request, pk: int):
        camera = _fetch_camera(pk)
        conn = pool.get(camera)
        frame = conn.get_frame() or no_signal_jpeg()
        return StreamingHttpResponse(iter([frame]), content_type="image/jpeg")


class CameraStatusView(LoginRequiredMixin, View):
    """
    GET /cameras/<pk>/status/
    JSON con estado de la conexion.
    """

    def get(self, request, pk: int):
        camera = _fetch_camera(pk, require_active=False)
        conn = pool.get(camera)
        config = get_config(camera)
        url, _ = build_stream_url(camera)

        safe_url = url.replace(camera.password or "", "***") if camera.password else url

        return JsonResponse({
            "camera_id": pk,
            "name": camera.name,
            "ip": camera.ip_address,
            "location": camera.location,
            "zone": camera.zone,
            "brand": camera.camera_model.brand.name,
            "model": camera.camera_model.name,
            "protocol": config.protocol if config else "rtsp",
            "stream_url": safe_url,
            "connected": conn.is_connected,
            "error": conn.error,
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


class CameraConnectView(LoginRequiredMixin, View):
    """
    POST /cameras/<pk>/connect/
    Activa la conexion de streaming con la camara.
    """

    def post(self, request, pk):
        from .services import connect_camera
        try:
            result = connect_camera(pk)
            return JsonResponse(result)
        except Camera.DoesNotExist:
            return JsonResponse({"error": "Camara no encontrada"}, status=404)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)


class CameraDisconnectView(LoginRequiredMixin, View):
    """
    POST /cameras/<pk>/disconnect/
    Desconecta la camara y libera sus recursos.
    """

    def post(self, request, pk):
        from .services import disconnect_camera
        result = disconnect_camera(pk)
        return JsonResponse(result)


class CameraShotView(LoginRequiredMixin, View):
    """
    GET /cameras/<pk>/shot/
    Captura un frame JPEG instantaneo de la camara.
    """

    def get(self, request, pk):
        from .services import shot_image_camera
        try:
            frame = shot_image_camera(pk)
            return StreamingHttpResponse(iter([frame]), content_type="image/jpeg")
        except Camera.DoesNotExist:
            raise Http404("Camara no encontrada")


class CameraRecordView(LoginRequiredMixin, View):
    """
    POST /cameras/<pk>/record/
    Graba video desde la camara.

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
            return JsonResponse({"error": "Camara no encontrada"}, status=404)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
