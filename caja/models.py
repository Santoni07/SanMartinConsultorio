from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from honorarios.models import LiquidacionMedica
from nomenclador.models import NomencladorGeneral
from core.models import CentroMedico
from paciente.models import Paciente
from turnos.models import Turnos
from medicos.models import Medico
from decimal import Decimal
from proveedores.models import Proveedor
from obrasocial.models import PrestacionPlan
class CajaDiaria(models.Model):
    ESTADOS = [
        ('ABIERTA', 'Abierta'),
        ('CERRADA', 'Cerrada'),
    ]

    TURNOS = [
        ('MANANA', 'Mañana'),
        ('TARDE', 'Tarde'),
    ]

    centro_medico = models.ForeignKey(
        CentroMedico,
        on_delete=models.PROTECT,
        related_name='cajas_diarias'
    )

    fecha = models.DateField(default=timezone.localdate)

    turno = models.CharField(
        max_length=20,
        choices=TURNOS
    )

    estado = models.CharField(
        max_length=20,
        choices=ESTADOS,
        default='ABIERTA'
    )

    abierta_por = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='cajas_abiertas'
    )

    cerrada_por = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='cajas_cerradas'
    )

    fecha_apertura = models.DateTimeField(auto_now_add=True)
    fecha_cierre = models.DateTimeField(null=True, blank=True)

    saldo_inicial = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    observacion_apertura = models.TextField(blank=True, null=True)
    observacion_cierre = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name = 'Caja diaria'
        verbose_name_plural = 'Cajas diarias'
        unique_together = ('centro_medico', 'fecha', 'turno')
        ordering = ['-fecha', 'centro_medico', 'turno']

    def __str__(self):
        return (
            f'{self.centro_medico} - '
            f'{self.fecha} - '
            f'{self.get_turno_display()} - '
            f'{self.estado}'
        )

    @property
    def esta_abierta(self):
        return self.estado == 'ABIERTA'

    @property
    def total_ingresos(self):
        return self.movimientos.filter(
            tipo='INGRESO',
            estado='ACTIVO'
        ).aggregate(
            total=models.Sum('importe')
        )['total'] or 0

    @property
    def total_egresos(self):
        return self.movimientos.filter(
            tipo='EGRESO',
            estado='ACTIVO'
        ).aggregate(
            total=models.Sum('importe')
        )['total'] or 0

    @property
    def saldo_final(self):
        return self.saldo_inicial + self.total_ingresos - self.total_egresos


class MedioPago(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Medio de pago'
        verbose_name_plural = 'Medios de pago'
        ordering = ['nombre']

    def __str__(self):
        return self.nombre



class ConceptoFacturacion(models.Model):

    nomenclador = models.OneToOneField(
    NomencladorGeneral,
    on_delete=models.PROTECT,
    blank=True,
    null=True,

    related_name="particular"
)

    porcentaje_iva = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0
    )

    porcentaje_medico = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0
    )

    porcentaje_consultorio = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0
    )

    activo = models.BooleanField(
        default=True
    )

    TIPOS_CALCULO = [
        ('PORCENTAJE', 'Porcentaje'),
        ('FIJO_MEDICO', 'Honorario fijo médico'),
    ]
    importe_particular = models.DecimalField(
    max_digits=12,
    decimal_places=2,
    default=0,
    verbose_name="Importe Particular"
)
    tipo_calculo = models.CharField(
        max_length=20,
        choices=TIPOS_CALCULO,
        default='PORCENTAJE'
    )

    honorario_fijo_medico = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    TIPOS_CONCEPTOS = [
        ('CONSULTA', 'Consulta'),
        ('ESTUDIO', 'Estudio'),
        ('PRACTICA', 'Práctica'),
        ('CERTIFICADOS', 'Certificados'),
        ('DEPILACION', 'Depilacion'),
    ]

    tipo_concepto = models.CharField(
        max_length=20,
        choices=TIPOS_CONCEPTOS,
        default='CONSULTA'
    )

    proveedor = models.ForeignKey(
        Proveedor,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="conceptos"
    )

    importe_proveedor = models.DecimalField(
         max_digits=12,
        decimal_places=2,
        default=0,
        verbose_name="Importe Proveedor"
    )

    class Meta:
        ordering = ['nomenclador__descripcion']
        verbose_name = "Concepto de Facturación"
        verbose_name_plural = "Conceptos de Facturación"

    def __str__(self):

        return (
            f"{self.nomenclador.codigo} - {self.nomenclador.descripcion}"
            if self.nomenclador
            else f"Concepto #{self.id} (Sin nomenclador)"
        )

