import os
import subprocess

#############################################################################
# Simply call separate Tally executable that will exist in APPDATA          #
#############################################################################

if __name__ == "__main__":

    # appdata_local_path = os.path.join(os.path.dirname(os.getenv('APPDATA')), 'Local')

    app = 'Tally.exe'
    p = os.path.join(os.path.dirname(os.getenv('APPDATA')), 'Local', 'Tally', app)
    
    # TESTING ONLY
    #path_to_tally = r'Desktop\MAIN\Projects\AmmunitionSurveillance\Tally\tally\_packaged\12-10-2020 15꞉15꞉01\dist'
    # p = os.path.join(os.environ['USERPROFILE'], path_to_tally, app)

    subprocess.run([app,], executable=p)
    input('check it')