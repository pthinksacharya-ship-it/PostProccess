
import zipfile
import qtawesome as qta
from Tools.BIST_A.modules.ui import *
from Tools.BIST_A.Viewer_3D import viewer_window
from Tools.BIST_A.modules.process_video import *
from Tools.BIST_A.modules.config_reader import *
from multiprocessing import cpu_count
from Tools.BIST_A.modules.bist_analyzer_utils import *
from Tools.BIST_A.modules.show_scheduled_runs_ui import *
from PyQt5.QtWidgets import (QFileDialog, QDialog, QDialogButtonBox, QProgressBar, QHeaderView, QMessageBox,
                               QVBoxLayout, QLabel)
from PyQt5.QtCore import (QThreadPool, QRunnable, pyqtSlot, QThreadPool, pyqtSignal, QTimer, QObject)
from PyQt5.QtGui import QTextCursor, QTextCharFormat, QColor


MPIC_VIDEO_OPTION = "MPIC Video"
SUPERIMPOSED_VIDEO_OPTION = "Superimposed Video"
MPIC_KINECT_OPTION = "MPIC + Kinect"
MPIC_OPTITRACK_OPTION = "MPIC + Optitrack"
ALL_VIDEOS_OPTION = "All Videos"

class CustomSignals(QObject):
    display_log = pyqtSignal(str, str)
    update_current_run_videos = pyqtSignal(list)
    mark_video_with_icon = pyqtSignal(str, str)
    auto_refresh_sessions_window = pyqtSignal()
    log_collection_in_progress = pyqtSignal(bool)
    log_collection_percentage = pyqtSignal(int)
    update_progressbar_video_gen = pyqtSignal(bool)
    update_progressbar_report_gen = pyqtSignal(bool)

class ScheduledRunsWindow(QWidget):
    def __init__(self):
        QWidget.__init__(self)
        self.show_scheduled_ui = Ui_show_scheduled_runs_widget_inherited()
        self.show_scheduled_ui.setupUi(self)

class Ui_show_scheduled_runs_widget_inherited(Ui_show_scheduled_runs_widget):
    def __init__(self):
        super().__init__()

    def setupUi(self, ScheduledRunsWindow):
        super().setupUi(ScheduledRunsWindow)

