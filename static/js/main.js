// ============================================
// SISTEMA DE GESTIÓN DE INCAPACIDADES (SIGI)
// JavaScript Principal
// ============================================

// Cerrar alertas automáticamente después de 5 segundos
document.addEventListener("DOMContentLoaded", function () {
  const alerts = document.querySelectorAll(".alert");

  alerts.forEach(function (alert) {
    setTimeout(function () {
      alert.style.opacity = "0";
      setTimeout(function () {
        alert.remove();
      }, 300);
    }, 5000);
  });
});

// Validación de formulario de incapacidad
function validarFormularioIncapacidad() {
  const fechaInicio = document.getElementById("fecha_inicio");
  const fechaFin = document.getElementById("fecha_fin");

  if (fechaInicio && fechaFin) {
    fechaFin.addEventListener("change", function () {
      const inicio = new Date(fechaInicio.value);
      const fin = new Date(fechaFin.value);

      if (fin < inicio) {
        alert("La fecha de fin no puede ser anterior a la fecha de inicio");
        fechaFin.value = "";
      } else {
        // Calcular días
        const dias = Math.floor((fin - inicio) / (1000 * 60 * 60 * 24)) + 1;
        const diasSpan = document.getElementById("dias-calculados");
        if (diasSpan) {
          diasSpan.textContent = dias + " días";
        }
      }
    });
  }
}

// Validar tamaño de archivos
function validarArchivos() {
  const inputArchivos = document.querySelector('input[type="file"][multiple]');

  if (inputArchivos) {
    inputArchivos.addEventListener("change", function (e) {
      const archivos = e.target.files;
      const maxSize = 5 * 1024 * 1024; // 5MB
      const extensionesPermitidas = ["pdf", "jpg", "jpeg", "png"];

      for (let i = 0; i < archivos.length; i++) {
        const archivo = archivos[i];
        const extension = archivo.name.split(".").pop().toLowerCase();

        // Validar extensión
        if (!extensionesPermitidas.includes(extension)) {
          alert(
            `El archivo "${archivo.name}" no tiene una extensión permitida. Solo se aceptan: PDF, JPG, PNG`
          );
          e.target.value = "";
          return;
        }

        // Validar tamaño
        if (archivo.size > maxSize) {
          alert(`El archivo "${archivo.name}" excede el tamaño máximo de 5MB`);
          e.target.value = "";
          return;
        }
      }

      // Mostrar archivos seleccionados
      mostrarArchivosSeleccionados(archivos);
    });
  }
}

// Mostrar lista de archivos seleccionados
function mostrarArchivosSeleccionados(archivos) {
  let listaArchivos = document.getElementById("lista-archivos");

  if (!listaArchivos) {
    listaArchivos = document.createElement("div");
    listaArchivos.id = "lista-archivos";
    listaArchivos.style.marginTop = "10px";
    document
      .querySelector('input[type="file"][multiple]')
      .parentNode.appendChild(listaArchivos);
  }

  listaArchivos.innerHTML =
    '<strong>Archivos seleccionados:</strong><ul style="margin-top: 5px;">';

  for (let i = 0; i < archivos.length; i++) {
    const tamanoKB = (archivos[i].size / 1024).toFixed(2);
    listaArchivos.innerHTML += `<li>${archivos[i].name} (${tamanoKB} KB)</li>`;
  }

  listaArchivos.innerHTML += "</ul>";
}

// Confirmación de cambio de estado
function confirmarCambioEstado() {
  const formEstado = document.querySelector('form[action*="cambiar-estado"]');

  if (formEstado) {
    formEstado.addEventListener("submit", function (e) {
      const estadoSelect = document.querySelector('select[name="estado"]');
      const observaciones = document.querySelector(
        'textarea[name="observaciones"]'
      );

      if (estadoSelect.value === "Rechazada" && !observaciones.value.trim()) {
        e.preventDefault();
        alert("Las observaciones son obligatorias al rechazar una incapacidad");
        observaciones.focus();
        return false;
      }

      const confirmacion = confirm(
        `¿Está seguro que desea cambiar el estado a "${estadoSelect.value}"?`
      );
      if (!confirmacion) {
        e.preventDefault();
        return false;
      }
    });
  }
}

// Ordenar tablas al hacer clic en encabezados
function inicializarOrdenamiento() {
  const tablas = document.querySelectorAll(".table");

  tablas.forEach(function (tabla) {
    const encabezados = tabla.querySelectorAll("thead th");

    encabezados.forEach(function (th, index) {
      // Agregar cursor pointer para indicar que es clickeable
      th.style.cursor = "pointer";
      th.style.userSelect = "none";

      th.addEventListener("click", function () {
        ordenarTabla(tabla, index);
      });
    });
  });
}

