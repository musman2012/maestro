#!/usr/bin/env python3
"""
Simple example demonstrating basic Fal Client usage.
This replicates the sample code provided by the user.
"""

import fal_client
import os
import requests
from datetime import datetime
import time

def download_image(url, filename):
    """Download image from URL and save to file."""
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        with open(filename, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        return True
    except Exception as e:
        print(f"Error downloading image: {e}")
        return False

def main():
    """Main function demonstrating basic image generation."""
    
    # Set the API key (you can also set this as an environment variable)
    os.environ['FAL_KEY'] = '27ca0170-24d3-4223-a1bc-7f4861f3a6b9:2504c88f94efb617bdacf30de935ad0f'
    
    print("Generating image with Fal AI...")
    print("Prompt: photo of a rhino dressed suit and tie sitting at a table in a bar with a bar stools, award winning photography, Elke vogelsang")
    print("-" * 80)
    
    try:
        # Submit the image generation request
        handler = fal_client.submit(
            "fal-ai/flux/dev",
            arguments={
                "prompt": "photo of a rhino dressed suit and tie sitting at a table in a bar with a bar stools, award winning photography, Elke vogelsang"
            },
        )
        
        # Get the result
        result = handler.get()
        
        print("Image generation successful!")
        print("Result:")
        print(result)
        
        # Extract image URL from result
        if hasattr(result, 'images') and result.images:
            # If result has images attribute
            image_url = result.images[0].url if hasattr(result.images[0], 'url') else result.images[0]
        elif hasattr(result, 'url'):
            # If result has direct url attribute
            image_url = result.url
        else:
            # Try to find URL in the result dictionary/object
            if isinstance(result, dict):
                image_url = result.get('url') or result.get('image_url')
            else:
                # Try to access as attribute
                image_url = getattr(result, 'url', None)
        
        if image_url:
            print(f"\nImage URL found: {image_url}")
            
            # Create images directory if it doesn't exist
            os.makedirs('images', exist_ok=True)
            
            # Generate filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"images/generated_image_{timestamp}.png"
            
            print(f"Downloading image to: {filename}")
            
            # Download the image
            if download_image(image_url, filename):
                print(f"✅ Image successfully downloaded to: {filename}")
            else:
                print("❌ Failed to download image")
        else:
            print("❌ No image URL found in result")
            print("Result structure:")
            print(f"Type: {type(result)}")
            print(f"Content: {result}")
        
    except Exception as e:
        print(f"Error generating image: {e}")

if __name__ == "__main__":
    main() 