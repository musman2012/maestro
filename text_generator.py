import os
import json
from google import genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()



class TextGenerator:
    """A class to generate text using Google Gemini API."""
    
    def __init__(self, api_key=None):
        """
        Initialize the TextGenerator with API key.
        
        Args:
            api_key (str, optional): Google Gemini API key. If not provided, 
                                   will try to get from environment variable GOOGLE_API_KEY.
        """
        os.environ["GOOGLE_API_KEY"] = "AIzaSyBDgHB9uDzd0gvXlhrSMAn-gWF64nrE70Y" ## Google_API_KEY
        self.api_key = api_key or os.getenv('GOOGLE_API_KEY')
        if not self.api_key:
            raise ValueError("Google API key is required. Set GOOGLE_API_KEY environment variable or pass it to the constructor.")
        
        self.client = genai.Client(api_key=self.api_key)
    
    def generate_text(self, prompt, model="gemini-2.0-flash", max_tokens=None):
        """
        Generate text based on the given prompt.
        
        Args:
            prompt (str): The text prompt to generate content from
            model (str): The model to use for generation (default: gemini-2.0-flash)
            max_tokens (int, optional): Maximum number of tokens to generate (not supported in current API)
            
        Returns:
            str: The generated text response
            
        Raises:
            Exception: If there's an error in the API call
        """
        try:
            response = self.client.models.generate_content(
                model=model,
                contents=prompt
            )
            
            return response.text
            
        except Exception as e:
            raise Exception(f"Error generating text: {str(e)}")
    
    def generate_text_with_system_prompt(self, system_prompt, user_prompt, model="gemini-2.0-flash"):
        """
        Generate text with a system prompt and user prompt.
        
        Args:
            system_prompt (str): The system prompt to set the context
            user_prompt (str): The user's prompt
            model (str): The model to use for generation
            
        Returns:
            str: The generated text response
        """
        try:
            # Create a structured prompt with system and user messages
            contents = [
                {"role": "system", "parts": [{"text": system_prompt}]},
                {"role": "user", "parts": [{"text": user_prompt}]}
            ]
            
            response = self.client.models.generate_content(
                model=model,
                contents=contents
            )
            
            return response.text
            
        except Exception as e:
            raise Exception(f"Error generating text with system prompt: {str(e)}")


def main():
    """Example usage of the TextGenerator class."""
    
    # Example 1: Simple text generation
    try:
        generator = TextGenerator()
        
        # Simple prompt
        user_prompt = "Image of a cat and a dog sitting on a couch"
        
        # Read models from JSON file
        try:
            with open('models.json', 'r') as f:
                models_data = json.load(f)
            
            # Create a description of available models
            models_description = "Available models:\n"
            for model_group in models_data['models']:
                for model_name, model_info in model_group.items():
                    models_description += f"- {model_name}: {model_info['description']}\n Only respond with the model name."
            
            prompt = f"I have the following models available:\n{models_description}\n\nBased on these model descriptions, suggest which model(s) would be best suited for: '{user_prompt}'"
        except FileNotFoundError:
            prompt = f"Suggest which AI model would be best for: '{user_prompt}'"
        except Exception as e:
            prompt = f"Suggest which AI model would be best for: '{user_prompt}' (Error reading models file: {e})"
        
        response = generator.generate_text(prompt)
        print("Simple Generation:")
        print(f"Prompt: {prompt}")
        print(f"Response: {response}")
        print("-" * 50)
        
    #     # Example 2: With system prompt
    #     system_prompt = "You are a helpful assistant that explains complex topics in simple terms."
    #     user_prompt = "What is machine learning?"
    #     response = generator.generate_text_with_system_prompt(system_prompt, user_prompt)
    #     print("System Prompt Generation:")
    #     print(f"System: {system_prompt}")
    #     print(f"User: {user_prompt}")
    #     print(f"Response: {response}")
    #     print("-" * 50)
        
    #     # Example 3: Creative writing
    #     creative_prompt = "Write a short story about a robot learning to paint"
    #     response = generator.generate_text(creative_prompt)
    #     print("Creative Writing:")
    #     print(f"Prompt: {creative_prompt}")
    #     print(f"Response: {response}")
        
    # except ValueError as e:
    #     print(f"Configuration Error: {e}")
    #     print("Please set the GOOGLE_API_KEY environment variable or pass it to the TextGenerator constructor.")
    # except Exception as e:
    #     print(f"Error: {e}")


if __name__ == "__main__":
    main() 