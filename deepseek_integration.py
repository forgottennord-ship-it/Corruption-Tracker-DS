"""
Integration for Corruption Tracker DS
Add this to your utils/ or create as utils/deepseek_integration.py
"""

import sys
from pathlib import Path

# Add the current directory to path to import deepseek_client
sys.path.append(str(Path(__file__).parent))

try:
    from deepseek_client import DeepSeekClient
    
    # Initialize global client
    _ds_client = None
    
    def get_deepseek_client() -> DeepSeekClient:
        """Get or create DeepSeek client (singleton pattern)"""
        global _ds_client
        if _ds_client is None:
            _ds_client = DeepSeekClient()
        return _ds_client
    
    def analyze_with_deepseek(contract_text: str) -> dict:
        """Analyze contract text using DeepSeek"""
        client = get_deepseek_client()
        return client.analyze_corruption(contract_text)
    
    def query_regulations(question: str) -> str:
        """Query UK regulations knowledge"""
        client = get_deepseek_client()
        
        prompt = f"""You are a UK procurement regulations expert. 
        Answer this question based on UK procurement laws and regulations:
        
        Question: {question}
        
        Provide a concise, accurate answer citing relevant regulations if possible.
        """
        
        return client.quick_chat(prompt)
    
    print("✅ DeepSeek integration loaded for Corruption Tracker")
    
except ImportError as e:
    print(f"⚠️  DeepSeek integration not available: {e}")
    
    # Fallback functions
    def get_deepseek_client():
        raise ImportError("DeepSeek client not installed. Run setup_ds_direct.ps1")
    
    def analyze_with_deepseek(contract_text: str):
        return {"error": "DeepSeek not configured", "risk_score": 0.5}
    
    def query_regulations(question: str):
        return "DeepSeek integration not configured. Please run setup."
