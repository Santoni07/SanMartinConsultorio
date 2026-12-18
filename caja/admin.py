from django.contrib import admin
from .models import (
    CajaDiaria,
    MedioPago,
    MovimientoCaja,
    HistorialMovimientoCaja,
    ConceptoFacturacion,
    ConceptoFacturacionSede,
    DetalleMovimientoCaja,
)

@admin.register(MedioPago)
class MedioPagoAdmin(admin.ModelAdmin):
    list_display = (
        'nombre',
        'activo',
    )

    list_filter = (
        'activo',
    )

    search_fields = (
        'nombre',
    )


class MovimientoCajaInline(admin.TabularInline):
    model = MovimientoCaja
    extra = 0
    readonly_fields = (
        'fecha_creacion',
        'creado_por',
    )

    can_delete = False


@admin.register(CajaDiaria)
class CajaDiariaAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'fecha',
        'centro_medico',
        'estado',
        'saldo_inicial',
        'total_ingresos_admin',
        'total_egresos_admin',
        'saldo_final_admin',
        'abierta_por',
    )

    list_filter = (
        'estado',
        'centro_medico',
        'fecha',
    )

    search_fields = (
        'centro_medico__nombre',
    )

    readonly_fields = (
        'fecha_apertura',
        'fecha_cierre',
    )

    inlines = [
        MovimientoCajaInline
    ]

    def total_ingresos_admin(self, obj):
        return obj.total_ingresos
    total_ingresos_admin.short_description = 'Ingresos'

    def total_egresos_admin(self, obj):
        return obj.total_egresos
    total_egresos_admin.short_description = 'Egresos'

    def saldo_final_admin(self, obj):
        return obj.saldo_final
    saldo_final_admin.short_description = 'Saldo Final'


@admin.register(MovimientoCaja)
class MovimientoCajaAdmin(admin.ModelAdmin):


    list_display = (
        'id',
        'fecha_creacion',
        'centro_medico',
        'tipo',
        'importe',
        'concepto_facturacion',
        'importe_medico',
        'importe_consultorio',
        'liquidado',
        
        'paciente',
        'estado',
        'importe_iva',
        'retencion_monto',
        'creado_por',
    )

    list_filter = (
        'tipo',
        'estado',
        'liquidado',
       
        'centro_medico',
        'fecha_creacion',
    )

    search_fields = (
        'paciente__nombre',
        'paciente__apellido',
        'concepto',
        'observacion',
    )

    readonly_fields = (
        'fecha_creacion',
        'fecha_anulacion',

        'importe_bruto',
        'importe_iva',

        'retencion_monto',
        'retencion_motivo',

        'importe_neto',

        'importe_medico',
        'importe_consultorio',
    )

    autocomplete_fields = (
        'paciente',
        'turno',
      
        'centro_medico',
    )

    fieldsets = (

        (
            'Información General',
            {
                'fields': (
                    'caja',
                    'centro_medico',
                    'turno',
                    'paciente',
                )
            }
        ),

        (
            'Movimiento',
            {
                'fields': (
                    'tipo',
                    
                    'importe',
                    'concepto',
                    'observacion',
                )
            }
        ),

        (
            'Distribución Económica',
            {
                'fields': (
                    'concepto_facturacion',

                    'importe_bruto',
                    'importe_iva',

                    'retencion_monto',
                    'retencion_motivo',

                    'importe_neto',

                    'importe_medico',
                    'importe_consultorio',

                    'liquidado',
                    'liquidacion',
                )
            }
        ),

        (
            'Auditoría',
            {
                'fields': (
                    'estado',
                    'creado_por',
                    'fecha_creacion',
                    'anulado_por',
                    'fecha_anulacion',
                    'motivo_anulacion',
                )
            }
        ),
)




@admin.register(HistorialMovimientoCaja)
class HistorialMovimientoCajaAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'fecha_hora',
        'accion',
        'centro_medico',
        'usuario',
        'movimiento',
    )

    list_filter = (
        'accion',
        'centro_medico',
        'fecha_hora',
    )

    search_fields = (
        'usuario__username',
        'descripcion',
    )

    readonly_fields = (
        'fecha_hora',
    )

    fieldsets = (
        (
            'Información',
            {
                'fields': (
                    'caja',
                    'movimiento',
                    'accion',
                )
            }
        ),
        (
            'Auditoría',
            {
                'fields': (
                    'usuario',
                    'centro_medico',
                    'fecha_hora',
                )
            }
        ),
        (
            'Detalle',
            {
                'fields': (
                    'descripcion',
                    'datos_anteriores',
                    'datos_nuevos',
                )
            }
        ),
    )


class ConceptoFacturacionSedeInline(admin.TabularInline):

    model = ConceptoFacturacionSede

    fields = (
        "centro_medico",
    )

    extra = 1

    verbose_name = "Sede habilitada"

    verbose_name_plural = (
        "Sedes habilitadas "
        "(sin asignación: todas las sedes)"
    )


    

