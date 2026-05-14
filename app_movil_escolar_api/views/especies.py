"""
views/especies.py
─────────────────
Endpoint: GET /especies-mapa/

Devuelve la lista de fotografías con coordenadas y datos de especie
para renderizar los marcadores en el mapa SVG del estado de Puebla.

Acceso: público (no requiere autenticación).
Solo se devuelven fotografías que tengan latitud y longitud registradas.
"""

from rest_framework.generics import ListAPIView
from rest_framework.permissions import AllowAny

from ..models import Fotografia
from ..serializers import EspecieMapaSerializer


class EspeciesMapaListView(ListAPIView):
    """
    GET /especies-mapa/

    Respuesta (lista):
    [
      {
        "id": 1,
        "nombre_especie": "Ajolote Poblano",
        "imagen_url": "http://localhost:8000/media/fotos/3/ajolote.jpg",
        "latitud": "18.460700",
        "longitud": "-97.392300",
        "municipio": "Tehuacán",
        "descripcion": "Hallado en manantial semiárido.",
        "descubridor": "Sofía Ramírez",
        "fecha": "15 Mar 2024"
      },
      ...
    ]
    """

    serializer_class   = EspecieMapaSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        """
        Solo fotografías con coordenadas completas.
        Hace select_related para evitar N+1 queries sobre `usuario`.
        """
        return (
            Fotografia.objects
            .select_related('usuario')
            .exclude(latitud__isnull=True)
            .exclude(longitud__isnull=True)
            .order_by('-fecha_envio')
        )