
 // ======================================================
 // COBERTURA DEL PACIENTE - CONSULTORIO SAN MARTÍN
 // ======================================================

function inicializarCobertura() {

    const turno = document.getElementById("id_turno");
    const contenedor = document.getElementById("contenedor_cobertura");
    const paciente = document.getElementById("cobertura_paciente");
    const obraSocial = document.getElementById("cobertura_obra_social");
    const plan = document.getElementById("cobertura_plan");
    const tipoCobertura = document.getElementById("tipo_cobertura");

    const contenedorModalidad = document.getElementById(
        "contenedor_modalidad_cobro"
    );

    const opcionesModalidad = document.getElementById(
        "opciones_modalidad_cobro"
    );

    const radioObraSocial = document.getElementById(
        "modalidad_obra_social"
    );

    const radioParticular = document.getElementById(
        "modalidad_particular"
    );

    const labelObraSocial = document.getElementById(
        "label_modalidad_obra_social"
    );

    const particularAutomatico = document.getElementById(
        "modalidad_particular_automatica"
    );

    const advertencia = document.getElementById(
        "advertencia_modalidad_cobro"
    );

    const tipoConcepto = document.getElementById("tipo_concepto");
    const selectPrestacion = document.getElementById(
        "id_concepto_facturacion"
    );

    const importe = document.getElementById(
        "id_importe_particular"
    );

    const btnAgregar = document.getElementById(
        "btn_agregar_prestacion"
    );

    if (
        !turno ||
        !contenedor ||
        !paciente ||
        !obraSocial ||
        !plan ||
        !tipoCobertura ||
        !contenedorModalidad ||
        !opcionesModalidad ||
        !radioObraSocial ||
        !radioParticular ||
        !labelObraSocial ||
        !particularAutomatico ||
        !advertencia
    ) {
        console.error(
            "Faltan elementos HTML para inicializar la cobertura."
        );
        return;
    }

    // ======================================================
    // LIMPIAR SELECTORES
    // ======================================================

    function limpiarSeleccionPrestacion() {

        if (tipoConcepto) {
            tipoConcepto.value = "";
        }

        if (selectPrestacion) {
            selectPrestacion.innerHTML =
                '<option value="">---------</option>';
        }

        if (importe) {
            importe.value = "";
        }

        if (btnAgregar) {
            btnAgregar.disabled = true;
        }
    }

    // ======================================================
    // LIMPIAR COBERTURA
    // ======================================================

    function limpiarCobertura() {

        contenedor.classList.add("d-none");
        contenedorModalidad.classList.add("d-none");

        opcionesModalidad.classList.add("d-none");
        particularAutomatico.classList.add("d-none");
        advertencia.classList.add("d-none");

        advertencia.textContent = "";

        paciente.textContent = "-";
        obraSocial.textContent = "-";
        plan.textContent = "-";

        tipoCobertura.value = "";

        radioObraSocial.checked = false;
        radioParticular.checked = false;

        radioObraSocial.disabled = false;

        limpiarSeleccionPrestacion();

        if (typeof actualizarBotonConstancia === "function") {
            actualizarBotonConstancia();
        }
    }

    // ======================================================
    // CAMBIAR MODALIDAD DE COBRO
    // ======================================================

    function cambiarModalidad(modalidad) {

        tipoCobertura.value = modalidad;

        limpiarSeleccionPrestacion();

        if (typeof actualizarBotonConstancia === "function") {
            actualizarBotonConstancia();
        }
    }

    radioObraSocial.addEventListener("change", function () {

        if (this.checked && !this.disabled) {
            cambiarModalidad("OBRA_SOCIAL");
        }
    });

    radioParticular.addEventListener("change", function () {

        if (this.checked) {
            cambiarModalidad("PARTICULAR");
        }
    });

    // ======================================================
    // SELECCIONAR TURNO
    // ======================================================

    let solicitudActual = 0;

    turno.addEventListener("change", function () {

        const turnoId = this.value;
        const numeroSolicitud = ++solicitudActual;

        limpiarCobertura();

        // Evitar conservar prestaciones de otro paciente.
        if (typeof prestaciones !== "undefined" &&
            Array.isArray(prestaciones)) {

            prestaciones.length = 0;

            if (typeof renderPrestaciones === "function") {
                renderPrestaciones();
            }
        }

        // Evitar conservar pagos de otro turno.
        if (typeof mediosPago !== "undefined" &&
            Array.isArray(mediosPago)) {

            mediosPago.length = 0;

            if (typeof renderMediosPago === "function") {
                renderMediosPago();
            }
        }

        if (!turnoId) {
            return;
        }

        // ==================================================
        // CONSULTAR COBERTURA DEL PACIENTE
        // ==================================================

        fetch(
            "/caja/ajax/cobertura-turno/?turno_id=" +
            encodeURIComponent(turnoId)
        )

        .then(async response => {

            const data = await response.json();

            if (!response.ok || !data.ok) {
                throw new Error(
                    data.error ||
                    "No se pudo obtener la cobertura del paciente."
                );
            }

            return data;
        })

        .then(data => {

            // Ignorar respuestas de turnos anteriores.
            if (
                numeroSolicitud !== solicitudActual ||
                turno.value !== turnoId
            ) {
                return;
            }

            // ==========================================
            // MOSTRAR COBERTURA
            // ==========================================

            paciente.textContent =
                data.paciente?.nombre || "-";

            obraSocial.textContent =
                data.obra_social?.nombre || "Particular";

            if (data.plan) {

                plan.textContent =
                    data.plan.codigo + " - " +
                    data.plan.nombre;

            } else {

                plan.textContent = "Sin plan";
            }

            contenedor.classList.remove("d-none");
            contenedorModalidad.classList.remove("d-none");

            // ==========================================
            // PACIENTE PARTICULAR
            // ==========================================

            if (data.tipo === "PARTICULAR") {

                opcionesModalidad.classList.add("d-none");

                particularAutomatico.classList.remove(
                    "d-none"
                );

                radioParticular.checked = true;

                tipoCobertura.value = "PARTICULAR";

            }

            // ==========================================
            // PACIENTE CON OBRA SOCIAL
            // ==========================================

            else if (data.tipo === "OBRA_SOCIAL") {

                opcionesModalidad.classList.remove("d-none");

                particularAutomatico.classList.add(
                    "d-none"
                );

                labelObraSocial.textContent =
                    data.obra_social.nombre;

                const puedeCobrarObraSocial =
                    data.puede_cobrar_obra_social !== false;

                radioObraSocial.disabled =
                    !puedeCobrarObraSocial;

                if (puedeCobrarObraSocial) {

                    radioObraSocial.checked = true;

                    tipoCobertura.value = "OBRA_SOCIAL";

                } else {

                    radioParticular.checked = true;

                    tipoCobertura.value = "PARTICULAR";
                }

                if (data.advertencia) {

                    advertencia.textContent =
                        data.advertencia;

                    advertencia.classList.remove("d-none");
                }

            } else {

                throw new Error(
                    "La cobertura recibida no es válida."
                );
            }

            if (
                typeof actualizarBotonConstancia === "function"
            ) {
                actualizarBotonConstancia();
            }
        })

        .catch(error => {

            if (
                numeroSolicitud !== solicitudActual ||
                turno.value !== turnoId
            ) {
                return;
            }

            console.error(
                "Error obteniendo cobertura:",
                error
            );

            limpiarCobertura();

            if (typeof mostrarError === "function") {
                mostrarError(error.message);
            }
        });
    });
}
