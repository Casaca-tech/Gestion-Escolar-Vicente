from django import forms
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import ProtectedError
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView
)
from rest_framework import viewsets

from .forms import (
    PerfilForm, UsuarioForm, RecursoForm, DependenciaForm,
    OperacionForm, EstadoForm, HistorialForm, IndicadorForm
)
from .models import (
    Perfil, Usuario, Recurso, Dependencia,
    Operacion, Estado, Historial, Indicador
)
from .serializer import (
    PerfilSerializer, UsuarioSerializer, RecursoSerializer,
    DependenciaSerializer, OperacionSerializer, EstadoSerializer,
    HistorialSerializer, IndicadorSerializer
)


# ============================================================
# VISTA PUBLICA DE BIENVENIDA
# ============================================================
def inicio(request):
    contexto = {
        'titulo': 'Bienvenido',
        'subtitulo': 'Sistema de Gestión Escolar',
        'descripcion': 'Plataforma integral para la gestión académica y administrativa de establecimientos educacionales.',
        'caracteristicas': [
            'Gestión centralizada de información',
            'Control de operaciones y estados',
            'Generación de indicadores de gestión',
            'Historial y auditoría de cambios'
        ],
        'modulos': [
            ('Perfiles', 'perfil_list'),
            ('Usuarios', 'usuario_list'),
            ('Recursos', 'recurso_list'),
            ('Dependencias', 'dependencia_list'),
            ('Operaciones', 'operacion_list'),
            ('Estados', 'estado_list'),
            ('Historial', 'historial_list'),
            ('Indicadores', 'indicador_list'),
        ],
    }
    return render(request, 'gestion/inicio.html', contexto)


# VISTA PERSONALIZADA PARA ERROR 404
def error_404(request, exception=None):
    return render(
        request,
        'gestion/404.html',
        {'mensaje': 'Recurso no encontrado'},
        status=404
    )


# VISTA PERSONALIZADA PARA ERROR 403 (permisos insuficientes)
def error_403(request, exception=None):
    return render(
        request,
        'gestion/403.html',
        {'mensaje': 'No tiene permisos para realizar esta acción.'},
        status=403
    )


# ============================================================
# AUTENTICACIÓN (sesiones de Django)
# ============================================================
class IngresarView(LoginView):
    """Login con el formulario estándar de Django (sesión en BD)."""
    template_name = 'registration/login.html'
    redirect_authenticated_user = True

    def form_valid(self, form):
        respuesta = super().form_valid(form)
        messages.success(self.request, f'Bienvenido, {form.get_user().get_username()}.')
        return respuesta


class SalirView(LogoutView):
    """Logout: destruye la sesión. Django exige POST (protección CSRF)."""

    def post(self, request, *args, **kwargs):
        respuesta = super().post(request, *args, **kwargs)
        messages.success(request, 'Sesión cerrada correctamente.')
        return respuesta


# ============================================================
# API REST (ViewSets)
# Autenticación: sesión de Django. Permisos: view/add/change/delete
# del modelo (ver gestion/permissions.py). Sin sesión -> 403.
# ============================================================
class PerfilViewSet(viewsets.ModelViewSet):
    """Perfiles de usuario del sistema (roles funcionales: administrador, docente, etc.)."""
    queryset = Perfil.objects.all()
    serializer_class = PerfilSerializer


class UsuarioViewSet(viewsets.ModelViewSet):
    """Usuarios del sistema escolar. La contraseña es de solo escritura y se almacena cifrada."""
    queryset = Usuario.objects.all()
    serializer_class = UsuarioSerializer


class RecursoViewSet(viewsets.ModelViewSet):
    """Recursos escolares (salas, equipos, materiales) identificados por un código único."""
    queryset = Recurso.objects.all()
    serializer_class = RecursoSerializer


class DependenciaViewSet(viewsets.ModelViewSet):
    """Relaciones de dependencia entre recursos (origen -> destino)."""
    queryset = Dependencia.objects.all()
    serializer_class = DependenciaSerializer


class OperacionViewSet(viewsets.ModelViewSet):
    """Operaciones realizadas por un usuario sobre un recurso (préstamo, mantención, etc.)."""
    queryset = Operacion.objects.all()
    serializer_class = OperacionSerializer


class EstadoViewSet(viewsets.ModelViewSet):
    """Catálogo de estados posibles para las operaciones."""
    queryset = Estado.objects.all()
    serializer_class = EstadoSerializer


class HistorialViewSet(viewsets.ModelViewSet):
    """Historial de cambios de estado de cada operación (auditoría)."""
    queryset = Historial.objects.all()
    serializer_class = HistorialSerializer


