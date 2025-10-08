# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'bist_a_v2_improved_uiNjxEkz.ui'
##
## Created by: Qt User Interface Compiler version 6.5.2
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PyQt5.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PyQt5.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PyQt5.QtWidgets import (QApplication, QCheckBox, QComboBox, QFrame,
    QGridLayout, QGroupBox, QHBoxLayout, QLabel,
    QLineEdit, QMainWindow, QProgressBar, QPushButton,
    QScrollArea, QSizePolicy, QSpinBox, QTextEdit,
    QVBoxLayout, QWidget)

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(1026, 700)
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        self.verticalLayout = QVBoxLayout(self.centralwidget)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.main_frame = QFrame(self.centralwidget)
        self.main_frame.setObjectName(u"main_frame")
        self.main_frame.setStyleSheet(u"")
        self.main_frame.setFrameShape(QFrame.StyledPanel)
        self.main_frame.setFrameShadow(QFrame.Raised)
        self.horizontalLayout = QHBoxLayout(self.main_frame)
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.horizontalLayout.setContentsMargins(0, 0, 0, -1)
        self.sidebar_frame = QFrame(self.main_frame)
        self.sidebar_frame.setObjectName(u"sidebar_frame")
        self.sidebar_frame.setMinimumSize(QSize(200, 0))
        self.sidebar_frame.setMaximumSize(QSize(200, 16777215))
        self.sidebar_frame.setStyleSheet(u"")
        self.sidebar_frame.setFrameShape(QFrame.StyledPanel)
        self.sidebar_frame.setFrameShadow(QFrame.Raised)
        self.verticalLayout_2 = QVBoxLayout(self.sidebar_frame)
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.verticalLayout_2.setContentsMargins(0, 40, 0, 32)
        self.bist_logo_frame = QFrame(self.sidebar_frame)
        self.bist_logo_frame.setObjectName(u"bist_logo_frame")
        self.bist_logo_frame.setMinimumSize(QSize(0, 100))
        self.bist_logo_frame.setMaximumSize(QSize(16777215, 100))
        self.bist_logo_frame.setFrameShape(QFrame.StyledPanel)
        self.bist_logo_frame.setFrameShadow(QFrame.Raised)
        self.gridLayout_3 = QGridLayout(self.bist_logo_frame)
        self.gridLayout_3.setObjectName(u"gridLayout_3")
        self.gridLayout_3.setContentsMargins(0, 0, 0, 0)
        self.bist_a_about_frame = QFrame(self.bist_logo_frame)
        self.bist_a_about_frame.setObjectName(u"bist_a_about_frame")
        self.bist_a_about_frame.setFrameShape(QFrame.StyledPanel)
        self.bist_a_about_frame.setFrameShadow(QFrame.Raised)
        self.horizontalLayout_3 = QHBoxLayout(self.bist_a_about_frame)
        self.horizontalLayout_3.setObjectName(u"horizontalLayout_3")
        self.horizontalLayout_3.setContentsMargins(0, 0, 0, 0)
        self.bist_a_version_label = QLabel(self.bist_a_about_frame)
        self.bist_a_version_label.setObjectName(u"bist_a_version_label")
        self.bist_a_version_label.setStyleSheet(u"QLabel {\n"
"	font: 700 12pt \"Calibri\";\n"
"}")

        self.horizontalLayout_3.addWidget(self.bist_a_version_label, 0, Qt.AlignHCenter)


        self.gridLayout_3.addWidget(self.bist_a_about_frame, 2, 0, 1, 1)

        self.bist_logo_icon_frame = QFrame(self.bist_logo_frame)
        self.bist_logo_icon_frame.setObjectName(u"bist_logo_icon_frame")
        self.bist_logo_icon_frame.setFrameShape(QFrame.StyledPanel)
        self.bist_logo_icon_frame.setFrameShadow(QFrame.Raised)
        self.gridLayout_8 = QGridLayout(self.bist_logo_icon_frame)
        self.gridLayout_8.setObjectName(u"gridLayout_8")
        self.gridLayout_8.setContentsMargins(0, 0, 0, 0)
        self.bist_a_icon_label = QLabel(self.bist_logo_icon_frame)
        self.bist_a_icon_label.setObjectName(u"bist_a_icon_label")
        self.bist_a_icon_label.setMaximumSize(QSize(32, 16777215))

        self.gridLayout_8.addWidget(self.bist_a_icon_label, 0, 0, 1, 1)

        self.bist_a_icon_label_2 = QLabel(self.bist_logo_icon_frame)
        self.bist_a_icon_label_2.setObjectName(u"bist_a_icon_label_2")
        self.bist_a_icon_label_2.setMaximumSize(QSize(32, 16777215))

        self.gridLayout_8.addWidget(self.bist_a_icon_label_2, 0, 1, 1, 1)


        self.gridLayout_3.addWidget(self.bist_logo_icon_frame, 0, 0, 1, 1)

        self.bist_a_logo_label = QLabel(self.bist_logo_frame)
        self.bist_a_logo_label.setObjectName(u"bist_a_logo_label")
        self.bist_a_logo_label.setStyleSheet(u"QLabel {\n"
"	font: 700 14pt \"Calibri\";\n"
"}")

        self.gridLayout_3.addWidget(self.bist_a_logo_label, 1, 0, 1, 1, Qt.AlignHCenter)


        self.verticalLayout_2.addWidget(self.bist_logo_frame)

        self.menu_icons_frame = QFrame(self.sidebar_frame)
        self.menu_icons_frame.setObjectName(u"menu_icons_frame")
        self.menu_icons_frame.setFrameShape(QFrame.StyledPanel)
        self.menu_icons_frame.setFrameShadow(QFrame.Raised)
        self.verticalLayout_3 = QVBoxLayout(self.menu_icons_frame)
        self.verticalLayout_3.setSpacing(6)
        self.verticalLayout_3.setObjectName(u"verticalLayout_3")
        self.verticalLayout_3.setContentsMargins(0, 50, 0, 0)
        self.open_video_gen_video_stat_button = QPushButton(self.menu_icons_frame)
        self.open_video_gen_video_stat_button.setObjectName(u"open_video_gen_video_stat_button")
        self.open_video_gen_video_stat_button.setMinimumSize(QSize(0, 50))

        self.verticalLayout_3.addWidget(self.open_video_gen_video_stat_button)

        self.open_video_gen_video_only_widget_button = QPushButton(self.menu_icons_frame)
        self.open_video_gen_video_only_widget_button.setObjectName(u"open_video_gen_video_only_widget_button")
        self.open_video_gen_video_only_widget_button.setMinimumSize(QSize(0, 50))

        self.verticalLayout_3.addWidget(self.open_video_gen_video_only_widget_button)

        self.open_video_gen_stat_only_widget_button = QPushButton(self.menu_icons_frame)
        self.open_video_gen_stat_only_widget_button.setObjectName(u"open_video_gen_stat_only_widget_button")
        self.open_video_gen_stat_only_widget_button.setMinimumSize(QSize(0, 50))
        self.open_video_gen_stat_only_widget_button.setStyleSheet(u"QPushButton {\n"
"}")
        self.open_video_gen_stat_only_widget_button.setFlat(False)

        self.verticalLayout_3.addWidget(self.open_video_gen_stat_only_widget_button)

        self.open_viewer_3d_widget_button = QPushButton(self.menu_icons_frame)
        self.open_viewer_3d_widget_button.setObjectName(u"open_viewer_3d_widget_button")
        self.open_viewer_3d_widget_button.setMinimumSize(QSize(0, 50))

        self.verticalLayout_3.addWidget(self.open_viewer_3d_widget_button)

        self.open_video_gen_progress_widget_button = QPushButton(self.menu_icons_frame)
        self.open_video_gen_progress_widget_button.setObjectName(u"open_video_gen_progress_widget_button")
        self.open_video_gen_progress_widget_button.setMinimumSize(QSize(0, 50))

        self.verticalLayout_3.addWidget(self.open_video_gen_progress_widget_button)


        self.verticalLayout_2.addWidget(self.menu_icons_frame, 0, Qt.AlignTop)


        self.horizontalLayout.addWidget(self.sidebar_frame)

        self.line = QFrame(self.main_frame)
        self.line.setObjectName(u"line")
        self.line.setMinimumSize(QSize(30, 0))
        self.line.setLineWidth(1)
        self.line.setMidLineWidth(0)
        self.line.setFrameShape(QFrame.VLine)
        self.line.setFrameShadow(QFrame.Sunken)

        self.horizontalLayout.addWidget(self.line)

        self.working_area_frame = QFrame(self.main_frame)
        self.working_area_frame.setObjectName(u"working_area_frame")
        self.working_area_frame.setFrameShape(QFrame.StyledPanel)
        self.working_area_frame.setFrameShadow(QFrame.Raised)
        self.verticalLayout_5 = QVBoxLayout(self.working_area_frame)
        self.verticalLayout_5.setObjectName(u"verticalLayout_5")
        self.verticalLayout_5.setContentsMargins(0, 0, 0, 0)
        self.video_gen_widget = QWidget(self.working_area_frame)
        self.video_gen_widget.setObjectName(u"video_gen_widget")
        self.video_gen_widget.setEnabled(True)
        self.horizontalLayout_4 = QHBoxLayout(self.video_gen_widget)
        self.horizontalLayout_4.setObjectName(u"horizontalLayout_4")
        self.video_gen_inputs_frame = QFrame(self.video_gen_widget)
        self.video_gen_inputs_frame.setObjectName(u"video_gen_inputs_frame")
        self.video_gen_inputs_frame.setFrameShape(QFrame.StyledPanel)
        self.video_gen_inputs_frame.setFrameShadow(QFrame.Raised)
        self.verticalLayout_6 = QVBoxLayout(self.video_gen_inputs_frame)
        self.verticalLayout_6.setObjectName(u"verticalLayout_6")
        self.video_gen_system_settings_frame = QFrame(self.video_gen_inputs_frame)
        self.video_gen_system_settings_frame.setObjectName(u"video_gen_system_settings_frame")
        self.video_gen_system_settings_frame.setFrameShape(QFrame.StyledPanel)
        self.video_gen_system_settings_frame.setFrameShadow(QFrame.Raised)
        self.verticalLayout_7 = QVBoxLayout(self.video_gen_system_settings_frame)
        self.verticalLayout_7.setObjectName(u"verticalLayout_7")
        self.groupBox = QGroupBox(self.video_gen_system_settings_frame)
        self.groupBox.setObjectName(u"groupBox")
        self.groupBox.setStyleSheet(u"")
        self.gridLayout = QGridLayout(self.groupBox)
        self.gridLayout.setObjectName(u"gridLayout")
        self.out_dir_select_button = QPushButton(self.groupBox)
        self.out_dir_select_button.setObjectName(u"out_dir_select_button")

        self.gridLayout.addWidget(self.out_dir_select_button, 1, 4, 1, 1)

        self.rec_dir_label = QLabel(self.groupBox)
        self.rec_dir_label.setObjectName(u"rec_dir_label")

        self.gridLayout.addWidget(self.rec_dir_label, 0, 1, 1, 1)

        self.rec_dir_select_button = QPushButton(self.groupBox)
        self.rec_dir_select_button.setObjectName(u"rec_dir_select_button")

        self.gridLayout.addWidget(self.rec_dir_select_button, 0, 4, 1, 1)

        self.out_dir_error_label = QLabel(self.groupBox)
        self.out_dir_error_label.setObjectName(u"out_dir_error_label")

        self.gridLayout.addWidget(self.out_dir_error_label, 1, 0, 1, 1)

        self.out_dir_line_edit = QLineEdit(self.groupBox)
        self.out_dir_line_edit.setObjectName(u"out_dir_line_edit")

        self.gridLayout.addWidget(self.out_dir_line_edit, 1, 3, 1, 1)

        self.no_parallel_processes_label = QLabel(self.groupBox)
        self.no_parallel_processes_label.setObjectName(u"no_parallel_processes_label")

        self.gridLayout.addWidget(self.no_parallel_processes_label, 2, 3, 1, 1)

        self.rec_dir_error_label = QLabel(self.groupBox)
        self.rec_dir_error_label.setObjectName(u"rec_dir_error_label")

        self.gridLayout.addWidget(self.rec_dir_error_label, 0, 0, 1, 1)

        self.out_dir_label = QLabel(self.groupBox)
        self.out_dir_label.setObjectName(u"out_dir_label")

        self.gridLayout.addWidget(self.out_dir_label, 1, 1, 1, 1)

        self.no_of_process_spinbox = QSpinBox(self.groupBox)
        self.no_of_process_spinbox.setObjectName(u"no_of_process_spinbox")
        self.no_of_process_spinbox.setMinimum(1)

        self.gridLayout.addWidget(self.no_of_process_spinbox, 2, 4, 1, 1)

        self.label_5 = QLabel(self.groupBox)
        self.label_5.setObjectName(u"label_5")

        self.gridLayout.addWidget(self.label_5, 2, 0, 1, 1)

        self.rec_directory_line_edit = QLineEdit(self.groupBox)
        self.rec_directory_line_edit.setObjectName(u"rec_directory_line_edit")

        self.gridLayout.addWidget(self.rec_directory_line_edit, 0, 3, 1, 1)


        self.verticalLayout_7.addWidget(self.groupBox)


        self.verticalLayout_6.addWidget(self.video_gen_system_settings_frame)

        self.Video_gen_video_settings_frame = QFrame(self.video_gen_inputs_frame)
        self.Video_gen_video_settings_frame.setObjectName(u"Video_gen_video_settings_frame")
        self.Video_gen_video_settings_frame.setFrameShape(QFrame.StyledPanel)
        self.Video_gen_video_settings_frame.setFrameShadow(QFrame.Raised)
        self.verticalLayout_10 = QVBoxLayout(self.Video_gen_video_settings_frame)
        self.verticalLayout_10.setObjectName(u"verticalLayout_10")
        self.video_settings_group_box = QGroupBox(self.Video_gen_video_settings_frame)
        self.video_settings_group_box.setObjectName(u"video_settings_group_box")
        self.gridLayout_5 = QGridLayout(self.video_settings_group_box)
        self.gridLayout_5.setObjectName(u"gridLayout_5")
        self.fiducial_pt_checkbox = QCheckBox(self.video_settings_group_box)
        self.fiducial_pt_checkbox.setObjectName(u"fiducial_pt_checkbox")

        self.gridLayout_5.addWidget(self.fiducial_pt_checkbox, 1, 0, 1, 1)

        self.vid_resolution_label = QLabel(self.video_settings_group_box)
        self.vid_resolution_label.setObjectName(u"vid_resolution_label")

        self.gridLayout_5.addWidget(self.vid_resolution_label, 4, 0, 1, 1)

        self.only_tagged_frame_checkbox = QCheckBox(self.video_settings_group_box)
        self.only_tagged_frame_checkbox.setObjectName(u"only_tagged_frame_checkbox")

        self.gridLayout_5.addWidget(self.only_tagged_frame_checkbox, 2, 1, 1, 1)

        self.video_type_label = QLabel(self.video_settings_group_box)
        self.video_type_label.setObjectName(u"video_type_label")

        self.gridLayout_5.addWidget(self.video_type_label, 0, 0, 1, 1)

        self.face_mesh_checkbox = QCheckBox(self.video_settings_group_box)
        self.face_mesh_checkbox.setObjectName(u"face_mesh_checkbox")

        self.gridLayout_5.addWidget(self.face_mesh_checkbox, 1, 1, 1, 1)

        self.video_type_combobox = QComboBox(self.video_settings_group_box)
        self.video_type_combobox.addItem("")
        self.video_type_combobox.addItem("")
        self.video_type_combobox.setObjectName(u"video_type_combobox")

        self.gridLayout_5.addWidget(self.video_type_combobox, 0, 1, 1, 1)

        self.vid_resolution_combobox = QComboBox(self.video_settings_group_box)
        self.vid_resolution_combobox.addItem("")
        self.vid_resolution_combobox.addItem("")
        self.vid_resolution_combobox.setObjectName(u"vid_resolution_combobox")
        self.vid_resolution_combobox.setMinimumSize(QSize(180, 0))

        self.gridLayout_5.addWidget(self.vid_resolution_combobox, 4, 1, 1, 1)

        self.optitrack_markers_checkbox = QCheckBox(self.video_settings_group_box)
        self.optitrack_markers_checkbox.setObjectName(u"optitrack_markers_checkbox")

        self.gridLayout_5.addWidget(self.optitrack_markers_checkbox, 2, 0, 1, 1)

        self.synced_frame_sampler_label = QLabel(self.video_settings_group_box)
        self.synced_frame_sampler_label.setObjectName(u"synced_frame_sampler_label")

        self.gridLayout_5.addWidget(self.synced_frame_sampler_label, 3, 0, 1, 1)

        # self.superimposition_tagged_frame = QCheckBox(self.video_settings_group_box)
        # self.superimposition_tagged_frame.setObjectName(u"superimposition_tagged_frame")
        #
        # self.gridLayout_5.addWidget(self.superimposition_tagged_frame, 5, 0, 1, 1)

        self.synced_frame_sampler_spinbox = QSpinBox(self.video_settings_group_box)
        self.synced_frame_sampler_spinbox.setObjectName(u"synced_frame_sampler_spinbox")
        self.synced_frame_sampler_spinbox.setMinimum(1)
        self.synced_frame_sampler_spinbox.setMaximum(100)

        self.gridLayout_5.addWidget(self.synced_frame_sampler_spinbox, 3, 1, 1, 1)


        self.verticalLayout_10.addWidget(self.video_settings_group_box)


        self.verticalLayout_6.addWidget(self.Video_gen_video_settings_frame)


        self.horizontalLayout_4.addWidget(self.video_gen_inputs_frame)

        self.recording_selector_frame = QFrame(self.video_gen_widget)
        self.recording_selector_frame.setObjectName(u"recording_selector_frame")
        self.recording_selector_frame.setMinimumSize(QSize(340, 0))
        self.recording_selector_frame.setMaximumSize(QSize(400, 16777215))
        self.recording_selector_frame.setFrameShape(QFrame.StyledPanel)
        self.recording_selector_frame.setFrameShadow(QFrame.Raised)
        self.verticalLayout_9 = QVBoxLayout(self.recording_selector_frame)
        self.verticalLayout_9.setObjectName(u"verticalLayout_9")
        self.groupBox_3 = QGroupBox(self.recording_selector_frame)
        self.groupBox_3.setObjectName(u"groupBox_3")
        self.gridLayout_2 = QGridLayout(self.groupBox_3)
        self.gridLayout_2.setObjectName(u"gridLayout_2")
        self.gridLayout_2.setContentsMargins(-1, 18, -1, -1)
        self.schedule_for_run_button = QPushButton(self.groupBox_3)
        self.schedule_for_run_button.setObjectName(u"schedule_for_run_button")
        self.schedule_for_run_button.setMinimumSize(QSize(0, 35))

        self.gridLayout_2.addWidget(self.schedule_for_run_button, 6, 0, 1, 1)

        self.start_generating_button = QPushButton(self.groupBox_3)
        self.start_generating_button.setObjectName(u"start_generating_button")
        self.start_generating_button.setMinimumSize(QSize(0, 35))

        self.gridLayout_2.addWidget(self.start_generating_button, 5, 0, 1, 2)

        self.select_all_button = QPushButton(self.groupBox_3)
        self.select_all_button.setObjectName(u"select_all_button")

        self.gridLayout_2.addWidget(self.select_all_button, 1, 0, 1, 1)

        self.cancel_schedule_button = QPushButton(self.groupBox_3)
        self.cancel_schedule_button.setObjectName(u"cancel_schedule_button")
        self.cancel_schedule_button.setMinimumSize(QSize(0, 35))

        self.gridLayout_2.addWidget(self.cancel_schedule_button, 6, 1, 1, 1)

        self.scrollArea = QScrollArea(self.groupBox_3)
        self.scrollArea.setObjectName(u"scrollArea")
        self.scrollArea.setMinimumSize(QSize(0, 435))
        self.scrollArea.setFrameShape(QFrame.NoFrame)
        self.scrollArea.setFrameShadow(QFrame.Plain)
        self.scrollArea.setWidgetResizable(True)
        self.all_recording_scroll_area = QWidget()
        self.all_recording_scroll_area.setObjectName(u"all_recording_scroll_area")
        self.all_recording_scroll_area.setGeometry(QRect(0, 0, 300, 435))
        self.verticalLayout_8 = QVBoxLayout(self.all_recording_scroll_area)
        self.verticalLayout_8.setObjectName(u"verticalLayout_8")
        self.all_recording_scroll_area_frame = QFrame(self.all_recording_scroll_area)
        self.all_recording_scroll_area_frame.setObjectName(u"all_recording_scroll_area_frame")
        self.all_recording_scroll_area_frame.setFrameShape(QFrame.StyledPanel)
        self.all_recording_scroll_area_frame.setFrameShadow(QFrame.Raised)
        self.verticalLayout_13 = QVBoxLayout(self.all_recording_scroll_area_frame)
        self.verticalLayout_13.setObjectName(u"verticalLayout_13")

        self.verticalLayout_8.addWidget(self.all_recording_scroll_area_frame, 0, Qt.AlignTop)

        self.scrollArea.setWidget(self.all_recording_scroll_area)

        self.gridLayout_2.addWidget(self.scrollArea, 4, 0, 1, 2)

        self.remove_all_button = QPushButton(self.groupBox_3)
        self.remove_all_button.setObjectName(u"remove_all_button")

        self.gridLayout_2.addWidget(self.remove_all_button, 1, 1, 1, 1)

        self.filter_video_combobox = QComboBox(self.groupBox_3)
        self.filter_video_combobox.addItem("")
        self.filter_video_combobox.addItem("")
        self.filter_video_combobox.addItem("")
        self.filter_video_combobox.setObjectName(u"filter_video_combobox")

        self.gridLayout_2.addWidget(self.filter_video_combobox, 2, 1, 1, 1)

        self.filter_video_text = QLabel(self.groupBox_3)
        self.filter_video_text.setObjectName(u"filter_video_text")

        self.gridLayout_2.addWidget(self.filter_video_text, 2, 0, 1, 1)


        self.verticalLayout_9.addWidget(self.groupBox_3)


        self.horizontalLayout_4.addWidget(self.recording_selector_frame)


        self.verticalLayout_5.addWidget(self.video_gen_widget)

        self.viewer_3d_widget = QWidget(self.working_area_frame)
        self.viewer_3d_widget.setObjectName(u"viewer_3d_widget")
        self.viewer_3d_widget.setMaximumSize(QSize(16777215, 16777215))
        self.verticalLayout_17 = QVBoxLayout(self.viewer_3d_widget)
        self.verticalLayout_17.setObjectName(u"verticalLayout_17")
        self.frame_3 = QFrame(self.viewer_3d_widget)
        self.frame_3.setObjectName(u"frame_3")
        self.frame_3.setFrameShape(QFrame.StyledPanel)
        self.frame_3.setFrameShadow(QFrame.Raised)
        self.gridLayout_9 = QGridLayout(self.frame_3)
        self.gridLayout_9.setObjectName(u"gridLayout_9")
        self.Recording_path_browse_button = QPushButton(self.frame_3)
        self.Recording_path_browse_button.setObjectName(u"Recording_path_browse_button")

        self.gridLayout_9.addWidget(self.Recording_path_browse_button, 0, 3, 1, 1)

        self.Lauch_viewer3d_application = QPushButton(self.frame_3)
        self.Lauch_viewer3d_application.setObjectName(u"Lauch_viewer3d_application")

        self.gridLayout_9.addWidget(self.Lauch_viewer3d_application, 2, 1, 1, 3)

        self.output_path_line_edit = QLineEdit(self.frame_3)
        self.output_path_line_edit.setObjectName(u"output_path_line_edit")

        self.gridLayout_9.addWidget(self.output_path_line_edit, 1, 2, 1, 1)

        self.output_path_label = QLabel(self.frame_3)
        self.output_path_label.setObjectName(u"output_path_label")

        self.gridLayout_9.addWidget(self.output_path_label, 1, 1, 1, 1)

        self.recording_path_line_edit = QLineEdit(self.frame_3)
        self.recording_path_line_edit.setObjectName(u"recording_path_line_edit")

        self.gridLayout_9.addWidget(self.recording_path_line_edit, 0, 2, 1, 1)

        self.viewer_3d_recordin_path_label = QLabel(self.frame_3)
        self.viewer_3d_recordin_path_label.setObjectName(u"viewer_3d_recordin_path_label")

        self.gridLayout_9.addWidget(self.viewer_3d_recordin_path_label, 0, 1, 1, 1, Qt.AlignHCenter)

        self.ouput_path_browse_button = QPushButton(self.frame_3)
        self.ouput_path_browse_button.setObjectName(u"ouput_path_browse_button")

        self.gridLayout_9.addWidget(self.ouput_path_browse_button, 1, 3, 1, 1)

        self.recording_path_viewer3d_icon = QLabel(self.frame_3)
        self.recording_path_viewer3d_icon.setObjectName(u"recording_path_viewer3d_icon")

        self.gridLayout_9.addWidget(self.recording_path_viewer3d_icon, 0, 0, 1, 1)

        self.output_pathviewer3d_icon = QLabel(self.frame_3)
        self.output_pathviewer3d_icon.setObjectName(u"output_pathviewer3d_icon")

        self.gridLayout_9.addWidget(self.output_pathviewer3d_icon, 1, 0, 1, 1)


        self.verticalLayout_17.addWidget(self.frame_3, 0, Qt.AlignVCenter)


        self.verticalLayout_5.addWidget(self.viewer_3d_widget)

        self.video_gen_in_progress_widget = QWidget(self.working_area_frame)
        self.video_gen_in_progress_widget.setObjectName(u"video_gen_in_progress_widget")
        self.video_gen_in_progress_widget.setMaximumSize(QSize(16777215, 16777215))
        self.horizontalLayout_5 = QHBoxLayout(self.video_gen_in_progress_widget)
        self.horizontalLayout_5.setObjectName(u"horizontalLayout_5")
        self.horizontalLayout_5.setContentsMargins(0, 0, 0, 0)
        self.frame = QFrame(self.video_gen_in_progress_widget)
        self.frame.setObjectName(u"frame")
        self.frame.setFrameShape(QFrame.StyledPanel)
        self.frame.setFrameShadow(QFrame.Raised)
        self.verticalLayout_11 = QVBoxLayout(self.frame)
        self.verticalLayout_11.setObjectName(u"verticalLayout_11")
        self.groupBox_5 = QGroupBox(self.frame)
        self.groupBox_5.setObjectName(u"groupBox_5")
        self.verticalLayout_16 = QVBoxLayout(self.groupBox_5)
        self.verticalLayout_16.setObjectName(u"verticalLayout_16")
        self.verticalLayout_16.setContentsMargins(-1, 18, -1, -1)
        self.frame_4 = QFrame(self.groupBox_5)
        self.frame_4.setObjectName(u"frame_4")
        self.frame_4.setFrameShape(QFrame.StyledPanel)
        self.frame_4.setFrameShadow(QFrame.Raised)
        self.gridLayout_6 = QGridLayout(self.frame_4)
        self.gridLayout_6.setObjectName(u"gridLayout_6")
        self.report_gen_progress_bar = QProgressBar(self.frame_4)
        self.report_gen_progress_bar.setObjectName(u"report_gen_progress_bar")
        self.report_gen_progress_bar.setMaximumSize(QSize(16777215, 16))
        self.report_gen_progress_bar.setValue(0)

        self.gridLayout_6.addWidget(self.report_gen_progress_bar, 2, 1, 1, 1)

        self.video_gen_progress_bar = QProgressBar(self.frame_4)
        self.video_gen_progress_bar.setObjectName(u"video_gen_progress_bar")
        self.video_gen_progress_bar.setMaximumSize(QSize(16777215, 16))
        self.video_gen_progress_bar.setValue(0)

        self.gridLayout_6.addWidget(self.video_gen_progress_bar, 1, 1, 1, 1)

        self.label_12 = QLabel(self.frame_4)
        self.label_12.setObjectName(u"label_12")

        self.gridLayout_6.addWidget(self.label_12, 1, 0, 1, 1)

        self.label_13 = QLabel(self.frame_4)
        self.label_13.setObjectName(u"label_13")

        self.gridLayout_6.addWidget(self.label_13, 2, 0, 1, 1)

        self.currently_processing_video = QLabel(self.frame_4)
        self.currently_processing_video.setObjectName(u"currently_processing_video")

        self.gridLayout_6.addWidget(self.currently_processing_video, 0, 0, 1, 2)


        self.verticalLayout_16.addWidget(self.frame_4)


        self.verticalLayout_11.addWidget(self.groupBox_5)

        self.video_progress_groupbox = QGroupBox(self.frame)
        self.video_progress_groupbox.setObjectName(u"video_progress_groupbox")
        self.verticalLayout_15 = QVBoxLayout(self.video_progress_groupbox)
        self.verticalLayout_15.setObjectName(u"verticalLayout_15")
        self.verticalLayout_15.setContentsMargins(-1, 18, -1, -1)
        self.scrollArea_3 = QScrollArea(self.video_progress_groupbox)
        self.scrollArea_3.setObjectName(u"scrollArea_3")
        self.scrollArea_3.setFrameShape(QFrame.NoFrame)
        self.scrollArea_3.setFrameShadow(QFrame.Plain)
        self.scrollArea_3.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scrollArea_3.setWidgetResizable(True)
        self.scrollAreaWidgetContents_2 = QWidget()
        self.scrollAreaWidgetContents_2.setObjectName(u"scrollAreaWidgetContents_2")
        self.scrollAreaWidgetContents_2.setGeometry(QRect(0, 0, 321, 38))
        self.verticalLayout_20 = QVBoxLayout(self.scrollAreaWidgetContents_2)
        self.verticalLayout_20.setObjectName(u"verticalLayout_20")
        self.all_videos_progress_frame = QFrame(self.scrollAreaWidgetContents_2)
        self.all_videos_progress_frame.setObjectName(u"all_videos_progress_frame")
        self.all_videos_progress_frame.setFrameShape(QFrame.StyledPanel)
        self.all_videos_progress_frame.setFrameShadow(QFrame.Raised)
        self.all_videos_progress_frame.setMidLineWidth(0)
        self.gridLayout_7 = QGridLayout(self.all_videos_progress_frame)
        self.gridLayout_7.setObjectName(u"gridLayout_7")

        self.verticalLayout_20.addWidget(self.all_videos_progress_frame, 0, Qt.AlignTop)

        self.scrollArea_3.setWidget(self.scrollAreaWidgetContents_2)

        self.verticalLayout_15.addWidget(self.scrollArea_3)


        self.verticalLayout_11.addWidget(self.video_progress_groupbox)


        self.horizontalLayout_5.addWidget(self.frame)

        self.frame_2 = QFrame(self.video_gen_in_progress_widget)
        self.frame_2.setObjectName(u"frame_2")
        self.frame_2.setMinimumSize(QSize(280, 0))
        self.frame_2.setFrameShape(QFrame.StyledPanel)
        self.frame_2.setFrameShadow(QFrame.Raised)
        self.verticalLayout_12 = QVBoxLayout(self.frame_2)
        self.verticalLayout_12.setObjectName(u"verticalLayout_12")
        self.groupBox_4 = QGroupBox(self.frame_2)
        self.groupBox_4.setObjectName(u"groupBox_4")
        self.gridLayout_4 = QGridLayout(self.groupBox_4)
        self.gridLayout_4.setObjectName(u"gridLayout_4")
        self.gridLayout_4.setContentsMargins(-1, 18, -1, -1)
        self.summary_failed_label = QLabel(self.groupBox_4)
        self.summary_failed_label.setObjectName(u"summary_failed_label")

        self.gridLayout_4.addWidget(self.summary_failed_label, 3, 1, 1, 1)

        self.summary_remaining_label = QLabel(self.groupBox_4)
        self.summary_remaining_label.setObjectName(u"summary_remaining_label")

        self.gridLayout_4.addWidget(self.summary_remaining_label, 4, 1, 1, 1)

        self.label_8 = QLabel(self.groupBox_4)
        self.label_8.setObjectName(u"label_8")

        self.gridLayout_4.addWidget(self.label_8, 3, 0, 1, 1)

        self.label = QLabel(self.groupBox_4)
        self.label.setObjectName(u"label")

        self.gridLayout_4.addWidget(self.label, 1, 0, 1, 1)

        self.label_3 = QLabel(self.groupBox_4)
        self.label_3.setObjectName(u"label_3")

        self.gridLayout_4.addWidget(self.label_3, 2, 0, 1, 1)

        self.summary_time_elapsed_label = QLabel(self.groupBox_4)
        self.summary_time_elapsed_label.setObjectName(u"summary_time_elapsed_label")

        self.gridLayout_4.addWidget(self.summary_time_elapsed_label, 5, 1, 1, 1)

        self.label_11 = QLabel(self.groupBox_4)
        self.label_11.setObjectName(u"label_11")

        self.gridLayout_4.addWidget(self.label_11, 4, 0, 1, 1)

        self.summary_success_label = QLabel(self.groupBox_4)
        self.summary_success_label.setObjectName(u"summary_success_label")

        self.gridLayout_4.addWidget(self.summary_success_label, 2, 1, 1, 1)

        self.label_15 = QLabel(self.groupBox_4)
        self.label_15.setObjectName(u"label_15")

        self.gridLayout_4.addWidget(self.label_15, 5, 0, 1, 1)

        self.summary_total_label = QLabel(self.groupBox_4)
        self.summary_total_label.setObjectName(u"summary_total_label")

        self.gridLayout_4.addWidget(self.summary_total_label, 1, 1, 1, 1)

        self.label_2 = QLabel(self.groupBox_4)
        self.label_2.setObjectName(u"label_2")

        self.gridLayout_4.addWidget(self.label_2, 0, 0, 1, 1)

        self.summary_start_time_label = QLabel(self.groupBox_4)
        self.summary_start_time_label.setObjectName(u"summary_start_time_label")

        self.gridLayout_4.addWidget(self.summary_start_time_label, 0, 1, 1, 1)


        self.verticalLayout_12.addWidget(self.groupBox_4)

        self.groupBox_2 = QGroupBox(self.frame_2)
        self.groupBox_2.setObjectName(u"groupBox_2")
        self.verticalLayout_14 = QVBoxLayout(self.groupBox_2)
        self.verticalLayout_14.setObjectName(u"verticalLayout_14")
        self.verticalLayout_14.setContentsMargins(-1, 30, -1, -1)
        self.video_progress_logs_text_edit = QTextEdit(self.groupBox_2)
        self.video_progress_logs_text_edit.setObjectName(u"video_progress_logs_text_edit")
        self.video_progress_logs_text_edit.setFrameShadow(QFrame.Plain)
        self.video_progress_logs_text_edit.setReadOnly(True)

        self.verticalLayout_14.addWidget(self.video_progress_logs_text_edit)


        self.verticalLayout_12.addWidget(self.groupBox_2)

        self.dump_logs_button = QPushButton(self.frame_2)
        self.dump_logs_button.setObjectName(u"dump_logs_button")
        self.dump_logs_button.setMinimumSize(QSize(0, 40))

        self.verticalLayout_12.addWidget(self.dump_logs_button)

        self.frame_5 = QFrame(self.frame_2)
        self.frame_5.setObjectName(u"frame_5")
        self.frame_5.setMinimumSize(QSize(0, 40))
        self.frame_5.setFrameShape(QFrame.StyledPanel)
        self.frame_5.setFrameShadow(QFrame.Raised)
        self.horizontalLayout_2 = QHBoxLayout(self.frame_5)
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.horizontalLayout_2.setContentsMargins(0, 0, 0, 0)
        self.schedule_more_button = QPushButton(self.frame_5)
        self.schedule_more_button.setObjectName(u"schedule_more_button")
        self.schedule_more_button.setMinimumSize(QSize(0, 40))

        self.horizontalLayout_2.addWidget(self.schedule_more_button)

        self.show_scheduled_runs_button = QPushButton(self.frame_5)
        self.show_scheduled_runs_button.setObjectName(u"show_scheduled_runs_button")
        self.show_scheduled_runs_button.setMinimumSize(QSize(0, 40))

        self.horizontalLayout_2.addWidget(self.show_scheduled_runs_button)


        self.verticalLayout_12.addWidget(self.frame_5)


        self.horizontalLayout_5.addWidget(self.frame_2)


        self.verticalLayout_5.addWidget(self.video_gen_in_progress_widget)


        self.horizontalLayout.addWidget(self.working_area_frame)


        self.verticalLayout.addWidget(self.main_frame)

        MainWindow.setCentralWidget(self.centralwidget)

        self.retranslateUi(MainWindow)

        self.open_video_gen_stat_only_widget_button.setDefault(False)


        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"MainWindow", None))
        self.bist_a_version_label.setText(QCoreApplication.translate("MainWindow", u"version : 3.0.0", None))
        self.bist_a_icon_label.setText(QCoreApplication.translate("MainWindow", u"video_icon", None))
        self.bist_a_icon_label_2.setText(QCoreApplication.translate("MainWindow", u"graph_icon", None))
        self.bist_a_logo_label.setText(QCoreApplication.translate("MainWindow", u"BIST ANALYZER", None))
        self.open_video_gen_video_stat_button.setText(QCoreApplication.translate("MainWindow", u"  Generate Video + Statistics", None))
        self.open_video_gen_video_only_widget_button.setText(QCoreApplication.translate("MainWindow", u"  Generate Only Video         ", None))
        self.open_video_gen_stat_only_widget_button.setText(QCoreApplication.translate("MainWindow", u"  Generate Only Statistics    ", None))
        self.open_viewer_3d_widget_button.setText(QCoreApplication.translate("MainWindow", u"  3D Visualization               ", None))
        self.open_video_gen_progress_widget_button.setText(QCoreApplication.translate("MainWindow", u"  Progress                          ", None))
        self.groupBox.setTitle(QCoreApplication.translate("MainWindow", u"System Settings", None))
        self.out_dir_select_button.setText(QCoreApplication.translate("MainWindow", u" Open", None))
        self.rec_dir_label.setText(QCoreApplication.translate("MainWindow", u"Recordings Path", None))
        self.rec_dir_select_button.setText(QCoreApplication.translate("MainWindow", u" Open", None))
        self.out_dir_error_label.setText("")
        self.no_parallel_processes_label.setText(QCoreApplication.translate("MainWindow", u"No of Parallel Processes", None))
        self.rec_dir_error_label.setText("")
        self.out_dir_label.setText(QCoreApplication.translate("MainWindow", u"Video/Statistics Path", None))
        self.label_5.setText("")
        self.video_settings_group_box.setTitle(QCoreApplication.translate("MainWindow", u"Video / Statistics Settings", None))
        self.fiducial_pt_checkbox.setText(QCoreApplication.translate("MainWindow", u"Draw Fiducial Points", None))
        self.vid_resolution_label.setText(QCoreApplication.translate("MainWindow", u"Video Resolution", None))
        self.only_tagged_frame_checkbox.setText(QCoreApplication.translate("MainWindow", u"Only Tagged Frames", None))
        self.video_type_label.setText(QCoreApplication.translate("MainWindow", u"Video Type", None))
        self.face_mesh_checkbox.setText(QCoreApplication.translate("MainWindow", u"Draw Face Mesh", None))
        self.video_type_combobox.setItemText(0, QCoreApplication.translate("MainWindow", u"MPIC Video", None))
        self.video_type_combobox.setItemText(1, QCoreApplication.translate("MainWindow", u"Superimposed Video", None))

        self.vid_resolution_combobox.setItemText(0, QCoreApplication.translate("MainWindow", u"1296 x 972", None))
        self.vid_resolution_combobox.setItemText(1, QCoreApplication.translate("MainWindow", u"648 x 486", None))

        self.optitrack_markers_checkbox.setText(QCoreApplication.translate("MainWindow", u"Draw OT Markers", None))
        self.synced_frame_sampler_label.setText(QCoreApplication.translate("MainWindow", u"Bin File Processing Interval", None))
        # self.superimposition_tagged_frame.setText(QCoreApplication.translate("MainWindow",u"Tagged Files Only", None))
        self.groupBox_3.setTitle(QCoreApplication.translate("MainWindow", u"Files Selector", None))
        self.schedule_for_run_button.setText(QCoreApplication.translate("MainWindow", u" Schedule for Run", None))
        self.start_generating_button.setText(QCoreApplication.translate("MainWindow", u" Start Generating", None))
        self.select_all_button.setText(QCoreApplication.translate("MainWindow", u" Select All", None))
        self.cancel_schedule_button.setText(QCoreApplication.translate("MainWindow", u" Cancel", None))
        self.remove_all_button.setText(QCoreApplication.translate("MainWindow", u" Remove All", None))
        self.filter_video_combobox.setItemText(0, QCoreApplication.translate("MainWindow", u"All Videos", None))
        self.filter_video_combobox.setItemText(1, QCoreApplication.translate("MainWindow", u"MPIC + Optitrack", None))
        self.filter_video_combobox.setItemText(2, QCoreApplication.translate("MainWindow", u"MPIC + Kinect", None))

        self.filter_video_text.setText(QCoreApplication.translate("MainWindow", u"Filter Videos", None))
        self.Recording_path_browse_button.setText(QCoreApplication.translate("MainWindow", u" Browse", None))
        self.Lauch_viewer3d_application.setText(QCoreApplication.translate("MainWindow", u"Launch Viewer 3D", None))
        self.output_path_label.setText(QCoreApplication.translate("MainWindow", u"CSV Path", None))
        self.viewer_3d_recordin_path_label.setText(QCoreApplication.translate("MainWindow", u"Recording Path", None))
        self.ouput_path_browse_button.setText(QCoreApplication.translate("MainWindow", u" Browse", None))
        self.recording_path_viewer3d_icon.setText("")
        self.output_pathviewer3d_icon.setText("")
        self.groupBox_5.setTitle(QCoreApplication.translate("MainWindow", u"Video Progress", None))
        self.label_12.setText(QCoreApplication.translate("MainWindow", u"Video Progress", None))
        self.label_13.setText(QCoreApplication.translate("MainWindow", u"Statistics Progress", None))
        self.currently_processing_video.setText("")
        self.video_progress_groupbox.setTitle(QCoreApplication.translate("MainWindow", u"Video Status", None))
        self.groupBox_4.setTitle(QCoreApplication.translate("MainWindow", u"Session Summary", None))
        self.summary_failed_label.setText(QCoreApplication.translate("MainWindow", u"0", None))
        self.summary_remaining_label.setText(QCoreApplication.translate("MainWindow", u"0", None))
        self.label_8.setText(QCoreApplication.translate("MainWindow", u"Failed", None))
        self.label.setText(QCoreApplication.translate("MainWindow", u"Total Recordings", None))
        self.label_3.setText(QCoreApplication.translate("MainWindow", u"Success", None))
        self.summary_time_elapsed_label.setText(QCoreApplication.translate("MainWindow", u"0", None))
        self.label_11.setText(QCoreApplication.translate("MainWindow", u"Remaining", None))
        self.summary_success_label.setText(QCoreApplication.translate("MainWindow", u"0", None))
        self.label_15.setText(QCoreApplication.translate("MainWindow", u"Time Elapsed", None))
        self.summary_total_label.setText(QCoreApplication.translate("MainWindow", u"0", None))
        self.label_2.setText(QCoreApplication.translate("MainWindow", u"Start Date and Time", None))
        self.summary_start_time_label.setText(QCoreApplication.translate("MainWindow", u"0", None))
        self.groupBox_2.setTitle(QCoreApplication.translate("MainWindow", u"Logs", None))
        self.dump_logs_button.setText(QCoreApplication.translate("MainWindow", u"Dump Logs", None))
        self.schedule_more_button.setText(QCoreApplication.translate("MainWindow", u"Schedule Another Session", None))
        self.show_scheduled_runs_button.setText(QCoreApplication.translate("MainWindow", u"Show All Sessions", None))
    # retranslateUi

