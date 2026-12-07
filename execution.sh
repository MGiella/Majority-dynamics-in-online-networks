#!/bin/bash
# Usa il python del virtualenv se presente, altrimenti il python3 di sistema.

if [ -x "./venv/bin/python" ]; then
    PYTHON="./venv/bin/python"
else
    PYTHON="python3"
fi

"$PYTHON" main.py
