// Chart configuration and management
let mainChart;
let chartData = {
    cpu: { values: [], times: [] },
    mem: { values: [], times: [] },
    net: { sent: [], recv: [], times: [] },
    gpu: { load: [], mem: [], times: [] }
};
let currentChart = 'cpu';

function initChart() {
    const ctx = document.getElementById('main-chart').getContext('2d');

    // Destroy previous chart if exists
    if (mainChart) {
        mainChart.destroy();
    }

    mainChart = new Chart(ctx, {
        type: 'line',
        data: getChartData(),
        options: getChartOptions()
    });
}

function getChartData() {
    const datasets = [];
    const labels = chartData[currentChart].times || [];

    switch(currentChart) {
        case 'cpu':
            datasets.push({
                label: 'CPU Usage %',
                data: chartData.cpu.values || [],
                borderColor: 'rgba(59, 130, 246, 1)',
                backgroundColor: 'rgba(59, 130, 246, 0.2)',
                tension: 0.1,
                fill: true
            });
            break;

        case 'mem':
            datasets.push({
                label: 'Memory Usage %',
                data: chartData.mem.values || [],
                borderColor: 'rgba(16, 185, 129, 1)',
                backgroundColor: 'rgba(16, 185, 129, 0.2)',
                tension: 0.1,
                fill: true
            });
            break;

        case 'net':
            datasets.push(
                {
                    label: 'Network Sent (KB/s)',
                    data: chartData.net.sent || [],
                    borderColor: 'rgba(239, 68, 68, 1)',
                    backgroundColor: 'rgba(239, 68, 68, 0.2)',
                    tension: 0.1
                },
                {
                    label: 'Network Received (KB/s)',
                    data: chartData.net.recv || [],
                    borderColor: 'rgba(34, 197, 94, 1)',
                    backgroundColor: 'rgba(34, 197, 94, 0.2)',
                    tension: 0.1
                }
            );
            break;

        case 'gpu':
            datasets.push(
                {
                    label: 'GPU Load %',
                    data: chartData.gpu.load || [],
                    borderColor: 'rgba(139, 92, 246, 1)',
                    backgroundColor: 'rgba(139, 92, 246, 0.2)',
                    tension: 0.1,
                    yAxisID: 'y'
                },
                {
                    label: 'GPU Memory %',
                    data: chartData.gpu.mem || [],
                    borderColor: 'rgba(20, 184, 166, 1)',
                    backgroundColor: 'rgba(20, 184, 166, 0.2)',
                    tension: 0.1,
                    yAxisID: 'y1'
                }
            );
            break;
    }

    return { labels, datasets };
}

function updateDataset(type, value, time) {
    // Ensure the dataset exists
    if (!chartData[type]) {
        console.error(`Dataset ${type} not initialized!`);
        return;
    }

    // Initialize arrays if they don't exist
    if (type === 'net' || type === 'gpu') {
        if (!chartData[type].sent) chartData[type].sent = [];
        if (!chartData[type].recv) chartData[type].recv = [];
        if (!chartData[type].load) chartData[type].load = [];
        if (!chartData[type].mem) chartData[type].mem = [];
        if (!chartData[type].times) chartData[type].times = [];
    } else {
        if (!chartData[type].values) chartData[type].values = [];
        if (!chartData[type].times) chartData[type].times = [];
    }

    if (type === 'net' || type === 'gpu') {
        // Handle multi-value datasets
        if (chartData[type].sent.length >= 20) {
            chartData[type].sent.shift();
            if (chartData[type].recv) chartData[type].recv.shift();
            if (chartData[type].load) chartData[type].load.shift();
            if (chartData[type].mem) chartData[type].mem.shift();
            chartData[type].times.shift();
        }

        if (type === 'net') {
            chartData[type].sent.push(value.sent);
            chartData[type].recv.push(value.recv);
        } else {
            chartData[type].load.push(value.load);
            chartData[type].mem.push(value.mem);
        }
    } else {
        // Handle single value datasets
        if (chartData[type].values.length >= 20) {
            chartData[type].values.shift();
            chartData[type].times.shift();
        }
        chartData[type].values.push(value);
    }

    chartData[type].times.push(time);
}


function getChartOptions() {
  const baseOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: "top",
      },
    },
    scales: {
      x: {
        grid: {
          display: false,
        },
      },
    },
  };

  if (currentChart === "net") {
    return {
      ...baseOptions,
      scales: {
        ...baseOptions.scales,
        y: {
          beginAtZero: true,
          title: {
            display: true,
            text: "KB/s",
          },
        },
      },
    };
  } else if (currentChart === "gpu") {
    return {
      ...baseOptions,
      scales: {
        ...baseOptions.scales,
        y: {
          type: "linear",
          display: true,
          position: "left",
          max: 100,
          beginAtZero: true,
          title: {
            display: true,
            text: "Load %",
          },
        },
        y1: {
          type: "linear",
          display: true,
          position: "right",
          max: 100,
          beginAtZero: true,
          grid: {
            drawOnChartArea: false,
          },
          title: {
            display: true,
            text: "Memory %",
          },
        },
      },
    };
  } else {
    return {
      ...baseOptions,
      scales: {
        ...baseOptions.scales,
        y: {
          beginAtZero: true,
          max: 100,
          title: {
            display: true,
            text: "Percentage",
          },
        },
      },
    };
  }
}

function showChart(type) {
  currentChart = type;
  document.getElementById("chart-title").textContent =
    type === "cpu"
      ? "CPU Usage"
      : type === "mem"
      ? "Memory Usage"
      : type === "net"
      ? "Network Traffic"
      : "GPU Usage";

  updateChart();
}

function updateChart() {
  if (!mainChart) {
    initChart();
    return;
  }

  const newData = getChartData();
  mainChart.data = newData;
  mainChart.options = getChartOptions();
  mainChart.update();
}

function updateChartData(data) {
  const time = data.time;

  // Update CPU data
  updateDataset("cpu", data.system.cpu.percent, time);

  // Update Memory data
  updateDataset("mem", data.system.memory.percent, time);

  // Update Network data (convert to KB/s)
  updateDataset(
    "net",
    {
      sent: data.system.network.sent_speed / 1024,
      recv: data.system.network.recv_speed / 1024,
    },
    time
  );

  // Update GPU data (if available)
  if (data.system.gpu && data.system.gpu.length > 0) {
    const gpu = data.system.gpu[0];
    updateDataset(
      "gpu",
      {
        load: gpu.load,
        mem: (gpu.memory_used / gpu.memory_total) * 100,
      },
      time
    );
  }

  updateChart();
}

function updateDataset(type, value, time) {
  const dataset = chartData[type];

  if (type === "net" || type === "gpu") {
    // Handle multi-value datasets
    if (dataset.sent.length >= 20) {
      dataset.sent.shift();
      dataset.recv?.shift();
      dataset.load?.shift();
      dataset.mem?.shift();
      dataset.times.shift();
    }

    if (type === "net") {
      dataset.sent.push(value.sent);
      dataset.recv.push(value.recv);
    } else {
      dataset.load.push(value.load);
      dataset.mem.push(value.mem);
    }
  } else {
    // Handle single value datasets
    if (dataset.values.length >= 20) {
      dataset.values.shift();
      dataset.times.shift();
    }
    dataset.values.push(value);
  }

  dataset.times.push(time);
}
