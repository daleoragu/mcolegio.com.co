from django.urls import path

from . import camino, views

app_name = 'concurso'

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('camino/', camino.inicio, name='camino'),
    path('camino/preguntas/<str:etapa>/', camino.preguntas, name='camino_preguntas'),
    path('camino/guardar/', camino.guardar, name='camino_guardar'),
    path('camino/zona/', camino.guardar_zona, name='camino_zona'),
    path('camino/informe/', camino.informe, name='camino_informe'),
    path('capacitaciones/', views.escoger, name='escoger'),
    path('curso/<str:ruta>/', views.curso, name='curso'),
    path('unidad/<str:ruta>/<str:comp>/', views.unidad, name='unidad'),
    path('preguntas/<str:ruta>/', views.preguntas, name='preguntas'),
    path('guardar/', views.guardar, name='guardar'),
    path('tiempo/', views.tiempo, name='tiempo'),
    path('banco/', views.banco, name='banco'),
    path('banco/nueva/', views.editar, name='nueva'),
    path('banco/<int:pk>/', views.editar, name='editar'),
    path('banco/plantilla/', views.plantilla, name='plantilla'),
    path('banco/importar/', views.importar, name='importar'),
    path('banco/cargar-base/', views.cargar_base_vista, name='cargar_base'),
    path('guias/', views.guias, name='guias'),
    path('guias/<int:pk>/', views.guia, name='guia'),
    path('guias/nueva/', views.guia_editar, name='guia_nueva'),
    path('guias/<int:pk>/editar/', views.guia_editar, name='guia_editar'),
    path('documentos/', views.documentos, name='documentos'),
    path('documentos/<int:pk>/archivo/', views.documento_archivo, name='documento_archivo'),
    path('documentos/nuevo/', views.documento_editar, name='documento_nuevo'),
    path('documentos/<int:pk>/editar/', views.documento_editar, name='documento_editar'),
    path('normas/', views.normas, name='normas'),
    path('normas/<slug:slug>/', views.norma, name='norma'),
    path('normas/<slug:slug>/presentacion/', views.norma_presentacion, name='norma_presentacion'),
    path('normas/<slug:slug>/orbita/', views.norma_orbita, name='norma_orbita'),
    path('normas/<slug:slug>/copiar/', views.norma_copiar, name='norma_copiar'),
    path('men/<slug:slug>/presentacion/', views.referente_presentacion, name='referente_presentacion'),
    path('men/<slug:slug>/orbita/', views.referente_orbita, name='referente_orbita'),
    path('men/<slug:slug>/copiar/', views.referente_copiar, name='referente_copiar'),
]
