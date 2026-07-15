$root = "$env:USERPROFILE\tkpos_web"
$venv = "$root\venv\Scripts\python.exe"
$outLog = "$env:TEMP\serveo_stdout.txt"
$errLog = "$env:TEMP\serveo_stderr.txt"

Write-Host "====================================" -ForegroundColor Cyan
Write-Host "  INICIANDO tkpos_web + Serveo" -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan

# Matar procesos viejos
Get-Process -Name python -ErrorAction SilentlyContinue | Stop-Process -Force
Get-Process -Name ssh -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Seconds 1

Write-Host "`n[1/3] Iniciando Django (Daphne)..." -ForegroundColor Yellow
Start-Process -FilePath $venv -ArgumentList "-m daphne -b 0.0.0.0 -p 8000 pos_project.asgi:application" -WorkingDirectory $root -NoNewWindow
Start-Sleep -Seconds 3

Write-Host "[2/3] Verificando Django..." -ForegroundColor Yellow
for ($i = 0; $i -lt 10; $i++) {
    try { $r = Invoke-WebRequest -Uri "http://127.0.0.1:8000/login/" -UseBasicParsing -TimeoutSec 2; if ($r.StatusCode -eq 200) { Write-Host "  Django OK!" -ForegroundColor Green; break } } catch {}
    Start-Sleep -Seconds 1
}

Write-Host "[3/3] Iniciando tunnel Serveo..." -ForegroundColor Yellow
Remove-Item $outLog -Force -ErrorAction SilentlyContinue
Remove-Item $errLog -Force -ErrorAction SilentlyContinue
$serveo = Start-Process -FilePath "ssh" -ArgumentList "-o ServerAliveInterval=30 -R 80:127.0.0.1:8000 serveo.net" -WorkingDirectory $root -PassThru -RedirectStandardOutput $outLog -RedirectStandardError $errLog

$url = ""
for ($i = 0; $i -lt 45; $i++) {
    Start-Sleep -Seconds 1
    if (Test-Path $outLog) {
        $content = Get-Content $outLog -Raw -ErrorAction SilentlyContinue
        if ($content -match "(https://[a-zA-Z0-9-]+\.serveousercontent\.com)") {
            $url = $matches[1]
            break
        }
    }
}

if (-not $url) {
    Write-Host "`nERROR: No se obtuvo URL del tunel." -ForegroundColor Red
    if (Test-Path $outLog) { Write-Host "--- stdout ---"; Get-Content $outLog }
    if (Test-Path $errLog) { Write-Host "--- stderr ---"; Get-Content $errLog }
    Write-Host "`nPresiona ENTER para salir..." -ForegroundColor Yellow
    pause
    exit 1
}

Write-Host "`n========================================" -ForegroundColor Green
Write-Host "  SERVIDOR LISTO!" -ForegroundColor Green
Write-Host "  URL: $url" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "En el celular, abre la app, toca RECONECTAR"
Write-Host "y escribe SOLO esto:" -ForegroundColor White
Write-Host "  $($url -replace '^https://', '')" -ForegroundColor Magenta
Write-Host ""
Write-Host "Para DETENER: cierra esta ventana o presiona Ctrl+C"
Write-Host ""

pause