class IndicadorViewSet(viewsets.ModelViewSet):
    """Indicadores de gestión con su fórmula y período de medición."""
    queryset = Indicador.objects.all()
    serializer_class = IndicadorSerializer


# ============================================================
# CRUD WEB CON VISTAS BASADAS EN CLASES (CBV)
# ============================================================
def _fmt(valor):
    """Formatea valores para mostrarlos en las plantillas."""
    if valor is True:
        return 'Sí'
    if valor is False:
        return 'No'
    if valor is None or valor == '':
        return '—'
    return valor


class PermisoCrudMixin(LoginRequiredMixin, PermissionRequiredMixin):
    """
    Protege cada vista del CRUD web:
      1. LoginRequiredMixin: si no hay sesión -> redirige a /login/?next=...
      2. PermissionRequiredMixin: si hay sesión pero falta el permiso -> 403.

    El permiso se arma según la acción de la vista y el modelo:
        accion='view'   -> gestion.view_<modelo>
        accion='add'    -> gestion.add_<modelo>
        accion='change' -> gestion.change_<modelo>
        accion='delete' -> gestion.delete_<modelo>
    """
    accion = 'view'

    def get_permission_required(self):
        meta = self.model._meta
        return (f'{meta.app_label}.{self.accion}_{meta.model_name}',)


class CrudMixin:
    """Datos comunes de cada entidad y redirección posterior a la operación."""
    entidad = ''
    titulo = ''
    singular = ''
    columnas = []
    excluir = []

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        meta = self.model._meta
        usuario = self.request.user
        ctx.update({
            'entidad': self.entidad,
            'titulo': self.titulo,
            'singular': self.singular,
            # Permite ocultar botones según los permisos del usuario
            'puede_crear': usuario.has_perm(f'{meta.app_label}.add_{meta.model_name}'),
            'puede_editar': usuario.has_perm(f'{meta.app_label}.change_{meta.model_name}'),
            'puede_eliminar': usuario.has_perm(f'{meta.app_label}.delete_{meta.model_name}'),
        })
        return ctx

    def get_success_url(self):
        return reverse(f'{self.entidad}_list')


class CrudListView(PermisoCrudMixin, CrudMixin, ListView):
    accion = 'view'
    template_name = 'gestion/crud/lista.html'
    paginate_by = 10
    ordering = ['id']

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        campos = [self.model._meta.get_field(c) for c in self.columnas]
        ctx['encabezados'] = [str(c.verbose_name) for c in campos]
        ctx['filas'] = [
            (obj, [_fmt(getattr(obj, c.name)) for c in campos])
            for obj in ctx['page_obj']
        ]
        return ctx


class CrudDetailView(PermisoCrudMixin, CrudMixin, DetailView):
    accion = 'view'
    template_name = 'gestion/crud/detalle.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['campos'] = [
            (str(f.verbose_name), _fmt(getattr(self.object, f.name)))
            for f in self.model._meta.fields
            if f.name != 'id' and f.name not in self.excluir
        ]
        return ctx


class CrudCreateView(PermisoCrudMixin, CrudMixin, SuccessMessageMixin, CreateView):
    accion = 'add'
    template_name = 'gestion/crud/formulario.html'
    success_message = 'Registro creado correctamente.'


class CrudUpdateView(PermisoCrudMixin, CrudMixin, SuccessMessageMixin, UpdateView):
    accion = 'change'
    template_name = 'gestion/crud/formulario.html'
    success_message = 'Registro actualizado correctamente.'


class CrudDeleteView(PermisoCrudMixin, CrudMixin, DeleteView):
    accion = 'delete'
    template_name = 'gestion/crud/confirmar_eliminar.html'

    def get_form_class(self):
        # Las clases XxxConfig definen form_class = XxxForm (formulario de edición).
        # Para eliminar solo se necesita un formulario vacío (solo token CSRF);
        # de lo contrario el formulario de edición resulta inválido y nunca borra.
        return forms.Form

    def form_valid(self, form):
        try:
            respuesta = super().form_valid(form)
        except ProtectedError:
            messages.error(
                self.request,
                'No se puede eliminar: el registro está siendo usado por otros registros.'
            )
            return redirect(reverse(f'{self.entidad}_detail', args=[self.object.pk]))
        messages.success(self.request, 'Registro eliminado correctamente.')
        return respuesta


# ---------- PERFIL ----------
class PerfilConfig:
    model = Perfil
    form_class = PerfilForm
    entidad, titulo, singular = 'perfil', 'Perfiles', 'Perfil'
    columnas = ['nombre', 'descripcion', 'es_publico', 'habilitado']

class PerfilListView(PerfilConfig, CrudListView): pass
class PerfilDetailView(PerfilConfig, CrudDetailView): pass
class PerfilCreateView(PerfilConfig, CrudCreateView): pass
class PerfilUpdateView(PerfilConfig, CrudUpdateView): pass
class PerfilDeleteView(PerfilConfig, CrudDeleteView): pass


