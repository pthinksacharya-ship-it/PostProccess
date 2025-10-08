
from Tools.BIST_A.modules.process_video import *
from Tools.BIST_A.modules.config_reader import *
from Tools.BIST_A.modules.bist_analyzer_utils import *
from PyQt5.QtCore import (QThreadPool, QRunnable, QThreadPool, pyqtSignal, QTimer, QObject)
from Utillites.getFilePaths import PathProvider

CONFIG_FILE_PATH = PathProvider.getRandomFilePath('BistAConfig','config.ini')
MPIC_VIDEO_OPTION = "MPIC Video"
SUPERIMPOSED_VIDEO_OPTION = "Superimposed Video"
MPIC_KINECT_OPTION = "MPIC + Kinect"
MPIC_OPTITRACK_OPTION = "MPIC + Optitrack"
ALL_VIDEOS_OPTION = "All Videos"


class GenerateVideoAndReport():
    def __init__(self, input ,output, recordingFolder_list ,main_analyzer, no_of_files_processed, report_gen_percentage, process_operation_success, logger):
        # super(GenerateVideoAndReport, self).__init__()
        self.main_analyzer = main_analyzer
        self.no_of_files_processed = no_of_files_processed
        self.report_gen_percentage = report_gen_percentage
        self.process_operation_success = process_operation_success
        self.scheduled_run = False
        self.videofailed = False
        self.scheduled_config = None
        self.input = input
        self.output = output
        self.recordingFolder_list = recordingFolder_list
        self.logger = logger
        self.progressbar_value = 0
        self.progress_timer = QTimer()
        


    # def update_progress_percentage(self):
    #     print("Updating progress percentage...")
    #     if self.current_progress_bar_valid:
    #         value_progress = int((int(self.no_of_files_processed.value)/int(self.total_bin_files))*100)
    #         self.progressbar_value = value_progress
    #     if self.run_ended:
    #         self.currently_processing_video.setText("Run ended.")
    #         self.video_gen_progress_bar.setValue(0)
    #         self.report_gen_progress_bar.setValue(0)
    #         self.progress_timer.stop()

    def show_log(self, string, color="None"):
        self.logger.log("Processer log :  {}".format(string), logging.INFO)
        # self.main_analyzer.signals.display_log.emit(string, color)


    def run(self):
        global config
        video_processor = None
        self.logger.log("Starting Video Generation in thread.", logging.INFO)
        self.main_analyzer.run_ended = False
        current_run_video_results = {}
        try:
            print("hello..")
            config = Configuration(CONFIG_FILE_PATH)
            self.logger.log("read config.", logging.INFO)
        except Exception as e:
            self.logger.log("Error reading config: {}".format(e), logging.ERROR)
        # utils = Utils()
        _, num_of_threads = config.get_no_of_threads()
        # _, video_input_dir = config.get_video_input_directory()
        video_input_dir = self.input
        # _, video_output_dir = config.get_video_output_directory()
        video_output_dir = self.output
        _, filter_only_tagged_bins_flag_config = config.get_generate_only_tagged_frames()
        _, generate_report_flag = config.get_generate_validation_report()
        _, generate_video_flag = config.get_generate_video()
        _, generate_depth_video_flag = config.get_generate_depth_video()
        _, synced_frame_sampler = config.get_synced_frame_samplr()
        _, img_scale = config.get_image_scale()
        _, draw_fiducials = config.get_draw_fiducial_points()
        _, draw_face_mesh = config.get_draw_face_mesh()
        _, draw_ot_markers = config.get_draw_optitrack_markers()
        video_res_map = {2:'1296 x 972', 4:'648 x 486'}
        all_videos = [os.path.join(video_input_dir, x) for x in self.recordingFolder_list]
        string = """Input Directory : {0}
                Output Directory : {1}
                No. of Recording Selected : {2}
                Generate Only Tagged Frames : {3}
                Draw Fiducial Points : {4}
                Draw Face Mesh : {5}
                Draw Optitrack Markers : {6}
                Generate Video : {7}
                Generate Validation Report : {8}
                Generate Depth Video : {9}
                Bin File Processing Interval : {10}
                Video Resolution : {11}
                Available Disk Space : {12} GB
                """.format(video_input_dir,
                            video_output_dir,
                            len(all_videos),
                            filter_only_tagged_bins_flag_config,
                            draw_fiducials,
                            draw_face_mesh,
                            draw_ot_markers,
                            generate_video_flag,
                            generate_report_flag,
                            generate_depth_video_flag,
                            synced_frame_sampler if generate_depth_video_flag else 'NA',
                            video_res_map[img_scale],
                            10)
        self.logger.log(string, logging.INFO)
        # print([os.path.basename(x) for x in all_videos])
        # self.main_analyzer.signals.update_current_run_videos.emit(config.get_videos_to_process()[1])
        for video_input in all_videos:
            try:
                self.logger.log("Processing Video :  {}".format(video_input), logging.INFO)
                # self.main_analyzer.current_video_being_processed = os.path.basename(video_input)
                self.logger.log("Processing  :  {}".format(os.path.basename(video_input)))
                # self.main_analyzer.signals.mark_video_with_icon.emit(os.path.basename(video_input), 'in_progress')
                # self.logger.log(f"""video input path is >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>{type(video_input)}""", logging.DEBUG)
                if os.path.exists(os.path.join(video_input, 'Files', 'Acqui_Metadata.json')):
                    # self.logger.log(f">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>{os.path.join(video_input, 'Files', 'Acqui_Metadata.json')}")
                    video_processor = ProcessVideo(num_of_threads,
                                                   video_input,
                                                   video_output_dir,
                                                   filter_only_tagged_bins_flag_config,
                                                   img_scale,
                                                   generate_report_flag,
                                                   generate_video_flag,
                                                   generate_depth_video_flag,
                                                   self,
                                                   synced_frame_sampler,
                                                   self.logger)
                    pass
                    self.logger.log(f"Executing videoprocessor",logging.INFO)
                    # self.logger.log(f">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>.", logging.DEBUG)
                else:
                    self.logger.log("AQUI FILE NOT FOUND", logging.INFO)
            except PermissionError as err:
                self.logger.log("PermissionError occured! Skipping this video.\nAre any files open in other apps?\nFull Error : {}".format(err), logging.INFO)
                # self.main_analyzer.signals.mark_video_with_icon.emit(os.path.basename(video_input), 'failed')
                current_run_video_results[os.path.basename(video_input)] = 'Failed'
                self.logger.log("PermissionError occured! Skipping this video. Are any files open in other apps?. Full Error : {}".format(err), logging.INFO)
                # continue
            try:
                if video_processor.is_valid_for_only_tagged_frame_feature:
                    self.logger.log("This video is compatible with 'only tagged bins' feature.", logging.INFO)
                    self.no_of_files_processed.value = 0
                    self.report_gen_percentage.value = 0
                    # if generate_video_flag or generate_depth_video_flag:
                    #     self.logger.log("Setting up progress bar for Video", logging.DEBUG)
                        # self.main_analyzer.signals.update_progressbar_video_gen.emit(True)
                    # if generate_report_flag:
                    #     self.logger.log("Setting up progress bar for Report", logging.DEBUG)
                        # self.main_analyzer.signals.update_progressbar_report_gen.emit(True)
                    self.main_analyzer.current_progress_bar_valid = True
                    self.main_analyzer.total_bin_files = video_processor.total_bin_files
                    self.logger.log("Total bin files found : {}".format(self.main_analyzer.total_bin_files), logging.INFO)
                    video_processor.start_processing(self.no_of_files_processed, self.report_gen_percentage,
                                                     self.process_operation_success)
                    self.progress_timer.start(1000)
                    self.main_analyzer.current_progress_bar_valid = False
                    # self.logger.log(f"""{self.process_operation_success.value}>>>>>>>>>>>>>>>>>>>>""")
                    if self.process_operation_success.value:
                        self.logger.log("Succeeded!.", logging.INFO)
                        self.logger.log("start_processing function succeeded.", logging.INFO)
                        self.logger.log("Output available at {}".format(os.path.join(video_output_dir, os.path.basename(video_input))), logging.INFO)
                        # self.logger.log(f">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>{video_input}")
                        #check the video integrity
                        video_path = os.path.join(video_output_dir, os.path.basename(video_input))
                        full_video_path = video_path+"/Videos"
                        print("the vid path is ",full_video_path)
                        for video in os.listdir(full_video_path):
                            print("what is the function doing",os.listdir(full_video_path))
                            self.logger.log("the video is {}".format(video), logging.INFO)
                            vid = cv2.VideoCapture(video)
                            # print(vid)
                            if vid.isOpened():
                                    # or vid.get(cv2.CAP_PROP_FRAME_COUNT) < 1:
                                print("entered the if and there is a problem")
                                self.videofailed = True
                            else:
                                self.videofailed = False
                        if self.videofailed:
                            self.logger.log("Integrity of the video is compromised please regenerate again "+full_video_path, logging.INFO)
                            # self.main_analyzer.signals.mark_video_with_icon.emit(os.path.basename(video_input), 'failed')
                            current_run_video_results[os.path.basename(video_input)] = 'Failed'
                        else:
                            # self.main_analyzer.signals.mark_video_with_icon.emit(os.path.basename(video_input), 'success')
                            current_run_video_results[os.path.basename(video_input)] = 'Success'
                            # self.main_analyzer.summary['Success'] = self.main_analyzer.summary['Success']+1
                            self.logger.log("Completed...", logging.INFO)
                    else:
                        self.logger.log(f"Error: Failed to read recorded data in {video_input}. Check logs for details.", logging.INFO)
                        self.logger.log("Please verify the recording data and try regenerating the video.", logging.INFO)
                        self.logger.log("Skipping this video due to errors.", logging.INFO)
                        self.logger.log("start_processing function failed.", logging.INFO)
                        # self.main_analyzer.signals.mark_video_with_icon.emit(os.path.basename(video_input), 'failed')
                        current_run_video_results[os.path.basename(video_input)] = 'Failed'
                        # self.main_analyzer.summary['Failed'] = self.main_analyzer.summary['Failed'] + 1
                        self.logger.log(" ", logging.INFO)
                else:
                    self.logger.log("Skipping this video!", logging.INFO)
                    self.logger.log("Skipping this video. This video is incompatible with 'only tagged bins' feature,\
                    because it was recorded with an old BIST-R.", logging.INFO)
                    # self.main_analyzer.signals.mark_video_with_icon.emit(os.path.basename(video_input), 'incompatible')
                    current_run_video_results[os.path.basename(video_input)] = 'Incompatible'
                    self.logger.log(" ", logging.INFO)
                # self.main_analyzer.summary['Remaining'] = self.main_analyzer.summary['Remaining'] - 1
            except Exception as e:
                print(e)
                self.logger.log("An error occurred while processing the video. Skipping this video.", logging.INFO)
                # self.main_analyzer.signals.mark_video_with_icon.emit(os.path.basename(video_input), 'failed')
                current_run_video_results[os.path.basename(video_input)] = 'Failed'
                # self.main_analyzer.summary['Failed'] = self.main_analyzer.summary['Failed'] + 1
                self.logger.log(" ", logging.INFO)

        # self.main_analyzer.update_widgets_after_generation()
        self.main_analyzer.run_ended = True
        os.startfile(video_output_dir)
        return
        while self.main_analyzer.scheduled_runs_list != []:
            self.logger.log("More sessions scheduled. Setting things up for the next session.", logging.INFO)
            if self.main_analyzer.scheduled_runs_completed_list != []:
                self.main_analyzer.scheduled_runs_completed_list[-1]['status'] = 'Completed'
                self.main_analyzer.scheduled_runs_completed_list[-1]['video_results'] = current_run_video_results
            self.scheduled_run = True
            self.main_analyzer.scheduled_runs_list[0]['status'] = 'In Progress'
            curr_schedule_data = self.main_analyzer.scheduled_runs_list[0]
            videos_list = curr_schedule_data['config']['video_settings']['videos_to_process'].strip().split('\n')
            videos_list = [x.strip() for x in videos_list]
            self.main_analyzer.signals.update_current_run_videos.emit(videos_list)
            self.logger.log("Writing the config file for next session.", logging.INFO)
            with open(CONFIG_FILE_PATH, 'w') as example:
                curr_schedule_data['config'].write(example)
            config_dict = {section: dict(curr_schedule_data['config'][section]) for section in curr_schedule_data['config'].sections()}
            for key, value in config_dict.items():
                for inner_key, inner_value in value.items():
                    if inner_key == 'videos_to_process':
                        inner_value = inner_value.replace("\n", "\\n")
                    self.logger.log("{} : {} : {}".format(key, inner_key, inner_value), logging.INFO)
            self.logger.log("Config file written.", logging.INFO)
            self.main_analyzer.scheduled_runs_completed_list.append(self.main_analyzer.scheduled_runs_list[0])
            self.main_analyzer.scheduled_runs_list = self.main_analyzer.scheduled_runs_list[1:]
            self.main_analyzer.signals.auto_refresh_sessions_window.emit()
            self.run()
            # The below lines will run multiple times because of the recursive nature of the program
            # Hence to avoid overwriting, we are checking the presence of 'video_results' in completed list
        if self.main_analyzer.scheduled_runs_completed_list != []:
            self.main_analyzer.scheduled_runs_completed_list[-1]['status'] = 'Completed'
            if 'video_results' not in self.main_analyzer.scheduled_runs_completed_list[-1]:
                self.main_analyzer.scheduled_runs_completed_list[-1]['video_results'] = current_run_video_results
        self.main_analyzer.signals.auto_refresh_sessions_window.emit()
        self.main_analyzer.block_unblock_widgets_from_unnecessary_interaction(block=False)


