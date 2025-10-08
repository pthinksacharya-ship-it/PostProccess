import os
from Instanciter.Instanceaes import Objects


class DirFileMaker:

    @staticmethod
    def create_dir(baseName ,dirName):
        try:

            Objects.logger.info(f"creating dir at basePath : {baseName} of name {dirName}")
            if not os.path.exists(baseName,dirName):
                os.makedirs(os.path.join(baseName,dirName),exist_ok=True)
        except Exception as e:
            Objects.logger.error(f"Exception while creating dir at basePath : {baseName}")
