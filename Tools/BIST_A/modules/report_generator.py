import logging
import os
import glob
import cv2
import pandas as pd
from Tools.BIST_A.modules.bist_analyzer_utils import *
from Tools.BIST_A.modules.config_reader import *
from Tools.BIST_A.ValidationEngine.validation import RecordingValidation
from Utillites.getFilePaths import PathProvider

CONFIG_FILE_PATH = PathProvider.getRandomFilePath('BistAConfig','config.ini')

class ReportGenerator:
    def __init__(self, original_recording_path, validation_report_path, video_file_name, no_of_threads,
                 calc_angular_error_flag, report_gen_percentage, logger):
        self.original_recording_path = original_recording_path
        self.validation_report_path = validation_report_path
        self.video_file_name = video_file_name
        self.csv_files_name_template = os.path.join(self.validation_report_path, self.video_file_name + '_{}.csv')
        self.df = pd.concat([pd.read_csv(self.csv_files_name_template.format(x)) for x in range(no_of_threads)], axis=0)
        self.df.reset_index(inplace=True)
        # self.df.to_csv(self.csv_files_name_template.format("combined"))
        self.remove_unwanted_files()
        self.logger = logger
        recording_data = RecordingData(self.original_recording_path, self.logger)
        recording_stats = recording_data.get_recording_stats()
        self.data = recording_stats
        self.validation_obj = RecordingValidation(self.logger)
        self.calc_angular_error = calc_angular_error_flag
        self.create_report(report_gen_percentage)
        # self.df.to_csv("report_generating_csv.csv")

    def remove_unwanted_files(self):
        all_files = glob.glob(os.path.join(self.validation_report_path, '*'))
        for file1 in all_files:
            if not file1.endswith(self.csv_files_name_template.format("combined")):
                os.remove(file1)

    def create_report(self, report_gen_percentage):
        self.validation_obj.set_recording_info(df=self.df,
                                               data=self.data,
                                               report_generated_by='',
                                               BISTAnalyzerVersion='',
                                               ReportRunPercentage=100,
                                               recording_path=self.validation_report_path,
                                               calc_angular_error = self.calc_angular_error,
                                               generate_tagged_info=False)
        self.recorded_segments = [[int(x['StartFrameNumber']),int(x['EndFrameNumber'])] for x in self.data['recorded_frames_info']['segments']]
        config = Configuration(CONFIG_FILE_PATH)
        if config.get_generate_only_tagged_frames()[1]:
            self.recorded_segments = self.data['tagged_bins'][['Starting_Aptiv_Frame_Number','Ending_Aptiv_Frame_Number']].values.tolist()
        self.logger.log("Running Validations.", logging.INFO)
        self.validation_obj.run(report_gen_percentage, self.recorded_segments)