class RecordingAnalyzer:
    def __init__(self, logger , input, output, recordingFolder_list):
        self.logger = logger
        self.no_of_files_processed = Value('d', 0.0)
        self.report_gen_percentage = Value('d', 0.0)
        self.video_name_label_list = []
        self.video_status_icon_list = []
        self.threadpool = QThreadPool()
        self.input = input
        self.output = output
        self.recordingFolder_list = recordingFolder_list
        self.current_progress_bar_valid = False
        self.run_ended = False

    def start_generating_videos_and_report(self):
        # multiprocessing.freeze_support()
        self.no_of_files_processed = Value('d', 0.0)
        self.report_gen_percentage = Value('d', 0.0)
        self.process_operation_success = Value('b', True)
        self.clean_up_video_gen_in_progress()
        self.worker = GenerateVideoAndReport( self.input,
                                             self.output,
                                             self.recordingFolder_list,
                                             self,
                                            self.no_of_files_processed,
                                            self.report_gen_percentage,
                                            self.process_operation_success,
                                            self.logger)
        # self.timer.start(1000)
        # self.change_widget_to_video_gen_in_progress()
        # self.populate_in_progress_widget()
        # self.block_unblock_widgets_from_unnecessary_interaction(block=True)
        # self.open_video_gen_progress_widget_button.setVisible(True)
        self.logger.log("Spawning a worker thread and staring to generate videos.", logging.INFO)
        self.worker.run()
        # self.threadpool.start(self.worker)

    def clean_up_video_gen_in_progress(self):
            while self.video_name_label_list != []:
                self.video_name_label_list[-1].deleteLater()
                self.video_name_label_list.pop()
            while self.video_status_icon_list != []:
                self.video_status_icon_list[-1].deleteLater()
                self.video_status_icon_list.pop()

    def write_to_config_file(self):
            self.logger.log("Fetching inputs from UI & writing to config file.", logging.INFO)
            config = configparser.ConfigParser()
            config.add_section("system_settings")
            config.add_section("video_settings")
            resolution = self.vid_resolution_combobox.currentText()
            resolution_map = {'1296 x 972':'2', '648 x 486':'4', '324 x 243':'8'}
            resolution = resolution_map[resolution]
            generation_option = self.generation_option
            generate_report_map = {'Video and Validation Report': 'True', 'Video Only': 'False',
                                'Validation Report Only': 'True'}
            generate_video_map = {'Video and Validation Report': 'True', 'Video Only': 'True',
                                'Validation Report Only': 'False'}
            generate_df_map = {'Video and Validation Report': 'False', 'Video Only': 'False',
                                'Validation Report Only': 'False', 'DataFrame_only' : 'True'}
            selected_videos = ''
            for video in self.all_recording_checkboxes:
                if video.isChecked():
                    if selected_videos != '':
                        selected_videos += '	            '
                    selected_videos += video.text() + '\n'
            config.set("system_settings", "videos_path", self.rec_directory_line_edit.text())
            config.set("system_settings", "output_path", self.out_dir_line_edit.text())
            config.set("system_settings", "no_of_threads", str(self.no_of_process_spinbox.value()))
            config.set("video_settings", "generate_only_tagged_frames", str(self.only_tagged_frame_checkbox.isChecked()))
            # config.set("video_settings","generate_only_tagged_frames",str(self.superimposition_tagged_frame.isChecked()))
            config.set("video_settings", "draw_fiducial_points", str(self.fiducial_pt_checkbox.isChecked()))
            config.set("video_settings", "draw_face_mesh", str(self.face_mesh_checkbox.isChecked()))
            config.set("video_settings", "draw_optitrack_markers", str(self.optitrack_markers_checkbox.isChecked()))
            config.set("video_settings", "image_scale", resolution)
            config.set("video_settings", "generate_validation_report", generate_report_map[generation_option])
            config.set("video_settings","only_viewer_3d_data", generate_df_map[generation_option])
            config.set("video_settings", "generate_video", generate_video_map[generation_option])

            generate_video_flag = True
            if generation_option == 'Validation Report Only':
                depth_generate_flag = "False"
                generate_video_flag = False
            else:
                curr_combobox_text = self.video_type_combobox.currentText()
                if curr_combobox_text == SUPERIMPOSED_VIDEO_OPTION:
                    depth_generate_flag = "True"
                    config.set("video_settings", "generate_video", "False")
                    generate_video_flag = False

                elif curr_combobox_text == MPIC_VIDEO_OPTION:
                    depth_generate_flag = "False"

            config.set("video_settings", "generate_depth_video", depth_generate_flag)
            config.set("video_settings", "synced_frame_samplr", str(self.synced_frame_sampler_spinbox.value()))
            config.set("video_settings", "videos_to_process", selected_videos)
            data_to_save = {}
            data_to_save['scheduled_at'] = datetime.now()
            data_to_save['generate_video_flag'] = generate_video_flag
            data_to_save['generate_depth_video'] = eval(depth_generate_flag)
            data_to_save['generate_report_flag'] = eval(generate_report_map[generation_option])
            data_to_save['config'] = config
            data_to_save['status'] = 'In Progress'
            # unique identifier for each scheduled run. Useful for showing details in the table widget
            data_to_save['run_id'] = self.curr_row_num
            self.curr_row_num += 1
            self.scheduled_runs_completed_list.append(data_to_save)
            self.generate_video_flag = eval(generate_video_map[generation_option])
            self.generate_report_flag = eval(generate_report_map[generation_option])
            self.logger.log("Config file generated. The contents of the config file are dumped below.", logging.INFO)
            config_dict = {section: dict(config[section]) for section in config.sections()}
            for key, value in config_dict.items():
                for inner_key, inner_value in value.items():
                    if inner_key == 'videos_to_process':
                        inner_value = inner_value.replace("\n", "\\n")
                    self.logger.log("{} : {} : {}".format(key, inner_key, inner_value), logging.INFO)
            with open(CONFIG_FILE_PATH, 'w') as example:
                config.write(example)

    def generate_config_file(self):
        self.logger.log("Start Generating button clicked.", logging.INFO)
        # status = self.check_validity_of_all_inputs()
        status = "no errors or warnings"
        if status == "no errors or warnings":
            self.logger.log("No errors or warning found.", logging.INFO)
            # self.write_to_config_file()
            self.start_generating_videos_and_report()
        if status == "only warnings":
            self.logger.log("Active warnings found.", logging.INFO)
            # self.write_to_config_file()
            self.start_generating_videos_and_report()
        if status == "errors found":
            self.logger.log("Errors in inputs found, Session cannot be started.", logging.INFO)

    def check_validity_of_all_inputs(self):
            recordings_directory = self.rec_directory_line_edit.text()   #get from config
            self.validate_recordings_dir_path(recordings_directory)
            output_directory = self.out_dir_line_edit.text()        #get from config
            self.validate_output_dir_path(output_directory)
            self.check_if_any_marker_is_checked()
            self.check_if_any_file_selected()
            self.update_error_strings()
            if 'recordings_dir' not in self.validation_stats and \
                    'output_dir' not in self.validation_stats and \
                    'files_selection' not in self.validation_stats and \
                    'drawing_markers' not in self.validation_stats:
                return "no errors or warnings"
            elif 'recordings_dir' not in self.validation_stats and \
                    'output_dir' not in self.validation_stats and \
                    'files_selection' not in self.validation_stats and \
                    'drawing_markers' in self.validation_stats:
                return "only warnings"
            else:
                return "errors found"
            
    def validate_recordings_dir_path(self, dir_path):
            if not os.path.exists(dir_path):
                self.validation_stats['recordings_dir'] = 'Folder does not exist!'
                self.update_error_strings()
                return False
            all_binary_dirs_inside = [os.path.dirname(item) for item in glob.glob(os.path.join(dir_path, '*', 'Binary')) if
                                    os.path.isdir(item)]
            all_files_dirs_inside = [os.path.dirname(item) for item in glob.glob(os.path.join(dir_path, '*', 'Files')) if
                                    os.path.isdir(item)]
            valid_recordings = list(set(all_binary_dirs_inside).intersection(set(all_files_dirs_inside)))
            #filter recordings based on drop down
            self.valid_recordings = self.update_recordings_based_on_video_type(valid_recordings)
            if self.valid_recordings != []:
                if 'recordings_dir' in self.validation_stats:
                    self.validation_stats.pop('recordings_dir')
                self.update_error_strings()
                return True
            else:
                self.validation_stats['recordings_dir'] = 'Folder does not contain any valid recordings!'
                self.update_error_strings()
                return False
            
    def validate_output_dir_path(self, new_folder_path):
            self.vid_gen_out_path = new_folder_path
            if not os.path.exists(new_folder_path):
                self.validation_stats['output_dir'] = 'Folder does not exist!'
                if 'available_space' in self.validation_stats:
                    self.validation_stats.pop('available_space')
            else:
                bytes_per_gb = 1024 * 1024 * 1024
                _, _, free_mem = shutil.disk_usage(new_folder_path)
                self.validation_stats['available_space'] = "%.2f" % (float(free_mem) / bytes_per_gb)
                if 'output_dir' in self.validation_stats:
                    self.validation_stats.pop('output_dir')
            self.update_error_strings()

    def get_status_of_marker_checkboxes(self):
            draw_fiducial_points = self.fiducial_pt_checkbox.isChecked()            #get from config
            draw_face_mesh = self.face_mesh_checkbox.isChecked()                    #get from config
            draw_optitrack_markers = self.optitrack_markers_checkbox.isChecked()      #get from config
            return draw_fiducial_points, draw_face_mesh, draw_optitrack_markers        

    def check_if_any_marker_is_checked(self):
            draw_fiducial_points, draw_face_mesh, draw_optitrack_markers = self.get_status_of_marker_checkboxes()
            video_type = self.video_type_combobox.currentText()     #get from config
            if not draw_fiducial_points and not draw_face_mesh and not draw_optitrack_markers and video_type != SUPERIMPOSED_VIDEO_OPTION:
                self.validation_stats['drawing_markers'] = "None of the markers (fiducial points, face mesh or optitrack markers)\
    are selected. Video will be generated without any annotations!"
                self.update_error_strings()
                return False
            if 'drawing_markers' in self.validation_stats:
                self.validation_stats.pop('drawing_markers')
            self.update_error_strings()
            return True

    def get_selected_files(self):
            selected_files = []
            for curr_video in self.all_recording_checkboxes:
                if curr_video.isChecked():
                    selected_files.append(curr_video.text())   #remove the selection option
            return selected_files

    def check_if_any_file_selected(self):
            selected_files = self.get_selected_files()
            if self.all_recording_checkboxes == []:
                if 'files_selection' in self.validation_stats:
                    self.validation_stats.pop('files_selection')
                self.update_error_strings()
                return
            if selected_files == []:
                self.validation_stats['files_selection'] = "No files are selected! Please select at least 1 file to \
    begin!!"
            else:
                if 'files_selection' in self.validation_stats:
                    self.validation_stats.pop('files_selection')
            self.update_error_strings()


    def update_error_strings(self):
            error_msg = ""
            if 'recordings_dir' in self.validation_stats:
                if 'files_selection' in self.validation_stats:
                    self.validation_stats.pop('files_selection')
                error_msg += "ERROR : Invalid Recordings directory.\n{}\n\n".format(self.validation_stats['recordings_dir'])

            if 'recordings_dir_viewer_3d' in  self.validation_stats:

                if self.validation_stats['recordings_dir_viewer_3d'] == "Pass":
                    pass
                    # self.add_error_message_on_tooltip(self.viewer_3d_recordin_path_label, None)
                    # self.add_error_message_on_tooltip(self.recording_path_viewer3d_icon, None)
                    # self.recording_path_viewer3d_icon.clear()

            else:
                pass
                # self.add_error_message_on_tooltip(self.viewer_3d_recordin_path_label, None)
                # self.add_error_message_on_tooltip(self.recording_path_viewer3d_icon, None)
                # self.recording_path_viewer3d_icon.clear()

            if 'csv_validation' in self.validation_stats:
                if self.validation_stats['csv_validation'] == "Pass":
                    pass
                    # self.add_error_message_on_tooltip(self.output_path_label, None)
                    # self.add_error_message_on_tooltip(self.output_pathviewer3d_icon, None)
                    # self.output_pathviewer3d_icon.clear()
            else:
                pass
                # self.add_error_message_on_tooltip(self.output_path_label, None)
                # self.add_error_message_on_tooltip(self.output_pathviewer3d_icon, None)
                # self.output_pathviewer3d_icon.clear()

            if 'output_dir' in self.validation_stats:
                error_msg += "ERROR : Invalid Output Directory.\n{}\n\n".format(self.validation_stats['output_dir'])
            else:
                pass
                # self.out_dir_error_label.clear()
                # self.add_error_message_on_tooltip(self.out_dir_label, None)
                # self.add_error_message_on_tooltip(self.out_dir_error_label, None)
            if 'drawing_markers' in self.validation_stats:
                error_msg += "WARNING : No Checkboxes Selected.\n{}\n\n".format(self.validation_stats['drawing_markers'])
            else:
                pass
            if 'files_selection' in self.validation_stats:
                error_msg += "ERROR : No Recordings Selected.\n{}\n\n".format(self.validation_stats['files_selection'])
            else:
                pass


    def update_recordings_based_on_video_type(self, all_recordings):
            output_recordings = []
            option_selected = self.filter_video_combobox.currentText()     #get from config
            if option_selected == ALL_VIDEOS_OPTION:
                return all_recordings
            if option_selected == MPIC_KINECT_OPTION:
                for rec in all_recordings:
                    if os.path.exists(os.path.join(rec, 'Files', 'Calib_Kinect_Cam0.json')):
                        output_recordings.append(rec)
                return output_recordings
            if option_selected == MPIC_OPTITRACK_OPTION:
                for rec in all_recordings:
                    if os.path.exists(os.path.join(rec, 'Files', 'Calib_Opti_Cam0.json')):
                        output_recordings.append(rec)
                return output_recordings


# if __name__ == "__main__":
def Analyze(input , output, recordingFolder_list):
    # sys.stdout = open("bist-a_console_logs.log", 'a')
    all_log_path = PathProvider.get_dir_path("LOGS")
    logger = Logger("BIST-A", os.path.join(all_log_path, "bist-a.log"))
    launch_time = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
    launch_username = os.getlogin()
    logger.log("\n\n" + "-" * 120, logging.INFO)
    logger.log("BIST-A Launched", logging.INFO)
    logger.log(f"Launched at {launch_time}", logging.INFO)
    logger.log(f"Launched by {launch_username}", logging.INFO)

    analyzer = RecordingAnalyzer(logger, input, output, recordingFolder_list)
    analyzer.generate_config_file()



