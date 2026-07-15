Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "  CONFIGURAR POSTGRESQL + REDIS" -ForegroundColor Cyan
Write-Host "  para tkpos_web multiusuario" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan

Write-Host "`nPASO 1: PostgreSQL" -ForegroundColor Yellow
Write-Host "  Descarga e instala PostgreSQL desde:" -ForegroundColor White
Write-Host "  https://www.postgresql.org/download/windows/" -ForegroundColor Cyan
Write-Host "  Durante la instalacion, recuerda la contrasena de 'postgres'." -ForegroundColor White
Write-Host "`n  Despues de instalar, ejecuta este script para crear la BD." -ForegroundColor White

$pgPassword = Read-Host "`nIngresa la contrasena de PostgreSQL (postgres)"
$pgBin = "$env:ProgramFiles\PostgreSQL\17\bin"
if (-not (Test-Path $pgBin)) {
    $pgBin = "$env:ProgramFiles\PostgreSQL\16\bin"
}
if (-not (Test-Path $pgBin)) {
    Write-Host "No se encuentra PostgreSQL. Revisa la carpeta de instalacion." -ForegroundColor Red
    exit 1
}

$env:Path = "$pgBin;$env:Path"
$env:PGPASSWORD = $pgPassword

Write-Host "`nCreando base de datos tkpos_db..." -ForegroundColor Yellow
try {
    $result = & "$pgBin\psql.exe" -U postgres -c "CREATE USER tkpos WITH PASSWORD 'tkpos_pass';" 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  Usuario tkpos creado" -ForegroundColor Green
    } elseif ($result -match 'already exists') {
        Write-Host "  Usuario tkpos ya existe" -ForegroundColor DarkYellow
    } else {
        Write-Host "  Error creando usuario: $result" -ForegroundColor Red
    }
    
    $result2 = & "$pgBin\psql.exe" -U postgres -c "CREATE DATABASE tkpos_db OWNER tkpos;" 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  Base de datos tkpos_db creada" -ForegroundColor Green
    } elseif ($result2 -match 'already exists') {
        Write-Host "  BD tkpos_db ya existe" -ForegroundColor DarkYellow
    } else {
        Write-Host "  Error creando BD: $result2" -ForegroundColor Red
    }
    
    & "$pgBin\psql.exe" -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE tkpos_db TO tkpos;" 2>&1 | Out-Null
} catch {
    Write-Host "Error al conectar con PostgreSQL: $_" -ForegroundColor Red
    Write-Host "Asegurate de que el servicio de PostgreSQL este corriendo." -ForegroundColor Red
    exit 1
}
Remove-Item Env:\PGPASSWORD -ErrorAction SilentlyContinue

Write-Host "`nPASO 2: Redis (elegir una opcion)" -ForegroundColor Yellow
Write-Host "  Opcion A: Usar WSL (recomendado)" -ForegroundColor Green
Write-Host "    wsl --install -d Ubuntu" -ForegroundColor White
Write-Host "    sudo apt update && sudo apt install redis -y" -ForegroundColor White
Write-Host "    sudo service redis-server start" -ForegroundColor White
Write-Host "`n  Opcion B: Memurai (Redis para Windows nativo)" -ForegroundColor Green
Write-Host "    Descargar: https://www.memurai.com/get-started" -ForegroundColor White
Write-Host "    Instalar como servicio de Windows" -ForegroundColor White
Write-Host "`n  Opcion C: Redis portable (microsoftarchive)" -ForegroundColor Green
Write-Host "    Descargar: https://github.com/microsoftarchive/redis/releases" -ForegroundColor White
Write-Host "    Extraer y ejecutar redis-server.exe" -ForegroundColor White

Write-Host "`nPASO 3: Configurar .env" -ForegroundColor Yellow
Write-Host "  Edita el archivo .env y descomenta las lineas:" -ForegroundColor White
Write-Host "    DATABASE_URL=postgres://postgres:TU_PASSWORD@localhost:5432/tkpos_db" -ForegroundColor Cyan
Write-Host "    REDIS_URL=redis://localhost:6379/0" -ForegroundColor Cyan

Write-Host "`nPASO 4: Migrar BD y crear superusuario" -ForegroundColor Yellow
Write-Host "  .\venv\Scripts\activate" -ForegroundColor White
Write-Host "  python manage.py migrate" -ForegroundColor White
Write-Host "  python manage.py createsuperuser" -ForegroundColor White

Write-Host "`nPASO 5: Iniciar servidor con WebSockets" -ForegroundColor Yellow
Write-Host "  .\venv\Scripts\activate" -ForegroundColor White
Write-Host "  python -m daphne -b 0.0.0.0 -p 8000 pos_project.asgi:application" -ForegroundColor White

Write-Host "`nHecho!" -ForegroundColor Green
