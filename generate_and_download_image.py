#!/usr/bin/env python3
"""
Enhanced example demonstrating Fal Client usage with image downloading.
This handles different possible result structures from the Fal API.
Generates images using all models from models.json file.
Then evaluates the generated images using the image evaluator.
"""

import fal_client
import os
import requests
from datetime import datetime
import json
import time
import sys
import argparse

from config import Config
from image_evaluator import evaluate_image, compare_images

def download_image(url, filename):
    """Download image from URL and save to file."""
    try:
        print(f"Downloading from: {url}")
        response = requests.get(url, stream=True, timeout=30)
        response.raise_for_status()
        
        # Get file size for progress tracking
        total_size = int(response.headers.get('content-length', 0))
        
        with open(filename, 'wb') as f:
            downloaded = 0
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    downloaded += len(chunk)
                    if total_size > 0:
                        progress = (downloaded / total_size) * 100
                        print(f"\rDownload progress: {progress:.1f}%", end='', flush=True)
        
        print(f"\n✅ Download complete!")
        return True
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error downloading image: {e}")
        return False
    except Exception as e:
        print(f"❌ Error downloading image: {e}")
        return False

def extract_image_url(result):
    """Extract image URL from various possible result structures."""
    
    print(f"Result type: {type(result)}")
    
    # If result is a string, it might be a direct URL
    if isinstance(result, str):
        if result.startswith('http'):
            return result
        else:
            print(f"Result is string but not a URL: {result}")
            return None
    
    # If result is a dictionary
    if isinstance(result, dict):
        print("Result is a dictionary, searching for image URL...")
        
        # Common keys that might contain the image URL
        possible_keys = ['url', 'image_url', 'image', 'file', 'download_url', 'link']
        
        for key in possible_keys:
            if key in result:
                url_value = result[key]
                print(f"Found key '{key}': {url_value}")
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
        
        # Print the full result for debugging
        print("Full result dictionary:")
        print(json.dumps(result, indent=2, default=str))
        return None
    
    # If result is an object with attributes
    if hasattr(result, '__dict__'):
        print("Result is an object, checking attributes...")
        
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
        
        # Print all attributes for debugging
        print("Object attributes:")
        for attr in dir(result):
            if not attr.startswith('_'):
                try:
                    value = getattr(result, attr)
                    print(f"  {attr}: {value}")
                except:
                    pass
    
    return None

def load_models():
    """Load models from models.json file."""
    try:
        with open('models.json', 'r') as f:
            data = json.load(f)
            models_data = data.get('models', [])
            
            # Extract endpoints from the complex structure
            endpoints = []
            for model_group in models_data:
                if isinstance(model_group, dict):
                    for model_name, model_info in model_group.items():
                        if isinstance(model_info, dict) and 'endpoint' in model_info:
                            endpoints.append({
                                'name': model_name,
                                'endpoint': model_info['endpoint'],
                                'description': model_info.get('description', '')
                            })
            
            print(f"📋 Loaded {len(endpoints)} models from models.json")
            for model in endpoints:
                print(f"   • {model['name']}: {model['endpoint']}")
            
            return endpoints
            
    except FileNotFoundError:
        print("❌ models.json file not found. Using default models.")
        return [
            {'name': 'Flux-Dev', 'endpoint': 'fal-ai/flux/dev', 'description': 'Default Flux model'},
            {'name': 'Fast-SDXL', 'endpoint': 'fal-ai/fast-sdxl', 'description': 'Default Fast SDXL model'},
            {'name': 'Stable-Diffusion', 'endpoint': 'fal-ai/stable-diffusion-v1-5', 'description': 'Default Stable Diffusion model'}
        ]
    except json.JSONDecodeError as e:
        print(f"❌ Error parsing models.json: {e}")
        return [
            {'name': 'Flux-Dev', 'endpoint': 'fal-ai/flux/dev', 'description': 'Default Flux model'},
            {'name': 'Fast-SDXL', 'endpoint': 'fal-ai/fast-sdxl', 'description': 'Default Fast SDXL model'},
            {'name': 'Stable-Diffusion', 'endpoint': 'fal-ai/stable-diffusion-v1-5', 'description': 'Default Stable Diffusion model'}
        ]

