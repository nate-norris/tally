"""
Contains function to setup imports from within the parent gui package.

Created on 30 Sept 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause

TODO see if function is needed
"""
import os
import sys

def setup_path():
    # Get the absolute path of the project directory
    _dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    # Add the src directory to sys.path
    if _dir not in sys.path:
        sys.path.append(_dir)