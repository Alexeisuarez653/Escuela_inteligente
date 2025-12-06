document.addEventListener("DOMContentLoaded", function () {
    const resultDiv = document.getElementById("scan-result");
    const photoWrapper = document.getElementById("scan-photo-wrapper");
    const photoImg = document.getElementById("scan-photo");

    function mostrarMensaje(texto, exito = true) {
        resultDiv.textContent = texto;
        resultDiv.style.color = exito ? "#065f46" : "#b91c1c";
    }

    function onScanFailure(error) {
        // Ignoramos errores de lectura continua
        console.warn("Scan error:", error);
    }

    function onScanSuccess(decodedText, decodedResult) {
        // Pausamos el escáner mientras procesamos
        html5QrcodeScanner.clear().catch((err) =>
            console.error("Error al limpiar el scanner:", err)
        );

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
                    mostrarMensaje(data.message || "Error al registrar acceso.", false);
                    photoWrapper.style.display = "none";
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

                // Mostrar foto si viene en la respuesta
                if (a.foto_url) {
                    photoImg.src = a.foto_url;
                    photoWrapper.style.display = "block";
                } else {
                    photoWrapper.style.display = "none";
                }

                setTimeout(() => {
                    html5QrcodeScanner.render(onScanSuccess, onScanFailure);
                }, 2000);
            })
            .catch((err) => {
                console.error(err);
                mostrarMensaje("Error de comunicación con el servidor.", false);
                photoWrapper.style.display = "none";
                setTimeout(() => {
                    html5QrcodeScanner.render(onScanSuccess, onScanFailure);
                }, 2000);
            });
    }

    const config = {
        fps: 10,
        qrbox: { width: 250, height: 250 },
    };

    window.html5QrcodeScanner = new Html5QrcodeScanner("reader", config, false);
    html5QrcodeScanner.render(onScanSuccess, onScanFailure);
});