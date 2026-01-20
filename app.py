"""
Main Flask application for document processing
"""
import os
import logging
from flask import Flask, request, jsonify, send_file
from werkzeug.utils import secure_filename
from config import Config
from file_extractor import FileExtractor
from llm_service import LLMService
from template_processor import TemplateProcessor

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = Config.MAX_CONTENT_LENGTH
app.config['UPLOAD_FOLDER'] = Config.UPLOAD_FOLDER
app.config['OUTPUT_FOLDER'] = Config.OUTPUT_FOLDER

# Create necessary directories
os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
os.makedirs(Config.OUTPUT_FOLDER, exist_ok=True)

# Initialize services (lazy initialization)
llm_service = None

def get_llm_service():
    """Get or create LLM service instance"""
    global llm_service
    if llm_service is None:
        llm_service = LLMService()
    return llm_service

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({"status": "healthy"}), 200

@app.route('/process', methods=['POST'])
def process_document():
    """
    Main endpoint to process documents
    
    Expected form data:
    - file: The Excel or Word file to extract from
    - template: The Word template file to fill
    """
    try:
        # Check if files are present
        if 'file' not in request.files:
            return jsonify({"error": "No file provided"}), 400
        
        if 'template' not in request.files:
            return jsonify({"error": "No template provided"}), 400
        
        file = request.files['file']
        template = request.files['template']
        
        if file.filename == '' or template.filename == '':
            return jsonify({"error": "Empty filename"}), 400
        
        if not allowed_file(file.filename):
            return jsonify({"error": "Invalid file type. Allowed: xlsx, xls, docx, doc"}), 400
        
        if not template.filename.endswith(('.docx', '.doc')):
            return jsonify({"error": "Template must be a Word document"}), 400
        
        # Save uploaded files
        file_filename = secure_filename(file.filename)
        template_filename = secure_filename(template.filename)
        
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], file_filename)
        template_path = os.path.join(app.config['UPLOAD_FOLDER'], template_filename)
        
        file.save(file_path)
        template.save(template_path)
        
        logger.info(f"Processing file: {file_filename} with template: {template_filename}")
        
        # Step 1: Extract text from uploaded file
        logger.info("Step 1: Extracting text from file...")
        extracted_text = FileExtractor.extract(file_path)
        logger.info(f"Extracted {len(extracted_text)} characters")
        
        # Step 2: Identify template fields
        logger.info("Step 2: Identifying template fields...")
        template_fields = TemplateProcessor.extract_template_fields(template_path)
        logger.info(f"Found template fields: {template_fields}")
        
        # Step 3: Use LLM to extract structured data
        logger.info("Step 3: Extracting structured data using LLM...")
        llm = get_llm_service()
        structured_data = llm.extract_structured_data(
            extracted_text, 
            template_fields if template_fields else None
        )
        logger.info(f"Extracted data: {structured_data}")
        
        # Step 4: Fill template
        logger.info("Step 4: Filling template...")
        output_filename = f"filled_{template_filename}"
        output_path = os.path.join(app.config['OUTPUT_FOLDER'], output_filename)
        
        TemplateProcessor.fill_template(template_path, structured_data, output_path)
        
        # Step 5: Return filled template
        logger.info(f"Step 5: Template filled successfully: {output_path}")
        
        return send_file(
            output_path,
            as_attachment=True,
            download_name=output_filename,
            mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        )
        
    except Exception as e:
        logger.error(f"Error processing document: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/extract-fields', methods=['POST'])
def extract_fields():
    """
    Endpoint to extract fields from template without processing
    """
    try:
        if 'template' not in request.files:
            return jsonify({"error": "No template provided"}), 400
        
        template = request.files['template']
        if template.filename == '':
            return jsonify({"error": "Empty filename"}), 400
        
        template_filename = secure_filename(template.filename)
        template_path = os.path.join(app.config['UPLOAD_FOLDER'], template_filename)
        template.save(template_path)
        
        fields = TemplateProcessor.extract_template_fields(template_path)
        
        return jsonify({
            "fields": fields,
            "count": len(fields)
        }), 200
        
    except Exception as e:
        logger.error(f"Error extracting fields: {str(e)}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)

