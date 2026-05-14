from django.db import models
from django.contrib.auth.hashers import make_password
from rest_framework.authentication import TokenAuthentication


class BearerTokenAuthentication(TokenAuthentication):
    """Permite usar 'Bearer <token>' en el header Authorization."""
    keyword = "Bearer"


class Usuario(models.Model):
    nombre_completo      = models.CharField(max_length=150)
    correo_electronico   = models.EmailField(unique=True)
    contrasena           = models.CharField(max_length=255)
    terminos_condiciones = models.BooleanField(default=False)
    fecha_registro       = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if self.contrasena and not self.contrasena.startswith("pbkdf2_"):
            self.contrasena = make_password(self.contrasena)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.nombre_completo} ({self.correo_electronico})"

    class Meta:
        verbose_name = "Usuario"
        verbose_name_plural = "Usuarios"


def ruta_fotografia(instance, filename):
    """Guarda las fotos en media/fotos/<usuario_id>/<archivo>"""
    return f"fotos/{instance.usuario_id}/{filename}"


class Fotografia(models.Model):
    usuario      = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        related_name="fotografias",
    )
    imagen       = models.ImageField(upload_to=ruta_fotografia)
    fecha_envio  = models.DateTimeField(auto_now_add=True)

    # ── Campos originales ────────────────────────────────────────────────────
    lugar        = models.CharField(max_length=255)

    # ── Campos nuevos para el mapa de Especies Descubiertas ──────────────────
    nombre_especie = models.CharField(
        max_length=200,
        blank=True,
        default='',
        help_text="Nombre común o científico de la especie fotografiada.",
    )
    descripcion = models.TextField(
        blank=True,
        default='',
        help_text="Descripción del hallazgo o contexto del avistamiento.",
    )
    municipio = models.CharField(
        max_length=150,
        blank=True,
        default='',
        help_text="Municipio de Puebla donde se realizó el avistamiento.",
    )
    # Coordenadas reales del hallazgo (WGS-84).
    # El frontend las proyecta a coordenadas SVG del mapa ilustrativo.
    latitud = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        help_text="Latitud WGS-84 del avistamiento (ej. 19.041296).",
    )
    longitud = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        help_text="Longitud WGS-84 del avistamiento (ej. -98.206198).",
    )

    def __str__(self):
        nombre = self.nombre_especie or "Sin nombre"
        return f"[{nombre}] #{self.id} por {self.usuario} — {self.lugar}"

    class Meta:
        verbose_name        = "Fotografía"
        verbose_name_plural = "Fotografías"
        ordering            = ["-fecha_envio"]