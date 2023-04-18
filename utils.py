import sys
import os


def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.environ.get("_MEIPASS2",os.path.abspath("."))
        # base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

def desktop_path():
    return os.path.join(os.environ['USERPROFILE'], 'Desktop')