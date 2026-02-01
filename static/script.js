let chart = null;
let chartIndex = 0;
const chartTypes = ['bar', 'doughnut', 'line'];
let chartData = { labels: [], levels: [], colors: [] };

// ===== DOM =====
const binsContainer = document.getElementById('bins');
const totalBins = document.getElementById('totalBins');
const fullBins = document.getElementById('fullBins');
const avgLevel = document.getElementById('avgLevel');
const lastUpdate = document.getElementById('lastUpdate');
const barChart = document.getElementById('barChart');

// ===== Utils =====
function getColorByLevel(level) {
  if (level >= 80) return '#f44336';
  if (level >= 40) return '#ff9800';
  return '#4caf50';
}

function getTrashIcon(type) {
  if (type === 'recycle') return '♻️';
  if (type === 'organic') return '🍃';
  if (type === 'danger') return '☣️';
  return '🗑️';
}

function formatName(type) {
  if (type === 'recycle') return 'ขยะรีไซเคิล';
  if (type === 'organic') return 'ขยะเปียก';
  if (type === 'danger') return 'ขยะอันตราย';
  return 'ขยะทั่วไป';
}

// ===== Stats =====
function updateStatistics(items) {
  totalBins.textContent = items.length;
  fullBins.textContent = items.filter(i => i.level >= 80).length;

  if (items.length > 0) {
    avgLevel.textContent =
      Math.round(items.reduce((s, i) => s + i.level, 0) / items.length) + '%';
  } else {
    avgLevel.textContent = '0%';
  }

  lastUpdate.textContent =
    new Date().toLocaleTimeString('th-TH', {
      hour: '2-digit',
      minute: '2-digit'
    });
}

// ===== Load bins =====
async function loadBins() {
  const res = await fetch('/bins');
  const data = await res.json();

  binsContainer.innerHTML = '';

  const labels = [];
  const levels = [];
  const colors = [];

  const flatItems = [];

  data.forEach(bin => {
    const subBins = bin.sub_bins;

    Object.keys(subBins).forEach(type => {
      const sb = subBins[type];
      const level = sb.level ?? 0;

      flatItems.push({ level });

      labels.push(formatName(type));
      levels.push(level);
      colors.push(getColorByLevel(level));

      binsContainer.innerHTML += `
        <div class="bin">
          <h3>${getTrashIcon(type)} ${formatName(type)}</h3>

          <div class="level">${level}%</div>

          <div class="progress">
            <div class="bar" style="width: ${level}%"></div>
          </div>

          <p style="text-align:center;margin-top:8px;font-size:0.9rem;">
            จำนวน: ${sb.count ?? 0} ชิ้น
          </p>
        </div>
      `;
    });
  });

  chartData = { labels, levels, colors };
  updateStatistics(flatItems);
  drawChart();
}

// ===== Chart =====
function drawChart() {
  if (!barChart) return;

  if (chart) chart.destroy();

  const type = chartTypes[chartIndex++ % chartTypes.length];

  chart = new Chart(barChart, {
    type,
    data: {
      labels: chartData.labels,
      datasets: [{
        data: chartData.levels,
        backgroundColor: chartData.colors,
        borderRadius: 8
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false }
      },
      scales: {
        y: {
          beginAtZero: true,
          max: 100
        }
      }
    }
  });
}

// ===== Start =====
loadBins();
setInterval(loadBins, 5000);
setInterval(drawChart, 50000);