class Ui_inherited(Ui_MainWindow):
    def __init__(self, logger):
        super().__init__()
        self.validation_stats = {}
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_progress_percentage)
        self.current_progress_bar_valid = False
        self.summary = {}
        self.signals = CustomSignals()
        self.threadpool = QThreadPool()
        self.scheduled_runs_window = ScheduledRunsWindow()
        self.logger = logger
        style_sheet = open("dark_orange_table.qss", 'r').read()
        self.scheduled_runs_window.setStyleSheet(style_sheet)

    def setupUi(self, MainWindow):
        self.logger.log("Setting up UI")
        self.main_window = MainWindow
        self.all_recording_checkboxes = []
        self.video_name_label_list = []
        self.video_status_icon_list = []
        self.run_ended = False
        self.scheduled_runs_list = []
        self.scheduled_runs_completed_list = []
        self.generation_option = 'Video and Validation Report'
        self.scheduled_runs_details_dict = {}
        self.all_sessions_video_results = {}
        self.curr_row_num = 0
        super().setupUi(MainWindow)
        self.define_all_icons()
        self.add_icons_to_buttons()
        self.update_max_parallel_processes()
        self.change_widget_to_video_gen_video_and_stat()
        self.open_video_gen_progress_widget_button.setVisible(False)
        self.schedule_for_run_button.setVisible(False)
        self.cancel_schedule_button.setVisible(False)
        self.synced_frame_sampler_spinbox.setValue(30) #Setting default value of sampler to 30
        self.connect_all_signals_to_slots()
        self.load_prev_config_file_if_exists()
        self.check_validity_of_all_inputs()
        self.update_error_strings()

    def define_all_icons(self):
        self.failed_icon = qta.icon('fa.remove', color='red')
        self.warning_icon = qta.icon('fa.warning', color='red')
        self.select_all_icon = qta.icon('ei.check', color='orange')
        self.remove_all_icon = qta.icon('ei.check-empty', color='orange')
        self.start_generating_icon = qta.icon('fa.play', color='orange')
        self.open_folder_icon = qta.icon('fa.folder-open', color='orange')
        self.schedule_later_icon = qta.icon('msc.run-all', color='orange')
        self.cancel_icon = qta.icon('mdi.cancel', color='orange')
        self.dump_log_icon = qta.icon('ei.file-edit', color='orange')
        self.show_list_icon = qta.icon('fa5.list-alt', color='orange')
        self.pdf_icon = qta.icon('fa5.file-pdf', color='orange')
        self.video_icon = qta.icon('fa5s.video', color = 'orange')
        self.video_and_pdf_icon = qta.icon('fa.file-video-o', color = 'orange')
        self.three_d_visualization_icon = qta.icon('fa5s.eye', color = 'orange')
        self.graph_icon = qta.icon('msc.graph-line', color='orange')
        self.file_video_icon = qta.icon('fa5s.file-video')
        self.file_icon = qta.icon('fa.file')
        self.success_icon = qta.icon('fa.check', color='green')
        self.in_progress_icon = qta.icon('fa.hourglass-start', color='orange')
        self.incompatible_icon = qta.icon('ei.error', color='red')
        self.progress_icon = qta.icon('mdi6.progress-clock', color='orange')

    def add_icons_to_buttons(self):
        self.select_all_button.setIcon(self.select_all_icon.pixmap(QSize(16, 16)))
        self.remove_all_button.setIcon(self.remove_all_icon.pixmap(QSize(16, 16)))
        self.start_generating_button.setIcon(self.start_generating_icon.pixmap(QSize(16, 16)))
        self.rec_dir_select_button.setIcon(self.open_folder_icon.pixmap(QSize(16, 16)))
        self.Recording_path_browse_button.setIcon(self.open_folder_icon.pixmap(QSize(16, 16)))
        self.ouput_path_browse_button.setIcon(self.open_folder_icon.pixmap(QSize(16, 16)))
        self.out_dir_select_button.setIcon(self.open_folder_icon.pixmap(QSize(16, 16)))
        self.schedule_for_run_button.setIcon(self.schedule_later_icon.pixmap(QSize(16, 16)))
        self.cancel_schedule_button.setIcon(self.cancel_icon.pixmap(QSize(16, 16)))
        self.dump_logs_button.setIcon(self.dump_log_icon.pixmap(QSize(16, 16)))
        self.schedule_more_button.setIcon(self.schedule_later_icon.pixmap(QSize(16, 16)))
        self.show_scheduled_runs_button.setIcon(self.show_list_icon.pixmap(QSize(16, 16)))
        self.open_video_gen_video_stat_button.setIcon(self.video_and_pdf_icon.pixmap(QSize(20, 20)))
        self.open_video_gen_video_only_widget_button.setIcon(self.video_icon.pixmap(QSize(20, 20)))
        self.open_video_gen_stat_only_widget_button.setIcon(self.pdf_icon.pixmap(QSize(20, 20)))
        self.open_video_gen_progress_widget_button.setIcon(self.progress_icon.pixmap(QSize(20, 20)))
        self.open_viewer_3d_widget_button.setIcon(self.three_d_visualization_icon.pixmap(QSize(20, 20)))
        self.bist_a_icon_label.setPixmap(self.video_icon.pixmap(QSize(32, 32)))
        self.bist_a_icon_label_2.setPixmap(self.graph_icon.pixmap(QSize(32, 32)))

    def update_max_parallel_processes(self):
        self.no_of_process_spinbox.setMaximum(cpu_count())
        self.add_error_message_on_tooltip(self.no_parallel_processes_label, "Max CPU available = {0}".format(cpu_count()))

    def launch_viewer_3d(self):
        # self.write_to_config_file()
        # self.threadpool = QThreadPool()
        self.viewer_3d_widget = viewer_window.CreateGraphWidget()
        # style_sheet = open("dark_orange.qss", 'r').read()
        # # multiprocessing.freeze_support()
        # self.viewer_3d_widget.setStyleSheet(style_sheet)
        # self.start_generating_videos_and_report()
        current_recording_chosen = str(self.recording_path_line_edit.text())
        current_csv_path = str(self.output_path_line_edit.text())
        recording_data = RecordingData(current_recording_chosen, self.logger)
        recording_stats = recording_data.get_recording_stats()
        world_model_mbw_dict = json.loads(recording_stats['WorldModelData'])
        self.viewer_3d_widget.set_world_model(world_model_mbw_dict, current_recording_chosen, recording_stats['recording_id'])
        key = "5RHSBWLOxVDRnlKdrKcG9jP4wfj3OS1ieKlsXR32hoo="
        self.viewer_3d_widget.load_csv_to_df(current_csv_path, key)
        self.viewer_3d_widget.show()


    def connect_all_signals_to_slots(self):
        self.open_viewer_3d_widget_button.clicked.connect(self.change_widget_to_viewer_3d)
        self.Lauch_viewer3d_application.clicked.connect(self.launch_viewer_3d)
        self.open_video_gen_video_stat_button.clicked.connect(self.change_widget_to_video_gen_video_and_stat)
        self.open_video_gen_stat_only_widget_button.clicked.connect(self.change_widget_to_video_gen_stat_only)
        self.open_video_gen_video_only_widget_button.clicked.connect(self.change_widget_to_video_gen_video_only)
        self.open_video_gen_progress_widget_button.clicked.connect(self.change_widget_to_video_gen_in_progress)
        self.start_generating_button.clicked.connect(self.generate_config_file)
        self.rec_dir_select_button.clicked.connect(self.open_vid_gen_rec_dir_file_dialog)
        self.out_dir_select_button.clicked.connect(self.open_vid_gen_output_dir_file_dialog)
        self.rec_directory_line_edit.textChanged.connect(self.new_valid_rec_dir_selected)
        self.recording_path_line_edit.textChanged.connect(self.validate_viewer3D_rec_path)
        self.output_path_line_edit.textChanged.connect(self.validate_csv_path)
        self.out_dir_line_edit.textChanged.connect(self.validate_output_dir_path)
        self.Recording_path_browse_button.clicked.connect(self.open_rec_path_browse_option)
        self.ouput_path_browse_button.clicked.connect(self.load_csv_path_option)
        self.fiducial_pt_checkbox.clicked.connect(self.check_if_any_marker_is_checked)
        # self.superimposition_tagged_frame.clicked.connect(self.generate_tagged_frame_only)
        self.face_mesh_checkbox.clicked.connect(self.check_if_any_marker_is_checked)
        self.optitrack_markers_checkbox.clicked.connect(self.check_if_any_marker_is_checked)
        self.select_all_button.clicked.connect(self.vid_gen_select_all_recordings)
        self.remove_all_button.clicked.connect(self.vid_gen_remove_all_recordings)
        self.dump_logs_button.clicked.connect(self.dump_all_logs_to_file)
        self.schedule_more_button.clicked.connect(self.change_widget_to_schedule_more)
        self.schedule_for_run_button.clicked.connect(self.schedule_for_run)
        self.cancel_schedule_button.clicked.connect(self.cancel_schedule_action)
        self.show_scheduled_runs_button.clicked.connect(self.show_scheduled_runs_window)
        self.signals.display_log.connect(self.display_log)
        self.signals.auto_refresh_sessions_window.connect(self.populate_scheduled_runs_window)
        self.signals.update_current_run_videos.connect(self.update_videos_in_scheduled_run)
        self.signals.mark_video_with_icon.connect(self.mark_video_with_icon)
        self.video_type_combobox.currentTextChanged.connect(self.video_type_changed)
        self.filter_video_combobox.currentTextChanged.connect(self.video_filter_option_changed)
        self.signals.log_collection_in_progress.connect(self.handle_log_collection_in_progress)
        self.signals.log_collection_percentage.connect(self.handle_log_collection_percentage)
        self.signals.update_progressbar_video_gen.connect(self.show_or_hide_video_gen_progressbar_for_current_session)
        self.signals.update_progressbar_report_gen.connect(self.show_or_hide_report_gen_progressbar_for_current_session)

    def video_filter_option_changed(self, text):
        self.new_valid_rec_dir_selected(self.rec_directory_line_edit.text())
        self.check_validity_of_all_inputs()


    def load_prev_config_file_if_exists(self):
        if os.path.exists('config.ini'):
            config = configparser.ConfigParser()
            config.read('config.ini')
            self.rec_directory_line_edit.setText(config['system_settings']['videos_path'])
            self.out_dir_line_edit.setText(config['system_settings']['output_path'])
            self.no_of_process_spinbox.setValue(int(config['system_settings']['no_of_threads']))
            if eval(config['video_settings']['generate_only_tagged_frames']):
                self.only_tagged_frame_checkbox.setChecked(True)
            if eval(config['video_settings']['draw_fiducial_points']):
                self.fiducial_pt_checkbox.setChecked(True)
            if eval(config['video_settings']['draw_face_mesh']):
                self.face_mesh_checkbox.setChecked(True)
            if eval(config['video_settings']['draw_optitrack_markers']):
                self.optitrack_markers_checkbox.setChecked(True)
            self.synced_frame_sampler_spinbox.setValue(int(config['video_settings']['synced_frame_samplr']))
            selected_videos = [x.strip() for x in config['video_settings']['videos_to_process'].split('\n')]
            img_scale_map = {'2':'1296 x 972', '4':'648 x 486'}
            img_scale = config['video_settings']['image_scale']
            gen_val_rep = config['video_settings']['generate_validation_report']
            gen_vid = config['video_settings']['generate_video']
            gen_depth_vid = config['video_settings']['generate_depth_video']
            self.vid_resolution_combobox.setCurrentText(img_scale_map[img_scale])
            if gen_val_rep == 'True':
                if gen_vid == 'True' and gen_depth_vid == 'False':
                    self.video_type_combobox.setCurrentText(MPIC_VIDEO_OPTION)
                    self.open_video_gen_video_stat_button.click()
                elif gen_vid == 'False' and gen_depth_vid == 'True':
                    self.video_type_combobox.setCurrentText(SUPERIMPOSED_VIDEO_OPTION)
                    self.open_video_gen_video_stat_button.click()
                elif gen_vid == 'False' and gen_depth_vid == 'False':
                    self.open_video_gen_stat_only_widget_button.click()
            elif gen_val_rep == 'False':
                if gen_vid == 'True' and gen_depth_vid == 'False':
                    self.video_type_combobox.setCurrentText(MPIC_VIDEO_OPTION)
                    self.open_video_gen_video_only_widget_button.click()
                elif gen_vid == 'False' and gen_depth_vid == 'True':
                    self.video_type_combobox.setCurrentText(SUPERIMPOSED_VIDEO_OPTION)
                    self.open_video_gen_video_only_widget_button.click()
            self.all_valid_recording_checkboxes = []
            for video in self.all_recording_checkboxes:
                if video.text() in selected_videos:
                    video.setChecked(True)
                    self.all_valid_recording_checkboxes.append(video)

    def cancel_schedule_action(self):
        self.change_widget_to_video_gen_in_progress()
        self.block_unblock_widgets_from_unnecessary_interaction(block=True)

    def add_border_around_button(self, button):
        button.setStyleSheet(
            "border: 2px solid QLinearGradient( x1: 0, y1: 0, x2: 0, y2: 1, stop: 0 #ffa02f, stop: 1 #d7801a);")

    def remove_border_around_button(self, button):
        button.setStyleSheet(
            "border: none")

    def change_widget_to_viewer_3d(self):
        self.generation_option = 'DataFrame only'
        self.video_gen_widget.hide()
        self.video_gen_in_progress_widget.hide()
        # self.viewer_3d_widget = QWidget(self.working_area_frame)
        self.viewer_3d_widget.show()
        self.Lauch_viewer3d_application.setDisabled(True)
        self.output_path_line_edit.setDisabled(True)
        self.ouput_path_browse_button.setDisabled(True)
        self.remove_border_around_button(self.open_video_gen_video_stat_button)
        self.remove_border_around_button(self.open_video_gen_video_only_widget_button)
        self.remove_border_around_button(self.open_video_gen_stat_only_widget_button)
        self.add_border_around_button(self.open_viewer_3d_widget_button)
        self.remove_border_around_button(self.open_video_gen_progress_widget_button)

    def change_widget_to_video_gen_video_and_stat(self):
        self.generation_option = 'Video and Validation Report'
        curr_text = self.video_type_combobox.currentText()
        if curr_text == SUPERIMPOSED_VIDEO_OPTION:
            self.fiducial_pt_checkbox.setVisible(False)
            self.face_mesh_checkbox.setVisible(False)
            self.optitrack_markers_checkbox.setVisible(False)
            self.only_tagged_frame_checkbox.setVisible(False)
            # self.superimposition_tagged_frame.setVisible(True)
            self.video_type_combobox.setVisible(True)
            self.video_type_label.setVisible(True)
            self.synced_frame_sampler_label.setVisible(True)
            self.synced_frame_sampler_spinbox.setVisible(True)
            self.filter_video_combobox.setCurrentText(MPIC_KINECT_OPTION)

        elif curr_text == MPIC_VIDEO_OPTION:
            self.fiducial_pt_checkbox.setVisible(True)
            self.face_mesh_checkbox.setVisible(True)
            self.optitrack_markers_checkbox.setVisible(True)
            self.only_tagged_frame_checkbox.setVisible(True)
            # self.superimposition_tagged_frame.setVisible(False)
            self.video_type_combobox.setVisible(True)
            self.video_type_label.setVisible(True)
            self.synced_frame_sampler_label.setVisible(False)
            self.synced_frame_sampler_spinbox.setVisible(False)
            self.filter_video_combobox.setCurrentText(MPIC_OPTITRACK_OPTION)
        self.vid_resolution_combobox.setVisible(True)
        self.vid_resolution_label.setVisible(True)
        self.video_settings_group_box.setTitle(
            QCoreApplication.translate("MainWindow", u"Video / Statistics Settings", None))
        self.viewer_3d_widget.hide()
        self.video_gen_in_progress_widget.hide()
        self.video_gen_widget.show()
        self.add_border_around_button(self.open_video_gen_video_stat_button)
        self.remove_border_around_button(self.open_video_gen_video_only_widget_button)
        self.remove_border_around_button(self.open_video_gen_stat_only_widget_button)
        self.remove_border_around_button(self.open_viewer_3d_widget_button)
        self.remove_border_around_button(self.open_video_gen_progress_widget_button)

    def change_widget_to_video_gen_stat_only(self):
        self.generation_option = 'Validation Report Only'
        self.vid_resolution_combobox.setVisible(False)
        self.vid_resolution_label.setVisible(False)
        self.fiducial_pt_checkbox.setVisible(False)
        self.face_mesh_checkbox.setVisible(False)
        self.optitrack_markers_checkbox.setVisible(False)
        self.video_type_combobox.setVisible(False)
        self.video_type_label.setVisible(False)
        self.only_tagged_frame_checkbox.setVisible(True)
        self.synced_frame_sampler_label.setVisible(False)
        self.synced_frame_sampler_spinbox.setVisible(False)
        self.video_settings_group_box.setTitle(
            QCoreApplication.translate("MainWindow", u"Statistics Settings", None))
        self.viewer_3d_widget.hide()
        self.video_gen_in_progress_widget.hide()
        self.video_gen_widget.show()
        self.remove_border_around_button(self.open_video_gen_video_stat_button)
        self.remove_border_around_button(self.open_video_gen_video_only_widget_button)
        self.add_border_around_button(self.open_video_gen_stat_only_widget_button)
        self.remove_border_around_button(self.open_viewer_3d_widget_button)
        self.remove_border_around_button(self.open_video_gen_progress_widget_button)

    def change_widget_to_video_gen_video_only(self):
        self.generation_option = 'Video Only'
        curr_text = self.video_type_combobox.currentText()
        if curr_text == SUPERIMPOSED_VIDEO_OPTION:
            self.fiducial_pt_checkbox.setVisible(False)
            self.face_mesh_checkbox.setVisible(False)
            self.optitrack_markers_checkbox.setVisible(False)
            self.only_tagged_frame_checkbox.setVisible(False)
            # self.superimposition_tagged_frame.setVisible(True)
            self.video_type_combobox.setVisible(True)
            self.video_type_label.setVisible(True)
            self.synced_frame_sampler_label.setVisible(True)
            self.synced_frame_sampler_spinbox.setVisible(True)
            self.filter_video_combobox.setCurrentText(MPIC_KINECT_OPTION)

        elif curr_text == MPIC_VIDEO_OPTION:
            self.fiducial_pt_checkbox.setVisible(True)
            self.face_mesh_checkbox.setVisible(True)
            self.optitrack_markers_checkbox.setVisible(True)
            self.only_tagged_frame_checkbox.setVisible(True)
            # self.superimposition_tagged_frame.setVisible(False)
            self.video_type_combobox.setVisible(True)
            self.video_type_label.setVisible(True)
            self.synced_frame_sampler_label.setVisible(False)
            self.synced_frame_sampler_spinbox.setVisible(False)
            self.filter_video_combobox.setCurrentText(MPIC_OPTITRACK_OPTION)
        self.vid_resolution_combobox.setVisible(True)
        self.vid_resolution_label.setVisible(True)
        # self.fiducial_pt_checkbox.setVisible(True)
        # self.face_mesh_checkbox.setVisible(True)
        # self.optitrack_markers_checkbox.setVisible(True)
        # self.video_type_combobox.setVisible(True)
        # self.video_type_label.setVisible(True)
        # self.synced_frame_sampler_label.setVisible(False)
        # self.synced_frame_sampler_spinbox.setVisible(False)
        self.video_settings_group_box.setTitle(
            QCoreApplication.translate("MainWindow", u"Video Settings", None))
        self.viewer_3d_widget.hide()
        self.video_gen_in_progress_widget.hide()
        self.video_gen_widget.show()
        self.remove_border_around_button(self.open_video_gen_video_stat_button)
        self.add_border_around_button(self.open_video_gen_video_only_widget_button)
        self.remove_border_around_button(self.open_video_gen_stat_only_widget_button)
        self.remove_border_around_button(self.open_viewer_3d_widget_button)
        self.remove_border_around_button(self.open_video_gen_progress_widget_button)

    def change_widget_to_video_gen_in_progress(self):
        self.viewer_3d_widget.hide()
        self.video_gen_widget.hide()
        self.video_gen_in_progress_widget.show()
        self.remove_border_around_button(self.open_video_gen_video_stat_button)
        self.remove_border_around_button(self.open_video_gen_video_only_widget_button)
        self.remove_border_around_button(self.open_video_gen_stat_only_widget_button)
        self.remove_border_around_button(self.open_viewer_3d_widget_button)
        self.add_border_around_button(self.open_video_gen_progress_widget_button)

    def change_widget_to_schedule_more(self):
        self.open_video_gen_video_stat_button.setEnabled(True)
        self.open_video_gen_video_only_widget_button.setEnabled(True)
        self.open_video_gen_stat_only_widget_button.setEnabled(True)
        self.open_video_gen_video_stat_button.click()

    @pyqtSlot()
    def show_or_hide_video_gen_progressbar_for_current_session(self, show):
        self.currently_processing_video.setVisible(show)
        self.video_gen_progress_bar.setVisible(show)
        self.label_12.setVisible(show)

    @pyqtSlot()
    def show_or_hide_report_gen_progressbar_for_current_session(self, show):
        self.currently_processing_video.setVisible(show)
        self.report_gen_progress_bar.setVisible(show)
        self.label_13.setVisible(show)

    @pyqtSlot()
    def handle_log_collection_percentage(self, percentage):
        self.dump_logs_button.setText("Dumping Logs, Please Wait... {}%".format(percentage))

    @pyqtSlot()
    def handle_log_collection_in_progress(self, in_progress_flag):
        if in_progress_flag:
            print("started_collecting_logs")
            self.dump_logs_button.setDisabled(True)
            self.dump_logs_button.setText("Dumping Logs, Please Wait... 0%")
        else:
            print("log collection ended")
            dlg = QMessageBox(self.main_window)
            self.dump_logs_button.setDisabled(False)
            self.dump_logs_button.setText("Dump Logs")
            dlg.setWindowTitle("Log Dump Successful!!")
            dlg.setText("""Logs collected. Please hand over the following to us for further debugging.
        1. Console Logs
        2. {0}/logs.zip""".format(os.getcwd()))
            dlg.exec()

    @pyqtSlot()
    def video_type_changed(self):
        curr_text = self.video_type_combobox.currentText()
        if curr_text == SUPERIMPOSED_VIDEO_OPTION:
            self.fiducial_pt_checkbox.setVisible(False)
            self.face_mesh_checkbox.setVisible(False)
            self.optitrack_markers_checkbox.setVisible(False)
            self.only_tagged_frame_checkbox.setVisible(False)
            self.synced_frame_sampler_label.setVisible(True)
            self.synced_frame_sampler_spinbox.setVisible(True)
            self.filter_video_combobox.setCurrentText(MPIC_KINECT_OPTION)
            self.only_tagged_frame_checkbox.setChecked(False)
            # self.superimposition_tagged_frame.setVisible(True)
        elif curr_text == MPIC_VIDEO_OPTION:
            self.fiducial_pt_checkbox.setVisible(True)
            self.face_mesh_checkbox.setVisible(True)
            self.optitrack_markers_checkbox.setVisible(True)
            self.only_tagged_frame_checkbox.setVisible(True)
            # self.superimposition_tagged_frame.setVisible(False)
            self.synced_frame_sampler_label.setVisible(False)
            self.synced_frame_sampler_spinbox.setVisible(False)
            self.filter_video_combobox.setCurrentText(MPIC_OPTITRACK_OPTION)


    @pyqtSlot()
    def clean_up_video_gen_in_progress(self):
        while self.video_name_label_list != []:
            self.video_name_label_list[-1].deleteLater()
            self.video_name_label_list.pop()
        while self.video_status_icon_list != []:
            self.video_status_icon_list[-1].deleteLater()
            self.video_status_icon_list.pop()

    @pyqtSlot()
    def populate_scheduled_runs_window(self):
        table = self.scheduled_runs_window.show_scheduled_ui.scheduled_runs_table
        table.setEditTriggers(QTableWidget.NoEditTriggers)
        table.setRowCount(0)
        table.cellPressed.connect(self.show_details_of_a_scheduled_run_on_click)
        header = table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeToContents)
        header.setSectionResizeMode(0, QHeaderView.Stretch)
        settings_table = self.scheduled_runs_window.show_scheduled_ui.system_video_settings_table
        header = settings_table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeToContents)
        header.setSectionResizeMode(0, QHeaderView.Stretch)
        settings_table.setRowCount(0)
        videos_table = self.scheduled_runs_window.show_scheduled_ui.selected_videos_table
        header = videos_table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeToContents)
        header.setSectionResizeMode(0, QHeaderView.Stretch)
        videos_table.setRowCount(0)
        for row in self.scheduled_runs_completed_list + self.scheduled_runs_list:
            rowPosition = table.rowCount()
            table.insertRow(rowPosition)
            table.setItem(rowPosition, 0, QTableWidgetItem(str(row['run_id'])))
            table.setItem(rowPosition, 1, QTableWidgetItem(row['scheduled_at'].strftime("%d/%m/%Y, %H:%M:%S")))
            option = "Invalid Option"
            if row['generate_report_flag']:
                if row['generate_video_flag'] and not row['generate_depth_video']:
                    option = "MPIC Video and Validation Report"

                elif not row['generate_video_flag'] and row['generate_depth_video']:
                    option = "Depth Video and Validation Report"

                elif not row['generate_video_flag'] and not row['generate_depth_video']:
                    option = "Validation Report Only"

            else:
                if row['generate_video_flag'] and not row['generate_depth_video']:
                    option = "MPIC Video Only"

                elif not row['generate_video_flag'] and row['generate_depth_video']:
                    option = "Depth Video Only"

            table.setItem(rowPosition, 2, QTableWidgetItem(humanize.naturaltime(row['status'])))
            dict_to_show = {s: dict(row['config'].items(s)) for s in row['config'].sections()}
            if 'video_results' in row:
                dict_to_show['video_results'] = row['video_results']
            self.scheduled_runs_details_dict[row['run_id']] = [dict_to_show, option]

    @pyqtSlot()
    def show_details_of_a_scheduled_run_on_click(self, row, col):
        print(self.scheduled_runs_details_dict)
        table = self.scheduled_runs_window.show_scheduled_ui.scheduled_runs_table
        for row_num in range(table.rowCount()):
            for col_num in range(table.columnCount()):
                if row_num == row:
                    table.item(row_num, col_num).setBackground(QColor(0, 0, 0))
                else:
                    table.item(row_num, col_num).setBackground(QColor(38, 38, 38))
        dictionary = self.scheduled_runs_details_dict[row][0]
        option = self.scheduled_runs_details_dict[row][1]
        settings_table = self.scheduled_runs_window.show_scheduled_ui.system_video_settings_table
        header = settings_table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeToContents)
        header.setSectionResizeMode(0, QHeaderView.Stretch)
        settings_table.setRowCount(0)
        rowPosition = settings_table.rowCount()
        settings_table.insertRow(rowPosition)
        settings_table.setItem(rowPosition, 0, QTableWidgetItem("Generate"))
        settings_table.setItem(rowPosition, 1,
                               QTableWidgetItem(option))
        rowPosition = settings_table.rowCount()
        settings_table.insertRow(rowPosition)
        settings_table.setItem(rowPosition, 0, QTableWidgetItem("Recordings Path"))
        settings_table.setItem(rowPosition, 1, QTableWidgetItem(dictionary['system_settings']['videos_path']))
        rowPosition = settings_table.rowCount()
        settings_table.insertRow(rowPosition)
        settings_table.setItem(rowPosition, 0, QTableWidgetItem("Video/Statistics Path"))
        settings_table.setItem(rowPosition, 1, QTableWidgetItem(dictionary['system_settings']['output_path']))
        rowPosition = settings_table.rowCount()
        settings_table.insertRow(rowPosition)
        settings_table.setItem(rowPosition, 0, QTableWidgetItem("No. of Parallel Processes"))
        settings_table.setItem(rowPosition, 1, QTableWidgetItem(dictionary['system_settings']['no_of_threads']))
        settings_table.setEditTriggers(QTableWidget.NoEditTriggers)
        if option == 'Depth Video and Validation Report' or option == 'Depth Video Only':
            rowPosition = settings_table.rowCount()
            settings_table.insertRow(rowPosition)
            settings_table.setItem(rowPosition, 0, QTableWidgetItem("Bin File Processing Interval"))
            settings_table.setItem(rowPosition, 1,
                                   QTableWidgetItem(dictionary['video_settings']['synced_frame_samplr']))
            rowPosition = settings_table.rowCount()
            settings_table.insertRow(rowPosition)
            settings_table.setItem(rowPosition, 0, QTableWidgetItem("Video Resolution"))
            resolution_map = {'2': '1296 x 972', '4': '648 x 486'}
            settings_table.setItem(rowPosition, 1,
                                   QTableWidgetItem(resolution_map[dictionary['video_settings']['image_scale']]))
        if option == 'MPIC Video and Validation Report' or option == 'MPIC Video Only':
            rowPosition = settings_table.rowCount()
            settings_table.insertRow(rowPosition)
            settings_table.setItem(rowPosition, 0, QTableWidgetItem("Generate Only Tagged Frames"))
            settings_table.setItem(rowPosition, 1,
                                   QTableWidgetItem(dictionary['video_settings']['generate_only_tagged_frames']))
            rowPosition = settings_table.rowCount()
            settings_table.insertRow(rowPosition)
            settings_table.setItem(rowPosition, 0, QTableWidgetItem("Draw Fiducial Points"))
            settings_table.setItem(rowPosition, 1, QTableWidgetItem(dictionary['video_settings']['draw_fiducial_points']))
            rowPosition = settings_table.rowCount()
            settings_table.insertRow(rowPosition)
            settings_table.setItem(rowPosition, 0, QTableWidgetItem("Draw Face Mesh"))
            settings_table.setItem(rowPosition, 1, QTableWidgetItem(dictionary['video_settings']['draw_face_mesh']))
            rowPosition = settings_table.rowCount()
            settings_table.insertRow(rowPosition)
            settings_table.setItem(rowPosition, 0, QTableWidgetItem("Draw Optitrack Markers"))
            settings_table.setItem(rowPosition, 1, QTableWidgetItem(dictionary['video_settings']['draw_optitrack_markers']))
            rowPosition = settings_table.rowCount()
            settings_table.insertRow(rowPosition)
            settings_table.setItem(rowPosition, 0, QTableWidgetItem("Video Resolution"))
            resolution_map = {'2':'1296 x 972', '4':'648 x 486'}
            settings_table.setItem(rowPosition, 1, QTableWidgetItem(resolution_map[dictionary['video_settings']['image_scale']]))
        selected_videos = [x.strip() for x in dictionary['video_settings']['videos_to_process'].strip().split('\n')]
        videos_table = self.scheduled_runs_window.show_scheduled_ui.selected_videos_table
        videos_table.setEditTriggers(QTableWidget.NoEditTriggers)
        header.setSectionResizeMode(QHeaderView.ResizeToContents)
        header.setSectionResizeMode(0, QHeaderView.Stretch)
        videos_table.setRowCount(0)
        for video in selected_videos:
            rowPosition = videos_table.rowCount()
            videos_table.insertRow(rowPosition)
            videos_table.setItem(rowPosition, 0, QTableWidgetItem(video))
            if 'video_results' in dictionary:
                videos_table.setItem(rowPosition, 1, QTableWidgetItem(dictionary['video_results'][video]))
        header = videos_table.horizontalHeader()


    def show_scheduled_runs_window(self):
        self.populate_scheduled_runs_window()
        self.scheduled_runs_window.show()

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
        with open("config.ini", 'w') as example:
            config.write(example)

    @pyqtSlot()
    def update_videos_in_scheduled_run(self, videos_list):
        self.clean_up_video_gen_in_progress()
        self.change_widget_to_video_gen_in_progress()
        self.populate_in_progress_widget(videos_list)

    @pyqtSlot()
    def mark_video_with_icon(self, video_name, icon):
        icon_map = {'success': self.success_icon.pixmap(QSize(16, 16)),
                    'failed': self.failed_icon.pixmap(QSize(16, 16)),
                    'in_progress': self.in_progress_icon.pixmap(QSize(16, 16)),
                    'incompatible': self.incompatible_icon.pixmap(QSize(16, 16))
                    }
        video_names_list = [x.text() for x in self.video_name_label_list]
        index = video_names_list.index(video_name)
        self.video_status_icon_list[index].setPixmap(icon_map[icon])

    def populate_in_progress_widget(self, scheduled_recordings=None):
        self.video_gen_progress_bar.setVisible(False)
        self.report_gen_progress_bar.setVisible(False)
        self.currently_processing_video.setVisible(False)
        self.label_12.setVisible(False)
        self.label_13.setVisible(False)
        self.videos_to_process_list = []
        self.summary = {}
        self.summary['Start Time'] = datetime.now()
        self.summary_start_time_label.setText(str(self.summary['Start Time'].strftime("%d/%m/%Y, %H:%M:%S")))
        recordings_to_process = []
        if scheduled_recordings == None:
            for video in self.all_recording_checkboxes:
                if video.isChecked():
                    recordings_to_process.append(video.text())
        else:
            recordings_to_process = scheduled_recordings
        self.report_gen_progress_list = ['']*len(recordings_to_process)
        self.video_gen_progress_list = ['']*len(recordings_to_process)
        self.video_name_label_list = ['']*len(recordings_to_process)
        self.video_status_icon_list = ['']*len(recordings_to_process)
        self.summary['Total Recordings'] = len(recordings_to_process)
        self.summary['Success'] = 0
        self.summary['Failed'] = 0
        self.summary['Remaining'] = self.summary['Total Recordings']
        self.summary['Elapsed Time'] = datetime.now() - self.summary['Start Time']
        for ind in range(len(recordings_to_process)):
            video = recordings_to_process[ind]
            self.add_single_entry_to_videos_to_process_list(video, ind)


    def add_single_entry_to_videos_to_process_list(self, video_name, ind):
        self.video_name_label_list[ind] = QLabel(self.all_videos_progress_frame)
        self.video_name_label_list[ind].setObjectName(u"video_name_label_{}".format(ind))
        self.gridLayout_7.addWidget(self.video_name_label_list[ind], ind, 1, 1, 1)
        self.video_status_icon_list[ind] = QLabel(self.all_videos_progress_frame)
        self.video_status_icon_list[ind].setObjectName(u"video_status_icon_{}".format(ind))
        self.video_status_icon_list[ind].setMaximumSize(QSize(16, 16777215))
        self.gridLayout_7.addWidget(self.video_status_icon_list[ind], ind, 0, 1, 1)
        self.video_name_label_list[ind].setText(QCoreApplication.translate("MainWindow", video_name, None))

    def get_video_name_label_list(self):
        return self.video_name_label_list

    def block_unblock_widgets_from_unnecessary_interaction(self, block):
        self.open_video_gen_video_stat_button.setEnabled(not block)
        self.open_video_gen_video_only_widget_button.setEnabled(not block)
        self.open_video_gen_stat_only_widget_button.setEnabled(not block)
        self.open_viewer_3d_widget_button.setEnabled(not block)
        self.schedule_for_run_button.setVisible(block)
        self.cancel_schedule_button.setVisible(block)
        self.start_generating_button.setVisible(not block)
        if block:
            self.open_video_gen_progress_widget_button.setText("  Progress                          ")
        else:
            self.open_video_gen_progress_widget_button.setText("  Results                           ")
        if block:
            self.add_error_message_on_tooltip(self.open_video_gen_video_stat_button, "Recordings Generation in progress. Please wait until it finishes.")
            self.add_error_message_on_tooltip(self.open_video_gen_video_only_widget_button, "Recordings Generation in progress. Please wait until it finishes.")
            self.add_error_message_on_tooltip(self.open_video_gen_stat_only_widget_button, "Recordings Generation in progress. Please wait until it finishes.")
        else:
            self.add_error_message_on_tooltip(self.open_video_gen_video_stat_button, None)
            self.add_error_message_on_tooltip(self.open_video_gen_video_only_widget_button, None)
            self.add_error_message_on_tooltip(self.open_video_gen_stat_only_widget_button, None)

    def start_generating_videos_and_report(self):
        # multiprocessing.freeze_support()
        self.no_of_files_processed = Value('d', 0.0)
        self.report_gen_percentage = Value('d', 0.0)
        self.process_operation_success = Value('b', True)
        self.clean_up_video_gen_in_progress()
        self.worker = GenerateVideoAndReport(self,
                                             self.no_of_files_processed,
                                             self.report_gen_percentage,
                                             self.process_operation_success,
                                             self.logger)
        self.timer.start(1000)
        self.change_widget_to_video_gen_in_progress()
        self.populate_in_progress_widget()
        self.block_unblock_widgets_from_unnecessary_interaction(block=True)
        self.open_video_gen_progress_widget_button.setVisible(True)
        self.logger.log("Spawning a worker thread and staring to generate videos.", logging.INFO)
        self.threadpool.start(self.worker)

    def save_data_for_scheduled_run(self):
        data_to_save = {}
        config = configparser.ConfigParser()
        config.add_section("system_settings")
        config.add_section("video_settings")
        resolution = self.vid_resolution_combobox.currentText()
        resolution_map = {'1296 x 972': '2', '648 x 486': '4', '324 x 243': '8'}
        resolution = resolution_map[resolution]
        generation_option = self.generation_option
        generate_report_map = {'Video and Validation Report': 'True', 'Video Only': 'False',
                               'Validation Report Only': 'True'}
        generate_video_map = {'Video and Validation Report': 'True', 'Video Only': 'True',
                              'Validation Report Only': 'False'}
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
        # config.set("video_settings", "generate_only_tagged_frames", str(self.superimposition_tagged_frame.isChecked()))
        config.set("video_settings", "draw_fiducial_points", str(self.fiducial_pt_checkbox.isChecked()))
        config.set("video_settings", "draw_face_mesh", str(self.face_mesh_checkbox.isChecked()))
        config.set("video_settings", "draw_optitrack_markers", str(self.optitrack_markers_checkbox.isChecked()))
        config.set("video_settings", "image_scale", resolution)
        config.set("video_settings", "generate_validation_report", generate_report_map[generation_option])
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
        data_to_save['scheduled_at'] = datetime.now()
        data_to_save['generate_video_flag'] = generate_video_flag
        data_to_save['generate_depth_video'] = eval(depth_generate_flag)
        data_to_save['generate_report_flag'] = eval(generate_report_map[generation_option])
        data_to_save['config'] = config
        data_to_save['status'] = 'Waiting'
        #unique identifier for each scheduled run. Useful for showing details in the table widget
        data_to_save['run_id'] = self.curr_row_num
        self.curr_row_num += 1
        self.scheduled_runs_list.append(data_to_save) #self.main_window.scheduled_runs_completed_list
        self.block_unblock_widgets_from_unnecessary_interaction(block=True)
        self.change_widget_to_video_gen_in_progress()

    def schedule_for_run(self):
        status = self.check_validity_of_all_inputs()
        if status == "no errors or warnings":
            dlg = CustomDialog("Schedule for run?", self.main_window)
            if dlg.exec():
                self.save_data_for_scheduled_run()
            else:
                print("cancelled by user")
        if status == "only warnings":
            dlg = CustomDialog("BIST Analyzer found active warnings.\nStill schedule for run?", self.main_window)
            if dlg.exec():
                self.save_data_for_scheduled_run()
            else:
                print("cancelled by user")
        if status == "errors found":
            print("do not generate")

    def generate_config_file(self):
        self.logger.log("Start Generating button clicked.", logging.INFO)
        status = self.check_validity_of_all_inputs()
        if status == "no errors or warnings":
            self.logger.log("No errors or warning found.", logging.INFO)
            dlg = CustomDialog("Do you wish to continue?", self.main_window)
            if dlg.exec():
                self.write_to_config_file()
                self.start_generating_videos_and_report()
            else:
                self.logger.log("User cancelled the session start.", logging.INFO)
        if status == "only warnings":
            self.logger.log("Active warnings found.", logging.INFO)
            dlg = CustomDialog("BIST Analyzer found active warnings.\nDo you wish to continue?", self.main_window)
            if dlg.exec():
                self.write_to_config_file()
                self.start_generating_videos_and_report()
            else:
                self.logger.log("User cancelled the session start.", logging.INFO)
        if status == "errors found":
            self.logger.log("Errors in inputs found, Session cannot be started.", logging.INFO)

    def check_validity_of_all_inputs(self):
        recordings_directory = self.rec_directory_line_edit.text()
        self.validate_recordings_dir_path(recordings_directory)
        output_directory = self.out_dir_line_edit.text()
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

    def update_recordings_based_on_video_type(self, all_recordings):
        output_recordings = []
        option_selected = self.filter_video_combobox.currentText()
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

    def validate_recordings_dir_path_for_viewer_3d(self, folder_path):
        self.recording_name = os.path.basename(folder_path)
        binary_path = os.path.join(folder_path, 'Binary')
        files_path = os.path.join(folder_path, 'Files')
        if os.path.exists(binary_path) and os.path.exists(files_path):
            if (os.path.isfile(os.path.join(files_path,'WorldModel.mbw'))) or (os.path.isfile(os.path.join(files_path,'WorldModel_EGLab.mbw'))):
                self.validation_stats['recordings_dir_viewer_3d'] = "Pass"
                self.update_error_strings()
                return True
        else:
            self.validation_stats['recordings_dir_viewer_3d'] = 'Invalid Folder, please choose the right directory'
            self.update_error_strings()
            return False

    def validate_csv_path_dir(self, folder_path):
        csv_base_name = os.path.basename(folder_path)
        csv_recording_name = csv_base_name[:-14]
        if csv_base_name[-4:] == '.csv':
            if csv_recording_name == self.recording_name:
                self.validation_stats['csv_validation'] = 'Pass'
                self.update_error_strings()
                return True
            else:
                self.validation_stats['csv_validation'] = "Incorrect CSV chosen, please choose the correct CSV"
                self.update_error_strings()
                return False
        else:
            self.validation_stats['csv_validation'] ='Please choose a CSV file appropriate to the recording chosen'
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
        draw_fiducial_points = self.fiducial_pt_checkbox.isChecked()
        draw_face_mesh = self.face_mesh_checkbox.isChecked()
        draw_optitrack_markers = self.optitrack_markers_checkbox.isChecked()
        return draw_fiducial_points, draw_face_mesh, draw_optitrack_markers

    def check_if_any_marker_is_checked(self):
        draw_fiducial_points, draw_face_mesh, draw_optitrack_markers = self.get_status_of_marker_checkboxes()
        video_type = self.video_type_combobox.currentText()
        if not draw_fiducial_points and not draw_face_mesh and not draw_optitrack_markers and video_type != SUPERIMPOSED_VIDEO_OPTION:
            self.validation_stats['drawing_markers'] = "None of the markers (fiducial points, face mesh or optitrack markers)\
are selected. Video will be generated without any annotations!"
            self.update_error_strings()
            return False
        if 'drawing_markers' in self.validation_stats:
            self.validation_stats.pop('drawing_markers')
        self.update_error_strings()
        return True

    def open_vid_gen_output_dir_file_dialog(self):
        self.vid_gen_out_path = QFileDialog.getExistingDirectory()
        self.out_dir_line_edit.setText(
            QCoreApplication.translate("MainWindow", self.vid_gen_out_path, None))

    def open_vid_gen_rec_dir_file_dialog(self):
        self.vid_gen_rec_path = QFileDialog.getExistingDirectory()
        self.rec_directory_line_edit.setText(
            QCoreApplication.translate("MainWindow", self.vid_gen_rec_path, None))

    def open_rec_path_browse_option(self):
        self.get_rec_path_viewer_3d = QFileDialog.getExistingDirectory()
        self.recording_path_line_edit.setText(
            QCoreApplication.translate("MainWindow", self.get_rec_path_viewer_3d, None))

    def load_csv_path_option(self):
        self.get_csv_path = QFileDialog.getOpenFileName()
        self.get_csv_path = self.get_csv_path[0]
        self.output_path_line_edit.setText(QCoreApplication.translate("MainWindow", self.get_csv_path, None))

    def vid_gen_select_all_recordings(self):
        for checkbox in self.all_recording_checkboxes:
            checkbox.setChecked(True)
        self.check_if_any_file_selected()

    def vid_gen_remove_all_recordings(self):
        for checkbox in self.all_recording_checkboxes:
            checkbox.setChecked(False)
        self.check_if_any_file_selected()

    def delete_all_recording_checkboxes(self):
        while self.all_recording_checkboxes != []:
            self.all_recording_checkboxes[-1].deleteLater()
            self.all_recording_checkboxes.pop()

    def get_selected_files(self):
        selected_files = []
        for curr_video in self.all_recording_checkboxes:
            if curr_video.isChecked():
                selected_files.append(curr_video.text())
        return selected_files

    def check_if_any_file_selected(self):
        selected_files = self.get_selected_files()
        if self.all_recording_checkboxes == []:
            if 'files_selection' in self.validation_stats:
                self.validation_stats.pop('files_selection')
            self.update_error_strings()
            self.all_recording_scroll_area_frame.setStyleSheet("")
            return
        if selected_files == []:
            self.validation_stats['files_selection'] = "No files are selected! Please select at least 1 file to \
begin!!"
            self.all_recording_scroll_area_frame.setStyleSheet(
                "QFrame#all_recording_scroll_area_frame {border: 2px solid red;}")
        else:
            if 'files_selection' in self.validation_stats:
                self.validation_stats.pop('files_selection')
            self.all_recording_scroll_area_frame.setStyleSheet("")
        self.update_error_strings()

    def update_valid_recordings_in_file_selection_tab(self):
        video_names = [os.path.basename(item) for item in self.valid_recordings]
        self.all_recording_checkboxes = [''] * len(video_names)
        for ind in range(len(video_names)):
            self.all_recording_checkboxes[ind] = QCheckBox(self.all_recording_scroll_area_frame)
            self.all_recording_checkboxes[ind].setObjectName("all_recording_checkboxes_{}".format(ind))
            self.verticalLayout_13.addWidget(self.all_recording_checkboxes[ind])
            self.all_recording_checkboxes[ind].setText(
                QCoreApplication.translate("MainWindow", video_names[ind], None))
            self.all_recording_checkboxes[ind].clicked.connect(self.check_if_any_file_selected)

    def new_valid_rec_dir_selected(self, new_folder_path):
        if self.validate_recordings_dir_path(new_folder_path):
            self.vid_gen_rec_path = new_folder_path
            self.delete_all_recording_checkboxes()
            self.update_valid_recordings_in_file_selection_tab()
            self.check_if_any_file_selected()
            self.update_error_strings()
        else:
            self.delete_all_recording_checkboxes()

    def validate_viewer3D_rec_path(self, folder_path):
        if not self.validate_recordings_dir_path_for_viewer_3d(folder_path):
            self.output_path_line_edit.setDisabled(True)
            self.ouput_path_browse_button.setDisabled(True)
            self.Lauch_viewer3d_application.setDisabled(True)
        else:
            self.output_path_line_edit.setDisabled(False)
            self.ouput_path_browse_button.setDisabled(False)

    def validate_csv_path(self, folder_path):
        if not self.validate_csv_path_dir(folder_path):
            self.Lauch_viewer3d_application.setDisabled(True)
        else:
            self.Lauch_viewer3d_application.setDisabled(False)

    def new_live_rec_path(self, new_folder_path):
        if not os.path.exists(new_folder_path):
            print("Folder does not exist")
        else:
            if os.path.exists(os.path.join(new_folder_path, 'Binary')) and os.path.exists(os.path.join(new_folder_path, 'Files')):
                print("Valid recording folder")

            else:
                print("Invalid recording folder")

    def add_error_message_on_tooltip(self, object, message=None):
        if message == None:
            message = ""
        else:
            message = u"<html><head/><body><p>{0}</p></body></html>".format(message)
        object.setToolTip(QCoreApplication.translate("MainWindow", message, None))

    def update_error_strings(self):
        error_msg = ""
        if 'recordings_dir' in self.validation_stats:
            self.add_error_message_on_tooltip(self.rec_dir_label, self.validation_stats['recordings_dir'])
            self.add_error_message_on_tooltip(self.rec_dir_error_label, self.validation_stats['recordings_dir'])
            self.add_error_message_on_tooltip(self.all_recording_scroll_area_frame, None)
            self.rec_dir_error_label.setPixmap(self.failed_icon.pixmap(QSize(16, 16)))
            self.all_recording_scroll_area_frame.setStyleSheet("")
            if 'files_selection' in self.validation_stats:
                self.validation_stats.pop('files_selection')
            error_msg += "ERROR : Invalid Recordings directory.\n{}\n\n".format(self.validation_stats['recordings_dir'])
        else:
            self.add_error_message_on_tooltip(self.rec_dir_label, None)
            self.add_error_message_on_tooltip(self.rec_dir_error_label, None)
            self.rec_dir_error_label.clear()

        if 'recordings_dir_viewer_3d' in  self.validation_stats:
            self.add_error_message_on_tooltip(self.viewer_3d_recordin_path_label, self.validation_stats['recordings_dir_viewer_3d'])
            self.add_error_message_on_tooltip(self.recording_path_viewer3d_icon,self.validation_stats['recordings_dir_viewer_3d'])
            self.recording_path_viewer3d_icon.setPixmap(self.failed_icon.pixmap(QSize(16, 16)))

            if self.validation_stats['recordings_dir_viewer_3d'] == "Pass":
                self.add_error_message_on_tooltip(self.viewer_3d_recordin_path_label, None)
                self.add_error_message_on_tooltip(self.recording_path_viewer3d_icon, None)
                self.recording_path_viewer3d_icon.clear()

        else:
            self.add_error_message_on_tooltip(self.viewer_3d_recordin_path_label, None)
            self.add_error_message_on_tooltip(self.recording_path_viewer3d_icon, None)
            self.recording_path_viewer3d_icon.clear()

        if 'csv_validation' in self.validation_stats:
            self.add_error_message_on_tooltip(self.output_path_label,self.validation_stats['csv_validation'])
            self.add_error_message_on_tooltip(self.output_pathviewer3d_icon,self.validation_stats['csv_validation'])
            self.output_pathviewer3d_icon.setPixmap(self.failed_icon.pixmap(QSize(16, 16)))
            if self.validation_stats['csv_validation'] == "Pass":
                self.add_error_message_on_tooltip(self.output_path_label, None)
                self.add_error_message_on_tooltip(self.output_pathviewer3d_icon, None)
                self.output_pathviewer3d_icon.clear()
        else:
            self.add_error_message_on_tooltip(self.output_path_label, None)
            self.add_error_message_on_tooltip(self.output_pathviewer3d_icon, None)
            self.output_pathviewer3d_icon.clear()

        if 'output_dir' in self.validation_stats:
            self.add_error_message_on_tooltip(self.out_dir_label, self.validation_stats['output_dir'])
            self.add_error_message_on_tooltip(self.out_dir_error_label, self.validation_stats['output_dir'])
            self.out_dir_error_label.setPixmap(self.failed_icon.pixmap(QSize(16, 16)))
            error_msg += "ERROR : Invalid Output Directory.\n{}\n\n".format(self.validation_stats['output_dir'])
        else:
            self.out_dir_error_label.clear()
            self.add_error_message_on_tooltip(self.out_dir_label, None)
            self.add_error_message_on_tooltip(self.out_dir_error_label, None)
        if 'drawing_markers' in self.validation_stats:
            self.add_error_message_on_tooltip(self.video_settings_group_box, self.validation_stats['drawing_markers'])
            self.fiducial_pt_checkbox.setIcon(self.warning_icon.pixmap(QSize(16, 16)))
            self.optitrack_markers_checkbox.setIcon(self.warning_icon.pixmap(QSize(16, 16)))
            self.face_mesh_checkbox.setIcon(self.warning_icon.pixmap(QSize(16, 16)))
            error_msg += "WARNING : No Checkboxes Selected.\n{}\n\n".format(self.validation_stats['drawing_markers'])
        else:
            self.add_error_message_on_tooltip(self.video_settings_group_box, None)
            self.fiducial_pt_checkbox.setIcon(QIcon())
            self.optitrack_markers_checkbox.setIcon(QIcon())
            self.face_mesh_checkbox.setIcon(QIcon())
        if 'files_selection' in self.validation_stats:
            self.add_error_message_on_tooltip(self.all_recording_scroll_area_frame, self.validation_stats['files_selection'])
            error_msg += "ERROR : No Recordings Selected.\n{}\n\n".format(self.validation_stats['files_selection'])
        else:
            self.add_error_message_on_tooltip(self.all_recording_scroll_area_frame, None)

    @pyqtSlot(str)
    def display_log(self, log_string, color):
        cursor = self.video_progress_logs_text_edit.textCursor()
        text_format = QTextCharFormat()
        if color != "None":
            text_format.setForeground(QColor(color))  # Change "blue" to your desired color
            cursor.setCharFormat(text_format)
            cursor.insertText(log_string)
            text_format.clearForeground()
            cursor.setCharFormat(text_format)
            cursor.insertText("\n")
        else:
            cursor.insertText(log_string + "\n")
        scrollbar = self.video_progress_logs_text_edit.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())


    def update_widgets_after_generation(self):
        if self.generation_option == 'Video and validation Report':
            self.change_widget_to_video_gen_video_and_stat()
        elif self.generation_option == 'Validation Report Only':
            self.change_widget_to_video_gen_stat_only()
        elif self.generation_option == 'Video Only':
            self.change_widget_to_video_gen_video_only()
        self.update_summary_on_window()

    def update_summary_on_window(self):
        self.summary_failed_label.setText(str(self.summary['Failed']))
        self.summary_remaining_label.setText(str(self.summary['Remaining']))
        self.summary_success_label.setText(str(self.summary['Success']))
        self.summary_total_label.setText(str(self.summary['Total Recordings']))
        total_seconds = int(self.summary['Elapsed Time'].total_seconds())
        elapsed_hrs = total_seconds // 3600
        elapsed_mins = (total_seconds % 3600) // 60
        elapsed_secs = total_seconds % 60
        self.summary_time_elapsed_label.setText("{} hours {} mins {} sec".format(elapsed_hrs, elapsed_mins, elapsed_secs))

    def update_progress_percentage(self):
        if self.current_progress_bar_valid:
            value_progress = int((int(self.no_of_files_processed.value)/int(self.total_bin_files))*100)
            self.video_gen_progress_bar.setValue(value_progress)
            self.report_gen_progress_bar.setValue(int(self.report_gen_percentage.value))
            self.currently_processing_video.setText("Processing video : {}".format(self.current_video_being_processed))
            self.summary['Elapsed Time'] = datetime.now() - self.summary['Start Time']
            self.update_summary_on_window()
        if self.run_ended:
            self.currently_processing_video.setText("Run ended.")
            self.video_gen_progress_bar.setValue(0)
            self.report_gen_progress_bar.setValue(0)
            self.timer.stop()
        self.timer.start(1000)

    @pyqtSlot()
    def dump_all_logs_to_file(self):
        if self.currently_processing_video.text() == '':
            dlg = QMessageBox(self.main_window)
            print("Run hasn't started yet")
            dlg.setWindowTitle("Log dump failed!!")
            dlg.setText("Session hasn't started yet. Please wait for a few seconds!")
            dlg.exec()
        else:
            logs_worker = CollectLogsAndZipFiles(self)
            self.threadpool.start(logs_worker)


