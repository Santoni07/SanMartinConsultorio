
 // ======================================================
 // CONSTANCIA DE PRESTACIÓN - OBRA SOCIAL
 // CONSULTORIO MÉDICO SAN MARTÍN
 // ======================================================

function inicializarConstanciaPrestacion() {

    const boton = document.getElementById(
        "btn_imprimir_constancia"
    );

    const formulario = document.getElementById(
        "form_registrar_cobro"
    );

    const turno = document.getElementById(
        "id_turno"
    );

    const detallesJson = document.getElementById(
        "detalles_json"
    );

    if (
        !boton ||
        !formulario ||
        !turno ||
        !detallesJson
    ) {

        console.error(
            "No se pudieron inicializar los controles de la constancia."
        );

        return;
    }

    // ==================================================
    // OBTENER PRESTACIONES DE OBRA SOCIAL
    // ==================================================

    function obtenerPrestacionesObraSocial() {

        if (
            typeof prestaciones === "undefined" ||
            !Array.isArray(prestaciones)
        ) {
            return [];
        }

        return prestaciones.filter(function(item) {

            return item.origen === "OBRA_SOCIAL";

        });
    }

    // ==================================================
    // ACTUALIZAR BOTÓN DE CONSTANCIA
    // ==================================================

    window.actualizarBotonConstancia = function() {

        const hayTurno = turno.value !== "";

        const prestacionesObraSocial =
            obtenerPrestacionesObraSocial();

        const hayPrestacionesObraSocial =
            prestacionesObraSocial.length > 0;

        boton.disabled = !(
            hayTurno &&
            hayPrestacionesObraSocial
        );

    };

    // ==================================================
    // IMPRIMIR CONSTANCIA
    // ==================================================

    boton.addEventListener("click", function(event) {

        event.preventDefault();

        if (boton.disabled) {
            return;
        }

        const prestacionesObraSocial =
            obtenerPrestacionesObraSocial();

        if (
            !turno.value ||
            prestacionesObraSocial.length === 0
        ) {

            if (typeof mostrarError === "function") {
                mostrarError(
                    "Debe agregar al menos una prestación " +
                    "de obra social para imprimir la constancia."
                );
            }

            window.actualizarBotonConstancia();
            return;
        }

        // ==========================================
        // GUARDAR DETALLES ORIGINALES
        // ==========================================

        const detallesOriginales = detallesJson.value;

        const actionOriginal =
            formulario.getAttribute("action");

        const targetOriginal =
            formulario.getAttribute("target");

        // ==========================================
        // ENVIAR SOLAMENTE PRESTACIONES DE OS
        // ==========================================

        try {

            detallesJson.value = JSON.stringify(
                prestacionesObraSocial
            );

            formulario.setAttribute(
                "action",
                "/caja/constancia-prestacion/"
            );

            formulario.setAttribute(
                "target",
                "_blank"
            );

            formulario.submit();

        } finally {

            // ======================================
            // RESTAURAR DETALLES DEL COBRO
            // ======================================

            detallesJson.value = detallesOriginales;

            // ======================================
            // RESTAURAR ACTION
            // ======================================

            if (actionOriginal !== null) {

                formulario.setAttribute(
                    "action",
                    actionOriginal
                );

            } else {

                formulario.removeAttribute("action");
            }

            // ======================================
            // RESTAURAR TARGET
            // ======================================

            if (targetOriginal !== null) {

                formulario.setAttribute(
                    "target",
                    targetOriginal
                );

            } else {

                formulario.removeAttribute("target");
            }
        }
    });

    // ==================================================
    // CAMBIO DE TURNO
    // ==================================================

    turno.addEventListener("change", function() {

        window.actualizarBotonConstancia();

    });

    // ==================================================
    // ESTADO INICIAL
    // ==================================================

    window.actualizarBotonConstancia();
}
