import multiprocessing

from Tools.BIST_A.modules.data_processor import *
from Tools.BIST_A.modules.bist_analyzer_utils import *
from Tools.BIST_A.modules.report_generator import *
from Tools.BIST_A.modules.config_reader import *

import os
import glob
import shutil
import logging
import humanize
import threading
import traceback
from datetime import datetime
from multiprocessing import Process, cpu_count, Value

class ProcessVideo:
    def __init__(self,
                 no_of_threads,
                 video_path,
                 output_path,
                 filter_only_tagged_bins_flag,
                 image_scale,
                 generate_report_flag,
                 generate_video_flag,
                 generate_depth_video_flag,
                 parent_window,
                 synced_frame_samplr,
                 logger):
        self.no_of_threads = no_of_threads
        self.video_path = video_path
        self.output_path = output_path
        self.video_name = os.path.basename(self.video_path)
        self.video_dir_name = os.path.join(self.output_path, self.video_name)
        self.output_video_path = os.path.join(self.video_dir_name, "Videos")
        self.output_report_path = os.path.join(self.video_dir_name, "ValidationReports")
        self.filter_only_tagged_bins_flag = filter_only_tagged_bins_flag
        self.generate_report_flag = generate_report_flag
        self.generate_video_flag = generate_video_flag
        self.generate_depth_video_flag = generate_depth_video_flag
        self.synced_frame_samplr = synced_frame_samplr
        self.parent_window = parent_window
        self.is_valid_for_only_tagged_frame_feature = True
        self.logger = logger
        self.utils = Utils()
        recording_data = RecordingData(video_path, self.logger)
        recording_stats = recording_data.get_recording_stats()
        self.dp = DataProcessor(recording_stats,
                                self.video_path,
                                self.output_video_path, image_scale,
                                self.filter_only_tagged_bins_flag,
                                self.generate_video_flag,
                                self.generate_depth_video_flag,
                                self.synced_frame_samplr, logger)
        self.all_bin_files = sorted(glob.glob(os.path.join(video_path, 'Binary', '*.bin')), key=lambda x: int(os.path.basename(x).split('.')[0]))
        self.total_bin_files = len(self.all_bin_files)
        self.parent_window.show_log("Found {} bin files.".format(len(self.all_bin_files)))
        if self.filter_only_tagged_bins_flag:
            if 'tagged_bins' in recording_stats.keys():
                self.all_bin_files = self.utils.filter_only_tagged_bins(self.all_bin_files, recording_stats['tagged_bins'], video_path)
                self.parent_window.show_log("{} bin files belong to the tagged frames!".format(len(self.all_bin_files)))
            else:
                self.parent_window.show_log("""This recording was recorded using an older version of 
BIST-R. It doesn't support 'generate only tagged frame' 
feature.
Please uncheck "only tagged bins" checkbox and
run again to generate the full video,""")
                self.is_valid_for_only_tagged_frame_feature = False
        self.frame_rate = 54
        if 'GET_FPS' in recording_stats['TsSDKSettings']['TsSDKSettings_MPIC_Cam0']:
            get_fps_list = recording_stats['TsSDKSettings']['TsSDKSettings_MPIC_Cam0']['GET_FPS'].split('\n\t')
            for item in get_fps_list:
                if item.startswith("SENSOR_IR:"):
                    frame_rate = item.split(":")[1].replace(",",'')
                    if '.' in frame_rate:
                        frame_rate = int(frame_rate.strip().split('.')[0])
                    else:
                        frame_rate = int(frame_rate)
                    if frame_rate > 1 and frame_rate < 120:
                        self.frame_rate = frame_rate
                        break
        del recording_data, recording_stats
        self.files_split = self.utils.split_into_approx_equal_parts(self.all_bin_files, self.no_of_threads)
        if self.is_valid_for_only_tagged_frame_feature:
            self.create_directory_for_output()

    def delete_files(self, files_to_delete):
        for file in files_to_delete:
            os.remove(file)

    def create_directory_for_output(self):
        self.parent_window.show_log("Creating directories for output...")
        if not os.path.exists(self.video_dir_name):
            os.mkdir(self.video_dir_name)
        else:
            all_mp4s = glob.glob(os.path.join(self.output_video_path, "*.mp4"))
            all_report_files = glob.glob(os.path.join(self.output_report_path, "*"))
            self.delete_files(all_mp4s + all_report_files)
        if not os.path.exists(self.output_video_path):
            os.mkdir(self.output_video_path)
        if not os.path.exists(self.output_report_path):
            os.mkdir(self.output_report_path)
        os.utime(self.video_dir_name)
        self.dataframe_name_template = os.path.join(self.output_report_path, self.video_name + "_{}.csv")
        self.parent_window.show_log("Done.")

    def start_processing(self, no_of_files_processed, report_gen_percentage, process_operation_success):
        self.logger.log("start_processing function started.", logging.INFO)
        # self.logger.log(f">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>><<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<{process_operation_success.value}")
        try:
            if self.no_of_threads == 0:
            #Serial Processing, dont use any threads
                time1 = datetime.now()
                self.dp.read_data(self.all_bin_files,
                                  self.dataframe_name_template.format("serial"),
                                  0)
                time2 = datetime.now()
            else:
                self.logger.log("No. of threads : {}.".format(self.no_of_threads), logging.INFO)
                # multiprocessing.freeze_support()
                time1 = datetime.now()
                threads = []
                if self.generate_video_flag or self.generate_depth_video_flag:
                    self.parent_window.show_log("Generating Video...")
                    self.parent_window.show_log("Frame Rate : {}".format(self.frame_rate))
                self.logger.log("About to spawn processes.", logging.INFO)
                for i in range(self.no_of_threads):
                    t = Process(target=self.dp.read_data, args=(self.files_split[i],
                                                                self.dataframe_name_template.format(i),
                                                                i, no_of_files_processed,
                                                                self.frame_rate,
                                                                process_operation_success))
                    threads.append(t)
                    t.start()
                    self.logger.log("Started DataProcessor.read_data in process number {}.".format(i), logging.INFO)
                for thread in threads:
                    thread.join()
                self.logger.log("All processes joined.", logging.INFO)
                sys.stdout = open("bist-a_console_logs.log", 'a')
                no_of_files_processed.value = self.total_bin_files
                time2 = datetime.now()
                if self.generate_video_flag or self.generate_depth_video_flag:
                    self.parent_window.show_log("Done.")
                    self.parent_window.show_log("Time taken : {}".format(humanize.precisedelta(time2 - time1)))
                    self.logger.log("Time taken to process video : {}.".format(humanize.precisedelta(time2 - time1)), logging.INFO)
                if self.generate_report_flag:
                    time1 = datetime.now()
                    self.parent_window.show_log("Generating Validation Report...")
                    self.logger.log("Generating Validation Report.", logging.INFO)
                    ReportGenerator(self.video_path, self.output_report_path, self.video_name, self.no_of_threads,
                                    False, report_gen_percentage, self.logger)
                    self.logger.log("Validation Report Generated.", logging.INFO)
                    self.parent_window.show_log("Done.")
                    time2 = datetime.now()
                    self.parent_window.show_log("Time taken : {}".format(humanize.precisedelta(time2 - time1)))
                    self.logger.log("Time taken to generate report : {}.".format(humanize.precisedelta(time2 - time1)),
                                    logging.INFO)
                self.logger.log("start_processing function ended - success.", logging.INFO)
                process_operation_success.value = True
        except Exception as err:
            self.logger.log(f"Error traceback : {traceback.format_exc()}.", logging.ERROR)
            process_operation_success.value = False
            self.logger.log("start_processing function ended - failed.", logging.ERROR)
