from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from .models import HistoriaClinica, ConsultaMedica, ModificacionConsultaMedica
from .forms import ConsultaMedicaForm,  ModificarConsultaMedicaForm
from paciente.models import Paciente
from django.db.models import Q
from estudios.models import Estudio
from datetime import date
from turnos.models import Turnos, Sobreturno
from django.contrib import messages
from datetime import date, datetime
from estudios.forms import EstudioForm
from datetime import timedelta
from django.utils import timezone
from django.core.exceptions import PermissionDenied
from django.db import transaction


@login_required
def ver_historia_clinica(request, paciente_id):
    paciente = get_object_or_404(Paciente, id=paciente_id)
    historia, _ = HistoriaClinica.objects.get_or_create(paciente=paciente)

    consultas = historia.consultas.prefetch_related('estudios').order_by('-fecha')
    print("CONSULTAS:", consultas)

    for consulta in consultas:
        print("Consulta fecha:", consulta.fecha)
        estudios_por_fecha = Estudio.objects.filter(
            paciente=paciente,
            consulta__isnull=True,
            fecha=consulta.fecha
        )
        print("Estudios encontrados:", estudios_por_fecha)
    for consulta in consultas:
        # Estudios vinculados directamente
        estudios_fk = consulta.estudios.all()

        # Estudios sin FK pero misma fecha
        estudios_por_fecha = Estudio.objects.filter(
            paciente=paciente,
            consulta__isnull=True,
            fecha__year=consulta.fecha.year,
            fecha__month=consulta.fecha.month,
            fecha__day=consulta.fecha.day
        )

        # Unificamos ambos
        consulta.estudios_combinados = list(estudios_fk) + list(estudios_por_fecha)

    # Estudios generales (no coinciden con ninguna consulta)
    fechas_consultas = [c.fecha for c in consultas]

    estudios_generales = Estudio.objects.filter(
        paciente=paciente,
        consulta__isnull=True
    ).exclude(
        fecha__in=fechas_consultas
    )

    return render(request, 'historial/buscar_historia_dni.html', {
        'paciente': paciente,
        'historia': historia,
        'consultas': consultas,
        'estudios_generales': estudios_generales,
        'dni': request.GET.get('dni')
    })

