import requests
import os
import json
import re

# 🔐 API KEY
GROQ_API_KEY = os.getenv("GROQ_API_KEY")


def extract_json(text: str):
    """
    Extract JSON safely from Groq response
    """
    # Remove markdown blocks if present
    text = re.sub(r"```json|```", "", text).strip()

    # Extract JSON object
    match = re.search(r"\{.*\}", text, re.DOTALL)

    if match:
        return json.loads(match.group(0))

    return {}


def validate_and_describe(candidates):
    """
    Send candidates to Groq and get plant details
    """
    if not GROQ_API_KEY:
        return {"error": "Groq API key not set"}

    url = "https://api.groq.com/openai/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    # 🔥 STRONG PROMPT
    prompt = f"""
Identify the plant from the given candidates.

Candidates:
{candidates}

Return ONLY valid JSON:

{{
  "name": "",
  "scientific": "",
  "confidence": 0-100,
  "uses": [
    "medicinal use 1",
    "medicinal use 2",
    "medicinal use 3",
    "medicinal use 4",
    "medicinal use 5"
  ],
  "description": "Write a detailed 4-5 line explanation about the plant, its characteristics, importance, and uses."
}}

Rules:
- MUST return at least 5 medicinal uses
- Each use must be short and clear
- Description must be detailed (4–5 lines)
- Do not skip any field
- Do not return empty values
- Do not explain outside JSON
"""

    payload = {
        "model": "llama-3.1-8b-instant",
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.3
    }

    # 🔍 API CALL
    response = requests.post(url, headers=headers, json=payload)

    print("🌐 GROQ STATUS:", response.status_code)
    print("📦 GROQ RAW:", response.text)

    # ❌ If API fails
    if response.status_code != 200:
        return {"error": response.text}

    result = response.json()

    if "choices" not in result:
        return {"error": "Invalid Groq response", "raw": result}

    content = result["choices"][0]["message"]["content"]

    # 🔥 Extract JSON safely
    try:
        return extract_json(content)
    except Exception as e:
        return {
            "error": "JSON parsing failed",
            "raw": content,
            "details": str(e)
        }