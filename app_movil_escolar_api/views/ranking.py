"""
views/ranking.py
────────────────
Endpoint: GET /ranking/

Devuelve los usuarios ordenados por cantidad de fotografías subidas (aportes).
Usado por la sección de ranking en la Home.

Acceso: público (no requiere autenticación).
"""

from rest_framework.generics import ListAPIView
from rest_framework.permissions import AllowAny
from django.db.models import Count, Max

from ..models import Usuario
from ..serializers import RankingColaboradorSerializer


class RankingColaboradoresView(ListAPIView):
    """
    GET /ranking/?limit=10

    Respuesta (lista):
    [
      {
        "id": 1,
        "nombre_completo": "Sofía Ramírez",
        "municipio_principal": "Tehuacán",   <- requiere campo en Usuario (ver nota en serializers.py)
        "total_aportes": 342,
        "iniciales": "SR"
      },
      ...
    ]

    Query params opcionales:
      ?limit=N  →  limita el número de resultados (default: 10, máx: 50)
    """

    serializer_class   = RankingColaboradorSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        # Obtener el parámetro limit con validación
        try:
            limit = min(int(self.request.query_params.get('limit', 10)), 50)
        except (ValueError, TypeError):
            limit = 10

        return (
            Usuario.objects
            # Anota cada usuario con el total de fotografías que ha subido
            .annotate(total_aportes=Count('fotografias'))
            # Solo usuarios con al menos un aporte
            .filter(total_aportes__gt=0)
            # Ordena de mayor a menor
            .order_by('-total_aportes')
            [:limit]
        )


# ────────────────────────────────────────────────────────────────
# OPCIÓN B: municipio calculado dinámicamente (sin campo en Usuario)
#
# Si prefieres no agregar `municipio` al modelo Usuario, sustituye
# el get_queryset de arriba por este:
#
#   from django.db.models import Count, Max
#   from django.db.models.functions import Substr
#
#   def get_queryset(self):
#       from django.db.models import Subquery, OuterRef
#
#       # Subquery: municipio de la foto más reciente del usuario
#       municipio_reciente = (
#           Fotografia.objects
#           .filter(usuario=OuterRef('pk'))
#           .exclude(municipio='')
#           .order_by('-fecha_envio')
#           .values('municipio')[:1]
#       )
#
#       limit = min(int(self.request.query_params.get('limit', 10)), 50)
#
#       return (
#           Usuario.objects
#           .annotate(
#               total_aportes=Count('fotografias'),
#               municipio_principal=Subquery(municipio_reciente),
#           )
#           .filter(total_aportes__gt=0)
#           .order_by('-total_aportes')
#           [:limit]
#       )
#
# Y en serializers.py cambia 'municipio_principal' a un
# SerializerMethodField que lea obj.municipio_principal directamente.
# ────────────────────────────────────────────────────────────────