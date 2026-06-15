from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Usuario,Rutina, ClienteGimnasio, TipoEjercicio
import datetime

class LoginForm(forms.Form):
    username = forms.CharField(
        label="Usuario",
        required=True
    )
    password = forms.CharField(
        label="Contraseña",
        required=True,
        widget=forms.PasswordInput()
    )

class RegistroEntrenadorForm(UserCreationForm):
    numero_certificado = forms.CharField(
        label="Número de Colegiado",
        required=True,
        max_length=50
    )

    class Meta:
        model = Usuario
        fields = ['username', 'email', 'numero_certificado', 'password1', 'password2']

class RegistroClienteForm(UserCreationForm):

    class Meta:
        model = Usuario
        fields = ['username', 'email', 'password1', 'password2']

class RutinaForm(forms.ModelForm):

    class Meta:
        model = Rutina
        fields = [
            'nombre',
            'descripcion',
            'tipo_ejercicio',
            'clientes',
            'duracion',
            'fecha_inicio',
            'fecha_fin',
            'completada',
        ]
        # No incluimos entrenador_responsable porque se asigna automaticamente
        widgets = {
            'fecha_inicio': forms.SelectDateWidget(),
            'fecha_fin': forms.SelectDateWidget(),
            'descripcion': forms.Textarea(),
        }

    def clean(self):
        super().clean()

        nombre = self.cleaned_data.get('nombre')
        descripcion = self.cleaned_data.get('descripcion')
        tipo_ejercicio = self.cleaned_data.get('tipo_ejercicio')
        clientes = self.cleaned_data.get('clientes')
        duracion = self.cleaned_data.get('duracion')
        fecha_inicio = self.cleaned_data.get('fecha_inicio')
        fecha_fin = self.cleaned_data.get('fecha_fin')

        # Validacion 1: Nombre unico
        rutinaNombre = Rutina.objects.filter(nombre=nombre).first()
        if rutinaNombre is not None:
            # Controlamos que en edicion no de error si el nombre es el mismo
            if self.instance is None or rutinaNombre.id != self.instance.id:
                self.add_error('nombre', 'Ya existe una rutina con ese nombre')

        # Validacion 2: Descripcion minimo 80 caracteres
        if descripcion and len(descripcion) < 80:
            self.add_error('descripcion', 'La descripción debe tener al menos 80 caracteres')

        # Validacion 3: Tipo de ejercicio apto para principiantes
        if tipo_ejercicio and not tipo_ejercicio.apto_para_principiantes:
            self.add_error('tipo_ejercicio', 'El tipo_ejercicio no es apto para principiantes')

        # Validacion 4: Duracion mayor 0 
        if duracion is not None:
            if duracion <= 0 :
                self.add_error('duracion', 'El tiempo de duracion debe ser mayor de 0')

        # Validacion 5: fecha_programada menor que fecha_fin_recuperacion
        if fecha_inicio and fecha_fin:
            if fecha_inicio >= fecha_fin:
                self.add_error('fecha_inicio', 'La fecha de inicip debe ser anterior a la fecha de fin')

        # Validacion 6: fecha_fin_recuperacion igual o posterior a hoy
        if fecha_fin:
            if fecha_fin < datetime.date.today():
                self.add_error('fecha_fin', 'La fecha de fin debe ser igual o posterior a hoy')

        return self.cleaned_data
    
class BusquedaAvanzadaForm(forms.Form):

    texto = forms.CharField(
        label="Texto en nombre o descripción",
        required=False
    )

    fecha_desde = forms.DateField(
        label="Fecha programada desde",
        required=False,
        widget=forms.SelectDateWidget(years=range(2020, 2030))
    )

    fecha_hasta = forms.DateField(
        label="Fecha programada hasta",
        required=False,
        widget=forms.SelectDateWidget(years=range(2020, 2030))
    )

    tipo_ejercicio = forms.IntegerField(
        label="El tipo de ejercicio mayor a",
        required=False
    )

    clientes = forms.ModelMultipleChoiceField(
        queryset=ClienteGimnasio.objects.all(),
        label="ClienteGimnasio",
        required=False,
        widget=forms.CheckboxSelectMultiple()
    )

    solo_no_completadas = forms.BooleanField(
        label="Solo rutinas no completadas",
        required=False
    )

    def clean(self):
        super().clean()

        texto = self.cleaned_data.get('texto')
        fecha_desde = self.cleaned_data.get('fecha_desde')
        fecha_hasta = self.cleaned_data.get('fecha_hasta')
        tipo_ejercicio = self.cleaned_data.get('tipo_ejercicio')
        clientes = self.cleaned_data.get('clientes')
        solo_no_completadas = self.cleaned_data.get('solo_no_completadas')

        # Validacion: al menos un campo relleno
        if (not texto and
            not fecha_desde and
            not fecha_hasta and
            not clientes and
            not solo_no_completadas):
            self.add_error('texto', 'Debes introducir al menos un valor para buscar')

        # Validacion: fecha hasta mayor que fecha desde
        if fecha_desde and fecha_hasta:
            if fecha_hasta < fecha_desde:
                self.add_error('fecha_hasta', 'La fecha hasta debe ser mayor que la fecha desde')

        return self.cleaned_data