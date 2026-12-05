const phoneInput = document.getElementById('phone-input');
const callButton = document.getElementById('call-button');
const statusPill = document.getElementById('status-pill');
const logOutput = document.getElementById('log-output');
const animationLabel = document.getElementById('animation-label');

function updateStatus(status, detail = '') {
  statusPill.textContent = status;
  if (detail) {
    logOutput.textContent = `${new Date().toLocaleTimeString()} — ${detail}`;
  }
}

function setIdleState() {
  callButton.disabled = false;
  statusPill.textContent = 'Ready';
  animationLabel.textContent = 'Waiting to connect…';
}

function setConnectingState() {
  callButton.disabled = true;
  statusPill.textContent = 'Connecting…';
  animationLabel.textContent = 'Call is being launched. Please wait.';
}

async function triggerCall(phoneNumber) {
  setConnectingState();
  updateStatus('Sending', `Launching call to ${phoneNumber}`);

  try {
    const response = await fetch('/trigger_call', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ phone_number: phoneNumber }),
    });

    const payload = await response.json();
    if (!response.ok || payload.status !== 'ok') {
      throw new Error(payload.message || 'Call failed to start');
    }

    updateStatus('Connected', `Call request sent: ${payload.call_sid}`);
    logOutput.textContent = `Call request sent to ${phoneNumber}\nStatus: ${payload.status}\nCall SID: ${payload.call_sid}`;
    animationLabel.textContent = 'Webhook delivered successfully.';
  } catch (error) {
    updateStatus('Error', error.message);
    logOutput.textContent = `Error launching call: ${error.message}`;
    animationLabel.textContent = 'Unable to place call.';
  } finally {
    setTimeout(setIdleState, 3000);
  }
}

callButton.addEventListener('click', () => {
  const phoneNumber = phoneInput.value.trim();
  if (!phoneNumber) {
    updateStatus('Error', 'Enter a phone number first.');
    logOutput.textContent = 'Please provide a destination phone number in E.164 format.';
    return;
  }

  triggerCall(phoneNumber);
});
