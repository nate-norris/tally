
import os

# import PyInstaller.building.datastruct.Tree
# #list of tuples of length 3 containing (srcfile?, destination?, type)
# import PyInstaller.building.datastruct.Toc 
import PyInstaller.__main__

import report_strategy._utils as Utils


class TallyExecutable(object):

	def createExecutable(self):
		args_app = self._getArgsApp()
		configs = self._getConfiguration()
		args_subprocess = self._getArgsSubprocess()
		
		# run pyinstalller from python
		#   pyi_args: run PyInstaller programmatically without a subprocess
		#   pyi_config: checking configuration once when running multiple tests
		PyInstaller.__main__.run(pyi_args=args_app, pyi_config=configs) # bundled app single file
		PyInstaller.__main__.run(pyi_args=args_subprocess, pyi_config=configs) #subprocess to run file (shorter start up time)

	def _getArgsApp(self):
		''' pyi_args for PyInstaller
				
			KNOWN OPTIONS ...
			--runtime-tmpdir: for onefile builds places temporary files during program execution
				in a directory other than OS specified
			--onedir
			--onefile
			--icon DIR
				when including path do not use relative imports. the base directory will be
				modified to include dist directory path.  if icon fails recreate and try again
				at 48x48 https://icoconvert.com/
			--add-data <SRC;DEST or SRC:DEST>
				Additional non-binary files or folders to be added to the executable. 
				The path separator is platform specific, os.pathsep (which is ; on Windows and : on most
				unix systems) is used. This option can be used multiple times.

			-r RESOURCE, --resource RESOURCE
				Add or update a resource to a Windows executable. The RESOURCE is one to four items, 
				FILE[,TYPE[,NAME[,LANGUAGE]]]. FILE can be a data file or an exe/dll. For data files, 
				at least TYPE and NAME must be specified. LANGUAGE defaults to 0 or may be specified 
				as wildcard * to update all resources of the given TYPE and NAME.
				For exe/dll files, all resources from FILE will be added/updated to the final executable 
				if TYPE, NAME and LANGUAGE are omitted or specified as wildcard *.This option can be 
				used multiple times.

			[-h] 
			[-v] 
			[-D] 
			[-F] 
			[--specpath DIR] 
			[-n NAME] 
			[--add-data <SRC;DEST(windows) or SRC:DEST(unix)>]
			[--add-binary <SRC;DEST or SRC:DEST>] 
			[-p DIR] 
			[--hidden-import MODULENAME]
			[--additional-hooks-dir HOOKSPATH] 
			[--runtime-hook RUNTIME_HOOKS] 
			[--exclude-module EXCLUDES]
			[--key KEY] 
			[-d or --debug {all,imports,bootloader,noarchive}] 
			[-s] 
			[--noupx] 
			[--upx-exclude FILE] 
			[-c, --console, --nowindowed]
			[-w, --windowed, --noconsole] 
			[-i <FILE.ico or FILE.exe,ID or FILE.icns>] 
			[--version-file FILE] 
			[-m <FILE or XML>]
			[-r RESOURCE] 
			[--uac-admin] 
			[--uac-uiaccess] 
			[--win-private-assemblies]
			[--win-no-prefer-redirects] 
			[--osx-bundle-identifier BUNDLE_IDENTIFIER]
			[--runtime-tmpdir PATH] 
			[--bootloader-ignore-signals] 
			[--distpath DIR] 
			[--workpath WORKPATH]
			[-y] 
			[--upx-dir UPX_DIR] 
			[-a] 
			[--clean] 
			[--log-level LEVEL]
			scriptname [scriptname ...]
		'''
		wd = os.getcwd()
		package_name = 'Tally' #application name
		scriptname = '__main__.py' # source of project execution __name__ == '__main__'
		icon_dir = wd+'\\_packaged\\icon.ico'     #
		png_dir = wd+'\\_packaged\\icon.png'

		# excludes, only needed for packaging/using app in development
		ex1 = wd+'\\__pycache__\\*'
		ex2 = wd+'\\_packaged\\*'
		ex3 = wd+'\\.vscode\\*'
		ex4 = wd+'\\Reports\\*'
		ex5 = wd+'\\__create_tally__.py'
		ex6 = wd+'\\__run_tally__.py'
		ex7 = wd+'\\.coverage'
		ex8 = wd+'\\.gitignore'
		ex9 = wd+'\\icon.png'
		ex10 = wd+'\\README.md'

		date_time = Utils.getCurrentDate()+' '+\
			Utils.convertColonPrintable(Utils.getCurrentTime()) 
		a = [
			'--name=%s' % package_name,
			'--distpath='+'.\\_packaged\\'+date_time+'\\dist', # bundled app
			'--workpath='+'.\\_packaged\\'+date_time+'\\build', # temporary work files, .log, .pyz and etc.
			'--specpath='+'.\\_packaged\\'+date_time+'\\',  # .spec file created stored
			'--icon=%s' % icon_dir, # Tally icon for executable
			#'--onefile',
			'--onedir',
			# '--console',
			# '--debug=all',  #{all,imports,bootloader,noarchive}]
			'--add-data=%s' % png_dir+';.',
			'--exclude-module=%s' % ex1,
			'--exclude-module=%s' % ex2,
			'--exclude-module=%s' % ex3,
			'--exclude-module=%s' % ex4,
			'--exclude-module=%s' % ex5,
			'--exclude-module=%s' % ex6,
			'--exclude-module=%s' % ex7,
			'--exclude-module=%s' % ex8,
			'--exclude-module=%s' % ex9,
			'--exclude-module=%s' % ex10,
			'--windowed', #show current status in console
			'--clean', # overwrites pyinstaller changes
			scriptname,
		]
		return a
		
	def _getArgsSubprocess(self):
		wd = os.getcwd()
		package_name = 'Tally' #application name
		scriptname = '__run_tally__.py' # source of project execution __name__ == '__main__'
		icon_dir = wd+'\\_packaged\\icon.ico'     #
		png_dir = wd+'\\_packaged\\icon.png'

		# excludes, only needed for packaging/using app in development
		ex1 = wd+'\\__pycache__\\*'
		ex2 = wd+'\\_packaged\\*'
		ex3 = wd+'\\.vscode\\*'
		ex4 = wd+'\\Reports\\*'
		ex5 = wd+'\\__create_tally__.py'
		ex7 = wd+'\\.coverage'
		ex8 = wd+'\\.gitignore'
		ex9 = wd+'\\icon.png'
		ex10 = wd+'\\README.md'

		date_time = Utils.getCurrentDate()+' '+\
			Utils.convertColonPrintable(Utils.getCurrentTime()) 
		a = [
			'--name=%s' % package_name,
			'--distpath='+'.\\_packaged\\'+date_time+'\\distEx', # bundled app
			'--workpath='+'.\\_packaged\\'+date_time+'\\buildEx', # temporary work files, .log, .pyz and etc.
			'--specpath='+'.\\_packaged\\'+date_time+'\\',  # .spec file created stored
			'--icon=%s' % icon_dir, # Tally icon for executable
			'--onefile',
			# '--console',
			# '--debug=all',  #{all,imports,bootloader,noarchive}]
			'--add-data=%s' % png_dir+';.',
			'--exclude-module=%s' % ex1,
			'--exclude-module=%s' % ex2,
			'--exclude-module=%s' % ex3,
			'--exclude-module=%s' % ex4,
			'--exclude-module=%s' % ex5,
			'--exclude-module=%s' % ex7,
			'--exclude-module=%s' % ex8,
			'--exclude-module=%s' % ex9,
			'--exclude-module=%s' % ex10,
			'--windowed', #show current status in console
			'--clean', # overwrites pyinstaller changes
			scriptname,
		]
		return a

	def _getConfiguration(self):
		''' 
		pyi_config references PyInstaller.config.CONF
			type dict
		DESCRIPTION
		    Variable CONF is a dict() with all configuration options that are necessary for the build phase. Build phase is done by
		    passing .spec file to exec() function. CONF variable is the only way how to pass arguments to exec() and how to avoid
		    using 'global' variables.

	    NOTE: Having 'global' variables does not play well with the test suite because it does not provide isolated environments
	    for tests. Some tests might fail in this case.
	
	    NOTE: The 'CONF' dict() is cleaned after building phase to not interfere with any other possible test.

	    To pass any arguments to build phase, just do:
	
	        from PyInstaller.config import CONF
	        CONF['my_var_name'] = my_value

	    And to use this variable in the build phase:
	
	        from PyInstaller.config import CONF
	        foo = CONF['my_var_name']


	    This is the list of known variables. (Please update it if necessary.)
	
	    cachedir
	    hasUPX
	    hiddenimports
	    noconfirm
	    pathex
	    ui_admin
	    ui_access
	    upx_dir
	    workpath
	
	    tests_modgraph  - cached PyiModuleGraph object to speed up tests

		DATA
		    CONF = {'pathex': []}
		FILE
            c:\python311\lib\site-packages\pyinstaller\config.py
		'''
		c = dict()
		# c['pathex'] = [] #default PyInstaller config

		if len(c) > 0:
			return c
		else:
			return None


