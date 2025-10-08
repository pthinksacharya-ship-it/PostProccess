import os
import pandas as pd


class FolderValidator:

    def __init__(self,inputFolderValidation, payloadDf, logger):
        self.logger = logger
        self.inputFolderValidation = inputFolderValidation
        self.payloadDf = payloadDf
        self.results = []


    def folder_sanitey_check(self):
        try:
            self.logger.info("folder_sanitey_check started")

            for file in os.listdir(self.inputFolderValidation):
                try:
                    if '.' in  file:
                        self.results.append([file, "Folder structure not followed"])
                    else:
                        continue
                except Exception as e:
                    self.logger.error(f"Exception in folder_sanitey_check line for file in os.listdir(self.inputFolderValidation): {e}")

            self.logger.info("Started folder_sanitey_check for the folder validation")

            upperlevel_check_df = self.payloadDf[self.payloadDf['LevelOfCheck'] == 'UL']
            for folderName in upperlevel_check_df['FileFolderName'].values:
                try:
                    self.logger.info(f"folder validation started for folder_name: {folderName}")
                    if not os.path.exists(os.path.join(self.inputFolderValidation, folderName)):
                        self.results.append([folderName, f"Folder {folderName} is Missing"])
                    self.logger.info(f"folder validation ended successfully for folder_name: {folderName}")
                except Exception as e:
                    self.logger.info(f"Exception in folder_sanitey_check line for folder in upperlevel_check_df: {e}")

            self.logger.info("folder_sanitey_check for the folder validation ended sucessfully.")

            self.logger.info("folder_sanitey_check ended successfully")
        except Exception as e:
            self.logger.error(f"exception in folder_sanitey_check: {e}")


    def files_folder_recording_level_is_present_check(self):
        try:
            self.logger.info("files_folder_recording_level_is_present_check started")
            recordingLevel_check_df = self.payloadDf[self.payloadDf['LevelOfCheck'] == 'RL']
            for recordingfolder in os.listdir(self.inputFolderValidation):
                try:
                    if len(recordingfolder) < 20 or '.' in recordingfolder:
                        continue
                    else:
                        for folder in recordingLevel_check_df['FileFolderName'].values:
                            try:
                                if not os.path.exists(os.path.join(self.inputFolderValidation,recordingfolder,folder)):
                                    self.results.append([folder, f"{folder} does't exist in the : {recordingfolder}"])
                                else:
                                    continue
                            except Exception as e:
                                self.logger.error(f"exception in files_folder_recording_level_is_present_check line for folder in recordingLevel_check_df['FileFolderName'].values : {e}")
                except Exception as e:
                    self.logger.error(f"exception in files_folder_recording_level_is_present_check line for recordingfolder in os.listdir(self.inputFolderValidation): {e}")
            self.logger.info("files_folder_recording_level_is_present_check ended successfully")
        except Exception as e:
            self.logger.error(f"Exception in files_is_present_check: {e}")


    def files_folder_sub_recording_level_is_present_check(self):
        try:
            self.logger.info("files_folder_sub_recording_level_is_present_check started")
            recordingSubLevel_check_df = self.payloadDf[self.payloadDf['LevelOfCheck'] == 'RSL']
            for recordingFolders in os.listdir(self.inputFolderValidation):
                try:
                    if os.path.exists(os.path.join(self.inputFolderValidation, recordingFolders, 'Files')):
                        for fileName in recordingSubLevel_check_df['FileFolderName'].values:
                            try:
                                if not os.path.exists(os.path.join(self.inputFolderValidation, recordingFolders,'Files', fileName)):
                                    self.results.append([fileName, f"{fileName} not present in {recordingFolders}"])
                                else:
                                    self.sizeCheck(os.path.join(self.inputFolderValidation, recordingFolders,'Files', fileName), fileName)
                            except Exception as e:
                                self.logger.error(f"Exception in files_folder_sub_recording_level_check line for fileName in recordingSubLevel_check_df['FileFolderName'].values: {e}")
                    else:
                        continue
                except Exception as e:
                    self.logger.error(f"Exception in files_folder_sub_recording_level_is_present_check line for recordingFolders in os.listdir(self.inputFolderValidation) : {e}")
            self.logger.info("files_folder_sub_recording_level_is_present_check ended successfully")
        except Exception as e:
            self.logger.error(f"Exception in files_folder_sub_recording_level_is_present_check: {e}")

    def sizeCheck(self,path, fileNmae):
        try:
            self.logger.info(f"sizeCheck_started for {path}")
            tempdf = self.payloadDf[self.payloadDf['FileFolderName'] == fileNmae]
            self.logger.info(f"{tempdf} \n Size in KB for {os.path.getsize(path) / 1024}")
            if os.path.getsize(path) / 1024 < tempdf['FileSizeInKB'].iloc[0]:
                self.results.append([fileNmae, f"File size is too small for recording : {path}"])
            self.logger.info(f"sizeCheck_ended successfully for {path}")
        except Exception as e:
            self.logger.error(f"Exception in sizeCheck: {e}")


    def sqlit3_file_size_check(self):
        try:
            self.logger.info("sqlit3_file_size_check started")
            temp = self.payloadDf[self.payloadDf['Commites'] == 'SQLITE FOLDER']
            sql_file_size = self.payloadDf[self.payloadDf['FileFolderName'] == '*.sqlite3']

            for folder in temp['FileFolderName'].values:
                if os.path.exists(os.path.join(self.inputFolderValidation, folder)):
                    for file in os.listdir(os.path.join(self.inputFolderValidation, folder)):
                        if file.endswith('.sqlite3'):
                            if os.path.getsize(os.path.join(self.inputFolderValidation, folder, file)) < sql_file_size['FileSizeInKB'].iloc[0] :
                                    self.results.append([file, f"The size of the Sqlit3File is too small for recording : {os.path.join(self.inputFolderValidation, folder)}"])
                else:
                    self.logger.info(f"{folder} so moving onn")

            self.logger.info("sqlit3_file_size_check ended successfully")

        except Exception as e:
            self.logger.error(f"Exception in sqlit3_file_size_check: {e}")


    def return_df(self):
        try:
            self.logger.info("return_df started")
            result_df = pd.DataFrame(self.results, columns=['FileFolderName', 'Error Messages'])
            self.logger.info("return_df ended successfully")
            return result_df
        except Exception as e:
            self.logger.error(f"Exception in return_df: {e}")