@admin.register(ConceptoFacturacion)
class ConceptoFacturacionAdmin(admin.ModelAdmin):

    list_display = (
        'asociado',
        'codigo',
        'descripcion',
        'sedes_disponibles',
        'importe_particular',
        'tipo_concepto',
        'tipo_calculo',
        'porcentaje_medico',
        'porcentaje_consultorio',
        'porcentaje_iva',
        'honorario_fijo_medico',
        'proveedor',
        'importe_proveedor',
        'activo',
    )

    search_fields = (
        'nomenclador__codigo',
        'nomenclador__descripcion',
    )

    list_filter = (
        'activo',
        'tipo_concepto',
        'tipo_calculo',
        'proveedor',
        'sedes_habilitadas__centro_medico',
    )

    ordering = (
        'nomenclador__codigo',
    )

    autocomplete_fields = (
        'nomenclador',
    )

    list_select_related = (
        'nomenclador',
    )

    list_editable = (
        'importe_particular',
        'activo',
    )

    inlines = [
        ConceptoFacturacionSedeInline,
    ]

    fieldsets = (

        (
            "Prestación",
            {
                "fields": (
                    "nomenclador",
                )
            },
        ),

        (
            "Configuración Particular",
            {
                "fields": (
                    "importe_particular",
                    "tipo_concepto",
                )
            },
        ),

        (
            "Distribución de Honorarios",
            {
                "fields": (
                    "tipo_calculo",
                    "honorario_fijo_medico",
                    "porcentaje_medico",
                    "porcentaje_consultorio",
                    "porcentaje_iva",
                )
            },
        ),

        (
            "Proveedor Externo",
            {
                "fields": (
                    "proveedor",
                    "importe_proveedor",
                )
            },
        ),

        (
            "Estado",
            {
                "fields": (
                    "activo",
                )
            },
        ),

    )

    def get_queryset(self, request):

        return (
            super()
            .get_queryset(request)
            .prefetch_related(
                "sedes_habilitadas__centro_medico"
            )
        )

    @admin.display(description="Sedes habilitadas")
    def sedes_disponibles(self, obj):

        sedes = [
            relacion.centro_medico.nombre
            for relacion in obj.sedes_habilitadas.all()
        ]

        if not sedes:
            return "Todas las sedes"

        return ", ".join(sedes)

    @admin.display(
        boolean=True,
        description="✓"
    )
    def asociado(self, obj):

        return obj.nomenclador is not None

    @admin.display(
        ordering='nomenclador__codigo',
        description='Código'
    )
    def codigo(self, obj):

        if obj.nomenclador:
            return obj.nomenclador.codigo

        return "Sin código"

    @admin.display(
        ordering='nomenclador__descripcion',
        description='Prestación'
    )
    def descripcion(self, obj):

        if obj.nomenclador:
            return obj.nomenclador.descripcion

        return "Sin nomenclador"



@admin.register(DetalleMovimientoCaja)
class DetalleMovimientoCajaAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "movimiento",
        "fecha_prestacion",
        "codigo",
        "descripcion",
        "cantidad",
        "proveedor",
        "importe_proveedor",
        "importe",
        "importe_medico",
        "importe_consultorio",
        "estado",
        "liquidacion",
    )

    list_filter = (
        "estado",
        "tipo_concepto",
        "tipo_calculo",
        "proveedor",
        "fecha_prestacion",
    )

    search_fields = (
        "codigo",
        "descripcion",
        "nombre_proveedor",
        "movimiento__paciente__apellido",
        "movimiento__paciente__nombre",
    )

    autocomplete_fields = (
        "movimiento",
        "concepto_facturacion",
       
        "liquidacion",
    )

    readonly_fields = (
        "codigo",
        "descripcion",
        "tipo_concepto",
        "tipo_calculo",
        "porcentaje_iva",
        "porcentaje_medico",
        "porcentaje_consultorio",
        "honorario_fijo_medico",
        "proveedor_historico",
        "nombre_proveedor",
        "fecha_creacion",

    )

    fieldsets = (

        (
            "Información General",
            {
                "fields": (
                    "movimiento",
                    "concepto_facturacion",
                    "fecha_prestacion",
                    "estado",
                    "orden",
                )
            }
        ),

        (
            "Prestación",
            {
                "fields": (
                    "codigo",
                    "descripcion",
                    "tipo_concepto",
                    "cantidad",
                )
            }
        ),

        (
            "Configuración utilizada",
            {
                "fields": (
                    "tipo_calculo",
                    "porcentaje_iva",
                    "porcentaje_medico",
                    "porcentaje_consultorio",
                    "honorario_fijo_medico",
                )
            }
        ),

        (
            "Proveedor",
            {
                "fields": (
                    "proveedor_historico",
                    "nombre_proveedor",
                    "importe_proveedor",
                    
                )
            }
        ),

        (
            "Importes",
            {
                "fields": (
                    "importe",
                    "importe_iva",
                    "importe_neto",
                    "importe_medico",
                    "importe_consultorio",
                )
            }
        ),

        (
            "Liquidación",
            {
                "fields": (
                    "liquidacion",
                )
            }
        ),

        (
            "Observaciones",
            {
                "fields": (
                    "observacion",
                    "fecha_creacion",
                )
            }
        ),

    )

    ordering = (
        "-fecha_prestacion",
        "-id",
    )
    @admin.display(description="Proveedor")
    def proveedor_historico(self, obj):
        if obj.proveedor:
            return obj.proveedor.nombre
        return obj.nombre_proveedor or "-"
    list_per_page = 50