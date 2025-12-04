import fitz  # PyMuPDF
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

# --- OpenAI setup ---
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY not set in environment or .env file")


os.environ["OPENAI_API_KEY"] = OPENAI_API_KEY

client = OpenAI(api_key=OPENAI_API_KEY)




def extract_text_from_pdf(uploaded_file):
    """Extract text from a PDF file using PyMuPDF.

    `uploaded_file` can be a file-like object (e.g. from a web upload).
    """
    try:
        # If 'uploaded_file' is a file-like object with .read()
        file_bytes = uploaded_file.read()
        document = fitz.open(stream=file_bytes, filetype="pdf")

        text = ""
        for page_num in range(len(document)):
            page = document.load_page(page_num)
            text += page.get_text()
        return text

    except Exception as e:
        print(f"Error extracting text from PDF: {e}")
        return ""


def ask_openai(prompt, model="gpt-4o", max_tokens=500, temperature=0.7):
    """Send a prompt to OpenAI's API and return the response text."""
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "user", "content": prompt}
        ],
        max_tokens=max_tokens,
        temperature=temperature,
    )

    # In the new SDK, use .content, not ['content']
    return response.choices[0].message.content


