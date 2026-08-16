# Simple DeepSeek Test Script
Write-Host "🧪 Testing DeepSeek Integration..." -ForegroundColor Cyan

# Load .env file
if (Test-Path ".env") {
    $envFile = Get-Content ".env"
    foreach ($line in $envFile) {
        if ($line -match "DEEPSEEK_API_KEY=(.+)") {
            $env:DEEPSEEK_API_KEY = $matches[1].Trim('"')
            Write-Host "✅ Loaded API key" -ForegroundColor Green
            break
        }
    }
}

if (-not $env:DEEPSEEK_API_KEY) {
    Write-Host "❌ API key not found in .env" -ForegroundColor Red
    exit 1
}

# Run the Python test
python deepseek_client.py