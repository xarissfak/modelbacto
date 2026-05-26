# -*- coding: utf-8 -*-
"""
setup_run.py
────────────
BactoScan — Universal Setup & Run bootstrapper
Compatible: Python 3.8 / Windows 7 x64

Usage
─────
  python setup_run.py              # setup (first time) + run app
  python setup_run.py --setup-only # install deps, don't launch
  python setup_run.py --run-only   # skip install, just run
  python setup_run.py --clean      # wipe .venv + .installed marker
  python setup_run.py --status     # show environment info
  python setup_run.py --help       # this message

What it does
────────────
  1. Verifies Python 3.8.x
  2. Creates a virtual environment in ./.venv  (skip if exists)
  3. Downloads / writes requirements.txt       (skip if exists)
  4. pip-installs all requirements into .venv  (skip if already done)
  5. Launches main.py via the venv interpreter
     (re-exec — this process is replaced by the app process)
"""

from __future__ import print_function   # Python 2 guard (shows nice error)

import os
import sys
import subprocess
import platform
import shutil
import struct
import argparse


# ─────────────────────────────────────────────────────────────────────────────
# EMBEDDED REQUIREMENTS
# These are written to requirements.txt if the file is absent.
# Change versions here to update the whole project.
# ─────────────────────────────────────────────────────────────────────────────
REQUIREMENTS = [
    "PyQt5==5.15.9",
    "PyQt5-Qt5==5.15.2",
    "PyQt5-sip==12.12.2",
    "openpyxl==3.1.2",
]

# ─────────────────────────────────────────────────────────────────────────────
# PATHS
# ─────────────────────────────────────────────────────────────────────────────
HERE            = os.path.dirname(os.path.abspath(__file__))
VENV_DIR        = os.path.join(HERE, ".venv")
MARKER_FILE     = os.path.join(VENV_DIR, ".installed")   # exists = deps OK
REQUIREMENTS_TXT = os.path.join(HERE, "requirements.txt")
MAIN_SCRIPT     = os.path.join(HERE, "main.py")

# venv python / pip executables (Windows vs Unix)
if sys.platform == "win32":
    VENV_PYTHON = os.path.join(VENV_DIR, "Scripts", "python.exe")
    VENV_PIP    = os.path.join(VENV_DIR, "Scripts", "pip.exe")
else:
    VENV_PYTHON = os.path.join(VENV_DIR, "bin", "python")
    VENV_PIP    = os.path.join(VENV_DIR, "bin", "pip")


# ─────────────────────────────────────────────────────────────────────────────
# TERMINAL HELPERS  (no colorama — plain ANSI, works in Win7 cmd with caveat)
# ─────────────────────────────────────────────────────────────────────────────
_BOLD  = "\033[1m"
_GREEN = "\033[92m"
_CYAN  = "\033[96m"
_YELLOW= "\033[93m"
_RED   = "\033[91m"
_RESET = "\033[0m"

# Disable ANSI on plain Windows cmd (no VT100 support on Win7 cmd.exe)
if sys.platform == "win32":
    _BOLD = _GREEN = _CYAN = _YELLOW = _RED = _RESET = ""


def _hdr(msg):
    print("\n" + _BOLD + _CYAN + "==> " + msg + _RESET)

def _ok(msg):
    print("    " + _GREEN + "[OK]  " + _RESET + msg)

def _info(msg):
    print("    " + _YELLOW + "[..] " + _RESET + msg)

def _err(msg):
    print("    " + _RED + "[ERR] " + _RESET + msg, file=sys.stderr)

def _die(msg, code=1):
    _err(msg)
    sys.exit(code)