if __name__ == '__main__':
	TallyExecutable().createExecutable()





















































# import os

# # import PyInstaller.building.datastruct.Tree
# # #list of tuples of length 3 containing (srcfile?, destination?, type)
# # import PyInstaller.building.datastruct.Toc 
# import PyInstaller.__main__

# import report_strategy._utils as Utils

# class BaseExecutable(object):

#     def createExecutable(self):
#         wd = os.getcwd()
#         package_name = 'Tally' #application name
#         scriptname = '__run_tally__.py'
#         icon_dir = wd+'\\_packaged\\icon.ico'     #

#         # excludes, only needed for packaging/using app in development
#         ex1 = wd+'\\Reports\\*'
#         ex2 = wd+'\\_data\\*'
#         ex3 = wd+'\\__create_tally__.py'
#         ex4 = wd+'\\icon.png'
#         ex5 = wd+'\\_packaged\\*'
#         ex6 = wd+'\\_pycache__\\*'
#         ex7 = wd+'\\_procurement_help__.py'
#         ex8 = wd+'\\.gitignore'
#         ex9 = wd+'\\_packaged_base\\*'

#         date_time = Utils.getCurrentDate()+' '+\
#             Utils.convertColonPrintable(Utils.getCurrentTime()) 
#         a = [
#             '--name=%s' % package_name,
#             '--distpath='+'.\\_packaged_base\\'+date_time+'\\dist', # bundled app
#             '--workpath='+'.\\_packaged_base\\'+date_time+'\\build', # temporary work files, .log, .pyz and etc.
#             '--specpath='+'.\\_packaged_base\\'+date_time+'\\',  # .spec file created stored
#             '--icon=%s' % icon_dir, # Tally icon for executable
#             '--onefile',
#             # '--onedir',
#             # '--console',
#             # '--debug=all',  #{all,imports,bootloader,noarchive}] 
#             '--exclude-module=%s' % ex1,
#             '--exclude-module=%s' % ex2,
#             '--exclude-module=%s' % ex3,
#             '--exclude-module=%s' % ex4,
#             '--exclude-module=%s' % ex5,
#             '--exclude-module=%s' % ex6,
#             '--exclude-module=%s' % ex7,
#             '--exclude-module=%s' % ex8,
#             '--exclude-module=%s' % ex9,
#             '--clean', # overwrites pyinstaller changes
#             scriptname,
#         ]

