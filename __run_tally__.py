import os
import subprocess

#############################################################################
# Simply call separate Tally executable that will exist in APPDATA          #
#############################################################################

if __name__ == "__main__":

	app = 'Tally.exe'
	# os.getenv('APPDATA') will display path to Roaming when in command prompt
	#   but will be correct when in executable
	p = os.path.join(os.path.dirname(os.getenv('APPDATA')), 'Local', 'Tally', app)
	subprocess.run([app,], executable=p)