@login_required
def buscar_paciente_consulta(request):

    # ======================================================
    # PARÁMETROS DE BÚSQUEDA
    # ======================================================

    query = request.GET.get('q', '').strip()
    tipo = request.GET.get('tipo', '').strip()

    turnos = []


    # ======================================================
    # BUSCAR PACIENTES
    # ======================================================

    if query:

        # --------------------------------------------------
        # BÚSQUEDA POR DNI
        # --------------------------------------------------

        if tipo == 'dni':

            pacientes = Paciente.objects.filter(
                dni__icontains=query
            )


        # --------------------------------------------------
        # BÚSQUEDA POR NOMBRE
        # --------------------------------------------------

        elif tipo == 'nombre':

            pacientes = Paciente.objects.filter(
                nombre__icontains=query
            )


        # --------------------------------------------------
        # BÚSQUEDA POR APELLIDO
        # --------------------------------------------------

        elif tipo == 'apellido':

            pacientes = Paciente.objects.filter(
                apellido__icontains=query
            )


        # --------------------------------------------------
        # COMPATIBILIDAD CON BÚSQUEDA ANTERIOR
        # --------------------------------------------------
        # Si por algún motivo no viene "tipo",
        # busca en los tres campos como hacía antes.

        else:

            pacientes = Paciente.objects.filter(
                Q(nombre__icontains=query) |
                Q(apellido__icontains=query) |
                Q(dni__icontains=query)
            )


        # ==================================================
        # FECHA Y HORA ACTUAL
        # ==================================================

        hoy = date.today()
        ahora = datetime.now().time()


        # ==================================================
        # TURNOS NORMALES
        # ==================================================

        turnos_normales = Turnos.objects.filter(
            paciente__in=pacientes,
            fecha=hoy
        ).select_related(
            'paciente'
        ).order_by(
            'hora'
        )


        # ==================================================
        # SOBRETURNOS
        # ==================================================

        sobreturnos = Sobreturno.objects.filter(
            paciente__in=pacientes,
            fecha=hoy
        ).select_related(
            'paciente'
        ).order_by(
            'hora'
        )


        # ==================================================
        # IDENTIFICAR TIPO DE TURNO
        # ==================================================

        for turno in turnos_normales:
            turno.tipo_turno = 'NORMAL'


        for sobreturno in sobreturnos:
            sobreturno.tipo_turno = 'SOBRETURNO'


        # ==================================================
        # UNIFICAR TURNOS
        # ==================================================

        turnos = (
            list(turnos_normales)
            +
            list(sobreturnos)
        )


        # ==================================================
        # ORDENAR POR HORA
        # ==================================================

        turnos.sort(
            key=lambda x: x.hora
        )


        # ==================================================
        # DETECTAR PRÓXIMO TURNO PENDIENTE
        # ==================================================

        turnos_futuros = [

            turno

            for turno in turnos

            if (
                turno.hora >= ahora
                and
                turno.estado == 'PENDIENTE'
            )

        ]


        turno_proximo = (
            turnos_futuros[0]
            if turnos_futuros
            else None
        )


        # ==================================================
        # MARCAR TURNO ACTUAL
        # ==================================================

        for turno in turnos:

            turno.es_actual = (
                turno == turno_proximo
            )


    # ======================================================
    # RENDER
    # ======================================================

    return render(
        request,
        'historial/buscar_paciente_consulta.html',
        {
            'turnos': turnos,
            'query': query,
            'tipo': tipo,
        }
    )

