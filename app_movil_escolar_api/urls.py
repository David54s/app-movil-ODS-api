from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static

from app_movil_escolar_api.views.users      import RegistroView
from app_movil_escolar_api.views.auth       import LoginView, LogoutView
from app_movil_escolar_api.views.fotos      import FotografiaListCreateView, FotografiaDetailView
from app_movil_escolar_api.views.fotos_mapa import FotografiasMapaView      # ← nuevo
from app_movil_escolar_api.views.especies   import EspeciesMapaListView
from app_movil_escolar_api.views.ranking    import RankingColaboradoresView

urlpatterns = [
    # ── Admin ─────────────────────────────────────────────────────────────────
    path('django-admin/', admin.site.urls),

    # ── Usuarios ──────────────────────────────────────────────────────────────
    path('registro/', RegistroView.as_view()),

    # ── Autenticación ─────────────────────────────────────────────────────────
    path('login/',  LoginView.as_view()),
    path('logout/', LogoutView.as_view()),

    # ── Fotografías (subida y gestión) ────────────────────────────────────────
    path('fotos/',               FotografiaListCreateView.as_view()),  # GET / POST
    path('fotos/<int:foto_id>/', FotografiaDetailView.as_view()),      # GET / DELETE

    # ── 5 fotos aleatorias para el mapa (público) ─────────────────────────────
    # GET /fotos/mapa/
    # Devuelve 5 fotografías al azar para los marcadores del mapa de Puebla.
    path('fotos/mapa/', FotografiasMapaView.as_view()),

    # ── Mapa de Especies Descubiertas con coordenadas reales (público) ─────────
    path('especies-mapa/', EspeciesMapaListView.as_view()),

    # ── Ranking de Colaboradores (público) ────────────────────────────────────
    path('ranking/', RankingColaboradoresView.as_view()),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)