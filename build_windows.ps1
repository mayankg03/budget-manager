Write-Host ">>> Initializing Windows Compilation Environment..." -ForegroundColor Cyan

if (Test-Path ".\.venv2\Scripts\Activate.ps1") {
    & ".\.venv2\Scripts\Activate.ps1"
} elseif (Test-Path ".\.venv\Scripts\Activate.ps1") {
    & ".\.venv\Scripts\Activate.ps1"
} else {
    Write-Host ">>> Virtual environment not detected. Creating .venv2..." -ForegroundColor Yellow
    python -m venv .venv2
    & ".\.venv2\Scripts\Activate.ps1"
}

Write-Host ">>> Installing runtime dependencies and PyInstaller..." -ForegroundColor Cyan
pip install -r requirements.txt --quiet
pip install pyinstaller --quiet

Write-Host ">>> Bundling standalone executable with Flet Pack..." -ForegroundColor Cyan
flet pack app/main.py `
    --name "BudgetManager" `
    --add-data "app;app"

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n========================================================" -ForegroundColor Green
    Write-Host " [SUCCESS] Windows Executable Compiled Successfully!" -ForegroundColor Green
    Write-Host " Binary Location: .\dist\BudgetManager.exe" -ForegroundColor Green
    Write-Host "========================================================`n" -ForegroundColor Green
} else {
    Write-Host "`n[ERROR] Build process failed. Check the console logs above." -ForegroundColor Red
}
