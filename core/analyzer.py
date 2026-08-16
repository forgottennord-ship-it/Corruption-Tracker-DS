# Replace the entire file with this minimal version:
"""
Simplified analyzer using direct Groq API.
"""

class GroqAnalyzer:
    def __init__(self):
        from groq_client import GroqClient
        self.client = GroqClient()
    
    def analyze(self, text: str) -> dict:
        """Simple analysis using Groq"""
        response = self.client.quick_chat(
            f"Analyze this for corruption risks in one sentence: {text[:500]}"
        )
        return {"analysis": response, "risk_score": 0.5}  # Placeholder