"""
Ollama Integration for Corruption Tracker DS
Uses local Qwen 2.5 7B via Ollama.
"""

import requests

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
MODEL = "qwen2.5:7b-instruct"

def analyze_with_ai(contract_text: str) -> dict:
    """Analyse contract text using local Qwen 2.5 7B"""
    prompt = f"""You are a UK procurement auditor. Analyse this contract for corruption indicators:

{contract_text[:3000]}

Identify:
1. Red flags (single-source, inflated pricing, vague terms)
2. Risk score (0.0 to 1.0)
3. Recommendations

Be concise and factual."""

    try:
        response = requests.post(OLLAMA_URL, json={
            "model": MODEL,
            "prompt": prompt,
            "stream": False,
        }, timeout=120)

        result = response.json()
        return {
            "analysis": result.get("response", "No analysis available"),
            "risk_score": 0.5,
            "model": MODEL,
        }
    except Exception as e:
        return {"error": str(e), "risk_score": 0.5}


def query_regulations(question: str) -> str:
    """Query UK regulations using local Qwen 2.5 7B"""
    prompt = f"""You are a UK procurement regulations expert.
Answer this question based on UK procurement laws (PCR 2015, Procurement Act 2023).

Question: {question}"""

    try:
        response = requests.post(OLLAMA_URL, json={
            "model": MODEL,
            "prompt": prompt,
            "stream": False,
        }, timeout=120)

        result = response.json()
        return result.get("response", "No answer available")
    except Exception as e:
        return f"Error querying regulations: {e}"
