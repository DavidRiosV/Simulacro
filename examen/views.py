from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from .forms import LoginForm, RegistroEntrenadorForm, RegistroClienteForm,RutinaForm
from django.contrib.auth.models import Group
from django.contrib.auth.decorators import login_required
from .models import ClienteGimnasio,Rutina,TipoEjercicio,Usuario
from .forms import BusquedaAvanzadaForm
from django.db.models import Q

def login_view(request):
    datosFormulario = None
    if request.method == "POST":
        datosFormulario = request.POST

    formulario = LoginForm(datosFormulario)

    if request.method == "POST":
        if formulario.is_valid():
            username = formulario.cleaned_data.get('username')
            password = formulario.cleaned_data.get('password')
            usuario = authenticate(request, username=username, password=password)
            if usuario is not None:
                login(request, usuario)
                messages.success(request, "Has iniciado sesión correctamente")
                return redirect('index')
            else:
                messages.error(request, "Usuario o contraseña incorrectos")

    return render(request, 'login.html', {"formulario": formulario})


def logout_view(request):
    logout(request)
    messages.success(request, "Has cerrado sesión correctamente")
    return redirect('login')


def registro_entrenador_view(request):
    datosFormulario = None
    if request.method == "POST":
        datosFormulario = request.POST

    formulario = RegistroEntrenadorForm(datosFormulario)

    if request.method == "POST":
        if formulario.is_valid():
            usuario = formulario.save()
            grupo, _ = Group.objects.get_or_create(name='Entrenadores')
            usuario.groups.add(grupo)
            messages.success(request, "Entrenador registrado correctamente")
            return redirect('login')

    return render(request, 'registro_entrenador.html', {"formulario": formulario})


def registro_cliente_view(request):
    datosFormulario = None
    if request.method == "POST":
        datosFormulario = request.POST

    formulario = RegistroClienteForm(datosFormulario)

    if request.method == "POST":
        if formulario.is_valid():
            usuario = formulario.save()
            grupo, _ = Group.objects.get_or_create(name='Clientes')
            usuario.groups.add(grupo)
            # Creamos automaticamente el ClienteGimnasio asociado al usuario
            ClienteGimnasio.objects.create(
                nombre=usuario.username,
                usuario=usuario
            )
            messages.success(request, "Cliente registrado correctamente")
            return redirect('login')

    return render(request, 'registro_cliente.html', {"formulario": formulario})


def index_view(request):
    return render(request, 'index.html')

@login_required
def rutina_crear_view(request):
    datosFormulario = None
    if request.method == "POST":
        datosFormulario = request.POST

    formulario = RutinaForm(datosFormulario)

    if request.method == "POST":
        if formulario.is_valid():
            # Guardamos sin commit para poder asignar el entrenador
            rutina = formulario.save(commit=False)
            # Asignamos automaticamente el entrenador responsable
            rutina.entrenador_responsable = request.user
            rutina.save()
            # Guardamos las relaciones ManyToMany de clientegimnasio
            formulario.save_m2m()
            messages.success(request, 'Rutina creada correctamente')
            return redirect('rutina_lista')

    return render(request, 'rutina_crear.html', {"formulario": formulario})


@login_required
def rutina_lista_view(request):
    # El entrenador solo ve sus rutina
    if request.user.groups.all()[0].name == 'Entrenadores':
        rutina = Rutina.objects.filter(
            entrenador_responsable=request.user
        )
    # El cliente solo ve las rutina de sus clientes
    else:
        rutina = Rutina.objects.filter(
            clientes__usuario=request.user
        ).distinct()

    return render(request, 'rutina_lista.html', {"rutina": rutina})


@login_required
def rutina_editar_view(request, rutina_id):
    rutina = Rutina.objects.get(id=rutina_id)

    # Solo el entrenador responsable puede editar
    if rutina.entrenador_responsable != request.user:
        messages.error(request, 'No tienes permiso para editar esta rutina')
        return redirect('rutina_lista')

    datosFormulario = None
    if request.method == "POST":
        datosFormulario = request.POST

    formulario = RutinaForm(datosFormulario, instance=rutina)

    if request.method == "POST":
        if formulario.is_valid():
            formulario.save()
            messages.success(request, 'Intervención editada correctamente')
            return redirect('rutina_lista')

    return render(request, 'rutina_editar.html', {
        "formulario": formulario,
        "rutina": rutina
    })


@login_required
def rutina_eliminar_view(request, rutina_id):
    rutina = Rutina.objects.get(id=rutina_id)

    # Solo el entrenador responsable puede eliminar
    if rutina.entrenador_responsable != request.user:
        messages.error(request, 'No tienes permiso para eliminar esta rutina')
        return redirect('rutina_lista')

    try:
        rutina.delete()
        messages.success(request, 'Rutina eliminada correctamente')
    except:
        messages.error(request, 'No se pudo eliminar la rutina')

    return redirect('rutina_lista')


@login_required
def mis_clientes_view(request):
    clientes = ClienteGimnasio.objects.filter(usuario=request.user)
    return render(request, 'mis_clientes.html', {"clientes": clientes})


@login_required
def rutina_buscar_view(request):

    if len(request.GET) > 0:
        formulario = BusquedaAvanzadaForm(request.GET)

        if formulario.is_valid():
            texto = formulario.cleaned_data.get('texto')
            fecha_desde = formulario.cleaned_data.get('fecha_desde')
            fecha_hasta = formulario.cleaned_data.get('fecha_hasta')
            clientes = formulario.cleaned_data.get('clientes')
            solo_no_completadas = formulario.cleaned_data.get('solo_no_completadas')

            # Restriccion de seguridad segun rol
            if request.user.groups.all()[0].name == 'Entrenadores':
                QSrutinaes = Rutina.objects.filter(
                    entrenador_responsable=request.user
                )
            else:
                QSrutinaes = Rutina.objects.filter(
                    clientes__usuario=request.user
                ).distinct()

            # Filtro por texto
            if texto:
                QSrutinaes = QSrutinaes.filter(
                    Q(nombre__contains=texto) | Q(descripcion__contains=texto)
                )

            # Filtro por fecha desde
            if fecha_desde:
                QSrutinaes = QSrutinaes.filter(
                    fecha_inicio__gte=fecha_desde
                )

            # Filtro por fecha hasta
            if fecha_hasta:
                QSrutinaes = QSrutinaes.filter(
                    fecha_inicio__lte=fecha_hasta
                )

            # Filtro por clientes
            if clientes:
                QSrutinaes = QSrutinaes.filter(
                    clientes__in=clientes
                ).distinct()

            # Filtro por no completadas
            if solo_no_completadas:
                QSrutinaes = QSrutinaes.filter(
                    completada=False
                )

            rutinaes = QSrutinaes.all()

            return render(request, 'rutina_buscar.html', {
                "formulario": formulario,
                "rutinaes": rutinaes
            })

    else:
        formulario = BusquedaAvanzadaForm(None)

    return render(request, 'rutina_buscar.html', {"formulario": formulario})