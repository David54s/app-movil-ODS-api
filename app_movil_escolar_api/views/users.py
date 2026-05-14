from rest_framework import generics, status
from rest_framework.response import Response

from app_movil_escolar_api.serializers import (
    UsuarioRegistroSerializer,
    UsuarioPerfilSerializer,
)


class RegistroView(generics.CreateAPIView):
    """
    POST /registro/
    Registra un nuevo usuario con:
      - nombre_completo
      - correo_electronico
      - contrasena
      - terminos_condiciones (debe ser true)
    """

    serializer_class = UsuarioRegistroSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data)

        if serializer.is_valid():
            usuario = serializer.save()
            perfil  = UsuarioPerfilSerializer(usuario).data
            return Response(
                {"message": "Usuario registrado correctamente.", "usuario": perfil},
                status=status.HTTP_201_CREATED,
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)