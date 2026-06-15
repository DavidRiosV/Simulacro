from django.contrib import admin
from .models import Usuario, Rutina, ClienteGimnasio, TipoEjercicio

admin.site.register(Usuario)
admin.site.register(Rutina)
admin.site.register(ClienteGimnasio)
admin.site.register(TipoEjercicio)