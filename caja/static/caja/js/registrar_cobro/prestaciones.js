
 // ======================================================
 // PRESTACIONES - CONSULTORIO MÉDICO SAN MARTÍN
 // ======================================================

function inicializarPrestaciones() {

    btnAgregarPrestacion = document.getElementById(
        "btn_agregar_prestacion"
    );

    selectPrestacion = document.getElementById(
        "id_concepto_facturacion"
    );

    inputImporte = document.getElementById(
        "id_importe_particular"
    );

    tablaPrestaciones = document.querySelector(
        "#tabla_prestaciones tbody"
    );

    totalPrestaciones = document.getElementById(
        "total_general"
    );

    detallesJson = document.getElementById(
        "detalles_json"
    );

    if (
        !btnAgregarPrestacion ||
        !selectPrestacion ||
        !inputImporte ||
        !tablaPrestaciones ||
        !totalPrestaciones ||
        !detallesJson
    ) {
        console.error(
            "No se pudieron inicializar los controles de prestaciones."
        );
        return;
    }

    // ==========================================
    // HABILITAR BOTÓN
    // ==========================================

    btnAgregarPrestacion.disabled = true;

    selectPrestacion.addEventListener(
        "change",
        function() {

            // ajax.js habilita el botón únicamente
            // cuando termina de obtener el importe.

            btnAgregarPrestacion.disabled = true;
        }
    );

    // ==========================================
    // AGREGAR PRESTACIÓN
    // ==========================================

    btnAgregarPrestacion.addEventListener(
        "click",
        function() {

            if (!selectPrestacion.value) {

                mostrarError(
                    "Debe seleccionar una prestación."
                );

                return;
            }

            // ======================================
            // OPCIÓN SELECCIONADA
            // ======================================

            const opcionSeleccionada =
                selectPrestacion.options[
                    selectPrestacion.selectedIndex
                ];

            const origen =
                opcionSeleccionada.dataset.origen;

            // ======================================
            // VALIDAR ORIGEN
            // ======================================

            if (
                origen !== "PARTICULAR" &&
                origen !== "OBRA_SOCIAL"
            ) {

                mostrarError(
                    "No se pudo determinar el origen de la prestación."
                );

                return;
            }

            // ======================================
            // VALIDAR IMPORTE
            // ======================================

            const importe = Number(inputImporte.value);

            if (
                inputImporte.value.trim() === "" ||
                !Number.isFinite(importe) ||
                importe < 0
            ) {

                mostrarError(
                    "El importe de la prestación no es válido."
                );

                return;
            }

            // ======================================
            // COSEGURO
            // ======================================

            const tieneCoseguro =
                opcionSeleccionada.dataset.tieneCoseguro === "1";

            const importeCoseguro = Number(
                opcionSeleccionada.dataset.importeCoseguro || 0
            );

            // ======================================
            // COPAGO
            // ======================================

            const tieneCopago =
                opcionSeleccionada.dataset.tieneCopago === "1";

            const importeCopago = Number(
                opcionSeleccionada.dataset.importeCopago || 0
            );

            if (
                !Number.isFinite(importeCoseguro) ||
                !Number.isFinite(importeCopago) ||
                importeCoseguro < 0 ||
                importeCopago < 0
            ) {

                mostrarError(
                    "El coseguro o copago tiene un importe inválido."
                );

                return;
            }

            // ======================================
            // CONTROLAR PRESTACIÓN REPETIDA
            // ======================================

            const existente = prestaciones.find(
                p =>
                    String(p.id) === String(selectPrestacion.value) &&
                    p.origen === origen
            );

            if (existente) {

                existente.cantidad++;

                mostrarAdvertencia(
                    "La prestación ya estaba agregada. " +
                    "Se incrementó la cantidad."
                );

                renderPrestaciones();

                limpiarControlesPrestacion();

                return;
            }

            // ======================================
            // DATOS DE LA PRESTACIÓN
            // ======================================

            const texto = opcionSeleccionada.text;
            const partes = texto.split(" - ");

            // ======================================
            // AGREGAR AL ARRAY
            // ======================================

            prestaciones.push({

                id: selectPrestacion.value,

                origen: origen,

                codigo: partes[0],

                descripcion: partes.slice(1).join(" - "),

                cantidad: 1,

                // Valor completo de la prestación
                importe: importe,

                // Coseguro
                tiene_coseguro: tieneCoseguro,
                importe_coseguro: importeCoseguro,

                // Copago
                tiene_copago: tieneCopago,
                importe_copago: importeCopago

            });

            mostrarExito(
                "Prestación agregada correctamente."
            );

            renderPrestaciones();

            limpiarControlesPrestacion();
        }
    );

    // ==========================================
    // LIMPIAR CONTROLES
    // ==========================================

    function limpiarControlesPrestacion() {

        selectPrestacion.selectedIndex = 0;

        inputImporte.value = "";

        btnAgregarPrestacion.disabled = true;

        selectPrestacion.focus();
    }

    // ==========================================
    // ELIMINAR PRESTACIÓN
    // ==========================================

    window.eliminarPrestacion = function(index) {

        if (
            !Number.isInteger(index) ||
            index < 0 ||
            index >= prestaciones.length
        ) {
            return;
        }

        prestaciones.splice(index, 1);

        mostrarAdvertencia(
            "Prestación eliminada."
        );

        renderPrestaciones();
    };
}