class MovimientoCaja(models.Model):

    TIPOS = [
        ('INGRESO', 'Ingreso'),
        ('EGRESO', 'Egreso'),
    ]

    ESTADOS = [
        ('ACTIVO', 'Activo'),
        ('ANULADO', 'Anulado'),
    ]

    # ==================================================
    # DEPILACIÓN
    # ==================================================

    TIPOS_EGRESO_DEPILACION = [
        ('OPERADORA', 'Operadora'),
        ('ALQUILER', 'Alquiler de máquina'),
    ]

    es_depilacion = models.BooleanField(
        default=False,
        verbose_name="Corresponde a Depilación"
    )

    tipo_egreso_depilacion = models.CharField(
        max_length=20,
        choices=TIPOS_EGRESO_DEPILACION,
        blank=True,
        null=True,
        verbose_name="Tipo de egreso de depilación"
    )

    # ==================================================
    # CAJA / CENTRO
    # ==================================================

    caja = models.ForeignKey(
        CajaDiaria,
        on_delete=models.PROTECT,
        related_name='movimientos'
    )

    centro_medico = models.ForeignKey(
        CentroMedico,
        on_delete=models.PROTECT,
        related_name='movimientos_caja'
    )

    # ==================================================
    # CONCEPTO / TURNO / PACIENTE
    # ==================================================

    concepto_facturacion = models.ForeignKey(
        ConceptoFacturacion,
        on_delete=models.PROTECT,
        null=True,
        blank=True
    )

    turno = models.ForeignKey(
        Turnos,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='movimientos_caja'
    )

    paciente = models.ForeignKey(
        Paciente,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='movimientos_caja'
    )

    # ==================================================
    # MOVIMIENTO
    # ==================================================

    tipo = models.CharField(
        max_length=20,
        choices=TIPOS,
        default='INGRESO'
    )

    importe = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    concepto = models.CharField(
        max_length=200,
        default='Consulta médica'
    )

    observacion = models.TextField(
        blank=True,
        null=True
    )

    estado = models.CharField(
        max_length=20,
        choices=ESTADOS,
        default='ACTIVO'
    )

    # ==================================================
    # USUARIO / FECHAS
    # ==================================================

    creado_por = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='movimientos_caja_creados'
    )

    fecha_creacion = models.DateTimeField(
        auto_now_add=True
    )

    anulado_por = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='movimientos_caja_anulados'
    )

    fecha_anulacion = models.DateTimeField(
        null=True,
        blank=True
    )

    motivo_anulacion = models.TextField(
        blank=True,
        null=True
    )

    # ==================================================
    # LIQUIDACIÓN
    # ==================================================

    liquidado = models.BooleanField(
        default=False
    )

    liquidacion = models.ForeignKey(
        LiquidacionMedica,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    # ==================================================
    # IMPORTES
    # ==================================================

    importe_bruto = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    importe_iva = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    retencion_monto = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    retencion_motivo = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    importe_neto = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    importe_medico = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    importe_consultorio = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )
    retencion_aplicada = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
        verbose_name="Retención aplicada a la prestación"
    )

    # ==================================================
    # META
    # ==================================================

    class Meta:
        verbose_name = 'Movimiento de caja'
        verbose_name_plural = 'Movimientos de caja'
        ordering = ['-fecha_creacion']

    def __str__(self):
        return (
            f'{self.fecha_creacion:%d/%m/%Y %H:%M} - '
            f'{self.tipo} - ${self.importe}'
        )

    # ==================================================
    # ANULAR MOVIMIENTO
    # ==================================================

    def anular(self, usuario, motivo=""):

        self.estado = "ANULADO"

        self.anulado_por = usuario

        self.fecha_anulacion = timezone.now()

        self.motivo_anulacion = motivo

        self.save()

        self.detalles.update(
            estado="ANULADO"
        )

        if self.turno:

            self.turno.estado = "PENDIENTE"

            self.turno.save(
                update_fields=["estado"]
            )

    # ==================================================
    # RECALCULAR TOTALES
    # ==================================================

    def recalcular_totales(self):
            """
            Conserva los valores económicos de las prestaciones.

            El importe del movimiento representa lo cobrado:
            - Particular: importe completo.
            - Obra social: coseguro y copago efectivamente cobrados.

            El cobro posterior del Master corresponde a otro movimiento.
            """

            cero = Decimal("0.00")

            # Los movimientos manuales y pagos de honorarios
            # no tienen prestaciones: conservan su importe.
            if not self.detalles.exists():
                return

            detalles = list(
                self.detalles.exclude(
                    estado="ANULADO"
                )
            )

            self.importe_bruto = sum(
                (detalle.importe for detalle in detalles),
                cero,
            )

            self.importe_iva = sum(
                (detalle.importe_iva for detalle in detalles),
                cero,
            )

            self.importe_neto = sum(
                (detalle.importe_neto for detalle in detalles),
                cero,
            )

            self.importe_medico = sum(
                (detalle.importe_medico for detalle in detalles),
                cero,
            )

            self.importe_consultorio = sum(
                (
                    detalle.importe_consultorio
                    for detalle in detalles
                ),
                cero,
            )

            # Dinero efectivamente cobrado en esta atención.
            importe_cobrado = cero

            for detalle in detalles:

                if detalle.prestacion_obra_social_id is not None:

                    if detalle.coseguro_cobrado:
                        importe_cobrado += (
                            detalle.importe_coseguro or cero
                        )

                    if detalle.copago_cobrado:
                        importe_cobrado += (
                            detalle.importe_copago or cero
                        )

                else:

                    importe_cobrado += (
                        detalle.importe or cero
                    )

            self.importe = importe_cobrado

            self.save(
                update_fields=[
                    "importe",
                    "importe_bruto",
                    "importe_iva",
                    "importe_neto",
                    "importe_medico",
                    "importe_consultorio",
                ]
            )



