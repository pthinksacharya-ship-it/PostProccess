import glob
import os
from Instanciter.Instanceaes import Objects

class PostProccesserServer:

    def __init__(self):
        self.sql_files = []

    def search_sqlite3(self,folder_path):
        try:
            Objects.logger.info(f"Searching SQLite3 database in {folder_path}")


            sql_files_recursive = glob.glob(os.path.join(folder_path, "**", "*.sqlite3"), recursive=True)

            self.sql_files.extend(sql_files_recursive)
            # Objects.logger.info(f"Found {type(self.sql_files)} SQLite3 files")
            # Objects.logger.info(f"Found {type(sql_files_recursive)}{len(sql_files_recursive)} SQLite3 files")

            if self.sql_files:
                Objects.logger.info(f"Found SQLite3 files: {self.sql_files}")
            else:
                Objects.logger.info("No .sqlite3 files found")

            return self.sql_files

        except Exception as e:
            Objects.logger.error(f"Exception in search_sqlite3: {e}")
            return []