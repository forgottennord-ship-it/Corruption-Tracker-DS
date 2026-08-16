"""
Groq API Client for Corruption Tracker DS
Uses the free, fast Groq API with Llama/Mixtral models.
"""

import os
import json
from typing import Dict, List, Optional, Any
from dotenv import load_dotenv

# Try to import the official Groq library
try:
    from groq import Groq
    GROQ_AVAILABLE = True
except ImportError:
    GROQ_AVAILABLE = False
    import requests  # Fallback to direct requests

class GroqClient:
    """Client for the Groq Cloud API"""
    
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        load_dotenv()
        
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        self.base_url = "https://api.groq.com/openai/v1"
        self.default_model = model or "llama-3.3-70b-versatile"  # Fast & capable free model
        
        if not self.api_key:
            raise ValueError("GROQ_API_KEY not found. Set it in your .env file.")
        
        # Initialize official client if available
        if GROQ_AVAILABLE:
            self.client = Groq(api_key=self.api_key)
        else:
            self.client = None
            self.headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
    
    def _make_request(self, messages: List[Dict], model: str, **kwargs) -> Dict:
        """Make API request using either official library or direct HTTP"""
        
        # Official library method (preferred)
        if self.client and GROQ_AVAILABLE:
            response = self.client.chat.completions.create(
                model=model,
                messages=messages,
                **kwargs
            )
            # Convert to dictionary for consistent return format
            return {
                "choices": [{
                    "message": {
                        "content": response.choices[0].message.content
                    }
                }],
                "usage": {
                    "prompt_tokens": response.usage.prompt_tokens,
                    "completion_tokens": response.usage.completion_tokens,
                    "total_tokens": response.usage.total_tokens
                },
                "model": response.model
            }
        
        # Fallback: Direct HTTP request
        else:
            import requests
            payload = {
                "model": model,
                "messages": messages,
                **kwargs
            }
            
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self.headers,
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            return response.json()
    
    def chat(self, 
             messages: List[Dict[str, str]], 
             model: Optional[str] = None,
             temperature: float = 0.7,
             max_tokens: int = 1024,
             **kwargs) -> Dict[str, Any]:
        """Send chat completion request"""
        
        model = model or self.default_model
        return self._make_request(
            messages=messages,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            **kwargs
        )
    
    def quick_chat(self, prompt: str, model: Optional[str] = None) -> str:
        """Quick single-message chat"""
        response = self.chat(
            messages=[{"role": "user", "content": prompt}],
            model=model
        )
        return response["choices"][0]["message"]["content"]
    
    def list_models(self) -> List[str]:
        """List available Groq models"""
        if self.client and GROQ_AVAILABLE:
            models = self.client.models.list()
            return [model.id for model in models.data]
        else:
            # Fallback: Known Groq models (as of latest)
            return [
                "llama3-70b-8192",      # Most capable free model
                "llama3-8b-8192",       # Faster, lighter
                "mixtral-8x7b-32768",   # Good for long context
                "gemma2-9b-it",         # Google's Gemma
            ]
    
    def analyze_corruption(self, contract_data: str) -> Dict[str, Any]:
        """Specialized method for corruption analysis"""
        prompt = f"""As a procurement fraud detection expert, analyze this contract data:

{contract_data}

Provide a structured analysis with:
1. risk_score: A number from 0.0 (low risk) to 1.0 (high risk)
2. red_flags: List of specific potential issues found
3. recommendations: List of actionable steps to verify or mitigate risks
4. confidence: Your confidence in this analysis (0.0 to 1.0)

Format the response as valid JSON only, no additional text.
"""
        
        response = self.chat(
            messages=[{"role": "user", "content": prompt}],
            model="llama3-70b-8192",  # Use most capable model for analysis
            temperature=0.3,  # Low temperature for consistent, structured output
            max_tokens=1000
        )
        
        content = response["choices"][0]["message"]["content"]
        
        # Try to extract and parse JSON
        try:
            import re
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
        except:
            pass
        
        # Fallback if JSON parsing fails
        return {
            "raw_response": content,
            "risk_score": 0.5,
            "red_flags": ["Could not parse structured analysis"],
            "recommendations": ["Review the raw_response field manually"],
            "confidence": 0.5
        }

# Quick test function
def test_client():
    """Test the Groq client"""
    print("🧪 Testing Groq Client...")
    try:
        client = GroqClient()
        
        # Test 1: List models
        models = client.list_models()
        print(f"✅ Available models: {len(models)} found")
        print(f"   Sample: {models[:3]}")
        
        # Test 2: Quick chat (simple test to avoid costs)
        print("Testing quick connection...")
        response = client.quick_chat("Say 'Hello from Groq Corruption Tracker' in one word.")
        print(f"✅ Connection test: {response}")
        
        # Test 3: Check token usage
        test_response = client.chat(
            messages=[{"role": "user", "content": "Test"}],
            max_tokens=5
        )
        if "usage" in test_response:
            print(f"✅ Token tracking active")
        
        return True
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

if __name__ == "__main__":
    test_client()