class CollectLogsAndZipFiles(QRunnable):
    def __init__(self, main_window):
        super(CollectLogsAndZipFiles, self).__init__()
        self.main_window = main_window

    def zip_all_required_files(self, files_to_zip):
        log_files = glob.glob('multiprocessing_err_log_*.txt')
        log_files.extend(glob.glob('generic_err_log.txt'))
        log_files.extend(glob.glob('log_dump.txt'))
        log_files.extend(glob.glob('bist-a.log'))
        log_files.extend(glob.glob('bist-a_console_logs.log'))
        log_files.extend(glob.glob('bist-a_console_logs_subprocess_*.log'))
        log_files.extend(glob.glob('bist-a_subprocess_*.log'))
        folders_to_zip = list(set(files_to_zip))
        output_zip_filename = 'logs.zip'
        num = 0
        total_files = len(files_to_zip) + len(log_files)
        with zipfile.ZipFile(output_zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for folder in folders_to_zip:
                # Create a temporary zip file for each folder
                temp_zip_filename = os.path.basename(os.path.dirname(folder)) + '.zip'
                # Create a temporary zip archive and add the contents of the folder to it
                with zipfile.ZipFile(temp_zip_filename, 'w', zipfile.ZIP_DEFLATED) as temp_zipf:
                    for foldername, subfolders, filenames in os.walk(folder):
                        for filename in filenames:
                            file_path = os.path.join(foldername, filename)
                            arcname = os.path.relpath(file_path, folder)
                            temp_zipf.write(file_path, arcname)
                # Add the temporary zip archive to the combined zip archive
                zipf.write(temp_zip_filename)
                # Remove the temporary zip file after it's added to the combined archive
                os.remove(temp_zip_filename)
                percentage = int((num / total_files)*100)
                self.main_window.signals.log_collection_percentage.emit(percentage)
                num = num + 1
            for file in log_files:
                zipf.write(file)
                percentage = int((num / total_files)*100)
                self.main_window.signals.log_collection_percentage.emit(percentage)
                num = num + 1
    @pyqtSlot()
    def run(self):
        self.main_window.signals.log_collection_in_progress.emit(True)
        files_to_zip = []
        f = open("log_dump.txt", 'w')
        f.write('\n************ Logger Window text *****************\n')
        f.write(self.main_window.video_progress_logs_text_edit.toPlainText())
        temp_summary = self.main_window.summary.copy()
        temp_summary['Start Time'] = self.main_window.summary_start_time_label.text()
        temp_summary['Elapsed Time'] = self.main_window.summary_time_elapsed_label.text()
        f.write('\n************ Current Session Summary *****************\n')
        f.write(json.dumps(temp_summary, indent=4))
        f.write('\n************ self.scheduled_runs_completed_list *****************\n')
        num = 0
        self.main_window.signals.log_collection_percentage.emit(0)
        for item in self.main_window.scheduled_runs_completed_list:
            f.write('\n************ Item at index {} *****************\n'.format(num))
            f.write(json.dumps(item, indent=4, default=str))
            f.write('\n************{}*****************\n'.format(item['config']))
            f.write(json.dumps(item['config']._sections, indent=4, default=str))
            videos_to_be_processed = [x.strip() for x in item['config']['video_settings']['videos_to_process'].strip().split("\n")]
            files_to_zip.extend([os.path.join(item['config']['system_settings']['videos_path'], x, 'Files') for x in videos_to_be_processed])
            num += 1
        num = 0
        f.write('\n************ self.scheduled_runs_list *****************\n')
        for item in self.main_window.scheduled_runs_list:
            f.write('\n************ Item at index {} *****************\n'.format(num))
            f.write(json.dumps(item, indent=4, default=str))
            f.write('\n************{}*****************\n'.format(item['config']))
            f.write(json.dumps(item['config']._sections, indent=4, default=str))
            videos_to_be_processed = [x.strip() for x in item['config']['video_settings']['videos_to_process'].strip().split("\n")]
            files_to_zip.extend([os.path.join(item['config']['system_settings']['videos_path'], x, 'Files') for x in videos_to_be_processed])
            num += 1
        f.close()
        self.zip_all_required_files(files_to_zip)
        self.main_window.signals.log_collection_in_progress.emit(False)

class GenerateVideoAndReport(QRunnable):
    def __init__(self, main_window, no_of_files_processed, report_gen_percentage, process_operation_success, logger):
        super(GenerateVideoAndReport, self).__init__()
        self.main_window = main_window
        self.no_of_files_processed = no_of_files_processed
        self.report_gen_percentage = report_gen_percentage
        self.process_operation_success = process_operation_success
        self.scheduled_run = False
        self.videofailed = False
        self.scheduled_config = None
        self.logger = logger

    def show_log(self, string, color="None"):
        self.main_window.signals.display_log.emit(string, color)

    @pyqtSlot()
    def run(self):
        video_processor = None
        if self.main_window.video_progress_logs_text_edit.toPlainText() != "":
            self.show_log("#########################################", color="orange")
            self.show_log(" ")
        self.show_log("Starting a new session...")
        self.logger.log("Starting Video Generation in thread.", logging.INFO)
        self.main_window.run_ended = False
        current_run_video_results = {}
        config = Configuration("config.ini")
        utils = Utils()
        try:
            _, num_of_threads = config.get_no_of_threads()
            _, video_input_dir = config.get_video_input_directory()
            _, video_output_dir = config.get_video_output_directory()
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
            all_videos = [os.path.join(video_input_dir, x) for x in config.get_videos_to_process()[1]]
        except Exception as e:
            self.logger.log("Error reading config: {}".format(e), logging.ERROR)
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
           self.main_window.validation_stats['available_space'])
        self.show_log(string)
        # print([os.path.basename(x) for x in all_videos])
        self.main_window.signals.update_current_run_videos.emit(config.get_videos_to_process()[1])
        for video_input in all_videos:
            self.logger.log("Processing Video :  {}".format(video_input), logging.INFO)
            self.main_window.current_video_being_processed = os.path.basename(video_input)
            self.show_log("Processing  :  {}".format(os.path.basename(video_input)))
            self.main_window.signals.mark_video_with_icon.emit(os.path.basename(video_input), 'in_progress')
            try:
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

                    # self.logger.log(f">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>.", logging.DEBUG)
                else:
                    self.show_log("AQUI FILE NOT FOUND", color="red")
            except PermissionError as err:
                # self.show_log("AQUI FILE NOT FOUND", color="red")
                self.show_log("PermissionError occured! Skipping this video.\nAre any files open in other apps?\nFull Error : {}".format(err), color="red")
                self.main_window.signals.mark_video_with_icon.emit(os.path.basename(video_input), 'failed')
                current_run_video_results[os.path.basename(video_input)] = 'Failed'
                self.logger.log("PermissionError occured! Skipping this video. Are any files open in other apps?. Full Error : {}".format(err), logging.INFO)
                # continue
            try:
                if video_processor.is_valid_for_only_tagged_frame_feature:
                    self.logger.log("This video is compatible with 'only tagged bins' feature.", logging.INFO)
                    self.no_of_files_processed.value = 0
                    self.report_gen_percentage.value = 0
                    if generate_video_flag or generate_depth_video_flag:
                        self.logger.log("Setting up progress bar for Video", logging.DEBUG)
                        self.main_window.signals.update_progressbar_video_gen.emit(True)
                    if generate_report_flag:
                        self.logger.log("Setting up progress bar for Report", logging.DEBUG)
                        self.main_window.signals.update_progressbar_report_gen.emit(True)
                    self.main_window.current_progress_bar_valid = True
                    self.main_window.total_bin_files = video_processor.total_bin_files
                    self.logger.log("Total bin files found : {}".format(self.main_window.total_bin_files), logging.INFO)
                    video_processor.start_processing(self.no_of_files_processed, self.report_gen_percentage,
                                                     self.process_operation_success)
                    self.main_window.current_progress_bar_valid = False
                    # self.logger.log(f"""{self.process_operation_success.value}>>>>>>>>>>>>>>>>>>>>""")
                    if self.process_operation_success.value:
                        self.show_log("Succeeded!.", color="green")
                        self.logger.log("start_processing function succeeded.", logging.INFO)
                        self.show_log("Output available at {}".format(os.path.join(video_output_dir, os.path.basename(video_input))), color="green")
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
                            self.show_log("Integrity of the video is compromised please regenerate again "+full_video_path, color="red")
                            self.main_window.signals.mark_video_with_icon.emit(os.path.basename(video_input), 'failed')
                            current_run_video_results[os.path.basename(video_input)] = 'Failed'
                            self.logger.log("Integrity of the video is compromised please regenerate again "+full_video_path, logging.INFO)
                        else:
                            self.main_window.signals.mark_video_with_icon.emit(os.path.basename(video_input), 'success')
                            current_run_video_results[os.path.basename(video_input)] = 'Success'
                            self.main_window.summary['Success'] = self.main_window.summary['Success']+1
                            self.show_log(" ")
                    else:
                        self.show_log(f"Error: Failed to read recorded data in {video_input}. Check logs for details.", color="red")
                        self.show_log("Please verify the recording data and try regenerating the video.", color="red")
                        self.show_log("Skipping this video due to errors.", color="red")
                        self.logger.log("start_processing function failed.", logging.INFO)
                        self.main_window.signals.mark_video_with_icon.emit(os.path.basename(video_input), 'failed')
                        current_run_video_results[os.path.basename(video_input)] = 'Failed'
                        self.main_window.summary['Failed'] = self.main_window.summary['Failed'] + 1
                        self.show_log(" ")
                else:
                    self.show_log("Skipping this video!")
                    self.logger.log("Skipping this video. This video is incompatible with 'only tagged bins' feature,\
                    because it was recorded with an old BIST-R.", logging.INFO)
                    self.main_window.signals.mark_video_with_icon.emit(os.path.basename(video_input), 'incompatible')
                    current_run_video_results[os.path.basename(video_input)] = 'Incompatible'
                    self.show_log(" ")
                self.main_window.summary['Remaining'] = self.main_window.summary['Remaining'] - 1
            except:
                self.show_log("An error occurred while processing the video. Skipping this video.", color="red")
                self.logger.log("An error occurred while processing the video. Skipping this video.", logging.INFO)
                self.main_window.signals.mark_video_with_icon.emit(os.path.basename(video_input), 'failed')
                current_run_video_results[os.path.basename(video_input)] = 'Failed'
                self.main_window.summary['Failed'] = self.main_window.summary['Failed'] + 1
                self.show_log(" ")

        self.main_window.update_widgets_after_generation()
        self.main_window.run_ended = True
        os.startfile(video_output_dir)
        while self.main_window.scheduled_runs_list != []:
            self.logger.log("More sessions scheduled. Setting things up for the next session.", logging.INFO)
            if self.main_window.scheduled_runs_completed_list != []:
                self.main_window.scheduled_runs_completed_list[-1]['status'] = 'Completed'
                self.main_window.scheduled_runs_completed_list[-1]['video_results'] = current_run_video_results
            self.scheduled_run = True
            self.main_window.scheduled_runs_list[0]['status'] = 'In Progress'
            curr_schedule_data = self.main_window.scheduled_runs_list[0]
            videos_list = curr_schedule_data['config']['video_settings']['videos_to_process'].strip().split('\n')
            videos_list = [x.strip() for x in videos_list]
            self.main_window.signals.update_current_run_videos.emit(videos_list)
            self.logger.log("Writing the config file for next session.", logging.INFO)
            with open("config.ini", 'w') as example:
                curr_schedule_data['config'].write(example)
            config_dict = {section: dict(curr_schedule_data['config'][section]) for section in curr_schedule_data['config'].sections()}
            for key, value in config_dict.items():
                for inner_key, inner_value in value.items():
                    if inner_key == 'videos_to_process':
                        inner_value = inner_value.replace("\n", "\\n")
                    self.logger.log("{} : {} : {}".format(key, inner_key, inner_value), logging.INFO)
            self.logger.log("Config file written.", logging.INFO)
            self.main_window.scheduled_runs_completed_list.append(self.main_window.scheduled_runs_list[0])
            self.main_window.scheduled_runs_list = self.main_window.scheduled_runs_list[1:]
            self.main_window.signals.auto_refresh_sessions_window.emit()
            self.run()
            # The below lines will run multiple times because of the recursive nature of the program
            # Hence to avoid overwriting, we are checking the presence of 'video_results' in completed list
        if self.main_window.scheduled_runs_completed_list != []:
            self.main_window.scheduled_runs_completed_list[-1]['status'] = 'Completed'
            if 'video_results' not in self.main_window.scheduled_runs_completed_list[-1]:
                self.main_window.scheduled_runs_completed_list[-1]['video_results'] = current_run_video_results
        self.main_window.signals.auto_refresh_sessions_window.emit()
        self.main_window.block_unblock_widgets_from_unnecessary_interaction(block=False)

