
// Get DOM elements
const webcam = document.getElementById('webcam');
const canvas = document.getElementById('canvas');
const ctx = canvas.getContext('2d');
const startBtn = document.getElementById('startBtn');
const captureBtn = document.getElementById('captureBtn');
const stopBtn = document.getElementById('stopBtn');
const status = document.getElementById('status');
const predictionResult = document.getElementById('predictionResult');
const capturedImage = document.getElementById('capturedImage');
const capturedImg = document.getElementById('capturedImg');
const probabilitiesChart = document.getElementById('probabilitiesChart');
const probabilitiesBars = document.getElementById('probabilitiesBars');

let stream = null;

// Start webcam
startBtn.addEventListener('click', async () => {
    try {
        stream = await navigator.mediaDevices.getUserMedia({ 
            video: { 
                width: { ideal: 640 },
                height: { ideal: 480 }
            } 
        });
        webcam.srcObject = stream;
        
        startBtn.disabled = true;
        captureBtn.disabled = false;
        stopBtn.disabled = false;
        
        updateStatus('Camera started successfully', 'success');
    } catch (error) {
        console.error('Error accessing webcam:', error);
        updateStatus('Error: Could not access webcam', 'error');
    }
});

// Stop webcam
stopBtn.addEventListener('click', () => {
    if (stream) {
        stream.getTracks().forEach(track => track.stop());
        webcam.srcObject = null;
        stream = null;
        
        startBtn.disabled = false;
        captureBtn.disabled = true;
        stopBtn.disabled = true;
        
        updateStatus('Camera stopped', '');
    }
});

// Capture and predict
captureBtn.addEventListener('click', async () => {
    // Set canvas size to match video
    canvas.width = webcam.videoWidth;
    canvas.height = webcam.videoHeight;
    
    // Draw current frame to canvas
    ctx.drawImage(webcam, 0, 0);
    
    // Get image data as base64
    const imageData = canvas.toDataURL('image/jpeg');
    
    // Show captured image
    capturedImg.src = imageData;
    capturedImage.style.display = 'block';
    
    // Update status
    updateStatus('Processing image...', 'processing');
    captureBtn.disabled = true;
    
    // Send to backend for prediction
    try {
        const response = await fetch('/predict', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ image: imageData })
        });
        
        const result = await response.json();
        
        if (result.success) {
            displayPrediction(result);
            updateStatus('Detection complete!', 'success');
        } else {
            updateStatus(`Error: ${result.error}`, 'error');
        }
    } catch (error) {
        console.error('Error:', error);
        updateStatus('Error: Could not connect to server', 'error');
    } finally {
        captureBtn.disabled = false;
    }
});

// Display prediction results
function displayPrediction(result) {
    // Show main prediction
    predictionResult.innerHTML = `
        <div class="prediction-label">${result.prediction}</div>
        <div class="confidence-score">Confidence: ${result.confidence}%</div>
    `;
    
    // Show all probabilities
    probabilitiesBars.innerHTML = '';
    
    // Sort probabilities by value (descending)
    const sortedProbs = Object.entries(result.all_probabilities)
        .sort((a, b) => b[1] - a[1]);
    
    sortedProbs.forEach(([className, probability]) => {
        const barDiv = document.createElement('div');
        barDiv.className = 'probability-bar';
        
        barDiv.innerHTML = `
            <div class="probability-label">
                <span>${className}</span>
                <span>${probability.toFixed(2)}%</span>
            </div>
            <div class="probability-track">
                <div class="probability-fill" style="width: ${probability}%">
                    ${probability > 10 ? probability.toFixed(1) + '%' : ''}
                </div>
            </div>
        `;
        
        probabilitiesBars.appendChild(barDiv);
    });
    
    probabilitiesChart.style.display = 'block';
}

// Update status message
function updateStatus(message, type = '') {
    status.textContent = message;
    status.className = 'status';
    if (type) {
        status.classList.add(type);
    }
}

// Check server health on load
window.addEventListener('load', async () => {
    try {
        const response = await fetch('/health');
        const health = await response.json();
        
        if (health.model_loaded) {
            updateStatus('Ready! Click "Start Camera" to begin', 'success');
        } else {
            updateStatus('Warning: Model not loaded. Check server console.', 'error');
        }
    } catch (error) {
        updateStatus('Warning: Could not connect to server', 'error');
    }
});
