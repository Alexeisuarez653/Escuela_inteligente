document.addEventListener("DOMContentLoaded", () => {
    const canvas = document.getElementById("graficaDias");
    if (!canvas) return;

    // Leemos los datos que vienen del template
    let labels = [];
    let values = [];

    try {
        labels = JSON.parse(canvas.dataset.labels || "[]");
        values = JSON.parse(canvas.dataset.values || "[]");
    } catch (e) {
        console.error("Error parseando datos de la gráfica:", e);
    }

    if (!labels.length || !values.length) return;

    const ctx = canvas.getContext("2d");

    new Chart(ctx, {
        type: "bar",
        data: {
            labels,
            datasets: [
                {
                    label: "Accesos por día",
                    data: values,
                    borderRadius: 6,
                },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false,
                },
            },
            scales: {
                x: {
                    grid: {
                        display: false,
                    },
                    ticks: {
                        font: {
                            size: 11,
                        },
                    },
                },
                y: {
                    beginAtZero: true,
                    ticks: {
                        precision: 0,
                        font: {
                            size: 11,
                        },
                    },
                    grid: {
                        color: "rgba(148, 163, 184, 0.25)",
                    },
                },
            },
        },
    });
});