document.addEventListener('DOMContentLoaded', () => {
    // --- DOM Elements ---
    const uploadArea = document.getElementById('uploadArea');
    const imageUpload = document.getElementById('image-upload');
    const fileNameDisplay = document.getElementById('fileNameDisplay');
    const classifyButton = document.getElementById('classifyButton');
    const resultSection = document.getElementById('resultSection');
    const predictedClassElement = document.getElementById('predictedClass');
    const confidenceElement = document.getElementById('confidence');
    const timeElapsedElement = document.getElementById('timeElapsed');
    const progressContainer = document.getElementById('progressContainer');
    const progressBar = document.getElementById('progressBar');
    const chartSection = document.getElementById('chartSection');
    const chartTabs = document.getElementById('chartTabs');
    const noResultContainer = document.getElementById('noResultContainer');
    const barChartCanvas = document.getElementById('barChart');
    const pieChartCanvas = document.getElementById('pieChart');
    const lineChartCanvas = document.getElementById('lineChart');
    const webcamVideo = document.getElementById('webcamVideo');
    const webcamCanvas = document.getElementById('webcamCanvas');
    const startCameraButton = document.getElementById('startCameraButton');
    const captureButton = document.getElementById('captureButton');
    const stopCameraButton = document.getElementById('stopCameraButton');
    const exportButton = document.getElementById('exportButton');
    const exportDropdown = document.getElementById('exportDropdown');
    const historyTableBody = document.getElementById('historyTableBody');

    let uploadedFile;
    let currentCharts = {};
    let mediaStream = null;
    let latestClassification = null;

    // --- Toast Notification ---
    function showToast(type, message) {
        let icon;
        let title;
        switch (type) {
            case 'success':
                icon = 'success';
                title = 'Success!';
                break;
            case 'warning':
                icon = 'warning';
                title = 'Warning!';
                break;
            case 'error':
                icon = 'error';
                title = 'Error!';
                break;
            default:
                icon = 'info';
                title = 'Info';
        }
        Swal.fire({
            title: title,
            text: message,
            icon: icon,
            confirmButtonText: 'OK',
            backdrop: false,
            toast: true,
            position: 'top-end',
            timer: 3000,
            showConfirmButton: false
        });
    }

    // --- Reset Button Logic ---
    const resetButton = document.getElementById('resetButton');
    if (resetButton) {
        resetButton.addEventListener('click', () => {
            latestClassification = null;
            if (imageUpload) imageUpload.value = '';
            if (fileNameDisplay) fileNameDisplay.textContent = 'Click to browse or drag and drop';
            if (classifyButton) classifyButton.disabled = true;
            if (resultSection) resultSection.classList.add('hidden');
            if (progressBar) progressBar.style.width = '0%';
            if (chartSection) chartSection.classList.add('hidden');
            if (noResultContainer) noResultContainer.style.display = 'block';
            if (chartTabs) chartTabs.style.display = 'none';
            Object.values(currentCharts).forEach(chart => chart.destroy());
            currentCharts = {};
        });
    }

    // --- Update Charts Function ---
    function updateCharts(result) {
        const { class_names, class_probabilities } = result.classificationData;

        // Destroy existing charts
        Object.values(currentCharts).forEach(chart => chart.destroy());
        currentCharts = {};

        // Detect theme
        const isDarkMode = document.body.classList.contains('dark');
        const textColor = isDarkMode ? '#fff' : '#000';
        const gridColor = isDarkMode ? '#444' : '#ccc';
        const tooltipBg = isDarkMode ? '#333' : '#fff';

        // Common chart data
        const commonData = {
            labels: class_names,
            datasets: [{
                label: 'Probability',
                data: class_probabilities,
                backgroundColor: [
                    'rgba(255, 99, 132, 0.5)',  // Bird-drop
                    'rgba(54, 162, 235, 0.5)',  // Clean
                    'rgba(255, 206, 86, 0.5)',  // Dusty
                    'rgba(75, 192, 192, 0.5)',  // Electrical-Damage
                    'rgba(153, 102, 255, 0.5)', // Physical-Damage
                    'rgba(255, 159, 64, 0.5)',  // Snow-Covered
                    'rgba(199, 199, 199, 0.5)'  // Dirty
                ],
                borderColor: [
                    'rgba(255, 99, 132, 1)',
                    'rgba(54, 162, 235, 1)',
                    'rgba(255, 206, 86, 1)',
                    'rgba(75, 192, 192, 1)',
                    'rgba(153, 102, 255, 1)',
                    'rgba(255, 159, 64, 1)',
                    'rgba(199, 199, 199, 1)'
                ],
                borderWidth: 1
            }]
        };

        // Common chart options
        const commonOptions = {
            responsive: true,
            plugins: {
                tooltip: {
                    enabled: true,
                    titleColor: textColor,
                    bodyColor: textColor,
                    backgroundColor: tooltipBg
                },
                legend: {
                    labels: {
                        color: textColor
                    }
                }
            }
        };

        // Bar chart with threshold annotation
        currentCharts.bar = new Chart(barChartCanvas, {
            type: 'bar',
            data: commonData,
            options: {
                ...commonOptions,
                scales: {
                    x: {
                        ticks: {
                            color: textColor,
                            maxRotation: 45,
                            minRotation: 45
                        },
                        grid: {
                            display: false
                        }
                    },
                    y: {
                        ticks: {
                            color: textColor,
                            beginAtZero: true,
                            callback: value => `${(value * 100).toFixed(0)}%`
                        },
                        grid: {
                            color: gridColor
                        },
                        max: 1
                    }
                },
                plugins: {
                    ...commonOptions.plugins,
                    annotation: {
                        annotations: {
                            line1: {
                                type: 'line',
                                yMin: 0.5,
                                yMax: 0.5,
                                borderColor: 'red',
                                borderWidth: 2,
                                label: {
                                    content: 'Threshold (50%)',
                                    enabled: true,
                                    position: 'start',
                                    color: textColor,
                                    backgroundColor: isDarkMode ? '#222' : '#eee'
                                }
                            }
                        }
                    }
                }
            }
        });

        // Pie chart
        currentCharts.pie = new Chart(pieChartCanvas, {
            type: 'pie',
            data: commonData,
            options: {
                ...commonOptions,
                plugins: {
                    ...commonOptions.plugins,
                    legend: {
                        position: 'bottom',
                        labels: {
                            color: textColor,
                            padding: 20
                        }
                    },
                    tooltip: {
                        ...commonOptions.plugins.tooltip,
                        callbacks: {
                            label: context => {
                                const value = context.parsed;
                                return `${context.label}: ${(value * 100).toFixed(2)}%`;
                            }
                        }
                    }
                }
            }
        });

        // Line chart
        currentCharts.line = new Chart(lineChartCanvas, {
            type: 'line',
            data: {
                ...commonData,
                datasets: [{
                    ...commonData.datasets[0],
                    fill: false,
                    tension: 0.1
                }]
            },
            options: {
                ...commonOptions,
                scales: {
                    x: {
                        ticks: {
                            color: textColor,
                            maxRotation: 45,
                            minRotation: 45
                        },
                        grid: {
                            display: false
                        }
                    },
                    y: {
                        ticks: {
                            color: textColor,
                            beginAtZero: true,
                            callback: value => `${(value * 100).toFixed(0)}%`
                        },
                        grid: {
                            color: gridColor
                        },
                        max: 1
                    }
                }
            }
        });
    }

    // --- Webcam Functionality ---
    startCameraButton.addEventListener('click', async () => {
        if (!mediaStream) {
            try {
                mediaStream = await navigator.mediaDevices.getUserMedia({ 
                    video: { facingMode: 'environment' } 
                });
                webcamVideo.srcObject = mediaStream;
                webcamVideo.classList.remove('hidden');
                captureButton.classList.remove('hidden');
                stopCameraButton.classList.remove('hidden');
                startCameraButton.classList.add('hidden');
                showToast('success', 'Webcam opened successfully!');
            } catch (error) {
                console.error('Error accessing webcam:', error);
                let errorMessage = 'Could not access webcam. Please ensure you have granted permission.';
                
                if (error.name === 'NotAllowedError') {
                    errorMessage = 'Camera permission denied. Please allow camera access in browser settings.';
                } else if (error.name === 'NotFoundError') {
                    errorMessage = 'No camera device found. Please check your device.';
                } else if (error.name === 'NotReadableError') {
                    errorMessage = 'Camera is in use by another application. Please close it and try again.';
                } else if (error.name === 'SecurityError') {
                    errorMessage = 'Camera access requires HTTPS or localhost. Please use a secure connection.';
                }
                
                showToast('error', errorMessage);
            }
        }
    });

    function stopWebcam() {
        if (mediaStream) {
            mediaStream.getTracks().forEach(track => track.stop());
            mediaStream = null;
            webcamVideo.classList.add('hidden');
            captureButton.classList.add('hidden');
            stopCameraButton.classList.add('hidden');
            startCameraButton.classList.remove('hidden');
        }
    }

    stopCameraButton.addEventListener('click', stopWebcam);

    captureButton.addEventListener('click', () => {
        if (!mediaStream) {
            showToast('warning', 'Webcam is not started yet.');
            return;
        }
        if (webcamVideo.videoWidth === 0 || webcamVideo.videoHeight === 0) {
            showToast('error', 'Webcam video not loaded properly.');
            return;
        }
        const context = webcamCanvas.getContext('2d');
        context.drawImage(webcamVideo, 0, 0, webcamCanvas.width, webcamCanvas.height);
        const capturedImage = webcamCanvas.toDataURL('image/png');
        const byteString = atob(capturedImage.split(',')[1]);
        const mimeString = capturedImage.split(',')[0].split(':')[1].split(';')[0];
        const ab = new ArrayBuffer(byteString.length);
        const ia = new Uint8Array(ab);
        for (let i = 0; i < byteString.length; i++) {
            ia[i] = byteString.charCodeAt(i);
        }
        const blob = new Blob([ab], { type: mimeString });
        classifyCapturedImage(blob);
    });

    async function classifyCapturedImage(imageData) {
        if (!imageData) {
            showToast('warning', 'Please capture an image first.');
            return;
        }
        const formData = new FormData();
        const file = new File([imageData], "webcam_capture.png", { type: "image/png" });
        formData.append("file", file);
        classifyButton.disabled = true;
        progressContainer.classList.remove('hidden');
        progressBar.style.width = '30%';
        try {
            const response = await fetch("/api/v1/analysis/webcam-classify", {
                method: "POST",
                body: formData,
                credentials: 'include'
            });
            progressBar.style.width = '70%';
            if (!response.ok) {
                if (response.status === 401) {
                    showToast('error', 'Authentication failed. Please log in again.');
                    setTimeout(() => window.location.href = '/static/index.html', 1500);
                    return;
                }
                const errorData = await response.json();
                showToast('error', `Classification failed: ${errorData.detail || response.statusText}`);
                return;
            }
            const result = await response.json();
            displayClassificationResult(result);
            showToast('success', 'Image classified successfully!');
            fetchUpdatedHistory();
        } catch (error) {
            console.error("Error during classification:", error);
            showToast('error', 'An unexpected error occurred during classification.');
        } finally {
            classifyButton.disabled = false;
            progressContainer.classList.add('hidden');
            progressBar.style.width = '0%';
        }
    }

    // --- Display Classification Result ---
    function displayClassificationResult(result) {
        predictedClassElement.textContent = result.predicted_class;
        confidenceElement.textContent = `${(result.confidence * 100).toFixed(2)}%`;
        timeElapsedElement.textContent = `Time Elapsed: ${result.time_elapsed}ms`;
        resultSection.classList.remove('hidden');
        chartSection.classList.remove('hidden');
        noResultContainer.style.display = 'none';
        chartTabs.style.display = 'flex';
        updateCharts(result);
        const defaultTab = "bar";
        document.querySelectorAll('.tab-content').forEach(content => {
            content.style.display = content.getAttribute('data-tab') === defaultTab ? 'block' : 'none';
        });
        document.querySelectorAll('.tab-trigger').forEach(btn => {
            btn.setAttribute('aria-selected', btn.getAttribute('data-tab') === defaultTab);
        });
        latestClassification = {
            predicted_class: result.predicted_class,
            confidence: result.confidence,
            time_elapsed: result.time_elapsed,
            classificationData: result.classificationData
        };
    }

    // --- History Table ---
    function formatDate(dateString) {
        const date = new Date(dateString);
        const year = date.getFullYear();
        const month = String(date.getMonth() + 1).padStart(2, '0');
        const day = String(date.getDate()).padStart(2, '0');
        const hours = String(date.getHours()).padStart(2, '0');
        const minutes = String(date.getMinutes()).padStart(2, '0');
        return `${year}-${month}-${day} ${hours}:${minutes}`;
    }

    function populateHistoryTable(history) {
        historyTableBody.innerHTML = '';
        if (history && history.length > 0) {
            history.forEach(record => {
                const row = historyTableBody.insertRow();
                const dateCell = row.insertCell();
                dateCell.classList.add('p-4', 'align-middle');
                dateCell.textContent = formatDate(record.date);
                const imageCell = row.insertCell();
                imageCell.classList.add('p-4', 'align-middle');
                imageCell.textContent = record.image_name;
                const predictionCell = row.insertCell();
                predictionCell.classList.add('p-4', 'align-middle');
                const badge = document.createElement('span');
                badge.classList.add('badge', 'badge-outline', 'bg-amber-500-10', 'text-amber-500');
                badge.textContent = record.predicted_class;
                predictionCell.appendChild(badge);
                const confidenceCell = row.insertCell();
                confidenceCell.classList.add('p-4', 'align-middle');
                confidenceCell.textContent = (record.confidence * 100).toFixed(2) + '%';
                const timeCell = row.insertCell();
                timeCell.classList.add('p-4', 'align-middle');
                timeCell.textContent = (record.time_elapsed / 1000).toFixed(2) + 's';
                const actionsCell = row.insertCell();
                actionsCell.classList.add('p-4', 'align-middle');
                const detailsButton = document.createElement('button');
                detailsButton.classList.add('button', 'button-ghost', 'button-icon');
                detailsButton.innerHTML = `
                    <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <circle cx="12" cy="12" r="10"></circle>
                        <line x1="12" y1="16" x2="12" y2="12"></line>
                        <line x1="12" y1="8" x2="12.01" y2="8"></line>
                    </svg>
                `;
                actionsCell.appendChild(detailsButton);
            });
        } else {
            const row = historyTableBody.insertRow();
            const cell = row.insertCell();
            cell.colSpan = 6;
            cell.classList.add('p-4', 'text-center');
            cell.textContent = 'No historical data available.';
        }
    }

    function fetchUpdatedHistory() {
        fetch('/api/v1/user/analyse-history', {
            method: 'GET',
            headers: { 'Content-Type': 'application/json' },
            credentials: 'include'
        })
            .then(response => {
                if (!response.ok) {
                    if (response.status === 401) {
                        showToast('error', 'Authentication failed. Please log in again.');
                        setTimeout(() => window.location.href = '/static/index.html', 1500);
                    }
                    throw new Error('Failed to fetch history');
                }
                return response.json();
            })
            .then(data => {
                if (data && data.history) {
                    populateHistoryTable(data.history);
                } else {
                    populateHistoryTable([]);
                }
            })
            .catch(error => {
                console.error('Error fetching history:', error);
                historyTableBody.innerHTML = `<tr><td colspan="6" class="p-4 text-center">Error loading history.</td></tr>`;
            });
    }

    fetchUpdatedHistory();

    // --- Image Upload Logic ---
    uploadArea.addEventListener('click', () => imageUpload.click());

    imageUpload.addEventListener('change', () => {
        uploadedFile = imageUpload.files[0];
        if (uploadedFile) {
            fileNameDisplay.textContent = uploadedFile.name;
            classifyButton.disabled = false;
        } else {
            fileNameDisplay.textContent = 'Click to browse or drag and drop';
            classifyButton.disabled = true;
        }
    });

    uploadArea.addEventListener('dragover', e => {
        e.preventDefault();
        uploadArea.classList.add('dragover');
    });

    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('dragover');
    });

    uploadArea.addEventListener('drop', e => {
        e.preventDefault();
        uploadArea.classList.remove('dragover');
        uploadedFile = e.dataTransfer.files[0];
        if (uploadedFile) {
            fileNameDisplay.textContent = uploadedFile.name;
            classifyButton.disabled = false;
            imageUpload.files = e.dataTransfer.files;
        } else {
            fileNameDisplay.textContent = 'Click to browse or drag and drop';
            classifyButton.disabled = true;
        }
    });

    classifyButton.addEventListener('click', async () => {
        if (!uploadedFile) {
            showToast('warning', 'Please upload an image first.');
            return;
        }
        const formData = new FormData();
        formData.append('file', uploadedFile);
        classifyButton.disabled = true;
        progressContainer.classList.remove('hidden');
        progressBar.style.width = '30%';
        try {
            const response = await fetch("/api/v1/analysis/classify", {
                method: 'POST',
                body: formData,
                credentials: 'include'
            });
            progressBar.style.width = '70%';
            if (!response.ok) {
                if (response.status === 401) {
                    showToast('error', 'Authentication failed. Please log in again.');
                    setTimeout(() => window.location.href = '/static/index.html', 1500);
                } else {
                    const errorData = await response.json();
                    showToast('error', `Classification failed: ${errorData.detail || response.statusText}`);
                }
                return;
            }
            const result = await response.json();
            displayClassificationResult(result);
            showToast('success', 'Image classified successfully!');
            fetchUpdatedHistory();
        } catch (error) {
            console.error('Error during classification:', error);
            showToast('error', 'An unexpected error occurred during classification.');
        } finally {
            classifyButton.disabled = false;
            progressContainer.classList.add('hidden');
            progressBar.style.width = '0%';
        }
    });

    // --- Tab Switching ---
    document.querySelectorAll('.tab-trigger').forEach(button => {
        button.addEventListener('click', () => {
            const tab = button.getAttribute('data-tab');
            document.querySelectorAll('.tab-trigger').forEach(btn => {
                btn.setAttribute('aria-selected', btn.getAttribute('data-tab') === tab);
            });
            document.querySelectorAll('.tab-content').forEach(content => {
                const isActive = content.getAttribute('data-tab') === tab;
                content.setAttribute('data-active', isActive);
                content.style.display = isActive ? 'block' : 'none';
            });
        });
    });

    // --- Export Functions ---
    function exportToPDF() {
        html2canvas(document.getElementById('chartSection')).then(canvas => {
            const imgData = canvas.toDataURL('image/png');
            const { jsPDF } = window.jspdf;
            const pdf = new jsPDF();
            pdf.addImage(imgData, 'PNG', 10, 10, 180, 100);
            pdf.save("solar_report.pdf");
            showToast('success', 'Exported as PDF');
        });
    }

    function exportToImage() {
        html2canvas(document.getElementById('chartSection')).then(canvas => {
            canvas.toBlob(blob => saveAs(blob, "solar_chart.png"));
            showToast('success', 'Exported as Image');
        });
    }

    function exportToExcel(data) {
        const exportData = [{
            Classification: data.predicted_class,
            Confidence: (data.confidence * 100).toFixed(2) + '%',
            "Time Elapsed (ms)": data.time_elapsed,
            ...Object.fromEntries(
                data.classificationData.class_names.map((name, i) => [
                    name,
                    (data.classificationData.class_probabilities[i] * 100).toFixed(2) + '%'
                ])
            )
        }];
        const ws = XLSX.utils.json_to_sheet(exportData);
        const wb = XLSX.utils.book_new();
        XLSX.utils.book_append_sheet(wb, ws, "Classification");
        XLSX.writeFile(wb, "solar_classification_report.xlsx");
        showToast('success', 'Exported as Excel');
    }

    function exportToDocx(data) {
        if (!window.docx) {
            showToast("error", "DOCX export failed: docx library not loaded");
            return;
        }
        const { Document, Packer, Paragraph, TextRun, HeadingLevel } = window.docx;
        const doc = new Document({
            sections: [{
                properties: {},
                children: [
                    new Paragraph({
                        text: "Solar AI Classification Report",
                        heading: HeadingLevel.HEADING_1
                    }),
                    new Paragraph(`Classification: ${data.predicted_class || "N/A"}`),
                    new Paragraph(`Confidence: ${(data.confidence * 100).toFixed(2)}%`),
                    new Paragraph(`Time Elapsed: ${data.time_elapsed} ms`),
                    new Paragraph({
                        text: "Class Probabilities:",
                        spacing: { after: 100 }
                    }),
                    ...data.classificationData.class_names.map((name, i) =>
                        new Paragraph({
                            children: [
                                new TextRun({
                                    text: `• ${name}: ${(data.classificationData.class_probabilities[i] * 100).toFixed(2)}%`,
                                    font: "Calibri"
                                })
                            ]
                        })
                    )
                ]
            }]
        });
        Packer.toBlob(doc)
            .then(blob => {
                const url = window.URL.createObjectURL(blob);
                const link = document.createElement("a");
                link.href = url;
                link.download = "Solar_Panel_Classification_Report.docx";
                document.body.appendChild(link);
                link.click();
                document.body.removeChild(link);
                showToast("success", "DOCX exported successfully");
            })
            .catch(err => {
                console.error(err);
                showToast("error", "Failed to generate DOCX file");
            });
    }

    // --- Export Button Logic ---
    if (exportButton && exportDropdown) {
        exportButton.addEventListener('click', () => {
            exportDropdown.classList.toggle('show');
        });
        document.querySelectorAll('.dropdown-item').forEach(item => {
            item.addEventListener('click', () => {
                const exportType = item.textContent.trim();
                if (!latestClassification) {
                    showToast('error', 'No classification data to export');
                    exportDropdown.classList.remove('show');
                    return;
                }
                if (exportType === "Export as PDF") {
                    exportToPDF();
                } else if (exportType === "Export as Image") {
                    exportToImage();
                } else if (exportType === "Export as Excel") {
                    exportToExcel(latestClassification);
                } else if (exportType === "Export as DOCX") {
                    exportToDocx(latestClassification);
                }
                exportDropdown.classList.remove('show');
            });
        });
        window.addEventListener('click', e => {
            if (!exportButton.contains(e.target)) {
                exportDropdown.classList.remove('show');
            }
        });
    }


    // const socket = io('http://127.0.0.1:8003', { path: '/socket.io' });
    // socket.on('connect', () => console.log('Connected'));
    // socket.on('message', (data) => console.log(data));

    // socket.on("connect", () => {
    //     console.log("Connected to Socket.IO server");
    // });
    // socket.on("classification_result", (data) => {
    //     showToast('success', `New Classification Result: ${data.result}`);
    // });
    // socket.on("connect_error", (error) => {
    //     console.error("Socket.IO connection error:", error);
    //     showToast('error', 'Failed to connect to real-time updates');
    // });

    // --- Logout ---
    const logoutBtn = document.getElementById("logoutBtn");
    if (logoutBtn) {
        logoutBtn.addEventListener("click", () => {
            fetch("/api/v1/auth/logout", { credentials: "include" })
                .then(() => window.location.href = "/index.html");
        });
    }

    // Add this to your main JS file
    const checkResponse = (response) => {
        if (response.status === 401 || response.redirected) {
            window.location.href = "/"; // Force redirect if session is dead
        }
        return response;
    };

    checkResponse(fetch).catch(error => {
        console.error('Error checking session:', error);
    });
    
    // --- Email Form ---
    const emailForm = document.getElementById("emailForm");
    if (emailForm) {
        emailForm.addEventListener("submit", e => {
            e.preventDefault();
            const form = new FormData(e.target);
            fetch("/api/v1/analysis/send-result", {
                method: "POST",
                body: form,
                credentials: "include"
            })
                .then(res => res.json())
                .then(data => showToast('success', data.message || 'Email sent successfully'))
                .catch(error => showToast('error', 'Failed to send email: ' + error.message));
        });
    }

    // --- Cleanup ---
    window.addEventListener('beforeunload', stopWebcam);
});