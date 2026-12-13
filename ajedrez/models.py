from django.conf import settings
from django.db import models


class ProgresoAjedrez(models.Model):
    """Lo que cada persona lleva en el entrenador: líneas repasadas (con su próxima fecha) y ejercicios resueltos."""
    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='progreso_ajedrez')
    datos = models.JSONField(default=dict, blank=True)
    actualizado = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'progreso de ajedrez'
        verbose_name_plural = 'progresos de ajedrez'

    def __str__(self):
        return f'Ajedrez de {self.usuario}'
