import pandas as pd
import os
import datetime

from PyQt5.QtWidgets import QMessageBox

from Instanciter.Instanceaes import Objects
from Interfaces.Interfaces import InterDriverPostProccessing
from Tools.MetaScan.Scripts.main import  main
from Tools.SampalingTool.backend import process_car_recording_folder
from Tools.BIST_A.RecordingAnalyzer import Analyze
from Tools.FolderCreaterAndZipper.RestFileFolderTelepoter import FolderFileToDist
from Tools.FolderCreaterAndZipper.Zipper import start_zipping

class PostProccesingDriver(InterDriverPostProccessing):

    def __init__(self, PostProccesingServices):
        self.postProccesingServices = PostProccesingServices()
        self.input_file_path = []
        self.output_file_path = None
        self.date = None
        self.sqlite3_paths_list = None

    def test(self):
        try:
            Objects.logger.info("This is a test")

        except Exception as e:
            Objects.logger.error(f"Exception in the test of the Driver PostProccessing: {e}")


    def check_recording_in_metadata(self, input_folder, out_put_folder, greater_then_date, ):
        try:
            Objects.logger.info("Checking recording in metadata")
            sqlite3_paths_set= self.postProccesingServices.search_sqlite3(input_folder)
            carrecordings_set_from_folder ={folder for folder in os.listdir(input_folder) if '.' not in folder}
            if sqlite3_paths_set:
                missing_recordings = carrecordings_set_from_folder - sqlite3_paths_set
                Objects.logger.info("check_recording_in_metadata recording ended Successfully")
                return f"{len(missing_recordings)} number recordings are not available in metadata" , missing_recordings
            else:
                Objects.logger.info("check_recording_in_metadata recording ended Successfully")
                return {}

        except Exception as e:
            Objects.logger.error(f"Exception in the check_recording_in_metadata of the Driver PostProccessing: {e}")




    def metaScan_tragger(self,input_folder_path,output_folder_path, date):
        try:
            Objects.logger.info("This is a metaScan_tragger")
            self.sqlite3_paths_list = self.postProccesingServices.search_sqlite3(input_folder_path)
            if self.sqlite3_paths_list:
                error,copy_df_errors, is_success = main(self.sqlite3_paths_list,date)
                if is_success:
                    Objects.logger.info(f"{self.sqlite3_paths_list[0].split('/')[-1].split('//')[0]}")
                    out_put_file_name = self.sqlite3_paths_list[0].split('/')[-1].split('\\')[0].replace('.', '_') + f"_{str(datetime.datetime.now()).replace('.', '_').replace(':', '_')}.csv"
                    output_file = os.path.join(output_folder_path, out_put_file_name)
                    error = error.sort_values(by='ParticipantID')
                    error.to_csv(output_file, index=False)
                    Objects.logger.info(f"MetaScan Report saved at {output_file}")
                    Objects.logger.info("METASCAN ENDED SUCCESSFULLY.")
                    return error, copy_df_errors, True
                else:
                    return pd.DataFrame, pd.DataFrame ,is_success
            else:
                QMessageBox.critical(None, 'Error', "There is no Sqlit3 file in the input folder")
                return pd.DataFrame, pd.DataFrame , False

        except Exception as e:
            Objects.logger.error(f"Exception in the metaScan_tragger of the Driver PostProccessing: {e}")
            return None, None ,False

    def sampaling_tragger(self,input_folder_path,output_folder_path):
        try:
            Objects.logger.info("This is a sampaling_tragger")
            error_collector = []
            Objects.logger.info("Sampling Tool started")
            for i in os.listdir(input_folder_path):
                success = process_car_recording_folder(os.path.join(input_folder_path,i), output_folder_path, 6)
                if not success:
                    error_collector.append([i,'NA', "Rejected By SamplingTool"])
            Objects.logger.info("Sampling Tool Ended Successfully")
            return True, error_collector
        except Exception as e:
            Objects.logger.error(f"Exception in the sampling_tragger of the Driver PostProccessing: {e}")
            return False


    def bista_tragger(self,input_folder_path,output_folder_path, recordingList):
        try:
            Objects.logger.info("This is a bista_tragger")
            Analyze(input_folder_path, output_folder_path, recordingList)
            Objects.logger.info("BISTA ENDED SUCCESSFULLY")
        except Exception as e:
            Objects.logger.error(f"Exception in the bista_tragger of the Driver PostProccessing: {e}")


    def folder_file_transfer_creater_tragger(self,file_paths_dict, outputbase_path):
        try:
            Objects.logger.info("This is a folder_file_transfer_creater_tragger")
            FolderFileToDist.copy_rest_files(file_paths_dict, outputbase_path)
            Objects.logger.info("FolderFileToDist Ended Successfully")
            return True
        except Exception as e:
            Objects.logger.error(f"Exception in the folder_file_transfer_creater_tragger: {e}")
            return False


    def zipping_trigger(self, input):
        try:
            Objects.logger.info("This is a zipping_trigger")
            start_zipping(input)
            Objects.logger.info("Zipping Tool ended Successfully")
        except Exception as e:
            Objects.logger.error(f"Exception in the zipping_trigger of the Driver PostProccessing: {e}")
