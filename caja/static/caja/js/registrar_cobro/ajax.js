
 // ======================================================
 // CENTRO MÉDICO SAN MARTÍN
 // AJAX - PRESTACIONES E IMPORTES
 // ======================================================


// ======================================================
// AJAX PRESTACIONES
// ======================================================

function inicializarPrestacionesAjax() {

    const tipo = document.getElementById("tipo_concepto");

    const prestacion = document.getElementById(
        "id_concepto_facturacion"
    );

    const turno = document.getElementById("id_turno");

    const importe = document.getElementById(
        "id_importe_particular"
    );

    const tipoCobertura = document.getElementById(
        "tipo_cobertura"
    );

    const btnAgregar = document.getElementById(
        "btn_agregar_prestacion"
    );

    if (
        !tipo ||
        !prestacion ||
        !turno ||
        !importe ||
        !tipoCobertura
    ) {
        console.error(
            "Faltan elementos para inicializar AJAX prestaciones."
        );
        return;
    }

    let solicitudActual = 0;

    // ==================================================
    // LIMPIAR PRESTACIONES
    // ==================================================

    function limpiarPrestaciones() {

        prestacion.innerHTML =
            '<option value="">---------</option>';

        importe.value = "";

        if (btnAgregar) {
            btnAgregar.disabled = true;
        }
    }

    // ==================================================
    // CARGAR NOMENCLADOR
    // ==================================================

    async function cargarPrestaciones() {

        const numeroSolicitud = ++solicitudActual;

        limpiarPrestaciones();

        const tipoSeleccionado = tipo.value;
        const turnoSeleccionado = turno.value;
        const origen = tipoCobertura.value;

        if (!tipoSeleccionado) {
            return;
        }

        if (!turnoSeleccionado) {

            mostrarError(
                "Debe seleccionar un turno antes de elegir el tipo de concepto."
            );

            tipo.value = "";
            return;
        }

        if (
            origen !== "PARTICULAR" &&
            origen !== "OBRA_SOCIAL"
        ) {

            mostrarError(
                "Debe seleccionar una modalidad de cobro."
            );

            return;
        }

        // ==============================================
        // CONSULTAR NOMENCLADOR
        // ==============================================

        const url =
            "/caja/ajax/prestaciones/?" +
            "tipo=" +
            encodeURIComponent(tipoSeleccionado) +
            "&turno_id=" +
            encodeURIComponent(turnoSeleccionado) +
            "&origen=" +
            encodeURIComponent(origen);

        try {

            const response = await fetch(url);

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.error ||
                    "No se pudieron obtener las prestaciones."
                );
            }

            // Ignorar respuestas anteriores.
            if (
                numeroSolicitud !== solicitudActual ||
                turno.value !== turnoSeleccionado ||
                tipo.value !== tipoSeleccionado ||
                tipoCobertura.value !== origen
            ) {
                return;
            }

            if (!Array.isArray(data)) {
                throw new Error(
                    "El servidor devolvió un nomenclador inválido."
                );
            }

            if (data.length === 0) {

                mostrarAdvertencia(
                    "No existen prestaciones disponibles para " +
                    "la modalidad y tipo de concepto seleccionados."
                );

                return;
            }

            data.forEach(function(item) {

                const option = document.createElement("option");

                option.value = item.id;
                option.textContent = item.nombre;

                // PARTICULAR / OBRA_SOCIAL
                option.dataset.origen = item.origen;

                prestacion.appendChild(option);
            });

        } catch (error) {

            if (numeroSolicitud !== solicitudActual) {
                return;
            }

            console.error(
                "Error cargando prestaciones:",
                error
            );

            mostrarError(error.message);
        }
    }

    // ==================================================
    // CAMBIO DE TIPO DE CONCEPTO
    // ==================================================

    tipo.addEventListener("change", cargarPrestaciones);

    // ==================================================
    // CAMBIO DE MODALIDAD DE COBRO
    // ==================================================

    const radioObraSocial = document.getElementById(
        "modalidad_obra_social"
    );

    const radioParticular = document.getElementById(
        "modalidad_particular"
    );

    if (radioObraSocial) {

        radioObraSocial.addEventListener(
            "change",
            function() {

                if (this.checked) {
                    cargarPrestaciones();
                }
            }
        );
    }

    if (radioParticular) {

        radioParticular.addEventListener(
            "change",
            function() {

                if (this.checked) {
                    cargarPrestaciones();
                }
            }
        );
    }

    // ==================================================
    // CAMBIO DE TURNO
    // ==================================================

    turno.addEventListener("change", function() {

        ++solicitudActual;
        limpiarPrestaciones();
    });
}


