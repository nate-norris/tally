"""
Launch separate subprocess Tally executable. File is to be frozen and run
separate frozen Tally exe under AppData/Local/.

Created on 19 Nov 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
import subprocess
import os

def runSerializedTallyApp():
    """ Run the application under AppData/Local/
    """
    executable_path = os.path.join(os.getenv("LOCALAPPDATA"), \
        'Tally//Tally.exe')
    try:
        if not(os.path.exists(executable_path)):
            raise FileNotFoundError
        subprocess.Popen([executable_path])
    except Exception as e:
        print(e)

if __name__ == "__main__":
    runSerializedTallyApp()