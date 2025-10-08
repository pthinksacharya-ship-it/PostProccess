import shutil
import os
from Instanciter.Instanceaes import Objects

class FolderFileToDist:

    @staticmethod
    def copy_rest_files(pathDict, outPut):
        try:
            Objects.logger.info(f"Started the copy_rest_files")
            collection_Evidence_path = os.path.join(outPut, 'Collection Evidence')
            sql_directory = os.path.join(outPut, 'Updated_Sqlite3')
            png_files_list = pathDict["PNGFILES"]
            jpg_files_list = pathDict["JPGFILES"]
            sqlite3_file_path = pathDict["SQLITE3FILES"]
            csv_file_path = pathDict["CSVFILES"]


            if csv_file_path:
                for csv_file in csv_file_path:
                    dest_file = os.path.join(collection_Evidence_path, os.path.basename(csv_file))
                    shutil.copyfile(csv_file, dest_file)
                    Objects.logger.info(f"Copyed.. {csv_file} to {dest_file}")


            if png_files_list:
                for png_files in png_files_list:
                    dest_file = os.path.join(collection_Evidence_path, os.path.basename(png_files))
                    shutil.copyfile(png_files, dest_file)
                    Objects.logger.info(f"Copyed.. {png_files} to {dest_file}")

            if jpg_files_list:
                for jpg_files in jpg_files_list:
                    dest_file = os.path.join(collection_Evidence_path, os.path.basename(jpg_files))
                    shutil.copyfile(jpg_files, dest_file)
                    Objects.logger.info(f"Copyed.. {jpg_files} to {dest_file}")

            if sqlite3_file_path:
                for sqlite3_file in sqlite3_file_path:
                    dest_file = os.path.join(sql_directory, os.path.basename(sqlite3_file))
                    shutil.copyfile(sqlite3_file, dest_file)
                    Objects.logger.info(f"Copyed.. {sqlite3_file} to {dest_file}")

            return True

        except Exception as e:
            Objects.logger.error(f"Exception in copy_rest_files {e}")
            return False
