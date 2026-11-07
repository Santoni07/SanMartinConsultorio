
 // ======================================================
 // RESUMEN - CONSULTORIO MÉDICO SAN MARTÍN
 // ======================================================

function actualizarResumen() {

    // ==========================================
    // VALOR TOTAL DE LAS PRESTACIONES
    // ==========================================

    const totalPrestacionesCalculado =
        obtenerTotalPrestaciones();

    // ==========================================
    // TOTALES A COBRAR AL PACIENTE
    // ==========================================

    let totalACobrarPaciente = 0;
    let totalCoseguros = 0;
    let totalCopagos = 0;
    let totalParticular = 0;

    let hayObraSocial = false;
    let hayParticular = false;

    // ==========================================
    // RECORRER PRESTACIONES
    // ==========================================

    prestaciones.forEach(function(item) {

        const cantidad = parseFloat(
            item.cantidad || 0
        );

        const importe = parseFloat(
            item.importe || 0
        );

        const subtotal = cantidad * importe;

        // ======================================
        // PARTICULAR
        // ======================================

        if (item.origen === "PARTICULAR") {

            hayParticular = true;

            totalParticular += subtotal;

            totalACobrarPaciente += subtotal;
        }

        // ======================================
        // OBRA SOCIAL
        // ======================================

        else if (item.origen === "OBRA_SOCIAL") {

            hayObraSocial = true;

            // ==================================
            // COSEGURO
            // ==================================

            const tieneCoseguro =
                item.tiene_coseguro === true ||
                item.tiene_coseguro === "true" ||
                item.tiene_coseguro === 1 ||
                item.tiene_coseguro === "1";

            const importeCoseguro = parseFloat(
                item.importe_coseguro || 0
            );

            if (tieneCoseguro) {

                const subtotalCoseguro =
                    cantidad * importeCoseguro;

                totalCoseguros += subtotalCoseguro;

                totalACobrarPaciente += subtotalCoseguro;
            }

            // ==================================
            // COPAGO
            // ==================================

            const tieneCopago =
                item.tiene_copago === true ||
                item.tiene_copago === "true" ||
                item.tiene_copago === 1 ||
                item.tiene_copago === "1";

            const importeCopago = parseFloat(
                item.importe_copago || 0
            );

            if (tieneCopago) {

                const subtotalCopago =
                    cantidad * importeCopago;

                totalCopagos += subtotalCopago;

                totalACobrarPaciente += subtotalCopago;
            }
        }
    });

    // ==========================================
    // TOTAL A CARGO DE OBRA SOCIAL
    // ==========================================
    //
    // El coseguro se descuenta del valor OS.
    // El copago NO se descuenta del valor OS.
    // ==========================================

    const totalObraSocial = prestaciones.reduce(
        function(total, item) {

            if (item.origen !== "OBRA_SOCIAL") {
                return total;
            }

            const cantidad = parseFloat(
                item.cantidad || 0
            );

            const importe = parseFloat(
                item.importe || 0
            );

            const tieneCoseguro =
                item.tiene_coseguro === true ||
                item.tiene_coseguro === "true" ||
                item.tiene_coseguro === 1 ||
                item.tiene_coseguro === "1";

            const coseguro = parseFloat(
                item.importe_coseguro || 0
            );

            const subtotal = cantidad * importe;

            const subtotalCoseguro = tieneCoseguro
                ? cantidad * coseguro
                : 0;

            return total + subtotal - subtotalCoseguro;

        },
        0
    );

    // ==========================================
    // MEDIOS DE PAGO
    // ==========================================

    const totalMediosCalculado =
        obtenerTotalMediosPago();

    // ==========================================
    // SALDO REAL DEL PACIENTE
    // ==========================================

    const saldoPendiente =
        totalACobrarPaciente - totalMediosCalculado;

    const pagoCorrecto =
        Number.isFinite(saldoPendiente) &&
        Math.abs(saldoPendiente) <= 0.01;

    // ==========================================
    // MOSTRAR TOTAL PRESTACIONES
    // ==========================================

    const elementoTotalPrestaciones =
        document.getElementById(
            "total_prestaciones"
        );

    if (elementoTotalPrestaciones) {

        elementoTotalPrestaciones.innerHTML =
            "$ " +
            formatoMoneda(totalPrestacionesCalculado);
    }

    const resumenPrestaciones =
        document.getElementById(
            "resumen_total_prestaciones"
        );

    if (resumenPrestaciones) {

        resumenPrestaciones.innerHTML =
            "$ " +
            formatoMoneda(totalPrestacionesCalculado);
    }

    // ==========================================
    // MOSTRAR MEDIOS DE PAGO
    // ==========================================

    const elementoTotalMedios =
        document.getElementById(
            "total_medios_pago"
        );

    if (elementoTotalMedios) {

        elementoTotalMedios.innerHTML =
            "$ " +
            formatoMoneda(totalMediosCalculado);
    }

    const resumenMedios =
        document.getElementById(
            "resumen_total_medios"
        );

    if (resumenMedios) {

        resumenMedios.innerHTML =
            "$ " +
            formatoMoneda(totalMediosCalculado);
    }

    // ==========================================
    // MOSTRAR SALDO PENDIENTE
    // ==========================================

    const saldo = document.getElementById(
        "saldo_pendiente"
    );

    if (saldo) {

        saldo.innerHTML =
            "$ " +
            formatoMoneda(saldoPendiente);

        if (pagoCorrecto) {

            saldo.className = "text-success";

        } else if (saldoPendiente > 0) {

            saldo.className = "text-warning";

        } else {

            saldo.className = "text-danger";
        }
    }

    // ==========================================
    // ESTADO DEL PAGO
    // ==========================================

    const estado = document.getElementById(
        "estado_pago"
    );

    if (estado) {

        // ======================================
        // SIN PRESTACIONES
        // ======================================

        if (prestaciones.length === 0) {

            estado.className =
                "text-secondary fw-bold";

            estado.textContent =
                "Aún no hay prestaciones cargadas.";
        }

        // ======================================
        // IMPORTES INVÁLIDOS
        // ======================================

        else if (
            !Number.isFinite(totalACobrarPaciente) ||
            !Number.isFinite(totalMediosCalculado) ||
            !Number.isFinite(totalPrestacionesCalculado)
        ) {

            estado.className =
                "text-danger fw-bold";

            estado.textContent =
                "Los importes del cobro no son válidos.";
        }

        // ======================================
        // OBRA SOCIAL SIN COSEGURO NI COPAGO
        // ======================================

        else if (
            hayObraSocial &&
            !hayParticular &&
            totalCoseguros === 0 &&
            totalCopagos === 0 &&
            totalMediosCalculado === 0
        ) {

            estado.className =
                "text-primary fw-bold";

            estado.textContent =
                "✔ Prestación a cargo de la Obra Social";
        }

        // ======================================
        // PAGO COMPLETO
        // ======================================

        else if (pagoCorrecto) {

            estado.className =
                "text-success fw-bold";

            if (hayObraSocial && hayParticular) {

                estado.textContent =
                    "✔ Cobro mixto completado: " +
                    "Particular y Obra Social.";

            } else if (
                hayObraSocial &&
                totalCoseguros > 0 &&
                totalCopagos > 0
            ) {

                estado.textContent =
                    "✔ Coseguro y Copago abonados completamente";

            } else if (
                hayObraSocial &&
                totalCopagos > 0
            ) {

                estado.textContent =
                    "✔ Copago abonado completamente";

            } else if (
                hayObraSocial &&
                totalCoseguros > 0
            ) {

                estado.textContent =
                    "✔ Coseguro abonado completamente";

            } else {

                estado.textContent =
                    "✔ Pago completo";
            }
        }

        // ======================================
        // SALDO PENDIENTE
        // ======================================

        else if (saldoPendiente > 0) {

            estado.className =
                "text-warning fw-bold";

            estado.textContent =
                "⚠ Faltan cobrar $ " +
                formatoMoneda(saldoPendiente);
        }

        // ======================================
        // EXCEDENTE
        // ======================================

        else {

            estado.className =
                "text-danger fw-bold";

            estado.textContent =
                "✖ Exceso de $ " +
                formatoMoneda(
                    Math.abs(saldoPendiente)
                );
        }
    }

    // ==========================================
    // BOTÓN GUARDAR
    // ==========================================

    const btnGuardar = document.getElementById(
        "btn_guardar_cobro"
    );

    if (btnGuardar) {

        const hayPrestaciones =
            prestaciones.length > 0;

        const importesValidos =
            Number.isFinite(totalPrestacionesCalculado) &&
            Number.isFinite(totalACobrarPaciente) &&
            Number.isFinite(totalMediosCalculado) &&
            totalPrestacionesCalculado >= 0 &&
            totalACobrarPaciente >= 0 &&
            totalMediosCalculado >= 0;

        btnGuardar.disabled = !(
            hayPrestaciones &&
            importesValidos &&
            pagoCorrecto
        );
    }

    // ==========================================
    // ACTUALIZAR CONSTANCIA
    // ==========================================

    if (
        typeof actualizarBotonConstancia === "function"
    ) {
        actualizarBotonConstancia();
    }

    // ==========================================
    // DEBUG (DESACTIVADO)
    // ==========================================

    /*
    console.log({
        totalPrestaciones: totalPrestacionesCalculado,
        totalParticular: totalParticular,
        totalObraSocial: totalObraSocial,
        totalCoseguros: totalCoseguros,
        totalCopagos: totalCopagos,
        totalACobrarPaciente: totalACobrarPaciente,
        totalMedios: totalMediosCalculado,
        saldoPendiente: saldoPendiente
    });
    */
}
