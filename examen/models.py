from django.contrib.auth.models import AbstractUser
from django.db import models

class Usuario(AbstractUser):
    numero_certificado = models.CharField(
        max_length=50, 
        blank=True, 
        null=True
    )

    def __str__(self):
        return self.username

class TipoEjercicio(models.Model):
    nombre = models.CharField(max_length=100)
    apto_para_principiantes = models.BooleanField()
    
    def __str__(self):
        return self.nombre
    

class ClienteGimnasio (models.Model):
    nombre = models.CharField(max_length=100)
    usuario = models.ForeignKey(Usuario,on_delete=models.CASCADE,related_name='clientes_gimnasio')
    
    def __str__(self):
        return self.nombre
    
class Rutina(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField()
    tipo_ejercicio = models.ForeignKey(TipoEjercicio, on_delete=models.CASCADE)
    clientes = models.ManyToManyField('ClienteGimnasio')
    duracion = models.IntegerField()
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField()
    completada = models.BooleanField(default=False)
    entrenador_responsable = models.ForeignKey('Usuario', on_delete=models.CASCADE)
    
    def __str__(self):
        return self.nombre