# ─────────────────────────────────────────────────────────────────────────────
# STEP 1 — Python version check
# ─────────────────────────────────────────────────────────────────────────────
def check_python():
    _hdr("Checking Python version")
    major, minor = sys.version_info[:2]
    bits = struct.calcsize("P") * 8
    _info("Found Python {}.{}.{} ({}-bit)  at {}".format(
        major, minor, sys.version_info[2], bits, sys.executable
    ))

    if major != 3 or minor != 8:
        _die(
            "Python 3.8.x is required (found {}.{}).\n"
            "    Download: https://www.python.org/downloads/release/python-3810/\n"
            "    Windows 7 only supports Python up to 3.8.".format(major, minor)
        )

    if bits != 64:
        _die("64-bit Python is required (found {}-bit).".format(bits))

    _ok("Python 3.8 / 64-bit — OK")


# ─────────────────────────────────────────────────────────────────────────────
# STEP 2 — Create virtual environment
# ─────────────────────────────────────────────────────────────────────────────
def create_venv():
    _hdr("Virtual environment")

    if os.path.isfile(VENV_PYTHON):
        _ok("Already exists at {}".format(VENV_DIR))
        return

    _info("Creating .venv at {} …".format(VENV_DIR))
    result = subprocess.call(
        [sys.executable, "-m", "venv", VENV_DIR],
        cwd=HERE,
    )
    if result != 0:
        _die("venv creation failed (exit {}).".format(result))

    if not os.path.isfile(VENV_PYTHON):
        _die("venv created but python executable not found at {}.".format(VENV_PYTHON))

    _ok("Virtual environment created.")


# ─────────────────────────────────────────────────────────────────────────────
# STEP 3 — Write / verify requirements.txt
# ─────────────────────────────────────────────────────────────────────────────
def ensure_requirements_txt():
    _hdr("Requirements file")

    if os.path.isfile(REQUIREMENTS_TXT):
        _ok("requirements.txt already present — keeping existing file.")
        return

    _info("Writing requirements.txt …")
    with open(REQUIREMENTS_TXT, "w") as fh:
        fh.write("# BactoScan — auto-generated by setup_run.py\n")
        for pkg in REQUIREMENTS:
            fh.write(pkg + "\n")
    _ok("Written: {}".format(REQUIREMENTS_TXT))


# ─────────────────────────────────────────────────────────────────────────────
# STEP 4 — pip install
# ─────────────────────────────────────────────────────────────────────────────
def install_requirements(force=False):
    _hdr("Installing dependencies")

    if not force and os.path.isfile(MARKER_FILE):
        _ok("Dependencies already installed (delete .venv to reinstall).")
        return

    _info("Running pip install …")

    # upgrade pip first — silently
    subprocess.call(
        [VENV_PYTHON, "-m", "pip", "install", "--upgrade", "pip",
         "--quiet", "--no-warn-script-location"],
        cwd=HERE,
    )

    result = subprocess.call(
        [VENV_PIP, "install", "-r", REQUIREMENTS_TXT,
         "--no-warn-script-location"],
        cwd=HERE,
    )
    if result != 0:
        _die(
            "pip install failed (exit {}).\n"
            "    Check your internet connection or proxy settings.\n"
            "    Tip: if behind a proxy set HTTPS_PROXY env var.".format(result)
        )

    # Write marker so we skip on next run
    with open(MARKER_FILE, "w") as fh:
        fh.write("installed\n")
        for pkg in REQUIREMENTS:
            fh.write(pkg + "\n")

    _ok("All packages installed successfully.")


# ─────────────────────────────────────────────────────────────────────────────
# STEP 5 — Launch main.py via venv python (re-exec / replace this process)
# ─────────────────────────────────────────────────────────────────────────────
def launch_app():
    _hdr("Launching BactoScan")

    if not os.path.isfile(MAIN_SCRIPT):
        _die("main.py not found at {}.".format(MAIN_SCRIPT))

    _info("Starting app …\n")

    # Pass UTF-8 encoding env vars to child process (fixes Greek Windows cp1253)
    env = os.environ.copy()
    env["PYTHONUTF8"]       = "1"
    env["PYTHONIOENCODING"] = "utf-8"

    # Blocking call so any crash/error is visible in the console.
    result = subprocess.call(
        [VENV_PYTHON, MAIN_SCRIPT],
        cwd=HERE,
        env=env,
    )
    if result != 0:
        print()
        _err("App exited with code {}. Check the error above.".format(result))
        sys.exit(result)


