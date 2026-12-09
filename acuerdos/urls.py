from django.urls import path

from . import views

app_name = 'acuerdos'

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('<int:asignacion_id>/<int:periodo_id>/', views.editar, name='editar'),
    path('<int:asignacion_id>/<int:periodo_id>/accion/', views.accion, name='accion'),
    path('<int:asignacion_id>/<int:periodo_id>/pdf/', views.pdf, name='pdf'),
    path('revision/', views.revision, name='revision'),
    path('revision/<int:acuerdo_id>/', views.revisar, name='revisar'),
    path('curso/<int:curso_id>/<int:periodo_id>/pdf/', views.curso_pdf, name='curso_pdf'),
    path('configuracion/', views.configuracion, name='configuracion'),
    path('configuracion/muestra/', views.muestra, name='muestra'),
    path('mis-acuerdos/', views.estudiante, name='estudiante'),
    path('mis-acuerdos/<int:acuerdo_id>/pdf/', views.estudiante_pdf, name='estudiante_pdf'),
]
