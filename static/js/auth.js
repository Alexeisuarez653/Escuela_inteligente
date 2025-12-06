document.addEventListener("DOMContentLoaded", () => {
    const form = document.querySelector(".auth-form");
    const overlay = document.getElementById("auth-loading");
    const submitBtn = form ? form.querySelector("button[type='submit']") : null;

    if (!form || !overlay) return;

    form.addEventListener("submit", (e) => {
        // ya nos evita el bucle si ya marcamos que se envió una vez
        if (form.dataset.loadingApplied === "1") {
            return;
        }

        e.preventDefault();

        // Mostrar overlay y deshabilitar botón
        overlay.classList.add("show");
        if (submitBtn) {
            submitBtn.disabled = true;
        }


        setTimeout(() => {
            form.dataset.loadingApplied = "1";
            form.submit();
        }, 3000);
    });
});