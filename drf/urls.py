from django.contrib import admin
from django.urls import path, re_path, include
from rest_framework import permissions
from drf_yasg import openapi
from drf_yasg.views import get_schema_view

from gestion import views

handler404 = 'gestion.views.error_404'
handler403 = 'gestion.views.error_403'

# ------------------------------------------------------------
# Documentación OpenAPI (drf-yasg)
# ------------------------------------------------------------
schema_view = get_schema_view(
    openapi.Info(
        title='API Gestión Escolar',
        default_version='v1',
        description=(
            'API REST del Sistema de Gestión Escolar.\n\n'
            '**Autenticación:** sesión de Django. Inicie sesión en `/login/` '
            '(o con el botón *Django Login* de esta página) antes de probar los endpoints.\n\n'
            '**Permisos:** cada operación exige el permiso de Django correspondiente '
            '(`view`, `add`, `change`, `delete`) sobre el modelo. '
            'Sin sesión la API responde **403**; sin el permiso adecuado, también **403**.'
        ),
        terms_of_service='https://www.google.com/policies/terms/',
        contact=openapi.Contact(name='Vicente', email='vicente@admin.cl'),
        license=openapi.License(name='Uso académico'),
    ),
    public=True,                                   # la documentación es visible para todos
    permission_classes=(permissions.AllowAny,),    # los endpoints siguen protegidos
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.inicio, name='inicio'),

    # Autenticación
    path('login/', views.IngresarView.as_view(), name='login'),
    path('logout/', views.SalirView.as_view(), name='logout'),

    # Documentación de la API
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='swagger'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='redoc'),
    re_path(r'^swagger(?P<format>\.json|\.yaml)$', schema_view.without_ui(cache_timeout=0), name='schema-json'),

    path('gestion/', include('gestion.urls')),
]