class HistorialMovimientoCaja(models.Model):
    ACCIONES = [
        ('CREADO', 'Creado'),
        ('ANULADO', 'Anulado'),
        ('EDITADO', 'Editado'),
        ('CIERRE_CAJA', 'Cierre de caja'),
        ('APERTURA_CAJA', 'Apertura de caja'),
    ]

    caja = models.ForeignKey(
        CajaDiaria,
        on_delete=models.CASCADE,
        related_name='historial'
    )

    movimiento = models.ForeignKey(
        MovimientoCaja,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='historial'
    )

    accion = models.CharField(
        max_length=30,
        choices=ACCIONES
    )

    usuario = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='historial_caja'
    )

    centro_medico = models.ForeignKey(
        CentroMedico,
        on_delete=models.PROTECT,
        related_name='historial_caja'
    )

    fecha_hora = models.DateTimeField(auto_now_add=True)

    descripcion = models.TextField(blank=True, null=True)

    datos_anteriores = models.JSONField(blank=True, null=True)
    datos_nuevos = models.JSONField(blank=True, null=True)

    class Meta:
        verbose_name = 'Historial de movimiento de caja'
        verbose_name_plural = 'Historial de movimientos de caja'
        ordering = ['-fecha_hora']

    def __str__(self):
        return f'{self.fecha_hora:%d/%m/%Y %H:%M} - {self.accion} - {self.usuario}'