class CustomDialog(QDialog):
    def __init__(self, confirmation_message, parent=None):
        super().__init__(parent)
        self.confirmation_message = confirmation_message

        self.setWindowTitle("Confirmation")

        QBtn = QDialogButtonBox.Yes | QDialogButtonBox.No

        self.buttonBox = QDialogButtonBox(QBtn)
        self.buttonBox.accepted.connect(self.accept)
        self.buttonBox.rejected.connect(self.reject)

        self.layout = QVBoxLayout()
        message = QLabel(self.confirmation_message)
        self.layout.addWidget(message)
        self.layout.addWidget(self.buttonBox)
        self.setLayout(self.layout)

class FeedbackCustomDialog(QDialog):
    def __init__(self, confirmation_message, parent=None):
        super().__init__(parent)
        self.confirmation_message = confirmation_message

        self.setWindowTitle("Confirmation")

        QBtn = QDialogButtonBox.Ok

        self.buttonBox = QDialogButtonBox(QBtn)
        self.buttonBox.accepted.connect(self.accept)
        self.buttonBox.rejected.connect(self.reject)

        self.layout = QVBoxLayout()
        message = QLabel(self.confirmation_message)
        self.layout.addWidget(message)
        self.layout.addWidget(self.buttonBox)
        self.setLayout(self.layout)
