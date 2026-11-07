
 // ======================================================
 // VALIDACIONES - CONSULTORIO MÉDICO SAN MARTÍN
 // ======================================================

function validarFormulario() {

    const mensajes = document.getElementById("mensajes");

    if (mensajes) {
        mensajes.innerHTML = "";
    }

    // ==========================================
    // VALIDAR TURNO
    // ==========================================

    const turno = document.getElementById("id_turno");

    if (!turno || !turno.value) {

        mostrarError(
            "Debe seleccionar un turno."
        );

        return false;
    }

    // ==========================================
    // VALIDAR PRESTACIONES
    // ==========================================

    if (
        typeof prestaciones === "undefined" ||
        !Array.isArray(prestaciones) ||
        prestaciones.length === 0
    ) {

        mostrarError(
            "Debe agregar al menos una prestación."
        );

        return false;
    }

    // ==========================================
    // VALIDAR ORIGEN DE PRESTACIONES
    // ==========================================

    for (const prestacion of prestaciones) {

        if (
            prestacion.origen !== "PARTICULAR" &&
            prestacion.origen !== "OBRA_SOCIAL"
        ) {

            mostrarError(
                "Una de las prestaciones tiene una modalidad de cobro inválida."
            );

            return false;
        }
    }

    // ==========================================
    // OBTENER TOTALES
    // ==========================================

    const totalPrestaciones = Number(
        obtenerTotalPrestaciones()
    );

    const totalMedios = Number(
        obtenerTotalMediosPago()
    );

    const saldoPendiente = Number(
        obtenerSaldoPendiente()
    );

    // ==========================================
    // VALIDAR IMPORTES
    // ==========================================

    if (
        !Number.isFinite(totalPrestaciones) ||
        !Number.isFinite(totalMedios) ||
        !Number.isFinite(saldoPendiente)
    ) {

        mostrarError(
            "Los importes del cobro no son válidos."
        );

        return false;
    }

    // ==========================================
    // VALIDAR SALDO PENDIENTE
    // ==========================================

    if (saldoPendiente > 0.01) {

        mostrarError(

            "El cobro no puede registrarse.<br><br>" +

            "<strong>Total Prestaciones:</strong> $" +
            totalPrestaciones.toFixed(2) +

            "<br>" +

            "<strong>Total Medios de Pago:</strong> $" +
            totalMedios.toFixed(2) +

            "<br><br>" +

            "<strong>Faltan cobrar:</strong> $" +
            saldoPendiente.toFixed(2)
        );

        return false;
    }

    // ==========================================
    // VALIDAR EXCEDENTE
    // ==========================================

    if (saldoPendiente < -0.01) {

        mostrarError(

            "El cobro no puede registrarse.<br><br>" +

            "<strong>Total Prestaciones:</strong> $" +
            totalPrestaciones.toFixed(2) +

            "<br>" +

            "<strong>Total Medios de Pago:</strong> $" +
            totalMedios.toFixed(2) +

            "<br><br>" +

            "<strong>Existe un excedente de:</strong> $" +
            Math.abs(saldoPendiente).toFixed(2)
        );

        return false;
    }

    // ==========================================
    // VALIDACIÓN CORRECTA
    // ==========================================

    return true;
}
