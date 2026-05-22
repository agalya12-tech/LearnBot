import os
import subprocess
import sys

port = os.environ.get('PORT', '8080')
base = os.path.dirname(os.path.abspath(__file__))
os.chdir(base)

subprocess.run([sys.executable, 'manage.py', 'migrate'], check=True)
os.execv(sys.executable, [sys.executable, 'manage.py', 'runserver', f'0.0.0.0:{port}'])
