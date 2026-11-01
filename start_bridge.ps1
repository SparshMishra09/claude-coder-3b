# Start the Claude Code Anthropic-to-Ollama Bridge
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host " 🚀 Starting Anthropic-to-Ollama Bridge on Port 8000" -ForegroundColor Green
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "Connecting to local Ollama on http://127.0.0.1:11434..." -ForegroundColor Yellow

$env:PYTHONPATH = "$PSScriptRoot;$PSScriptRoot\bridge"
python -m uvicorn claude_bridge:app --app-dir "$PSScriptRoot\bridge" --host 127.0.0.1 --port 8000