// ======================================================
// AJAX IMPORTE PRESTACIÓN
// ======================================================

function inicializarImporteAjax() {

    const prestacion = document.getElementById(
        "id_concepto_facturacion"
    );

    const importe = document.getElementById(
        "id_importe_particular"
    );

    const turno = document.getElementById("id_turno");

    const btnAgregar = document.getElementById(
        "btn_agregar_prestacion"
    );

    if (
        !prestacion ||
        !importe ||
        !turno
    ) {
        return;
    }

    let solicitudActual = 0;

    // ==================================================
    // CAMBIO DE PRESTACIÓN
    // ==================================================

    prestacion.addEventListener("change", async function() {

        const numeroSolicitud = ++solicitudActual;

        importe.value = "";

        if (btnAgregar) {
            btnAgregar.disabled = true;
        }

        const prestacionId = this.value;
        const turnoId = turno.value;

        if (!prestacionId) {
            return;
        }

        if (!turnoId) {

            mostrarError("Debe seleccionar un turno.");
            return;
        }

        const opcionSeleccionada =
            this.options[this.selectedIndex];

        const origen = opcionSeleccionada.dataset.origen;

        if (
            origen !== "PARTICULAR" &&
            origen !== "OBRA_SOCIAL"
        ) {

            mostrarError(
                "No se pudo determinar el origen de la prestación."
            );

            return;
        }

        // ==================================================
        // CONSULTAR IMPORTE
        // ==================================================

        const url =
            "/caja/ajax/importe-prestacion/?" +
            "prestacion_id=" +
            encodeURIComponent(prestacionId) +
            "&origen=" +
            encodeURIComponent(origen) +
            "&turno_id=" +
            encodeURIComponent(turnoId);

        try {

            const response = await fetch(url);

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.error ||
                    "No se pudo obtener el importe."
                );
            }

            // Evitar importes de selecciones anteriores.
            if (
                numeroSolicitud !== solicitudActual ||
                prestacion.value !== prestacionId ||
                turno.value !== turnoId ||
                !Array.from(prestacion.options).some(
                    option =>
                        option.value === prestacionId &&
                        option.dataset.origen === origen
                )
            ) {
                return;
            }

            // ==================================================
            // IMPORTE
            // ==================================================

            const valor = Number(data.importe);

            if (!Number.isFinite(valor) || valor < 0) {
                throw new Error(
                    "El servidor devolvió un importe inválido."
                );
            }

            importe.value = valor.toFixed(2);

            // ==================================================
            // COSEGURO
            // ==================================================

            opcionSeleccionada.dataset.tieneCoseguro =
                data.tiene_coseguro ? "1" : "0";

            opcionSeleccionada.dataset.importeCoseguro =
                parseFloat(
                    data.importe_coseguro || 0
                ).toFixed(2);

            // ==================================================
            // COPAGO
            // ==================================================

            opcionSeleccionada.dataset.tieneCopago =
                data.tiene_copago ? "1" : "0";

            opcionSeleccionada.dataset.importeCopago =
                parseFloat(
                    data.importe_copago || 0
                ).toFixed(2);

            // ==================================================
            // HABILITAR AGREGAR PRESTACIÓN
            // ==================================================

            if (btnAgregar) {
                btnAgregar.disabled = false;
            }

        } catch (error) {

            if (numeroSolicitud !== solicitudActual) {
                return;
            }

            console.error(
                "Error obteniendo importe:",
                error
            );

            importe.value = "";

            if (btnAgregar) {
                btnAgregar.disabled = true;
            }

            mostrarError(error.message);
        }
    });

    // ==================================================
    // INVALIDAR CONSULTAS AL CAMBIAR TURNO O MODALIDAD
    // ==================================================

    turno.addEventListener("change", function() {
        ++solicitudActual;
    });

    const radios = document.querySelectorAll(
        'input[name="modalidad_cobro"]'
    );

    radios.forEach(function(radio) {

        radio.addEventListener("change", function() {
            ++solicitudActual;
        });
    });
}
