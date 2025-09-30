const API_URL = 'http://localhost:5000';

// DOM elements
const modeRadios = document.querySelectorAll('input[name="mode"]');
const voiceSelect = document.getElementById('voice-select');
const rateSlider = document.getElementById('rate-slider');
const volumeSlider = document.getElementById('volume-slider');
const rateValue = document.getElementById('rate-value');
const volumeValue = document.getElementById('volume-value');
const textInput = document.getElementById('text-input');
const previewBtn = document.getElementById('preview-btn');
const saveBtn = document.getElementById('save-btn');
const stopBtn = document.getElementById('stop-btn');
const status = document.getElementById('status');
const listVoicesBtn = document.getElementById('list-voices-btn');
const audioPreview = document.getElementById('audio-preview');
const audioPlayer = document.getElementById('audio-player');
const closePreview = document.getElementById('close-preview');
const charCount = document.getElementById('char-count');
const wordCount = document.getElementById('word-count');

// Update slider displays
rateSlider.addEventListener('input', (e) => {
    rateValue.textContent = `${e.target.value > 0 ? '+' : ''}${e.target.value}%`;
});

volumeSlider.addEventListener('input', (e) => {
    volumeValue.textContent = `${e.target.value > 0 ? '+' : ''}${e.target.value}%`;
});

// Character and word counter
textInput.addEventListener('input', (e) => {
    const text = e.target.value;
    const chars = text.length;
    const words = text.trim().split(/\s+/).filter(word => word.length > 0).length;

    charCount.textContent = chars;
    wordCount.textContent = words;
});

// Close preview
closePreview.addEventListener('click', () => {
    audioPreview.style.display = 'none';
    audioPlayer.pause();
    audioPlayer.src = '';
});

// Mode change
modeRadios.forEach(radio => {
    radio.addEventListener('change', async (e) => {
        if (e.target.value === 'offline') {
            await loadOfflineVoices();
            rateSlider.parentElement.style.display = 'block';
            volumeSlider.parentElement.style.display = 'block';
        } else {
            loadOnlineVoices();
            rateSlider.parentElement.style.display = 'block';
            volumeSlider.parentElement.style.display = 'block';
        }
    });
});

// Load online voices
function loadOnlineVoices() {
    voiceSelect.innerHTML = `
        <option value="en-US-AriaNeural">en-US-AriaNeural (Female)</option>
        <option value="en-US-GuyNeural">en-US-GuyNeural (Male)</option>
        <option value="en-GB-SoniaNeural">en-GB-SoniaNeural (Female, British)</option>
        <option value="en-GB-RyanNeural">en-GB-RyanNeural (Male, British)</option>
        <option value="en-AU-NatashaNeural">en-AU-NatashaNeural (Female, Australian)</option>
        <option value="en-AU-WilliamNeural">en-AU-WilliamNeural (Male, Australian)</option>
        <option value="en-IN-NeerjaNeural">en-IN-NeerjaNeural (Female, Indian)</option>
        <option value="en-US-JennyNeural">en-US-JennyNeural (Female)</option>
        <option value="en-US-EricNeural">en-US-EricNeural (Male)</option>
    `;
}

// Load offline voices
async function loadOfflineVoices() {
    try {
        const response = await fetch(`${API_URL}/list-offline-voices`);
        const data = await response.json();

        if (data.voices && data.voices.length > 0) {
            voiceSelect.innerHTML = data.voices.map((voice, idx) =>
                `<option value="${idx}">${voice.name}</option>`
            ).join('');
        } else {
            showStatus('No offline voices available', 'error');
        }
    } catch (error) {
        showStatus('Failed to load offline voices: ' + error.message, 'error');
    }
}

// Preview
previewBtn.addEventListener('click', async () => {
    const text = textInput.value.trim();
    if (!text) {
        showStatus('Please enter some text', 'error');
        return;
    }

    const mode = document.querySelector('input[name="mode"]:checked').value;

    if (mode === 'offline') {
        showStatus('Preview only works with online mode', 'error');
        return;
    }

    previewBtn.disabled = true;
    saveBtn.disabled = true;
    stopBtn.disabled = false;

    try {
        await generatePreview(text);
    } catch (error) {
        showStatus('Error: ' + error.message, 'error');
    } finally {
        previewBtn.disabled = false;
        saveBtn.disabled = false;
        stopBtn.disabled = true;
    }
});

