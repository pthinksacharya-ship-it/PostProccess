import os
import json
import traceback
import logging
import numpy as np
import configparser
import pandas as pd
import xml.etree.ElementTree as ET

from Tools.BIST_A.modules.MPIC_Data_Transformations_V7_0 import *

class Utils:
    def __init__(self):
        pass

    def split_into_approx_equal_parts(self, list_to_split, no_of_splits):
        k, m = divmod(len(list_to_split), no_of_splits)
        return list(list_to_split[i * k + min(i, m):(i + 1) * k + min(i + 1, m)] for i in range(no_of_splits))

    def check_if_valid_video_directory(self, video_path):
        if not os.path.exists(video_path):
            return False
        bin_file_dir = os.path.join(video_path, "Binary")
        files_dir = os.path.join(video_path, "Files")
        if (not os.path.exists(bin_file_dir)) or (not os.path.exists(files_dir)):
            return False
        return True

    def filter_only_tagged_bins(self, all_recordings, recording_stats_bins, video_path):
        tagged_bins_file_names = []
        for idx, row in recording_stats_bins.iterrows():
            for num in range(row['Starting_MPIC_Bin_Number'], row['Ending_MPIC_Bin_Number']+1):
                if os.path.join(video_path, "Binary", "{}.bin".format(num)) in all_recordings:
                    tagged_bins_file_names.append(os.path.join(video_path, "Binary", "{}.bin".format(num)))
        return tagged_bins_file_names

