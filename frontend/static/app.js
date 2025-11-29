const startBtn = document.getElementById("start-btn");
const stopBtn = document.getElementById("stop-btn");
const statusText = document.getElementById("status-text");
const statusIndicator = document.getElementById("status-indicator");
const latencyInfo = document.getElementById("latency-info");
const tableBody = document.getElementById("records-table");
const clock = document.getElementById("clock");

let socket = null;

startBtn.addEventListener("click", async () => {
  startBtn.disabled = true;
  try {
    await fetch("/start", { method: "POST" });
    connectSocket();
    setStatus(true);
  } catch (err) {
    console.error(err);
    alert("Failed to start monitor");
  } finally {
    startBtn.disabled = false;
  }
});

stopBtn.addEventListener("click", async () => {
  stopBtn.disabled = true;
  try {
    await fetch("/stop", { method: "POST" });
    disconnectSocket();
    setStatus(false);
  } catch (err) {
    console.error(err);
    alert("Failed to stop monitor");
  } finally {
    stopBtn.disabled = false;
  }
});

function setStatus(running) {
  statusText.textContent = running ? "Running" : "Stopped";
  statusIndicator.classList.toggle("green", running);
  statusIndicator.classList.toggle("red", !running);
}

function connectSocket() {
  if (socket && socket.readyState === WebSocket.OPEN) return;
  const protocol = window.location.protocol === "https:" ? "wss" : "ws";
  socket = new WebSocket(`${protocol}://${window.location.host}/ws`);
  socket.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data);
      appendRow(data);
      latencyInfo.textContent = `STT: ${data.latency_ms.transcript_ms} ms · Summary: ${data.latency_ms.summary_ms} ms`;
    } catch (err) {
      console.error("Failed to parse WebSocket message:", err);
    }
  };
  socket.onerror = (err) => {
    console.error("WebSocket error:", err);
  };
  socket.onclose = () => {
    socket = null;
  };
}

function disconnectSocket() {
  if (socket) {
    socket.close();
    socket = null;
  }
}

function appendRow(record) {
  const row = document.createElement("tr");
  row.innerHTML = `
    <td>${record.timestamp}</td>
    <td>${record.video_start}</td>
    <td>${record.video_end}</td>
    <td>${record.transcript}</td>
    <td>${record.summary}</td>
    <td>STT ${record.latency_ms.transcript_ms}<br/>LLM ${record.latency_ms.summary_ms}</td>
  `;
  tableBody.prepend(row);
  if (tableBody.children.length > 100) {
    tableBody.removeChild(tableBody.lastChild);
  }
}

async function loadRecent() {
  const response = await fetch("/records?limit=20");
  if (!response.ok) return;
  const data = await response.json();
  data.reverse().forEach(appendRow);
}

async function pollStatus() {
  try {
    const response = await fetch("/status");
    if (!response.ok) return;
    const data = await response.json();
    setStatus(data.running);
    const latency = data.latencies || {};
    latencyInfo.textContent = `STT avg: ${Math.round(latency.transcript_ms || 0)} ms · Summary avg: ${Math.round(latency.summary_ms || 0)} ms`;
  } catch (err) {
    console.error("Status poll failed", err);
  }
}

function tickClock() {
  clock.textContent = new Date().toLocaleString();
}

setInterval(tickClock, 1000);
setInterval(pollStatus, 10_000);

loadRecent();
pollStatus();
tickClock();