// Generate preview
async function generatePreview(text) {
    const voice = voiceSelect.value;
    const rate = parseInt(rateSlider.value);
    const volume = parseInt(volumeSlider.value);

    showStatus('Generating preview...', 'info');

    const response = await fetch(`${API_URL}/generate-preview`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            text,
            voice,
            rate: `${rate >= 0 ? '+' : ''}${rate}%`,
            volume: `${volume >= 0 ? '+' : ''}${volume}%`
        })
    });

    const data = await response.json();

    if (data.success) {
        // Load audio file into player
        audioPlayer.src = `${API_URL}/audio/${data.filename}`;
        audioPreview.style.display = 'block';
        showStatus('Preview ready!', 'success');
    } else {
        throw new Error(data.error || 'Failed to generate preview');
    }
}

// Speak offline
async function speakOffline(text) {
    const voiceIndex = parseInt(voiceSelect.value);
    const rate = 150 + parseInt(rateSlider.value);
    const volume = 1.0 + (parseInt(volumeSlider.value) / 100);

    showStatus('Speaking...', 'info');

    const response = await fetch(`${API_URL}/speak-offline`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            text,
            voice_index: voiceIndex,
            rate,
            volume
        })
    });

    const data = await response.json();

    if (data.success) {
        showStatus('Done!', 'success');
    } else {
        throw new Error(data.error || 'Failed to speak');
    }
}

// Save to file
saveBtn.addEventListener('click', async () => {
    const text = textInput.value.trim();
    if (!text) {
        showStatus('Please enter some text', 'error');
        return;
    }

    const mode = document.querySelector('input[name="mode"]:checked').value;

    if (mode === 'offline') {
        showStatus('Save to file only works with online mode', 'error');
        return;
    }

    const filename = `speech_${Date.now()}.mp3`;

    speakBtn.disabled = true;
    saveBtn.disabled = true;

    try {
        const voice = voiceSelect.value;
        const rate = parseInt(rateSlider.value);
        const volume = parseInt(volumeSlider.value);

        showStatus('Generating and saving...', 'info');

        const response = await fetch(`${API_URL}/save-to-file`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                text,
                voice,
                rate: `${rate >= 0 ? '+' : ''}${rate}%`,
                volume: `${volume >= 0 ? '+' : ''}${volume}%`,
                filename
            })
        });

        const data = await response.json();

        if (data.success) {
            showStatus(`Saved to: ${data.file}`, 'success');
        } else {
            throw new Error(data.error || 'Failed to save');
        }
    } catch (error) {
        showStatus('Error: ' + error.message, 'error');
    } finally {
        speakBtn.disabled = false;
        saveBtn.disabled = false;
    }
});

// Stop (placeholder)
stopBtn.addEventListener('click', () => {
    showStatus('Stop functionality not implemented', 'info');
    stopBtn.disabled = true;
    speakBtn.disabled = false;
    saveBtn.disabled = false;
});

// List all voices
listVoicesBtn.addEventListener('click', async () => {
    const mode = document.querySelector('input[name="mode"]:checked').value;

    try {
        showStatus('Fetching voices...', 'info');

        const endpoint = mode === 'online' ? '/list-online-voices' : '/list-offline-voices';
        const response = await fetch(`${API_URL}${endpoint}`);
        const data = await response.json();

        if (mode === 'online') {
            alert(`Available online voices: ${data.voices.length}\n\nSome popular options:\n- en-US-AriaNeural (Female)\n- en-US-GuyNeural (Male)\n- en-GB-SoniaNeural (Female, British)\n- en-GB-RyanNeural (Male, British)\n\nFor full list, check the console or visit:\nhttps://speech.microsoft.com/portal/voicegallery`);
            console.log('All voices:', data.voices);
        } else {
            const voiceList = data.voices.map((v, i) => `${i}: ${v.name}`).join('\n');
            alert(`Available offline voices:\n\n${voiceList}`);
        }

        showStatus('', '');
    } catch (error) {
        showStatus('Error fetching voices: ' + error.message, 'error');
    }
});

// Show status
function showStatus(message, type) {
    status.textContent = message;
    status.className = `status ${type}`;
}