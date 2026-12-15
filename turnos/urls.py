from django.urls import path
from . import views

app_name = 'turnos'

urlpatterns = [
    path('seleccionar_paciente/', views.seleccionar_paciente, name='seleccionar_paciente'),
    path('seleccionar_medico/', views.seleccionar_medico, name='seleccionar_medico'),
    path('ver_disponibilidad/', views.ver_disponibilidad, name='ver_disponibilidad'),
    path('reservar_turno/', views.reservar_turno, name='reservar_turno'),
    path('turno/<int:turno_id>/ausente/', views.marcar_ausente, name='marcar_ausente'),
    path('eliminar_turno/<int:turno_id>/', views.eliminar_turno, name='eliminar_turno'),
    path('crear-sobreturno/', views.crear_sobreturno, name='crear_sobreturno'),
    path('eliminar-sobreturno/<int:sobreturno_id>/', views.eliminar_sobreturno, name='eliminar_sobreturno'),
      path(
        'buscar-turnos-dni/',
        views.buscar_turnos_por_dni,
        name='buscar_turnos_por_dni'
    ),
    path(
    'historial-turno/<int:turno_id>/',
    views.historial_turno,
    name='historial_turno'
),
    path(
    'historial-turnos-medico/',
    views.historial_turnos_medico,
    name='historial_turnos_medico'
),
    path('agenda-rapida/', views.agenda_rapida, name='agenda_rapida'),
    path('cargar-agenda-medico/', views.cargar_agenda_medico, name='cargar_agenda_medico'),
    path('validar-agenda/', views.validar_agenda, name='validar_agenda'),
    path('agenda-mensual/', views.agenda_mensual_medico, name='agenda_mensual_medico'),
    path('seleccionar-medico-consulta/', views.seleccionar_medico_consulta, name='seleccionar_medico_consulta'),
    path('excepcion/', views.crear_excepcion, name='crear_excepcion'),
    path('excepciones/', views.lista_excepciones, name='lista_excepciones'),
    path('excepciones-detalle/', views.excepciones_detalle, name='excepciones_detalle'),
    path('disponibilidad-consulta/', views.ver_disponibilidad_consulta, name='disponibilidad_consulta'),
    path('tablero-consultorios/', views.tablero_consultorios, name='tablero_consultorios'),
    path(
    'consultar-consultorios-disponibles/',
    views.consultar_consultorios_disponibles,
    name='consultar_consultorios'
),
    path("mis-turnos-medico/", views.mis_turnos_medico, name="mis_turnos_medico"),
    path(
    'previsualizar-excepcion/',
    views.previsualizar_excepcion,
    name='previsualizar_excepcion'
),
    path(
    'agenda-del-dia/',
    views.agenda_del_dia,
    name='agenda_del_dia'
),

path(
        'confirmar-turno/<int:turno_id>/',
        views.confirmar_turno,
        name='confirmar_turno'
    ),
    path(
        'cancelar-turno-listado/<int:turno_id>/',
        views.cancelar_turno_listado,
        name='cancelar_turno_listado'
    ),
]