#         PyInstaller.__main__.run(pyi_args=a)

# class TallyExecutable(object):

#     def createExecutable(self):
#         args = self._getArgs()
#         # configs = self._getConfiguration()

#         # PyInstaller.__main__.run(pyi_args=args, pyi_config=configs)
#         PyInstaller.__main__.run(pyi_args=args)

#     def _getArgs(self):
#         ''' pyi_args for PyInstaller
#             KNOWN OPTIONS ...
#             --runtime-tmpdir: for onefile builds places temporary files during program execution
#                 in a directory other than OS specified
#             --onedir
#             --onefile
#             --icon DIR
#                 when including path do not use relative imports. the base directory will be
#                 modified to include dist directory path.  if icon fails recreate and try again
#                 at 48x48 https://icoconvert.com/
#             --add-data <SRC;DEST or SRC:DEST>
#                 Additional non-binary files or folders to be added to the executable. 
#                 The path separator is platform specific, os.pathsep (which is ; on Windows and : on most
#                 unix systems) is used. This option can be used multiple times.

#             -r RESOURCE, --resource RESOURCE
#                 Add or update a resource to a Windows executable. The RESOURCE is one to four items, 
#                 FILE[,TYPE[,NAME[,LANGUAGE]]]. FILE can be a data file or an exe/dll. For data files, 
#                 at least TYPE and NAME must be specified. LANGUAGE defaults to 0 or may be specified 
#                 as wildcard * to update all resources of the given TYPE and NAME.
#                 For exe/dll files, all resources from FILE will be added/updated to the final executable 
#                 if TYPE, NAME and LANGUAGE are omitted or specified as wildcard *.This option can be 
#                 used multiple times.

