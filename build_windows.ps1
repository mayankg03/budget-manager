# =====================================================================
# Budget Manager: Windows Standalone Executable Build Script
# =====================================================================

Write-Host ">>> Initializing Windows Compilation Environment..." -ForegroundColor Cyan

# 1. Check and activate virtual environment
if (Test-Path ".\.venv\Scripts\Activate.ps1") {
    Write-Host ">>> Activating virtual environment (.venv)..." -ForegroundColor Cyan
    & ".\.venv\Scripts\Activate.ps1"
} else {
    Write-Host ">>> Virtual environment not detected. Creating .venv..." -ForegroundColor Yellow
    python -m venv .venv
    & ".\.venv\Scripts\Activate.ps1"
}

# 2. Verify dependencies and PyInstaller
Write-Host ">>> Installing runtime dependencies and PyInstaller..." -ForegroundColor Cyan
pip install -r requirements.txt --quiet
pip install pyinstaller --quiet

# 3. Compile standalone desktop executable
Write-Host ">>> Bundling standalone executable with Flet Pack..." -ForegroundColor Cyan
flet pack app/main.py `
    --name "BudgetManager" `
    --add-data "app;app"

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n========================================================" -ForegroundColor Green
    Write-Host " [SUCCESS] Windows Executable Compiled Successfully!" -ForegroundColor Green
    Write-Host " Binary Location: .\dist\BudgetManager.exe" -ForegroundColor Green
    Write-Host " You can run or distribute this single .exe file." -ForegroundColor Green
    Write-Host "========================================================`n" -ForegroundColor Green
} else {
    Write-Host "`n[ERROR] Build process failed. Check the console logs above." -ForegroundColor Red
}
