/**
 * Shipping Label Merger - Frontend Logic
 *
 * Handles file selection (input + drag-and-drop), validation,
 * thumbnail previews, and merge API calls.
 */

// State
let selectedFiles = [];

// DOM references
const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const errorMessage = document.getElementById('errorMessage');
const previewArea = document.getElementById('previewArea');
const previewGrid = document.getElementById('previewGrid');
const fileCount = document.getElementById('fileCount');
const mergeBtn = document.getElementById('mergeBtn');

// Allowed extensions
const ALLOWED_EXTENSIONS = ['png', 'jpg', 'jpeg', 'pdf'];
const MIN_COUNT = 2;
const MAX_COUNT = 4;

// --- Event Listeners ---

// File input change
fileInput.addEventListener('change', function (e) {
    handleFileSelect(e.target.files);
});

// Click on upload area triggers file input
uploadArea.addEventListener('click', function (e) {
    if (e.target === fileInput || e.target.closest('.file-input-label')) return;
    fileInput.click();
});

// Drag and drop events
uploadArea.addEventListener('dragover', function (e) {
    e.preventDefault();
    uploadArea.classList.add('drag-over');
});

uploadArea.addEventListener('dragleave', function (e) {
    e.preventDefault();
    uploadArea.classList.remove('drag-over');
});

uploadArea.addEventListener('drop', function (e) {
    e.preventDefault();
    uploadArea.classList.remove('drag-over');
    handleFileSelect(e.dataTransfer.files);
});

// --- Core Functions ---

/**
 * Handle file selection from input or drag-and-drop.
 * Validates and updates state.
 */
function handleFileSelect(fileList) {
    const files = Array.from(fileList);
    hideError();

    // Validate files
    const validationResult = validateFiles(files);
    if (!validationResult.valid) {
        showError(validationResult.message);
        return;
    }

    selectedFiles = files;
    showPreviews(selectedFiles);
    setButtonState(selectedFiles.length >= MIN_COUNT && selectedFiles.length <= MAX_COUNT);
}

/**
 * Validate that files meet requirements:
 * - Between 2 and 4 files
 * - All are supported formats (PNG/JPG/JPEG/PDF)
 */
function validateFiles(files) {
    if (files.length < MIN_COUNT || files.length > MAX_COUNT) {
        return {
            valid: false,
            message: `Cần chọn từ 2 đến 4 file. Bạn đã chọn ${files.length} file.`
        };
    }

    for (let i = 0; i < files.length; i++) {
        const file = files[i];
        const ext = file.name.split('.').pop().toLowerCase();
        if (!ALLOWED_EXTENSIONS.includes(ext)) {
            return {
                valid: false,
                message: `File "${file.name}" không được hỗ trợ. Chỉ chấp nhận PNG, JPG, JPEG, PDF.`
            };
        }
    }

    return { valid: true, message: '' };
}

/**
 * Display thumbnail previews of selected files using FileReader.
 * For PDF files, show a PDF icon placeholder instead of image preview.
 */
function showPreviews(files) {
    previewGrid.innerHTML = '';
    fileCount.textContent = files.length;

    files.forEach(function (file, index) {
        const ext = file.name.split('.').pop().toLowerCase();
        const item = document.createElement('div');
        item.className = 'preview-item';

        if (ext === 'pdf') {
            item.innerHTML =
                '<div class="pdf-preview"><span class="pdf-icon">📄</span><span>PDF</span></div>' +
                '<span class="preview-label">' + file.name + '</span>';
            previewGrid.appendChild(item);
        } else {
            const reader = new FileReader();
            reader.onload = function (e) {
                item.innerHTML =
                    '<img src="' + e.target.result + '" alt="Nhãn ' + (index + 1) + '">' +
                    '<span class="preview-label">' + file.name + '</span>';
                previewGrid.appendChild(item);
            };
            reader.readAsDataURL(file);
        }
    });

    previewArea.classList.add('visible');
}

/**
 * Clear file selection and reset UI.
 */
function clearSelection() {
    selectedFiles = [];
    fileInput.value = '';
    previewGrid.innerHTML = '';
    fileCount.textContent = '0';
    previewArea.classList.remove('visible');
    setButtonState(false);
    hideError();
}

/**
 * Send files to /api/merge and trigger PDF download on success.
 * Uses a 15-second timeout.
 */
function mergeAndDownload() {
    if (selectedFiles.length < MIN_COUNT || selectedFiles.length > MAX_COUNT) return;

    hideError();
    setLoading(true);

    const formData = new FormData();
    selectedFiles.forEach(function (file) {
        formData.append('images', file);
    });

    const controller = new AbortController();
    const timeoutId = setTimeout(function () {
        controller.abort();
    }, 15000);

    fetch('/api/merge', {
        method: 'POST',
        body: formData,
        signal: controller.signal
    })
        .then(function (response) {
            clearTimeout(timeoutId);
            if (!response.ok) {
                return response.json().then(function (data) {
                    throw new Error(data.error || 'Lỗi không xác định từ server.');
                });
            }
            return response.blob();
        })
        .then(function (blob) {
            const today = new Date().toISOString().slice(0, 10);
            triggerDownload(blob, 'labels_' + today + '.pdf');
            setLoading(false);
        })
        .catch(function (err) {
            clearTimeout(timeoutId);
            setLoading(false);
            if (err.name === 'AbortError') {
                showError('Hết thời gian chờ (15s). Vui lòng thử lại.');
            } else {
                showError(err.message || 'Đã xảy ra lỗi kết nối. Vui lòng thử lại.');
            }
        });
}

/**
 * Create an object URL from a blob and trigger download.
 */
function triggerDownload(blob, filename) {
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
}

/**
 * Display an error message to the user.
 */
function showError(message) {
    errorMessage.textContent = message;
    errorMessage.classList.add('visible');
}

/**
 * Hide the error message.
 */
function hideError() {
    errorMessage.textContent = '';
    errorMessage.classList.remove('visible');
}

/**
 * Enable or disable the merge button based on file count.
 */
function setButtonState(enabled) {
    mergeBtn.disabled = !enabled;
}

/**
 * Toggle loading state on the merge button.
 */
function setLoading(loading) {
    if (loading) {
        mergeBtn.classList.add('loading');
        mergeBtn.disabled = true;
    } else {
        mergeBtn.classList.remove('loading');
        mergeBtn.disabled = !(selectedFiles.length >= MIN_COUNT && selectedFiles.length <= MAX_COUNT);
    }
}
