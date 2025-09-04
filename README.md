# Fal AI Image Generation Backend

A simple Python Flask backend that uses the Fal Client API to generate images from text prompts.

## Features

- RESTful API endpoints for image generation
- Support for basic and advanced image generation options
- Error handling and logging
- CORS support for frontend integration
- Health check endpoint
- Environment variable configuration

## Prerequisites

- Python 3.7 or higher
- Fal AI API key
- Google API key (for image evaluation features)

## Installation

1. Clone or download this project
2. Install the required dependencies:

```bash
pip install -r requirements.txt
```

3. Set up your environment variables:

Create a `.env` file in the project root with your API keys:

```env
FAL_KEY=your_fal_api_key_here
GOOGLE_API_KEY=your_google_api_key_here
```

**Note**: The API keys are already configured in the code as fallbacks, but it's recommended to use environment variables for security. You can also copy `env_template.txt` to `.env` and fill in your actual keys.

## Usage

### Starting the Server

Run the Flask application:

```bash
python app.py
```

The server will start on `http://localhost:5000`

### API Endpoints

#### 1. Health Check
- **URL**: `/health`
- **Method**: `GET`
- **Description**: Check if the API is running

**Response**:
```json
{
    "status": "healthy",
    "message": "Fal AI Image Generation API is running"
}
```

#### 2. Basic Image Generation
- **URL**: `/generate-image`
- **Method**: `POST`
- **Description**: Generate an image using a text prompt

**Request Body**:
```json
{
    "prompt": "photo of a rhino dressed suit and tie sitting at a table in a bar with a bar stools, award winning photography, Elke vogelsang",
    "model": "fal-ai/flux/dev"
}
```

**Response**:
```json
{
    "success": true,
    "data": {
        // Generated image data from Fal AI
    },
    "message": "Image generated successfully"
}
```

#### 3. Advanced Image Generation
- **URL**: `/generate-image-advanced`
- **Method**: `POST`
- **Description**: Generate an image with additional options

**Request Body**:
```json
{
    "prompt": "a beautiful sunset over mountains, digital art style",
    "model": "fal-ai/flux/dev",
    "additional_options": {
        "width": 1024,
        "height": 1024,
        "num_inference_steps": 20
    }
}
```

## Testing

Run the test script to verify the API is working:

```bash
python test_api.py
```

This will test all endpoints and show the results.

## Additional Scripts

### Image Generation and Download
```bash
python generate_and_download_image.py
```
This script generates images using multiple Fal AI models and downloads them to the `images/` directory.

### Image Evaluation
```bash
python image_evaluator.py
```
This script uses Google Gemini to evaluate and compare generated images.

## Example Usage with curl

### Health Check
```bash
curl -X GET http://localhost:5000/health
```

### Basic Image Generation
```bash
curl -X POST http://localhost:5000/generate-image \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "photo of a rhino dressed suit and tie sitting at a table in a bar with a bar stools, award winning photography, Elke vogelsang"
  }'
```

### Advanced Image Generation
```bash
curl -X POST http://localhost:5000/generate-image-advanced \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "a beautiful sunset over mountains, digital art style",
    "additional_options": {
      "width": 1024,
      "height": 1024,
      "num_inference_steps": 20
    }
  }'
```

## Project Structure

```
├── app.py                 # Main Flask application
├── fal_service.py         # Fal AI service wrapper
├── config.py             # Configuration management
├── generate_and_download_image.py  # Image generation and download script
├── image_evaluator.py    # Image evaluation using Google Gemini
├── test_api.py           # API testing script
├── requirements.txt      # Python dependencies
├── env_template.txt      # Environment variables template
└── README.md            # This file
```

## Error Handling

The API includes comprehensive error handling:

- **400 Bad Request**: Missing or invalid parameters
- **404 Not Found**: Invalid endpoints
- **500 Internal Server Error**: Server-side errors

All error responses follow this format:
```json
{
    "success": false,
    "error": "Error description",
    "message": "User-friendly message"
}
```

## Configuration

The application uses the `config.py` file for configuration. You can modify:

- `FAL_KEY`: Your Fal AI API key
- `GOOGLE_API_KEY`: Your Google API key for Gemini image evaluation
- `SECRET_KEY`: Flask secret key
- `DEBUG`: Enable/disable debug mode
- `MAX_CONTENT_LENGTH`: Maximum request size

## Security Notes

- The API key is loaded from environment variables
- CORS is enabled for frontend integration
- Input validation is implemented for all endpoints
- Error messages don't expose sensitive information

## Troubleshooting

1. **API Key Issues**: Make sure your `FAL_KEY` is correctly set in the environment
2. **Connection Errors**: Verify the Fal AI service is accessible
3. **Import Errors**: Ensure all dependencies are installed with `pip install -r requirements.txt`
4. **Port Conflicts**: Change the port in `app.py` if port 5000 is already in use

## License

This project is open source and available under the MIT License. 