// ======================================================
// RENDER PRESTACIONES
// ======================================================

function renderPrestaciones() {

    if (
        !tablaPrestaciones ||
        !detallesJson ||
        !totalPrestaciones
    ) {
        return;
    }

    tablaPrestaciones.innerHTML = "";

    prestaciones.forEach(function(item, index) {

        const fila = document.createElement("tr");

        // ======================================
        // CÓDIGO
        // ======================================

        const celdaCodigo = document.createElement("td");
        celdaCodigo.textContent = item.codigo || "";
        fila.appendChild(celdaCodigo);

        // ======================================
        // DESCRIPCIÓN
        // ======================================

        const celdaDescripcion = document.createElement("td");
        celdaDescripcion.textContent = item.descripcion || "";
        fila.appendChild(celdaDescripcion);

        // ======================================
        // CANTIDAD
        // ======================================

        const celdaCantidad = document.createElement("td");
        celdaCantidad.className = "text-center";
        celdaCantidad.textContent = item.cantidad;
        fila.appendChild(celdaCantidad);

        // ======================================
        // IMPORTE TOTAL
        // ======================================

        const celdaImporte = document.createElement("td");
        celdaImporte.className = "text-end";

        celdaImporte.textContent =
            "$ " + formatoMoneda(
                Number(item.cantidad) * Number(item.importe)
            );

        fila.appendChild(celdaImporte);

        // ======================================
        // ELIMINAR
        // ======================================

        const celdaAcciones = document.createElement("td");
        celdaAcciones.className = "text-center";

        const botonEliminar = document.createElement("button");

        botonEliminar.type = "button";
        botonEliminar.className = "btn btn-danger btn-sm";
        botonEliminar.textContent = "×";

        botonEliminar.addEventListener("click", function() {
            eliminarPrestacion(index);
        });

        celdaAcciones.appendChild(botonEliminar);
        fila.appendChild(celdaAcciones);

        tablaPrestaciones.appendChild(fila);
    });

    // ==========================================
    // ACTUALIZAR JSON
    // ==========================================

    detallesJson.value = JSON.stringify(prestaciones);

    // ==========================================
    // ACTUALIZAR TOTAL
    // ==========================================

    totalPrestaciones.textContent =
        "$ " + formatoMoneda(
            obtenerTotalPrestaciones()
        );

    // ==========================================
    // ACTUALIZAR RESUMEN
    // ==========================================

    if (typeof actualizarResumen === "function") {
        actualizarResumen();
    }

    // ==========================================
    // ACTUALIZAR CONSTANCIA
    // ==========================================

    if (
        typeof actualizarBotonConstancia === "function"
    ) {
        actualizarBotonConstancia();
    }
}
