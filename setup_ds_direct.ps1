# DeepSeek Direct API Setup for Corruption Tracker (PowerShell)
# Uses direct API calls like you would with Groq

Write-Host "🔧 Setting up DeepSeek API (Direct HTTP)..." -ForegroundColor Cyan

# Check .env exists
if (-not (Test-Path ".env")) {
    Write-Host "❌ Error: .env file not found!" -ForegroundColor Red
    @"
# Create .env file with:
DEEPSEEK_API_KEY=your_key_here
DEEPSEEK_BASE_URL=https://api.deepseek.com
"@ | Out-File ".env.example"
    Write-Host "✅ Created .env.example template" -ForegroundColor Yellow
    exit 1
}

# Load API key
$envContent = Get-Content ".env"
$apiKey = $null
$baseUrl = "https://api.deepseek.com"

foreach ($line in $envContent) {
    if ($line -match "^DEEPSEEK_API_KEY=(.+)") {
        $apiKey = $matches[1].Trim('"').Trim()
    }
    if ($line -match "^DEEPSEEK_BASE_URL=(.+)") {
        $baseUrl = $matches[1].Trim('"').Trim()
    }
}

if (-not $apiKey) {
    Write-Host "❌ Error: DEEPSEEK_API_KEY not found in .env" -ForegroundColor Red
    exit 1
}

Write-Host "✅ Found API key (length: $($apiKey.Length) chars)" -ForegroundColor Green
Write-Host "✅ Base URL: $baseUrl" -ForegroundColor Green

# Install minimal requirements
Write-Host "`n📦 Installing required packages..." -ForegroundColor Yellow
pip install requests python-dotenv --upgrade

# Test API connection directly
Write-Host "`n🧪 Testing API connection..." -ForegroundColor Cyan

$testScript = @"
import requests
import json
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("DEEPSEEK_API_KEY")
base_url = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")

if not api_key:
    print("❌ No API key found")
    exit(1)

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

