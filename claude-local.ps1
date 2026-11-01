# Claude Code Local Runner
# Routes Claude Code CLI to your local fine-tuned 3B model via the Ollama Bridge

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host " [OK] Launching Claude Code with Local 3B GPU Model" -ForegroundColor Green
Write-Host "==========================================================" -ForegroundColor Cyan

# Set Anthropic endpoint to our local bridge
$env:ANTHROPIC_BASE_URL = "http://127.0.0.1:8000"
$env:ANTHROPIC_API_KEY = "local-dev-key"

# Verify bridge is running, auto-start if needed
try {
    $health = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/hello" -TimeoutSec 2 -ErrorAction Stop
    Write-Host "Bridge Status: Connected" -ForegroundColor Green
} catch {
    Write-Host "[*] Starting local bridge in background..." -ForegroundColor Yellow
    Start-Process -FilePath "python" -ArgumentList "-m uvicorn claude_bridge:app --app-dir `"$PSScriptRoot\bridge`" --host 127.0.0.1 --port 8000" -WindowStyle Hidden
    Start-Sleep -Seconds 2
}

$targetModel = "hisparshmishra1/claude-coder-1.5b"
$claudeExe = "$env:APPDATA\npm\node_modules\@anthropic-ai\claude-code\bin\claude.exe"
if (-not (Test-Path $claudeExe)) {
    $claudeExe = "claude"
}

if ($args.Count -eq 0) {
    & $claudeExe --model $targetModel
} elseif ($args[0].StartsWith("-")) {
    & $claudeExe --model $targetModel @args
} else {
    # If the user passed a plain prompt string without -p, automatically supply -p
    $userPrompt = $args -join ' '
    & $claudeExe --model $targetModel -p $userPrompt
}
