from django.urls import path

from . import views

app_name = 'concurso'

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('preguntas/<str:ruta>/', views.preguntas, name='preguntas'),
    path('guardar/', views.guardar, name='guardar'),
    path('banco/', views.banco, name='banco'),
    path('banco/nueva/', views.editar, name='nueva'),
    path('banco/<int:pk>/', views.editar, name='editar'),
    path('banco/plantilla/', views.plantilla, name='plantilla'),
    path('banco/importar/', views.importar, name='importar'),
    path('banco/cargar-base/', views.cargar_base_vista, name='cargar_base'),
]
