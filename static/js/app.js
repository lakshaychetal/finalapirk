// File upload handling
const fileInput = document.getElementById('fileInput');
const uploadBtn = document.getElementById('uploadBtn');
const fileList = document.getElementById('fileList');
const previewSection = document.getElementById('previewSection');
const imagePreview = document.getElementById('imagePreview');
const statusMessage = document.getElementById('statusMessage');

let selectedFiles = [];

fileInput.addEventListener('change', handleFileSelect);
uploadBtn.addEventListener('click', uploadFiles);

// Drag and drop
const uploadCard = document.querySelector('.upload-card');

uploadCard.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadCard.style.background = '#f0f8ff';
});

uploadCard.addEventListener('dragleave', () => {
    uploadCard.style.background = 'white';
});

uploadCard.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadCard.style.background = 'white';
    
    const files = Array.from(e.dataTransfer.files).filter(file => 
        file.type.startsWith('image/')
    );
    
    if (files.length > 0) {
        fileInput.files = createFileList(files);
        handleFileSelect({ target: fileInput });
    }
});

function createFileList(files) {
    const dataTransfer = new DataTransfer();
    files.forEach(file => dataTransfer.items.add(file));
    return dataTransfer.files;
}

function handleFileSelect(e) {
    selectedFiles = Array.from(e.target.files);
    
    if (selectedFiles.length === 0) {
        uploadBtn.style.display = 'none';
        fileList.innerHTML = '';
        previewSection.style.display = 'none';
        return;
    }
    
    displayFileList();
    displayPreview();
    uploadBtn.style.display = 'block';
}

function displayFileList() {
    fileList.innerHTML = `
        <div style="padding: 1.2rem; background: linear-gradient(135deg, #d1fae5 0%, #a7f3d0 100%); border-radius: 12px; margin-bottom: 1.5rem; border: 2px solid #10b981; box-shadow: 0 4px 12px rgba(16, 185, 129, 0.2);">
            <strong style="color: #065f46; font-size: 1.1rem;">✅ ${selectedFiles.length} images selected and ready!</strong>
        </div>
    `;
    
    selectedFiles.forEach((file, index) => {
        const fileItem = document.createElement('div');
        fileItem.className = 'file-item';
        fileItem.style.animationDelay = `${index * 0.05}s`;
        fileItem.innerHTML = `
            <span>� ${file.name} <span style="color: #6b7280; font-size: 0.9rem;">(${formatFileSize(file.size)})</span></span>
            <button onclick="removeFile(${index})">✕ Remove</button>
        `;
        fileList.appendChild(fileItem);
    });
}

function displayPreview() {
    imagePreview.innerHTML = '';
    previewSection.style.display = 'block';
    
    const maxPreview = 12; // Limit preview images
    selectedFiles.slice(0, maxPreview).forEach(file => {
        const reader = new FileReader();
        reader.onload = (e) => {
            const img = document.createElement('img');
            img.src = e.target.result;
            img.className = 'preview-image';
            imagePreview.appendChild(img);
        };
        reader.readAsDataURL(file);
    });
    
    if (selectedFiles.length > maxPreview) {
        const more = document.createElement('div');
        more.style.cssText = 'grid-column: 1 / -1; text-align: center; padding: 1rem; color: #666;';
        more.textContent = `+${selectedFiles.length - maxPreview} more images`;
        imagePreview.appendChild(more);
    }
}

function removeFile(index) {
    selectedFiles.splice(index, 1);
    
    // Update file input
    const dataTransfer = new DataTransfer();
    selectedFiles.forEach(file => dataTransfer.items.add(file));
    fileInput.files = dataTransfer.files;
    
    if (selectedFiles.length === 0) {
        uploadBtn.style.display = 'none';
        fileList.innerHTML = '';
        previewSection.style.display = 'none';
    } else {
        displayFileList();
        displayPreview();
    }
}

function formatFileSize(bytes) {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
}

async function uploadFiles() {
    if (selectedFiles.length === 0) {
        showStatus('⚠️ Please select at least one image', 'error');
        return;
    }
    
    // Disable upload button with loading animation
    uploadBtn.disabled = true;
    uploadBtn.innerHTML = '⏳ Uploading... <span style="display: inline-block; animation: spin 1s linear infinite;">⚙️</span>';
    
    const formData = new FormData();
    selectedFiles.forEach(file => {
        formData.append('files[]', file);
    });
    
    try {
        showStatus('📤 Uploading your images to the server...', 'info');
        
        const response = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (data.success) {
            showStatus(`✅ Upload successful! ${data.file_count} images uploaded and queued for processing`, 'success');
            
            // Add celebration effect
            createConfetti();
            
            // Redirect to status page
            setTimeout(() => {
                window.location.href = `/status/${data.job_id}`;
            }, 1500);
        } else {
            showStatus('❌ ' + (data.error || 'Upload failed'), 'error');
            uploadBtn.disabled = false;
            uploadBtn.innerHTML = '🚀 Generate 3D Model';
        }
    } catch (error) {
        console.error('Upload error:', error);
        showStatus('❌ Upload failed. Please check your connection and try again.', 'error');
        uploadBtn.disabled = false;
        uploadBtn.innerHTML = '🚀 Generate 3D Model';
    }
}

// Simple confetti effect
function createConfetti() {
    const colors = ['#6366f1', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6'];
    for (let i = 0; i < 50; i++) {
        const confetti = document.createElement('div');
        confetti.style.cssText = `
            position: fixed;
            width: 10px;
            height: 10px;
            background: ${colors[Math.floor(Math.random() * colors.length)]};
            top: ${Math.random() * 100}%;
            left: ${Math.random() * 100}%;
            opacity: 0;
            border-radius: 50%;
            animation: confettiFall 1s ease-out forwards;
            animation-delay: ${Math.random() * 0.5}s;
            z-index: 9999;
        `;
        document.body.appendChild(confetti);
        setTimeout(() => confetti.remove(), 1500);
    }
}

// Add confetti animation to CSS via style tag
const style = document.createElement('style');
style.textContent = `
    @keyframes confettiFall {
        0% { opacity: 1; transform: translateY(-50px) rotate(0deg); }
        100% { opacity: 0; transform: translateY(100vh) rotate(720deg); }
    }
    @keyframes spin {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
    }
`;
document.head.appendChild(style);

function showStatus(message, type) {
    statusMessage.innerHTML = `
        <div style="display: flex; align-items: center; gap: 1rem; justify-content: center;">
            ${type === 'success' ? '<span style="font-size: 2rem;">✅</span>' : 
              type === 'error' ? '<span style="font-size: 2rem;">❌</span>' : 
              '<span style="font-size: 2rem;">ℹ️</span>'}
            <span>${message}</span>
        </div>
    `;
    statusMessage.className = `status-message ${type}`;
    statusMessage.style.display = 'block';
    
    if (type === 'success' || type === 'info') {
        setTimeout(() => {
            statusMessage.style.opacity = '0';
            setTimeout(() => {
                statusMessage.style.display = 'none';
                statusMessage.style.opacity = '1';
            }, 300);
        }, 5000);
    }
}