def generate_image_with_model(model_info, prompt):
    """Generate image using a specific model."""
    try:
        model_name = model_info['name']
        model_endpoint = model_info['endpoint']
        model_description = model_info.get('description', '')
        
        print(f"🎨 Using model: {model_name}")
        print(f"🔗 Endpoint: {model_endpoint}")
        if model_description:
            print(f"📝 Description: {model_description}")
        
        # Submit the image generation request
        print(f"🚀 Submitting request to: {model_endpoint}")
        handler = fal_client.submit(
            model_endpoint,
            arguments={
                "prompt": prompt
            },
        )
        
        # Get the result
        result = handler.get()
        
        # Extract image URL
        image_url = extract_image_url(result)
        
        if image_url:
            # Create images directory if it doesn't exist
            os.makedirs('images', exist_ok=True)
            
            # Generate filename using model name
            safe_model_name = model_name.replace(' ', '_').replace('-', '_')
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"images/{safe_model_name}_{timestamp}.jpg"
            
            print(f"💾 Downloading image to: {filename}")
            
            # Download the image
            if download_image(image_url, filename):
                # Get file size
                file_size = os.path.getsize(filename)
                print(f"✅ Image saved: {filename} ({file_size/1024:.1f} KB)")
                return filename
            else:
                print(f"❌ Failed to download image for model: {model_name}")
                return None
        else:
            print(f"❌ No image URL found for model: {model_name}")
            return None
            
    except Exception as e:
        print(f"❌ Error with model {model_info.get('name', 'Unknown')}: {e}")
        return None

def evaluate_generated_images(image_files, prompt):
    """Evaluate the newly generated images using the image evaluator."""
    if not image_files:
        print("❌ No images to evaluate!")
        return
    
    print("\n" + "=" * 80)
    print("🔍 IMAGE EVALUATION")
    print("=" * 80)
    
    # Read all images as bytes first
    image_bytes_list = []
    for image_file in image_files:
        try:
            with open(image_file, 'rb') as f:
                image_bytes_list.append(f.read())
            print(f"✅ Loaded image: {os.path.basename(image_file)}")
        except Exception as e:
            print(f"❌ Error loading {image_file}: {e}")
            return
    
    # # Evaluate each image individually
    # print("\n📊 Individual Image Evaluations:")
    # print("-" * 60)
    
    # for i, (image_file, image_bytes) in enumerate(zip(image_files, image_bytes_list), 1):
    #     try:
    #         print(f"\n🖼️  Evaluating image {i}: {os.path.basename(image_file)}")
            
    #         # Evaluate the image using the image evaluator function
    #         evaluation_prompt = f"Describe this image in detail. Does it match the prompt: '{prompt}'? Rate how well it represents the prompt from 1-10."
    #         result = evaluate_image(image_bytes, evaluation_prompt)
            
    #         print(f"📝 Evaluation: {result}")
            
    #     except Exception as e:
    #         print(f"❌ Error evaluating {image_file}: {e}")
    
    # Compare all images if we have multiple
    if len(image_bytes_list) >= 2:
        print("\n" + "-" * 60)
        print("🔄 COMPARING ALL GENERATED IMAGES")
        print("-" * 60)
        
        try:
            if len(image_bytes_list) >= 3:
                # Use the compare_images function for 3 or more images
                comparison_prompt = f"Compare these images and determine which one best represents the prompt: '{prompt}'. Rate each image from 1-10 and explain your reasoning."
                result = compare_images(image_bytes_list[0], image_bytes_list[1], image_bytes_list[2], comparison_prompt)
                print(f"📝 Comparison Result: {result}")
            else:
                # For 2 images, evaluate them separately and show comparison
                print("Comparing 2 images:")
                print(f"\nImage 1 ({os.path.basename(image_files[0])}):")
                result1 = evaluate_image(image_bytes_list[0], f"Rate this image from 1-10 for the prompt: '{prompt}'")
                print(f"📝 Evaluation: {result1}")
                
                print(f"\nImage 2 ({os.path.basename(image_files[1])}):")
                result2 = evaluate_image(image_bytes_list[1], f"Rate this image from 1-10 for the prompt: '{prompt}'")
                print(f"📝 Evaluation: {result2}")
                
        except Exception as e:
            print(f"❌ Error comparing images: {e}")