class DetalleMovimientoCaja(models.Model):

    ESTADOS = [
        ("PENDIENTE", "Pendiente"),
        ("LIQUIDADO", "Liquidado"),
        ("ANULADO", "Anulado"),
    ]

    movimiento = models.ForeignKey(
        MovimientoCaja,
        on_delete=models.CASCADE,
        related_name="detalles",
        verbose_name="Movimiento de Caja"
    )

    concepto_facturacion = models.ForeignKey(
        ConceptoFacturacion,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        verbose_name="Prestación"
    )

    prestacion_obra_social = models.ForeignKey(
        PrestacionPlan,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="detalles_caja",
        verbose_name="Prestación Obra Social"
    )



    # ==========================================
    # FOTOGRAFÍA DEL NOMENCLADOR
    # ==========================================

    codigo = models.CharField(
        max_length=20,
        verbose_name="Código"
    )

    descripcion = models.CharField(
        max_length=250,
        verbose_name="Descripción"
    )

    tipo_concepto = models.CharField(
        max_length=20,
        choices=ConceptoFacturacion.TIPOS_CONCEPTOS,
        verbose_name="Tipo de prestación"
    )

    # ==========================================
    # DATOS DE LA PRESTACIÓN
    # ==========================================

    fecha_prestacion = models.DateField(
        verbose_name="Fecha de la prestación"
    )

    cantidad = models.PositiveIntegerField(
        default=1,
        verbose_name="Cantidad"
    )

    # ==========================================
    # CONFIGURACIÓN UTILIZADA
    # (Fotografía para auditoría)
    # ==========================================

    tipo_calculo = models.CharField(
        max_length=20,
        choices=ConceptoFacturacion.TIPOS_CALCULO,
        verbose_name="Tipo de cálculo"
    )

    porcentaje_iva = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        verbose_name="IVA (%)"
    )

    porcentaje_medico = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        verbose_name="Honorario Médico (%)"
    )

    porcentaje_consultorio = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        verbose_name="Consultorio (%)"
    )

    honorario_fijo_medico = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        verbose_name="Honorario fijo"
    )

    proveedor = models.ForeignKey(
        Proveedor,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    nombre_proveedor = models.CharField(
        max_length=150,
        blank=True
    )

    importe_proveedor = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        verbose_name="Importe Proveedor"

    )
    # ==========================================
    # COSEGURO
    # ==========================================

    tiene_coseguro = models.BooleanField(
        default=False,
        verbose_name="Tiene coseguro"
    )

    importe_coseguro = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        verbose_name="Importe coseguro"
    )

    # ==========================================
    # CONTROL COSEGURO / OBRA SOCIAL
    # ==========================================

    coseguro_cobrado = models.BooleanField(
        default=False,
        verbose_name="Coseguro cobrado"
    )

    coseguro_liquidado = models.BooleanField(
        default=False,
        verbose_name="Coseguro liquidado"
    )

    # ==========================================
    # COPAGO
    # ==========================================

    tiene_copago = models.BooleanField(
        default=False,
        verbose_name="Tiene copago"
    )

    importe_copago = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        verbose_name="Importe copago"
    )

    copago_cobrado = models.BooleanField(
        default=False,
        verbose_name="Copago cobrado"
    )

    copago_liquidado = models.BooleanField(
        default=False,
        verbose_name="Copago liquidado"
    )

    obra_social_cobrada = models.BooleanField(
        default=False,
        verbose_name="Obra social cobrada"
    )

    fecha_cobro_obra_social = models.DateField(
        null=True,
        blank=True,
        verbose_name="Fecha de cobro obra social"
    )

    honorario_os_liquidado = models.BooleanField(
        default=False,
        verbose_name="Honorario de obra social liquidado"
    )

    # ==========================================
    # IMPORTES CALCULADOS
    # ==========================================

    importe = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        verbose_name="Importe Bruto"
    )

    importe_iva = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        verbose_name="IVA"
    )

    importe_neto = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        verbose_name="Importe Neto"
    )

    importe_medico = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        verbose_name="Honorario Médico"
    )

    importe_consultorio = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        verbose_name="Importe Consultorio"
    )

    # ==========================================
    # ESTADO
    # ==========================================

    estado = models.CharField(
        max_length=20,
        choices=ESTADOS,
        default="PENDIENTE",
        verbose_name="Estado"
    )

    orden = models.PositiveIntegerField(
        default=1,
        verbose_name="Orden"
    )

    observacion = models.CharField(
        max_length=250,
        blank=True,
        verbose_name="Observación"
    )

    fecha_creacion = models.DateTimeField(
        auto_now_add=True
    )
    liquidacion = models.ForeignKey(
        "honorarios.LiquidacionMedica",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="detalles",
        verbose_name="Liquidación"
    )
    liquidacion_proveedor = models.ForeignKey(
        "proveedores.LiquidacionProveedor",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="detalles",
        verbose_name="Liquidación Proveedor"
    )
    # Snapshot del resultado reconocido por la obra social

    importe_reconocido_obra_social = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Importe reconocido por Obra Social"
    )

    honorario_reconocido_obra_social = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Honorario médico reconocido por Obra Social"
    )
    # ==========================================
    # RETENCIÓN APLICADA A LA PRESTACIÓN
    # ==========================================

    retencion_aplicada = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
        verbose_name="Retención aplicada"
    )
    class Meta:

        verbose_name = "Detalle de Movimiento"

        verbose_name_plural = "Detalles de Movimiento"

        ordering = [
            "orden",
            "id"
        ]

    def copiar_desde_concepto(self, concepto):
        """
        Copia la configuración completa del ConceptoFacturacion.
        De esta forma el detalle conserva una fotografía histórica,
        aunque el concepto cambie en el futuro.
        """

        self.concepto_facturacion = concepto

        # ===============================
        # Datos del nomenclador
        # ===============================

        self.codigo = concepto.nomenclador.codigo
        self.descripcion = concepto.nomenclador.descripcion
        self.tipo_concepto = concepto.tipo_concepto

        # ===============================
        # Configuración de cálculo
        # ===============================

        self.tipo_calculo = concepto.tipo_calculo

        self.porcentaje_iva = concepto.porcentaje_iva

        self.porcentaje_medico = concepto.porcentaje_medico

        self.porcentaje_consultorio = concepto.porcentaje_consultorio

        self.honorario_fijo_medico = concepto.honorario_fijo_medico

        # ===============================
        # Proveedor
        # ===============================

        self.proveedor = concepto.proveedor

        if concepto.proveedor:
            self.nombre_proveedor = concepto.proveedor.nombre
        else:
            self.nombre_proveedor = ""

        self.importe_proveedor = concepto.importe_proveedor



        # ===============================
        # Importe Particular
        # ===============================

        self.importe = (
            Decimal(self.cantidad) *
            concepto.importe_particular
        )



    def calcular_importes(self):
        """
        Calcula los importes usando la configuración histórica
        guardada en el detalle.

        Particular:
            Conserva el cálculo existente.

        Obra social:
            - IVA cero.
            - Conserva self.importe para el Master.
            - Suma el copago cobrado a la base del reparto.
            - No suma nuevamente el coseguro, porque ya está
            incluido en el valor de la prestación.
            - importe_medico guarda el honorario total, antes
            de separar copagos y coseguros para su liquidación.
        """

        cero = Decimal("0.00")
        cien = Decimal("100")

        self.importe = Decimal(self.importe or cero)

        es_obra_social = (
            self.prestacion_obra_social_id is not None
        )

        # ==========================================
        # IVA
        # ==========================================

        if es_obra_social:
            self.porcentaje_iva = cero
            self.importe_iva = cero
        else:
            self.importe_iva = (
                self.importe
                * self.porcentaje_iva
                / cien
            )

        # Conserva el importe neto de la prestación.
        # El copago se incorpora a la base del reparto,
        # sin modificar el importe destinado al Master.
        self.importe_neto = (
            self.importe
            - self.importe_iva
            - (
                Decimal(self.retencion_aplicada or 0)
                if not es_obra_social
                else Decimal("0.00")
            )
        )

        # ==========================================
        # BASE PARA DISTRIBUCIÓN
        # ==========================================

        base_distribucion = (
            self.importe_neto
            - Decimal(self.importe_proveedor or cero)
        )

        if es_obra_social and self.copago_cobrado:
            base_distribucion += Decimal(
                self.importe_copago or cero
            )

        base_distribucion = max(
            base_distribucion,
            cero,
        )

        # ==========================================
        # HONORARIO MÉDICO TOTAL Y CONSULTORIO
        # ==========================================

        if self.tipo_calculo == "PORCENTAJE":
            self.importe_medico = (
                base_distribucion
                * self.porcentaje_medico
                / cien
            )

            self.importe_consultorio = (
                base_distribucion
                * self.porcentaje_consultorio
                / cien
            )

        elif self.tipo_calculo == "FIJO_MEDICO":
            # Conserva el tratamiento existente
            # del honorario fijo.
            self.importe_medico = self.honorario_fijo_medico

            self.importe_consultorio = max(
                base_distribucion
                - self.importe_medico,
                cero,
            )

        else:
            self.importe_medico = cero
            self.importe_consultorio = base_distribucion
        
        
    def copiar_desde_prestacion_obra_social(self, prestacion):
        """
        Copia la configuración completa de PrestacionPlan.

        El detalle conserva una fotografía histórica de la prestación
        aunque posteriormente cambien los valores o la configuración
        del convenio.
        """

        self.prestacion_obra_social = prestacion

        # ===============================
        # Datos del nomenclador
        # ===============================

        self.codigo = prestacion.nomenclador.codigo
        self.descripcion = prestacion.nomenclador.descripcion
        self.tipo_concepto = prestacion.tipo_concepto

        # ===============================
        # Configuración de cálculo
        # ===============================

        self.tipo_calculo = prestacion.tipo_calculo

        self.porcentaje_iva = prestacion.porcentaje_iva

        self.porcentaje_medico = prestacion.porcentaje_medico

        self.porcentaje_consultorio = prestacion.porcentaje_consultorio

        self.honorario_fijo_medico = prestacion.honorario_fijo_medico

        # ===============================
        # Proveedor
        # ===============================

        self.proveedor = prestacion.proveedor

        if prestacion.proveedor:
            self.nombre_proveedor = prestacion.proveedor.nombre
        else:
            self.nombre_proveedor = ""

        self.importe_proveedor = prestacion.importe_proveedor

        # ===============================
        # Coseguro
        # ===============================

        self.tiene_coseguro = (
            prestacion.tiene_coseguro
        )

        if prestacion.tiene_coseguro:

            self.importe_coseguro = (
                Decimal(self.cantidad) *
                prestacion.importe_coseguro
            )

        else:

            self.importe_coseguro = Decimal("0.00")


        # ===============================
        # Copago
        # ===============================

        self.tiene_copago = (
            prestacion.tiene_copago
        )

        if prestacion.tiene_copago:

            self.importe_copago = (
                Decimal(self.cantidad) *
                prestacion.importe_copago
            )

        else:

            self.importe_copago = Decimal("0.00")
        # ===============================
        # Importe Obra Social
        # ===============================

        self.importe = (
            Decimal(self.cantidad) *
            prestacion.valor
        )

    def save(self, *args, **kwargs):
        """
        Antes de guardar:
        - Si es PARTICULAR, copia la configuración desde ConceptoFacturacion.
        - Si es OBRA SOCIAL, copia la configuración desde PrestacionPlan.
        - Calcula todos los importes.

        Después de guardar:
        - Recalcula automáticamente los totales del MovimientoCaja.
        """

        # ==========================================
        # COPIAR FOTOGRAFÍA SOLO LA PRIMERA VEZ
        # ==========================================

        if self._state.adding:

            # ==========================================
            # PARTICULAR
            # ==========================================

            if self.concepto_facturacion:

                self.copiar_desde_concepto(
                    self.concepto_facturacion
                )

                # ===============================
                # Coseguro
                # ===============================

                self.tiene_coseguro = False
                self.importe_coseguro = Decimal("0.00")

                # ===============================
                # Copago
                # ===============================

                self.tiene_copago = False
                self.importe_copago = Decimal("0.00")

            # OBRA SOCIAL
            elif self.prestacion_obra_social:

                self.copiar_desde_prestacion_obra_social(
                    self.prestacion_obra_social
                )

            # SIN PRESTACIÓN
            else:

                raise ValueError(
                    "El detalle debe tener una prestación particular "
                    "o una prestación de obra social."
                )

        # ==========================================
        # CALCULAR IMPORTES
        # ==========================================

        self.calcular_importes()

        # ==========================================
        # GUARDAR DETALLE
        # ==========================================

        super().save(*args, **kwargs)

        # ==========================================
        # RECALCULAR TOTALES DEL MOVIMIENTO
        # ==========================================

        if self.movimiento_id:

            self.movimiento.recalcular_totales()


    @property
    def descripcion_prestaciones(self):

        detalles = self.detalles.order_by("orden")

        return "\n".join(
            f"{d.codigo} - {d.descripcion}"
            for d in detalles
        )

    def __str__(self):

        return f"{self.codigo} - {self.descripcion}"