# ─────────────────────────────────────────────────────────────────────────────
# EXTRA — --clean
# ─────────────────────────────────────────────────────────────────────────────
def clean_env():
    _hdr("Cleaning environment")
    if os.path.isdir(VENV_DIR):
        _info("Removing {} …".format(VENV_DIR))
        shutil.rmtree(VENV_DIR)
        _ok("Removed .venv")
    else:
        _ok(".venv not present — nothing to remove.")


# ─────────────────────────────────────────────────────────────────────────────
# EXTRA — --status
# ─────────────────────────────────────────────────────────────────────────────
def show_status():
    _hdr("Environment status")
    major, minor, patch = sys.version_info[:3]
    bits = struct.calcsize("P") * 8
    print("  System Python : {}.{}.{} ({}-bit)".format(major, minor, patch, bits))
    print("  Executable    : {}".format(sys.executable))
    print("  Platform      : {}  {}".format(platform.system(), platform.release()))
    print("  HERE          : {}".format(HERE))
    print()
    print("  .venv         : {}".format(
        "EXISTS" if os.path.isdir(VENV_DIR) else "NOT FOUND"
    ))
    print("  venv python   : {}".format(
        "EXISTS" if os.path.isfile(VENV_PYTHON) else "NOT FOUND"
    ))
    print("  requirements  : {}".format(
        "EXISTS" if os.path.isfile(REQUIREMENTS_TXT) else "NOT FOUND"
    ))
    print("  .installed    : {}".format(
        "YES" if os.path.isfile(MARKER_FILE) else "NO — run without --status to install"
    ))
    print("  main.py       : {}".format(
        "EXISTS" if os.path.isfile(MAIN_SCRIPT) else "NOT FOUND"
    ))


# ─────────────────────────────────────────────────────────────────────────────
# ARGPARSE
# ─────────────────────────────────────────────────────────────────────────────
def parse_args():
    parser = argparse.ArgumentParser(
        prog="setup_run.py",
        description="BactoScan — Setup & Run bootstrapper",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python setup_run.py            # first-time setup + launch\n"
            "  python setup_run.py --run-only # skip install check, just run\n"
            "  python setup_run.py --clean    # wipe .venv, start fresh\n"
            "  python setup_run.py --status   # inspect environment\n"
        ),
    )
    parser.add_argument(
        "--setup-only",
        action="store_true",
        help="Install dependencies but do not launch the app.",
    )
    parser.add_argument(
        "--run-only",
        action="store_true",
        help="Skip dependency installation, launch immediately.",
    )
    parser.add_argument(
        "--force-install",
        action="store_true",
        help="Re-run pip install even if already installed.",
    )
    parser.add_argument(
        "--clean",
        action="store_true",
        help="Delete .venv and exit (fresh start on next run).",
    )
    parser.add_argument(
        "--status",
        action="store_true",
        help="Show environment info and exit.",
    )
    return parser.parse_args()


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────
def main():
    print(_BOLD + _CYAN +
          "\n  BactoScan CFU/IBC Simulator — Setup & Run" +
          _RESET)
    print("  " + "─" * 44)

    args = parse_args()

    # ── special modes ─────────────────────────────────────────────────────────
    if args.status:
        show_status()
        sys.exit(0)

    if args.clean:
        clean_env()
        _ok("Run 'python setup_run.py' again for a fresh install.")
        sys.exit(0)

    # ── normal flow ───────────────────────────────────────────────────────────
    check_python()

    if not args.run_only:
        create_venv()
        ensure_requirements_txt()
        install_requirements(force=args.force_install)
    else:
        _info("--run-only: skipping setup steps.")
        if not os.path.isfile(VENV_PYTHON):
            _die("No .venv found. Run without --run-only first.")

    if not args.setup_only:
        launch_app()
    else:
        _ok("--setup-only: dependencies installed. Run again without flag to launch.")


if __name__ == "__main__":
    main()