@login_required
@transaction.atomic
def cargar_consulta_paciente(request, turno_id):

    # ==================================================
    # BUSCAR TURNO O SOBRETURNO
    # ==================================================

    turno = Turnos.objects.filter(id=turno_id).first()
    es_sobreturno = False

    if not turno:

        turno = Sobreturno.objects.filter(
            id=turno_id
        ).first()

        es_sobreturno = True

    if not turno:

        messages.error(
            request,
            "El turno no existe."
        )

        return redirect('buscar_paciente_consulta')

    paciente = turno.paciente

    # ==================================================
    # OBTENER HISTORIA CLÍNICA
    # ==================================================

    historia, _ = HistoriaClinica.objects.get_or_create(
        paciente=paciente
    )

    # ==================================================
    # BLOQUEO DE HISTORIA CLÍNICA
    # Evitar modificaciones simultáneas
    # ==================================================

    if request.method == 'POST':

        historia = HistoriaClinica.objects.select_for_update().get(
            id=historia.id
        )

        turno.refresh_from_db()

    consultas = historia.consultas.order_by(
        '-fecha',
        '-id'
    )

    hoy = timezone.localdate()

    # ==================================================
    # VALIDAR FECHA DEL TURNO
    # ==================================================

    if turno.fecha != hoy:

        messages.error(
            request,
            "Este turno no corresponde al día de hoy."
        )

        return redirect('buscar_paciente_consulta')

    # ==================================================
    # BUSCAR CONSULTA EXISTENTE
    # ==================================================

    consulta_existente = getattr(
        turno,
        'consulta',
        None
    )

    # ==================================================
    # NUEVO - PROTEGER CONSULTAS EXISTENTES
    # ==================================================

    if request.method == 'POST':

        medico = getattr(
            request.user,
            'medico',
            None
        )

        if not medico:

            raise PermissionDenied

        if consulta_existente:

            # VALIDAR MÉDICO RESPONSABLE

            if consulta_existente.medico_id != medico.id:

                raise PermissionDenied

            # IMPEDIR MODIFICACIÓN DE CONSULTAS FINALIZADAS

            if consulta_existente.estado == 'FINALIZADA':

                messages.warning(
                    request,
                    'La consulta ya fue finalizada. '
                    'Utilice la opción Modificación de consultas.'
                )

                return redirect(
                    'listado_modificar_consultas',
                    paciente_id=paciente.id
                )

    # ==================================================
    # VALIDAR ESTADO DEL TURNO
    # ==================================================

    if turno.estado != 'PENDIENTE' and not consulta_existente:

        messages.warning(
            request,
            "Este turno ya fue cerrado."
        )

        return redirect('buscar_paciente_consulta')

    # ==================================================
    # PROCESAR FORMULARIO
    # ==================================================

    if request.method == 'POST':

        form = ConsultaMedicaForm(
            request.POST,
            instance=consulta_existente
        )

        guardar_parcial = "guardar_parcial" in request.POST
        finalizar_consulta = "finalizar_consulta" in request.POST

        # VALIDAR ACCIÓN SOLICITADA

        if guardar_parcial == finalizar_consulta:

            messages.error(
                request,
                'La acción solicitada no es válida.'
            )

            return redirect(
                'cargar_consulta_paciente',
                turno_id=turno.id
            )

        # ==================================================
        # GUARDADO PARCIAL
        # ==================================================

        if guardar_parcial:

            form.fields["diagnostico"].required = False
            form.fields["tratamiento"].required = False

        # ==================================================
        # VALIDAR FORMULARIO
        # ==================================================

        if form.is_valid():

            consulta = form.save(commit=False)

            # ==============================================
            # ACTUALIZAR ANTECEDENTES MÉDICOS
            # ==============================================

            historia.antecedentes_patologicos = request.POST.get(
                'antecedentes_patologicos'
            )

            historia.antecedentes_alergicos = request.POST.get(
                'antecedentes_alergicos'
            )

            historia.antecedentes_toxicos = request.POST.get(
                'antecedentes_toxicos'
            )

            historia.antecedentes_quirurgicos = request.POST.get(
                'antecedentes_quirurgicos'
            )

            historia.medicacion_base = request.POST.get(
                'medicacion_base'
            )

            historia.save()

            # ==============================================
            # DATOS DE LA CONSULTA
            # ==============================================

            consulta.historia_clinica = historia
            consulta.medico = medico
            consulta.fecha = turno.fecha

            # ==============================================
            # ASOCIAR TURNO O SOBRETURNO
            # ==============================================

            if es_sobreturno:

                consulta.sobreturno = turno

            else:

                consulta.turno = turno

            # ==============================================
            # GUARDAR CONSULTA COMO BORRADOR
            # ==============================================

            if guardar_parcial:

                consulta.estado = 'BORRADOR'

                consulta.save()

                messages.success(
                    request,
                    "CONSULTA_GUARDADA"
                )

            # ==============================================
            # FINALIZAR CONSULTA
            # ==============================================

            elif finalizar_consulta:

                consulta.estado = 'FINALIZADA'

                consulta.save()

                turno.estado = 'ATENDIDO'

                turno.save()

                messages.success(
                    request,
                    "CONSULTA_FINALIZADA"
                )

            return redirect(
                'cargar_consulta_paciente',
                turno_id=turno.id
            )

        else:

            messages.error(
                request,
                'Verifique los datos ingresados en la consulta.'
            )

    # ==================================================
    # CARGAR FORMULARIO - GET
    # ==================================================

    else:

        if consulta_existente:

            form = ConsultaMedicaForm(
                instance=consulta_existente
            )

        else:

            consulta_nueva = ConsultaMedica(
                fecha=turno.fecha
            )

            form = ConsultaMedicaForm(
                instance=consulta_nueva
            )

    # ==================================================
    # BLOQUEAR CAMPOS DE CONSULTAS FINALIZADAS
    # ==================================================

    if (
        consulta_existente
        and consulta_existente.estado == 'FINALIZADA'
    ):

        for field in form.fields.values():

            field.disabled = True

    # ==================================================
    # FORMULARIO DE ESTUDIOS
    # ==================================================

    estudio_form = EstudioForm(
        paciente=paciente
    )

    estudios = paciente.estudios.all().order_by(
        '-fecha'
    )

    # ==================================================
    # RECUPERAR MODAL
    # ==================================================

    modal = request.session.pop(
        'mostrar_modal',
        None
    )

    # ==================================================
    # RENDER
    # ==================================================

    return render(
        request,
        'historial/cargar_consulta.html',
        {
            'form': form,
            'historia': historia,
            'modal': modal,
            'estudios': estudios,
            'paciente': paciente,
            'turno': turno,
            'consultas': consultas,
            'consulta': consulta_existente,
            'estudio_form': estudio_form,
            'es_sobreturno': es_sobreturno,
        }
    )


   
