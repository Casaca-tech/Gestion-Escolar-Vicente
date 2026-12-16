"""
Crea (o actualiza) los grupos de permisos del sistema.

Uso:
    python manage.py crear_grupos
    python manage.py crear_grupos --usuarios-demo --password "ClaveSegura#2026"

Grupos:
    Administrador -> view + add + change + delete sobre todos los modelos
    Docente       -> view + add + change (NO puede eliminar)
    Consulta      -> solo view (solo lectura)

Es idempotente: se puede ejecutar varias veces sin duplicar nada.
"""
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand, CommandError

APP = 'gestion'
MODELOS = [
    'perfil', 'usuario', 'recurso', 'dependencia',
    'operacion', 'estado', 'historial', 'indicador',
]

GRUPOS = {
    'Administrador': ['view', 'add', 'change', 'delete'],
    'Docente': ['view', 'add', 'change'],
    'Consulta': ['view'],
}

# usuario demo -> grupo
USUARIOS_DEMO = {
    'admin_gestion': 'Administrador',
    'docente1': 'Docente',
    'consulta1': 'Consulta',
}


class Command(BaseCommand):
    help = 'Crea los grupos Administrador, Docente y Consulta con sus permisos.'

    def add_arguments(self, parser):
        parser.add_argument('--usuarios-demo', action='store_true',
                            help='Crea además un usuario de ejemplo por grupo.')
        parser.add_argument('--password', default=None,
                            help='Contraseña para los usuarios demo (obligatoria con --usuarios-demo).')

    def handle(self, *args, **opts):
        for nombre, acciones in GRUPOS.items():
            grupo, creado = Group.objects.get_or_create(name=nombre)
            codenames = [f'{a}_{m}' for a in acciones for m in MODELOS]
            permisos = Permission.objects.filter(
                content_type__app_label=APP, codename__in=codenames
            )
            if permisos.count() != len(codenames):
                raise CommandError(
                    'Faltan permisos en la base de datos. Ejecute primero: '
                    'python manage.py migrate'
                )
            grupo.permissions.set(permisos)
            self.stdout.write(self.style.SUCCESS(
                f"{'Creado' if creado else 'Actualizado'} grupo '{nombre}' "
                f"({permisos.count()} permisos)"
            ))

        if opts['usuarios_demo']:
            if not opts['password']:
                raise CommandError('Use --password junto con --usuarios-demo.')
            User = get_user_model()
            for username, grupo in USUARIOS_DEMO.items():
                user, creado = User.objects.get_or_create(username=username)
                user.set_password(opts['password'])
                user.is_staff = (grupo == 'Administrador')  # entra al /admin/ solo el administrador
                user.save()
                user.groups.set([Group.objects.get(name=grupo)])
                self.stdout.write(self.style.SUCCESS(
                    f"{'Creado' if creado else 'Actualizado'} usuario '{username}' -> grupo '{grupo}'"
                ))
