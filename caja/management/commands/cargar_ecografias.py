from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from core.models import CentroMedico
from nomenclador.models import NomencladorGeneral

from caja.models import (
    ConceptoFacturacion,
    ConceptoFacturacionSede,
)


class Command(BaseCommand):

    help = "Carga ecografías particulares por sede"

    def add_arguments(self, parser):

        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Simula la carga sin guardar cambios"
        )

    @transaction.atomic
    def handle(self, *args, **options):

        dry_run = options["dry_run"]

        # ==========================================
        # SEDES Y HONORARIOS
        # ==========================================

        configuracion_sedes = [
            ("Casa Central", "Central", Decimal("13000")),
            ("Agua de Oro", "Agua de Oro", Decimal("20000")),
        ]

        sedes = []

        for nombre, sufijo, honorario in configuracion_sedes:

            try:
                centro = CentroMedico.objects.get(
                    nombre=nombre,
                    activo=True
                )

            except (
                CentroMedico.DoesNotExist,
                CentroMedico.MultipleObjectsReturned
            ):
                raise CommandError(
                    f"No se pudo identificar la sede: {nombre}"
                )

            sedes.append(
                (centro, sufijo, honorario)
            )

        # ==========================================
        # ECOGRAFÍAS Y PRECIOS
        # ==========================================

        ecografias = [
            ("Ecografía abdominal", 35000),
            ("Ecografía mamaria", 40000),
            ("Ecodoppler mamario", 70000),
            ("Ecografía axilar", 35000),
            ("Ecografía transvaginal", 40000),
            ("Ecografía transvaginal con Doppler", 60000),
            ("Ecografía transvaginal con recuento folicular", 80000),
            ("Ecografía tocoginecológica (suprapúbica)", 40000),
            ("Ecografía tocoginecológica con Doppler", 60000),
            ("Ecografía de tiroides", 60000),
            ("Ecografía de tiroides con Doppler", 60000),
            ("Ecografía renal bilateral", 40000),
            ("Ecografía vesicoprostática", 44500),
            ("Ecografía vesical", 40000),
            ("Ecografía de cuello", 40000),
            ("Ecografía de partes blandas", 40000),
            ("Ecografía de hombro", 40000),
            ("Ecografía de rodilla", 40000),
            ("Ecografía de codo", 40000),
            ("Ecografía de cadera", 40000),
        ]

        # ==========================================
        # CONTADORES
        # ==========================================

        nomencladores_creados = 0
        conceptos_creados = 0
        relaciones_creadas = 0
        existentes = 0

        numero_codigo = 100

        # ==========================================
        # PROCESAMIENTO
        # ==========================================

        for estudio, precio in ecografias:

            for centro, sufijo, honorario in sedes:

                codigo = f"CO{numero_codigo:04d}"

                descripcion = f"{estudio} - {sufijo}"

                numero_codigo += 1

                # ----------------------------------
                # NOMENCLADOR GENERAL
                # ----------------------------------

                nomenclador, creado = (
                    NomencladorGeneral.objects.get_or_create(
                        codigo=codigo,
                        defaults={
                            "descripcion": descripcion,
                            "activo": True,
                        }
                    )
                )

                if creado:

                    nomencladores_creados += 1

                else:

                    if (
                        nomenclador.descripcion != descripcion
                        or not nomenclador.activo
                    ):

                        raise CommandError(
                            f"Conflicto en código {codigo}: "
                            f"{nomenclador.descripcion}"
                        )

                # ----------------------------------
                # CONCEPTO DE FACTURACIÓN
                # ----------------------------------

                configuracion = {
                    "importe_particular": Decimal(str(precio)),
                    "tipo_concepto": "ESTUDIO",
                    "tipo_calculo": "FIJO_MEDICO",
                    "honorario_fijo_medico": honorario,
                    "porcentaje_medico": Decimal("0"),
                    "porcentaje_consultorio": Decimal("0"),
                    "porcentaje_iva": Decimal("10"),
                    "proveedor": None,
                    "importe_proveedor": Decimal("0"),
                    "activo": True,
                }

                concepto, concepto_creado = (
                    ConceptoFacturacion.objects.get_or_create(
                        nomenclador=nomenclador,
                        defaults=configuracion
                    )
                )

                if concepto_creado:

                    conceptos_creados += 1

                else:

                    for campo, valor in configuracion.items():

                        valor_actual = getattr(concepto, campo)

                        if valor_actual != valor:

                            raise CommandError(
                                f"Conflicto en {codigo}. "
                                f"Campo: {campo}. "
                                f"Actual: {valor_actual}. "
                                f"Esperado: {valor}."
                            )

                # ----------------------------------
                # VALIDAR SEDE
                # ----------------------------------

                otras_sedes = (
                    ConceptoFacturacionSede.objects.filter(
                        concepto_facturacion=concepto
                    ).exclude(
                        centro_medico=centro
                    )
                )

                if otras_sedes.exists():

                    raise CommandError(
                        f"El concepto {codigo} tiene "
                        f"asignada otra sede."
                    )

                # ----------------------------------
                # ASIGNAR SEDE
                # ----------------------------------

                relacion, relacion_creada = (
                    ConceptoFacturacionSede.objects.get_or_create(
                        concepto_facturacion=concepto,
                        centro_medico=centro
                    )
                )

                if relacion_creada:

                    relaciones_creadas += 1

                if not any([
                    creado,
                    concepto_creado,
                    relacion_creada
                ]):

                    existentes += 1
                    estado = "EXISTENTE"

                else:

                    estado = "NUEVO"

                self.stdout.write(
                    f"[{estado}] {codigo} | "
                    f"{descripcion} | "
                    f"Precio: ${precio} | "
                    f"Médico: ${honorario}"
                )

        # ==========================================
        # RESUMEN
        # ==========================================

        self.stdout.write("\n" + "=" * 65)
        self.stdout.write("RESUMEN DE LA CARGA")
        self.stdout.write("=" * 65)

        self.stdout.write(
            f"Nomencladores nuevos: {nomencladores_creados}"
        )

        self.stdout.write(
            f"Conceptos nuevos: {conceptos_creados}"
        )

        self.stdout.write(
            f"Relaciones nuevas: {relaciones_creadas}"
        )

        self.stdout.write(
            f"Registros completos existentes: {existentes}"
        )

        self.stdout.write(
            f"Total de prestaciones: {len(ecografias) * len(sedes)}"
        )

        # ==========================================
        # MODO SIMULACIÓN
        # ==========================================

        if dry_run:

            transaction.set_rollback(True)

            self.stdout.write(
                self.style.WARNING(
                    "\nSIMULACIÓN FINALIZADA. "
                    "No se guardaron cambios."
                )
            )

        else:

            self.stdout.write(
                self.style.SUCCESS(
                    "\nCARGA FINALIZADA CORRECTAMENTE."
                )
            )