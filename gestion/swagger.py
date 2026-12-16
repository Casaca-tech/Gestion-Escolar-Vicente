"""Ajustes para que Swagger/ReDoc agrupen los endpoints por recurso."""
from drf_yasg.inspectors import SwaggerAutoSchema


class EtiquetaPorRecurso(SwaggerAutoSchema):
    """
    Por defecto drf-yasg agrupa todo bajo la etiqueta 'gestion' (primer
    segmento de la URL). Con esta clase cada recurso (perfiles, usuarios,
    recursos...) tiene su propio grupo en Swagger y ReDoc.
    """

    def get_tags(self, operation_keys=None):
        operation_keys = operation_keys or self.operation_keys
        # operation_keys = ('gestion', 'perfiles', 'list')  ->  'perfiles'
        return [operation_keys[-2]] if len(operation_keys) >= 2 else list(operation_keys)