class RecordingData:
    def __init__(self, recording_path, logger):
        self.recording_path = recording_path
        self.recording_name = os.path.basename(self.recording_path)
        self.log_path = os.path.join(self.recording_path, 'Files')
        self.settings_config = configparser.ConfigParser()
        self.logger = logger
        self.transformation = Transformations(self.logger)
        self.eg_lab_recording = False
        self.gt_start_recording = False

    def __read_xml(self, pivot_element, output):
        output[pivot_element.tag] = pivot_element.attrib
        for child in pivot_element:
            self.__read_xml(child, output[pivot_element.tag])
        return output

    def __tag_generation(self, row):
        r = []
        for i in range(row[0], row[1] + 1):
            r.append(i)
        temp_df = pd.DataFrame(columns=['frameNumber', 'ROI_Name', 'POI_Name', 'Duration', 'Start_Time', 'Stop_Time'])
        temp_df['frameNumber'] = r
        temp_df['ROI_Name'] = row[2]
        temp_df['POI_Name'] = row[3]
        temp_df['Duration'] = row[4]
        temp_df['Start_Time'] = row[5]
        temp_df['Stop_Time'] = row[6]
        return temp_df

    def __reformat_annotation_info(self,file_Annotations3D_Opti_Cam0):

        for annotation_tag in file_Annotations3D_Opti_Cam0.keys():
            # print(annotation_tag)
            # print(file_Annotations3D_Opti_Cam0[annotation_tag]['MeasuredPoint']['x'])
            annotation_pt = np.array([file_Annotations3D_Opti_Cam0[annotation_tag]['MeasuredPoint']['x'],
                                              file_Annotations3D_Opti_Cam0[annotation_tag]['MeasuredPoint']['y'],
                                              file_Annotations3D_Opti_Cam0[annotation_tag]['MeasuredPoint']['z']])
            # print(annotation_pt)
            annotation_quaternion = np.array([file_Annotations3D_Opti_Cam0[annotation_tag]['RBOrientation']['qx'],
                                              file_Annotations3D_Opti_Cam0[annotation_tag]['RBOrientation']['qy'],
                                              file_Annotations3D_Opti_Cam0[annotation_tag]['RBOrientation']['qz'],
                                              file_Annotations3D_Opti_Cam0[annotation_tag]['RBOrientation']['qw']])

            annotation_hpt = np.array([file_Annotations3D_Opti_Cam0[annotation_tag]['RBCenter']['x'],
                                      file_Annotations3D_Opti_Cam0[annotation_tag]['RBCenter']['y'],
                                      file_Annotations3D_Opti_Cam0[annotation_tag]['RBCenter']['z']])

            # print(annotation_pt, annotation_quaternion, annotation_hpt)

            yaw_ref, pitch_ref, roll_ref =self.transformation.OptiTrack_Quaternion_to_Euler(annotation_quaternion)
            R_Ho_Opti_ref = self.transformation.OptiTrack_EulerAngles_to_RotationMatrix(yaw_ref, pitch_ref, roll_ref).reshape(3,3)
            neutral_vec = np.matmul(R_Ho_Opti_ref.T, annotation_pt.reshape(3,1) - annotation_hpt.reshape(3,1))
            file_Annotations3D_Opti_Cam0[annotation_tag]['neutral_vec'] = neutral_vec


        return file_Annotations3D_Opti_Cam0

    def get_recording_stats(self):
        self.logger.log(f"Getting recording stats for {self.recording_name}", logging.INFO)
        stats={}
        stats['recording_path'] = self.recording_path
        stats['recording_id'] = self.recording_name
        self.logger.log(f'recording_path : {self.recording_path}')
        self.logger.log(f'recording_id : {self.recording_name}')

        # Read Validation XML
        try:
            if os.path.exists(os.path.join(self.log_path, 'RecordingSessions_Info.xml')):
                self.logger.log(f"RecordingSessions_Info.xml exists. It means the recording has pause-resume segments. Reading it's contents.", logging.INFO)
                XMLfile = ET.parse(open(os.path.join(self.log_path, 'RecordingSessions_Info.xml'), 'r'))
                xml_root = XMLfile.getroot()
                recorded_segments = []
                for recorded_segment in xml_root.findall("SessionInfo"):
                    each_segment_data = {}
                    for duration in recorded_segment.findall("ConfigElement"):
                        each_segment_data[duration.attrib['Name']] = duration.attrib['Value']
                    recorded_segments.append(each_segment_data)
                stats['recorded_frames_info'] = {'segments': recorded_segments}
                stats['recorded_frames_info']['play_pause_enabled'] = True
                self.logger.log(f"RecordingSessions_Info.xml read successfully and recorded_frames_info populated.", logging.INFO)
                self.logger.log(f"play_pause_enabled flag set to True.", logging.DEBUG)
            else:
                stats['recorded_frames_info'] = {'play_pause_enabled': False,
                                                 'segments': []}
                print(
                    'RecordedFrames.xml not found in {}. Assuming the recording does not have pause-resume feature enabled'.format(
                        str(self.log_path)))
                self.logger.log(f"RecordedFrames.xml not found. Assuming the recording does not have pause-resume feature enabled", logging.INFO)
                self.logger.log(f"play_pause_enabled flag set to False.", logging.DEBUG)
            if os.path.exists(os.path.join(self.log_path, 'Validation.xml')):
                self.logger.log(f"Validation.xml file found in path {self.log_path}.", logging.INFO)
                XMLfile = ET.parse(open(os.path.join(self.log_path, 'Validation.xml'), 'r'))
                xml_root = XMLfile.getroot()
                stats['system_validation_info'] = self.__read_xml(xml_root, {})
                self.logger.log(f"Validation.xml read successfully and Populated system_validation_info in stats.",
                                logging.INFO)
            else:
                self.logger.log('Validation.xml not found in {}'.format(str(self.log_path)))
        except Exception as err:
            self.logger.log("Error occurred while reading Validation.xml or RecordingSessions_Info.xml.", logging.ERROR)
            self.logger.log(f"Error log : {traceback.format_exc()}.", logging.ERROR)

        # Read TsSDK Settings file
        try:
            if os.path.exists(os.path.join(self.log_path, 'TsSDK_Settings.json')):
                self.logger.log(f"TsSDK_Settings.json found in path {self.log_path}", logging.INFO)
                TsSDKSettings = json.loads(open(os.path.join(self.log_path, 'TsSDK_Settings.json'), 'r').read())
                stats['TsSDKSettings'] = TsSDKSettings
                self.logger.log(f"TsSDK_Settings.json read successfully and TsSDKSettings tag populated in stats.",
                                logging.INFO)
            else:
                self.logger.log('TsSDK_Settings.json not found in path {}'.format(self.log_path), logging.INFO)
        except Exception as err:
            self.logger.log("Error occurred while reading TsSDK_Settings.json.", logging.ERROR)
            self.logger.log(f"Error log : {traceback.format_exc()}.", logging.ERROR)

        # Reading AquiTool Json File
        try:
            if os.path.exists(os.path.join(self.log_path, 'Acqui_Metadata.json')):
                self.logger.log(f"Acqui_Metadata.json found in path {self.log_path}", logging.INFO)
                AcquiMetadata = json.loads(open(os.path.join(self.log_path, 'Acqui_Metadata.json'), 'r').read())
                stats['AcquiMetadata'] = AcquiMetadata
                print("the stats is",stats['AcquiMetadata'])
                self.logger.log(f"Acqui_Metadata.json read successfully and TsSDKSettings tag populated in stats.",
                        logging.INFO)
            else:
                self.logger.log('Acqui_Metadata.json not found in path {}'.format(self.log_path), logging.INFO)
        except Exception as err:
            self.logger.log("Error occurred while reading Acqui_Metadata.json.", logging.ERROR)
            self.logger.log(f"Error log : {traceback.format_exc()}.", logging.ERROR)

        # Recording Info file
        try:
            if os.path.exists(os.path.join(self.log_path, 'Recording_Info.json')):
                self.logger.log('Recording_Info.json found in path {}'.format(self.log_path), logging.INFO)
                RecordingInfo = json.loads(open(os.path.join(self.log_path, 'Recording_Info.json'), 'r').read())
                stats['RecordingInfo'] = RecordingInfo
                self.logger.log(f"Recording_Info.json read successfully and RecordingInfo tag populated in stats.",
                                logging.INFO)
            else:
                self.logger.log('Recording_Info.json not found in path {}'.format(self.log_path), logging.INFO)
        except Exception as err:
            self.logger.log("Error occurred while reading Recording_Info.json.", logging.ERROR)
            self.logger.log(f"Error log : {traceback.format_exc()}.", logging.ERROR)


        # Read Setup information
        try:
            if os.path.exists(os.path.join(self.log_path, 'BIST_Settings.ini')) or os.path.exists(os.path.join(self.log_path, 'GT-STAR_Settings.ini')):
                if os.path.exists(os.path.join(self.log_path, 'GT-STAR_Settings.ini')):
                    self.gt_start_recording = True
                    self.logger.log('GT-STAR_Settings.ini found in {}'.format(str(self.log_path)), logging.INFO)
                    self.settings_config.read(os.path.join(self.log_path, 'GT-STAR_Settings.ini'))
                    stats['SetupVersion'] = {'SetupID': self.settings_config['SetupVersion']['SetupID'],
                                             'AptivSoftwareVersion': self.settings_config['SetupVersion']['AptivSoftwareVersion'],
                                             'BISTVersion': self.settings_config['SetupVersion']['GT-STARVersion'],
                                             'TSSDKVersions': self.settings_config['SetupVersion']['TSSDKVersions']
                                             }
                    self.logger.log(f"GT-STAR_Settings.ini read successfully and SetupVersion tag populated in stats",
                                    logging.INFO)
                else:
                    self.logger.log('BIST_Settings.ini found in {}'.format(str(self.log_path)), logging.INFO)
                    self.settings_config.read(os.path.join(self.log_path, 'BIST_Settings.ini'))
                    stats['SetupVersion'] = {'SetupID' : self.settings_config['SetupVersion']['SetupID'],
                                         'AptivSoftwareVersion' : self.settings_config['SetupVersion']['AptivSoftwareVersion'],
                                         'BISTVersion' : self.settings_config['SetupVersion']['BISTVersion'],
                                         'TSSDKVersions' : self.settings_config['SetupVersion']['TSSDKVersions']
                                        }
                    self.logger.log(f"BIST_Settings.ini read successfully and SetupVersion tag populated in stats",
                                logging.INFO)
            else:
                self.logger.log('BIST_Settings.ini not found in {}'.format(str(self.log_path)), logging.INFO)
        except Exception as err:
            self.logger.log("Error occurred while reading BIST_Settings.ini.", logging.ERROR)
            self.logger.log(f"Error log : {traceback.format_exc()}.", logging.ERROR)

        # Read Tagging information
        try:
            if os.path.exists(os.path.join(self.log_path, 'Tagging_Info.xml')) or os.path.exists(os.path.join(self.log_path, 'Tagging_Info_EGLab.xml')):
                if os.path.exists(os.path.join(self.log_path, 'Tagging_Info_EGLab.xml')):
                    self.eg_lab_recording = True
                self.logger.log('Tagging_Info.xml found in {}'.format(str(self.log_path)), logging.INFO)
                if self.eg_lab_recording == True:
                    TaggingInfoXMLFile = ET.parse(open(os.path.join(self.log_path, 'Tagging_Info_EGLab.xml'), 'r'))
                else:
                    TaggingInfoXMLFile = ET.parse(open(os.path.join(self.log_path, 'Tagging_Info.xml'), 'r'))

                tagging_info_root = TaggingInfoXMLFile.getroot()

                # self.logger.log(f">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>{tagging_info_root}`.", logging.INFO)
                out = []
                for child1 in tagging_info_root:
                    temp_out = {}
                    for child2 in child1:
                        temp_out[child2.attrib['Name']] = child2.attrib['Value']
                    out.append(temp_out)
                if out != []:

                    temp_df1 = pd.DataFrame(out)

                    if "Starting_Aptiv_Frame_Number" and "Ending_Aptiv_Frame_Number" in temp_df1.columns: # Added this condition to check if the columns are present in the dataframe
                        temp_df1['Starting_Aptiv_Frame_Number'] = pd.to_numeric(temp_df1['Starting_Aptiv_Frame_Number'])
                        temp_df1['Ending_Aptiv_Frame_Number'] = pd.to_numeric(temp_df1['Ending_Aptiv_Frame_Number'])
                    else:
                        temp_df1['Starting_Aptiv_Frame_Number'] = 'NA'
                        temp_df1['Ending_Aptiv_Frame_Number'] = 'NA'
                    if 'Starting_MPIC_Bin_Number' in temp_df1.columns:
                        temp_df1['Starting_MPIC_Bin_Number'] = pd.to_numeric(temp_df1['Starting_MPIC_Bin_Number'])
                    else:
                        temp_df1['Starting_MPIC_Bin_Number'] = 'NA'
                    if 'Ending_MPIC_Bin_Number' in temp_df1.columns:
                        temp_df1['Ending_MPIC_Bin_Number'] = pd.to_numeric(temp_df1['Ending_MPIC_Bin_Number'])
                    else:
                        temp_df1['Ending_MPIC_Bin_Number'] = 'NA'
                    if temp_df1.empty:
                        temp_df1 = pd.DataFrame(
                            columns=['Starting_Aptiv_Frame_Number', 'Ending_Aptiv_Frame_Number', 'ROI_Name', 'POI_Name',
                                     'Duration', 'Start_Time', 'Stop_Time'])
                        temp_df1.loc[0] = ['NA', 'NA', 'NA', 'NA', 'NA', 'NA', 'NA']

                    temp_df2 = temp_df1[['Starting_Aptiv_Frame_Number', 'Ending_Aptiv_Frame_Number', 'ROI_Name', 'POI_Name', 'Duration', 'Start_Time', 'Stop_Time']].apply(self.__tag_generation, axis = 1)
                    stats['tagging_info'] = pd.concat(list(temp_df2))
                    self.logger.log(f"Tagging_Info.xml read successfully and tagging_info tag populated in stats",
                                    logging.INFO)
                    if 'Starting_MPIC_Bin_Number' in temp_df1.columns and 'Ending_MPIC_Bin_Number' in temp_df1.columns:
                        stats['tagged_bins'] = temp_df1[['Starting_MPIC_Bin_Number', 'Ending_MPIC_Bin_Number', 'Starting_Aptiv_Frame_Number', 'Ending_Aptiv_Frame_Number']]
                        self.logger.log(f"tagged_bins tag populated in stats", logging.INFO)
                    else:
                                self.logger.log(f"tagged_bins tag not populated in stats as Starting_MPIC_Bin_Number and Ending_MPIC_Bin_Number not found", logging.INFO)
                else:
                    self.logger.log(f"Tagging_Info.xml is empty. tagging_info tag not populated in stats", logging.INFO)
                    pass


        except Exception as err:
            self.logger.log("Error occurred while reading Tagging_Info.xml.", logging.ERROR)
            self.logger.log(f"Error log : {traceback.format_exc()}.", logging.ERROR)

        # Read MPIC Extrinsic and Intrinsic Calibrations
        try:
            if os.path.exists(os.path.join(self.log_path, 'Calib_MPIC_Cam0.json')):
                self.logger.log('Calib_MPIC_Cam0.json found in {}'.format(str(self.log_path)), logging.INFO)
                file_Calib_MPIC_Cam0 = json.loads(open(os.path.join(self.log_path, 'Calib_MPIC_Cam0.json'), 'r').read())
                R_Chessboard_to_MPICCameraOpenCV = file_Calib_MPIC_Cam0['Rotational']['data']
                T_Chessboard_to_MPICCameraOpenCV = file_Calib_MPIC_Cam0['Translation']['data']
                cameraMatrix = file_Calib_MPIC_Cam0['cameraMatrix']['data']
                cameraMatrix_1 = np.asarray(file_Calib_MPIC_Cam0["cameraMatrix"]["data"]).reshape(3, 3)
                distCoeffs = file_Calib_MPIC_Cam0['distCoeffs']['data']
                distCoeffs_1 = np.asarray(file_Calib_MPIC_Cam0["distCoeffs"]["data"])
                R2 = np.asarray(file_Calib_MPIC_Cam0["Rotational"]["data"]).reshape(3, 3)
                T2 = np.asarray(file_Calib_MPIC_Cam0["Translation"]["data"])
                stats['Calib_MPIC_Cam0'] = {'R_Chessboard_to_MPICCameraOpenCV' : R_Chessboard_to_MPICCameraOpenCV,
                                            'T_Chessboard_to_MPICCameraOpenCV' : T_Chessboard_to_MPICCameraOpenCV,
                                            'cameraMatrix' : cameraMatrix,
                                            'cameraMatrix_superimpose' : cameraMatrix_1,
                                            'distCoeffs_superimpose': distCoeffs_1,
                                            'R2': R2,
                                            'T2': T2,
                                            'distCoeffs' : distCoeffs}
                self.logger.log(f"Calib_MPIC_Cam0.json read successfully and Calib_MPIC_Cam0 tag populated in stats", logging.INFO)
            else:
                self.logger.log('Calib_MPIC_Cam0.json not found in {}'.format(str(self.log_path)), logging.INFO)
        except Exception as err:
            self.logger.log("Error occurred while reading Calib_MPIC_Cam0.json.", logging.ERROR)
            self.logger.log(f"Error log : {traceback.format_exc()}.", logging.ERROR)

        # Read OptiTrack Calibrations
        try:
            if os.path.exists(os.path.join(self.log_path, 'Calib_Opti_Cam0.json')):
                self.logger.log('Calib_Opti_Cam0.json found in {}'.format(str(self.log_path)), logging.INFO)
                file_Calib_Opti_Cam0 = json.loads(open(os.path.join(self.log_path, 'Calib_Opti_Cam0.json'), 'r').read())
                R_OptiTrack_to_Chessboard = file_Calib_Opti_Cam0['Rotational']['data']
                T_OptiTrack_to_Chessboard = file_Calib_Opti_Cam0['Translation']['data']
                stats['Calib_Opti_Cam0'] = {'R_OptiTrack_to_Chessboard': R_OptiTrack_to_Chessboard,
                                            'T_OptiTrack_to_Chessboard': T_OptiTrack_to_Chessboard}
                self.logger.log(f"Calib_Opti_Cam0.json read successfully and Calib_Opti_Cam0 tag populated in stats",
                                logging.INFO)
            else:
                self.logger.log('Calib_Opti_Cam0.json not found in {}'.format(str(self.log_path)), logging.INFO)
        except Exception as err:
            self.logger.log("Error occurred while reading Calib_Opti_Cam0.json.", logging.ERROR)
            self.logger.log(f"Error log : {traceback.format_exc()}.", logging.ERROR)

        #Read Kinect Calibrations
        try:
            if os.path.exists(os.path.join(self.log_path, 'Calib_Kinect_Cam0.json')):
                self.logger.log('Calib_Kinect_Cam0.json found in {}'.format(str(self.log_path)), logging.INFO)
                rectified_dict = eval(open(os.path.join(self.log_path, 'Calib_Kinect_Cam0.json'), 'r').read())
                file_Calib_Kinect_Cam0 = json.loads(json.dumps(rectified_dict))
                depth_intrinsics = np.asarray(file_Calib_Kinect_Cam0["DepthCameraMatrix"]["data"]).reshape(3, 3)
                depth_dist = np.asarray(file_Calib_Kinect_Cam0["DepthDistCoeffs"]["data"])
                R1 = np.asarray(file_Calib_Kinect_Cam0["Rotational"]["data"]).reshape(3, 3)
                T1 = np.asarray(file_Calib_Kinect_Cam0["Translation"]["data"])
                R_CD = np.asarray(file_Calib_Kinect_Cam0["RotationalColorToDepth"]["data"]).reshape(3, 3)
                T_CD = np.asarray(file_Calib_Kinect_Cam0["TranslationColorToDepth"]["data"])
                stats['Calib_Kinect_Cam0'] = {
                    'depth_intrinsics': depth_intrinsics,
                    'depth_dist': depth_dist,
                    'R1': R1,
                    'T1': T1,
                    'R_CD': R_CD,
                    'T_CD': T_CD
                }
                self.logger.log(f"Calib_Kinect_Cam0.json read successfully and Calib_Kinect_Cam0 tag populated in stats",
                                logging.INFO)
            else:
                self.logger.log('Calib_Kinect_Cam0.json not found in {}'.format(str(self.log_path)), logging.INFO)

        except Exception as err:
            self.logger.log("Error occurred while reading Calib_Kinect_Cam0.json.", logging.ERROR)
            self.logger.log(f"Error log : {traceback.format_exc()}.", logging.ERROR)

        # Read HO Calibration from OptiTrack to SME
        try:
            if os.path.exists(os.path.join(self.log_path, 'CalibHO_Opti_SME.json')):
                self.logger.log('CalibHO_Opti_SME.json found in {}'.format(str(self.log_path)), logging.INFO)
                file_CalibHO_Opti_SME = json.loads(open(os.path.join(self.log_path, 'CalibHO_Opti_SME.json'), 'r').read())
                yaw_SME, pitch_SME, roll_SME  = file_CalibHO_Opti_SME['yaw_SME'], file_CalibHO_Opti_SME['pitch_SME'], file_CalibHO_Opti_SME['roll_SME']
                stats['CalibHO_Opti_SME'] = {'yaw_SME' : yaw_SME, 'pitch_SME' : pitch_SME, 'roll_SME' : roll_SME}
                self.logger.log(f"CalibHO_Opti_SME.json read successfully and CalibHO_Opti_SME tag populated in stats",
                                logging.INFO)
            else:
                self.logger.log('CalibHO_Opti_SME.json not found in {}'.format(str(self.log_path)), logging.INFO)
        except Exception as err:
            self.logger.log("Error occurred while reading CalibHO_Opti_SME.json.", logging.ERROR)
            self.logger.log(f"Error log : {traceback.format_exc()}.", logging.ERROR)

        # Read Annotation 3D
        try:
            if os.path.exists(os.path.join(self.log_path, 'Annotations3D_Opti_Cam0.json')):
                self.logger.log('Annotations3D_Opti_Cam0.json found in {}'.format(str(self.log_path)), logging.INFO)
                file_Annotations3D_Opti_Cam0 = json.loads(open(os.path.join(self.log_path, 'Annotations3D_Opti_Cam0.json'), 'r').read())
                file_Annotations3D_Opti_Cam0 = self.__reformat_annotation_info(file_Annotations3D_Opti_Cam0)
                stats['Annotations3D_Opti_Cam0'] = file_Annotations3D_Opti_Cam0
                self.logger.log(f"Annotations3D_Opti_Cam0.json read successfully and Annotations3D_Opti_Cam0 tag populated in stats",
                                logging.INFO)
            else:
                self.logger.log('Annotations3D_Opti_Cam0.json not found in {}'.format(str(self.log_path)), logging.INFO)
        except Exception as err:
            self.logger.log("Error occurred while reading Annotations3D_Opti_Cam0.json.", logging.ERROR)
            self.logger.log(f"Error log : {traceback.print_exc()}.", logging.ERROR)

        # Read World Model
        try:
            if os.path.exists(os.path.join(self.log_path, 'WorldModel.mbw')) or os.path.exists(os.path.join(self.log_path, 'WorldModel_EGLab.mbw')):
                if os.path.exists(os.path.join(self.log_path, 'WorldModel_EGLab.mbw')):
                    self.eg_lab_recording = True
                self.logger.log('WorldModel.mbw found in {}'.format(str(self.log_path)), logging.INFO)
                if self.eg_lab_recording == True:
                    world_model_data = open(os.path.join(self.log_path, 'WorldModel_EGLab.mbw'), 'r').read()
                else:
                    world_model_data = open(os.path.join(self.log_path, 'WorldModel.mbw'), 'r').read()
                stats['WorldModelData'] = world_model_data
                self.logger.log(f"WorldModel.mbw file read successfully and WorldModelData tag populated in stats",
                                logging.INFO)
            else:
                self.logger.log('WorldModel.mbw not found in {}'.format(str(self.log_path)), logging.INFO)
                pass
        except Exception as err:
            self.logger.log("Error occurred while reading WorldModel.mbw.", logging.ERROR)
            self.logger.log(f"Error log : {traceback.format_exc()}.", logging.ERROR)
        return stats



    """Function is used to featch the colletion type from the achui_metadata.json file"""
    def get_collection_type(self):
        try:
            if os.path.exists(os.path.join(self.log_path, 'Acqui_Metadata.json')):
                AcquiMetadata = json.loads(open(os.path.join(self.log_path, 'Acqui_Metadata.json'), 'r').read())
                return AcquiMetadata['recording_tab']['Colletion_type']
            else:
                self.logger.log('Acqui_Metadata.json not found in path {}'.format(self.log_path), logging.INFO)
                return None
        except Exception as err:
            self.logger.log("Error occurred while reading Acqui_Metadata.json.", logging.ERROR)
            self.logger.log(f"Error log : {traceback.format_exc()}.", logging.ERROR)
            return None

    def get_participant_details(self):
        try:
            if os.path.exists(os.path.join(self.log_path, 'Acqui_Metadata.json')):
                AcquiMetadata = json.loads(open(os.path.join(self.log_path, 'Acqui_Metadata.json'), 'r').read())
                # Assuming there is only one participant in the participant_tab list
                participant = AcquiMetadata['participant_tab'][0]
                participant_id = participant['ParticipantID']
                height = participant['Height']
                age = participant['Age']
                requirement_number = AcquiMetadata['recording_tab']['Requirement_Number']

                return {
                    'participant_id': participant_id,
                    'height': height,
                    'age': age,
                    'requirement_number': requirement_number
                }
            else:
                self.logger.log('Acqui_Metadata.json not found in path {}'.format(self.log_path), logging.INFO)
                return None
        except Exception as err:
            self.logger.log("Error occurred while reading Acqui_Metadata.json.", logging.ERROR)
            self.logger.log(f"Error log : {traceback.format_exc()}.", logging.ERROR)
            return None

    """Get the Data Info ==> KPI/Algo"""
    def get_data_info(self):
          try:
              if os.path.exists(os.path.join(self.log_path, 'Acqui_Metadata.json')):
                  AcquiMetadata = json.loads(open(os.path.join(self.log_path, 'Acqui_Metadata.json'), 'r').read())

                  data_info = [participant.get('isInTrainSet') for participant in AcquiMetadata['participant_tab']]
                  return data_info
              else:
                  self.logger.log('Acqui_Metadata.json not found in path {}'.format(self.log_path), logging.INFO)
                  return None
          except Exception as err:
              self.logger.log("Error occurred while reading Acqui_Metadata.json.", logging.ERROR)
              self.logger.log(f"Error log : {traceback.format_exc()}.", logging.ERROR)
              return None