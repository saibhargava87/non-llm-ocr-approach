#!/usr/bin/env python3
"""
OCR Backend API for Screen Recorder Extension
Extracts text from video files using OpenCV and Tesseract OCR
"""

import cv2
import pytesseract
from pytesseract import Output
import os
import tempfile
import json
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import logging
from werkzeug.utils import secure_filename
import uuid
from datetime import datetime
from text_parser import OCRTextParser

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)  # Enable CORS for Chrome extension

# Initialize text parser
text_parser = OCRTextParser()

# Configuration
UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'outputs'
ALLOWED_EXTENSIONS = {'mp4', 'webm', 'avi', 'mov', 'mkv'}

# Create directories if they don't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# Configure Tesseract path (uncomment and modify if needed)
# pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def extract_text_from_video(video_path, frame_interval=30, output_file=None):
    """
    Extracts on-screen text from a video using OCR.
    
    Args:
        video_path (str): Path to the video file
        frame_interval (int): Extract text from every Nth frame (default=30)
        output_file (str): Optional output file path
    
    Returns:
        dict: Results containing extracted text and metadata
    """
    try:
        # Load video
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise Exception("Could not open video file")
        
        # Get video properties
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = total_frames / fps if fps > 0 else 0
        
        frame_count = 0
        extracted_text = []
        processed_frames = 0
        
        logger.info(f"Processing video: {total_frames} frames, {fps:.2f} FPS, {duration:.2f}s duration")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Process every Nth frame
            if frame_count % frame_interval == 0:
                try:
                    # Convert frame to grayscale
                    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                    
                    # Apply image preprocessing for better OCR
                    # Resize if too small
                    height, width = gray.shape
                    if width < 800:
                        scale = 800 / width
                        new_width = int(width * scale)
                        new_height = int(height * scale)
                        gray = cv2.resize(gray, (new_width, new_height), interpolation=cv2.INTER_CUBIC)
                    
                    # Apply threshold to get better contrast
                    gray = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
                    
                    # OCR with confidence scores
                    data = pytesseract.image_to_data(gray, output_type=Output.DICT, lang='eng')
                    
                    # Extract text with confidence filtering
                    confidences = data['conf']
                    texts = data['text']
                    
                    frame_text = []
                    for i, conf in enumerate(confidences):
                        if int(conf) > 30 and texts[i].strip():  # Confidence threshold
                            frame_text.append(texts[i].strip())
                    
                    if frame_text:
                        frame_text_str = ' '.join(frame_text)
                        extracted_text.append({
                            'frame': frame_count,
                            'timestamp': frame_count / fps if fps > 0 else 0,
                            'text': frame_text_str
                        })
                    
                    processed_frames += 1
                    
                except Exception as e:
                    logger.warning(f"Error processing frame {frame_count}: {str(e)}")
            
            frame_count += 1
        
        cap.release()
        
        # Combine all text
        all_text = ' '.join([item['text'] for item in extracted_text])
        
        # Remove duplicates and clean up
        words = all_text.split()
        unique_words = []
        seen = set()
        for word in words:
            if word.lower() not in seen and len(word) > 2:  # Filter short words
                unique_words.append(word)
                seen.add(word.lower())
        
        final_text = ' '.join(unique_words)
        
        # Save to file if requested
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(final_text)
        
        return {
            'success': True,
            'text': final_text,
            'metadata': {
                'total_frames': total_frames,
                'processed_frames': processed_frames,
                'frame_interval': frame_interval,
                'duration': duration,
                'fps': fps,
                'text_entries': len(extracted_text),
                'word_count': len(final_text.split())
            },
            'detailed_results': extracted_text
        }
        
    except Exception as e:
        logger.error(f"Error extracting text from video: {str(e)}")
        return {
            'success': False,
            'error': str(e),
            'text': '',
            'metadata': {}
        }