@login_required
def buscar_historia_por_dni(request):

    # ======================================================
    # PARÁMETROS DE BÚSQUEDA
    # ======================================================

    tipo = request.GET.get('tipo', 'dni')
    q = request.GET.get('q', '').strip()

    mes = request.GET.get('mes')
    anio = request.GET.get('anio')

    paciente = None
    pacientes_encontrados = None
    historia = None
    consultas = []
    estudios_generales = []


    # ======================================================
    # BUSCAR PACIENTE
    # ======================================================

    if q:

        # --------------------------------------------------
        # BÚSQUEDA POR DNI
        # --------------------------------------------------

        if tipo == 'dni':

            try:
                paciente = Paciente.objects.get(dni=q)

            except Paciente.DoesNotExist:
                paciente = None


        # --------------------------------------------------
        # BÚSQUEDA POR NOMBRE
        # --------------------------------------------------

        elif tipo == 'nombre':

            pacientes = Paciente.objects.filter(
                nombre__icontains=q
            ).order_by(
                'apellido',
                'nombre'
            )

            cantidad = pacientes.count()

            if cantidad == 1:

                paciente = pacientes.first()

            elif cantidad > 1:

                pacientes_encontrados = pacientes


        # --------------------------------------------------
        # BÚSQUEDA POR APELLIDO
        # --------------------------------------------------

        elif tipo == 'apellido':

            pacientes = Paciente.objects.filter(
                apellido__icontains=q
            ).order_by(
                'apellido',
                'nombre'
            )

            cantidad = pacientes.count()

            if cantidad == 1:

                paciente = pacientes.first()

            elif cantidad > 1:

                pacientes_encontrados = pacientes


    # ======================================================
    # SI ENCONTRAMOS UN PACIENTE
    # ======================================================

    if paciente:

        historia = HistoriaClinica.objects.filter(
            paciente=paciente
        ).first()


        # ==================================================
        # CONSULTAS
        # ==================================================

        if historia:

            consultas = historia.consultas.prefetch_related(
                'estudios'
            )


            # ----------------------------------------------
            # FILTRO POR MES
            # ----------------------------------------------

            if mes:

                consultas = consultas.filter(
                    fecha__month=mes
                )


            # ----------------------------------------------
            # FILTRO POR AÑO
            # ----------------------------------------------

            if anio:

                consultas = consultas.filter(
                    fecha__year=anio
                )


            consultas = consultas.order_by(
                '-fecha'
            )


            # ==================================================
            # ESTUDIOS ASOCIADOS A CADA CONSULTA
            # ==================================================

            for consulta in consultas:

                estudios_fk = consulta.estudios.all()

                estudios_por_fecha = Estudio.objects.filter(
                    paciente=paciente,
                    consulta__isnull=True,
                    fecha=consulta.fecha
                )

                consulta.estudios_combinados = (
                    list(estudios_fk)
                    +
                    list(estudios_por_fecha)
                )


            # ==================================================
            # ESTUDIOS GENERALES
            # ==================================================

            fechas_consultas = [
                c.fecha
                for c in consultas
            ]


            estudios_generales = Estudio.objects.filter(
                paciente=paciente,
                consulta__isnull=True
            ).exclude(
                fecha__in=fechas_consultas
            )


    # ======================================================
    # RENDER
    # ======================================================

    return render(
        request,
        'historial/buscar_historia_dni.html',
        {
            'tipo': tipo,
            'q': q,

            # Lo dejamos también por compatibilidad
            # con partes antiguas del template
            'dni': paciente.dni if paciente else None,

            'paciente': paciente,
            'pacientes_encontrados': pacientes_encontrados,

            'historia': historia,
            'consultas': consultas,
            'estudios_generales': estudios_generales,

            'mes': mes,
            'anio': anio,
        }
    )
    
