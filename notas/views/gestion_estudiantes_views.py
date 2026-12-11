# notas/views/gestion_estudiantes_views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import user_passes_test, login_required
from django.contrib.auth.models import User, Group
from django.contrib import messages
from django.db import transaction
from django.db.models import Q
from django.views.decorators.http import require_POST
from django.core.exceptions import PermissionDenied, ObjectDoesNotExist
from django.http import HttpResponseNotFound
from django.utils import timezone
from django.utils.html import escape
from django.utils.text import slugify
from unidecode import unidecode

from ..models import Estudiante, FichaEstudiante, Curso
from ..forms import AdminCrearEstudianteForm, AdminEditarEstudianteForm
from ..permisos import es_admin, es_admin_usuario

def es_personal_admin(user):
    """Verifica si el usuario es superusuario."""
    return es_admin_usuario(user)

# ===============================================================
# VISTAS PARA GESTIÓN DE ESTUDIANTES
# ===============================================================

@user_passes_test(es_personal_admin)
def gestion_estudiantes_vista(request):
    if not request.colegio:
        return HttpResponseNotFound("<h1>Colegio no configurado</h1>")

    # 👇 FILTRADO: Mostrar solo cursos del colegio actual
    cursos = Curso.objects.filter(colegio=request.colegio)
    curso_seleccionado_id = request.GET.get('curso', '')
    query = request.GET.get('q', '')
    
    # 👇 FILTRADO: Mostrar solo estudiantes del colegio actual
    estudiantes_qs = Estudiante.objects.filter(colegio=request.colegio).select_related('user', 'curso').order_by('user__last_name', 'user__first_name')
    estado = request.GET.get('estado', 'activos')
    if estado not in ('activos', 'retirados', 'todos'):
        estado = 'activos'
    n_retirados = estudiantes_qs.filter(is_active=False).count()
    if estado == 'activos':
        estudiantes_qs = estudiantes_qs.filter(is_active=True)
    elif estado == 'retirados':
        estudiantes_qs = estudiantes_qs.filter(is_active=False)

    if curso_seleccionado_id:
        estudiantes_qs = estudiantes_qs.filter(curso_id=curso_seleccionado_id)
    if query:
        estudiantes_qs = estudiantes_qs.filter(
            Q(user__first_name__icontains=query) | Q(user__last_name__icontains=query)
        )
    
    context = {
        'estudiantes': estudiantes_qs,
        'cursos': cursos,
        'curso_seleccionado_id': curso_seleccionado_id,
        'search_query': query,
        'colegio': request.colegio,
        'estado': estado,
        'n_retirados': n_retirados,
        'motivos_retiro': Estudiante.MOTIVOS_RETIRO,
        'hoy': timezone.localdate(),
    }
    return render(request, 'notas/admin_crud/gestion_estudiantes.html', context)


@user_passes_test(es_personal_admin)
@transaction.atomic
def crear_estudiante_vista(request):
    if not request.colegio:
        return HttpResponseNotFound("<h1>Colegio no configurado</h1>")

    if request.method == 'POST':
        # Pasar el colegio al formulario para filtrar los cursos
        form = AdminCrearEstudianteForm(request.POST, colegio=request.colegio)
        if form.is_valid():
            datos = form.cleaned_data
            nombres = datos['nombres']
            apellidos = datos['apellidos']
            curso = datos['curso']

            primer_nombre = unidecode(nombres.split(' ')[0].lower())
            primer_apellido = unidecode(apellidos.split(' ')[0].lower())
            username_base = f"{slugify(primer_nombre)}.{slugify(primer_apellido)}"
            
            username_final = username_base
            counter = 1
            while User.objects.filter(username=username_final).exists():
                username_final = f"{username_base}{counter}"
                counter += 1

            password_provisional = username_final

            nuevo_usuario = User.objects.create_user(
                username=username_final,
                password=password_provisional,
                first_name=nombres,
                last_name=apellidos
            )
            try:
                grupo_estudiantes, _ = Group.objects.get_or_create(name='Estudiantes')
                nuevo_usuario.groups.add(grupo_estudiantes)
            except ObjectDoesNotExist:
                messages.error(request, "Error crítico: El grupo 'Estudiantes' no fue encontrado.")
                return redirect('notas:crear_estudiante')

            # 👇 ASOCIACIÓN: Crear el estudiante para el colegio actual
            nuevo_estudiante = Estudiante.objects.create(user=nuevo_usuario, curso=curso, colegio=request.colegio)
            FichaEstudiante.objects.create(
                estudiante=nuevo_estudiante,
                tipo_documento=datos.get('tipo_documento'),
                numero_documento=datos.get('numero_documento')
            )

            success_message = (
                f"¡Estudiante '{apellidos}, {nombres}' creado con éxito!<br>"
                f"<strong>Usuario:</strong> {username_final}<br>"
                f"<strong>Contraseña Provisional:</strong> {password_provisional}"
            )
            messages.success(request, success_message, extra_tags='safe')
            return redirect('notas:editar_estudiante', estudiante_id=nuevo_estudiante.id)
    else:
        # Pasar el colegio al formulario para filtrar los cursos
        form = AdminCrearEstudianteForm(colegio=request.colegio)
    
    context = {'form': form, 'titulo': "Crear Nuevo Estudiante", 'colegio': request.colegio}
    return render(request, 'notas/admin_crud/formulario_estudiante.html', context)


