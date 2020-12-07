import os

class CurrentFile(object):
    #################################################################
    # file handling for application                                 #
    # input and outputs in need directory path                      #
    #################################################################

    def __init__(self):
        path = os.getcwd()
        self.path = path if os.path.exists(path) else None

    def deleteExistingPath(self, path):
        ''' delete a directory if exists
        Param:
            path - (str) to directory
        '''
        if os.path.exists(path):
            os.remove(path)

    def makeDirectory(self, dir_name):
        ''' make a directory in current path if doesnt exist
        Param:
            dir_name - (str) directory path
        '''
        # Create target Directory if don't exist
        if not os.path.exists(dir_name):
            os.makedirs(dir_name, exist_ok=True)

    