@login_required
def detalle_consulta(request, consulta_id):
    consulta = get_object_or_404(ConsultaMedica, id=consulta_id)

    estudios = consulta.estudios.all()

    return render(request, "historial/detalle_consulta.html", {
        "consulta": consulta,
        "estudios": estudios,
    })

from django.http import HttpResponse   

def buscar_antecedentes_por_dni(request):

    paciente = None
    historia = None
    mensaje = None

    # ==========================================
    # GUARDAR
    # ==========================================

    if request.method == "POST":

        dni = request.POST.get("dni")

        try:

            paciente = Paciente.objects.get(dni=dni)

            historia = paciente.historiaclinica

            historia.antecedentes_patologicos = request.POST.get(
                "antecedentes_patologicos"
            )

            historia.antecedentes_alergicos = request.POST.get(
                "antecedentes_alergicos"
            )

            historia.antecedentes_toxicos = request.POST.get(
                "antecedentes_toxicos"
            )

            historia.antecedentes_quirurgicos = request.POST.get(
                "antecedentes_quirurgicos"
            )

            historia.medicacion_base = request.POST.get(
                "medicacion_base"
            )

            historia.save()

            messages.success(
                request,
                "Antecedentes actualizados correctamente."
            )

        except Paciente.DoesNotExist:

            mensaje = "Paciente inexistente."

        except HistoriaClinica.DoesNotExist:

            mensaje = "El paciente no posee Historia Clínica."

    # ==========================================
    # BUSCAR
    # ==========================================

    dni = request.GET.get("dni")

    if request.method == "POST":
        dni = request.POST.get("dni")

    if dni:

        try:

            paciente = Paciente.objects.get(dni=dni)

            historia = paciente.historiaclinica

        except Paciente.DoesNotExist:

            mensaje = "No existe un paciente con ese DNI."

        except HistoriaClinica.DoesNotExist:

            mensaje = "El paciente no posee Historia Clínica."

    return render(
        request,
        "historial/buscar_antecedentes_por_dni.html",
        {
            "paciente": paciente,
            "historia": historia,
            "mensaje": mensaje,
            "dni": dni,
        },
    )
    
def motivo_bloqueo_consulta(consulta, medico, ultima_consulta_id):

        if consulta.estado != 'FINALIZADA':
            return 'Consulta no finalizada'

        if consulta.id != ultima_consulta_id:
            return 'No es la última consulta'

        if not medico or consulta.medico_id != medico.id:
            return 'Consulta realizada por otro médico'

        dias_transcurridos = (
            timezone.localdate() - consulta.fecha
        ).days

        if not 0 <= dias_transcurridos <= 30:
            return 'Fuera del plazo de 30 días'

        return


