// Wait for DOM to be fully loaded
document.addEventListener("DOMContentLoaded", function () {
  // Initialize Socket.IO connection
  const socket = io();

  // Initialize chart
  initChart();

  // Handle incoming data updates
  socket.on("update_data", function (data) {
    updateUI(data);
    updateChartData(data);
  });

  // Global function to set limits
  window.setLimit = function () {
    const pid = document.getElementById("pid-input").value;
    const limitType = document.getElementById("limit-type").value;
    const limitValue = document.getElementById("limit-value").value;

    if (!pid || !limitValue) {
      alert("Please enter PID and limit value");
      return;
    }

    fetch("/set_limit", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        pid: pid,
        limit_type: limitType,
        limit_value: limitValue,
      }),
    })
      .then((response) => response.json())
      .then((data) => {
        alert(data.message);
      })
      .catch((error) => {
        console.error("Error:", error);
        alert("Failed to set limit");
      });
  };
});

// Other functions remain the same...
function updateUI(data) {
  // Update current time
  document.getElementById(
    "current-time"
  ).textContent = `Last update: ${data.time}`;

  // Update stats cards
  updateStatsCards(data);

  // Update process list
  updateProcessList(data.processes);
}

function updateStatsCards(data) {
  const statsGrid = document.getElementById("stats-grid");

  // CPU Card
  statsGrid.innerHTML = `
        <div class="bg-white p-4 rounded-lg shadow cursor-pointer" onclick="showChart('cpu')">
            <h3 class="font-bold text-lg text-gray-800">CPU Usage</h3>
            <div class="text-2xl font-bold text-blue-600">${data.system.cpu.percent.toFixed(
              1
            )}%</div>
            <div class="text-gray-600">${data.system.cpu.cores} cores</div>
        </div>

        <!-- Memory Card -->
        <div class="bg-white p-4 rounded-lg shadow cursor-pointer" onclick="showChart('mem')">
            <h3 class="font-bold text-lg text-gray-800">Memory Usage</h3>
            <div class="text-2xl font-bold text-blue-600">${data.system.memory.percent.toFixed(
              1
            )}%</div>
            <div class="text-gray-600">${formatBytes(
              data.system.memory.used
            )} / ${formatBytes(data.system.memory.total)}</div>
        </div>

        <!-- Network Card -->
        <div class="bg-white p-4 rounded-lg shadow cursor-pointer" onclick="showChart('net')">
            <h3 class="font-bold text-lg text-gray-800">Network</h3>
            <div class="text-blue-600">↑ ${formatBytes(
              data.system.network.sent_speed
            )}/s</div>
            <div class="text-green-600">↓ ${formatBytes(
              data.system.network.recv_speed
            )}/s</div>
        </div>
    `;

  // GPU Card (if available)
  if (data.system.gpu && data.system.gpu.length > 0) {
    const gpu = data.system.gpu[0];
    const gpuMemUsage = ((gpu.memory_used / gpu.memory_total) * 100).toFixed(1);

    statsGrid.innerHTML += `
            <div class="bg-white p-4 rounded-lg shadow cursor-pointer" onclick="showChart('gpu')">
                <h3 class="font-bold text-lg text-gray-800">GPU</h3>
                <div class="text-purple-600">Load: ${gpu.load.toFixed(1)}%</div>
                <div class="text-gray-600">Mem: ${gpuMemUsage}%</div>
            </div>
        `;
  }
}

// ... سایر توابع بدون تغییر ...
