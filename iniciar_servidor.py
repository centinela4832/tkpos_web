import subprocess, sys, os, time, re, signal, atexit, threading

root = os.path.dirname(os.path.abspath(__file__))
venv_python = os.path.join(root, 'venv', 'Scripts', 'python.exe')
processes = []

def cleanup():
    for p in processes:
        try: p.terminate()
        except: pass
atexit.register(cleanup)

# Kill stale servers (solo ssh, no python para no suicidarnos)
os.system('taskkill /f /im ssh.exe 2>nul')
time.sleep(1)

# 1. Start Django (Daphne for WebSocket support)
print('[1/3] Iniciando Django (Daphne con WebSocket)...')
django = subprocess.Popen(
    [venv_python, '-m', 'daphne', '-b', '0.0.0.0', '-p', '8000', 'pos_project.asgi:application'],
    cwd=root, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
)
processes.append(django)
time.sleep(3)

# Verify Django
for _ in range(10):
    try:
        import urllib.request
        r = urllib.request.urlopen('http://127.0.0.1:8000/login/', timeout=3)
        if r.status == 200:
            print('  Django OK!')
            break
    except: pass
    time.sleep(1)
else:
    print('ERROR: Django no responde')
    sys.exit(1)

# 2. Start Serveo tunnel
print('[2/3] Iniciando tunnel Serveo...')
out_log = os.path.join(os.environ['TEMP'], 'serveo_out.txt')
err_log = os.path.join(os.environ['TEMP'], 'serveo_err.txt')
for f in [out_log, err_log]:
    try: os.remove(f)
    except: pass

with open(out_log, 'wb') as out_f, open(err_log, 'wb') as err_f:
    ssh = subprocess.Popen(
        ['ssh', '-o', 'ServerAliveInterval=30', '-o', 'ServerAliveCountMax=3',
         '-R', '80:127.0.0.1:8000', 'serveo.net'],
        stdout=out_f, stderr=err_f
    )
processes.append(ssh)

# Wait for URL
url = None
for _ in range(45):
    time.sleep(1)
    try:
        with open(out_log, 'r') as f:
            content = f.read()
        m = re.search(r'(https://[a-zA-Z0-9-]+\.serveousercontent\.com)', content)
        if m:
            url = m.group(1)
            break
    except: pass

if not url:
    print('ERROR: No se obtuvo URL del tunel')
    try:
        with open(out_log) as f: print('--- stdout ---\n' + f.read())
        with open(err_log) as f: print('--- stderr ---\n' + f.read())
    except: pass
    sys.exit(1)

print('  Tunel OK!')

# 3. Show info
print('\n' + '=' * 50)
print('  SERVIDOR LISTO!'.center(48))
print('=' * 50)
print(f'\n  URL: {url}')
print(f'\nEn el celular, abre la app, toca RECONECTAR')
print(f'y escribe SOLO esto:')
print(f'\n  {url.replace("https://", "")}')
print(f'\n{"=" * 50}')
print('  Presiona Ctrl+C para detener todo')
print('=' * 50)

# Keep alive
try:
    while True:
        time.sleep(10)
        # Check if processes are alive
        if django.poll() is not None:
            print('ERROR: Django se detuvo inesperadamente')
            break
        if ssh.poll() is not None:
            print('ERROR: Tunel SSH se detuvo inesperadamente')
            break
except KeyboardInterrupt:
    print('\nDeteniendo...')
finally:
    cleanup()
