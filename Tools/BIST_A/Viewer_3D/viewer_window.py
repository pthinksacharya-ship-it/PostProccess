from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QDialog, QLabel, QSizePolicy, \
    QPushButton, QFileDialog, QProgressBar, QGroupBox, QSlider, QStyle, QStyleOptionSlider, QApplication, QCheckBox, QTextEdit,\
    QLineEdit, QRadioButton, QMessageBox, QComboBox
from PyQt5.QtGui import QPalette, QColor, QImage, QPixmap, QTransform, QVector3D, QPainter, QBrush, QPaintEvent, \
    QMouseEvent, QIntValidator
# from cryptography.fernet import Fernet
from PyQt5.QtGui import QPalette, QColor, QImage, QPixmap, QTransform, QFont
from PyQt5.QtCore import *
from PyQt5 import QtWidgets
from cryptography.fernet import Fernet
import pyqtgraph as pg
import numpy as np
import regex as re
import pandas as pd
import os, glob, logging, time
import json
import ctypes
import collections
from qtrangeslider import QRangeSlider, QLabeledRangeSlider
import sys
from stl import mesh
from PyQt5 import QtCore
# from PyQt5.QtCore import QThread, pyqtSignal, pyqtSlot
from pyqtgraph.opengl import GLViewWidget, GLGridItem, GLMeshItem, MeshData, GLLinePlotItem, GLScatterPlotItem
from Tools.BIST_A.Viewer_3D import MPIC_Data_Transformations
from Tools.BIST_A.Viewer_3D import mbw_parser


