import fal_client
import os
import requests
from typing import Dict, Any, Optional
from config import Config

class FalImageService:
    """Service class for handling Fal AI image generation."""
    
    def __init__(self):
        """Initialize the Fal service with API key."""
        self.api_key = Config.FAL_KEY
        # Set the API key for fal_client
        os.environ['FAL_KEY'] = self.api_key
    
    def generate_image(self, prompt: str, model: str = "fal-ai/flux/dev") -> Dict[str, Any]:
        """
        Generate an image using Fal AI API.
        
        Args:
            prompt (str): The text prompt for image generation
            model (str): The model to use for generation (default: fal-ai/flux/dev)
            
        Returns:
            Dict[str, Any]: The result from the API containing the generated image
        """
        try:
            # Submit the image generation request
            handler = fal_client.submit(
                model,
                arguments={
                    "prompt": prompt
                }
            )
            
            # Get the result
            result = handler.get()
            
            return {
                "success": True,
                "data": result,
                "message": "Image generated successfully"
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to generate image"
            }
    
    def generate_image_with_options(self, prompt: str, model: str = "fal-ai/flux/dev", 
                                   **kwargs) -> Dict[str, Any]:
        """
        Generate an image with additional options.
        
        Args:
            prompt (str): The text prompt for image generation
            model (str): The model to use for generation
            **kwargs: Additional arguments to pass to the model
            
        Returns:
            Dict[str, Any]: The result from the API
        """
        try:
            # Prepare arguments
            arguments = {"prompt": prompt}
            arguments.update(kwargs)
            
            # Submit the request
            handler = fal_client.submit(model, arguments=arguments)
            
            # Get the result
            result = handler.get()
            
            return {
                "success": True,
                "data": result,
                "message": "Image generated successfully"
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to generate image"
            }
    
    def extract_image_url(self, result) -> Optional[str]:
        """
        Extract image URL from various possible result structures.
        
        Args:
            result: The result from Fal AI API
            
        Returns:
            Optional[str]: The image URL if found, None otherwise
        """
        # If result is a string, it might be a direct URL
        if isinstance(result, str):
            if result.startswith('http'):
                return result
            return None
        
        # If result is a dictionary
        if isinstance(result, dict):
            # Common keys that might contain the image URL
            possible_keys = ['url', 'image_url', 'image', 'file', 'download_url', 'link']
            
            for key in possible_keys:
                if key in result:
                    url_value = result[key]
                    if isinstance(url_value, str) and url_value.startswith('http'):
                        return url_value
            
            # Check if there's an 'images' key with a list
            if 'images' in result and isinstance(result['images'], list):
                if result['images']:
                    first_image = result['images'][0]
                    if isinstance(first_image, dict):
                        for key in possible_keys:
                            if key in first_image:
                                url_value = first_image[key]
                                if isinstance(url_value, str) and url_value.startswith('http'):
                                    return url_value
                    elif isinstance(first_image, str) and first_image.startswith('http'):
                        return first_image
        
        # If result is an object with attributes
        if hasattr(result, '__dict__'):
            # Check for direct URL attribute
            if hasattr(result, 'url'):
                url_value = result.url
                if isinstance(url_value, str) and url_value.startswith('http'):
                    return url_value
            
            # Check for images attribute
            if hasattr(result, 'images') and result.images:
                if isinstance(result.images, list) and result.images:
                    first_image = result.images[0]
                    if hasattr(first_image, 'url'):
                        url_value = first_image.url
                        if isinstance(url_value, str) and url_value.startswith('http'):
                            return url_value
                    elif isinstance(first_image, str) and first_image.startswith('http'):
                        return first_image
        
        return None
    
    def download_image(self, url: str, filename: str) -> bool:
        """
        Download image from URL and save to file.
        
        Args:
            url (str): The URL of the image to download
            filename (str): The local filename to save the image
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            response = requests.get(url, stream=True, timeout=30)
            response.raise_for_status()
            
            with open(filename, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            
            return True
            
        except Exception as e:
            print(f"Error downloading image: {e}")
            return False 