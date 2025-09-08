import os
import google.generativeai as genai
from dotenv import load_dotenv

async def get_metadata_from_gemini(file_content: bytes, mime_type: str) -> str:
    """
    Uses the Gemini Pro Vision API to extract structured metadata from a document.
    """
    load_dotenv()
    gemini_api_key = os.getenv("GEMINI_API_KEY")

    if not gemini_api_key:
        raise Exception("GEMINI_API_KEY must be set in .env file")

    genai.configure(api_key=gemini_api_key)

    # Create the generative model
    model = genai.GenerativeModel('gemini-1.5-flash')

    # Prepare the image part of the prompt
    image_part = {
        "mime_type": mime_type,
        "data": file_content
    }

    # Prepare the text part of the prompt
    text_part = """
    Analyze the document and extract the following metadata as a JSON object:
    - title: The main title of the document.
    - author: The author or creator of the document.
    - creation_date: The date the document was created.
    - summary: A brief summary of the document's content.
    - keywords: A list of relevant keywords.

    If a field is not available, set its value to null.
    The output should be only the JSON object, with no additional text or formatting.
    """

    prompt_parts = [image_part, text_part]

    try:
        response = await model.generate_content_async(prompt_parts)
        # Clean up the response to get only the JSON part
        # Gemini might add backticks and "json" prefix
        cleaned_response = response.text.strip().replace("```json", "").replace("```", "").strip()
        return cleaned_response
    except Exception as e:
        print(f"Error calling Gemini API: {e}")
        return '{"error": "Failed to extract metadata from document."}'
