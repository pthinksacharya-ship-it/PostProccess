import os
import sys
from configparser import ConfigParser

class ConfigLoader:

    def __init__(self):
        '''Read config.ini file'''
        self.config_object = ConfigParser()
        # self.config_object.read(file_path)

    def get_config_path(self, filename):
        print(filename)
        if getattr(sys, 'frozen', False):
            # Running as compiled .exe
            base_path = os.path.dirname(sys.executable)
        else:
            # Running as Python script
            base_path = r"C:\Users\ACHARPR\Desktop\PostProccess\MetaScanConfig\config.ini"
            return base_path
        return os.path.join(base_path, 'MetaScanConfig', filename)

