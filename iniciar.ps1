Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
cd "$PSScriptRoot"

# Mata procesos previos de Daphne
Get-CimInstance Win32_Process -Filter "Name='python.exe'" -ErrorAction SilentlyContinue | Where-Object {
    $_.CommandLine -match "daphne"
} | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
Start-Sleep -Seconds 1

& ".\venv\Scripts\Activate.ps1"
python -m daphne -p 8000 pos_project.asgi:application
Read-Host "Presiona Enter para salir"