"""
views/fotos_mapa.py
────────────────────
Endpoint: GET /fotos/mapa/

Devuelve 5 fotografías elegidas al azar de la base de datos.
El frontend las coloca en posiciones fijas simuladas dentro del mapa de Puebla.

Acceso: público (no requiere autenticación).
"""

from rest_framework.generics import ListAPIView
from rest_framework.permissions import AllowAny

from ..models import Fotografia
from ..serializers import FotografiaMapaSerializer


class FotografiasMapaView(ListAPIView):
    """
    GET /fotos/mapa/

    Respuesta:
    [
      {
        "id": 12,
        "imagen_url": "http://localhost:8000/media/fotos/3/foto.jpg",
        "lugar": "Atlixco",
        "usuario_nombre": "Laura Torres",
        "fecha_envio": "10 Abr 2024"
      },
      ... (5 registros en total)
    ]

    Usa order_by('?') para selección aleatoria en cada petición.
    En MySQL esto es eficiente para tablas pequeñas/medianas.
    Si la tabla crece mucho (>50k filas), considera una estrategia
    aleatoria más eficiente con RAND() + subquery.
    """

    serializer_class   = FotografiaMapaSerializer
    permission_classes = [AllowAny]
    pagination_class   = None          # sin paginación, siempre devuelve lista plana

    def get_queryset(self):
        return (
            Fotografia.objects
            .select_related('usuario')  # evita N+1 al acceder a usuario.nombre_completo
            .order_by('?')              # aleatorio
            [:5]
        )