import os
from google import genai
from dotenv import load_dotenv

load_dotenv(override=True)

SYSTEM_PROMPT = """
You are an expert university professor and exam strategist. 
Analyze the provided lecture transcript and generate a structured, high-yield study kit.

Your output MUST follow this exact markdown format:

# 📌 Executive Summary
Provide a high-level summary of the lecture in 3-4 concise, impactful sentences.

# 📚 Detailed Lecture Notes
Break down the main topics covered into logical, bulleted sub-headings. Highlight key formulas, definitions, or core principles in **bold**.

# 🎯 Exam & Viva Cheat Sheet
### Important Definitions & Terms
- **[Term 1]**: Definition
- **[Term 2]**: Definition

### Top 5 Probable Viva / Exam Questions
1. **Q:** [Question 1]
   **A:** [Concise Answer]
2. **Q:** [Question 2]
   **A:** [Concise Answer]
3. **Q:** [Question 3]
   **A:** [Concise Answer]
4. **Q:** [Question 4]
   **A:** [Concise Answer]
5. **Q:** [Question 5]
   **A:** [Concise Answer]
"""

def generate_exam_kit(transcript_text: str):
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return "Error: GEMINI_API_KEY is not set in environment or .env file."
        
    try:
        # Initialize modern client
        client = genai.Client(api_key=api_key)
        
        prompt = f"{SYSTEM_PROMPT}\n\nHere is the lecture transcript:\n\n{transcript_text}"
        
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        return response.text
    except Exception as e:
        return f"Gemini API Error: {str(e)}"