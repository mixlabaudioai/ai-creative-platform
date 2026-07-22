const history = document.getElementById('conversation-history');
const sceneStateList = document.getElementById('scene-state');
const executionStateList = document.getElementById('execution-state');
const eventLog = document.getElementById('event-log');
const jarvisStatus = document.getElementById('jarvis-status');
const blenderStatus = document.getElementById('blender-status');
const memoryStatus = document.getElementById('memory-status');
const voiceStatus = document.getElementById('voice-status');
const projectState = document.getElementById('project-state');
const memoryState = document.getElementById('memory-state');
const toolCount = document.getElementById('tool-count');
const thinking = document.getElementById('thinking-indicator');
const modeSelector = document.getElementById('mode-selector');
const form = document.getElementById('chat-form');
const input = document.getElementById('message-input');

function appendMessage(role, text) {
  const entry = document.createElement('div');
  entry.className = `message ${role}`;
  entry.textContent = `${role === 'user' ? 'You' : 'Jarvis'}: ${text}`;
  history.appendChild(entry);
  history.scrollTop = history.scrollHeight;
}

function log(message) {
  eventLog.textContent = `${eventLog.textContent}\n${message}`.trim();
}

function listInto(element, rows) {
  element.innerHTML = '';
  rows.forEach(([label, value]) => {
    const item = document.createElement('li');
    item.textContent = `${label}: ${value}`;
    element.appendChild(item);
  });
}

function renderStatus(status) {
  jarvisStatus.textContent = `Jarvis: ${status.status}`;
  blenderStatus.textContent = `Blender: ${status.blender}`;
  memoryStatus.textContent = `Memory: ${status.memory.loaded ? 'Loaded' : 'Unavailable'}`;
  voiceStatus.textContent = `Voice: ${status.voice.status}`;
  toolCount.textContent = `Tools: ${status.diagnostics.tools.length}`;
  projectState.textContent = status.project ? `${status.project.name} · ${status.project.updated_at}` : 'No project yet.';
  memoryState.textContent = `${status.memory.messages} messages · ${status.memory.projects} projects`;
  const plan = status.scene_plan || {};
  listInto(sceneStateList, [
    ['Style', plan.style || 'waiting'],
    ['Objects', (plan.objects || []).join(', ') || 'pending'],
    ['Materials', (plan.materials || []).join(', ') || 'pending'],
    ['Lighting', (plan.lighting || []).join(', ') || 'pending'],
  ]);
  const execution = status.execution || [];
  listInto(executionStateList, execution.length ? execution.map(action => [action.description || action.action, 'ready']) : [['Current action', 'Idle']]);
}

async function refreshState() {
  try {
    const response = await fetch('/status');
    renderStatus(await response.json());
  } catch (error) {
    log(`Status check failed: ${error}`);
    jarvisStatus.textContent = 'Jarvis: diagnostics unavailable';
  }
}

modeSelector.addEventListener('change', () => log(`Mode selected: ${modeSelector.value}`));
form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const message = input.value.trim();
  if (!message) return;
  appendMessage('user', message);
  input.value = '';
  thinking.textContent = 'Thinking…';
  thinking.classList.add('active');
  log(`Received command: ${message}`);
  try {
    const response = await fetch('/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message, mode: modeSelector.value }),
    });
    const payload = await response.json();
    if (payload.success) {
      appendMessage('assistant', payload.response);
      log('Assistant completed request');
    } else {
      appendMessage('assistant', payload.error || 'Request failed');
      log(payload.error || 'Request failed');
    }
  } catch (error) {
    appendMessage('assistant', 'I could not reach the assistant service.');
    log(`Request error: ${error}`);
  } finally {
    thinking.textContent = 'Ready';
    thinking.classList.remove('active');
    refreshState();
  }
});

refreshState();
