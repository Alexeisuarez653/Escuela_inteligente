// static/js/analytics.js
document.addEventListener("DOMContentLoaded", () => {
 

  const canvas = document.getElementById("graficaDias");
  if (!canvas) {
    console.warn("No se encontró el canvas #graficaDias");
    return;
  }

 
  const dataTag = document.getElementById("analytics-data");
  if (!dataTag) {
    console.warn("No se encontró el script #analytics-data");
    return;
  }

  let payload;
  try {
    payload = JSON.parse(dataTag.textContent || "{}");
  } catch (err) {
    console.error("Error parseando analytics-data:", err);
    return;
  }

  const labels = payload.labels || [];
  const values = payload.values || [];

  console.log("Labels:", labels);
  console.log("Values:", values);

  if (!Array.isArray(labels) || labels.length === 0) {
    console.warn("Sin datos para la gráfica de accesos por día.");
    return;
  }


  const wrapper = canvas.parentElement;
  if (wrapper) {
    wrapper.style.position = "relative";
    wrapper.style.minHeight = "260px";
  }

  const ctx = canvas.getContext("2d");

  new Chart(ctx, {
    type: "bar",
    data: {
      labels,
      datasets: [
        {
          label: "Accesos por día",
          data: values,
          backgroundColor: "rgba(59, 130, 246, 0.18)",
          borderColor: "rgba(37, 99, 235, 1)",
          borderWidth: 1,
          borderRadius: 6
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        x: {
          grid: { display: false }
        },
        y: {
          beginAtZero: true,
          ticks: { precision: 0 }
        }
      },
      plugins: {
        legend: { display: false }
      }
    }
  });
});