def main():
    """Main function demonstrating image generation with multiple models and evaluation."""
    
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='Generate images using Fal AI models and evaluate them')
    parser.add_argument('--prompt', '-p', type=str, 
                       help='Image generation prompt (if not provided, will ask for input)')
    
    args = parser.parse_args()
    
    # Get the prompt
    if args.prompt:
        prompt = args.prompt
    else:
        print("🎨 Image Generation and Evaluation Tool")
        print("=" * 50)
        prompt = input("Enter your image generation prompt: ").strip()
        
        if not prompt:
            print("❌ No prompt provided. Exiting.")
            return
    
    # Set the API key from configuration
    os.environ['FAL_KEY'] = Config.FAL_KEY
    
    # Load models from JSON file
    models = load_models()
    
    print(f"\n🖼️  Generating images with multiple Fal AI models...")
    print(f"📝 Prompt: {prompt}")
    print(f"🎯 Models to use: {len(models)}")
    for i, model_info in enumerate(models, 1):
        print(f"   {i}. {model_info['name']} ({model_info['endpoint']})")
    print("-" * 80)
    
    # Track successful generations
    successful_generations = []
    failed_generations = []
    
    # Generate images with each model
    for i, model_info in enumerate(models, 1):
        print(f"\n🔄 Processing model {i}/{len(models)}: {model_info['name']}")
        print("-" * 60)
        
        start_time = time.time()
        
        # Generate image with current model
        filename = generate_image_with_model(model_info, prompt)
        
        end_time = time.time()
        generation_time = end_time - start_time
        
        if filename:
            successful_generations.append({
                'model': model_info['name'],
                'endpoint': model_info['endpoint'],
                'filename': filename,
                'time': generation_time
            })
            print(f"⏱️  Generation time: {generation_time:.2f} seconds")
        else:
            failed_generations.append(model_info['name'])
            print(f"⏱️  Failed after {generation_time:.2f} seconds")
        
        # Add a small delay between requests to be respectful to the API
        if i < len(models):
            print("⏳ Waiting 2 seconds before next model...")
            time.sleep(2)
    
    # Print generation summary
    print("\n" + "=" * 80)
    print("📊 GENERATION SUMMARY")
    print("=" * 80)
    print(f"✅ Successful generations: {len(successful_generations)}")
    print(f"❌ Failed generations: {len(failed_generations)}")
    
    if successful_generations:
        print("\n🎉 Successfully generated images:")
        for gen in successful_generations:
            print(f"   • {gen['model']} ({gen['endpoint']}) → {gen['filename']} ({gen['time']:.2f}s)")
    
    if failed_generations:
        print("\n❌ Failed models:")
        for model_name in failed_generations:
            print(f"   • {model_name}")
    
    print(f"\n📁 All images saved in: images/")
    
    # Evaluate the generated images
    if successful_generations:
        image_files = [gen['filename'] for gen in successful_generations]
        evaluate_generated_images(image_files, prompt)
    
    print("\n" + "=" * 80)
    print("🎯 PROCESS COMPLETE!")
    print("=" * 80)

if __name__ == "__main__":
    main() 