// Función para ordenar tabla
function ordenarTabla(tabla, columna) {
  const tbody = tabla.querySelector("tbody");
  const filas = Array.from(tbody.querySelectorAll("tr"));

  // Determinar dirección de ordenamiento
  const direccion = tabla.dataset.sortDir === "asc" ? "desc" : "asc";
  tabla.dataset.sortDir = direccion;

  // Ordenar filas
  filas.sort(function (a, b) {
    const celdaA = a.querySelectorAll("td")[columna].textContent.trim();
    const celdaB = b.querySelectorAll("td")[columna].textContent.trim();

    // Intentar comparar como números
    const numA = parseFloat(celdaA);
    const numB = parseFloat(celdaB);

    if (!isNaN(numA) && !isNaN(numB)) {
      return direccion === "asc" ? numA - numB : numB - numA;
    }

    // Comparar como texto
    if (direccion === "asc") {
      return celdaA.localeCompare(celdaB);
    } else {
      return celdaB.localeCompare(celdaA);
    }
  });

  // Limpiar tbody y agregar filas ordenadas
  tbody.innerHTML = "";
  filas.forEach(function (fila) {
    tbody.appendChild(fila);
  });
}

// Búsqueda en tiempo real en tablas
function inicializarBusquedaTabla() {
  const inputBusqueda = document.querySelector('input[name="busqueda"]');

  if (inputBusqueda) {
    let timeoutId;

    inputBusqueda.addEventListener("input", function (e) {
      clearTimeout(timeoutId);

      // Esperar 500ms después de que el usuario deje de escribir
      timeoutId = setTimeout(function () {
        const termino = e.target.value.toLowerCase();
        const tabla = document.querySelector(".table tbody");

        if (tabla) {
          const filas = tabla.querySelectorAll("tr");

          filas.forEach(function (fila) {
            const texto = fila.textContent.toLowerCase();
            if (texto.includes(termino)) {
              fila.style.display = "";
            } else {
              fila.style.display = "none";
            }
          });
        }
      }, 500);
    });
  }
}

// Resaltar texto de búsqueda
function resaltarTextoBusqueda() {
  const urlParams = new URLSearchParams(window.location.search);
  const busqueda = urlParams.get("busqueda");

  if (busqueda) {
    const tabla = document.querySelector(".table tbody");
    if (tabla) {
      const celdas = tabla.querySelectorAll("td");
      celdas.forEach(function (celda) {
        const texto = celda.textContent;
        if (texto.toLowerCase().includes(busqueda.toLowerCase())) {
          const regex = new RegExp(`(${busqueda})`, "gi");
          celda.innerHTML = texto.replace(regex, "<mark>$1</mark>");
        }
      });
    }
  }
}

// Previsualización de imágenes antes de subir
function previsualizarImagenes() {
  const inputArchivos = document.querySelector('input[type="file"][multiple]');

  if (inputArchivos) {
    inputArchivos.addEventListener("change", function (e) {
      const archivos = e.target.files;
      let previsualizacion = document.getElementById(
        "previsualizacion-imagenes"
      );

      if (!previsualizacion) {
        previsualizacion = document.createElement("div");
        previsualizacion.id = "previsualizacion-imagenes";
        previsualizacion.style.display = "flex";
        previsualizacion.style.flexWrap = "wrap";
        previsualizacion.style.gap = "10px";
        previsualizacion.style.marginTop = "15px";
        inputArchivos.parentNode.appendChild(previsualizacion);
      }

      previsualizacion.innerHTML = "";

      for (let i = 0; i < archivos.length; i++) {
        const archivo = archivos[i];

        // Solo previsualizar imágenes
        if (archivo.type.startsWith("image/")) {
          const reader = new FileReader();

          reader.onload = function (e) {
            const img = document.createElement("img");
            img.src = e.target.result;
            img.style.width = "100px";
            img.style.height = "100px";
            img.style.objectFit = "cover";
            img.style.borderRadius = "4px";
            img.style.border = "2px solid #ddd";
            previsualizacion.appendChild(img);
          };

          reader.readAsDataURL(archivo);
        }
      }
    });
  }
}

// Inicializar todas las funciones cuando el DOM esté listo
document.addEventListener("DOMContentLoaded", function () {
  validarFormularioIncapacidad();
  validarArchivos();
  confirmarCambioEstado();
  inicializarOrdenamiento();
  inicializarBusquedaTabla();
  resaltarTextoBusqueda();
  previsualizarImagenes();

  console.log("Sistema SIGI cargado correctamente");
});