@app.route('/', methods=['GET'])
def root():
    """Root endpoint with API information"""
    # Check if request wants HTML (browser) or JSON (API)
    if request.headers.get('Accept', '').find('text/html') != -1:
        # Return HTML page for browser access
        html_content = """
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Screen Recorder OCR Backend</title>
            <style>
                body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 40px; background: #f5f5f5; }
                .container { max-width: 800px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
                h1 { color: #333; margin-bottom: 10px; }
                .status { color: #28a745; font-weight: bold; }
                .endpoint { background: #f8f9fa; padding: 10px; margin: 10px 0; border-radius: 5px; border-left: 4px solid #007bff; }
                .method { color: #007bff; font-weight: bold; }
                .usage { background: #e3f2fd; padding: 15px; border-radius: 5px; margin: 20px 0; }
                .timestamp { color: #666; font-size: 0.9em; }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>🎬 Screen Recorder OCR Backend</h1>
                <p class="status">✅ Status: Running</p>
                <p class="timestamp">🕒 Started: """ + datetime.now().strftime('%Y-%m-%d %H:%M:%S') + """</p>
                
                <div class="usage">
                    <h3>📖 How to Use</h3>
                    <p>This is an API server for the <strong>Screen Recorder Chrome Extension</strong>.</p>
                    <p>To use the OCR functionality:</p>
                    <ol>
                        <li>Load the Chrome extension in developer mode</li>
                        <li>Click the extension icon</li>
                        <li>Use the "Upload Video for OCR" feature</li>
                    </ol>
                </div>
                
                <h3>🔗 Available API Endpoints</h3>
                <div class="endpoint">
                    <span class="method">GET</span> <code>/health</code> - Health check
                </div>
                <div class="endpoint">
                    <span class="method">POST</span> <code>/extract-text</code> - Extract text from video
                </div>
                <div class="endpoint">
                    <span class="method">GET</span> <code>/download/&lt;filename&gt;</code> - Download extracted text
                </div>
                <div class="endpoint">
                    <span class="method">GET</span> <code>/status/&lt;file_id&gt;</code> - Check processing status
                </div>
                
                <p style="margin-top: 30px; color: #666;">
                    <strong>Note:</strong> This server is designed to work with the Chrome extension. 
                    Direct API usage requires proper authentication and file handling.
                </p>
            </div>
        </body>
        </html>
        """
        return html_content
    else:
        # Return JSON for API access
        return jsonify({
            'service': 'Screen Recorder OCR Backend',
            'status': 'running',
            'version': '1.0.0',
            'endpoints': {
                'health': 'GET /health',
                'extract_text': 'POST /extract-text',
                'download': 'GET /download/<filename>',
                'status': 'GET /status/<file_id>'
            },
            'usage': 'This is an API server for the Screen Recorder Chrome extension. Use the Chrome extension to interact with this API.',
            'timestamp': datetime.now().isoformat()
        })

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'OCR Backend',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/extract-text', methods=['POST'])
def extract_text():
    """
    Extract text from uploaded video file
    """
    try:
        # Check if file is present
        if 'video' not in request.files:
            return jsonify({
                'success': False,
                'error': 'No video file provided'
            }), 400
        
        file = request.files['video']
        if file.filename == '':
            return jsonify({
                'success': False,
                'error': 'No file selected'
            }), 400
        
        if not allowed_file(file.filename):
            return jsonify({
                'success': False,
                'error': f'File type not allowed. Allowed types: {", ".join(ALLOWED_EXTENSIONS)}'
            }), 400
        
        # Get parameters
        frame_interval = int(request.form.get('frame_interval', 30))
        include_timestamps = request.form.get('include_timestamps', 'false').lower() == 'true'
        structured_output = request.form.get('structured_output', 'true').lower() == 'true'
        
        # Generate unique filename
        file_id = str(uuid.uuid4())
        filename = secure_filename(file.filename)
        file_extension = filename.rsplit('.', 1)[1].lower()
        upload_filename = f"{file_id}.{file_extension}"
        upload_path = os.path.join(UPLOAD_FOLDER, upload_filename)
        
        # Save uploaded file
        file.save(upload_path)
        logger.info(f"File uploaded: {upload_filename}")
        
        # Generate output filename
        output_filename = f"{file_id}_extracted_text.txt"
        output_path = os.path.join(OUTPUT_FOLDER, output_filename)
        
        # Extract text
        result = extract_text_from_video(
            upload_path, 
            frame_interval=frame_interval,
            output_file=output_path
        )
        
        # Clean up uploaded file
        try:
            os.remove(upload_path)
        except:
            pass
        
        if result['success']:
            # Add download URL
            result['download_url'] = f'/download/{output_filename}'
            result['file_id'] = file_id
            
            # Add structured parsing if requested
            if structured_output and result['text']:
                try:
                    # Get video FPS for better timestamp calculation
                    cap = cv2.VideoCapture(upload_path) if os.path.exists(upload_path) else None
                    fps = 30.0  # Default FPS
                    if cap and cap.isOpened():
                        fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
                        cap.release()
                    
                    # Parse text into structured events
                    structured_events = text_parser.parse_text(
                        result['text'], 
                        frame_interval=frame_interval,
                        fps=fps
                    )
                    
                    # Generate summary
                    summary = text_parser.generate_summary(structured_events)
                    
                    result['structured_data'] = {
                        'events': structured_events,
                        'summary': summary,
                        'parsing_metadata': {
                            'frame_interval': frame_interval,
                            'fps': fps,
                            'total_events': len(structured_events)
                        }
                    }
                    
                    # Save structured data as JSON
                    json_filename = f"{file_id}_structured_data.json"
                    json_path = os.path.join(OUTPUT_FOLDER, json_filename)
                    with open(json_path, 'w', encoding='utf-8') as f:
                        json.dump(result['structured_data'], f, indent=2, ensure_ascii=False)
                    
                    result['structured_download_url'] = f'/download/{json_filename}'
                    
                    # Generate workflow from extracted text
                    try:
                        from workflow_parser import parse_text_to_workflow, workflow_to_text
                        workflow = parse_text_to_workflow(result['text'])
                        workflow_summary = workflow_to_text(workflow)
                        
                        # Save workflow JSON
                        workflow_filename = f"{file_id}_workflow.json"
                        workflow_path = os.path.join(OUTPUT_FOLDER, workflow_filename)
                        with open(workflow_path, 'w', encoding='utf-8') as f:
                            json.dump(workflow, f, indent=2, ensure_ascii=False)
                        
                        # Save workflow summary
                        workflow_summary_filename = f"{file_id}_workflow_summary.txt"
                        workflow_summary_path = os.path.join(OUTPUT_FOLDER, workflow_summary_filename)
                        with open(workflow_summary_path, 'w', encoding='utf-8') as f:
                            f.write(workflow_summary)
                        
                        result['workflow_download_url'] = f'/download/{workflow_filename}'
                        result['workflow_summary_download_url'] = f'/download/{workflow_summary_filename}'
                        result['workflow_summary'] = workflow_summary
                        logger.info(f"Workflow generated: {workflow_filename}")
                    except Exception as e:
                        logger.error(f"Error generating workflow: {str(e)}")
                        result['workflow_error'] = str(e)
                    
                except Exception as e:
                    logger.error(f"Error in structured parsing: {str(e)}")
                    result['structured_parsing_error'] = str(e)
            
            logger.info(f"Text extraction completed: {result['metadata']['word_count']} words extracted")
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error in extract_text endpoint: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/download/<filename>', methods=['GET'])
def download_file(filename):
    """Download extracted text file"""
    try:
        file_path = os.path.join(OUTPUT_FOLDER, filename)
        if os.path.exists(file_path):
            return send_file(file_path, as_attachment=True, download_name='extracted_text.txt')
        else:
            return jsonify({'error': 'File not found'}), 404
    except Exception as e:
        logger.error(f"Error downloading file: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/status/<file_id>', methods=['GET'])
def get_status(file_id):
    """Get processing status for a file"""
    # This could be enhanced with a proper job queue system
    return jsonify({
        'file_id': file_id,
        'status': 'completed'  # Simplified for now
    })

if __name__ == '__main__':
    print("Starting OCR Backend API...")
    print("Make sure Tesseract OCR is installed on your system")
    print("API will be available at: http://localhost:5001")
    app.run(debug=True, host='0.0.0.0', port=5001)
