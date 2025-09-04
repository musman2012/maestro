from flask import Flask, request, jsonify
from flask_cors import CORS
from fal_service import FalImageService
from config import Config
import logging
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Enable CORS
CORS(app)

# Initialize Fal service
fal_service = FalImageService()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "message": "Fal AI Image Generation API is running"
    })

@app.route('/generate-image', methods=['POST'])
def generate_image():
    """
    Generate an image using the provided prompt.
    
    Expected JSON payload:
    {
        "prompt": "your image description here",
        "model": "fal-ai/flux/dev" (optional)
    }
    """
    try:
        # Get JSON data from request
        data = request.get_json()
        
        if not data:
            return jsonify({
                "success": False,
                "error": "No JSON data provided"
            }), 400
        
        # Extract prompt from request
        prompt = data.get('prompt')
        if not prompt:
            return jsonify({
                "success": False,
                "error": "Prompt is required"
            }), 400
        
        # Extract optional model parameter
        model = data.get('model', 'fal-ai/flux/dev')
        
        logger.info(f"Generating image with prompt: {prompt}")
        
        # Generate image using Fal service
        result = fal_service.generate_image(prompt, model)
        
        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 500
            
    except Exception as e:
        logger.error(f"Error in generate_image endpoint: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e),
            "message": "Internal server error"
        }), 500

@app.route('/generate-image-advanced', methods=['POST'])
def generate_image_advanced():
    """
    Generate an image with advanced options.
    
    Expected JSON payload:
    {
        "prompt": "your image description here",
        "model": "fal-ai/flux/dev" (optional),
        "additional_options": {
            "width": 1024,
            "height": 1024,
            "num_inference_steps": 20,
            ...
        }
    }
    """
    try:
        # Get JSON data from request
        data = request.get_json()
        
        if not data:
            return jsonify({
                "success": False,
                "error": "No JSON data provided"
            }), 400
        
        # Extract required parameters
        prompt = data.get('prompt')
        if not prompt:
            return jsonify({
                "success": False,
                "error": "Prompt is required"
            }), 400
        
        # Extract optional parameters
        model = data.get('model', 'fal-ai/flux/dev')
        additional_options = data.get('additional_options', {})
        
        logger.info(f"Generating image with advanced options - prompt: {prompt}")
        
        # Generate image with additional options
        result = fal_service.generate_image_with_options(
            prompt=prompt,
            model=model,
            **additional_options
        )
        
        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 500
            
    except Exception as e:
        logger.error(f"Error in generate_image_advanced endpoint: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e),
            "message": "Internal server error"
        }), 500

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({
        "success": False,
        "error": "Endpoint not found"
    }), 404

@app.route('/generate-and-download', methods=['POST'])
def generate_and_download():
    """
    Generate an image and download it to the images folder.
    
    Expected JSON payload:
    {
        "prompt": "your image description here",
        "model": "fal-ai/flux/dev" (optional),
        "filename": "custom_filename" (optional)
    }
    """
    try:
        # Get JSON data from request
        data = request.get_json()
        
        if not data:
            return jsonify({
                "success": False,
                "error": "No JSON data provided"
            }), 400
        
        # Extract prompt from request
        prompt = data.get('prompt')
        if not prompt:
            return jsonify({
                "success": False,
                "error": "Prompt is required"
            }), 400
        
        # Extract optional parameters
        model = data.get('model', 'fal-ai/flux/dev')
        custom_filename = data.get('filename')
        
        logger.info(f"Generating and downloading image with prompt: {prompt}")
        
        # Generate image using Fal service
        result = fal_service.generate_image(prompt, model)
        
        if not result['success']:
            return jsonify(result), 500
        
        # Extract image URL from result
        image_url = fal_service.extract_image_url(result['data'])
        
        if not image_url:
            return jsonify({
                "success": False,
                "error": "No image URL found in result",
                "message": "Failed to extract image URL"
            }), 500
        
        # Create images directory if it doesn't exist
        os.makedirs('images', exist_ok=True)
        
        # Generate filename
        if custom_filename:
            # Remove any file extension and add .png
            filename = custom_filename.rsplit('.', 1)[0] + '.png'
        else:
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"generated_image_{timestamp}.png"
        
        filepath = f"images/{filename}"
        
        # Download the image
        if fal_service.download_image(image_url, filepath):
            # Get file size
            file_size = os.path.getsize(filepath)
            
            return jsonify({
                "success": True,
                "message": "Image generated and downloaded successfully",
                "data": {
                    "image_url": image_url,
                    "local_file": filepath,
                    "file_size_bytes": file_size,
                    "file_size_kb": round(file_size / 1024, 2)
                }
            }), 200
        else:
            return jsonify({
                "success": False,
                "error": "Failed to download image",
                "message": "Image generated but download failed"
            }), 500
            
    except Exception as e:
        logger.error(f"Error in generate_and_download endpoint: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e),
            "message": "Internal server error"
        }), 500

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    return jsonify({
        "success": False,
        "error": "Internal server error"
    }), 500

if __name__ == '__main__':
    logger.info("Starting Fal AI Image Generation API...")
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=Config.DEBUG
    ) 