@login_required
@transaction.atomic
def editar_estudiante_vista(request, estudiante_id):
    if not request.colegio:
        return HttpResponseNotFound("<h1>Colegio no configurado</h1>")
        
    # 👇 FILTRADO: Obtener el estudiante solo si pertenece al colegio actual
    estudiante = get_object_or_404(Estudiante, id=estudiante_id, colegio=request.colegio)
    
    if not es_personal_admin(request.user):
        if request.user.id == estudiante.user.id:
            # El estudiante pide los cambios; no edita directo (ni curso, ni nombres, ni inclusión).
            return redirect('notas:mi_ficha')
        raise PermissionDenied

    from .. import fichas as F
    ficha, created = FichaEstudiante.objects.get_or_create(estudiante=estudiante)
    if request.method == 'POST':
        antes = F.foto_ficha(ficha, con_perfil=True)
        # Pasar el colegio al formulario para filtrar el curso
        form = AdminEditarEstudianteForm(request.POST, request.FILES, instance=ficha, colegio=request.colegio)
        if form.is_valid():
            form.save()
            ficha.refresh_from_db()
            estudiante.refresh_from_db()
            estudiante.user.refresh_from_db()
            F.registrar(request.colegio, estudiante, antes, F.foto_ficha(ficha, con_perfil=True), request.user, 'ADMIN',
                        autorizado_por=request.user)
            messages.success(request, f"¡Ficha actualizada con éxito!")
            return redirect('notas:gestion_estudiantes')
    else:
        # Pasar el colegio al formulario para filtrar el curso
        form = AdminEditarEstudianteForm(instance=ficha, colegio=request.colegio)
        
    context = { 'form': form, 'titulo': "Editar Estudiante", 'estudiante': estudiante, 'colegio': request.colegio }
    return render(request, 'notas/admin_crud/formulario_estudiante.html', context)


@user_passes_test(es_personal_admin)
@require_POST
def eliminar_estudiante_vista(request, estudiante_id):
    if not request.colegio:
        return HttpResponseNotFound("<h1>Colegio no configurado</h1>")
        
    # 👇 FILTRADO: Asegurarse de que solo se puede eliminar un estudiante del colegio actual
    estudiante = get_object_or_404(Estudiante, id=estudiante_id, colegio=request.colegio)
    registros = registros_academicos(estudiante)
    if registros:
        # Borrarlo se llevaría sus notas, asistencia y observador (y con ellos los certificados y el libro final).
        messages.error(request, f"No se eliminó a {escape(estudiante.user.get_full_name())}: ya tiene {registros}. "
                                f"Si salió del colegio, use «Retirar»: deja de salir en listas y planillas, "
                                f"pero sus notas se conservan para certificados y el libro final.")
        return redirect('notas:gestion_estudiantes')
    nombre = estudiante.user.get_full_name()
    estudiante.user.delete()
    messages.success(request, f"Estudiante '{escape(nombre)}' eliminado (no tenía notas ni registros).")
    return redirect('notas:gestion_estudiantes')


def registros_academicos(estudiante):
    """Texto con lo que se perdería al borrar al estudiante ('' si no tiene nada)."""
    from ..models import Asistencia, Calificacion, Observacion
    partes = []
    for modelo, nombre in ((Calificacion, 'nota(s)'), (Asistencia, 'registro(s) de asistencia'),
                           (Observacion, 'anotación(es) en el observador')):
        n = modelo.objects.filter(estudiante=estudiante).count()
        if n:
            partes.append(f'{n} {nombre}')
    try:
        from certificados.models import CalificacionHistorica
        n = CalificacionHistorica.objects.filter(estudiante=estudiante).count()
        if n:
            partes.append(f'{n} nota(s) de años anteriores')
    except (ImportError, Exception):
        pass
    return ', '.join(partes)


@user_passes_test(es_personal_admin)
@require_POST
def retirar_estudiante_vista(request, estudiante_id):
    """Retiro (traslado, deserción…): se inactiva con fecha y motivo; nada se borra."""
    if not request.colegio:
        return HttpResponseNotFound("<h1>Colegio no configurado</h1>")
    estudiante = get_object_or_404(Estudiante, id=estudiante_id, colegio=request.colegio)
    from datetime import date
    try:
        fecha = date.fromisoformat(request.POST.get('fecha_retiro') or '')
    except ValueError:
        fecha = timezone.localdate()
    motivo = request.POST.get('motivo_retiro') or 'OTRO'
    if motivo not in dict(Estudiante.MOTIVOS_RETIRO):
        motivo = 'OTRO'
    estudiante.is_active = False
    estudiante.fecha_retiro = fecha
    estudiante.motivo_retiro = motivo
    estudiante.nota_retiro = ' '.join((request.POST.get('nota_retiro') or '').split())[:300]
    estudiante.save(update_fields=['is_active', 'fecha_retiro', 'motivo_retiro', 'nota_retiro'])
    messages.success(request, f"{escape(estudiante.user.get_full_name())} quedó retirado(a) el {fecha:%d/%m/%Y}. "
                              f"Sus notas se conservan; lo encuentra en «Retirados».")
    return redirect(request.POST.get('volver') or 'notas:gestion_estudiantes')


@user_passes_test(es_personal_admin)
@require_POST
def reintegrar_estudiante_vista(request, estudiante_id):
    if not request.colegio:
        return HttpResponseNotFound("<h1>Colegio no configurado</h1>")
    estudiante = get_object_or_404(Estudiante, id=estudiante_id, colegio=request.colegio)
    estudiante.is_active = True
    estudiante.fecha_retiro = None
    estudiante.motivo_retiro = ''
    estudiante.nota_retiro = ''
    estudiante.save(update_fields=['is_active', 'fecha_retiro', 'motivo_retiro', 'nota_retiro'])
    messages.success(request, f"{escape(estudiante.user.get_full_name())} volvió a quedar activo(a)"
                              f"{' en ' + escape(estudiante.curso.nombre) if estudiante.curso else ''}.")
    return redirect('notas:gestion_estudiantes')
