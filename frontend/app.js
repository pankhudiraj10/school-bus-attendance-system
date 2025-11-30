const API_BASE_URL = 'http://localhost:8001';
let currentUser = null;
let dashboardData = null;
let scanning = false;

// Initialize app
document.addEventListener('DOMContentLoaded', function() {
    checkAuth();
    loadDashboard();
    setupEventListeners();
    setInterval(loadDashboard, 30000); // Auto-refresh every 30 seconds
});

function checkAuth() {
    const token = localStorage.getItem('token');
    const user = localStorage.getItem('user');
    
    if (!token || !user) {
        window.location.href = 'login.html';
        return;
    }
    
    currentUser = JSON.parse(user);
    document.getElementById('userInfo').textContent = `${currentUser.username} (${currentUser.role})`;
    
    // Show admin section if user is admin
    if (currentUser.role === 'admin') {
        document.getElementById('adminSection').classList.remove('d-none');
    }
}

function getAuthHeaders() {
    return {
        'Authorization': `Bearer ${localStorage.getItem('token')}`,
        'Content-Type': 'application/json'
    };
}

async function apiCall(endpoint, options = {}) {
    try {
        const response = await fetch(`${API_BASE_URL}${endpoint}`, {
            ...options,
            headers: { ...getAuthHeaders(), ...options.headers }
        });
        
        if (response.status === 401) {
            logout();
            return;
        }
        
        const data = await response.json();
        if (!response.ok) throw new Error(data.detail || 'API Error');
        return data;
    } catch (error) {
        showAlert(error.message, 'danger');
        throw error;
    }
}

async function loadDashboard() {
    try {
        dashboardData = await apiCall('/dashboard');
        updateDashboard();
    } catch (error) {
        console.error('Error loading dashboard:', error);
    }
}

function updateDashboard() {
    if (!dashboardData) return;
    
    if (!dashboardData.is_working_day) {
        document.getElementById('holidayBanner').classList.remove('d-none');
        document.getElementById('presentCount').textContent = '-';
        document.getElementById('absentCount').textContent = '-';
        document.getElementById('totalCount').textContent = '-';
        document.getElementById('busCount').textContent = '-';
        return;
    }
    
    document.getElementById('holidayBanner').classList.add('d-none');
    
    const present = dashboardData.attendance.filter(s => s.status === 'present').length;
    const absent = dashboardData.attendance.filter(s => s.status === 'absent').length;
    const total = dashboardData.attendance.length;
    
    document.getElementById('presentCount').textContent = present;
    document.getElementById('absentCount').textContent = absent;
    document.getElementById('totalCount').textContent = total;
    document.getElementById('busCount').textContent = dashboardData.bus_summary.length;
    
    updateAttendanceList();
    updateBusSummary();
}

function updateAttendanceList() {
    const container = document.getElementById('attendanceList');
    const attendance = dashboardData.attendance || [];
    
    if (attendance.length === 0) {
        container.innerHTML = '<p class="text-muted">No attendance records today</p>';
        return;
    }
    
    const html = attendance.map(record => `
        <div class="border-bottom pb-2 mb-2">
            <div class="d-flex justify-content-between align-items-center">
                <div>
                    <strong>${record.name}</strong>
                    <small class="text-muted d-block">ID: ${record.student_id} | Class: ${record.class} | Bus: ${record.bus_number}</small>
                </div>
                <span class="badge ${record.status === 'present' ? 'bg-success' : 'bg-danger'}">
                    ${record.status.toUpperCase()}
                </span>
            </div>
        </div>
    `).join('');
    
    container.innerHTML = html;
}

function updateBusSummary() {
    const tbody = document.getElementById('busSummary');
    const summary = dashboardData.bus_summary || [];
    
    if (summary.length === 0) {
        tbody.innerHTML = '<tr><td colspan="4" class="text-muted">No bus data</td></tr>';
        return;
    }
    
    const html = summary.map(bus => {
        const total = bus.present + bus.absent;
        const status = bus.absent === 0 ? 
            '<span class="badge bg-success">Complete</span>' :
            `<span class="badge bg-warning">${bus.absent} Missing</span>`;
        
        return `
            <tr>
                <td><strong>${bus.bus_number}</strong></td>
                <td class="text-success">${bus.present}</td>
                <td class="text-danger">${bus.absent}</td>
                <td>${status}</td>
            </tr>
        `;
    }).join('');
    
    tbody.innerHTML = html;
}

function setupEventListeners() {
    // QR Scanner
    document.getElementById('startScan').addEventListener('click', startScanning);
    document.getElementById('stopScan').addEventListener('click', stopScanning);
    
    // Forms
    document.getElementById('studentForm').addEventListener('submit', handleAddStudent);
    document.getElementById('holidayForm').addEventListener('submit', handleAddHoliday);
}

