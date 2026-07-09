import os
import requests

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

class MediaGenerator:
    def __init__(self):
        self.openai_key = os.getenv("OPENAI_API_KEY")
        if self.openai_key and OpenAI:
            self.client = OpenAI(api_key=self.openai_key)
        else:
            self.client = None

    def generate_image(self, prompt, output_path="generated_image.png"):
        """
        Generates an image using OpenAI DALL-E 3 and saves it to output_path.
        """
        if not self.client:
            print("OpenAI API Key not configured. Skipping image generation.")
            # Create a dummy file for testing purposes
            with open(output_path, "wb") as f:
                f.write(b"dummy image content")
            return output_path

        try:
            response = self.client.images.generate(
                model="dall-e-3",
                prompt=prompt,
                size="1024x1024",
                quality="standard",
                n=1,
            )
            image_url = response.data[0].url
            
            # Download the image
            img_data = requests.get(image_url).content
            with open(output_path, 'wb') as handler:
                handler.write(img_data)
                
            return output_path
        except Exception as e:
            print(f"Error generating image: {e}")
            return None

if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    
    generator = MediaGenerator()
    path = generator.generate_image("A futuristic city powered by artificial intelligence, cyber-punk style", "test.png")
    print(f"Saved image to {path}")
