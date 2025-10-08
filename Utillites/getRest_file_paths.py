import glob
import os


class GetRestFilePaths:

    @staticmethod
    def get_rest_file_paths(inputFilePath, logger):
        try:
            filePaths = {}
            logger.info("Getting rest file paths...")
            filePaths["CSVFILES"] = glob.glob(os.path.join(inputFilePath,  "*.csv"), recursive=True)
            filePaths['PNGFILES'] = glob.glob(os.path.join(inputFilePath,  "*.png"), recursive=True)
            filePaths['JPGFILES'] = glob.glob(os.path.join(inputFilePath,  "*.JPG"), recursive=True)
            filePaths['SQLITE3FILES'] = glob.glob(os.path.join(inputFilePath, "**", "*.sqlite3"), recursive=True)

            if filePaths:
                logger.info("Found {} rest file paths.".format(filePaths))
                return filePaths
            else:
                return None
        except Exception as e:
            logger.error("Error getting rest file paths: {}".format(e))