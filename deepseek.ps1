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
        $line = $_
        if ($line -match "^\s*([^=]+)=(.*)") {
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
'@
    
    # Replace the variables
    $pythonCode = $pythonCode -replace '\$Model', $Model -replace '\$Prompt', $Prompt -replace '\$MaxTokens', $MaxTokens.ToString()
    
    $pythonCode | python
    exit 0
}

# No parameters, show help
Write-Host "ℹ️  No parameters provided. Use -Help for usage." -ForegroundColor Yellow
.\deepseek.ps1 -Help