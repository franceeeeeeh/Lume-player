set -eu
cd "$(dirname "$0")"
python3.12 -m venv .env
.env/bin/python -m pip install -r requirements.txt
.env/bin/python -m PyInstaller -y -F --name runner --add-data "InterMedium.ttf:." --add-data "../Inter-LICENSE:." --collect-all glcontext --hidden-import pygame._sdl2 --copy-metadata lume-core --copy-metadata glcontext --distpath ../src-tauri/engine runner.py
