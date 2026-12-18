from io import BytesIO
from xml.sax.saxutils import escape

from django.contrib.staticfiles import finders
from django.utils import timezone

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    KeepTogether,
)


def generar_historia_clinica_pdf(
    paciente,
    historia,
    consultas,
    estudios_generales,
    mes=None,
    anio=None
):

    buffer = BytesIO()

    # ==========================================
    # IDENTIDAD VISUAL
    # ==========================================

    AZUL = colors.HexColor("#12374C")
    CELESTE = colors.HexColor("#2998AE")
    FONDO = colors.HexColor("#F0F5F8")
    BORDE = colors.HexColor("#D5E1E8")
    GRIS = colors.HexColor("#42677D")
    TEXTO = colors.HexColor("#263746")
    BLANCO = colors.white

    ANCHO, ALTO = A4

    margen = 18 * mm

    documento = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=margen,
        leftMargin=margen,
        topMargin=45 * mm,
        bottomMargin=24 * mm,
        title="Historia Clínica",
        author="Centro Médico San Martín",
    )

    elementos = []

    ancho_util = documento.width - 12

    fecha_emision = timezone.localtime().strftime(
        "%d/%m/%Y %H:%M"
    )

    nombre_paciente = (
        f"{paciente.apellido}, {paciente.nombre}"
    ).upper()

    ruta_logo = finders.find("core/img/logo.jpg")

    # ==========================================
    # ESTILOS
    # ==========================================

    estilos = {

        "titulo": ParagraphStyle(
            name="Titulo",
            fontName="Helvetica-Bold",
            fontSize=25,
            leading=30,
            textColor=AZUL,
            spaceAfter=5,
        ),

        "subtitulo": ParagraphStyle(
            name="Subtitulo",
            fontName="Helvetica",
            fontSize=10,
            leading=14,
            textColor=GRIS,
            spaceAfter=12,
        ),

        "paciente": ParagraphStyle(
            name="Paciente",
            fontName="Helvetica-Bold",
            fontSize=17,
            leading=22,
            textColor=AZUL,
        ),

        "etiqueta": ParagraphStyle(
            name="Etiqueta",
            fontName="Helvetica-Bold",
            fontSize=8,
            leading=11,
            textColor=GRIS,
            spaceAfter=3,
        ),

        "dato": ParagraphStyle(
            name="Dato",
            fontName="Helvetica-Bold",
            fontSize=11,
            leading=15,
            textColor=TEXTO,
        ),

        "texto": ParagraphStyle(
            name="Texto",
            fontName="Helvetica",
            fontSize=10,
            leading=15,
            textColor=TEXTO,
            alignment=TA_LEFT,
            spaceAfter=7,
            splitLongWords=True,
        ),

        "seccion": ParagraphStyle(
            name="Seccion",
            fontName="Helvetica-Bold",
            fontSize=14,
            leading=19,
            textColor=AZUL,
            keepWithNext=True,
        ),

        "consulta": ParagraphStyle(
            name="Consulta",
            fontName="Helvetica-Bold",
            fontSize=12,
            leading=17,
            textColor=BLANCO,
        ),

        "profesional": ParagraphStyle(
            name="Profesional",
            fontName="Helvetica",
            fontSize=10,
            leading=14,
            textColor=colors.HexColor("#C9E0EB"),
        ),

        "estudio": ParagraphStyle(
            name="Estudio",
            fontName="Helvetica-Bold",
            fontSize=10,
            leading=14,
            textColor=AZUL,
            spaceAfter=5,
            keepWithNext=True,
        ),

    }

    # ==========================================
    # FUNCIONES AUXILIARES
    # ==========================================

    def limpiar(valor):

            if callable(valor):
                valor = valor()

            if valor is None:
                return "Sin datos registrados."

            valor = str(valor).strip()

            if not valor:
                return "Sin datos registrados."

            if valor.lower() in ("none", "no"):
                return "No"

            return escape(valor).replace(
                "\r\n", "\n"
            ).replace(
                "\r", "\n"
            ).replace(
                "\n", "<br/>"
            )

    def parrafo(valor, estilo="texto"):

        return Paragraph(
            limpiar(valor),
            estilos[estilo]
        )

    def campo(titulo, valor):

        etiqueta = Paragraph(
            escape(titulo.upper()),
            estilos["etiqueta"]
        )

        etiqueta.keepWithNext = True

        elementos.append(etiqueta)

        elementos.append(
            parrafo(valor)
        )

    def dato_ficha(titulo, valor):

        return [
            parrafo(titulo.upper(), "etiqueta"),
            parrafo(valor, "dato"),
        ]

    def seccion(numero, titulo):

        elementos.append(Spacer(1, 17))

        tabla = Table(
            [
                [
                    "",
                    Paragraph(
                        f"{numero}. {escape(titulo)}",
                        estilos["seccion"]
                    )
                ]
            ],
            colWidths=[
                4,
                ancho_util - 4
            ]
        )

        tabla.setStyle(TableStyle([

            ("BACKGROUND", (0, 0), (0, 0), CELESTE),

            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),

            ("LEFTPADDING", (1, 0), (1, 0), 10),

            ("TOPPADDING", (0, 0), (-1, -1), 4),

            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),

        ]))

        tabla.keepWithNext = True

        elementos.append(tabla)
        elementos.append(Spacer(1, 10))

    def separador():

        tabla = Table(
            [[""]],
            colWidths=[ancho_util],
            rowHeights=[1]
        )

        tabla.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), BORDE),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ]))

        elementos.append(tabla)
        elementos.append(Spacer(1, 8))

    def agregar_estudio(estudio):

        fecha = estudio.fecha.strftime("%d/%m/%Y")

        titulo = (
            f"{estudio.get_tipo_display()} - {fecha}"
        )

        encabezado = Table(
            [[parrafo(titulo, "estudio")]],
            colWidths=[ancho_util]
        )

        encabezado.setStyle(TableStyle([

            ("BACKGROUND", (0, 0), (-1, -1), FONDO),

            ("BOX", (0, 0), (-1, -1), 0.5, BORDE),

            ("LEFTPADDING", (0, 0), (-1, -1), 10),

            ("TOPPADDING", (0, 0), (-1, -1), 7),

            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),

        ]))

        encabezado.keepWithNext = True

        elementos.append(encabezado)
        elementos.append(Spacer(1, 6))

        campo("Descripción", estudio.descripcion)

        campo(
            "Archivo adjunto",
            "Disponible en el sistema"
            if estudio.archivo
            else "Sin archivo adjunto"
        )

        elementos.append(Spacer(1, 8))

    # ==========================================
    # ENCABEZADO Y PIE DE TODAS LAS PÁGINAS
    # ==========================================

    def decorar_pagina(canvas, doc):

        canvas.saveState()

        # Franja institucional

        canvas.setFillColor(AZUL)

        canvas.rect(
            0,
            ALTO - 32 * mm,
            ANCHO,
            32 * mm,
            fill=1,
            stroke=0
        )

        canvas.setFillColor(CELESTE)

        canvas.rect(
            0,
            ALTO - 34 * mm,
            ANCHO,
            2 * mm,
            fill=1,
            stroke=0
        )

        # Logo institucional

        posicion_texto = margen

        if ruta_logo:

            logo = ImageReader(ruta_logo)

            canvas.setFillColor(BLANCO)

            canvas.roundRect(
                margen,
                ALTO - 26 * mm,
                24 * mm,
                21 * mm,
                3 * mm,
                fill=1,
                stroke=0
            )

            canvas.drawImage(
                logo,
                margen + 2 * mm,
                ALTO - 24 * mm,
                width=20 * mm,
                height=17 * mm,
                preserveAspectRatio=True,
                anchor="c",
                mask="auto"
            )

            posicion_texto = margen + 29 * mm

        # Nombre institucional

        canvas.setFillColor(BLANCO)

        canvas.setFont("Helvetica", 12)

        canvas.drawString(
            posicion_texto,
            ALTO - 12 * mm,
            "CENTRO MÉDICO"
        )

        canvas.setFont("Helvetica-Bold", 23)

        canvas.drawString(
            posicion_texto,
            ALTO - 21 * mm,
            "SAN MARTÍN"
        )

        canvas.setFillColor(
            colors.HexColor("#BCD8E5")
        )

        canvas.setFont("Helvetica", 9)

        canvas.drawString(
            posicion_texto,
            ALTO - 27 * mm,
            "Atención médica integral"
        )

        # Identificación en todas las páginas

        canvas.setFillColor(GRIS)
        canvas.setFont("Helvetica", 8)

        identificacion = (
            f"{nombre_paciente} | DNI: {paciente.dni}"
        )

        while (
            canvas.stringWidth(
                identificacion, "Helvetica", 8
            ) > ANCHO - 2 * margen
        ):
            identificacion = identificacion[:-4] + "..."

        canvas.drawString(
            margen,
            ALTO - 40 * mm,
            identificacion
        )

        # Pie de página

        canvas.setStrokeColor(BORDE)

        canvas.line(
            margen,
            19 * mm,
            ANCHO - margen,
            19 * mm
        )

        canvas.setFillColor(AZUL)
        canvas.setFont("Helvetica-Bold", 8)

        canvas.drawString(
            margen,
            14 * mm,
            "DOCUMENTO MÉDICO CONFIDENCIAL"
        )

        canvas.setFillColor(GRIS)
        canvas.setFont("Helvetica", 8)

        canvas.drawString(
            margen,
            9 * mm,
            f"Centro Médico San Martín | {fecha_emision}"
        )

        canvas.drawRightString(
            ANCHO - margen,
            14 * mm,
            f"Página {doc.page}"
        )

        canvas.restoreState()

    # ==========================================
    # TÍTULO DEL DOCUMENTO
    # ==========================================

    elementos.append(
        parrafo("Historia clínica", "titulo")
    )

    elementos.append(
        parrafo(
            "Registro médico del paciente",
            "subtitulo"
        )
    )

    if mes or anio:

        periodo = []

        if mes:
            periodo.append(f"Mes: {mes}")

        if anio:
            periodo.append(f"Año: {anio}")

        campo(
            "Período de consultas y estudios",
            " | ".join(periodo)
        )

    else:

        campo(
            "Tipo de documento",
            "Historia clínica completa"
        )

    campo("Fecha de emisión", fecha_emision)

    elementos.append(Spacer(1, 8))

    # ==========================================
    # FICHA DEL PACIENTE
    # ==========================================

    obra_social = getattr(
        paciente,
        "obrasocial",
        None
    )

    nombre_obra_social = (
        getattr(obra_social, "nombre", str(obra_social))
        if obra_social
        else "Sin obra social"
    )

    edad = getattr(paciente, "edad", None)

    if callable(edad):
        edad = edad()

    ficha = Table(

        [
            [
                parrafo(
                    "IDENTIFICACIÓN DEL PACIENTE",
                    "etiqueta"
                ),
                ""
            ],

            [
                parrafo(
                    nombre_paciente,
                    "paciente"
                ),
                ""
            ],

            [
                dato_ficha(
                    "Documento",
                    paciente.dni
                ),

                dato_ficha(
                    "Edad actual",
                    f"{edad} años"
                    if edad is not None
                    else "Sin datos"
                )
            ],

            [
                dato_ficha(
                    "Obra social",
                    nombre_obra_social
                ),

                dato_ficha(
                    "Historia clínica",
                    f"N.º {historia.id:06d}"
                    if historia
                    else "Sin historia registrada"
                )
            ],

        ],

        colWidths=[
            ancho_util / 2,
            ancho_util / 2
        ]
    )

    ficha.setStyle(TableStyle([

        ("SPAN", (0, 0), (1, 0)),

        ("SPAN", (0, 1), (1, 1)),

        ("BACKGROUND", (0, 0), (-1, -1), FONDO),

        ("BOX", (0, 0), (-1, -1), 0.6, BORDE),

        ("VALIGN", (0, 0), (-1, -1), "TOP"),

        ("LEFTPADDING", (0, 0), (-1, -1), 13),

        ("RIGHTPADDING", (0, 0), (-1, -1), 13),

        ("TOPPADDING", (0, 0), (-1, -1), 8),

        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),

    ]))

    elementos.append(
        KeepTogether([ficha])
    )

    # ==========================================
    # 01. ANTECEDENTES MÉDICOS
    # ==========================================

    seccion("01", "Antecedentes médicos")

    if historia:

        antecedentes = [

            (
                "Antecedentes patológicos",
                historia.antecedentes_patologicos
            ),

            (
                "Antecedentes alérgicos",
                historia.antecedentes_alergicos
            ),

            (
                "Antecedentes quirúrgicos",
                historia.antecedentes_quirurgicos
            ),

            (
                "Antecedentes tóxicos",
                historia.antecedentes_toxicos
            ),

            (
                "Medicación habitual",
                historia.medicacion_base
            ),

            (
                "Observaciones generales",
                historia.observaciones_generales
            ),

        ]

        for titulo, valor in antecedentes:

            campo(titulo, valor)
            separador()

    else:

        elementos.append(
            parrafo(
                "No hay antecedentes médicos registrados."
            )
        )

    # ==========================================
    # 02. EVOLUCIÓN CLÍNICA
    # ==========================================

    seccion("02", "Evolución clínica")

    meses = [

        "enero", "febrero", "marzo",
        "abril", "mayo", "junio",
        "julio", "agosto", "septiembre",
        "octubre", "noviembre", "diciembre"

    ]

    if consultas:

        for consulta in consultas:

            fecha = consulta.fecha

            fecha_formateada = (
                f"{fecha.day} de "
                f"{meses[fecha.month - 1]} "
                f"de {fecha.year}"
            )

            profesional = (
                str(consulta.medico)
                if consulta.medico
                else "Profesional no registrado"
            )

            tipo = (

                "Sobreturno"
                if consulta.sobreturno_id

                else "Turno"
                if consulta.turno_id

                else "Consulta médica"

            )

            encabezado = Table(

                [
                    [
                        parrafo(
                            fecha_formateada,
                            "consulta"
                        )
                    ],

                    [
                        parrafo(
                            profesional,
                            "profesional"
                        )
                    ],

                    [
                        parrafo(
                            tipo,
                            "profesional"
                        )
                    ],

                ],

                colWidths=[ancho_util]

            )

            encabezado.setStyle(TableStyle([

                ("BACKGROUND", (0, 0), (-1, -1), AZUL),

                ("LEFTPADDING", (0, 0), (-1, -1), 12),

                ("RIGHTPADDING", (0, 0), (-1, -1), 12),

                ("TOPPADDING", (0, 0), (-1, -1), 5),

                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),

            ]))

            encabezado.keepWithNext = True

            elementos.append(encabezado)
            elementos.append(Spacer(1, 12))

            campo(
                "Motivo de consulta",
                consulta.motivo
            )

            campo(
                "Examen físico",
                consulta.examen_fisico
            )

            campo(
                "Diagnóstico",
                consulta.diagnostico
            )

            campo(
                "Tratamiento",
                consulta.tratamiento
            )

            campo(
                "Observaciones",
                consulta.observaciones
            )

            estudios = list(
                consulta.estudios.all()
            )

            if estudios:

                elementos.append(Spacer(1, 6))

                elementos.append(
                    parrafo(
                        "ESTUDIOS ASOCIADOS",
                        "estudio"
                    )
                )

                for estudio in estudios:

                    agregar_estudio(estudio)

            elementos.append(Spacer(1, 10))

            separador()

            elementos.append(Spacer(1, 8))

    else:

        elementos.append(
            parrafo(
                "No hay consultas finalizadas "
                "para el período seleccionado."
            )
        )

    # ==========================================
    # 03. ESTUDIOS GENERALES
    # ==========================================

    seccion("03", "Estudios generales")

    if estudios_generales:

        for estudio in estudios_generales:

            agregar_estudio(estudio)

    else:

        elementos.append(
            parrafo(
                "No hay estudios generales registrados "
                "para el período seleccionado."
            )
        )

    # ==========================================
    # GENERAR DOCUMENTO
    # ==========================================

    documento.build(

        elementos,

        onFirstPage=decorar_pagina,

        onLaterPages=decorar_pagina

    )

    buffer.seek(0)

    return buffer