# Test 1: List available models
print("1. Listing available models...")
try:
    response = requests.get(f"{base_url}/v1/models", headers=headers, timeout=10)
    if response.status_code == 200:
        models = response.json()
        print(f"   ✅ Success! Found {len(models['data'])} models")
        for model in models['data'][:3]:  # Show first 3
            print(f"   - {model['id']}")
    else:
        print(f"   ❌ Failed: {response.status_code} - {response.text}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# Test 2: Simple chat completion
print("\n2. Testing chat completion...")
payload = {
    "model": "deepseek-chat",
    "messages": [
        {"role": "user", "content": "Say 'API test successful' in one word"}
    ],
    "max_tokens": 10,
    "temperature": 0.7
}

try:
    response = requests.post(
        f"{base_url}/v1/chat/completions",
        headers=headers,
        json=payload,
        timeout=15
    )
    
    if response.status_code == 200:
        result = response.json()
        message = result["choices"][0]["message"]["content"].strip()
        print(f"   ✅ Response: {message}")
        print(f"   Model: {result['model']}")
        print(f"   Tokens: {result['usage']['total_tokens']}")
    else:
        print(f"   ❌ Failed: {response.status_code}")
        print(f"   Error: {response.text}")
except Exception as e:
    print(f"   ❌ Error: {e}")
"@

$testScript | python

# Create Python client
Write-Host "`n📁 Creating DeepSeek client for your project..." -ForegroundColor Yellow

$clientPy = @"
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
"@

Set-Content -Path "deepseek_client.py" -Value $clientPy
Write-Host "✅ Created deepseek_client.py" -ForegroundColor Green

# Create PowerShell wrapper
Write-Host "`n📜 Creating PowerShell wrapper..." -ForegroundColor Yellow

$wrapperPs1 = @"
# DeepSeek PowerShell Wrapper
# Usage: .\deepseek.ps1 -Prompt "Your question" -Model deepseek-chat

param(
    [Parameter(Mandatory=$false)]
    [string]$Prompt,
    
    [Parameter(Mandatory=$false)]
    [string]$Model = "deepseek-chat",
    
    [Parameter(Mandatory=$false)]
    [int]$MaxTokens = 1000,
    
    [switch]$ListModels,
    [switch]$Test,
    [switch]$Help
)

if ($Help) {
    Write-Host "DeepSeek API Wrapper (Direct HTTP)" -ForegroundColor Cyan
    Write-Host "=====================================" -ForegroundColor Cyan
    Write-Host "Usage:" -ForegroundColor White
    Write-Host "  .\deepseek.ps1 -Prompt 'Your question'" -ForegroundColor Gray
    Write-Host "  .\deepseek.ps1 -Prompt 'Hello' -Model deepseek-chat -MaxTokens 500" -ForegroundColor Gray
    Write-Host "  .\deepseek.ps1 -ListModels" -ForegroundColor Gray
    Write-Host "  .\deepseek.ps1 -Test" -ForegroundColor Gray
    exit 0
}

# Load environment
if (Test-Path ".env") {
    Get-Content ".env" | ForEach-Object {
        if ($_ -match "^\s*([^=]+)=(.*)") {
            $key = $matches[1].Trim()
            $value = $matches[2].Trim('"').Trim()
            [Environment]::SetEnvironmentVariable($key, $value, "Process")
        }
    }
}

if (-not $env:DEEPSEEK_API_KEY) {
    Write-Host "❌ DEEPSEEK_API_KEY not found in .env" -ForegroundColor Red
    Write-Host "   Add to .env: DEEPSEEK_API_KEY=your_key_here" -ForegroundColor Yellow
    exit 1
}

if ($ListModels) {
    Write-Host "📋 Fetching available models..." -ForegroundColor Cyan
    $pythonCode = @'
import requests
import os
url = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com") + "/v1/models"
headers = {"Authorization": f"Bearer {os.environ['DEEPSEEK_API_KEY']}"}
try:
    response = requests.get(url, headers=headers, timeout=10)
    if response.status_code == 200:
        models = response.json()["data"]
        print(f"Found {len(models)} models:")
        for model in models:
            print(f"  • {model['id']}")
    else:
        print(f"Error: {response.status_code} - {response.text}")
except Exception as e:
    print(f"Error: {e}")
'@
    $pythonCode | python
    exit 0
}

if ($Test) {
    Write-Host "🧪 Running integration test..." -ForegroundColor Cyan
    python deepseek_client.py
    exit 0
}

if ($Prompt) {
    Write-Host "🤖 DeepSeek Response:" -ForegroundColor Cyan
    Write-Host ("─" * 50) -ForegroundColor DarkGray
    
    $pythonCode = @'
import requests
import os
import json

api_key = os.environ["DEEPSEEK_API_KEY"]
base_url = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

payload = {
    "model": "$Model",
    "messages": [{"role": "user", "content": "$Prompt"}],
    "max_tokens": $MaxTokens,
    "temperature": 0.7
}

try:
    response = requests.post(
        f"{base_url}/v1/chat/completions",
        headers=headers,
        json=payload,
        timeout=30
    )
    
    if response.status_code == 200:
        result = response.json()
        print(result["choices"][0]["message"]["content"])
        
        # Show token usage
        print("\n" + "─" * 30)
        usage = result["usage"]
        print(f"Tokens: {usage['prompt_tokens']} prompt + {usage['completion_tokens']} completion = {usage['total_tokens']} total")
        print(f"Model: {result['model']}")
    else:
        print(f"❌ Error {response.status_code}: {response.text}")
except Exception as e:
    print(f"❌ Request failed: {e}")
'@ -replace '\$Model', $Model -replace '\$Prompt', $Prompt -replace '\$MaxTokens', $MaxTokens.ToString()
    
    $pythonCode | python
    exit 0
}

# No parameters, show help
Write-Host "ℹ️  No parameters provided. Use -Help for usage." -ForegroundColor Yellow
.\deepseek.ps1 -Help
"@

Set-Content -Path "deepseek.ps1" -Value $wrapperPs1
Write-Host "✅ Created deepseek.ps1 wrapper" -ForegroundColor Green

# Create integration for your corruption tracker
Write-Host "`n🔗 Creating project integration..." -ForegroundColor Yellow

$integrationPy = @"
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
"@

Set-Content -Path "deepseek_integration.py" -Value $integrationPy
Write-Host "✅ Created deepseek_integration.py" -ForegroundColor Green

# Create example usage
$examplePy = @"
# Example: How to use DeepSeek in your corruption tracker

from deepseek_integration import (
    get_deepseek_client, 
    analyze_with_deepseek,
    query_regulations
)

# Example 1: Direct client usage
print("Example 1: Direct client usage")
client = get_deepseek_client()

# Quick analysis
contract_data = "Contract for construction worth £5M awarded without tender process"
analysis = analyze_with_deepseek(contract_data)
print(f"Contract analysis: {analysis}")

# Example 2: Regulations query
print("\nExample 2: Regulations query")
answer = query_regulations("What are the rules for single-source contracts in UK?")
print(f"Regulations answer: {answer[:200]}...")

# Example 3: Batch analysis
print("\nExample 3: Batch analysis (simulated)")
contracts = [
    "£10M IT contract, competitive tender, 3 bidders",
    "£2M consultancy, direct award, family connection",
    "£500k services, framework agreement, proper process"
]

for i, contract in enumerate(contracts, 1):
    result = analyze_with_deepseek(contract)
    risk = result.get('risk_score', 0.5)
    print(f"Contract {i}: Risk score = {risk:.2f}")
"@

Set-Content -Path "example_usage.py" -Value $examplePy
Write-Host "✅ Created example_usage.py" -ForegroundColor Green

Write-Host "`n" + "="*60 -ForegroundColor Cyan
Write-Host "🎉 DEEPSEEK API SETUP COMPLETE!" -ForegroundColor Green
Write-Host "="*60 -ForegroundColor Cyan

Write-Host "`n📋 Available commands:" -ForegroundColor White
Write-Host "  .\deepseek.ps1 -Test              # Test connection" -ForegroundColor Gray
Write-Host "  .\deepseek.ps1 -ListModels        # List available models" -ForegroundColor Gray
Write-Host "  .\deepseek.ps1 -Prompt 'Hello'    # Chat with DeepSeek" -ForegroundColor Gray
Write-Host "  python example_usage.py           # Test integration" -ForegroundColor Gray

Write-Host "`n🔗 Integration files created:" -ForegroundColor White
Write-Host "  • deepseek_client.py          # Core API client" -ForegroundColor Gray
Write-Host "  • deepseek_integration.py     # Project integration" -ForegroundColor Gray
Write-Host "  • deepseek.ps1                # PowerShell wrapper" -ForegroundColor Gray

Write-Host "`n🚀 Next steps:" -ForegroundColor Yellow
Write-Host "1. Test the API: .\deepseek.ps1 -Test" -ForegroundColor White
Write-Host "2. Try a query: .\deepseek.ps1 -Prompt 'What is corruption detection?'" -ForegroundColor White
Write-Host "3. Integrate with your HTML dashboard by importing deepseek_integration.py" -ForegroundColor White

Write-Host "`n⚠️  IMPORTANT: Your .env file should contain:" -ForegroundColor Yellow
Write-Host "   DEEPSEEK_API_KEY=your_actual_key_here" -ForegroundColor White
Write-Host "   Optional: DEEPSEEK_BASE_URL=https://api.deepseek.com" -ForegroundColor Gray