class DetalleMedioPago(models.Model):

    movimiento = models.ForeignKey(
        MovimientoCaja,
        on_delete=models.CASCADE,
        related_name="detalles_medios_pago",
        verbose_name="Movimiento"
    )

    medio_pago = models.ForeignKey(
        MedioPago,
        on_delete=models.PROTECT,
        verbose_name="Medio de Pago"
    )

    importe = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        verbose_name="Importe"
    )

    observacion = models.CharField(
        max_length=250,
        blank=True
    )

    orden = models.PositiveIntegerField(
        default=1
    )

    class Meta:

        ordering = [
            "orden",
            "id"
        ]

        verbose_name = "Detalle Medio de Pago"

        verbose_name_plural = "Detalles Medios de Pago"

    def __str__(self):

        return (
            f"{self.medio_pago} - ${self.importe}"


        )


class ExtraCoseguro(models.Model):

    # ==================================================
    # RELACIÓN CON LA ATENCIÓN ORIGINAL
    # ==================================================

    turno = models.ForeignKey(
        Turnos,
        on_delete=models.PROTECT,
        related_name="extras_coseguro",
        verbose_name="Turno"
    )

    detalle_prestacion = models.OneToOneField(
        DetalleMovimientoCaja,
        on_delete=models.PROTECT,
        related_name="extra_coseguro",
        verbose_name="Prestación relacionada"
    )

    paciente = models.ForeignKey(
        Paciente,
        on_delete=models.PROTECT,
        related_name="extras_coseguro",
        verbose_name="Paciente"
    )

    medico = models.ForeignKey(
        Medico,
        on_delete=models.PROTECT,
        related_name="extras_coseguro",
        verbose_name="Médico"
    )

    centro_medico = models.ForeignKey(
        CentroMedico,
        on_delete=models.PROTECT,
        related_name="extras_coseguro",
        verbose_name="Centro médico"
    )

    fecha = models.DateField(
        verbose_name="Fecha del extra"
    )

    # ==================================================
    # MOVIMIENTOS DE CAJA
    # ==================================================

    ingreso_movimiento = models.OneToOneField(
        MovimientoCaja,
        on_delete=models.PROTECT,
        related_name="extra_coseguro_ingreso",
        verbose_name="Ingreso por extra coseguro"
    )

    egreso_movimiento = models.ForeignKey(
        MovimientoCaja,
        on_delete=models.PROTECT,
        related_name="extras_coseguro_egreso",
        null=True,
        blank=True,
        verbose_name="Egreso entregado al médico"
    )
    # ==================================================
    # LIQUIDACIÓN DEL PAGO AL MÉDICO
    # ==================================================

    liquidacion_honorario = models.ForeignKey(
        "honorarios.LiquidacionMedica",
        on_delete=models.PROTECT,
        related_name="extras_liquidados",
        null=True,
        blank=True,
        verbose_name="Liquidación del extra"
    )

    fecha_liquidacion_honorario = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Fecha de liquidación del extra"
    )

    # ==================================================
    # DISTRIBUCION DEL ADELANTO: 100% MEDICO / 0% CONSULTORIO
    # ==================================================

    importe_extra = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        verbose_name="Importe extra cobrado"
    )

    porcentaje_medico = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal("100.00"),
        verbose_name="Porcentaje médico"
    )

    porcentaje_consultorio = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal("0.00"),
        verbose_name="Porcentaje consultorio"
    )

    importe_medico = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        verbose_name="Importe correspondiente al médico"
    )

    importe_consultorio = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        verbose_name="Importe a devolver al consultorio"
    )

    # ==================================================
    # RETENCIÓN EN LIQUIDACIÓN
    # ==================================================

    liquidacion_retencion = models.ForeignKey(
        "honorarios.LiquidacionMedica",
        on_delete=models.PROTECT,
        related_name="extras_coseguro_retenidos",
        null=True,
        blank=True,
        verbose_name="Liquidación donde se aplicó la retención"
    )

    fecha_retencion = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Fecha de aplicación de la retención"
    )

    # ==================================================
    # AUDITORÍA
    # ==================================================

    fecha_creacion = models.DateTimeField(
        auto_now_add=True
    )

    creado_por = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name="extras_coseguro_creados"
    )

    observacion = models.TextField(
        blank=True,
        null=True
    )

     # ==================================================
    # REGISTRO DE RETENCIÓN A FAVOR DEL CONSULTORIO
    # ==================================================

    cobro_retencion_registrado = models.BooleanField(
        default=False,
        verbose_name="Cobro de retención registrado"
    )

    fecha_cobro_retencion = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Fecha de registro del cobro"
    )

    cobro_retencion_registrado_por = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="retenciones_extras_registradas",
        verbose_name="Usuario que registró el cobro"
    )
    caja_retencion = models.ForeignKey(
        "caja.CajaDiaria",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="retenciones_extras_recuperadas",
    )


    class Meta:
        verbose_name = "Extra de coseguro"
        verbose_name_plural = "Extras de coseguro"
        ordering = [
            "-fecha",
            "-id",
        ]
        indexes = [
            models.Index(
                fields=["medico", "fecha"]
            ),
            models.Index(
                fields=["liquidacion_honorario"]
            ),
            models.Index(
                fields=["liquidacion_retencion"]
            ),
        ]

    def __str__(self):
        return (
            f"{self.fecha:%d/%m/%Y} - "
            f"{self.paciente} - "
            f"{self.medico} - "
            f"${self.importe_extra}"
        )


    def calcular_distribucion(self):
            """
            El extra se adelanta íntegramente al médico.

            Los porcentajes 100/0 describen ese adelanto inicial.
            importe_consultorio guarda la parte a recuperar
            posteriormente en la liquidación de la obra social.
            """
            from decimal import ROUND_HALF_UP

            # Una retención ya aplicada conserva su importe.
            if self.liquidacion_retencion_id:
                return

            cero = Decimal("0.00")
            centavos = Decimal("0.01")

            importe = Decimal(
                self.importe_extra or cero
            ).quantize(
                centavos,
                rounding=ROUND_HALF_UP,
            )

            # Utilizar el porcentaje guardado en la atención,
            # no el porcentaje actual del nomenclador.
            porcentaje_recuperacion = Decimal(
                self.detalle_prestacion.porcentaje_consultorio
                or cero
            )

            # Adelanto inicial: todo el extra al médico.
            self.porcentaje_medico = Decimal("100.00")
            self.porcentaje_consultorio = cero
            self.importe_medico = importe

            # Recuperación posterior a favor del consultorio.
            self.importe_consultorio = (
                importe
                * porcentaje_recuperacion
                / Decimal("100.00")
            ).quantize(
                centavos,
                rounding=ROUND_HALF_UP,
            )
    def save(self, *args, **kwargs):

        self.calcular_distribucion()

        super().save(*args, **kwargs)

    @property
    def obra_social_cobrada(self):

        return self.detalle_prestacion.obra_social_cobrada

    @property
    def retencion_aplicada(self):

        return self.liquidacion_retencion_id is not None

    @property
    def estado_control(self):

        if (
            self.liquidacion_retencion_id
            and self.cobro_retencion_registrado
        ):
            return "COBRO_REGISTRADO"

        if self.liquidacion_retencion_id:
            return "RETENIDO"

        if (
            not self.egreso_movimiento_id
            or self.egreso_movimiento.estado != "ACTIVO"
        ):
            return "PENDIENTE_PAGO_MEDICO"

        if self.detalle_prestacion.obra_social_cobrada:
            return "DISPONIBLE_PARA_RETENER"

        return "PENDIENTE_COBRO_OBRA_SOCIAL"



class ConceptoFacturacionSede(models.Model):

    concepto_facturacion = models.ForeignKey(
        ConceptoFacturacion,
        on_delete=models.PROTECT,
        related_name="sedes_habilitadas",
        verbose_name="Concepto de facturación"
    )

    centro_medico = models.ForeignKey(
        CentroMedico,
        on_delete=models.PROTECT,
        related_name="conceptos_facturacion",
        verbose_name="Centro médico"
    )

    class Meta:
        verbose_name = "Concepto de Facturación por Sede"
        verbose_name_plural = "Conceptos de Facturación por Sede"

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "concepto_facturacion",
                    "centro_medico"
                ],
                name="concepto_facturacion_sede_unico"
            )
        ]

    def __str__(self):
        return (
            f"{self.concepto_facturacion} - "
            f"{self.centro_medico}"
        )