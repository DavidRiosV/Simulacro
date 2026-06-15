from django.urls import path
from . import views

urlpatterns = [
    path('', views.index_view, name='index'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('registro/entrenador/', views.registro_entrenador_view, name='registro_entrenador'),
    path('registro/cliente/', views.registro_cliente_view, name='registro_cliente'),
    path('rutina/', views.rutina_lista_view, name='rutina_lista'),
    path('rutina/crear/', views.rutina_crear_view, name='rutina_crear'),
    path('rutina/editar/<int:rutina_id>/', views.rutina_editar_view, name='rutina_editar'),
    path('rutina/eliminar/<int:rutina_id>/', views.rutina_eliminar_view, name='rutina_eliminar'),
    path('mis-clientes/', views.mis_clientes_view, name='mis_clientes'),
    path('rutina/buscar/', views.rutina_buscar_view, name='rutina_buscar'),
]