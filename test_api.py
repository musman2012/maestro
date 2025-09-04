#!/usr/bin/env python3
"""
Test script for the Fal AI Image Generation API.
This script demonstrates how to use the API endpoints.
"""

import requests
import json
import time

# API base URL
BASE_URL = "http://localhost:5000"

def test_health_check():
    """Test the health check endpoint."""
    print("Testing health check endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        print("-" * 50)
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_generate_image():
    """Test the basic image generation endpoint."""
    print("Testing basic image generation endpoint...")
    
    # Test data
    test_data = {
        "prompt": "photo of a rhino dressed suit and tie sitting at a table in a bar with a bar stools, award winning photography, Elke vogelsang"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/generate-image",
            json=test_data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Status Code: {response.status_code}")
        result = response.json()
        print(f"Success: {result.get('success')}")
        print(f"Message: {result.get('message')}")
        
        if result.get('success'):
            print("Image generated successfully!")
            # You can access the image data from result['data']
        else:
            print(f"Error: {result.get('error')}")
        
        print("-" * 50)
        return result.get('success', False)
        
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_generate_image_advanced():
    """Test the advanced image generation endpoint."""
    print("Testing advanced image generation endpoint...")
    
    # Test data with additional options
    test_data = {
        "prompt": "a beautiful sunset over mountains, digital art style",
        "model": "fal-ai/flux/dev",
        "additional_options": {
            "width": 1024,
            "height": 1024,
            "num_inference_steps": 20
        }
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/generate-image-advanced",
            json=test_data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Status Code: {response.status_code}")
        result = response.json()
        print(f"Success: {result.get('success')}")
        print(f"Message: {result.get('message')}")
        
        if result.get('success'):
            print("Advanced image generated successfully!")
        else:
            print(f"Error: {result.get('error')}")
        
        print("-" * 50)
        return result.get('success', False)
        
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_generate_and_download():
    """Test the generate and download endpoint."""
    print("Testing generate and download endpoint...")
    
    # Test data
    test_data = {
        "prompt": "a cute cat playing with a ball of yarn, cartoon style",
        "filename": "test_cat_image"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/generate-and-download",
            json=test_data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Status Code: {response.status_code}")
        result = response.json()
        print(f"Success: {result.get('success')}")
        print(f"Message: {result.get('message')}")
        
        if result.get('success'):
            data = result.get('data', {})
            print("Image generated and downloaded successfully!")
            print(f"Local file: {data.get('local_file')}")
            print(f"File size: {data.get('file_size_kb')} KB")
        else:
            print(f"Error: {result.get('error')}")
        
        print("-" * 50)
        return result.get('success', False)
        
    except Exception as e:
        print(f"Error: {e}")
        return False

def main():
    """Run all tests."""
    print("Starting API tests...")
    print("=" * 50)
    
    # Test health check
    health_ok = test_health_check()
    
    if not health_ok:
        print("Health check failed. Make sure the API server is running.")
        return
    
    # Test basic image generation
    basic_ok = test_generate_image()
    
    # Test advanced image generation
    advanced_ok = test_generate_image_advanced()
    
    # Test generate and download
    download_ok = test_generate_and_download()
    
    print("Test Summary:")
    print(f"Health Check: {'✓' if health_ok else '✗'}")
    print(f"Basic Generation: {'✓' if basic_ok else '✗'}")
    print(f"Advanced Generation: {'✓' if advanced_ok else '✗'}")
    print(f"Generate & Download: {'✓' if download_ok else '✗'}")

if __name__ == "__main__":
    main() 