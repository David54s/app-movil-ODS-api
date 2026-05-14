from rest_framework import serializers
from .models import Usuario, Fotografia


# ════════════════════════════════════════════════════════════════
#  USUARIO
# ════════════════════════════════════════════════════════════════

class UsuarioRegistroSerializer(serializers.ModelSerializer):
    """Serializer para registrar un nuevo usuario."""

    correo_electronico = serializers.EmailField(required=True)
    contrasena         = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model  = Usuario
        fields = (
            'id',
            'nombre_completo',
            'correo_electronico',
            'contrasena',
            'terminos_condiciones',
            'fecha_registro',
        )
        read_only_fields = ('id', 'fecha_registro')

    def validate_correo_electronico(self, value):
        if Usuario.objects.filter(correo_electronico=value).exists():
            raise serializers.ValidationError("El correo ya está registrado.")
        return value

    def validate_terminos_condiciones(self, value):
        if not value:
            raise serializers.ValidationError(
                "Debes aceptar los términos y condiciones."
            )
        return value


class UsuarioPerfilSerializer(serializers.ModelSerializer):
    """Serializer de solo lectura para devolver datos del usuario (sin contraseña)."""

    class Meta:
        model  = Usuario
        fields = (
            'id',
            'nombre_completo',
            'correo_electronico',
            'terminos_condiciones',
            'fecha_registro',
        )
        read_only_fields = fields


# ════════════════════════════════════════════════════════════════
#  FOTOGRAFÍA  (subida general)
# ════════════════════════════════════════════════════════════════

class FotografiaSerializer(serializers.ModelSerializer):
    """
    Serializer completo para subir y consultar fotografías.
    Ahora incluye los campos de especie para el mapa.
    """

    usuario_id  = serializers.IntegerField(source='usuario.id', read_only=True)
    imagen_url  = serializers.SerializerMethodField()

    class Meta:
        model  = Fotografia
        fields = (
            'id',
            'usuario_id',
            'imagen',           # write-only (recibe el archivo)
            'imagen_url',       # read-only  (devuelve URL pública)
            'fecha_envio',
            'lugar',
            'nombre_especie',
            'descripcion',
            'municipio',
            'latitud',
            'longitud',
        )
        read_only_fields = ('id', 'usuario_id', 'fecha_envio', 'imagen_url')
        extra_kwargs = {
            'imagen': {'write_only': True},
        }

    def get_imagen_url(self, obj):
        request = self.context.get('request')
        if obj.imagen and request:
            return request.build_absolute_uri(obj.imagen.url)
        return None


# ════════════════════════════════════════════════════════════════
#  FOTOS ALEATORIAS PARA EL MAPA  (endpoint público /fotos/mapa/)
# ════════════════════════════════════════════════════════════════

class FotografiaMapaSerializer(serializers.ModelSerializer):
    """
    Serializer mínimo para los marcadores del mapa de Especies Descubiertas.
    Solo expone lo que el frontend necesita para mostrar la foto y el tooltip.

    Responde a: GET /fotos/mapa/
    """

    imagen_url    = serializers.SerializerMethodField()
    usuario_nombre = serializers.CharField(source='usuario.nombre_completo', read_only=True)
    fecha_envio   = serializers.DateTimeField(format='%d %b %Y', read_only=True)

    class Meta:
        model  = Fotografia
        fields = (
            'id',
            'imagen_url',
            'lugar',
            'usuario_nombre',
            'fecha_envio',
        )

    def get_imagen_url(self, obj):
        request = self.context.get('request')
        if obj.imagen and request:
            return request.build_absolute_uri(obj.imagen.url)
        return None


# ════════════════════════════════════════════════════════════════
#  MAPA DE ESPECIES  (endpoint público /especies-mapa/)
# ════════════════════════════════════════════════════════════════

class EspecieMapaSerializer(serializers.ModelSerializer):
    """
    Serializer optimizado para el mapa de BioPuebla.
    Devuelve solo los campos que el frontend necesita para renderizar
    los marcadores circulares con foto.

    Responde a: GET /especies-mapa/
    """

    imagen_url   = serializers.SerializerMethodField()
    descubridor  = serializers.CharField(source='usuario.nombre_completo', read_only=True)
    fecha        = serializers.DateTimeField(source='fecha_envio', format='%d %b %Y', read_only=True)

    class Meta:
        model  = Fotografia
        fields = (
            'id',
            'nombre_especie',
            'imagen_url',
            'latitud',
            'longitud',
            'municipio',
            'descripcion',
            'descubridor',
            'fecha',
        )

    def get_imagen_url(self, obj):
        request = self.context.get('request')
        if obj.imagen and request:
            return request.build_absolute_uri(obj.imagen.url)
        return None


# ════════════════════════════════════════════════════════════════
#  RANKING DE COLABORADORES  (endpoint público /ranking/)
# ════════════════════════════════════════════════════════════════

class RankingColaboradorSerializer(serializers.ModelSerializer):
    """
    Serializer para el ranking de la Home.

    - `total_aportes`      → viene de una anotación COUNT hecha en la view.
    - `municipio_principal`→ SerializerMethodField: municipio de la foto más
                             reciente del usuario (no requiere campo en el modelo).
    - `iniciales`          → calculadas del nombre completo para el avatar.

    Responde a: GET /ranking/
    """

    total_aportes       = serializers.IntegerField(read_only=True)
    municipio_principal = serializers.SerializerMethodField()
    iniciales           = serializers.SerializerMethodField()

    class Meta:
        model  = Usuario
        fields = (
            'id',
            'nombre_completo',
            'municipio_principal',
            'total_aportes',
            'iniciales',
        )

    def get_municipio_principal(self, obj):
        """Devuelve el municipio de la fotografía más reciente del usuario."""
        ultima = (
            obj.fotografias
            .exclude(municipio='')
            .order_by('-fecha_envio')
            .values_list('municipio', flat=True)
            .first()
        )
        return ultima or '—'

    def get_iniciales(self, obj):
        partes = obj.nombre_completo.strip().split()
        if len(partes) >= 2:
            return f"{partes[0][0]}{partes[-1][0]}".upper()
        return partes[0][:2].upper() if partes else "??"