from django.urls import path

from . import views

app_name = 'ajedrez'

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('guardar/', views.guardar, name='guardar'),
]
