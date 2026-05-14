from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.authentication import BaseAuthentication
from rest_framework.permissions import AllowAny

from app_movil_escolar_api.models import Usuario, Fotografia
from app_movil_escolar_api.serializers import FotografiaSerializer

# Importamos el almacén de sesiones activas desde auth
from app_movil_escolar_api.views.auth import _sesiones_activas


def _get_usuario_desde_token(request):
    """
    Valida el header 'Authorization: Bearer <token>'
    y devuelve el Usuario correspondiente, o None si es inválido.
    """
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        return None

    token = auth_header.split(" ", 1)[1]
    usuario_id = _sesiones_activas.get(token)
    if not usuario_id:
        return None

    try:
        return Usuario.objects.get(id=usuario_id)
    except Usuario.DoesNotExist:
        return None


class FotografiaListCreateView(APIView):
    """
    GET  /fotos/         → Lista todas las fotos del usuario autenticado.
    POST /fotos/         → Sube una nueva fotografía.

    Headers requeridos:
        Authorization: Bearer <token>

    Body (POST, multipart/form-data):
        imagen  — archivo de imagen
        lugar   — texto con la localización
    """

    # Desactivamos la autenticación global de DRF; la validación del
    # token se hace manualmente con _get_usuario_desde_token().
    authentication_classes = []
    permission_classes     = [AllowAny]
    parser_classes         = [MultiPartParser, FormParser]

    def get(self, request, *args, **kwargs):
        usuario = _get_usuario_desde_token(request)
        if not usuario:
            return Response(
                {"detail": "Autenticación requerida."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        fotos = Fotografia.objects.filter(usuario=usuario)
        serializer = FotografiaSerializer(fotos, many=True, context={"request": request})
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request, *args, **kwargs):
        usuario = _get_usuario_desde_token(request)
        if not usuario:
            return Response(
                {"detail": "Autenticación requerida."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        serializer = FotografiaSerializer(
            data=request.data,
            context={"request": request},
        )

        if serializer.is_valid():
            serializer.save(usuario=usuario)
            return Response(
                {"message": "Fotografía subida correctamente.", "fotografia": serializer.data},
                status=status.HTTP_201_CREATED,
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class FotografiaDetailView(APIView):
    """
    GET    /fotos/<id>/   → Detalle de una foto (solo si pertenece al usuario).
    DELETE /fotos/<id>/   → Elimina una foto (solo si pertenece al usuario).
    """

    authentication_classes = []
    permission_classes     = [AllowAny]

    def _get_foto(self, foto_id, usuario):
        try:
            return Fotografia.objects.get(id=foto_id, usuario=usuario)
        except Fotografia.DoesNotExist:
            return None

    def get(self, request, foto_id, *args, **kwargs):
        usuario = _get_usuario_desde_token(request)
        if not usuario:
            return Response(
                {"detail": "Autenticación requerida."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        foto = self._get_foto(foto_id, usuario)
        if not foto:
            return Response(
                {"detail": "Fotografía no encontrada."},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = FotografiaSerializer(foto, context={"request": request})
        return Response(serializer.data, status=status.HTTP_200_OK)

    def delete(self, request, foto_id, *args, **kwargs):
        usuario = _get_usuario_desde_token(request)
        if not usuario:
            return Response(
                {"detail": "Autenticación requerida."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        foto = self._get_foto(foto_id, usuario)
        if not foto:
            return Response(
                {"detail": "Fotografía no encontrada."},
                status=status.HTTP_404_NOT_FOUND,
            )

        foto.imagen.delete(save=False)  # borra el archivo físico
        foto.delete()
        return Response({"message": "Fotografía eliminada."}, status=status.HTTP_200_OK)