// Get DOM elements
const total = document.getElementById("total");
const buyers = document.getElementById("buyers");
const non_buyers = document.getElementById("non_buyers");
const age = document.getElementById("age");
const income = document.getElementById("income");
const score = document.getElementById("score");
const result = document.getElementById("result");

let analyticsChart = null;
let refreshInterval = null;

// Function to fetch and update analytics
function loadAnalytics() {
  fetch("/client-analytics")
    .then(res => res.json())
    .then(data => {
      // Update statistics if elements exist
      const totalEl = document.getElementById("total");
      const buyersEl = document.getElementById("buyers");
      const nonBuyersEl = document.getElementById("non_buyers");
      if (totalEl) totalEl.innerText = data.total;
      if (buyersEl) buyersEl.innerText = data.buyers;
      if (nonBuyersEl) nonBuyersEl.innerText = data.non_buyers;

      const chartEl = document.getElementById("chart");
      if (!chartEl) return; // no canvas to draw on
      const ctx = chartEl.getContext("2d");
      
      // Destroy existing chart if it exists
      if (analyticsChart) {
        analyticsChart.destroy();
      }

      // Create new chart (doughnut with clear legend and tooltips)
      const palette = ["#4CAF50", "#f44336"];
      if (analyticsChart) analyticsChart.destroy();
      analyticsChart = new Chart(ctx, {
        type: "doughnut",
        data: {
          labels: ["Buyers", "Non-Buyers"],
          datasets: [{
            data: [data.buyers, data.non_buyers],
            backgroundColor: palette,
            borderColor: ['#ffffff', '#ffffff'],
            borderWidth: 2
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          cutout: '50%',
          layout: { padding: 12 },
          animation: false,
          plugins: {
            legend: {
              display: true,
              position: 'bottom',
              labels: { usePointStyle: true, boxWidth: 12, padding: 12 }
            },
            tooltip: {
              enabled: true,
              callbacks: {
                label: function(context) {
                  const value = context.parsed;
                  const total = context.dataset.data.reduce((a, b) => a + b, 0);
                  const pct = total ? ((value / total) * 100).toFixed(1) : 0;
                  return `${context.label}: ${value} (${pct}%)`;
                }
              }
            }
          }
        }
      });
      // ensure layout/responsive sizing
      setTimeout(() => { try { analyticsChart.resize(); analyticsChart.update(); } catch(e){} }, 0);
    })
    .catch(err => console.error("Error fetching analytics:", err));
}

// Load analytics on page load
loadAnalytics();

// Auto-refresh analytics every 5 seconds
refreshInterval = setInterval(loadAnalytics, 5000);

// Manual refresh function
function refreshAnalytics() {
  loadAnalytics();
}

// Clear prediction results and inputs
function clearPrediction() {
  result.innerText = "";
  result.className = "";
  age.value = "";
  income.value = "";
  score.value = "";
  age.focus();
}

// Show notification alert
function showNotification(message) {
  alert(message);
}

// Predict function
function predict() {
  if (!age.value || !income.value || !score.value) {
    result.innerText = "Please fill all fields";
    result.className = "error";
    return;
  }

  // Validate values are positive
  if (parseFloat(age.value) < 0 || parseFloat(income.value) < 0 || parseFloat(score.value) < 0) {
    result.innerText = "Values must be positive numbers";
    result.className = "error";
    return;
  }

  // Show loading state
  result.innerText = "Processing...";
  result.className = "info";

  fetch("/predict", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      age: parseFloat(age.value),
      income: parseFloat(income.value),
      score: parseFloat(score.value)
    })
  })
  .then(res => res.json())
  .then(data => {
    if (data.prediction === 1) {
      result.innerText = "Customer Likely to Purchase";
      result.className = "success";
    } else {
      result.innerText = "Customer Unlikely to Purchase";
      result.className = "error";
    }
  })
  .catch(err => {
    console.error("Error predicting:", err);
    result.innerText = "Prediction error. Please try again.";
    result.className = "error";
  });
}

// Keyboard support: Enter key to predict
document.addEventListener("DOMContentLoaded", function() {
  score.addEventListener("keypress", function(e) {
    if (e.key === "Enter") {
      predict();
    }
  });
});

// Clean up interval on page unload
window.addEventListener("beforeunload", function() {
  if (refreshInterval) {
    clearInterval(refreshInterval);
  }
});