@login_required
def listado_modificar_consultas(request, paciente_id):

    medico = getattr(request.user, 'medico', None)

    if not medico:
        raise PermissionDenied

    paciente = get_object_or_404(
        Paciente,
        id=paciente_id
    )

    historia = HistoriaClinica.objects.filter(
        paciente=paciente
    ).first()

    consultas = []
    hoy = timezone.localdate()

    if historia:

        consultas = list(
            historia.consultas.select_related(
                'medico',
                'turno',
                'sobreturno'
            ).order_by(
                '-fecha',
                '-id'
            )
        )

        # ==========================================
        # IDENTIFICAR ÚLTIMA CONSULTA FINALIZADA
        # ==========================================

        ultima_consulta_id = next(
            (
                consulta.id
                for consulta in consultas
                if consulta.estado == 'FINALIZADA'
            ),
            None
        )

        for consulta in consultas:

            # ======================================
            # PLAZO DE MODIFICACIÓN
            # ======================================

            consulta.dias_transcurridos = (
                hoy - consulta.fecha
            ).days

            consulta.fecha_limite = (
                consulta.fecha + timedelta(days=30)
            )

            # ======================================
            # TURNO O SOBRETURNO
            # ======================================

            if consulta.turno_id:

                consulta.hora_turno = consulta.turno.hora
                consulta.tipo_turno = 'Turno'

            elif consulta.sobreturno_id:

                consulta.hora_turno = consulta.sobreturno.hora
                consulta.tipo_turno = 'Sobreturno'

            else:

                consulta.hora_turno = None
                consulta.tipo_turno = 'Sin turno'

            # ======================================
            # VALIDAR MODIFICACIÓN
            # ======================================

            consulta.motivo_bloqueo = motivo_bloqueo_consulta(
                consulta,
                medico,
                ultima_consulta_id
            )

            consulta.puede_editar = (
                not consulta.motivo_bloqueo
            )

        # ==========================================
        # FILTRAR CONSULTAS HABILITADAS
        # ==========================================

        consultas = [
            consulta
            for consulta in consultas
            if consulta.puede_editar
        ]

    return render(
        request,
        'historial/listado_modificar_consultas.html',
        {
            'paciente': paciente,
            'historia': historia,
            'consultas': consultas,
            'hoy': hoy,
            'consulta_modificada_ok': request.session.pop(
                'consulta_modificada_ok',
                False
            ),
        }
    )




from django import forms
from .models import ConsultaMedica


@login_required
@transaction.atomic
def modificar_consulta(request, consulta_id):

    # ==========================================
    # VALIDAR USUARIO MÉDICO
    # ==========================================

    medico = getattr(request.user, 'medico', None)

    if not medico:
        raise PermissionDenied

    # ==========================================
    # OBTENER CONSULTA E HISTORIA CLÍNICA
    # ==========================================

    consulta = get_object_or_404(
        ConsultaMedica,
        id=consulta_id
    )

    historia = HistoriaClinica.objects.select_for_update().get(
        id=consulta.historia_clinica_id
    )

    consulta = get_object_or_404(
        ConsultaMedica.objects.select_for_update(),
        id=consulta_id,
        historia_clinica=historia
    )

    paciente = historia.paciente

    # ==========================================
    # BUSCAR ÚLTIMA CONSULTA FINALIZADA
    # ==========================================

    ultima_consulta_id = historia.consultas.filter(
        estado='FINALIZADA'
    ).order_by(
        '-fecha',
        '-id'
    ).values_list(
        'id',
        flat=True
    ).first()

    # ==========================================
    # VALIDAR PERMISO DE MODIFICACIÓN
    # ==========================================

    motivo_bloqueo = motivo_bloqueo_consulta(
        consulta,
        medico,
        ultima_consulta_id
    )

    if motivo_bloqueo:

        messages.error(
            request,
            motivo_bloqueo
        )

        return redirect(
            'listado_modificar_consultas',
            paciente_id=paciente.id
        )

    # ==========================================
    # CAMPOS AUTORIZADOS
    # ==========================================

    campos_editables = [
        'motivo',
        'examen_fisico',
        'diagnostico',
        'tratamiento',
        'observaciones',
    ]

    # ==========================================
    # GUARDAR MODIFICACIÓN
    # ==========================================

    if request.method == 'POST':

        datos_anteriores = {
            campo: getattr(consulta, campo)
            for campo in campos_editables
        }

        form = ModificarConsultaMedicaForm(
            request.POST,
            instance=consulta
        )

        if form.is_valid():

            consulta_modificada = form.save(
                commit=False
            )

            datos_modificados = {
                campo: getattr(consulta_modificada, campo)
                for campo in campos_editables
            }

            # ==================================
            # VERIFICAR QUE EXISTAN CAMBIOS
            # ==================================

            if datos_anteriores == datos_modificados:

                messages.info(
                    request,
                    'No se realizaron modificaciones.'
                )

                return redirect(
                    'listado_modificar_consultas',
                    paciente_id=paciente.id
                )

            # ==================================
            # ACTUALIZAR SOLO CAMPOS CLÍNICOS
            # ==================================

            consulta_modificada.save(
                update_fields=campos_editables
            )

            # ==================================
            # REGISTRAR MODIFICACIÓN INTERNA
            # ==================================

            ModificacionConsultaMedica.objects.create(
                consulta=consulta_modificada,
                usuario=request.user,
                motivo_modificacion='Edición de consulta médica',
                datos_anteriores=datos_anteriores,
                datos_modificados=datos_modificados
            )

            request.session['consulta_modificada_ok'] = True

            return redirect(
                'listado_modificar_consultas',
                paciente_id=paciente.id
            )

    else:

        form = ModificarConsultaMedicaForm(
            instance=consulta
        )

    # ==========================================
    # CALCULAR PLAZO DISPONIBLE
    # ==========================================

    hoy = timezone.localdate()

    fecha_limite = consulta.fecha + timedelta(
        days=30
    )

    dias_restantes = (
        fecha_limite - hoy
    ).days

    # ==========================================
    # RENDER
    # ==========================================

    return render(
        request,
        'historial/modificar_consulta.html',
        {
            'form': form,
            'consulta': consulta,
            'paciente': paciente,
            'historia': historia,
            'fecha_limite': fecha_limite,
            'dias_restantes': dias_restantes,
        }
    )
    

