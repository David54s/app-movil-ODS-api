from django.contrib import admin
from app_movil_escolar_api.models import Usuario


@admin.register(Usuario)
class UsuarioAdmin(admin.ModelAdmin):
    list_display  = ("id", "nombre_completo", "correo_electronico",
                     "terminos_condiciones", "fecha_registro")
    search_fields = ("nombre_completo", "correo_electronico")
    readonly_fields = ("contrasena", "fecha_registro")