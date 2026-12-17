(function () {
  if (typeof Chart === "undefined") return;
  const palette = ["#6c5ce7", "#31b991", "#f2ae54", "#e67591", "#5897e8", "#8c78d8", "#42b5bd", "#ed815d"];
  const data = window.moneywiseCharts;
  if (data) {
    const canvas = document.getElementById("cashFlowChart");
    if (canvas) {
      new Chart(canvas, {
        type: "line",
        data: { labels: data.labels, datasets: [
          { label: "Income", data: data.income, borderColor: "#22aa82", backgroundColor: "rgba(34,170,130,.08)", tension: .38, fill: true, pointRadius: 3 },
          { label: "Expenses", data: data.expenses, borderColor: "#7565e9", backgroundColor: "rgba(117,101,233,.06)", tension: .38, fill: true, pointRadius: 3 }
        ] },
        options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { position: "bottom", labels: { usePointStyle: true, boxWidth: 7, padding: 18, font: { family: "DM Sans", size: 10 } } } }, scales: { y: { beginAtZero: true, grid: { color: "#f0f0f5" }, ticks: { font: { size: 10 } } }, x: { grid: { display: false }, ticks: { font: { size: 10 } } } } }
      });
    }
    const categoryCanvas = document.getElementById("categoryChart");
    if (categoryCanvas) {
      new Chart(categoryCanvas, {
        type: "doughnut",
        data: { labels: data.categories.length ? data.categories : ["No expenses yet"], datasets: [{ data: data.categoryValues.length ? data.categoryValues : [1], backgroundColor: data.categoryValues.length ? palette : ["#ececf3"], borderWidth: 0, hoverOffset: 4 }] },
        options: { responsive: true, maintainAspectRatio: false, cutout: "70%", plugins: { legend: { position: "bottom", labels: { usePointStyle: true, boxWidth: 7, padding: 12, font: { family: "DM Sans", size: 10 } } } } }
      });
    }
  }
  const reportCanvas = document.getElementById("reportChart");
  if (reportCanvas && window.reportValues) {
    new Chart(reportCanvas, {
      type: "doughnut",
      data: { labels: ["Income", "Expenses"], datasets: [{ data: [window.reportValues.income, window.reportValues.expenses], backgroundColor: ["#31b991", "#7565e9"], borderWidth: 0 }] },
      options: { responsive: true, maintainAspectRatio: false, cutout: "68%", plugins: { legend: { position: "bottom", labels: { usePointStyle: true, boxWidth: 8, padding: 18 } } } }
    });
  }
})();
