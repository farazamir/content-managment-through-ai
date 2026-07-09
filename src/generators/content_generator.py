import os
import google.generativeai as genai
try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

class ContentGenerator:
    def __init__(self):
        self.gemini_key = os.getenv("GEMINI_API_KEY")
        self.openai_key = os.getenv("OPENAI_API_KEY")
        
        self.provider = "gemini" if self.gemini_key else "openai" if self.openai_key else None
        
        if self.provider == "gemini":
            genai.configure(api_key=self.gemini_key)
            self.gemini_model = genai.GenerativeModel('gemini-1.5-flash')
        elif self.provider == "openai" and OpenAI:
            self.openai_client = OpenAI(api_key=self.openai_key)

    def generate_post(self, raw_data, platform="X"):
        """
        Generates a social media post based on raw data and target platform.
        """
        if not self.provider:
            return "Error: No AI provider configured. Set GEMINI_API_KEY or OPENAI_API_KEY."

        prompt = f"""
        You are an expert social media manager. I have gathered the following trending data:
        {raw_data}
        
        Please write an engaging, professional yet exciting post for {platform}.
        Requirements:
        - If the platform is X (Twitter), keep it under 280 characters and use 2-3 hashtags.
        - If the platform is Facebook/Meta, make it slightly longer, conversational, and ask an engaging question at the end.
        - Do not include any filler text like "Here is your post". Just return the content.
        """

        try:
            if self.provider == "gemini":
                response = self.gemini_model.generate_content(prompt)
                return response.text.strip()
            elif self.provider == "openai":
                response = self.openai_client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": "You are a helpful AI assistant."},
                        {"role": "user", "content": prompt}
                    ]
                )
                return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"Error generating content: {e}")
            return "Error generating content."

    def generate_article(self, raw_data):
        """
        Generates a full Markdown article based on the raw data.
        """
        if not self.provider:
            return "Error: No AI provider configured."

        prompt = f"""
        You are an expert tech writer. I have gathered the following trending data:
        {raw_data}
        
        Please write a well-structured Markdown article summarizing this data. 
        Include a catchy title, an introduction, key takeaways, and a conclusion.
        """

        try:
            if self.provider == "gemini":
                response = self.gemini_model.generate_content(prompt)
                return response.text.strip()
            elif self.provider == "openai":
                response = self.openai_client.chat.completions.create(
                    model="gpt-4",
                    messages=[
                        {"role": "system", "content": "You are a helpful AI assistant."},
                        {"role": "user", "content": prompt}
                    ]
                )
                return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"Error generating article: {e}")
            return "Error generating article."

if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    
    generator = ContentGenerator()
    data = "Impact AI trending GitHub repo: 'AgenticFramework' with 5000 stars. Reddit post: 'AI is changing the world' score 1000."
    print("X Post:", generator.generate_post(data, "X"))
    print("\nFB Post:", generator.generate_post(data, "Facebook"))
