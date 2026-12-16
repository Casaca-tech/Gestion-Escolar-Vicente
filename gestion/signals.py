"""
Registro (log) de eventos de autenticación.
Se imprime en la consola donde corre `python manage.py runserver`
y sirve como evidencia de login, logout e intentos fallidos.
"""
import logging

from django.contrib.auth.signals import (
    user_logged_in, user_logged_out, user_login_failed
)
from django.dispatch import receiver

log = logging.getLogger('gestion.seguridad')


def _ip(request):
    return request.META.get('REMOTE_ADDR', '?') if request else '?'


@receiver(user_logged_in)
def registrar_login(sender, request, user, **kwargs):
    log.info("LOGIN exitoso: usuario='%s' ip=%s", user.get_username(), _ip(request))


@receiver(user_logged_out)
def registrar_logout(sender, request, user, **kwargs):
    nombre = user.get_username() if user else 'desconocido'
    log.info("LOGOUT: usuario='%s' ip=%s", nombre, _ip(request))


@receiver(user_login_failed)
def registrar_login_fallido(sender, credentials, request=None, **kwargs):
    log.warning(
        "LOGIN FALLIDO: usuario='%s' ip=%s",
        credentials.get('username', '?'), _ip(request)
    )
