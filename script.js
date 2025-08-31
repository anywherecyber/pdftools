document.addEventListener('DOMContentLoaded', function() {
    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('fileInput');
    const selectedFiles = document.getElementById('selectedFiles');
    const processBtn = document.getElementById('processBtn');
    const progressArea = document.getElementById('progressArea');
    const resultArea = document.getElementById('resultArea');
    const errorArea = document.getElementById('errorArea');
    const errorMessage = document.getElementById('errorMessage');
    const downloadLink = document.getElementById('downloadLink');
    
    let files = [];
    
    // Handle drag and drop
    uploadArea.addEventListener('dragover', function(e) {
        e.preventDefault();
        uploadArea.classList.add('dragover');
    });
    
    uploadArea.addEventListener('dragleave', function() {
        uploadArea.classList.remove('dragover');
    });
    
    uploadArea.addEventListener('drop', function(e) {
        e.preventDefault();
        uploadArea.classList.remove('dragover');
        handleFiles(e.dataTransfer.files);
    });
    
    // Handle file input change
    fileInput.addEventListener('change', function() {
        handleFiles(this.files);
    });
    
    // Process button click
    processBtn.addEventListener('click', processFiles);
    
    function handleFiles(fileList) {
        for (let i = 0; i <fileList.length; i++) {
            const file = fileList[i];
            
            // Check if file is already in the list
            if (!files.some(f => f.name === file.name && f.size === file.size)) {
                files.push(file);
            }
        }
        
        updateFileList();
    }
    
    function updateFileList() {
        selectedFiles.innerHTML = '';
        
        if (files.length === 0) {
            processBtn.disabled = true;
            return;
        }
        
        processBtn.disabled = false;
        
        files.forEach((file, index) => {
            const li = document.createElement('li');
            
            const fileInfo = document.createElement('span');
            fileInfo.textContent = `${file.name} (${formatFileSize(file.size)})`;
            
            const removeBtn = document.createElement('button');
            removeBtn.textContent = '×';
            removeBtn.classList.add('remove-file');
            removeBtn.addEventListener('click', () => {
                files.splice(index, 1);
                updateFileList();
            });
            
            li.appendChild(fileInfo);
            li.appendChild(removeBtn);
            selectedFiles.appendChild(li);
        });
    }
    
    function formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }
    
    function processFiles() {
        // Reset UI
        errorArea.classList.add('hidden');
        resultArea.classList.add('hidden');
        progressArea.classList.remove('hidden');
        
        const progressFill = document.querySelector('.progress-fill');
        progressFill.style.width = '30%';
        
        // Create FormData
        const formData = new FormData();
        files.forEach(file => {
            formData.append('files', file);
        });
        
        // Send request
        fetch('/process', {
            method: 'POST',
            body: formData
        })
        .then(response => {
            progressFill.style.width = '70%';
            
            if (!response.ok) {
                return response.json().then(err => { throw err; });
            }
            return response.json();
        })
        .then(data => {
            progressFill.style.width = '100%';
            
            setTimeout(() => {
                progressArea.classList.add('hidden');
                resultArea.classList.remove('hidden');
                downloadLink.href = data.download_url;
            }, 500);
        })
        .catch(error => {
            progressArea.classList.add('hidden');
            errorArea.classList.remove('hidden');
            errorMessage.textContent = error.error || 'An error occurred while processing files';
        });
    }
});