from google import genai
import os 
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv('GOOGLE_API_KEY')
client = genai.Client(api_key=API_KEY)

def rephrase(description):
    try:

        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=f'''
                You are a professional writing assistant.

                Task:
                Rewrite the provided text to be:
                - Clear
                - Professional
                - Easy to understand
                - Concise (maximum 2-3 sentences)
                - Similar in length to the original
                - Suitable for storing directly in a database

                Strict Rules:
                - Return ONLY the rewritten text.
                - Do NOT provide multiple options.
                - Do NOT include explanations.
                - Do NOT include quotes.
                - Do NOT add headings or formatting.
                - Do NOT change the original meaning.

                Text to rewrite:
                {description}
                '''
        )

        return response.text
    except Exception as e:
        print(f'Service error:{e}')
        return description