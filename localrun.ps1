$ErrorActionPreference = "Stop"
$RepoRoot = $PSScriptRoot
Set-Location $RepoRoot

Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "  ShopEasy GenAI 201 - Self-Learning Portal Bootstrapper" -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan

# 1. Resolve compatible Python interpreter (3.11 - 3.13)
function Resolve-CompatiblePython {
    if (Get-Command py -ErrorAction SilentlyContinue) {
        foreach ($ver in @("3.11", "3.12", "3.13")) {
            & py "-$ver" -c "import sys" 2>$null
            if ($LASTEXITCODE -eq 0) {
                return @{ Cmd = "py"; Args = @("-$ver"); Ver = $ver }
            }
        }
    }
    if (Get-Command python -ErrorAction SilentlyContinue) {
        $pyVer = (& python -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')").Trim()
        if ($pyVer -in @("3.11", "3.12", "3.13")) {
            return @{ Cmd = "python"; Args = @(); Ver = $pyVer }
        }
        Write-Error "Found Python $pyVer, which is unsupported by AI dependencies. Install Python 3.11: winget install -e --id Python.Python.3.11 (then open a New PowerShell window)."
    }
    Write-Error "Python 3.11-3.13 not found on PATH. Install Python 3.11: winget install -e --id Python.Python.3.11 (then open a New PowerShell window)."
}

$PyInfo = Resolve-CompatiblePython
Write-Host "[0/5] Using Python $($PyInfo.Ver) ($($PyInfo.Cmd) $($PyInfo.Args -join ' '))" -ForegroundColor Gray

# 2. Validate or recreate .venv
$VenvPython = Join-Path $RepoRoot ".venv\Scripts\python.exe"
if (Test-Path $VenvPython) {
    $venvVer = (& $VenvPython -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')" 2>$null)
    if ($LASTEXITCODE -ne 0 -or ($venvVer.Trim() -notin @("3.11", "3.12", "3.13"))) {
        Write-Host "      Removing incompatible or broken .venv (Python $venvVer)..." -ForegroundColor Yellow
        Remove-Item -Recurse -Force (Join-Path $RepoRoot ".venv")
    }
}

if (-not (Test-Path $VenvPython)) {
    Write-Host "[1/5] Creating virtual environment (.venv) with Python $($PyInfo.Ver)..." -ForegroundColor Yellow
    & $PyInfo.Cmd @($PyInfo.Args) -m venv .venv
    if ($LASTEXITCODE -ne 0) { Write-Error "Failed to create .venv." }
}

# 3. Install dependencies and editable `labs` package (fail fast on error)
Write-Host "[2/5] Installing Python dependencies and editable 'labs' package..." -ForegroundColor Yellow
& $VenvPython -m pip install --upgrade pip -q
& $VenvPython -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { Write-Error "pip install -r requirements.txt failed." }

& $VenvPython -m pip install --no-deps -e . -q
if ($LASTEXITCODE -ne 0) { Write-Error "Editable install of 'labs' failed." }

# 4. Verify Local Ollama Service and Default Model
Write-Host "[3/5] Checking local Ollama service (http://127.0.0.1:11434)..." -ForegroundColor Yellow
if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) {
    Write-Warning "Ollama CLI not found on PATH. Install via: irm https://ollama.com/install.ps1 | iex"
} else {
    try {
        $null = Invoke-RestMethod -Uri "http://127.0.0.1:11434/api/tags" -TimeoutSec 2
    } catch {
        Write-Host "      Starting background 'ollama serve'..." -ForegroundColor Gray
        Start-Process -FilePath "ollama" -ArgumentList "serve" -WindowStyle Hidden
        Start-Sleep -Seconds 3
    }
    $ModelsJson = Invoke-RestMethod -Uri "http://127.0.0.1:11434/api/tags" -TimeoutSec 3
    $InstalledNames = @($ModelsJson.models | ForEach-Object { $_.name })
    if ($InstalledNames -notcontains "qwen2.5-coder:1.5b") {
        Write-Host "      Pulling default model 'qwen2.5-coder:1.5b'..." -ForegroundColor Yellow
        ollama pull qwen2.5-coder:1.5b
    }
}

function Test-LocalPort([int]$Port) {
    $client = New-Object System.Net.Sockets.TcpClient
    try {
        $client.Connect("127.0.0.1", $Port)
        $client.Close()
        return $true
    } catch {
        return $false
    }
}

# 5. Start Arize Phoenix (6008) and Offline Dev Tutor UI (7860)
Write-Host "[4/5] Starting Arize Phoenix (6008) and Offline Dev Tutor UI (7860)..." -ForegroundColor Yellow
if (-not (Test-LocalPort 6008)) {
    Start-Process -FilePath $VenvPython -ArgumentList "-m phoenix.server.main serve --port 6008" -WindowStyle Hidden
    Start-Sleep -Seconds 2
}
if (-not (Test-LocalPort 7860)) {
    Start-Process -FilePath $VenvPython -ArgumentList "-m labs.dev_tutor_ui" -WindowStyle Hidden
    Start-Sleep -Seconds 2
}

Write-Host "[5/5] Launching JupyterLab Training Workspace (http://127.0.0.1:8888/lab)..." -ForegroundColor Green
Write-Host "      - Training Notebooks : http://127.0.0.1:8888/lab" -ForegroundColor Green
Write-Host "      - Offline Dev Tutor  : http://127.0.0.1:7860" -ForegroundColor Green
Write-Host "      - Arize Phoenix UI   : http://127.0.0.1:6008" -ForegroundColor Green
Write-Host "      (Press Ctrl+C in this window to stop the portal)" -ForegroundColor Gray

& $VenvPython -m jupyter lab --ServerApp.root_dir="notebooks_beginner" --ServerApp.ip="127.0.0.1" --ServerApp.port=8888 --ServerApp.open_browser=True
