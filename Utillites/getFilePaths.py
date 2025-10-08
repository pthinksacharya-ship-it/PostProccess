import os
import sys
from Instanciter.Instanceaes import Objects


class PathProvider:

    @staticmethod
    def provide_path(basepath , dirName, fileName):
        try:
            Objects.logger.info(f"Providing path for {os.path.join(basepath, dirName, fileName)}")
            return os.path.join(basepath, dirName, fileName)
        except Exception as e:
            Objects.logger.error(f"Exception while providing path for {os.path.join(basepath, dirName, fileName)}")


    @staticmethod
    def getRandomFilePath(dirName, fileName):
        try:
            Objects.logger.info(f"Getting random path for {os.path.join(dirName, fileName)}")
            if getattr(sys, 'frozen', False):
                # Running as compiled .exe
                base_path = os.path.dirname(sys.executable)
            else:
                # Running as Python script
                base_path = r"C:\Users\ACHARPR\Desktop\PostProccess"
                Objects.logger.info(f"Getting random path for {os.path.join(base_path, dirName, fileName)}")
                return os.path.join(base_path,dirName, fileName)
            return os.path.join(base_path, dirName, fileName)

        except Exception as e:
            Objects.logger.error(f"Exception while getting random path for {os.path.join(dirName, fileName)}")


    @staticmethod
    def get_dir_path(dirName):
        try:
            Objects.logger.info(f"Providing Path for dir {dirName}")
            if getattr(sys, 'frozen', False):
                # Running as compiled .exe
                base_path = os.path.dirname(sys.executable)
            else:
                # Running as Python script
                base_path = r"C:\Users\ACHARPR\Desktop\PostProccess"
                Objects.logger.info(f"Getting random path for {os.path.join(base_path, dirName)}")
                return os.path.join(base_path, dirName)
            return os.path.join(base_path, dirName)
        except Exception as e:
            Objects.logger.error(f"Exception in the get_dir_path for {dirName}")