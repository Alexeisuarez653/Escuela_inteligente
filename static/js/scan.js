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
            // “reflow” para reiniciar animación
            void resultCard.offsetWidth;
            resultCard.classList.add(exito ? "success" : "error", "animated");
        }
    }

    function onScanFailure(error) {
        console.warn("Scan error:", error);
    }


    function ocultarBotonScanFile() {
        const csr = document.getElementById("reader__dashboard_section_csr");
        if (!csr) return;

        const elementos = csr.querySelectorAll("button, a, span, div");
        elementos.forEach((el) => {
            const texto = (el.textContent || "").trim().toLowerCase();
            if (texto.includes("scan an image file")) {
                el.style.display = "none";
            }
        });
    }

    function iniciarScanner() {
        html5QrcodeScanner.render(onScanSuccess, onScanFailure);

        setTimeout(ocultarBotonScanFile, 400);
        setTimeout(ocultarBotonScanFile, 1200);
    }

    function onScanSuccess(decodedText, decodedResult) {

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
            .then((resp) => resp.json().then((data) => ({ status: resp.status, data })))
            .then(({ status, data }) => {
                if (!data.ok || status >= 400) {
                    mostrarMensaje(
                        data.message || "Error al registrar acceso.",
                        false
                    );
                    if (photoWrapper) photoWrapper.style.display = "none";

                    setTimeout(() => {
                        iniciarScanner();
                    }, 2000);
                    return;
                }

                const a = data.alumno;
                mostrarMensaje(
                    `Acceso registrado para ${a.nombre} (${a.matricula}), ${a.carrera}, semestre ${a.semestre}.`,
                    true
                );

                if (a.foto_url && photoImg && photoWrapper) {
                    // evitar caché al actualizar foto
                    photoImg.src = a.foto_url + "?t=" + Date.now();
                    photoWrapper.style.display = "block";

                    photoWrapper.classList.remove("photo-visible");
                    void photoWrapper.offsetWidth;
                    photoWrapper.classList.add("photo-visible");
                } else if (photoWrapper) {
                    photoWrapper.classList.remove("photo-visible");
                    photoWrapper.style.display = "none";
                }

                setTimeout(() => {
                    iniciarScanner();
                }, 2000);
            })
            .catch((err) => {
                console.error(err);
                mostrarMensaje("Error de comunicación con el servidor.", false);
                if (photoWrapper) photoWrapper.style.display = "none";

                setTimeout(() => {
                    iniciarScanner();
                }, 2000);
            });
    }

    const config = {
        fps: 10,

        qrbox: function (vw, vh) {
            const lado = Math.min(vw, vh) * 0.7;
            return { width: lado, height: lado };
        },
        aspectRatio: 1.0,
        rememberLastUsedCamera: true,
    };

    window.html5QrcodeScanner = new Html5QrcodeScanner("reader", config, false);
    iniciarScanner();
});