// QR Scanner Functions
async function startScanning() {
    try {
        let stream;
        try {
            stream = await navigator.mediaDevices.getUserMedia({ 
                video: { facingMode: 'environment' } 
            });
        } catch (e) {
            stream = await navigator.mediaDevices.getUserMedia({ 
                video: true 
            });
        }
        
        const video = document.getElementById('qrVideo');
        video.srcObject = stream;
        video.play();
        scanning = true;
        
        document.getElementById('startScan').classList.add('d-none');
        document.getElementById('stopScan').classList.remove('d-none');
        document.getElementById('scanResult').innerHTML = '<p class="text-info">Scanner ready. Point camera at QR code...</p>';
        
        requestAnimationFrame(scanQRCode);
    } catch (error) {
        document.getElementById('scanResult').innerHTML = `
            <div class="alert alert-danger">
                <strong>Camera Error:</strong> ${error.message}<br>
                <small>Manual QR entry available below</small>
            </div>
            <div class="mt-3">
                <input type="text" class="form-control" id="manualQR" placeholder="Enter QR code (e.g., QR_STU001_abc123)">
                <button class="btn btn-primary mt-2" onclick="processManualQR()">Submit QR</button>
            </div>
        `;
    }
}

function stopScanning() {
    scanning = false;
    const video = document.getElementById('qrVideo');
    
    if (video.srcObject) {
        video.srcObject.getTracks().forEach(track => track.stop());
        video.srcObject = null;
    }
    
    document.getElementById('startScan').classList.remove('d-none');
    document.getElementById('stopScan').classList.add('d-none');
    document.getElementById('scanResult').innerHTML = '';
}

function scanQRCode() {
    if (!scanning) return;
    
    const video = document.getElementById('qrVideo');
    
    if (video.readyState === video.HAVE_ENOUGH_DATA) {
        const canvas = document.createElement('canvas');
        const context = canvas.getContext('2d');
        canvas.height = video.videoHeight;
        canvas.width = video.videoWidth;
        context.drawImage(video, 0, 0, canvas.width, canvas.height);
        
        const imageData = context.getImageData(0, 0, canvas.width, canvas.height);
        const code = jsQR(imageData.data, imageData.width, imageData.height);
        
        if (code) {
            processQRScan(code.data);
            return;
        }
    }
    
    requestAnimationFrame(scanQRCode);
}

async function processQRScan(qrData) {
    try {
        document.getElementById('scanResult').innerHTML = '<p class="text-warning">Processing scan...</p>';
        
        // Extract student ID from QR data (format: QR_STUDENTID_HASH)
        const parts = qrData.split('_');
        if (parts.length < 2 || !parts[0] === 'QR') {
            throw new Error('Invalid QR code format');
        }
        
        const studentId = parts[1]; // Get STUDENTID from QR_STUDENTID_HASH
        
        const result = await apiCall('/attendance/mark', {
            method: 'POST',
            body: JSON.stringify({
                student_id: studentId,
                qr_value: qrData
            })
        });
        
        document.getElementById('scanResult').innerHTML = `
            <div class="alert alert-success">
                <strong>Success!</strong><br>
                ${result.message}
            </div>
        `;
        
        setTimeout(() => {
            loadDashboard();
            stopScanning();
            bootstrap.Modal.getInstance(document.getElementById('scanModal')).hide();
        }, 2000);
        
    } catch (error) {
        document.getElementById('scanResult').innerHTML = `
            <div class="alert alert-danger">
                <strong>Error:</strong> ${error.message}
            </div>
        `;
    }
}

// Form Handlers
async function handleAddStudent(e) {
    e.preventDefault();
    
    const studentData = {
        student_id: document.getElementById('studentId').value,
        name: document.getElementById('studentName').value,
        class_name: document.getElementById('studentClass').value,
        bus_number: document.getElementById('busNumber').value,
        parent_phone: document.getElementById('parentPhone').value || null
    };
    
    try {
        const result = await apiCall('/students', {
            method: 'POST',
            body: JSON.stringify(studentData)
        });
        
        showAlert(`Student added successfully. QR Code: ${result.qr_value}. Image saved: ${result.qr_image}`, 'success');
        document.getElementById('studentForm').reset();
        bootstrap.Modal.getInstance(document.getElementById('studentModal')).hide();
        loadDashboard();
    } catch (error) {
        // Error already shown by apiCall
    }
}

async function handleAddHoliday(e) {
    e.preventDefault();
    
    const holidayData = {
        date: document.getElementById('holidayDate').value,
        reason: document.getElementById('holidayReason').value
    };
    
    try {
        await apiCall('/holidays', {
            method: 'POST',
            body: JSON.stringify(holidayData)
        });
        
        showAlert('Holiday added successfully', 'success');
        document.getElementById('holidayForm').reset();
        bootstrap.Modal.getInstance(document.getElementById('holidayModal')).hide();
    } catch (error) {
        // Error already shown by apiCall
    }
}

// Utility Functions
function refreshDashboard() {
    loadDashboard();
    showAlert('Dashboard refreshed', 'success');
}

async function sendAlerts() {
    try {
        await apiCall('/alerts/send-missing', { method: 'POST' });
        showAlert('Alert process started', 'info');
    } catch (error) {
        // Error already shown by apiCall
    }
}

function viewReports() {
    // Placeholder for reports functionality
    showAlert('Reports feature coming soon', 'info');
}

function logout() {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    window.location.href = 'login.html';
}

function processManualQR() {
    const qrValue = document.getElementById('manualQR').value.trim();
    if (qrValue) {
        processQRScan(qrValue);
    } else {
        showAlert('Please enter a QR code', 'warning');
    }
}

function showAlert(message, type) {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
    alertDiv.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(alertDiv);
    
    setTimeout(() => {
        if (alertDiv.parentNode) {
            alertDiv.parentNode.removeChild(alertDiv);
        }
    }, 5000);
}