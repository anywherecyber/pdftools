import os
import uuid
from flask import Flask, render_template, request, send_file, after_this_request
from werkzeug.utils import secure_filename
from PIL import Image
from PyPDF2 import PdfMerger

app = Flask(__name__)  # Fixed: Changed _main_ to __name__
app.config['SECRET_KEY'] = os.urandom(24).hex()
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['PROCESSED_FOLDER'] = 'processed'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB limit

# Ensure directories exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['PROCESSED_FOLDER'], exist_ok=True)

ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg', 'bmp', 'tiff', 'tif', 'webp'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def convert_image_to_pdf(image_path, output_path):
    """Convert an image file to PDF format"""
    try:
        image = Image.open(image_path)
        if image.mode != 'RGB':
            image = image.convert('RGB')
        image.save(output_path, "PDF", resolution=100.0)
        return True
    except Exception as e:
        print(f"Error converting image: {str(e)}")
        return False

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/process', methods=['POST'])
def process_files():
    if 'files' not in request.files:
        return {'error': 'No files selected'}, 400
    
    files = request.files.getlist('files')
    if len(files) == 0:
        return {'error': 'No files selected'}, 400
    
    # Generate unique ID for this session
    session_id = str(uuid.uuid4())
    upload_dir = os.path.join(app.config['UPLOAD_FOLDER'], session_id)
    os.makedirs(upload_dir, exist_ok=True)
    
    # Save uploaded files
    pdf_files = []
    for file in files:
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file_path = os.path.join(upload_dir, filename)
            file.save(file_path)
            
            # Convert images to PDF if needed
            file_ext = filename.rsplit('.', 1)[1].lower()
            if file_ext != 'pdf':
                pdf_filename = f"{filename.rsplit('.', 1)[0]}.pdf"
                pdf_path = os.path.join(upload_dir, pdf_filename)
                if convert_image_to_pdf(file_path, pdf_path):
                    pdf_files.append(pdf_path)
                else:
                    return {'error': f'Failed to convert {filename} to PDF'}, 500
            else:
                pdf_files.append(file_path)
        else:
            return {'error': 'Invalid file type'}, 400
    
    # Merge PDFs
    if len(pdf_files) > 0:
        merger = PdfMerger()
        for pdf_file in pdf_files:
            merger.append(pdf_file)
        
        output_filename = f"merged_{session_id}.pdf"
        output_path = os.path.join(app.config['PROCESSED_FOLDER'], output_filename)
        merger.write(output_path)
        merger.close()
        
        # Return download URL
        return {'download_url': f'/download/{output_filename}'}, 200
    else:
        return {'error': 'No valid files to process'}, 400

@app.route('/download/<filename>')
def download_file(filename):
    file_path = os.path.join(app.config['PROCESSED_FOLDER'], filename)
    
    @after_this_request
    def remove_file(response):
        try:
            # Clean up processed file after download
            if os.path.exists(file_path):
                os.remove(file_path)
            
            # Also clean up upload directory
            session_id = filename.replace('merged_', '').replace('.pdf', '')
            upload_dir = os.path.join(app.config['UPLOAD_FOLDER'], session_id)
            if os.path.exists(upload_dir):
                for file in os.listdir(upload_dir):
                    os.remove(os.path.join(upload_dir, file))
                os.rmdir(upload_dir)
        except Exception as error:
            print(f"Error removing files: {error}")
        return response
    
    return send_file(file_path, as_attachment=True, download_name='merged_document.pdf')

if __name__ == '__main__':
    app.run(debug=True)