class CreateGraphWidget(QWidget):
    startemitdata = pyqtSignal()
    stopemitdata = pyqtSignal()

    def __init__(self):
        super(CreateGraphWidget, self).__init__()

        self.df_live_viewer = None
        #self.loadData()
        # Load sew and Face Model
        # self.sew_file = open("C:\\Users\\SARKASO\\Desktop\\CheckSew\\X118-596_13102022.sew", "r")

        # self.sew_file = open("Viewer_3D/StickeringConcept.sew", "r")
        # self.sew_text = self.sew_file.read()

        # Initialize Transformation Module
        self.transfomation = MPIC_Data_Transformations.Transformations()
        self.transfomation.initialize()

        self.STLfilename = r'Viewer_3D/face_model/facemodel.stl'
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_data)
        self.frame_counter = 0
        self.combobox_model = []

        # Initialize Flags
        self.__set_flags()

        self.graph_limit = 150
        self.current_framenumber_set = []
        self.current_eyeopening_set = []
        self.current_quality_eg_set = []
        self.current_quality_ho_set = []
        self.current_quality_hp_set = []
        self.current_angular_accuracy_set = []


        #self.setWindowTitle('3D Viewer')
        self.mainLayout = QHBoxLayout()
        self.createLayout()
        self.setLayout(self.mainLayout)

    def set_world_model(self, world_model_data, recording_path, recording_name):
        self.mbw_dict=self.world_model_data = world_model_data
        # self.sew_car_type = sew_parser.get_car_type(self.sew_text)
        # self.sew_world_model = sew_parser.get_world_model(self.sew_text, car_type=self.sew_car_type)
        # self.sew_poi_model = sew_parser.get_poi_model(self.sew_text)
        # worldmodel_data = self.sew_world_model, HD = self.sew_car_type
        self.mbw_car_type = mbw_parser.get_car_type(self.world_model_data)
        self.mbw_world_model = mbw_parser.get_world_model(self.world_model_data, car_type=self.mbw_car_type)
        self.mbw_poi_model = mbw_parser.get_poi_model(self.world_model_data)
        self.transfomation.worldmodel_data = self.mbw_world_model
        self.transfomation.HD = self.mbw_car_type
        self.recording_path = recording_path
        self.RecordingName = recording_name
        #self.loadWorldModel()
        self.loadWorldModel_mbw()
        self.createHighlightedROIPlane()


    def __set_flags(self):

        self.flag_hohp = False
        self.flag_eyegaze_intersections = False
        self.flag_left_eyegaze_intersections = False
        self.flag_right_eyegaze_intersections = False
        self.flag_ho_z_intersections = False
        self.flag_eyegaze_vector = False
        self.flag_left_eyegaze_vector = False
        self.flag_right_eyegaze_vector = False
        self.flag_angular_accuracy = False
        self.flag_loadtagdata = False

        # flag_data_input: 0 -> SME, 1 -> OT
        self.flag_data_input_mapping = {'SME': 0, 'OT': 1, 'ALGO': 2}
        #change this flag to a string and use accordingly
        self.flag_data_input = self.flag_data_input_mapping['SME']

        self.flag_quality_eg = False
        self.flag_quality_ho = False
        self.flag_quality_hp = False

        # flag_play_status: -1 -> new load or load after stop
        # flag_play_status: 0 -> Pause State
        # flag_play_status: 1 -> Play State
        self.flag_play_status = -1

    def get_poi_info_data(self,poi_name):
        poi_name = str(poi_name)
        if poi_name == 'nan':
            return np.nan, np.nan, np.nan
        elif poi_name:
            return [self.mbw_poi_model[poi_name]['x'],
                    self.mbw_poi_model[poi_name]['y'],
                    self.mbw_poi_model[poi_name]['z']]
        else:
            return np.nan, np.nan, np.nan

    def get_angular_accuracy(self,eye_origin_3D,eye_gaze_vector,target_point_3D):
        # if gaze_type == 0:
        eye_origin_3D = np.array(eye_origin_3D)
        eye_gaze_vector = np.array(eye_gaze_vector)
        # elif gaze_type == 1:
        #     eye_origin_3D = np.array(row['sSmartEyeGT.LeftEyeGazeOrigin_3D'])
        #     eye_gaze_vector = np.array(row['sSmartEyeGT.LeftGazeDirection_3D'])
        # else:
        #     eye_origin_3D = np.array(row['sSmartEyeGT.RightEyeGazeOrigin_3D'])
        #     eye_gaze_vector = np.array(row['sSmartEyeGT.RightGazeDirection_3D'])

        target_point_3D = np.array(target_point_3D)
        if target_point_3D[0] == np.nan:
            return np.nan

        else:
            target_point_3D = target_point_3D.astype(float)

        # eye_gaze_3D = np.array(row['TrueGazeIntersection_3D'])
        target_gaze_vector = np.subtract(target_point_3D,eye_origin_3D)
        target_gaze_vector = target_gaze_vector / np.linalg.norm(target_gaze_vector)
        # eye_gaze_vector = eye_gaze_3D - eye_origin_3D
        eye_gaze_vector = eye_gaze_vector / np.linalg.norm(eye_gaze_vector)

        target_gaze_pitch = np.arcsin(-target_gaze_vector[1])
        target_gaze_yaw = np.arctan2(-target_gaze_vector[0], - target_gaze_vector[2])

        eye_gaze_pitch = np.arcsin(-eye_gaze_vector[1])
        eye_gaze_yaw = np.arctan2(-eye_gaze_vector[0], -eye_gaze_vector[2])

        yaw_error = target_gaze_yaw - eye_gaze_yaw
        pitch_error = target_gaze_pitch - eye_gaze_pitch

        theta_angle = np.arccos(np.dot(target_gaze_vector, eye_gaze_vector))
        # /(np.linalg.norm(target_gaze_vector) * np.linalg.norm(eye_gaze_3D)))
        # print(theta_angle)
        return theta_angle * 57.3

    def createLayout(self):
        self.define_leftpane()
        self.define_rightpane()
        self.mainLayout.addLayout(self.leftValuePanelayout)
        self.mainLayout.addLayout(self.rightGraphicsPaneLayout)

    def define_leftpane(self):
        self.leftValuePanelayout = QVBoxLayout()
        self.leftValuePanelayout.addWidget(self.define_groupbox_3D_plot())
        self.leftValuePanelayout.addWidget(self.define_groupbox_graph_plot())
        # self.leftValuePanelayout.addWidget(self.define_groupbox_quality_plot())
        self.leftValuePanelayout.addWidget(self.define_groupbox_play())
        # self.play_btn = QPushButton()
        # self.play_btn.setText('Play')
        # self.leftValuePanelayout.addWidget(self.play_btn)

    def define_rightpane(self):
        self.rightGraphicsPaneLayout = QVBoxLayout()

        # Define Sublayouts
        self.sublayout0 = QHBoxLayout()

        self.more_graphs_btn = QPushButton('More Graphs')

        self.rightGraphicsPaneLayout.addLayout(self.sublayout0)
        self.rightGraphicsPaneLayout.addSpacing(5)
        self.rightGraphicsPaneLayout.addWidget(self.define_groupbox_labels())
        self.rightGraphicsPaneLayout.addWidget(self.define_groupbox_data_input_stats())
        self.rightGraphicsPaneLayout.addWidget(self.define_groupbox_quality_stats())
        self.rightGraphicsPaneLayout.addWidget(self.define_groupbox_info_stats())
        self.rightGraphicsPaneLayout.addWidget(self.define_groupbox_values_stats())
        self.rightGraphicsPaneLayout.addWidget(self.more_graphs_btn)
        # self.rightGraphicsPaneLayout.addSpacing(5)
        # self.rightGraphicsPaneLayout.addLayout(self.sublayout3)
        # self.rightGraphicsPaneLayout.addSpacing(5)
        # self.rightGraphicsPaneLayout.addLayout(self.sublayout2)
        # self.rightGraphicsPaneLayout.addSpacing(5)
        # self.rightGraphicsPaneLayout.addLayout(self.sublayout4)
        # self.rightGraphicsPaneLayout.addSpacing(5)

    def define_groupbox_play(self):
        onlyInt = QIntValidator()
        onlyInt.setRange(1, 14)

        self.playPane = QGroupBox()
        self.playPanelayout = QGridLayout()
        self.playPane.setLayout(self.playPanelayout)

        self.play_btn = QPushButton()
        self.play_btn.setText('Play')
        self.play_btn.setStyleSheet("background-color: lightgrey")
        self.play_btn.clicked.connect(self.play_btn_clicked)
        self.play_btn.clicked.connect(self.play_btn_clicked2)

        self.stop_btn = QPushButton()
        self.stop_btn.setText('Stop')
        self.stop_btn.setStyleSheet("background-color: lightgrey")
        self.stop_btn.clicked.connect(self.stop_btn_clicked)
        self.stop_btn.clicked.connect(self.stop_btn_clicked2)

        self.imageview_btn = QPushButton()
        self.imageview_btn.setText('Image View')
        self.imageview_btn.setEnabled(False)

        self.label_sample_rate = QLabel("Sample Rate")
        self.lineedit_sample_rate = QLineEdit("10")
        self.lineedit_sample_rate.setValidator(onlyInt)

        self.label_fps = QLabel("FPS")
        self.lineedit_fps = QLineEdit("10")

        # self.label_fps = QLabel("Frame Number")
        self.lineedit_frame_number = QLineEdit("Frame Number")
        self.lineedit_frame_number.setEnabled(False)
        self.lineedit_frame_number.setValidator(onlyInt)

        self.playPanelayout.addWidget(self.label_sample_rate, 0, 0)
        self.playPanelayout.addWidget(self.lineedit_sample_rate, 0, 1)
        self.playPanelayout.addWidget(self.label_fps, 0, 2)
        self.playPanelayout.addWidget(self.lineedit_fps, 0, 3)
        self.playPanelayout.addWidget(self.play_btn,0,4)
        self.playPanelayout.addWidget(self.stop_btn, 0, 5)
        self.playPanelayout.addWidget(self.lineedit_frame_number, 0, 6)
        self.playPanelayout.addWidget(self.imageview_btn, 0, 7)

        return self.playPane
    def play_btn_clicked2(self):
        self.startemitdata.emit()

    def play_btn_clicked(self):
        # flag_play_status: -1 -> new load or load after stop
        # flag_play_status: 0 -> Pause State
        # flag_play_status: 1 -> Play State
        if self.flag_play_status == -1:
            # First time data load
            self.play_btn.setText("Loading...")
            self.play_btn.setStyleSheet("background-color: yellow")
            loadData_msgBox = QMessageBox()
            loadData_msgBox.setIcon(QMessageBox.Warning)
            loadData_msgBox.setText("Loading Transformed data points!! This will take some time....\nClick OK to Start.")
            loadData_msgBox.exec()

            # Load Data
            self.df_live_viewer['POI_Name'] = self.df_live_viewer['POI_Name'].astype(str)
            if self.flag_loadtagdata == True:
                self.df_live_viewer = self.df_live_viewer[self.df_live_viewer['POI_Name']!='nan']
            #if self.flag_hohp == true
                #if self.otflag== true
                    #calc and add headcenter to df.

            if self.flag_ho_z_intersections == True:
                if self.flag_data_input == 0:
                    self.df_live_viewer['sSmartEyeGT.EyeGazeOrigin_3D'] = self.df_live_viewer[
                        ["sSmartEyeGT.GazeOrigin.x", "sSmartEyeGT.GazeOrigin.y", "sSmartEyeGT.GazeOrigin.z"]].values.tolist()
                    self.df_live_viewer['sSmartEyeGT.LeftEyeGazeOrigin_3D'] = self.df_live_viewer[
                        ["sSmartEyeGT.LeftGazeOrigin.x", "sSmartEyeGT.LeftGazeOrigin.y",
                         "sSmartEyeGT.LeftGazeOrigin.z"]].values.tolist()
                    self.df_live_viewer['sSmartEyeGT.RightEyeGazeOrigin_3D'] = self.df_live_viewer[
                        ["sSmartEyeGT.RightGazeOrigin.x", "sSmartEyeGT.RightGazeOrigin.y",
                         "sSmartEyeGT.RightGazeOrigin.z"]].values.tolist()

                    self.df_live_viewer['sSmartEyeGT.LeftEyeInnerCorner_3D'] = self.df_live_viewer[
                        ["sSmartEyeGT.LeftEyeInnerCorner3D.x", "sSmartEyeGT.LeftEyeInnerCorner3D.y",
                         "sSmartEyeGT.LeftEyeInnerCorner3D.z"]].values.tolist()
                    self.df_live_viewer['sSmartEyeGT.LeftEyeOuterCorner_3D'] = self.df_live_viewer[
                        ["sSmartEyeGT.LeftEyeOuterCorner3D.x", "sSmartEyeGT.LeftEyeOuterCorner3D.y",
                         "sSmartEyeGT.LeftEyeOuterCorner3D.z"]].values.tolist()
                    self.df_live_viewer['sSmartEyeGT.RightEyeInnerCorner_3D'] = self.df_live_viewer[
                        ["sSmartEyeGT.RightEyeInnerCorner3D.x", "sSmartEyeGT.RightEyeInnerCorner3D.y",
                         "sSmartEyeGT.RightEyeInnerCorner3D.z"]].values.tolist()
                    self.df_live_viewer['sSmartEyeGT.RightEyeOuterCorner_3D'] = self.df_live_viewer[
                        ["sSmartEyeGT.RightEyeOuterCorner3D.x", "sSmartEyeGT.RightEyeOuterCorner3D.y",
                         "sSmartEyeGT.RightEyeOuterCorner3D.z"]].values.tolist()

                    # print("SS: Here 282")
                    self.df_live_viewer[['sSmartEyeGT.Single_Intersection_HO_3D_ROI', 'sSmartEyeGT.Single_Intersection_HO_3D']] = \
                        self.df_live_viewer.apply(lambda x: pd.Series(
                            self.transfomation.Get_Single_Intersection_HO_3D(x['sSmartEyeGT.LeftEyeInnerCorner_3D'],
                                                                        x['sSmartEyeGT.LeftEyeOuterCorner_3D'],
                                                                        x['sSmartEyeGT.RightEyeInnerCorner_3D'],
                                                                        x['sSmartEyeGT.LeftEyeOuterCorner_3D'],
                                                                        x['sSmartEyeGT.HeadHeading'],
                                                                        x['sSmartEyeGT.HeadPitch'],
                                                                        x['sSmartEyeGT.HeadRoll']),
                            index=['Single_Intersection_HO_3D_ROI', 'Single_Intersection_HO_3D']), axis=1)

                    # self.df_live_viewer['sSmartEyeGT.Single_Intersection_HO_3D'] = self.df_live_viewer['sSmartEyeGT.Single_Intersection_HO_3D'].apply(lambda x: [float(i.strip()) for i in x[1:-1].split(',')])
                    # self.df_live_viewer['sSmartEyeGT.Single_Intersection_HO_3D'] = self.df_live_viewer['sSmartEyeGT.Single_Intersection_HO_3D'].apply(lambda x: [float(i.strip()) for i in x[1:-1].split(',')])

                    self.df_live_viewer[['sSmartEyeGT.Single_Intersection_HO_3D.x',
                                    'sSmartEyeGT.Single_Intersection_HO_3D.y',
                                    'sSmartEyeGT.Single_Intersection_HO_3D.z']] = pd.DataFrame(self.df_live_viewer['sSmartEyeGT.Single_Intersection_HO_3D'].tolist(), index= self.df_live_viewer.index)
                    # self.df_live_viewer.to_csv('all_df.csv')

                    # print("Loaded Data")
                elif self.flag_data_input == 1:
                    # pass
                    self.df_live_viewer['sOptiTrack.LeftEyeInnerCorner_3D'] = self.df_live_viewer[
                        ["sOptiTrack.LeftEyeInnerCorner3D.x", "sOptiTrack.LeftEyeInnerCorner3D.y",
                         "sOptiTrack.LeftEyeInnerCorner3D.z"]].values.tolist()
                    self.df_live_viewer['sOptiTrack.LeftEyeOuterCorner_3D'] = self.df_live_viewer[
                        ["sOptiTrack.LeftEyeOuterCorner3D.x", "sOptiTrack.LeftEyeOuterCorner3D.y",
                         "sOptiTrack.LeftEyeOuterCorner3D.z"]].values.tolist()
                    self.df_live_viewer['sOptiTrack.RightEyeInnerCorner_3D'] = self.df_live_viewer[
                        ["sOptiTrack.RightEyeInnerCorner3D.x", "sOptiTrack.RightEyeInnerCorner3D.y",
                         "sOptiTrack.RightEyeInnerCorner3D.z"]].values.tolist()
                    self.df_live_viewer['sOptiTrack.RightEyeOuterCorner_3D'] = self.df_live_viewer[
                        ["sOptiTrack.RightEyeOuterCorner3D.x", "sOptiTrack.RightEyeOuterCorner3D.y",
                         "sOptiTrack.RightEyeOuterCorner3D.z"]].values.tolist()

                    self.df_live_viewer[
                        ['sOptiTrack.Single_Intersection_HO_3D_ROI', 'sOptiTrack.Single_Intersection_HO_3D']] = \
                        self.df_live_viewer.apply(lambda x: pd.Series(
                            self.transfomation.Get_Single_Intersection_HO_3D(x['sOptiTrack.LeftEyeInnerCorner_3D'],
                                                                             x['sOptiTrack.LeftEyeOuterCorner_3D'],
                                                                             x['sOptiTrack.RightEyeInnerCorner_3D'],
                                                                             x['sOptiTrack.LeftEyeOuterCorner_3D'],
                                                                             x['sOptiTrack.HeadHeading'],
                                                                             x['sOptiTrack.HeadPitch'],
                                                                             x['sOptiTrack.HeadRoll']),
                            index=['Single_Intersection_HO_3D_ROI', 'Single_Intersection_HO_3D']), axis=1)

                    # self.df_live_viewer['sOptiTrack.Single_Intersection_HO_3D'] = self.df_live_viewer['sOptiTrack.Single_Intersection_HO_3D'].apply(lambda x: [float(i.strip()) for i in x[1:-1].split(',')])
                    # self.df_live_viewer['sOptiTrack.Single_Intersection_HO_3D'] = self.df_live_viewer['sOptiTrack.Single_Intersection_HO_3D'].apply(lambda x: [float(i.strip()) for i in x[1:-1].split(',')])

                    self.df_live_viewer[['sOptiTrack.Single_Intersection_HO_3D.x',
                                         'sOptiTrack.Single_Intersection_HO_3D.y',
                                         'sOptiTrack.Single_Intersection_HO_3D.z']] = pd.DataFrame(
                        self.df_live_viewer['sOptiTrack.Single_Intersection_HO_3D'].tolist(),
                        index=self.df_live_viewer.index)



            if self.flag_angular_accuracy == True:

                self.df_live_viewer['sSmartEyeGT.GazeDirection_3D'] = self.df_live_viewer[
                    ["sSmartEyeGT.GazeDirection.x", "sSmartEyeGT.GazeDirection.y",
                     "sSmartEyeGT.GazeDirection.z"]].values.tolist()
                self.df_live_viewer['sSmartEyeGT.EyeGazeOrigin_3D'] = self.df_live_viewer[
                    ["sSmartEyeGT.GazeOrigin.x", "sSmartEyeGT.GazeOrigin.y", "sSmartEyeGT.GazeOrigin.z"]].values.tolist()

                self.df_live_viewer['POI_3D_x'], self.df_live_viewer['POI_3D_y'], self.df_live_viewer['POI_3D_z'] = \
                    zip(*self.df_live_viewer['POI_Name'].apply(self.get_poi_info_data))

                self.df_live_viewer['TargetPoint_3D'] = self.df_live_viewer[['POI_3D_x','POI_3D_y','POI_3D_z']].values.tolist()
                self.df_live_viewer['AngularAccuracy'] = \
                    self.df_live_viewer.apply(lambda x : self.get_angular_accuracy(
                                                                       x['sSmartEyeGT.EyeGazeOrigin_3D'],
                                                                       x['sSmartEyeGT.GazeDirection_3D'],
                                                                       x['TargetPoint_3D']
                                                                    ), axis = 1)
            # if not os.path.exists(os.path.join(self.recording_path, 'Validation_Reports')):
            #     os.mkdir(os.path.join(self.recording_path, 'Validation_Reports'))
            # csv_path = str(self.recording_path)+'\\'+'Validation_Reports'+'\\'+str(self.RecordingName)+'.csv'
            # self.df_live_viewer.to_csv(csv_path)
            # csv_encrypt_path = str(self.recording_path)+'\\'+'Validation_Reports'+'\\'+str(self.RecordingName)+'_encrypted'+'.csv'
            # with open('filekey.key', 'rb') as filekey:
            #     key = filekey.read()
            # fernet = Fernet(key)
            # with open(csv_path, 'rb') as file:
            #     original = file.read()
            # encrypted = fernet.encrypt(original)
            # with open(csv_encrypt_path, 'wb') as encrypted_file:
            #     encrypted_file.write(encrypted)
            # os.remove(csv_path)
            loadDataCompleted_msgBox = QMessageBox()
            loadDataCompleted_msgBox.setIcon(QMessageBox.Warning)
            loadDataCompleted_msgBox.setText("Loading Data Completed!!!")
            loadDataCompleted_msgBox.exec()

            # print(self.df_live_viewer.iloc[0].to_string())
            if self.flag_eyegaze_intersections == True:
                self.eyegaze_intersection_plot.show()
                self.AB_highlighted.show()
                self.BD_highlighted.show()
                self.CA_highlighted.show()
                self.CD_highlighted.show()
            if self.flag_eyegaze_vector == True:
                self.eyegaze_vector_plot.show()


            self.groupbox_labels_stats.setEnabled(False)
            self.groupbox_data_input_stats.setEnabled(False)
            self.groupbox_quality_stats.setEnabled(False)
            self.groupbox_info_stats.setEnabled(True)
            self.groupbox_values_stats.setEnabled(True)

            self.lineedit_sample_rate.setEnabled(False)
            self.lineedit_fps.setEnabled(False)
            self.play_btn.setStyleSheet("background-color: lightgreen")
            self.play_btn.setText("Pause")
            self.stop_btn.setStyleSheet("background-color: red")
            # self.loadData()
            self.flag_play_status = 1
            self.timer.start(1000/int(self.lineedit_fps.text()))
            pass
        elif self.flag_play_status == 0:
            # Replay from pause mode
            if self.flag_eyegaze_intersections == True:
                self.eyegaze_intersection_plot.show()
                self.AB_highlighted.show()
                self.BD_highlighted.show()
                self.CA_highlighted.show()
                self.CD_highlighted.show()
            if self.flag_eyegaze_vector == True:
                self.eyegaze_vector_plot.show()
            if self.flag_ho_z_intersections == True:
                self.ho_z_intersection_plot.show()
                self.ho_z_intersection_plot_points.show()

            self.play_btn.setStyleSheet("background-color: lightgreen")
            self.play_btn.setText("Pause")
            self.lineedit_frame_number.setEnabled(False)
            self.imageview_btn.setEnabled(False)
            self.flag_play_status = 1
            self.timer.start(1000 / int(self.lineedit_fps.text()))
            pass
        else:
            # Play going on. need to pause

            if self.flag_eyegaze_intersections == True:
                self.eyegaze_intersection_plot.show()
            if self.flag_eyegaze_vector == True:
                self.eyegaze_vector_plot.show()
            if self.flag_ho_z_intersections == True:
                self.ho_z_intersection_plot.show()

            self.play_btn.setStyleSheet("background-color: green")
            self.play_btn.setText("Play")
            self.lineedit_frame_number.setText(self.lineedit_info_frame_number.text())

            self.lineedit_frame_number.setEnabled(True)
            self.imageview_btn.setEnabled(True)
            self.flag_play_status = 0
            self.timer.stop()

    @Slot(dict)
    def loadliveData(self, data_dict):
        print(data_dict)

    def loadData(self, df):
        # SME
        # Part A: Calculate HO Z-Intercept
        # Part B: Calculate Angular Accuracy
        #self.df_live_viewer = pd.read_csv('all_data_taginfo.csv')
        self.df_live_viewer = df
        print(self.df_live_viewer.shape)
        self.df_live_viewer = self.df_live_viewer[self.df_live_viewer['SequenceNumber'].notnull()]
        self.df_live_viewer = self.df_live_viewer.reset_index()

    def load_csv_to_df(self, path, key):
        fernet = Fernet(key)
        with open(path, 'rb') as enc_file:
            encrypted = enc_file.read()
        decrypted = fernet.decrypt(encrypted)
        new_csv_path = path+'_.csv'
        with open(new_csv_path,'wb') as dec_file:
            dec_file.write(decrypted)
        temp_df = pd.read_csv(new_csv_path)
        os.remove(new_csv_path)
        self.loadData(temp_df)



    def update_data(self):
        # print("Update Data")
        # print(self.df_live_viewer.iloc[0].to_string())
        self.frame_counter += int(self.lineedit_sample_rate.text())
        try:
            self.current_frame_data = self.df_live_viewer.iloc[self.frame_counter]
            # print(self.current_frame_data.to_string())
        except IndexError as e:
            msgBox = QMessageBox()
            msgBox.setIcon(QMessageBox.Warning)
            msgBox.setText("End of Data Stream.")
            self.stop_btn_clicked()
            msgBox.exec()

        self.current_framenumber_set.append(int(self.current_frame_data['frameNumber']))
        self.current_framenumber_set = self.current_framenumber_set[-(self.graph_limit):]

        if self.flag_quality_eg == True:
            self.current_quality_eg_set.append(float(self.current_frame_data['sSmartEyeGT.GazeDirectionQ']))
            self.current_quality_eg_set = self.current_quality_eg_set[-(self.graph_limit):]
            self.update_quality_eg_curve()

        if self.flag_quality_ho == True:
            self.current_quality_ho_set.append(float(self.current_frame_data['sSmartEyeGT.HeadRotationQ']))
            self.current_quality_ho_set = self.current_quality_ho_set[-(self.graph_limit):]
            self.update_quality_ho_curve()

        if self.flag_angular_accuracy == True:
            self.current_angular_accuracy_set.append(float(self.current_frame_data['AngularAccuracy']))
            self.current_angular_accuracy_set = self.current_angular_accuracy_set[-(self.graph_limit):]
            self.update_angular_accuracy_curve()

        if self.flag_quality_hp == True:
            self.current_quality_hp_set.append(float(self.current_frame_data['sSmartEyeGT.HeadPositionQ']))
            self.current_quality_hp_set = self.current_quality_hp_set[-(self.graph_limit):]
            self.update_quality_hp_curve()

        if self.flag_eyegaze_intersections == True:
            self.update_eyegaze_intersections()
            self.highlightEyeGazeROI(self.current_frame_data['sSmartEyeGT.ClosestWorldIntersection.ObjectName'])
            # sys.exit(0)

        if self.flag_ho_z_intersections == True:
            self.update_ho_z_intersections()

        if self.flag_eyegaze_vector == True:
            self.update_eyegaze_vector()

        if self.flag_hohp == True:
            self.update_hohp()

        self.update_line_edit_info_frame_number(str(self.current_frame_data['frameNumber']))
        self.update_line_edit_tag_name(f"{self.current_frame_data['POI_Name']} ({self.current_frame_data['ROI_Name']})")
        # print("just outside the 0 if loop")

        if self.flag_data_input == 0:
            # print("entered inside the zero thingy")
            self.current_eyeopening_set.append(float(self.current_frame_data['sSmartEyeGT.EyelidOpening']))
            self.current_eyeopening_set = self.current_eyeopening_set[-(self.graph_limit):]
            self.update_eyeopening_curve()

            if self.flag_data_input == 0:
                self.update_lineedit_value_stats_HP(round(float(self.current_frame_data['sSmartEyeGT.HeadPosition.x']),2),
                                                    round(float(self.current_frame_data['sSmartEyeGT.HeadPosition.y']),2),
                                                    round(float(self.current_frame_data['sSmartEyeGT.HeadPosition.z']),2))

                self.update_lineedit_value_stats_HO(round(float(self.current_frame_data['sSmartEyeGT.HeadHeading']),2),
                                                    round(float(self.current_frame_data['sSmartEyeGT.HeadPitch']),2),
                                                    round(float(self.current_frame_data['sSmartEyeGT.HeadRoll']),2))
                if self.flag_ho_z_intersections == True:
                    self.update_lineedit_value_stats_HOI(
                        round(float(self.current_frame_data['sSmartEyeGT.Single_Intersection_HO_3D.x']), 2),
                        round(float(self.current_frame_data['sSmartEyeGT.Single_Intersection_HO_3D.y']), 2),
                        round(float(self.current_frame_data['sSmartEyeGT.Single_Intersection_HO_3D.z']), 2))

                self.update_lineedit_value_stats_EG(round(float(self.current_frame_data['sSmartEyeGT.GazeHeading']),2),
                                                    round(float(self.current_frame_data['sSmartEyeGT.GazePitch']),2))

                self.update_lineedit_value_stats_EGI(round(float(self.current_frame_data['sSmartEyeGT.ClosestWorldIntersection.worldPoint.x']), 2),
                                                    round(float(self.current_frame_data['sSmartEyeGT.ClosestWorldIntersection.worldPoint.y']), 2),
                                                    round(float(self.current_frame_data['sSmartEyeGT.ClosestWorldIntersection.worldPoint.z']), 2))

            # print("just before the else")

        elif self.flag_data_input == 1:
            # print("entering here")
            # pass
            self.update_lineedit_value_stats_HP(
                round(float(self.current_frame_data['sOptiTrack.HeadPosition.x']), 2),
                round(float(self.current_frame_data['sOptiTrack.HeadPosition.y']), 2),
                round(float(self.current_frame_data['sOptiTrack.HeadPosition.z']), 2))

            self.update_lineedit_value_stats_HO(round(float(self.current_frame_data['sOptiTrack.HeadHeading']), 2),
                                                round(float(self.current_frame_data['sOptiTrack.HeadPitch']), 2),
                                                round(float(self.current_frame_data['sOptiTrack.HeadRoll']), 2))
            if self.flag_ho_z_intersections == True:
                self.update_lineedit_value_stats_HOI(
                    round(float(self.current_frame_data['sOptiTrack.Single_Intersection_HO_3D.x']), 2),
                    round(float(self.current_frame_data['sOptiTrack.Single_Intersection_HO_3D.y']), 2),
                    round(float(self.current_frame_data['sOptiTrack.Single_Intersection_HO_3D.z']), 2))

            self.update_lineedit_value_stats_EG('Nan','Nan')
            self.update_lineedit_value_stats_EGI('Nan','Nan','Nan')

        # self.update_lineedit_value_stats_EGI(
        #     round(float(self.current_frame_data['sSmartEyeGT.ClosestWorldIntersection.worldPoint.x']), 2),
        #     round(float(self.current_frame_data['sSmartEyeGT.ClosestWorldIntersection.worldPoint.y']), 2),
        #     round(float(self.current_frame_data['sSmartEyeGT.ClosestWorldIntersection.worldPoint.z']), 2))
    def stop_btn_clicked2(self):
        self.stopemitdata.emit()

    def stop_btn_clicked(self):

        if self.flag_eyegaze_intersections == True:
            self.eyegaze_intersection_plot.hide()
        if self.flag_eyegaze_vector == True:
            self.eyegaze_vector_plot.hide()
        if self.flag_ho_z_intersections == True:
            self.ho_z_intersection_plot.hide()
            self.ho_z_intersection_plot_points.hide()

        self.groupbox_labels_stats.setEnabled(True)
        self.groupbox_data_input_stats.setEnabled(True)
        self.groupbox_quality_stats.setEnabled(True)
        self.groupbox_info_stats.setEnabled(False)
        self.groupbox_values_stats.setEnabled(False)
        self.play_btn.setText('Play')
        self.play_btn.setStyleSheet("background-color: lightgrey")
        self.stop_btn.setStyleSheet("background-color: lightgrey")
        self.lineedit_sample_rate.setEnabled(True)
        self.lineedit_fps.setEnabled(True)
        self.lineedit_frame_number.setEnabled(False)
        self.imageview_btn.setEnabled(False)
        self.flag_play_status = -1
        self.timer.stop()
        self.frame_counter = 0

        # Copy from init (Reset all)
        self.current_eyeopening_set = []
        self.current_framenumber_set = []
        self.current_quality_eg_set = []
        self.current_quality_ho_set = []
        self.current_quality_hp_set = []
        self.current_angular_accuracy_set = []

        self.plot_eyeopening_curve.setData(np.array(self.current_framenumber_set),
                                           np.array(self.current_eyeopening_set))
        self.plot_quality_eg_curve.setData(np.array(self.current_framenumber_set),
                                           np.array(self.current_quality_eg_set))
        self.plot_quality_ho_curve.setData(np.array(self.current_framenumber_set),
                                           np.array(self.current_quality_ho_set))
        self.plot_quality_hp_curve.setData(np.array(self.current_framenumber_set),
                                           np.array(self.current_quality_hp_set))
        self.plot_angular_accuracy_curve.setData(np.array(self.current_angular_accuracy_set),
                                                 np.array(self.current_frame_data))

        self.AB_highlighted.hide()
        self.BD_highlighted.hide()
        self.CA_highlighted.hide()
        self.CD_highlighted.hide()

    def define_groupbox_quality_plot(self):
        self.groupbox_quality_plot = QGroupBox('Quality')
        self.groupbox_quality_plot.setMinimumWidth(1100)
        # self.groupbox_angular_accuracy_plot.setMinimumHeight(250)
        self.groupbox_quality_plot.setCheckable(True)
        self.groupbox_quality_layout = QGridLayout()
        self.groupbox_quality_plot.setLayout(self.groupbox_quality_layout)
        self.groupbox_quality_layout.addWidget(self.define_quality_plot())

        return self.groupbox_quality_plot

    def define_quality_plot(self):
        self.plot_quality = pg.PlotWidget()
        self.plot_quality.showGrid(x=True, y=True)
        self.plot_quality.setLabel('left', 'Quality')
        self.plot_quality.setLabel('bottom', 'Frame Number')
        self.plot_quality.setYRange(0,1.1)
        self.plot_quality_eg_curve = self.plot_quality.plot(pen=(0, 255, 0))
        self.plot_quality_ho_curve = self.plot_quality.plot(pen=(255, 0, 0))
        self.plot_quality_hp_curve = self.plot_quality.plot(pen=(0, 0, 255))
        return self.plot_quality

    def update_quality_eg_curve(self):
        self.plot_quality_eg_curve.setData(np.array(self.current_framenumber_set), np.array(self.current_quality_eg_set))

    def update_quality_ho_curve(self):
        self.plot_quality_ho_curve.setData(np.array(self.current_framenumber_set), np.array(self.current_quality_ho_set))

    def update_quality_hp_curve(self):
        self.plot_quality_hp_curve.setData(np.array(self.current_framenumber_set), np.array(self.current_quality_hp_set))

    def define_eyeopening_plot(self):
        self.plot_eyeopening = pg.PlotWidget()
        self.plot_eyeopening.showGrid(x=True, y=True)
        self.plot_eyeopening.setLabel('left', 'Eye Opening')
        self.plot_eyeopening.setLabel('bottom', 'Frame Number')
        self.plot_eyeopening.setYRange(0,0.013)
        self.plot_eyeopening_curve = self.plot_eyeopening.plot(pen=(0, 255, 0))
        return self.plot_eyeopening

    def update_eyeopening_curve(self):
        self.plot_eyeopening_curve.setData(np.array(self.current_framenumber_set), np.array(self.current_eyeopening_set))

    def define_groupbox_graph_plot(self):
        self.groupbox_graph_plot = QGroupBox('Graphs')
        self.groupbox_graph_plot.setMinimumWidth(1100)
        # self.groupbox_angular_accuracy_plot.setMinimumHeight(250)
        self.groupbox_graph_plot.setCheckable(False)
        self.groupbox_graph_layout = QGridLayout()
        self.groupbox_graph_plot.setLayout(self.groupbox_graph_layout)
        self.label_angular_accuracy = QLabel('Angular Accuracy Graph')
        self.label_quality = QLabel('Quality')
        self.label_eyeopening = QLabel('Eye Opening')
        self.groupbox_graph_layout.addWidget(self.label_angular_accuracy, 0, 0)
        self.groupbox_graph_layout.addWidget(self.label_eyeopening, 0, 1)
        self.groupbox_graph_layout.addWidget(self.label_quality, 0, 2)
        self.groupbox_graph_layout.addWidget(self.define_angular_accuracy_plot(),1, 0)
        self.groupbox_graph_layout.addWidget(self.define_eyeopening_plot(), 1, 1)
        self.groupbox_graph_layout.addWidget(self.define_quality_plot(), 1, 2)
        # self.groupbox_graph_layout.addWidget(self.more_graphs_btn, 2, 1)
        return self.groupbox_graph_plot

    def define_angular_accuracy_plot(self):
        self.plot_angular_accuracy = pg.PlotWidget()
        self.plot_angular_accuracy.showGrid(x=True, y=True)
        self.plot_angular_accuracy.setYRange(0, 100)
        self.plot_angular_accuracy.setLabel('left', 'Angular Accuracy')
        self.plot_angular_accuracy.setLabel('bottom', 'Frame Number')
        self.plot_angular_accuracy_curve = self.plot_angular_accuracy.plot(pen=(0, 255, 0))
        return self.plot_angular_accuracy

    def update_angular_accuracy_curve(self):
        self.plot_angular_accuracy_curve.setData(np.array(self.current_framenumber_set), np.array(self.current_angular_accuracy_set))

    def define_groupbox_3D_plot(self):
        self.groupbox_image_plot = QGroupBox('3D View')
        self.groupbox_image_plot.setMinimumWidth(1100)
        self.groupbox_image_plot.setMinimumHeight(450)
        self.groupbox_image_plot.setCheckable(False)
        self.groupbox_image_plot_layout = QGridLayout()
        self.groupbox_image_plot.setLayout(self.groupbox_image_plot_layout)

        # MPIC Image
        self.groupbox_image_plot_layout.addWidget(self.define_3D_viewer(), 1, 0)
        # self.groupbox_image_plot_layout.addWidget(self.range_slider(), 2, 0)

        return self.groupbox_image_plot

    def define_imageplot(self):
        im_np = np.random.randint(0, 2 ** 16, (2592, 1944), np.uint16)

        self.imgItem = pg.ImageItem(im_np)
        self.scatter = pg.ScatterPlotItem(size=4, brush=pg.mkBrush(30, 255, 35, 255))

        self.red=pg.PlotCurveItem()
        self.green=pg.PlotCurveItem()
        self.blue=pg.PlotCurveItem()
        self.imageplot = pg.plot()
        self.imageplot.addItem(self.imgItem)
        self.imageplot.addItem(self.scatter)
        self.imageplot.addItem(self.red)
        self.imageplot.addItem(self.green)
        self.imageplot.addItem(self.blue)
        self.imageplot.showAxes(False)
        self.imageplot.invertY(True)
        self.imageplot.setXRange(0, 2592, padding=0)
        self.imageplot.setYRange(0, 1944, padding=0)

        return self.imageplot

    def define_3D_viewer(self):
        # self.sew_text = self.sew_file.read()

        self.viewer = GLViewWidget()
        self.viewer.orbit(60, 60)
        self.viewer.setWindowTitle('STL Viewer')
        # self.viewer.setCameraPosition(distance=1)
        self.currentSTL = None
        self.viewer.setCameraPosition(pos=QVector3D(0, 0, 0), distance=5, azimuth=30, elevation=30)
        self.x_axis_3D = GLLinePlotItem(pos=np.array([[0,0,0], [0.1,0,0]]), color = [1.0,0,0,1],width=2, antialias=False)
        self.y_axis_3D = GLLinePlotItem(pos=np.array([[0, 0, 0], [0, 0.1, 0]]), color=[0, 0, 1.0, 1], width=2, antialias=False)
        self.z_axis_3D = GLLinePlotItem(pos=np.array([[0, 0, 0], [0, 0, 0.1]]), color=[0, 1.0, 0, 1], width=2, antialias=False)
        self.viewer.addItem(self.x_axis_3D)
        self.viewer.addItem(self.y_axis_3D)
        self.viewer.addItem(self.z_axis_3D)
        # self.showSTL()
        # time.sleep(10)

        # self.viewer.setCameraPosition()


        return self.viewer

    def showSTL(self):
        if self.currentSTL:
            self.viewer.removeItem(self.currentSTL)

        self.vertexes, self.face = self.loadSTL(self.STLfilename)
        self.meshdata = MeshData(vertexes=self.vertexes, faces=self.face)
        # self.mesh = GLMeshItem(meshdata=self.meshdata, smooth=False, drawFaces=True, shader='shaded', drawEdges=True, edgeColor=(1, 1, 1, 1))
        self.mesh = GLMeshItem(meshdata=self.meshdata, smooth=False, drawFaces=True, shader='shaded', drawEdges=True,
                               edgeColor=(1, 1, 1, 1))


        self.viewer.addItem(self.mesh)
        self.mesh.scale(x=0.75,y=0.75,z=0.75, local=True)

        self.mesh.rotate(-90, x=1, y=0, z=0)
        self.mesh.rotate(0, x=0, y=1, z=0)
        self.mesh.rotate(0, x=0, y=0, z=1)
        # Z-axis movement wrt green (Yaw)
        # Y-axis movement wrt blue  (Roll)
        # X-axis movement wrt red   (Pitch)
        self.mesh.translate(0,0,0)

        # mesh.glRotated(90, 0, 0, 1)

        # print()

        # self.currentSTL = self.mesh

    def hideSTL(self):
        # print(self.viewer.items)
        self.viewer.removeItem(self.mesh)

    def loadSTL(self, filename):
        m = mesh.Mesh.from_file(filename)
        points = m.points.reshape(-1, 3)
        faces = np.arange(points.shape[0]).reshape(-1, 3)
        return points, faces

    def createROIPlane(self,pt_A,pt_B,pt_C,pt_D):


        AB = GLLinePlotItem(pos=np.array([pt_A, pt_B]), color=[1.0, 1.0, 1.0, 1], width=2, antialias=False)
        BD = GLLinePlotItem(pos=np.array([pt_B, pt_D]), color=[1.0, 1.0, 1.0, 1], width=2, antialias=False)
        CA = GLLinePlotItem(pos=np.array([pt_C, pt_A]), color=[1.0, 1.0, 1.0, 1], width=2, antialias=False)
        CD = GLLinePlotItem(pos=np.array([pt_C, pt_D]), color=[1.0, 1.0, 1.0, 1], width=2, antialias=False)
        self.viewer.addItem(AB)
        self.viewer.addItem(BD)
        self.viewer.addItem(CA)
        self.viewer.addItem(CD)
        #print('Added item')

    def createHighlightedROIPlane(self):
        self.AB_highlighted = GLLinePlotItem(pos=np.array([np.array([0, 0, 0]),np.array([0, 0, 0])]), color=[0, 1.0, 0, 1], width=2, antialias=False)
        self.BD_highlighted = GLLinePlotItem(pos=np.array([np.array([0, 0, 0]),np.array([0, 0, 0])]), color=[0, 1.0, 0, 1], width=2, antialias=False)
        self.CA_highlighted = GLLinePlotItem(pos=np.array([np.array([0, 0, 0]),np.array([0, 0, 0])]), color=[0, 1.0, 0, 1], width=2, antialias=False)
        self.CD_highlighted = GLLinePlotItem(pos=np.array([np.array([0, 0, 0]),np.array([0, 0, 0])]), color=[0, 1.0, 0, 1], width=2, antialias=False)
        self.viewer.addItem(self.AB_highlighted)
        self.viewer.addItem(self.BD_highlighted)
        self.viewer.addItem(self.CA_highlighted)
        self.viewer.addItem(self.CD_highlighted)

    def parseSewFile(self):
        pass

    def loadWorldModel(self):
        """
        * Understand LHD or RHD
        * Parse sew file -> Create World Model
        *
        :return:
        """
        screen_detected = re.findall(r'(\s*Screen\s*:\s*{\s*[a-zA-Z0-9 ,-_"()\n]+})', self.world_model_data)
        self.roi_screens_dict = dict()
        world_model_dict = dict()
        for each_screen in screen_detected:
            # each_screen = screen_detected[1]
            each_screen = re.sub(r'(\s*Screen\s*:\s*{\s*)', '', each_screen)
            each_screen = re.sub(r'}', '', each_screen)
            screen_definitions = each_screen.split("\n")
            self.roi_list = []
            # self.roi_dict = dict()
            for each_screen_definitions in screen_definitions:
                # print(each_screen_definitions)
                name = re.findall(r'(name\s*=\s*\"[a-zA-Z0-9 ,-_"()\n]+\")', each_screen_definitions)
                upperLeft = re.findall(r'(upperLeft\s*=\s*[a-zA-Z0-9 ,-_"()\n]+)', each_screen_definitions)
                xAxis = re.findall(r'(xAxis\s*=\s*[a-zA-Z0-9 ,-_"()\n]+)', each_screen_definitions)
                yAxis = re.findall(r'(yAxis\s*=\s*[a-zA-Z0-9 ,-_"()\n]+)', each_screen_definitions)
                size = re.findall(r'(size\s*=\s*[a-zA-Z0-9 ,-_"()\n]+)', each_screen_definitions)
                resolution = re.findall(r'(resolution\s*=\s*[a-zA-Z0-9 ,-_"()\n]+)', each_screen_definitions)

                if len(name) > 0:
                    name_info = re.sub(r'name\s*=\s*', '', name[0]).replace('\"', '').strip()
                if len(upperLeft) > 0:
                    upperLeft_info = list(map(float, re.sub('upperLeft\s*=\s*', '', upperLeft[0]).strip().split(",")))
                if len(xAxis) > 0:
                    xAxis_info = list(map(float, re.sub('xAxis\s*=\s*', '', xAxis[0]).strip().split(",")))
                if len(yAxis) > 0:
                    yAxis_info = list(map(float, re.sub('yAxis\s*=\s*', '', yAxis[0]).strip().split(",")))
                if len(size) > 0:
                    size_info = list(map(float, re.sub('size\s*=\s*', '', size[0]).strip().split(",")))
                if len(resolution) > 0:
                    resolution_info = list(
                        map(float, re.sub('resolution\s*=\s*', '', resolution[0]).strip().split(",")))

            # Because we know all the sew created were in this format.
            # if we use some custom sew then calculation of pt_B and pt_C will vary.
            pt_A = np.array(upperLeft_info)
            pt_B = pt_A + np.array(xAxis_info)
            pt_C = pt_A - np.array(yAxis_info)
            AB = np.linalg.norm(np.array(pt_A) - np.array(pt_B))
            xAxis_hat = np.array(xAxis_info) / np.linalg.norm(np.array(xAxis_info))
            pt_D = list(AB*xAxis_hat + pt_C)
            self.roi_list.append(np.array([pt_A,pt_B,pt_C,pt_D]))
            self.roi_screens_dict[name_info] = np.array([pt_A,pt_B,pt_C,pt_D])
            self.createROIPlane(pt_A,pt_B,pt_C,pt_D)

        points_detected = re.findall(r'(\s*CalibrationPoint3D\s*:\s*{\s*[a-zA-Z0-9 ,-_"()\n]+})', self.world_model_data)
        self.points_list = []
        for each_point in points_detected:
            # each_point = points_detected[0]
            each_point = re.sub(r'(\s*CalibrationPoint3D\s*:\s*{\s*)', '', each_point)
            each_point = re.sub(r'}', '', each_point)
            point_definitions = each_point.split("\n")

            for each_point_definitions in point_definitions:
                # print(each_point_definitions)
                pt_name = re.findall(r'(name\s*=\s*\"[a-zA-Z0-9 ,-_"()\n]+\")', each_point_definitions)
                center = re.findall(r'(center\s*=\s*[a-zA-Z0-9 ,-_"()\n]+)', each_point_definitions)

                if len(pt_name) > 0:
                    pt_name_info = re.sub(r'name\s*=\s*', '', pt_name[0]).replace('\"', '').strip()
                    # pt_name_info = 'POI_{0:03}'.format(int(pt_name_info.replace('POI_', '')))
                if len(center) > 0:
                    center_info = list(map(float, re.sub('center\s*=\s*', '', center[0]).strip().split(",")))
                # break
            print("what is this center info",center_info[0])
            self.points_list.append(np.array([center_info[0],center_info[1],center_info[2]]))
            print("what is the this",self.points_list)
            # self.showPOI()
        # pass

    def loadWorldModel_mbw(self):
        screen_detected = self.mbw_dict['ROI']
        self.roi_screens_dict = dict()
        world_model_dict = dict()
        for each_screen in screen_detected:
            self.roi_list = []
            self.roi_dict = dict()
            name_info = each_screen['name']
            upperLeft_info = each_screen['upperLeft']
            xAxis_info = each_screen['xAxis']
            yAxis_info = each_screen['yAxis']
            size_info = each_screen['size']
            resolution_info = each_screen['resolution']
            # Because we know all the sew created were in this format.
            # if we use some custom sew then calculation of pt_B and pt_C will vary.
            pt_A = np.array(upperLeft_info)
            pt_B = pt_A + np.array(xAxis_info)
            pt_C = pt_A - np.array(yAxis_info)
            AB = np.linalg.norm(np.array(pt_A) - np.array(pt_B))
            xAxis_hat = np.array(xAxis_info) / np.linalg.norm(np.array(xAxis_info))
            pt_D = list(AB * xAxis_hat + pt_C)
            self.roi_list.append(np.array([pt_A, pt_B, pt_C, pt_D]))
            self.roi_screens_dict[name_info] = np.array([pt_A, pt_B, pt_C, pt_D])
            self.createROIPlane(pt_A, pt_B, pt_C, pt_D)

        points_detected = self.mbw_dict['POI']

        self.points_list = []
        for each_point in points_detected:
            center_info = each_point['center']
            self.points_list.append(np.array([center_info[0], center_info[1], center_info[2]]))



    def showPOI(self):
        self.poi_labels_plot = GLScatterPlotItem(pos=np.array(self.points_list), size=12, color=[0, 0, 1, 1])
        self.viewer.addItem(self.poi_labels_plot)

    def hidePOI(self):
        self.viewer.removeItem(self.poi_labels_plot)

    def showEyeGazeIntersection(self):
        self.eyegaze_intersection_plot = GLScatterPlotItem( size=6, color=[0, 1, 0, 1])
        self.viewer.addItem(self.eyegaze_intersection_plot)

    def hideEyeGazeIntersection(self):
        self.viewer.removeItem(self.eyegaze_intersection_plot)

    def showHOZIntersection(self):
        self.ho_z_intersection_plot_points = GLScatterPlotItem(size=6, color=[1, 0, 0, 1])
        self.ho_z_intersection_plot = GLLinePlotItem(width=2, color=[1, 0, 0, 1], antialias=False)
        self.ho_z_intersection_plot.setGLOptions('translucent')
        self.viewer.addItem(self.ho_z_intersection_plot)
        self.viewer.addItem(self.ho_z_intersection_plot_points)

    def hideHOZIntersection(self):
        self.viewer.removeItem(self.ho_z_intersection_plot)
        self.viewer.removeItem(self.ho_z_intersection_plot_points)

    def showEyeGazeVector(self):
        self.eyegaze_vector_plot = GLLinePlotItem(color=[0, 1, 0, 1], width=2, antialias=False)
        self.eyegaze_vector_plot.setGLOptions('translucent')
        self.viewer.addItem(self.eyegaze_vector_plot)

    def highlightEyeGazeROI(self, roi):
        if type(roi) != float:
            pt_A, pt_B, pt_C, pt_D = self.roi_screens_dict[roi.decode()]
            # print(pt_A,pt_B)
            self.AB_highlighted.setData(pos=np.array([pt_A, pt_B]), color=[0, 1.0, 0, 1], width=4, antialias=False)
            self.BD_highlighted.setData(pos=np.array([pt_B, pt_D]), color=[0, 1.0, 0, 1], width=4, antialias=False)
            self.CA_highlighted.setData(pos=np.array([pt_C, pt_A]), color=[0, 1.0, 0, 1], width=4, antialias=False)
            self.CD_highlighted.setData(pos=np.array([pt_C, pt_D]), color=[0, 1.0, 0, 1], width=4, antialias=False)



        # print(A)
        # print(roi[2:-1])
        pass

    def hideEyeGazeVector(self):
        self.viewer.removeItem(self.eyegaze_vector_plot)

    def showROI(self):
        for each_roi in self.roi_list:
            self.createROIPlane(each_roi[0], each_roi[1], each_roi[2], each_roi[3])

    def updateSTL(self):
        self.mesh = GLMeshItem(meshdata=self.meshdata, smooth=False, drawFaces=True, shader='shaded', drawEdges=True,
                               edgeColor=(1, 1, 1, 1))
        # Head Orientation
        self.mesh.rotate(0, x=1, y=0, z=0) # Pitch
        self.mesh.rotate(0, x=0, y=1, z=0) # Yaw
        self.mesh.rotate(30, x=0, y=0, z=1) # Roll
        # Head Position
        self.mesh.translate(0, 10, 0)
        self.viewer.addItem(self.mesh)
        print('updated')

    def define_groupbox_labels(self):
        self.groupbox_labels_stats = QGroupBox('Labels')
        self.groupbox_labels_stats.setCheckable(False)
        self.groupbox_labels_stats.setMaximumHeight(210)
        self.groupbox_labels_stats_layout = QGridLayout()
        self.groupbox_labels_stats.setLayout(self.groupbox_labels_stats_layout)

        # Eye Gaze Characteristics

        self.checkbox_poi_labels = QCheckBox("POI")
        self.checkbox_poi_labels.setChecked(False)
        self.checkbox_poi_labels.toggled.connect(self.checkbox_poi_labels_clicked)

        self.checkbox_poi_combobox = QComboBox()
        self.checkbox_poi_combobox.setMinimumWidth(80)
        # self.checkbox_poi_combobox.setModel(self.points_list)
        self.checkbox_poi_combobox.setEnabled(False)
        self.checkbox_poi_combobox.currentIndexChanged.connect(self.show_selected_poi)

        self.checkbox_hohp_labels = QCheckBox("HO/HP")
        self.checkbox_hohp_labels.setChecked(False)
        self.checkbox_hohp_labels.toggled.connect(self.checkbox_hohp_labels_clicked)

        self.checkbox_eyegaze_labels = QCheckBox("Eye Gaze Intersections")
        self.checkbox_eyegaze_labels.toggled.connect(self.checkbox_eyegaze_labels_clicked)
        self.checkbox_left_eyegaze_labels = QCheckBox("Left")
        self.checkbox_left_eyegaze_labels.setEnabled(False)
        self.checkbox_left_eyegaze_labels.toggled.connect(self.checkbox_left_eyegaze_labels_clicked)
        self.checkbox_right_eyegaze_labels = QCheckBox("Right")
        self.checkbox_right_eyegaze_labels.setEnabled(False)
        self.checkbox_right_eyegaze_labels.toggled.connect(self.checkbox_right_eyegaze_labels_clicked)

        self.checkbox_eyegazevector_labels = QCheckBox("Eye Gaze Vectors")
        self.checkbox_eyegazevector_labels.toggled.connect(self.checkbox_eyegazevector_labels_clicked)
        self.checkbox_left_eyegazevector_labels = QCheckBox("Left")
        self.checkbox_left_eyegazevector_labels.setEnabled(False)
        self.checkbox_left_eyegazevector_labels.toggled.connect(self.checkbox_left_eyegazevector_labels_clicked)
        self.checkbox_right_eyegazevector_labels = QCheckBox("Right")
        self.checkbox_right_eyegazevector_labels.setEnabled(False)
        self.checkbox_right_eyegazevector_labels.toggled.connect(self.checkbox_right_eyegazevector_labels_clicked)

        self.checkbox_ho_z_intercept_labels = QCheckBox("HO Z-intercept (Derieved Data)")
        self.checkbox_ho_z_intercept_labels.toggled.connect(self.checkbox_ho_z_intercept_labels_clicked)

        self.checkbox_angular_accuracy_labels = QCheckBox("Angular Accuracy (Derieved Data)")
        self.checkbox_angular_accuracy_labels.toggled.connect(self.checkbox_angular_accuracy_labels_clicked)

        self.groupbox_labels_stats_layout.addWidget(self.checkbox_poi_labels, 0, 0)
        self.groupbox_labels_stats_layout.addWidget(self.checkbox_poi_combobox,0,1)
        self.groupbox_labels_stats_layout.addWidget(self.checkbox_eyegaze_labels, 1, 0)
        self.groupbox_labels_stats_layout.addWidget(self.checkbox_left_eyegaze_labels, 1, 1)
        self.groupbox_labels_stats_layout.addWidget(self.checkbox_right_eyegaze_labels, 1, 2)
        self.groupbox_labels_stats_layout.addWidget(self.checkbox_eyegazevector_labels, 2, 0)
        self.groupbox_labels_stats_layout.addWidget(self.checkbox_left_eyegazevector_labels, 2, 1)
        self.groupbox_labels_stats_layout.addWidget(self.checkbox_right_eyegazevector_labels, 2, 2)
        self.groupbox_labels_stats_layout.addWidget(self.checkbox_hohp_labels, 3, 0)
        self.groupbox_labels_stats_layout.addWidget(self.checkbox_ho_z_intercept_labels, 4, 0)
        self.groupbox_labels_stats_layout.addWidget(self.checkbox_angular_accuracy_labels, 5, 0)
        # self.groupbox_labels_stats_layout.addWidget(QHline(), 6, 0)
        # self.groupbox_labels_stats_layout.addWidget(self.checkbox_loadtagdata, 7, 0)

        return self.groupbox_labels_stats


    def show_selected_poi(self, index):
        poi_selected = self.checkbox_poi_combobox.currentText()
        print("the current text is",poi_selected)
        print("current index is",index)
        point_list = []
        # for each_point in points_detected:
        #     center_info = each_point['center']
        #     self.points_list.append(np.array([center_info[0], center_info[1], center_info[2]]))
        poi_point = self.get_poi_info_data(poi_selected)
        print("what is the poi point",poi_point[0])
        point_list.append(np.array([poi_point[0],poi_point[1],poi_point[2]]))
        # poi_point = [np.array(poi_point).reshape(3, 1)]
        # poi_point = poi_point.astype(float)
        if index > 0:
            self.hidePOI()
            self.poi_labels_plot = GLScatterPlotItem(pos=np.array(poi_point), size=12, color=[0, 0, 1, 1])
            self.viewer.addItem(self.poi_labels_plot)
        # poi_point_mpic = self.transformation.SmartEye_to_MPICCameraOpenCV_Point3D(poi_point)




    def checkbox_poi_labels_clicked(self):
        if self.checkbox_poi_labels.isChecked():
            self.checkbox_poi_combobox.setEnabled(True)
            points_detected = self.mbw_dict['POI']
            for each_points in points_detected:
                self.checkbox_poi_combobox.addItem(each_points['name'])
            # self.checkbox_poi_combobox.setModel(self.combobox_model)
            print("POI Label Checked")
            self.showPOI()
        else:
            print("POI Label unchecked")
            self.hidePOI()

    def checkbox_hohp_labels_clicked(self):
        if self.checkbox_hohp_labels.isChecked():
            self.flag_hohp = True
            self.showSTL()
            print("HO/HP Label Checked")
        else:
            self.flag_hohp = False
            self.hideSTL()
            print("HO/HP Label unchecked")

    def checkbox_eyegaze_labels_clicked(self):
        if self.checkbox_eyegaze_labels.isChecked():
            self.flag_eyegaze_intersections = True
            self.showEyeGazeIntersection()
            print("EG Checked")
        else:
            self.flag_eyegaze_intersections = False
            self.hideEyeGazeIntersection()
            print("EG Unchecked")

    def checkbox_left_eyegaze_labels_clicked(self):
        if self.checkbox_left_eyegaze_labels.isChecked():
            self.flag_left_eyegaze_intersections = True
            print("Left EG Checked")
        else:
            self.flag_left_eyegaze_intersections = False
            print("Left EG Unchecked")

    def checkbox_right_eyegaze_labels_clicked(self):
        if self.checkbox_right_eyegaze_labels.isChecked():
            self.flag_right_eyegaze_intersections = True
            print("Right EG Checked")
        else:
            self.flag_right_eyegaze_intersections = False
            print("Right EG Unchecked")

    def checkbox_eyegazevector_labels_clicked(self):
        if self.checkbox_eyegazevector_labels.isChecked():
            self.flag_eyegaze_vector = True
            self.showEyeGazeVector()
            print("EG Vector Checked")
        else:
            self.flag_eyegaze_vector = False
            self.hideEyeGazeVector()
            print("EG Vector Unchecked")

    def checkbox_left_eyegazevector_labels_clicked(self):
        if self.checkbox_left_eyegazevector_labels.isChecked():
            self.flag_left_eyegaze_vector = True
            print("Left EG Vector Checked")
        else:
            self.flag_left_eyegaze_vector = False
            print("Left EG Vector Unchecked")

    def checkbox_right_eyegazevector_labels_clicked(self):
        if self.checkbox_right_eyegazevector_labels.isChecked():
            self.flag_right_eyegaze_vector = True
            print("Right EG Vector Checked")
        else:
            self.flag_right_eyegaze_vector = False
            print("Right EG Vector Unchecked")

    def checkbox_ho_z_intercept_labels_clicked(self):
        if self.checkbox_ho_z_intercept_labels.isChecked():
            self.flag_ho_z_intersections = True
            self.showHOZIntersection()
            print("HO Z-intercept Checked")
        else:
            self.flag_ho_z_intersections = False
            self.hideHOZIntersection()
            print("HO Z-intercept Checked")

    def checkbox_angular_accuracy_labels_clicked(self):
        if self.checkbox_angular_accuracy_labels.isChecked():
            self.flag_angular_accuracy = True
            print("Angular Accuracy Checked")
        else:
            self.flag_angular_accuracy = False
            print("Angular Accuracy Checked")

    def __Chessboard_EulerAngles_to_RotationMatrix(self, alpha, beta, gamma):
        """
        Refer GT concept documentation for details

        :param alpha: Rotation w.r.t. Chessboard Y axis
        :param beta:  Rotation w.r.t. Chessboard X axis
        :param gamma: Rotation w.r.t. Chessboard Z axis
        :return:
        """
        alpha = alpha / (180/np.pi)
        beta = beta / (180/np.pi)
        gamma = gamma / (180/np.pi)

        sin_alpha = np.sin(alpha)
        cos_alpha = np.cos(alpha)

        sin_beta = np.sin(beta)
        cos_beta = np.cos(beta)

        sin_gamma = np.sin(gamma)
        cos_gamma = np.cos(gamma)

        # Elementary rotation matrix for alpha
        R_alpha = np.array([[cos_alpha, 0, sin_alpha],
                            [0, 1, 0],
                            [-sin_alpha, 0, cos_alpha]])

        # Elementary rotation matrix for beta
        R_beta = np.array([[1, 0, 0],
                           [0, cos_beta, -sin_beta],
                           [0, sin_beta, cos_beta]])

        R_gamma = np.array([[cos_gamma, -sin_gamma, 0],
                            [sin_gamma, cos_gamma, 0],
                            [0, 0, 1]])

        # Elementary rotation matrix for gamma
        R = np.matmul(R_alpha, np.matmul(R_beta, R_gamma))

        return R.reshape(3,3)

    @Slot()
    def update_hohp(self):
        if self.flag_hohp == True:
            # print("Here")
            if self.flag_data_input == 0:

                R = self.__Chessboard_EulerAngles_to_RotationMatrix(float(self.current_frame_data['sSmartEyeGT.HeadHeading']) * 57.3,
                                                                                  float(self.current_frame_data['sSmartEyeGT.HeadPitch'])*57.3,
                                                                                  float(self.current_frame_data['sSmartEyeGT.HeadRoll'])*57.3)
                # vertexes = np.dot(R, self.vertexes.T).T
                vertexes = np.dot(R, self.vertexes.T).T + np.array(
                    [float(self.current_frame_data['sSmartEyeGT.HeadPosition.x']),
                     float(-self.current_frame_data['sSmartEyeGT.HeadPosition.z']),
                     float(self.current_frame_data['sSmartEyeGT.HeadPosition.y'])])
                self.mesh.setMeshData(vertexes=vertexes, faces=self.face)
                QCoreApplication.processEvents()
            #elif ot = true, write the code for it
            #average of 4 eyecorner will give me head center
            elif self.flag_data_input == 1:
                # print("enters this place")
                R = self.__Chessboard_EulerAngles_to_RotationMatrix(float(self.current_frame_data['sOptiTrack.HeadHeading']) * 57.3,
                                                                                                  float(self.current_frame_data['sOptiTrack.HeadPitch'])*57.3,
                                                                                                  float(self.current_frame_data['sOptiTrack.HeadRoll'])*57.3)

                vertexes = np.dot(R, self.vertexes.T).T + np.array([float(self.current_frame_data['sOptiTrack.HeadPosition.x']) / 1000,
                                                                    -float(self.current_frame_data['sOptiTrack.HeadPosition.z']) / 1000,
                                                                    float(self.current_frame_data['sOptiTrack.HeadPosition.y']) / 1000])

                self.mesh.setMeshData(vertexes=vertexes, faces=self.face)
                QCoreApplication.processEvents()
                # print("exits gracefully")


    @Slot()
    def update_eyegaze_intersections(self):
        if self.flag_eyegaze_intersections == True:
            # print("Here")
            self.current_eyegaze_intersection = np.array([self.current_frame_data['sSmartEyeGT.AllWorldIntersections.worldPoint.x'],
                                                          self.current_frame_data['sSmartEyeGT.AllWorldIntersections.worldPoint.y'],
                                                          self.current_frame_data['sSmartEyeGT.AllWorldIntersections.worldPoint.z']])

            self.eyegaze_intersection_plot.setData(pos=self.current_eyegaze_intersection)

    @Slot()
    def update_ho_z_intersections(self):
        if self.flag_ho_z_intersections == True:
            if self.flag_data_input == 0:
                #if smart eye = true, leave it as it is
                self.current_ho_z_intersection = np.array(
                    [self.current_frame_data['sSmartEyeGT.Single_Intersection_HO_3D.x'],
                     self.current_frame_data['sSmartEyeGT.Single_Intersection_HO_3D.y'],
                     self.current_frame_data['sSmartEyeGT.Single_Intersection_HO_3D.z']])

                self.ho_z_intersection_plot.setData(pos=self.current_ho_z_intersection)
            elif self.flag_data_input == 1:
                # pass
                self.current_ho_z_intersection = np.array(
                    [self.current_frame_data['sOptiTrack.Single_Intersection_HO_3D.x'],
                     self.current_frame_data['sOptiTrack.Single_Intersection_HO_3D.y'],
                     self.current_frame_data['sOptiTrack.Single_Intersection_HO_3D.z']])
                self.current_headcenter_3D_intersection = np.array([
                    self.current_frame_data['sOptiTrack.LeftEyeInnerCorner3D.x'],
                    self.current_frame_data['sOptiTrack.LeftEyeInnerCorner3D.y'],
                    self.current_frame_data['sOptiTrack.LeftEyeInnerCorner3D.z']
                ])

                self.ho_z_intersection_plot.setData(pos=[self.current_ho_z_intersection,self.current_headcenter_3D_intersection])
                self.ho_z_intersection_plot_points.setData(pos=self.current_ho_z_intersection)



    @Slot()
    def update_eyegaze_vector(self):
        if self.flag_eyegaze_vector == True:
            self.current_eyegaze_intersection = np.array(
                [self.current_frame_data['sSmartEyeGT.AllWorldIntersections.worldPoint.x'],
                 self.current_frame_data['sSmartEyeGT.AllWorldIntersections.worldPoint.y'],
                 self.current_frame_data['sSmartEyeGT.AllWorldIntersections.worldPoint.z']])
            self.current_eye_origin = np.array(
                [self.current_frame_data['sSmartEyeGT.GazeOrigin.x'],
                 self.current_frame_data['sSmartEyeGT.GazeOrigin.y'],
                 self.current_frame_data['sSmartEyeGT.GazeOrigin.z']
                ]
            )
            self.eyegaze_vector_plot.setData(pos=[self.current_eye_origin,self.current_eyegaze_intersection])

    @Slot()
    def update_angular_accuracy_plot(self,frame_number,angular_accuracy=0):
        if self.flag_data_input == 0:
            pass

    @Slot()
    def update_quality_plot(self,frame_number,eg_quality,ho_quality,hp_quality,ot_quality):
        if self.flag_data_input == 0:
            print()
        else:
            print(frame_number,ot_quality)

    @Slot()
    def update_lineedit_value_stats_EG(self,Yaw,Pitch):
        self.lineedit_value_stats_EG.setText(f'({Yaw}, {Pitch})')

    @Slot()
    def update_lineedit_value_stats_EGI(self,X,Y,Z):
        self.lineedit_value_stats_EGI.setText(f'({X}, {Y}, {Z})')

    @Slot()
    def update_lineedit_value_stats_HP(self, X, Y, Z):
        self.lineedit_value_stats_HP.setText(f'({X}, {Y}, {Z})')

    @Slot()
    def update_lineedit_value_stats_HO(self,Yaw, Pitch, Roll):
        self.lineedit_value_stats_HO.setText(f'({Yaw}, {Pitch}, {Roll})')

    @Slot()
    def update_lineedit_value_stats_HOI(self,X, Y, Z):
        self.lineedit_value_stats_HOI.setText(f'({X}, {Y}, {Z})')

    @Slot()
    def update_3D_view(self):
        self.update_hohp()
        self.update_eyegaze_intersections()
        self.update_ho_z_intersections()

    @Slot()
    def update_line_edit_tag_name(self,tag_name):
        self.lineedit_tag_name.setText(tag_name)

    @Slot()
    def update_line_edit_info_frame_number(self, frame_number):
        self.lineedit_info_frame_number.setText(frame_number)

    def define_groupbox_info_stats(self):
        self.groupbox_info_stats = QGroupBox('Info')
        self.groupbox_info_stats.setEnabled(False)
        self.groupbox_info_stats.setMaximumHeight(100)
        self.groupbox_info_stats.setCheckable(False)
        self.groupbox_info_stats_layout = QGridLayout()
        self.groupbox_info_stats.setLayout(self.groupbox_info_stats_layout)


        self.label_info_tag_name = QLabel("Tag name")
        self.lineedit_tag_name = QLineEdit("Tag name")
        self.lineedit_tag_name.setReadOnly(True)

        self.label_info_frame_number = QLabel("Frame Number")
        self.lineedit_info_frame_number = QLineEdit("Current Frame")
        self.lineedit_info_frame_number.setReadOnly(True)
        # self.tag_name.setFixedWidth(120)

        # self.groupbox_info_stats_layout.addWidget(self.checkbox_istag, 0, 0)
        self.groupbox_info_stats_layout.addWidget(self.label_info_tag_name, 0, 0)
        self.groupbox_info_stats_layout.addWidget(self.lineedit_tag_name, 0, 1)
        self.groupbox_info_stats_layout.addWidget(self.label_info_frame_number, 1, 0)
        self.groupbox_info_stats_layout.addWidget(self.lineedit_info_frame_number, 1, 1)
        # self.groupbox_info_stats_layout.addWidget(self.checkbox_loadtagdata, 2, 1)
        return self.groupbox_info_stats

    def define_groupbox_quality_stats(self):
        self.groupbox_quality_stats = QGroupBox('Quality Graph Controls')
        self.groupbox_quality_stats.setMaximumHeight(50)
        self.groupbox_quality_stats.setCheckable(False)
        self.groupbox_quality_layout = QGridLayout()
        self.groupbox_quality_stats.setLayout(self.groupbox_quality_layout)

        self.checkbox_quality_eg = QCheckBox("Eye Gaze")
        self.checkbox_quality_eg.toggled.connect(self.checkbox_quality_eg_clicked)
        self.checkbox_quality_eg.setChecked(False)
        self.checkbox_quality_ho = QCheckBox("Head Orientation")
        self.checkbox_quality_ho.toggled.connect(self.checkbox_quality_ho_clicked)
        self.checkbox_quality_hp = QCheckBox("Head Position")
        self.checkbox_quality_hp.toggled.connect(self.checkbox_quality_hp_clicked)

        self.groupbox_quality_layout.addWidget(self.checkbox_quality_eg, 0, 0)
        self.groupbox_quality_layout.addWidget(self.checkbox_quality_ho, 0, 1)
        self.groupbox_quality_layout.addWidget(self.checkbox_quality_hp, 0, 2)
        return self.groupbox_quality_stats

    def checkbox_quality_eg_clicked(self):
        if self.checkbox_quality_eg.isChecked():
            self.flag_quality_eg = True
            print("Eye Gaze Quality Checked")
        else:
            self.flag_quality_eg = False
            print("Eye Gaze Quality Unchecked")

    def checkbox_quality_ho_clicked(self):
        if self.checkbox_quality_ho.isChecked():
            self.flag_quality_ho = True
            print("HO Quality Checked")
        else:
            self.flag_quality_ho = False
            print("HO Quality Unchecked")

    def checkbox_quality_hp_clicked(self):
        if self.checkbox_quality_hp.isChecked():
            self.flag_quality_hp = True
            print("HO Quality Checked")
        else:
            self.flag_quality_hp = False
            print("HO Quality Unchecked")

    def checkbox_loadtagdata_clicked(self):
        if self.checkbox_loadtagdata.isChecked():
            self.flag_loadtagdata = True
            print("Tag Data Load Checked")
        else:
            self.flag_loadtagdata = False
            print("Tag Data Load Unchecked")


    def define_groupbox_data_input_stats(self):
        self.groupbox_data_input_stats = QGroupBox('Data Input')
        self.groupbox_data_input_stats.setMaximumHeight(90)
        self.groupbox_data_input_stats.setCheckable(False)
        self.groupbox_data_input_layout = QGridLayout()
        self.groupbox_data_input_stats.setLayout(self.groupbox_data_input_layout)

        self.radiobutton_data_input = QRadioButton("SME")
        self.radiobutton_data_input.setChecked(True)
        self.radiobutton_data_input.data_input = 0
        self.radiobutton_data_input.toggled.connect(self.radiobutton_data_input_toggled)
        self.groupbox_data_input_layout.addWidget(self.radiobutton_data_input, 0, 0)

        self.radiobutton_data_input = QRadioButton("OT")
        self.radiobutton_data_input.data_input = 1
        self.radiobutton_data_input.toggled.connect(self.radiobutton_data_input_toggled)
        self.groupbox_data_input_layout.addWidget(self.radiobutton_data_input, 0, 1)

        self.checkbox_loadtagdata = QCheckBox("Load Only Tag Data")
        self.checkbox_loadtagdata.toggled.connect(self.checkbox_loadtagdata_clicked)

        self.groupbox_data_input_layout.addWidget(self.checkbox_loadtagdata, 1, 0)
        return self.groupbox_data_input_stats

    def radiobutton_data_input_toggled(self):
        radioButton = self.sender()
        if radioButton.isChecked() and radioButton.data_input == 0:
            self.flag_data_input = self.flag_data_input_mapping['SME']
            self.groupbox_quality_stats.setEnabled(True)
            self.checkbox_eyegaze_labels.setDisabled(False)
            self.checkbox_eyegazevector_labels.setDisabled(False)
            self.checkbox_angular_accuracy_labels.setDisabled(False)
            print("Data input selection is :", radioButton.data_input)
        elif radioButton.isChecked() and radioButton.data_input == 1:
            self.flag_data_input = self.flag_data_input_mapping['OT']
            # move it inside a UIfunction block to disable when OT is clicked
            #disable eye gaze intersection and eye gaze vector, angular accuracy
            #disable checkboxes (checkboxes and flags)
            self.checkbox_quality_eg.setChecked(False)
            self.checkbox_quality_ho.setChecked(False)
            self.checkbox_quality_hp.setChecked(False)
            self.checkbox_eyegaze_labels.setChecked(False)
            self.checkbox_eyegazevector_labels.setChecked(False)
            self.checkbox_angular_accuracy_labels.setChecked(False)
            self.checkbox_eyegaze_labels.setDisabled(True)
            self.checkbox_eyegazevector_labels.setDisabled(True)
            self.checkbox_angular_accuracy_labels.setDisabled(True)

            self.flag_quality_eg, self.flag_quality_hp, self.flag_quality_hp  = False, False, False

            self.groupbox_quality_stats.setEnabled(False)
            print("Data input selection is :", radioButton.data_input)
        # print(self.radiobutton_data_input.data_input)

    def define_groupbox_values_stats(self):
        self.groupbox_values_stats = QGroupBox('Values')
        self.groupbox_values_stats.setCheckable(False)
        self.groupbox_values_stats.setEnabled(False)
        self.groupbox_values_layout = QGridLayout()
        self.groupbox_values_stats.setLayout(self.groupbox_values_layout)

        self.label_value_stats_HP = QLabel("HP Values (X, Y, Z)")
        self.lineedit_value_stats_HP = QLineEdit("(X , Y, Z)")
        self.lineedit_value_stats_HP.setReadOnly(True)
        self.groupbox_values_layout.addWidget(self.label_value_stats_HP, 0, 0)
        self.groupbox_values_layout.addWidget(self.lineedit_value_stats_HP, 0, 1)

        self.label_value_stats_HO = QLabel("HO Values (Yaw,Pitch,Roll)")
        self.lineedit_value_stats_HO = QLineEdit("(Y , P, R)")
        self.lineedit_value_stats_HO.setReadOnly(True)
        self.groupbox_values_layout.addWidget(self.label_value_stats_HO, 1, 0)
        self.groupbox_values_layout.addWidget(self.lineedit_value_stats_HO, 1, 1)

        self.label_value_stats_EG = QLabel("EG Values (Yaw,Pitch)")
        self.lineedit_value_stats_EG = QLineEdit("(Y , P)")
        self.lineedit_value_stats_EG.setReadOnly(True)
        self.groupbox_values_layout.addWidget(self.label_value_stats_EG, 2, 0)
        self.groupbox_values_layout.addWidget(self.lineedit_value_stats_EG, 2, 1)

        self.label_value_stats_EGI = QLabel("Eye Gaze Intersections")
        self.lineedit_value_stats_EGI = QLineEdit("(X , Y, Z)")
        self.lineedit_value_stats_EGI.setReadOnly(True)
        self.groupbox_values_layout.addWidget(self.label_value_stats_EGI, 3, 0)
        self.groupbox_values_layout.addWidget(self.lineedit_value_stats_EGI, 3, 1)

        self.label_value_stats_HOI = QLabel("HO Z-Intersections")
        self.lineedit_value_stats_HOI = QLineEdit("(X , Y, Z)")
        self.lineedit_value_stats_HOI.setReadOnly(True)
        self.groupbox_values_layout.addWidget(self.label_value_stats_HOI, 4, 0)
        self.groupbox_values_layout.addWidget(self.lineedit_value_stats_HOI, 4, 1)

        return self.groupbox_values_stats

# app = QApplication(sys.argv)
# window = CreateGraphWidget()
# window.showMaximized()
#
# app.exec()