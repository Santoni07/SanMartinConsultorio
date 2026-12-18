from django.urls import path
from . import views

urlpatterns = [

    # ==========================================
    # ATENCIÓN MÉDICA
    # ==========================================

    path(
        'buscar/',
        views.buscar_paciente_consulta,
        name='buscar_paciente_consulta'
    ),

    path(
        'consulta/<int:turno_id>/',
        views.cargar_consulta_paciente,
        name='cargar_consulta_paciente'
    ),

    # ==========================================
    # HISTORIA CLÍNICA
    # ==========================================

    path(
        'historia/<int:paciente_id>/',
        views.ver_historia_clinica,
        name='ver_historia_clinica'
    ),

    path(
        'buscar-por-dni/',
        views.buscar_historia_por_dni,
        name='buscar_historia_por_dni'
    ),

    path(
        'detalle-consulta/<int:consulta_id>/',
        views.detalle_consulta,
        name='detalle_consulta'
    ),

    # ==========================================
    # ANTECEDENTES MÉDICOS
    # ==========================================

    path(
        'antecedentes/',
        views.buscar_antecedentes_por_dni,
        name='buscar_antecedentes_por_dni'
    ),

    # ==========================================
    # MODIFICACIÓN DE CONSULTAS
    # ==========================================

    path(
        'modificar-consultas/<int:paciente_id>/',
        views.listado_modificar_consultas,
        name='listado_modificar_consultas'
    ),
    
    path(
    'modificar-consulta/<int:consulta_id>/',
    views.modificar_consulta,
    name='modificar_consulta'
),
path(
    'historia/<int:paciente_id>/pdf/',
    views.imprimir_historia_clinica,
    name='imprimir_historia_clinica'
),
]