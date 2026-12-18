from django.db import models
from django.conf import settings
from django.db import models
from paciente.models import Paciente
from medicos.models import Medico
from turnos.models import Turnos

class HistoriaClinica(models.Model):

    paciente = models.OneToOneField(
        Paciente,
        on_delete=models.CASCADE
    )

    fecha_creacion = models.DateTimeField(
        auto_now_add=True
    )

    observaciones_generales = models.TextField(
        blank=True,
        null=True
    )

    antecedentes_patologicos = models.TextField(
        blank=True,
        null=True
    )

    antecedentes_alergicos = models.TextField(
        blank=True,
        null=True
    )

    antecedentes_toxicos = models.TextField(
        blank=True,
        null=True
    )

    antecedentes_quirurgicos = models.TextField(
        blank=True,
        null=True
    )

    medicacion_base = models.TextField(
        blank=True,
        null=True
    )

    def __str__(self):
        return f"Historia Clínica de {self.paciente}"

class ConsultaMedica(models.Model):

    ESTADOS_CONSULTA = [
        ('BORRADOR', 'Borrador'),
        ('FINALIZADA', 'Finalizada'),
    ]

    estado = models.CharField(
        max_length=15,
        choices=ESTADOS_CONSULTA,
        default='BORRADOR'
    )

    historia_clinica = models.ForeignKey(
        HistoriaClinica,
        on_delete=models.CASCADE,
        related_name='consultas'
    )

    medico = models.ForeignKey(
        Medico,
        on_delete=models.SET_NULL,
        null=True
    )

    fecha = models.DateField()

    motivo = models.CharField(max_length=255)

    examen_fisico = models.TextField(
        blank=True,
        null=True
    )

    diagnostico = models.TextField()

    tratamiento = models.TextField()

    observaciones = models.TextField(
        blank=True,
        null=True
    )

    turno = models.OneToOneField(
        Turnos,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='consulta'
    )

    # NUEVO
    sobreturno = models.OneToOneField(
        'turnos.Sobreturno',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='consulta'
    )

    def __str__(self):

        paciente = self.historia_clinica.paciente

        if self.turno:
            return f"Consulta Turno - {paciente} - {self.fecha}"

        if self.sobreturno:
            return f"Consulta Sobreturno - {paciente} - {self.fecha}"

        return f"Consulta de {paciente} el {self.fecha}"
    

class ModificacionConsultaMedica(models.Model):

    consulta = models.ForeignKey(
        ConsultaMedica,
        on_delete=models.PROTECT,
        related_name='modificaciones'
    )

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True
    )

    fecha_modificacion = models.DateTimeField(
        auto_now_add=True
    )

    motivo_modificacion = models.TextField()

    datos_anteriores = models.JSONField()

    datos_modificados = models.JSONField()

    class Meta:

        ordering = ['-fecha_modificacion']

        verbose_name = 'Modificación de consulta médica'

        verbose_name_plural = 'Modificaciones de consultas médicas'

    def __str__(self):

        return (
            f"Modificación consulta #{self.consulta_id} "
            f"- {self.fecha_modificacion}"
        )