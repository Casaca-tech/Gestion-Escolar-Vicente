"""
Permisos de la API REST basados en el sistema de permisos de Django.

DjangoModelPermissions (DRF) exige permisos solo para POST/PUT/PATCH/DELETE
y deja pasar los GET a cualquier usuario autenticado. Aquí también se exige
el permiso "view_<modelo>" para consultar (GET), de modo que un usuario sin
permisos reciba 403 en todas las operaciones.

Correspondencia método HTTP -> permiso de Django:
    GET / HEAD / OPTIONS -> gestion.view_<modelo>
    POST                 -> gestion.add_<modelo>
    PUT / PATCH          -> gestion.change_<modelo>
    DELETE               -> gestion.delete_<modelo>
"""
from rest_framework.permissions import DjangoModelPermissions


class PermisosDeModelo(DjangoModelPermissions):
    perms_map = {
        'GET': ['%(app_label)s.view_%(model_name)s'],
        'OPTIONS': ['%(app_label)s.view_%(model_name)s'],
        'HEAD': ['%(app_label)s.view_%(model_name)s'],
        'POST': ['%(app_label)s.add_%(model_name)s'],
        'PUT': ['%(app_label)s.change_%(model_name)s'],
        'PATCH': ['%(app_label)s.change_%(model_name)s'],
        'DELETE': ['%(app_label)s.delete_%(model_name)s'],
    }
