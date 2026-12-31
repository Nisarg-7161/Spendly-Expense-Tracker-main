// Interactive Chart.js visualizations matching Warm Alabaster & Deep Emerald theme
document.addEventListener("DOMContentLoaded", () => {
  const rawEl = document.getElementById("analyticsPayload");
  if (!rawEl) return;

  const data = JSON.parse(rawEl.textContent);

  Chart.defaults.font.family = "'Plus Jakarta Sans', 'Inter', system-ui, sans-serif";
  Chart.defaults.color = "#5E6560";

  const EMERALD_PALETTE = [
    "#0F4C3A", "#16654E", "#2D8A6B", "#52A88A",
    "#7CC2A9", "#A8D8C6", "#8A9A86", "#C84B31", "#D97757"
  ];

  const EXPENSE_PALETTE = [
    "#C84B31", "#D97757", "#E5987E", "#0F4C3A",
    "#2D8A6B", "#6E8577", "#B45309", "#8A918C", "#52A88A"
  ];

  // 1. Category Doughnut Chart
  const catCanvas = document.getElementById("categoryDoughnutChart");
  let categoryChart = null;

  function renderCategoryChart(kind) {
    if (!catCanvas) return;
    const map = kind === "income" ? data.income_categories : data.expense_categories;
    const labels = Object.keys(map);
    const values = Object.values(map);

    if (categoryChart) categoryChart.destroy();

    if (labels.length === 0) {
      catCanvas.parentElement.innerHTML =
        '<div class="text-center text-muted py-5">No transactions recorded yet for this view.</div>';
      return;
    }

    categoryChart = new Chart(catCanvas, {
      type: "doughnut",
      data: {
        labels,
        datasets: [{
          data: values,
          backgroundColor: kind === "income" ? EMERALD_PALETTE : EXPENSE_PALETTE,
          borderColor: "#FFFFFF",
          borderWidth: 2,
          hoverOffset: 6,
        }],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        cutout: "66%",
        plugins: {
          legend: { position: "bottom", labels: { padding: 16, usePointStyle: true } },
          tooltip: {
            callbacks: {
              label: (ctx) => ` ₹${Number(ctx.parsed).toLocaleString("en-IN", { minimumFractionDigits: 2 })}`,
            },
          },
        },
      },
    });
  }

  renderCategoryChart("expense");

  document.querySelectorAll("[data-cat-toggle]").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("[data-cat-toggle]").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      renderCategoryChart(btn.dataset.catToggle);
    });
  });

  // 2. Monthly Income vs Expense Bar Chart
  const monthlyCanvas = document.getElementById("monthlyBarChart");
  if (monthlyCanvas && data.monthly_comparison.labels.length > 0) {
    new Chart(monthlyCanvas, {
      type: "bar",
      data: {
        labels: data.monthly_comparison.labels,
        datasets: [
          {
            label: "Income",
            data: data.monthly_comparison.income,
            backgroundColor: "#15803D",
            borderRadius: 6,
          },
          {
            label: "Expense",
            data: data.monthly_comparison.expense,
            backgroundColor: "#C84B31",
            borderRadius: 6,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          x: { grid: { display: false } },
          y: {
            grid: { color: "#EFECE6" },
            ticks: { callback: (v) => `₹${v.toLocaleString("en-IN")}` },
          },
        },
        plugins: {
          legend: { position: "top", labels: { usePointStyle: true } },
        },
      },
    });
  }

  // 3. AI Linear Regression Forecast Chart
  const forecastCanvas = document.getElementById("forecastChart");
  if (forecastCanvas && data.forecast.has_enough_data) {
    new Chart(forecastCanvas, {
      type: "line",
      data: {
        labels: data.forecast.labels,
        datasets: [
          {
            label: "Daily Spending (₹)",
            data: data.forecast.actual,
            borderColor: "#8A9A86",
            backgroundColor: "rgba(138, 154, 134, 0.15)",
            fill: true,
            tension: 0.3,
            pointRadius: 2.5,
          },
          {
            label: "AI Linear Trend + 7-Day Forecast",
            data: data.forecast.trend,
            borderColor: "#0F4C3A",
            borderWidth: 2.5,
            borderDash: [6, 5],
            pointRadius: 0,
            fill: false,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        interaction: { mode: "index", intersect: false },
        scales: {
          x: { grid: { display: false }, ticks: { maxTicksLimit: 10 } },
          y: {
            beginAtZero: true,
            grid: { color: "#EFECE6" },
            ticks: { callback: (v) => `₹${v.toLocaleString("en-IN")}` },
          },
        },
        plugins: {
          legend: { position: "top", labels: { usePointStyle: true } },
        },
      },
    });
  }
});
