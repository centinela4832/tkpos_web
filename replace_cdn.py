import os, re

apps = r'C:\Users\Admin\tkpos_web\apps'

patterns = [
    (re.compile(r'<link href="https://cdn\.jsdelivr\.net/npm/bootstrap@5\.3\.0/dist/css/bootstrap\.min\.css" rel="stylesheet">'),
     '<link href="/static/css/bootstrap.min.css" rel="stylesheet">'),
    (re.compile(r'<link rel="stylesheet" href="https://cdn\.jsdelivr\.net/npm/bootstrap-icons@1\.10\.0/font/bootstrap-icons\.css">'),
     '<link rel="stylesheet" href="/static/css/bootstrap-icons.css">'),
    (re.compile(r'<script src="https://cdn\.jsdelivr\.net/npm/bootstrap@5\.3\.0/dist/js/bootstrap\.bundle\.min\.js"></script>'),
     '<script src="/static/js/bootstrap.bundle.min.js"></script>'),
    (re.compile(r'<script src="https://cdn\.jsdelivr\.net/npm/html2canvas@1\.4\.1/dist/html2canvas\.min\.js"></script>'),
     '<script src="/static/js/html2canvas.min.js"></script>'),
]

count = 0
for root, dirs, files in os.walk(apps):
    for f in files:
        if not f.endswith('.html'):
            continue
        path = os.path.join(root, f)
        with open(path, 'r', encoding='utf-8') as fh:
            content = fh.read()
        original = content
        needs_load = '{% load static %}' not in content
        for pattern, replacement in patterns:
            content = pattern.sub(replacement, content)
        if content != original:
            if needs_load:
                content = content.replace('<html lang="es">', '<html lang="es">\n{% load static %}')
            with open(path, 'w', encoding='utf-8') as fh:
                fh.write(content)
            count += 1
            print(f'  Updated: {os.path.relpath(path, apps)}')

print(f'\nDone. {count} files updated.')
