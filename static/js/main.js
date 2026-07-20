const startBtn = document.getElementById('startBtn');
const stopBtn = document.getElementById('stopBtn');
const captureBtn = document.getElementById('captureBtn');
const videoFeed = document.getElementById('videoFeed');
const videoPlaceholder = document.getElementById('videoPlaceholder');
const threatIndicator = document.getElementById('threatIndicator');
const threatText = document.getElementById('threatText');
const objectList = document.getElementById('objectList');
const objectCount = document.getElementById('objectCount');
const captureMsg = document.getElementById('captureMsg');
const recDot = document.getElementById('recDot');

let pollInterval = null;

async function loadSystemInfo() {
  try {
    const resp = await fetch('/system_info');
    const data = await resp.json();
    document.getElementById('deviceInfo').textContent = data.device;
    document.getElementById('modelInfo').textContent = data.model;
    document.getElementById('classesInfo').textContent = data.supported_classes;
  } catch (e) { /* silent */ }
}

startBtn.addEventListener('click', async () => {
  startBtn.disabled = true;
  try {
    const resp = await fetch('/start_detection', { method: 'POST' });
    const data = await resp.json();
    if (data.success) {
      videoFeed.src = '/video_feed?' + Date.now();
      videoPlaceholder.style.display = 'none';
      stopBtn.disabled = false;
      captureBtn.disabled = false;
      recDot.classList.add('active');
      pollInterval = setInterval(pollDetections, 1000);
    } else {
      startBtn.disabled = false;
    }
  } catch (e) {
    startBtn.disabled = false;
  }
});

stopBtn.addEventListener('click', async () => {
  await fetch('/stop_detection', { method: 'POST' });
  videoFeed.src = '';
  videoPlaceholder.style.display = 'flex';
  startBtn.disabled = false;
  stopBtn.disabled = true;
  captureBtn.disabled = true;
  recDot.classList.remove('active');
  if (pollInterval) clearInterval(pollInterval);
  resetThreatDisplay();
});

captureBtn.addEventListener('click', async () => {
  try {
    const resp = await fetch('/save_frame', { method: 'POST' });
    const data = await resp.json();
    captureMsg.classList.remove('hidden');
    if (data.success) {
      captureMsg.textContent = `✅ Frame saved: ${data.filename} (${data.objects_detected} objects)`;
    } else {
      captureMsg.textContent = `❌ ${data.error || 'Capture failed'}`;
    }
    setTimeout(() => captureMsg.classList.add('hidden'), 3000);
  } catch (e) {
    captureMsg.classList.remove('hidden');
    captureMsg.textContent = '❌ Could not save frame';
  }
});

function resetThreatDisplay() {
  threatIndicator.querySelector('.threat-dot').className = 'threat-dot safe';
  threatText.textContent = 'SAFE';
  objectList.innerHTML = '<p class="empty-hint">No objects detected yet.</p>';
  objectCount.textContent = '0';
}

async function pollDetections() {
  try {
    const resp = await fetch('/get_detections');
    const data = await resp.json();

    const dot = threatIndicator.querySelector('.threat-dot');
    dot.className = 'threat-dot ' + data.threat_level.toLowerCase();
    threatText.textContent = data.threat_level;

    if (!data.detections || data.detections.length === 0) {
      objectList.innerHTML = '<p class="empty-hint">No objects detected.</p>';
      objectCount.textContent = '0';
      return;
    }

    objectCount.textContent = data.detections.length;
    objectList.innerHTML = data.detections.map(d => `
      <div class="object-item threat-${d.threat}">
        <span>${d.label}</span>
        <span>${(d.confidence * 100).toFixed(0)}%</span>
      </div>
    `).join('');

  } catch (e) { /* silent, keep polling */ }
}

loadSystemInfo();