# ---------- USUARIO ----------
class UsuarioConfig:
    model = Usuario
    form_class = UsuarioForm
    entidad, titulo, singular = 'usuario', 'Usuarios', 'Usuario'
    columnas = ['nombre', 'correo', 'perfil', 'habilitado']
    excluir = ['contrasenia']

class UsuarioListView(UsuarioConfig, CrudListView): pass
class UsuarioDetailView(UsuarioConfig, CrudDetailView): pass
class UsuarioCreateView(UsuarioConfig, CrudCreateView): pass
class UsuarioUpdateView(UsuarioConfig, CrudUpdateView): pass
class UsuarioDeleteView(UsuarioConfig, CrudDeleteView): pass


# ---------- RECURSO ----------
class RecursoConfig:
    model = Recurso
    form_class = RecursoForm
    entidad, titulo, singular = 'recurso', 'Recursos', 'Recurso'
    columnas = ['codigo', 'nombre', 'tipo', 'habilitado']

class RecursoListView(RecursoConfig, CrudListView): pass
class RecursoDetailView(RecursoConfig, CrudDetailView): pass
class RecursoCreateView(RecursoConfig, CrudCreateView): pass
class RecursoUpdateView(RecursoConfig, CrudUpdateView): pass
class RecursoDeleteView(RecursoConfig, CrudDeleteView): pass


# ---------- DEPENDENCIA ----------
class DependenciaConfig:
    model = Dependencia
    form_class = DependenciaForm
    entidad, titulo, singular = 'dependencia', 'Dependencias', 'Dependencia'
    columnas = ['origen', 'destino', 'tipo', 'habilitado']

class DependenciaListView(DependenciaConfig, CrudListView): pass
class DependenciaDetailView(DependenciaConfig, CrudDetailView): pass
class DependenciaCreateView(DependenciaConfig, CrudCreateView): pass
class DependenciaUpdateView(DependenciaConfig, CrudUpdateView): pass
class DependenciaDeleteView(DependenciaConfig, CrudDeleteView): pass


# ---------- OPERACION ----------
class OperacionConfig:
    model = Operacion
    form_class = OperacionForm
    entidad, titulo, singular = 'operacion', 'Operaciones', 'Operación'
    columnas = ['usuario', 'recurso', 'tipo', 'fecha']

class OperacionListView(OperacionConfig, CrudListView): pass
class OperacionDetailView(OperacionConfig, CrudDetailView): pass
class OperacionCreateView(OperacionConfig, CrudCreateView): pass
class OperacionUpdateView(OperacionConfig, CrudUpdateView): pass
class OperacionDeleteView(OperacionConfig, CrudDeleteView): pass


# ---------- ESTADO ----------
class EstadoConfig:
    model = Estado
    form_class = EstadoForm
    entidad, titulo, singular = 'estado', 'Estados', 'Estado'
    columnas = ['nombre', 'descripcion', 'es_excepcional', 'habilitado']

class EstadoListView(EstadoConfig, CrudListView): pass
class EstadoDetailView(EstadoConfig, CrudDetailView): pass
class EstadoCreateView(EstadoConfig, CrudCreateView): pass
class EstadoUpdateView(EstadoConfig, CrudUpdateView): pass
class EstadoDeleteView(EstadoConfig, CrudDeleteView): pass


# ---------- HISTORIAL ----------
class HistorialConfig:
    model = Historial
    form_class = HistorialForm
    entidad, titulo, singular = 'historial', 'Historial', 'Registro de historial'
    columnas = ['operacion', 'estado_anterior', 'estado_nuevo', 'fecha']

class HistorialListView(HistorialConfig, CrudListView): pass
class HistorialDetailView(HistorialConfig, CrudDetailView): pass
class HistorialCreateView(HistorialConfig, CrudCreateView): pass
class HistorialUpdateView(HistorialConfig, CrudUpdateView): pass
class HistorialDeleteView(HistorialConfig, CrudDeleteView): pass


# ---------- INDICADOR ----------
class IndicadorConfig:
    model = Indicador
    form_class = IndicadorForm
    entidad, titulo, singular = 'indicador', 'Indicadores', 'Indicador'
    columnas = ['nombre', 'periodo', 'habilitado']

class IndicadorListView(IndicadorConfig, CrudListView): pass
class IndicadorDetailView(IndicadorConfig, CrudDetailView): pass
class IndicadorCreateView(IndicadorConfig, CrudCreateView): pass
class IndicadorUpdateView(IndicadorConfig, CrudUpdateView): pass
class IndicadorDeleteView(IndicadorConfig, CrudDeleteView): pass
