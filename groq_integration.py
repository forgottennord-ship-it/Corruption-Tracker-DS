"""
Groq Integration for Corruption Tracker DS
Replace deepseek_integration.py with this version.
"""

import sys
from pathlib import Path

# Add the current directory to path
sys.path.append(str(Path(__file__).parent))

try:
    from groq_client import GroqClient
    
    # Initialize global client
    _groq_client = None
    
    def get_groq_client() -> GroqClient:
        """Get or create Groq client (singleton pattern)"""
        global _groq_client
        if _groq_client is None:
            _groq_client = GroqClient()
        return _groq_client
    
    def analyze_with_ai(contract_text: str) -> dict:
        """Analyze contract text using Groq"""
        client = get_groq_client()
        return client.analyze_corruption(contract_text)
    
    def query_regulations(question: str) -> str:
        """Query UK regulations knowledge"""
        client = get_groq_client()
        
        prompt = f"""You are a UK procurement regulations expert. 
        Answer this question based on UK procurement laws and regulations.
        
        Question: {question}
        
        Provide a concise, accurate answer citing relevant regulations if possible.
        Focus on the Public Contracts Regulations 2015 and recent case law.
        """
        
        return client.quick_chat(prompt)
    
    # Aliases for backward compatibility
    get_deepseek_client = get_groq_client
    analyze_with_deepseek = analyze_with_ai
    
    print("✅ Groq integration loaded for Corruption Tracker")
    
except ImportError as e:
    print(f"⚠️  Groq integration not available: {e}")
    
    # Fallback functions
    def get_groq_client():
        raise ImportError("Groq client not installed. Install: pip install groq")
    
    def analyze_with_ai(contract_text: str):
        return {"error": "Groq not configured", "risk_score": 0.5}
    
    def query_regulations(question: str):
        return "Groq integration not configured."