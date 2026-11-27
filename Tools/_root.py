"""Puts the app's own modules (one folder up) on the import path.

The scripts in Tools/ import app, firestore_db, fitch_checker and the rest,
which live at the repository root. Python only adds the script's own folder
to sys.path, so each script imports this first.
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
