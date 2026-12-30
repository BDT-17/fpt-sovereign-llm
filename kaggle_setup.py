"""Set up the FPT runner without relying on pip inside Kaggle's old venv."""
import os
from pathlib import Path
import shutil
import subprocess
import sys


def setup(repo):
    temp = Path('/kaggle/temp')
    temp.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    # Kaggle's startup hooks belong to the notebook kernel, not the runner.
    for key in ('PYTHONPATH', 'PYTHONHOME', 'VIRTUAL_ENV'):
        env.pop(key, None)
    env.update(PYTHONNOUSERSITE='1', HF_HOME=str(temp / 'fpt-hf'))
    uv = shutil.which('uv')
    if not uv:
        tools = temp / 'fpt-tools'
        subprocess.run([sys.executable, '-m', 'pip', 'install', '--target',
                        str(tools), '--upgrade', 'uv'], check=True)
        uv = str(tools / 'bin/uv')

    venv = temp / 'fpt-py312'
    py = venv / 'bin/python'
    if not py.exists():
        subprocess.run([uv, 'venv', '--python', '3.12', str(venv)],
                       env=env, check=True)
    env['PATH'] = str(py.parent) + os.pathsep + env['PATH']
    subprocess.run([uv, 'pip', 'install', '--python', str(py), '--no-cache',
                    '-r', 'requirements.txt', 'sympy>=1.14', 'pip', 'wrapt'],
                   cwd=repo, env=env, check=True)

    def run(*args):
        subprocess.run([str(py), *map(str, args)], cwd=repo, env=env, check=True)

    run('run.py', 'check')
    return py, env, run
