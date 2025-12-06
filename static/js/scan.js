document.addEventListener("DOMContentLoaded", function () {
    const root = document.getElementById("scan-root");
    if (!root) return;

    const SCAN_API_URL = root.dataset.apiUrl;

    const resultDiv = document.getElementById("scan-result");
    const photoWrapper = document.getElementById("scan-photo-wrapper");
    const photoImg = document.getElementById("scan-photo");
    const resultCard = document.querySelector(".scan-result-card");
    function mostrarMensaje(texto, exito = true) {
        if (!resultDiv) return;

        resultDiv.textContent = texto;

        resultDiv.style.color = exito ? "#065f46" : "#b91c1c";

        if (resultCard) {

            resultCard.classList.remove("success", "error", "animated");


            void resultCard.offsetWidth;


            resultCard.classList.add(exito ? "success" : "error", "animated");
        }
    }

    function onScanFailure(error) {
        // Errores normales de lectura continua, solo log
        console.warn("Scan error:", error);
    }

    function onScanSuccess(decodedText, decodedResult) {
        // Se pausa el escaner para procesar -> pendiente fix
        html5QrcodeScanner
            .clear()
            .catch((err) => console.error("Error al limpiar el scanner:", err));

        fetch(SCAN_API_URL, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({ matricula: decodedText }),
        })
            .then((resp) =>
                resp.json().then((data) => ({ status: resp.status, data }))
            )
            .then(({ status, data }) => {
                if (!data.ok || status >= 400) {
                    mostrarMensaje(
                        data.message || "Error al registrar acceso.",
                        false
                    );
                    if (photoWrapper) photoWrapper.style.display = "none";

                    setTimeout(() => {
                        html5QrcodeScanner.render(onScanSuccess, onScanFailure);
                    }, 2000);
                    return;
                }

                const a = data.alumno;
                mostrarMensaje(
                    `Acceso registrado para ${a.nombre} (${a.matricula}), ${a.carrera}, semestre ${a.semestre}.`,
                    true
                );

                if (a.foto_url && photoImg && photoWrapper) {
                    // Evita problemas de caché al cambiar la imagen
                    photoImg.src = a.foto_url + "?t=" + Date.now();

                    photoWrapper.style.display = "block";

                    // Reiniciar animación
                    photoWrapper.classList.remove("photo-visible");
                    void photoWrapper.offsetWidth;  // truco para reiniciar transición
                    photoWrapper.classList.add("photo-visible");
                } else if (photoWrapper) {
                    photoWrapper.classList.remove("photo-visible");
                    photoWrapper.style.display = "none";
                }

                setTimeout(() => {
                    html5QrcodeScanner.render(onScanSuccess, onScanFailure);
                }, 2000);
            })
            .catch((err) => {
                console.error(err);
                mostrarMensaje("Error de comunicación con el servidor.", false);
                if (photoWrapper) photoWrapper.style.display = "none";

                setTimeout(() => {
                    html5QrcodeScanner.render(onScanSuccess, onScanFailure);
                }, 2000);
            });
    }

    const config = {
        fps: 10,
        qrbox: { width: 250, height: 250 },
    };


    window.html5QrcodeScanner = new Html5QrcodeScanner(
        "reader",
        config,
        false
    );
    html5QrcodeScanner.render(onScanSuccess, onScanFailure);
});