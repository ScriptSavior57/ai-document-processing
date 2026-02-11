// Configuration
const API_BASE_URL = 'https://api.dev.blueprint-analyze.com';
const FRONTEND_URL = 'https://dev.blueprint-analyze.com';

// Initialize on page load
document.addEventListener('DOMContentLoaded', function () {
    updateTime();
    setInterval(updateTime, 1000);
    updateUrls();
    checkConnection();
});

// Update current time
function updateTime() {
    const now = new Date();
    const timeString = now.toLocaleString('ja-JP');
    document.getElementById('currentTime').textContent = timeString;
}

// Update URLs in the table
function updateUrls() {
    document.getElementById('frontendUrl').textContent = FRONTEND_URL;
    document.getElementById('backendUrl').textContent = API_BASE_URL;
}

// Check connection status
async function checkConnection() {
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        if (response.ok) {
            document.getElementById('connectionStatus').textContent = 'Connected';
            document.getElementById('connectionStatus').style.color = 'green';
        } else {
            document.getElementById('connectionStatus').textContent = 'Disconnected';
            document.getElementById('connectionStatus').style.color = 'red';
        }
    } catch (error) {
        document.getElementById('connectionStatus').textContent = 'Error';
        document.getElementById('connectionStatus').style.color = 'red';
    }
}

// Fetch data from API
async function fetchData() {
    const responseDiv = document.getElementById('apiResponse');
    responseDiv.textContent = 'Loading...';

    try {
        const response = await fetch(`${API_BASE_URL}/api/sample`);
        const data = await response.json();

        if (response.ok) {
            responseDiv.textContent = JSON.stringify(data, null, 2);
        } else {
            responseDiv.textContent = `Error: ${response.status} ${response.statusText}`;
        }
    } catch (error) {
        responseDiv.textContent = `Error: ${error.message}`;
    }
}

// Health check
async function checkHealth() {
    const responseDiv = document.getElementById('apiResponse');
    responseDiv.textContent = 'Checking health...';

    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        const data = await response.json();

        if (response.ok) {
            responseDiv.textContent = JSON.stringify(data, null, 2);
            checkConnection(); // Update connection status
        } else {
            responseDiv.textContent = `Error: ${response.status} ${response.statusText}`;
        }
    } catch (error) {
        responseDiv.textContent = `Error: ${error.message}`;
    }
} 