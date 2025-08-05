// Utility functions
function formatBytes(bytes) {
  if (bytes === 0) return "0B";
  const units = ["B", "KB", "MB", "GB", "TB"];
  const magnitude = Math.floor(Math.log(bytes) / Math.log(1024));
  return `${(bytes / Math.pow(1024, magnitude)).toFixed(1)}${units[magnitude]}`;
}

function formatSpeed(bytes) {
  return `${formatBytes(bytes)}/s`;
}

function getCpuUsageClass(percent) {
  if (percent > 80) return "cpu-high";
  if (percent > 50) return "cpu-medium";
  return "cpu-low";
}

function getStatusClass(status) {
  return status === "running" ? "status-running" : "status-other";
}

function createStatsCard(id, title, content, subcontent, colorClass = "") {
  const card = document.createElement("div");
  card.className = "stats-card";
  card.onclick = () => showChart(id);

  card.innerHTML = `
        <h3>${title}</h3>
        <div id="${id}-percent" class="text-2xl font-bold ${colorClass}">${content}</div>
        ${subcontent ? `<div id="${id}-extra">${subcontent}</div>` : ""}
    `;

  return card;
}

function updateStatsGrid(data) {
  const grid = document.querySelector(".stats-grid");
  grid.innerHTML = "";

  // CPU Card
  grid.appendChild(
    createStatsCard(
      "cpu",
      "CPU Usage",
      `${data.system.cpu.percent.toFixed(1)}%`,
      `${data.system.cpu.cores} cores`,
      getCpuUsageClass(data.system.cpu.percent)
    )
  );

  // Memory Card
  grid.appendChild(
    createStatsCard(
      "mem",
      "Memory Usage",
      `${data.system.memory.percent.toFixed(1)}%`,
      `${formatBytes(data.system.memory.used)} / ${formatBytes(
        data.system.memory.total
      )}`
    )
  );

  // Network Card
  grid.appendChild(
    createStatsCard(
      "net",
      "Network",
      `<span class="net-sent">↑ ${formatSpeed(
        data.system.network.sent_speed
      )}</span>
         <span class="net-recv">↓ ${formatSpeed(
           data.system.network.recv_speed
         )}</span>`,
      ""
    )
  );

  // GPU Card (if available)
  if (data.system.gpu && data.system.gpu.length > 0) {
    const gpu = data.system.gpu[0];
    const gpuMemPercent = ((gpu.memory_used / gpu.memory_total) * 100).toFixed(
      1
    );

    grid.appendChild(
      createStatsCard(
        "gpu",
        "GPU",
        `<span class="gpu-load">Load: ${gpu.load.toFixed(1)}%</span>
             <span class="gpu-mem">Mem: ${gpuMemPercent}%</span>`,
        `${formatBytes(gpu.memory_used * 1024 * 1024)} / ${formatBytes(
          gpu.memory_total * 1024 * 1024
        )}`
      )
    );
  }
}
