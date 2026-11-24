"""Запуск ScriptHub без консольного окна в Windows."""

import os
import sys
from pathlib import Path


def main():
    root = Path(__file__).resolve().parent
    os.chdir(root)
    sys.path.insert(0, str(root))
    try:
        from main import main as run_app
        run_app()
    except Exception as exc:
        import ctypes
        ctypes.windll.user32.MessageBoxW(None, str(exc), "ScriptHub — ошибка запуска", 0x10)


if __name__ == "__main__":
    main()
