"""
Flask application for the Shipping Label Merger.

Serves the frontend and provides the POST /api/merge endpoint
that accepts 4 shipping label images and returns a merged A4 PDF.
"""

import datetime
from flask import Flask, request, send_from_directory, jsonify, make_response

from image_processor import validate_image, process_image, MAX_FILE_SIZE
from pdf_generator import generate_merged_pdf

app = Flask(__name__, static_folder='static', static_url_path='/static')

# Maximum total upload size: 40MB (4 files × 10MB each)
app.config['MAX_CONTENT_LENGTH'] = 40 * 1024 * 1024


@app.route('/')
def index():
    """Serve the main HTML page."""
    return send_from_directory('static', 'index.html')


@app.route('/api/merge', methods=['POST'])
def merge_labels():
    """
    Accept 4 image files, merge into A4 PDF.

    Request: multipart/form-data with field 'images' (4 files)
    Success Response: 200, application/pdf binary
    Error Responses:
        400 - Invalid request (wrong count, invalid format)
        413 - File too large (>10MB per file)
        500 - Processing error
    """
    # Check that 'images' field exists in form data
    if 'images' not in request.files:
        return jsonify({"error": "No 'images' field in request. Please upload 4 image files."}), 400

    files = request.files.getlist('images')

    # Check between 2 and 4 files are present
    if len(files) < 2 or len(files) > 4:
        return jsonify({"error": f"Cần từ 2 đến 4 file, nhưng bạn đã gửi {len(files)} file."}), 400

    # Validate each file (size and format)
    for file in files:
        is_valid, error_message = validate_image(file)
        if not is_valid:
            # Determine if it's a size issue (413) or format issue (400)
            if "too large" in error_message.lower():
                return jsonify({"error": error_message}), 413
            return jsonify({"error": error_message}), 400

    # Process images
    try:
        processed_images = []
        for file in files:
            image = process_image(file)
            processed_images.append(image)
    except Exception as e:
        return jsonify({"error": f"Failed to process images: {str(e)}"}), 500

    # Generate PDF
    try:
        pdf_bytes = generate_merged_pdf(processed_images)
    except Exception as e:
        return jsonify({"error": f"Failed to generate PDF: {str(e)}"}), 500

    # Build response with PDF
    today = datetime.date.today().strftime('%Y-%m-%d')
    filename = f'labels_{today}.pdf'

    response = make_response(pdf_bytes)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'attachment; filename="{filename}"'

    return response


@app.errorhandler(413)
def request_entity_too_large(error):
    """Handle Flask's built-in 413 for MAX_CONTENT_LENGTH exceeded."""
    return jsonify({"error": "Upload too large. Maximum total size is 40MB (10MB per file)."}), 413


@app.errorhandler(500)
def internal_server_error(error):
    """Handle unexpected internal server errors."""
    return jsonify({"error": "An internal server error occurred."}), 500


@app.errorhandler(400)
def bad_request(error):
    """Handle bad request errors."""
    return jsonify({"error": "Bad request."}), 400


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8082)