#             [-h] 
#             [-v] 
#             [-D] 
#             [-F] 
#             [--specpath DIR] 
#             [-n NAME] 
#             [--add-data <SRC;DEST(windows) or SRC:DEST(unix)>]
#             [--add-binary <SRC;DEST or SRC:DEST>] 
#             [-p DIR] 
#             [--hidden-import MODULENAME]
#             [--additional-hooks-dir HOOKSPATH] 
#             [--runtime-hook RUNTIME_HOOKS] 
#             [--exclude-module EXCLUDES]
#             [--key KEY] 
#             [-d or --debug {all,imports,bootloader,noarchive}] 
#             [-s] 
#             [--noupx] 
#             [--upx-exclude FILE] 
#             [-c, --console, --nowindowed]
#             [-w, --windowed, --noconsole] 
#             [-i <FILE.ico or FILE.exe,ID or FILE.icns>] 
#             [--version-file FILE] 
#             [-m <FILE or XML>]
#             [-r RESOURCE] 
#             [--uac-admin] 
#             [--uac-uiaccess] 
#             [--win-private-assemblies]
#             [--win-no-prefer-redirects] 
#             [--osx-bundle-identifier BUNDLE_IDENTIFIER]
#             [--runtime-tmpdir PATH] 
#             [--bootloader-ignore-signals] 
#             [--distpath DIR] 
#             [--workpath WORKPATH]
#             [-y] 
#             [--upx-dir UPX_DIR] 
#             '--upx-exclude=%s' % 'vcruntime140.dll' #added testing for AppData
#             [-a] 
#             [--clean] 
#             [--log-level LEVEL]
#             scriptname [scriptname ...]
#         '''
#         wd = os.getcwd()
#         package_name = 'Tally' #application name
#         scriptname = '__main__.py' # source of project execution __name__ == '__main__'

#         png_dir = wd+'\\_packaged\\icon.png'

#         # excludes, only needed for packaging/using app in development
#         ex1 = wd+'\\Reports\\*'
#         ex2 = wd+'\\_data\\*'
#         ex3 = wd+'\\__create_tally__.py'
#         ex4 = wd+'\\icon.png'
#         ex5 = wd+'\\_packaged\\*'
#         ex6 = wd+'\\_pycache__\\*'
#         ex7 = wd+'\\_procurement_help__.py'
#         ex8 = wd+'\\.gitignore'
#         ex9 = wd+'\\_packaged_base\\*'

#         date_time = Utils.getCurrentDate()+' '+\
#             Utils.convertColonPrintable(Utils.getCurrentTime()) 
#         a = [
#             '--name=%s' % package_name,
#             '--distpath='+'.\\_packaged\\'+date_time+'\\dist', # bundled app
#             '--workpath='+'.\\_packaged\\'+date_time+'\\build', # temporary work files, .log, .pyz and etc.
#             '--specpath='+'.\\_packaged\\'+date_time+'\\',  # .spec file created stored
#             '--onedir',
#             # '--console',
#             # '--debug=all',  #{all,imports,bootloader,noarchive}] 
#             '--add-data=%s' % png_dir+';.',
#             '--exclude-module=%s' % ex1,
#             '--exclude-module=%s' % ex2,
#             '--exclude-module=%s' % ex3,
#             '--exclude-module=%s' % ex4,
#             '--exclude-module=%s' % ex5,
#             '--exclude-module=%s' % ex6,
#             '--exclude-module=%s' % ex7,
#             '--exclude-module=%s' % ex8,
#             '--exclude-module=%s' % ex9,
#             # '--upx-exclude=vcruntime140.dll', #allow to run in AppData
#             '--windowed', #show current status in console
#             '--clean', # overwrites pyinstaller changes
#             scriptname,
#         ]
#         return a

#     def _getConfiguration(self):
#         ''' 
#         Configurations.... from PyInstaller.config import CONF
#         current known configuration variables..
#             cachedir, hasUPX, hiddenimports, noconfirm, 
#             pathex (defined as empty already in config), ui_admin, ui_access,
#             upx_dir, workpath
#         '''
#         c = dict()
#         # c['pathex'] = [] #default PyInstaller config

#         if len(c) > 0:
#             return c
#         else:
#             return None


# if __name__ == '__main__':
#     a = input("Enter 'base' or 'tally' to create an executable...")
#     if a == 'base':
#         BaseExecutable().createExecutable()
#     elif a == 'tally':
#         TallyExecutable().createExecutable()