from .pdf import generar_historia_clinica_pdf
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import FileResponse, HttpResponseBadRequest
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET


@login_required
@require_GET
@never_cache
def imprimir_historia_clinica(request, paciente_id):

    # Solo usuarios médicos.
    if not getattr(request.user, "medico", None):
        raise PermissionDenied

    paciente = get_object_or_404(
        Paciente,
        id=paciente_id
    )

    historia = HistoriaClinica.objects.filter(
        paciente=paciente
    ).first()

    mes = request.GET.get("mes") or None
    anio = request.GET.get("anio") or None

    try:

        mes = int(mes) if mes else None
        anio = int(anio) if anio else None

        if mes is not None and not 1 <= mes <= 12:
            raise ValueError

        if anio is not None and not 1 <= anio <= 9999:
            raise ValueError

    except (ValueError, TypeError):

        return HttpResponseBadRequest("Período inválido.")

    consultas = ConsultaMedica.objects.filter(
        historia_clinica__paciente=paciente,
        estado="FINALIZADA"
    ).select_related(
        "medico"
    ).prefetch_related(
        "estudios"
    )

    estudios_generales = Estudio.objects.filter(
        paciente=paciente,
        consulta__isnull=True
    )

    if mes:

        consultas = consultas.filter(
            fecha__month=mes
        )

        estudios_generales = estudios_generales.filter(
            fecha__month=mes
        )

    if anio:

        consultas = consultas.filter(
            fecha__year=anio
        )

        estudios_generales = estudios_generales.filter(
            fecha__year=anio
        )

    consultas = consultas.order_by("-fecha", "-id")

    estudios_generales = estudios_generales.order_by(
        "-fecha", "-id"
    )

    buffer = generar_historia_clinica_pdf(
        paciente=paciente,
        historia=historia,
        consultas=consultas,
        estudios_generales=estudios_generales,
        mes=mes,
        anio=anio
    )

    return FileResponse(
        buffer,
        as_attachment=False,
        filename=f"Historia_Clinica_{paciente.id}.pdf",
        content_type="application/pdf"
    )