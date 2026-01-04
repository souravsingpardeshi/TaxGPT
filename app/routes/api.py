from flask import Blueprint, jsonify, request

api_bp = Blueprint('api', __name__)

@api_bp.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'ok', 'message': 'TaxGPT API is running'})

import os
import json
from werkzeug.utils import secure_filename
from app.services.ocr_engine import OCREngine
from app.services.llm_engine import LLMEngine
from app.services.tax_engine import TaxEngine

UPLOAD_FOLDER = 'documents'
ALLOWED_EXTENSIONS = {'pdf'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@api_bp.route('/upload', methods=['POST'])
def upload_document():
    # Handle multiple files
    uploaded_files = request.files.getlist('files')
    if not uploaded_files or uploaded_files[0].filename == '':
        return jsonify({'error': 'No files received'}), 400
    
    combined_text = ""
    saved_filenames = []

    # Process each file
    for file in uploaded_files:
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            os.makedirs(UPLOAD_FOLDER, exist_ok=True)
            file.save(filepath)
            saved_filenames.append(filename)
            
            # OCR
            text = OCREngine.extract_text(filepath)
            if "Error" not in text:
                combined_text += f"\n--- Document: {filename} ---\n{text}"
    
    if not combined_text:
         return jsonify({'error': 'OCR Failed or no valid PDFs'}), 500

    # 2. Pipeline: LLM Extraction (on combined text)
    llm = LLMEngine()
    extracted_data = llm.analyze_document_data(combined_text)
    
    if "error" in extracted_data:
        return jsonify(extracted_data), 500

    # 3. Pipeline: Tax Calculation
    gross_salary = extracted_data.get('gross_salary', 0)
    
    deductions = {
        '80C': extracted_data.get('deductions_80c', 0),
        '80D': extracted_data.get('deductions_80d', 0),
        '80TTA': extracted_data.get('deductions_80tta', 0),
        'professional_tax': extracted_data.get('professional_tax', 0)
    }
    
    new_regime = TaxEngine.calculate_tax(gross_salary, regime='new', deductions=deductions)
    old_regime = TaxEngine.calculate_tax(gross_salary, regime='old', deductions=deductions)
    
    recommendation = "New Regime" if new_regime['total_tax'] <= old_regime['total_tax'] else "Old Regime"
    savings = abs(new_regime['total_tax'] - old_regime['total_tax'])
    
    # 4. Suggestions
    suggestions = TaxEngine.get_suggestions(
        gross_salary, 
        deductions, 
        {'recommendation': recommendation}
    )

    return jsonify({
        'status': 'success',
        'files_processed': saved_filenames,
        'extracted': extracted_data,
        'analysis': {
            'new_regime': new_regime,
            'old_regime': old_regime,
            'recommendation': recommendation,
            'savings': savings
        },
        'suggestions': suggestions
    })
