import os
import sys


class JsonPathProvider:

    def __init__(self,logger):
        self.log = logger

    # def get_protocal_json_path(self, fileNames):
    #     try:
    #         self.log.info("get_protocal_json_path started")
    #         relative_file_paths = []
    #         for filename in fileNames:
    #             getBasePath = os.getcwd()
    #             rel_path = os.path.join(getBasePath,'ProtocalJsonFiles',filename)
    #             relative_file_paths.append(rel_path)
    #         self.log.info("get_protocal_json_path ended successfully")
    #         return relative_file_paths
    #     except Exception as error:
    #         self.log.error(f"Error in the get_protocal_json_path {error}")

    @staticmethod
    def get_resource_path(relative_path):
        if getattr(sys, 'frozen', False):
            base_path = os.path.dirname(sys.executable)
        else:
        # Running as script
            base_path = os.path.abspath(".")
            print('-'*200,base_path)

        return os.path.join(base_path, relative_path)


    def get_protocal_json_path(self, fileNames):
        try:
            self.log.info("get_protocal_json_path started")
            relative_file_paths = []
            for filename in fileNames:
                rel_path = JsonPathProvider.get_resource_path(os.path.join('ProtocalJsonFiles', filename))
                relative_file_paths.append(rel_path)
            self.log.info("get_protocal_json_path ended successfully")
            return relative_file_paths
        except Exception as error:
            self.log.error(f"Error in the get_protocal_json_path {error}")

    def get_subjectids_jsonfile_path(self, fileName):
        try:
            self.log.info("get_subjectids started")
            rel_path = JsonPathProvider.get_resource_path(os.path.join('ProtocalJsonFiles', fileName))
            self.log.info("get_subjectids ended successfully")
            return rel_path
        except Exception as error:
            self.log.error(f"Error in the get_subjectids {error}")


    def get_relativePath(self,fileName):
        try:
            self.log.info("get_relativePath started")
            rel_path = JsonPathProvider.get_resource_path(os.path.join('FolderValidaterPayload', fileName))
            self.log.info("get_subjectids ended successfully")
            return rel_path
        except Exception as error:
            self.log.error(f"Error in the get_subjectids {error}")