# config/urls.py
# Este es el archivo de URLs principal de tu proyecto.

from django.contrib import admin
from puntoexacto import views as puntoexacto_views
from django.urls import path, include
from django.views.generic.base import RedirectView, TemplateView # <-- 1. IMPORTACIÓN AÑADIDA

# --- Para servir archivos en modo de desarrollo (opcional) ---
from django.conf import settings
from django.conf.urls.static import static

from notas.views import app_views
from salon_digital import views_app as salon_app

urlpatterns = [
    # 1. RUTA PARA EL PANEL DE ADMINISTRACIÓN NATIVO DE DJANGO
    path('super-admin/', admin.site.urls),

    # 2. NUEVA REDIRECCIÓN
    #    Si alguien va a /admin/, lo redirige a la vista correcta del panel de administrador.
    path('admin/', RedirectView.as_view(pattern_name='notas:admin_dashboard', permanent=False)),

    # 3. RUTA DEL NUEVO MÓDULO DE ELECCIONES
    #    Todo lo que empiece por /elecciones2026/ será manejado por tu nueva app.
    path('elecciones2026/', include('elecciones.urls', namespace='elecciones')),

    # 4. SALÓN DIGITAL
    #    /salon_digital/ -> landing, cuentas, panel y resultados
    #    /p/             -> páginas publicadas por los docentes
    path('salon_digital/', include('salon_digital.urls', namespace='salon_digital')),
    path('p/', include('salon_digital.urls_publicas', namespace='paginas')),

    # 5. PUNTOEXACTO
    #    Exámenes de selección múltiple: hojas, clave y análisis.
    path('puntoexacto/', include('puntoexacto.urls', namespace='puntoexacto')),

    # 6. PREMATRÍCULA: las familias desde el portal, la secretaría en /prematricula/gestion/
    path('prematricula/', include('prematricula.urls', namespace='prematricula')),
    # 7. ACTAS del colegio (solo administradores)
    path('actas/', include('actas.urls', namespace='actas')),
    path('certificados/', include('certificados.urls', namespace='certificados')),
    path('circulares/', include('circulares.urls', namespace='circulares')),
    path('acuerdos/', include('acuerdos.urls', namespace='acuerdos')),
    path('chat/', include('chat.urls', namespace='chat')),
    path('copias/', include('copias.urls', namespace='copias')),
    path('votaciones/', include('votaciones.urls', namespace='votaciones')),
    # Conectar Google Drive u OneDrive (para cualquier persona y sin depender de un módulo).
    path('nube/<str:proveedor>/', puntoexacto_views.nube_ayudante, name='nube_ayudante'),
    path('cartera/', include('cartera.urls', namespace='cartera')),
    path('piar/', include('piar.urls', namespace='piar')),
    path('simat/', include('simat.urls', namespace='simat')),
    path('horarios/', include('horarios.urls', namespace='horarios')),
    path('calendario/', include('calendario.urls', namespace='calendario')),
    path('aula/', include('aula.urls', namespace='aula')),
    path('materiales/', include('materiales.urls', namespace='materiales')),
    path('ajedrez/', include('ajedrez.urls', namespace='ajedrez')),
    path('concurso/', include('concurso.urls', namespace='concurso')),

    # 5. RUTAS DE TU APLICACIÓN "NOTAS"
    #    Esta línea incluye todas las URLs de tu archivo 'notas/urls.py'.
    # App instalable (PWA): en la raíz, porque el service worker solo controla lo que está debajo de su dirección.
    path('manifest.webmanifest', app_views.manifiesto, name='app_manifiesto'),
    # APK de Mi Salón Virtual: Android confirma que la app y el dominio son del mismo dueño
    path('.well-known/assetlinks.json', salon_app.assetlinks, name='assetlinks'),
    path('sw.js', app_views.service_worker, name='app_service_worker'),
    path('app/icono-<int:tam>.png', app_views.icono, name='app_icono'),
    path('sin-conexion/', app_views.sin_conexion, name='app_sin_conexion'),
    path('app/', app_views.inicio, name='app_inicio'),
    path('app/revisar/', app_views.diagnostico, name='app_diagnostico'),
    path('app/push/clave/', app_views.push_clave, name='app_push_clave'),
    path('app/push/suscribir/', app_views.push_suscribir, name='app_push_suscribir'),
    path('app/push/quitar/', app_views.push_quitar, name='app_push_quitar'),
    path('app/push/probar/', app_views.push_probar, name='app_push_probar'),
    # Política de tratamiento de datos (pública, en cualquier dirección: la piden la ley, Google y Facebook)
    path('privacidad/', TemplateView.as_view(template_name='privacidad.html'), name='privacidad'),
    path('condiciones/', TemplateView.as_view(template_name='condiciones.html'), name='condiciones'),
    path('', include('notas.urls', namespace='notas')),
]

# --- Personalización del Título y Encabezado del Admin de Django (Opcional) ---
admin.site.site_header = "Administración del Sistema Escolar"
admin.site.site_title = "Portal de Administración"
admin.site.index_title = "Bienvenido al portal de administración"


# --- Configuración para servir archivos de medios (imágenes, etc.) en DESARROLLO ---
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)