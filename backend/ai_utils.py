from openai import OpenAI
import json

client = OpenAI(api_key="YOUR_API_KEY")

def get_ai_info(name):
    prompt = f"""
    Give information about {name} plant in JSON:
    {{
      "scientific_name": "",
      "uses": [],
      "description": ""
    }}
    """

    res = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[{"role": "user", "content": prompt}]
    )

    return json.loads(res.choices[0].message.content)