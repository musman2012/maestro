from google import genai
from google.genai import types
import requests
import os
from pathlib import Path
from config import Config

def evaluate_image(image_bytes, prompt="What is this image?"):
    """
    Evaluate an image using Google Gemini API.
    
    Args:
        image_bytes (bytes): The image data as bytes
        prompt (str): The prompt to ask about the image
    
    Returns:
        str: The response from Gemini API describing the image
    """
    # Set Google API key from configuration
    os.environ["GOOGLE_API_KEY"] = Config.GOOGLE_API_KEY
    
    try:
        # Create image part from bytes
        image = types.Part.from_bytes(
            data=image_bytes, mime_type="image/jpeg"
        )
        
        # Initialize Gemini client
        client = genai.Client()
        
        # Generate content using Gemini
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[prompt, image],
        )
        
        return response.text
        
    except Exception as e:
        return f"Error evaluating image: {str(e)}"


def compare_images(image_bytes1, image_bytes2, image_bytes3, prompt="Compare these three images"):
    """
    Compare three images using Google Gemini API.
    
    Args:
        image_bytes1 (bytes): The first image data as bytes
        image_bytes2 (bytes): The second image data as bytes
        image_bytes3 (bytes): The third image data as bytes
        prompt (str): The prompt to ask about the images
    
    Returns:
        str: The response from Gemini API comparing the images
    """
    # Set Google API key from configuration
    os.environ["GOOGLE_API_KEY"] = Config.GOOGLE_API_KEY
    
    try:
        # Create image parts from bytes
        image1 = types.Part.from_bytes(
            data=image_bytes1, mime_type="image/jpeg"
        )
        image2 = types.Part.from_bytes(
            data=image_bytes2, mime_type="image/jpeg"
        )
        image3 = types.Part.from_bytes(
            data=image_bytes3, mime_type="image/jpeg"
        )
        
        # Initialize Gemini client
        client = genai.Client()
        
        # Generate content using Gemini
        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=[prompt, image1, image2, image3],
        )
        
        return response.text
        
    except Exception as e:
        return f"Error comparing images: {str(e)}"

def main():
    """
    Main function to test the image evaluation and comparison functions.
    """
    # Get the images directory path
    images_dir = Path("images")
    
    if not images_dir.exists():
        print("Images directory not found!")
        return
    
    # Define the three images to compare
    image_names = [
        "Flux_Dev_20250829_103153.jpg",
        "Imagen4_Preview_20250829_103208.jpg", 
        "Recraft_V3_Text_To_Image_20250829_103222.jpg"
    ]
    
    # Check if all images exist
    image_paths = []
    for image_name in image_names:
        image_path = images_dir / image_name
        if not image_path.exists():
            print(f"Image not found: {image_name}")
            return
        image_paths.append(image_path)
    
    print("Comparing the following images:")
    for i, path in enumerate(image_paths, 1):
        print(f"{i}. {path.name}")
    
    try:
        # Read all three images
        image_bytes_list = []
        for image_path in image_paths:
            with open(image_path, "rb") as f:
                image_bytes_list.append(f.read())
        
        # Compare the images
        prompt = "Which of these images is the best depiction of a card that I can give to my 23 year old wife"
        result = compare_images(image_bytes_list[0], image_bytes_list[1], image_bytes_list[2], prompt)
        
        print(f"\nPrompt: {prompt}")
        print("\nGemini API Response:")
        print(result)
        
    except Exception as e:
        print(f"Error processing images: {str(e)}")

if __name__ == "__main__":
    main() 