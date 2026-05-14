import secrets
from django.contrib.auth.hashers import check_password
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from app_movil_escolar_api.models import Usuario
from app_movil_escolar_api.serializers import UsuarioPerfilSerializer


# Almacén en memoria de sesiones activas: { token: usuario_id }
# Para producción real se recomienda guardar el token en base de datos.
_sesiones_activas: dict[str, int] = {}


class LoginView(APIView):
    """
    POST /login/
    Body: { "correo_electronico": "...", "contrasena": "..." }
    Devuelve: datos del usuario + token de sesión
    """

    def post(self, request, *args, **kwargs):
        correo    = request.data.get("correo_electronico", "").strip()
        contrasena = request.data.get("contrasena", "")

        if not correo or not contrasena:
            return Response(
                {"detail": "Correo y contraseña son requeridos."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            usuario = Usuario.objects.get(correo_electronico=correo)
        except Usuario.DoesNotExist:
            return Response(
                {"detail": "Credenciales inválidas."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        if not check_password(contrasena, usuario.contrasena):
            return Response(
                {"detail": "Credenciales inválidas."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        # Generar token seguro
        token = secrets.token_hex(32)
        _sesiones_activas[token] = usuario.id

        perfil = UsuarioPerfilSerializer(usuario).data
        return Response(
            {"token": token, "usuario": perfil},
            status=status.HTTP_200_OK,
        )


class LogoutView(APIView):
    """
    POST /logout/
    Header: Authorization: Bearer <token>
    Invalida el token de sesión.
    """

    def post(self, request, *args, **kwargs):
        auth_header = request.headers.get("Authorization", "")

        if not auth_header.startswith("Bearer "):
            return Response(
                {"detail": "Token no proporcionado."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        token = auth_header.split(" ", 1)[1]

        if token in _sesiones_activas:
            del _sesiones_activas[token]
            return Response({"logout": True}, status=status.HTTP_200_OK)

        return Response(
            {"detail": "Token inválido o ya expirado."},
            status=status.HTTP_401_UNAUTHORIZED,
        )