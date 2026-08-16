"""
DeepSeek API Client for Corruption Tracker DS
Direct HTTP implementation (like Groq API)
"""

import os
import json
import requests
from typing import Dict, List, Optional, Any
from dotenv import load_dotenv

class DeepSeekClient:
    """Simple DeepSeek API client using direct HTTP requests"""
    
    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None):
        load_dotenv()
        
        self.api_key = api_key or os.getenv("DEEPSEEK_API_KEY")
        self.base_url = base_url or os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
        
        if not self.api_key:
            raise ValueError("DEEPSEEK_API_KEY not found. Set it in .env file")
        
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    def chat(self, 
             messages: List[Dict[str, str]], 
             model: str = "deepseek-chat",
             temperature: float = 0.7,
             max_tokens: int = 1000,
             stream: bool = False) -> Dict[str, Any]:
        """Send chat completion request"""
        
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": stream
        }
        
        response = requests.post(
            f"{self.base_url}/v1/chat/completions",
            headers=self.headers,
            json=payload,
            timeout=30
        )
        response.raise_for_status()
        return response.json()
    
    def quick_chat(self, prompt: str, model: str = "deepseek-chat") -> str:
        """Quick single-message chat"""
        response = self.chat(
            messages=[{"role": "user", "content": prompt}],
            model=model
        )
        return response["choices"][0]["message"]["content"]
    
    def list_models(self) -> List[str]:
        """List available models"""
        response = requests.get(
            f"{self.base_url}/v1/models",
            headers=self.headers,
            timeout=10
        )
        response.raise_for_status()
        data = response.json()
        return [model["id"] for model in data["data"]]
    
    def analyze_corruption(self, contract_data: str) -> Dict[str, Any]:
        """Specialized method for corruption analysis"""
        prompt = f"""Analyze this contract data for potential corruption indicators:
        
        {contract_data}
        
        Provide analysis in JSON format with:
        1. risk_score (0-1)
        2. red_flags (list)
        3. recommendations (list)
        4. confidence (0-1)
        """
        
        response = self.chat(
            messages=[{"role": "user", "content": prompt}],
            model="deepseek-chat",
            temperature=0.3  # Lower temp for more consistent analysis
        )
        
        # Try to parse JSON from response
        content = response["choices"][0]["message"]["content"]
        try:
            # Find JSON in the response
            import re
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            else:
                return {"raw_response": content}
        except:
            return {"raw_response": content}

# Quick test function
def test_client():
    """Test the DeepSeek client"""
    print("🧪 Testing DeepSeek Client...")
    try:
        client = DeepSeekClient()
        
        # Test 1: List models
        models = client.list_models()
        print(f"✅ Available models: {len(models)} found")
        print(f"   Sample: {models[:3]}")
        
        # Test 2: Quick chat
        response = client.quick_chat("Say 'Hello from Corruption Tracker'")
        print(f"✅ Chat test: {response[:50]}...")
        
        return True
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

if __name__ == "__main__":
    test_client()
