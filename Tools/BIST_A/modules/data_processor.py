import traceback

from bottle import response
from Tools.BIST_A.connections import tcp_client3_new
from Tools.BIST_A.modules.kd_vid_generator import *
from Tools.BIST_A.modules.metadata_db import *
from Tools.BIST_A.modules.mp4_generator import *
from Tools.BIST_A.modules.config_reader import *
from Tools.BIST_A.Viewer_3D import mbw_parser
import json
from Tools.BIST_A.modules.MPIC_Data_Transformations_V7_0 import *
from packaging import version
from Utillites.getFilePaths import PathProvider
import sys
from Tools.BIST_A.modules.logger import Logger


CONFIG_FILE_PATH = PathProvider.getRandomFilePath('BistAConfig','config.ini')
LOG_FOLDER_PATH = PathProvider.get_dir_path('LOGS')

# from OLD_MPIC_DATA_TRANSFORMATION.mpic_data_transformations import *




class DataProcessor:
    def __init__(self, recording_stats,
                 video_path,
                 video_output_path,
                 image_scale,
                 filter_only_tagged_bins_flag,
                 generate_video,
                 generate_depth_video,
                 synced_frame_sampler,
                 logger):
        self.df_new = pd.DataFrame()
        self.df = pd.DataFrame()
        self.logger = logger
        config = Configuration(CONFIG_FILE_PATH)
        self.recording_stats = recording_stats
        self.video_path = video_path
        self.world_model_mbw_dict = json.loads(recording_stats['WorldModelData'])
        self.mbw_poi_model = mbw_parser.get_poi_model(self.world_model_mbw_dict)
        self.roi_poi_model = mbw_parser.get_roi_from_poi(self.world_model_mbw_dict)
        self.transformation = Transformations(self.logger)
        self.video_file_name = os.path.basename(self.video_path)
        self.video_output_path = video_output_path
        self.draw_fiducial_points = config.get_draw_fiducial_points()[1]
        self.draw_face_mesh = config.get_draw_face_mesh()[1]
        self.draw_marker_points = config.get_draw_optitrack_markers()[1]
        self.image_scale = image_scale
        self.filter_only_tagged_bins_flag = filter_only_tagged_bins_flag
        self.generate_video = generate_video
        self.optitrack_present = (1 == int(self.recording_stats['system_validation_info']['Validation']['ConnectionStatus']['OptiTrack']['Status_Cam0']))
        self.generate_depth_video = generate_depth_video
        self.synced_frame_sampler = synced_frame_sampler



        # self.logger.log(f">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>{self.world_model_mbw_dict['coordinate']}")


    def get_roi_information(self,poi_name):
        poi_name = str(poi_name)
        if poi_name == 'nan':
            return "No ROI"
        elif poi_name:
            return self.roi_poi_model[poi_name]
        else:
            return "No ROI"
        
    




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

    def process_image_payload(self, image_payload, ot_keys, mp4_db, ot_data, frame_number, valid_head_tracking=False,
                                      head_center_mpic=None, eye_gaze_yaw=None, eye_gaze_pitch=None, poi_name="No Tagging", Roi_name=None,
                                      poi_mpic_point=None):
                #print ("image_payload>>>>>>>>>>>>>>>>>>>>>>>",image_payload)
                # self.logger.log(f">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>{(image_payload)}<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<")
                if (len(image_payload) % 4 == 0):
                    image = np.frombuffer(image_payload, dtype=np.uint16).reshape(1944, 2592)
                    actual_dim_image_for_opti_markers = image.copy()
                    image = image[::self.image_scale, ::self.image_scale]
                    if image.any():
                        image = cv2.normalize(image, None, 0, 255, cv2.NORM_MINMAX, dtype=cv2.CV_8U)
                        image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
                        # Drawing fiducial points
                        if self.optitrack_present:
                            self.annotation_present = False
                            if 'sOptiTrack.RigidBodyDetails.1002.rotation.x' in ot_keys and \
                                    'sOptiTrack.RigidBodyDetails.1002.rotation.y' in ot_keys and \
                                    'sOptiTrack.RigidBodyDetails.1002.rotation.z' in ot_keys and \
                                    'sOptiTrack.RigidBodyDetails.1002.rotation.w' in ot_keys:
                                if 'Annotations3D_Opti_Cam0' in self.recording_stats:
                                    self.annotation_present = True
                                    mp4_db.prepare_annotation_list(ot_data)

                                if self.filter_only_tagged_bins_flag:
                                    df = self.recording_stats['tagging_info']

                                    row = df.loc[df['frameNumber'] == frame_number][['ROI_Name', 'POI_Name']]
                                    poi = row['POI_Name'].values[0]
                                    roi = row['ROI_Name'].values[0]
                                    mp4_db.write_frame_number(image, frame_number, poi, roi,
                                                              valid_head_tracking=valid_head_tracking,
                                                              head_center_mpic=head_center_mpic, eye_gaze_yaw=eye_gaze_yaw,
                                                              eye_gaze_pitch=eye_gaze_pitch, poi_name=poi_name,
                                                              poi_mpic_point=poi_mpic_point, head_orientation=self.Head_Frame)
                                else:
                                    mp4_db.write_frame_number(image, frame_number, valid_head_tracking=valid_head_tracking,
                                                              head_center_mpic=head_center_mpic, eye_gaze_yaw=eye_gaze_yaw,
                                                              eye_gaze_pitch=eye_gaze_pitch, poi_name=poi_name,
                                                              roi_name=Roi_name,
                                                              poi_mpic_point=poi_mpic_point, head_orientation=self.Head_Frame, )
                                if self.draw_fiducial_points and self.annotation_present:
                                    if valid_head_tracking:
                                        image = mp4_db.draw_fiducial_points(image)
                                if self.draw_face_mesh and self.annotation_present:
                                    if valid_head_tracking:
                                        image = mp4_db.draw_face_mesh(image)
                                if self.draw_marker_points:
                                    if valid_head_tracking:
                                        image = mp4_db.draw_optitrack_markers(image, actual_dim_image_for_opti_markers, ot_data)
                        else:
                            mp4_db.write_no_gt_found(image)
                        mp4_db.add_frame_to_video(image)
                else:
                    self.logger.log(f"Image payload is not multiple of 4 bin file is corrected,{len(image_payload)}")
                    pass





    def add_fiducial_points_to_df(self, response):
        return_list = []
        self.opti_neutral_headcenter = np.zeros(3).reshape(3, 1)
        viewer_3d_dict = {'sOptiTrack.HeadHeading': None, 'sOptiTrack.HeadPitch': None, 'sOptiTrack.HeadRoll': None,
                               'sOptiTrack.HeadPosition.x': None,
                               'sOptiTrack.HeadPosition.y': None, 'sOptiTrack.HeadPosition.z': None,
                               'sOptiTrack.LeftEyeInnerCorner3D.x': None, 'sOptiTrack.LeftEyeInnerCorner3D.y': None,
                               'sOptiTrack.LeftEyeInnerCorner3D.z': None, 'sOptiTrack.LeftEyeOuterCorner3D.x': None,
                               'sOptiTrack.LeftEyeOuterCorner3D.y': None, 'sOptiTrack.LeftEyeOuterCorner3D.z': None,
                               'sOptiTrack.RightEyeInnerCorner3D.x': None, 'sOptiTrack.RightEyeInnerCorner3D.y': None,
                               'sOptiTrack.RightEyeInnerCorner3D.z': None, 'sOptiTrack.RightEyeOuterCorner3D.x': None,
                               'sOptiTrack.RightEyeOuterCorner3D.y': None, 'sOptiTrack.RightEyeOuterCorner3D.z': None}
        if response['opti_track_data'] != {'None': None}:
            # print("response of opti track is", response['opti_track_data'])
            self.transformation.R_OptiTrack_to_Chessboard = np.array(self.recording_stats["Calib_Opti_Cam0"]['R_OptiTrack_to_Chessboard']).reshape(3, 3)
            self.transformation.T_OptiTrack_to_Chessboard = np.array(self.recording_stats["Calib_Opti_Cam0"]['T_OptiTrack_to_Chessboard']).reshape(3, 1)
            self.transformation.R_Chessboard_to_MPICCameraOpenCV = np.array(self.recording_stats["Calib_MPIC_Cam0"]["R_Chessboard_to_MPICCameraOpenCV"]).reshape(3, 3)
            self.transformation.T_Chessboard_to_MPICCameraOpenCV = np.array(self.recording_stats["Calib_MPIC_Cam0"]["T_Chessboard_to_MPICCameraOpenCV"]).reshape(3, 1)
            self.transformation.initialize()




            quat_opti_cur = np.array([response['opti_track_data']['sOptiTrack.RigidBodyDetails.1002.rotation.x'],
                                      response['opti_track_data']['sOptiTrack.RigidBodyDetails.1002.rotation.y'],
                                      response['opti_track_data']['sOptiTrack.RigidBodyDetails.1002.rotation.z'],
                                      response['opti_track_data']['sOptiTrack.RigidBodyDetails.1002.rotation.w']])
            yaw_cur, pitch_cur, roll_cur = self.transformation.OptiTrack_Quaternion_to_Euler(quat_opti_cur)
            HO_Opti_cur = np.array([yaw_cur, pitch_cur, roll_cur]).reshape(3, 1)
            R_Ho_Opti_cur = self.transformation.OptiTrack_EulerAngles_to_RotationMatrix(yaw_cur, pitch_cur,roll_cur).reshape(3, 3)
            # self.logger = Logger(f">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>-{response['opti_track_data']['sOptiTrack.LabeledMarkerCount']}")
            self.Head_Mount_Tracked_Markers = response['opti_track_data']['sOptiTrack.LabeledMarkerCount']
            HP_Opti_Cur = np.array([response['opti_track_data']['sOptiTrack.RigidBodyDetails.1002.position.x'],
                                    response['opti_track_data']['sOptiTrack.RigidBodyDetails.1002.position.y'],
                                    response['opti_track_data'][
                                        'sOptiTrack.RigidBodyDetails.1002.position.z']]).reshape(3, 1)
            head_tracking_cur = response['opti_track_data']['sOptiTrack.RigidBodyDetails.1002.tracking_valid']
            viewer_3d_dict['valid_head_Tracking'] = head_tracking_cur
            annotation_pt_opti = np.matmul(R_Ho_Opti_cur,self.opti_neutral_headcenter.reshape(3,1))+HP_Opti_Cur
            # self.logger = Logger(f">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>-{annotation_pt_opti}")
            head_center_chessboard = self.transformation.OptiTrack_to_Chessboard_Point3D(annotation_pt_opti.reshape(3,1))
            head_center_mpic = self.transformation.SmartEye_to_MPICCameraOpenCV_Point3D(head_center_chessboard.reshape(3,1))
            viewer_3d_dict[''] = head_center_mpic
            viewer_3d_dict['head_center_chessboard'] = head_center_chessboard
            viewer_3d_dict['sOptiTrack.HeadPosition.x'] = response['opti_track_data']['sOptiTrack.RigidBodyDetails.1002.position.x']

            viewer_3d_dict['sOptiTrack.HeadPosition.y'] = response['opti_track_data']['sOptiTrack.RigidBodyDetails.1002.position.y']
            viewer_3d_dict['sOptiTrack.HeadPosition.z'] = response['opti_track_data']['sOptiTrack.RigidBodyDetails.1002.position.z']

            # annotation_pt_chessboard_list = []
            # annotation_pt_tag_list = []
            # for annotation_tag in self.recording_stats["Annotations3D_Opti_Cam0"].keys():
            #     if annotation_tag == 'Philtrum3D':
            # if 'Philtrum3D' in self.recording_stats["Annotations3D_Opti_Cam0"]:
            self.opti_neutral_philtrum3d = self.recording_stats["Annotations3D_Opti_Cam0"]['Philtrum3D']['neutral_vec'].reshape(3, 1)

            #self.opti_neutral_philtrum3d = np.zeros(3).reshape(3, 1)
            self.opti_neutral_lefteyeinnercorner3d = self.recording_stats['Annotations3D_Opti_Cam0']['LeftEyeInnerCorner3D']['neutral_vec'].reshape(3, 1)
            self.opti_neutral_righteyeinnercorner3d = self.recording_stats['Annotations3D_Opti_Cam0']['RightEyeInnerCorner3D']['neutral_vec'].reshape(3, 1)
            self.opti_neutral_lefteyeoutercorner3d = self.recording_stats['Annotations3D_Opti_Cam0']['LeftEyeOuterCorner3D']['neutral_vec'].reshape(3, 1)
            self.opti_neutral_righteyeoutercorner3d = self.recording_stats['Annotations3D_Opti_Cam0']['RightEyeOuterCorner3D']['neutral_vec'].reshape(3, 1)
            self.opti_neutral_leftear3d=self.recording_stats['Annotations3D_Opti_Cam0']['LeftEar3D']['neutral_vec'].reshape(3, 1)
            self.opti_neutral_rightear3d=self.recording_stats['Annotations3D_Opti_Cam0']['RightEar3D']['neutral_vec'].reshape(3, 1)


            viewer_3d_dict["MPIC_FrameNumber"] = response['image_header'].get('frameNumber', 'N/A')


            self.opti_neutral_headcenter = (self.opti_neutral_lefteyeinnercorner3d + self.opti_neutral_righteyeinnercorner3d + self.opti_neutral_lefteyeoutercorner3d + self.opti_neutral_righteyeoutercorner3d)/4
            annotation_pt_opti = np.matmul(R_Ho_Opti_cur, self.opti_neutral_headcenter.reshape(3, 1)) + HP_Opti_Cur
            head_center_chessboard = self.transformation.OptiTrack_to_Chessboard_Point3D(annotation_pt_opti.reshape(3, 1))
            head_center_mpic = self.transformation.SmartEye_to_MPICCameraOpenCV_Point3D(head_center_chessboard.reshape(3, 1))
            head_center_mpic = np.multiply(head_center_mpic.flatten(), 1000).astype(int)
            viewer_3d_dict['head_center_mpic']=head_center_mpic
            viewer_3d_dict['OT_MPIC_D_SDC_HeadCenter3D_X'] = head_center_mpic[0]
            viewer_3d_dict['OT_MPIC_D_SDC_HeadCenter3D_Y'] = head_center_mpic[1]
            viewer_3d_dict['OT_MPIC_D_SDC_HeadCenter3D_Z'] = head_center_mpic[2]

            rightear3d_pt_opti = np.matmul(R_Ho_Opti_cur, self.opti_neutral_rightear3d.reshape(3, 1)) + HP_Opti_Cur
            leftear3d_pt_opti = np.matmul(R_Ho_Opti_cur, self.opti_neutral_leftear3d.reshape(3, 1)) + HP_Opti_Cur
            philtrum3d_pt_opti = np.matmul(R_Ho_Opti_cur, self.opti_neutral_philtrum3d.reshape(3, 1)) + HP_Opti_Cur
            lefteyeinnercorner3d_pt_opti = np.matmul(R_Ho_Opti_cur,self.opti_neutral_lefteyeinnercorner3d.reshape(3, 1)) + HP_Opti_Cur
            lefteyeoutercorner3d_pt_opti = np.matmul(R_Ho_Opti_cur,self.opti_neutral_lefteyeoutercorner3d.reshape(3, 1)) + HP_Opti_Cur
            righteyeinnercorner3d_pt_opti = np.matmul(R_Ho_Opti_cur, self.opti_neutral_righteyeinnercorner3d.reshape(3,1)) + HP_Opti_Cur
            righteyeoutercorner3d_pt_opti = np.matmul(R_Ho_Opti_cur, self.opti_neutral_righteyeoutercorner3d.reshape(3,1)) + HP_Opti_Cur
            philtrum3d_chessboard = self.transformation.OptiTrack_to_Chessboard_Point3D(philtrum3d_pt_opti.reshape(3, 1))
            lefteyeinnercorner3d_chessboard = self.transformation.OptiTrack_to_Chessboard_Point3D(lefteyeinnercorner3d_pt_opti.reshape(3, 1))
            lefteyeoutercorner3d_chessboard = self.transformation.OptiTrack_to_Chessboard_Point3D(lefteyeoutercorner3d_pt_opti.reshape(3, 1))
            righteyeinnercorner3d_chessboard = self.transformation.OptiTrack_to_Chessboard_Point3D(righteyeinnercorner3d_pt_opti.reshape(3, 1))
            righteyeoutercorner3d_chessboard = self.transformation.OptiTrack_to_Chessboard_Point3D(righteyeoutercorner3d_pt_opti.reshape(3, 1))


            rightear3d_chessboard = self.transformation.OptiTrack_to_Chessboard_Point3D(rightear3d_pt_opti.reshape(3, 1))
            leftear3d_chessboard = self.transformation.OptiTrack_to_Chessboard_Point3D(leftear3d_pt_opti.reshape(3, 1))

            philtrum3d_mpic = self.transformation.SmartEye_to_MPICCameraOpenCV_Point3D(philtrum3d_chessboard.reshape(3,1))
            lefteyeinnercorner3d_mpic = self.transformation.SmartEye_to_MPICCameraOpenCV_Point3D(lefteyeinnercorner3d_chessboard.reshape(3, 1))
            lefteyeoutercorner3d_mpic = self.transformation.SmartEye_to_MPICCameraOpenCV_Point3D(lefteyeoutercorner3d_chessboard.reshape(3, 1))
            righteyeinnercorner3d_mpic = self.transformation.SmartEye_to_MPICCameraOpenCV_Point3D(righteyeinnercorner3d_chessboard.reshape(3, 1))
            righteyeoutercorner3d_mpic = self.transformation.SmartEye_to_MPICCameraOpenCV_Point3D(righteyeoutercorner3d_chessboard.reshape(3, 1))
            # rightear3d_mpic = self.transformation.SmartEye_to_MPICCameraOpenCV_Point3D(rigntear3d_chessboard.reshape(3, 1))
            # leftear3d_mpics = self.transformation.SmartEye_to_MPICCameraOpenCV_Point3D(leftear3d_chessboard.reshape(3, 1))

            viewer_3d_dict['sOptiTrack.LeftEyeInnerCorner3D.mpic'] = lefteyeinnercorner3d_mpic
            viewer_3d_dict['sOptiTrack.LeftEyeInnerCorner3D.x'] = lefteyeinnercorner3d_chessboard[0][0]
            viewer_3d_dict['sOptiTrack.LeftEyeInnerCorner3D.y'] = lefteyeinnercorner3d_chessboard[1][0]
            viewer_3d_dict['sOptiTrack.LeftEyeInnerCorner3D.z'] = lefteyeinnercorner3d_chessboard[2][0]
            viewer_3d_dict['sOptiTrack.LeftEyeOuterCorner3D.mpic'] = lefteyeoutercorner3d_mpic
            viewer_3d_dict['sOptiTrack.RightEyeInnerCorner3D.mpic'] = righteyeinnercorner3d_mpic
            viewer_3d_dict['sOptiTrack.RightEyeOuterCorner3D.mpic'] = righteyeoutercorner3d_mpic
            annotation_pt_chessboard_list = []
            viewer_3d_dict['sOptiTrack.philtrum3d.mpic'] = philtrum3d_mpic
            viewer_3d_dict['sOptiTrack.Philtrum.x'] = philtrum3d_chessboard[0][0]
            viewer_3d_dict['sOptiTrack.Philtrum.y'] = philtrum3d_chessboard[1][0]
            viewer_3d_dict['sOptiTrack.Philtrum.z'] = philtrum3d_chessboard[2][0]
            annotation_pt_chessboard_list.append(philtrum3d_chessboard)
            annotation_pt_chessboard_list.append(lefteyeinnercorner3d_chessboard)
            annotation_pt_chessboard_list.append(lefteyeoutercorner3d_chessboard)
            annotation_pt_chessboard_list.append(righteyeinnercorner3d_chessboard)
            annotation_pt_chessboard_list.append(righteyeoutercorner3d_chessboard)

            """ Head Orientation """
            self.Philtrum = philtrum3d_chessboard
            self.REI = righteyeinnercorner3d_chessboard
            self.REO = righteyeoutercorner3d_chessboard
            self.LEI = lefteyeinnercorner3d_chessboard
            self.LEO = lefteyeoutercorner3d_chessboard

            self.OT_CHES_MPICHeadFrame = self.transformation.MPICHeadFrame_EulerAngles_inChessboard(leftear3d_chessboard,rightear3d_chessboard,self.Philtrum)

            self.Head_Frame = self.transformation.SmartEye_to_MPICCameraOpenCV_HeadOrientation_tan2(self.OT_CHES_MPICHeadFrame[0],self.OT_CHES_MPICHeadFrame[1],self.OT_CHES_MPICHeadFrame[2])

            viewer_3d_dict['OT_MPIC_D_MPICHeadFrame_Yaw_tan2'] = self.Head_Frame[0]
            viewer_3d_dict['OT_MPIC_D_MPICHeadFrame_Pitch_tan2'] = self.Head_Frame[1]
            viewer_3d_dict['OT_MPIC_D_MPICHeadFrame_Roll_tan2'] = self.Head_Frame[2]


            self.OT_CHES_YPR  = self.transformation.SDC_HeadFrame_EulerAngles_Chessboard(self.Philtrum,self.LEO,self.LEI,self.REO,self.REI)

            self.OT_MPIC_D_SDCHeadOrientation_YPR_tan2= self.transformation.SmartEye_to_MPICCameraOpenCV_HeadOrientation_tan2(self.OT_CHES_YPR[0],self.OT_CHES_YPR[1],self.OT_CHES_YPR[2])

            viewer_3d_dict['OT_MPIC_D_SDCHeadOrientation_Yaw_tan2'] = self.OT_MPIC_D_SDCHeadOrientation_YPR_tan2[0]
            viewer_3d_dict['OT_MPIC_D_SDCHeadOrientation_Pitch_tan2'] = self.OT_MPIC_D_SDCHeadOrientation_YPR_tan2[1]
            viewer_3d_dict['OT_MPIC_D_SDCHeadOrientation_Roll_tan2'] = self.OT_MPIC_D_SDCHeadOrientation_YPR_tan2[2]







            annotation_pt_2D_list = cv2.projectPoints(np.array(annotation_pt_chessboard_list).reshape(-1, 3),
                                                          np.array(self.recording_stats["Calib_MPIC_Cam0"][
                                                                       'R_Chessboard_to_MPICCameraOpenCV']).reshape(3,
                                                                                                                    3),
                                                          np.array(self.recording_stats["Calib_MPIC_Cam0"][
                                                                       'T_Chessboard_to_MPICCameraOpenCV']).reshape(3,
                                                                                                                    1),
                                                          np.array(
                                                              self.recording_stats["Calib_MPIC_Cam0"]['cameraMatrix']).reshape(3,
                                                                                                                    3),
                                                          np.array(self.recording_stats["Calib_MPIC_Cam0"]['distCoeffs']))[0]

            for idx,item in enumerate(annotation_pt_2D_list):
                if idx == 0:
                    viewer_3d_dict['Philtrum_2d'] = item
                if idx == 1:
                    viewer_3d_dict['lefteyeinnercorner2d_chessboard'] = item
                if idx == 2:
                    viewer_3d_dict['lefteyeoutercorner2d_chessboard'] = item
                if idx == 3:
                    viewer_3d_dict['righteyeinnercorner2d_chessboard'] = item
                if idx == 4:
                    viewer_3d_dict['righteyeoutercorner2d_chessboard'] = item



            current_HO_yaw, current_HO_pitch, current_HO_roll = self.transformation.SDC_HeadFrame_EulerAngles_Chessboard(
                philtrum3d_chessboard,lefteyeoutercorner3d_chessboard,lefteyeinnercorner3d_chessboard,righteyeoutercorner3d_chessboard,
                righteyeinnercorner3d_chessboard)


            # self.Head_Orientation = [current_HO_yaw, current_HO_pitch, current_HO_roll]
            # self.logger = Logger(
            #     f"<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<-{current_HO_yaw,current_HO_pitch,current_HO_roll}")
            # viewer_3d_dict['sOptiTrack.HeadHeading'] = current_HO_yaw
            # viewer_3d_dict['sOptiTrack.HeadPitch'] = current_HO_pitch
            # viewer_3d_dict['sOptiTrack.HeadRoll'] = current_HO_roll

            viewer_3d_dict['sOptiTrack.HeadHeading'] = yaw_cur
            viewer_3d_dict['sOptiTrack.HeadPitch'] = pitch_cur
            viewer_3d_dict['sOptiTrack.HeadRoll'] = roll_cur
            viewer_3d_dict['sOptiTrack.LeftEyeInnerCorner3D.x'] = lefteyeinnercorner3d_chessboard[0][0]
            viewer_3d_dict['sOptiTrack.LeftEyeInnerCorner3D.y'] = lefteyeinnercorner3d_chessboard[1][0]
            viewer_3d_dict['sOptiTrack.LeftEyeInnerCorner3D.z'] = lefteyeinnercorner3d_chessboard[2][0]
            viewer_3d_dict['sOptiTrack.LeftEyeOuterCorner3D.x'] = lefteyeoutercorner3d_chessboard[0][0]
            viewer_3d_dict['sOptiTrack.LeftEyeOuterCorner3D.y'] = lefteyeoutercorner3d_chessboard[1][0]
            viewer_3d_dict['sOptiTrack.LeftEyeOuterCorner3D.z'] = lefteyeoutercorner3d_chessboard[2][0]
            viewer_3d_dict['sOptiTrack.RightEyeInnerCorner3D.x'] = righteyeinnercorner3d_chessboard[0][0]
            viewer_3d_dict['sOptiTrack.RightEyeInnerCorner3D.y'] = righteyeinnercorner3d_chessboard[1][0]
            viewer_3d_dict['sOptiTrack.RightEyeInnerCorner3D.z'] = righteyeinnercorner3d_chessboard[2][0]
            viewer_3d_dict['sOptiTrack.RightEyeOuterCorner3D.x'] = righteyeoutercorner3d_chessboard[0][0]
            viewer_3d_dict['sOptiTrack.RightEyeOuterCorner3D.y'] = righteyeoutercorner3d_chessboard[1][0]
            viewer_3d_dict['sOptiTrack.RightEyeOuterCorner3D.z'] = righteyeoutercorner3d_chessboard[2][0]



        return viewer_3d_dict
        # return current_HO_yaw, current_HO_pitch, current_HO_roll, response['opti_track_data']['sOptiTrack.RigidBodyDetails.1002.position.x'],

    def process_depth_image_payload(self, image_payload, kd_payload, kd_db, frame_number):
        image = np.frombuffer(image_payload, dtype=np.uint16).reshape(1944, 2592)
        kd_img = np.frombuffer(kd_payload, dtype=np.uint16).reshape(512, 512)


        if image.any():

            # superimpose Mpic and KD images
            if ( self.generate_depth_video and kd_img.any() ):

                merged_img = kd_db.merge_Depth_MPIC(image, kd_img, frame_number)
                merged_img = merged_img[::self.image_scale, ::self.image_scale]
                kd_db.add_frame_to_video(merged_img)
                return True
        return False




    def read_data(self, file_paths, metadata_db_name, thread_number, no_of_files_processed, frame_rate,
                  process_operation_success):
        try:
            self.log_path = os.path.join(LOG_FOLDER_PATH,"bist-a_subprocess_{}.log")
            self.logger = Logger(f"BIST-A-SubProcess-{thread_number}", self.log_path.format(thread_number))
            self.logger.log(f"read_data function started in process {thread_number}", logging.INFO)
            self.logger.log(f"starting bin file : {os.path.basename(file_paths[0])}, ending bin file : {os.path.basename(file_paths[-1])}", logging.INFO)
            sys.stdout = open(os.path.join(LOG_FOLDER_PATH,f'bist-a_console_logs_subprocess_{thread_number}.log'), 'a')
            data_reader = tcp_client3_new.get_synced_data(type='tcp', IMG_HEADER_SIZE=101, GT_HEADER_SIZE=4)
            metadata_db = metadata_database(metadata_db_name, self.logger)

            """See weather data is Sampled Or Not!!"""



            frame_size = (int(2592/self.image_scale), int(1944/self.image_scale))
            if self.generate_video:
                mp4_db = Mp4Generator(thread_number,
                                      frame_size,
                                      self.recording_stats,
                                      self.video_output_path,
                                      self.image_scale,
                                      self.video_file_name,
                                      frame_rate,
                                      self.logger)
                self.logger.log(f"Mp4Generator Object created in process {thread_number}", logging.DEBUG)
            if self.generate_depth_video:
                kd_db = KDVideoGenerator(thread_number,
                                      frame_size,
                                      self.recording_stats,
                                      self.video_output_path,
                                      self.image_scale,
                                      self.video_file_name,
                                      1)
                self.logger.log(f"KDVideoGenerator Object created in process {thread_number}", logging.DEBUG)
            num = 0
            synced_bin_counter = self.synced_frame_sampler
            prev_valid_time_stamp = 0
            for file_path in file_paths:
                num += 1
                if num % 10 == 0:
                    no_of_files_processed.value += 10
                data_bytes = open(file_path, 'rb').read()
                data_deserialized = data_reader.read(data_bytes)
                data_deserialized['file_path'] = file_path

                if self.generate_video:
                    image_payload = data_deserialized['image_payload']
                if self.generate_depth_video:
                    image_payload = data_deserialized['image_payload']
                    kd_payload = data_deserialized['depth_payload_kinect']

                if int(self.recording_stats['system_validation_info']['Validation']['ConnectionStatus']['OptiTrack']['Status_Cam0']):
                    if 'Annotations3D_Opti_Cam0' in self.recording_stats:
                        # print("recording stats are",self.recording_stats)
                        if 'Philtrum3D' not in self.recording_stats["Annotations3D_Opti_Cam0"]:
                            data_deserialized['viewer_3d_variables'] = {'None': None}
                        else:
                            data_deserialized['viewer_3d_variables'] = self.add_fiducial_points_to_df(data_deserialized)
                    else:
                        data_deserialized['viewer_3d_variables'] = {'None': None}
                    data_deserialized['Eye_gaze'] = {'None': None}
                    if 'tagging_info' in self.recording_stats or 'Tagging_Info_EGLab' in self.recording_stats:
                        if data_deserialized['image_header'] != {'None': None}:
                            curr_framenum = data_deserialized['image_header']['frameNumber']
                            tagging_df = self.recording_stats['tagging_info']
                            value = tagging_df.loc[tagging_df['frameNumber']== curr_framenum,'POI_Name'].values
                            value_ROI = tagging_df.loc[tagging_df['frameNumber']== curr_framenum,'ROI_Name'].values
                            if len(value)!= 0 and 'head_center_chessboard' in data_deserialized['viewer_3d_variables']:
                                poi_point = self.get_poi_info_data(str(value[0]))
                                roi_info = self.get_roi_information(str(value[0]))
                                poi_point = np.array(poi_point).reshape(3,1)
                                poi_point = poi_point.astype(float)



                                if  version.parse(self.world_model_mbw_dict['version']) >= version.parse("1.0.1"):
                                    if self.world_model_mbw_dict['coordinate'] == 'MPIC':
                                        poi_point_ch=self.transformation.MPICCameraOpenCV_Point3D_to_SmartEye(poi_point)
                                        poi_point_mpic=poi_point
                                    else:
                                        poi_point_ch = poi_point
                                        poi_point_mpic = self.transformation.SmartEye_to_MPICCameraOpenCV_Point3D(
                                            poi_point)

                                else:
                                    poi_point_ch = poi_point
                                    poi_point_mpic = self.transformation.SmartEye_to_MPICCameraOpenCV_Point3D(poi_point)


                                #poi_point_mpic = self.transformation.SmartEye_to_MPICCameraOpenCV_Point3D(poi_point)
                                # print("the POI_mpic_point is",poi_point_mpic)
                                data_deserialized['Eye_gaze']['Poi_Point_Mpic'] = poi_point_mpic
                                # print("the POI name is",value[0])
                                # print("the ROI name is", roi_info)
                                # print("the poi point is",poi_point)
                                # print("headcenter chessboard point is",data_deserialized['viewer_3d_variables']['head_center_chessboard'])
                                poi_dir_ch = np.array(poi_point_ch - data_deserialized['viewer_3d_variables']['head_center_chessboard']).reshape(3,1)
                                # print("the poi dir_ch is",poi_dir_ch)
                                poi_dir_yaw_ch ,poi_dir_pitch_ch = np.array(self.transformation.SmartEye_TrueEyeGaze_EulerAngles_tan2(poi_dir_ch)).reshape(2,1)
                                # print("the yaw and pitch is",poi_dir_yaw_ch)
                                # print("the yaw and pitch is", poi_dir_pitch_ch)
                                # print("the transformation is",self.transformation.R_Chessboard_to_MPICCameraOpenCV)
                                # print(self.transformation.T_Chessboard_to_MPICCameraOpenCV)
                                eg_yaw,eg_pitch,eg_roll = self.transformation.SmartEye_to_MPICCameraOpenCV_EyeGaze_tan2(poi_dir_yaw_ch[0],poi_dir_pitch_ch[0])
                                # print("the values of eg yaw and pitch are",eg_yaw, eg_pitch)
                                data_deserialized['Eye_gaze']['EG_Yaw_MPIC'], data_deserialized['Eye_gaze']["EG_Pitch_MPIC"] = eg_yaw, eg_pitch
                                data_deserialized['Eye_gaze']['Poi_name'] = value[0]
                                data_deserialized['Eye_gaze']['Roi_name'] = roi_info
                                metadata_db.add_tagging_info_to_df(self.recording_stats['tagging_info'])
                else:
                    data_deserialized['viewer_3d_variables'] = {'None': None}
                    data_deserialized['Eye_gaze'] = {'None': None}
                ot_keys = data_deserialized['opti_track_data'].keys()

                del data_deserialized['image_payload']
                bin_file_num = data_deserialized['file_path'].split('\\')[-1].split('.')[0]
                metadata_db.push(data_deserialized)
                ot_data = data_deserialized['opti_track_data']
                if self.generate_video:
                    if data_deserialized['image_header'] != {'None': None}:
                        if 'valid_head_Tracking' and 'head_center_mpic' in data_deserialized['viewer_3d_variables']:
                            if 'EG_Yaw_MPIC' and 'EG_Pitch_MPIC' in data_deserialized['Eye_gaze']:
                                self.process_image_payload(image_payload, ot_keys, mp4_db, ot_data,data_deserialized['image_header']['frameNumber'],data_deserialized['viewer_3d_variables']['valid_head_Tracking'],data_deserialized['viewer_3d_variables']['head_center_mpic'],
                                                            data_deserialized['Eye_gaze']['EG_Yaw_MPIC'],data_deserialized['Eye_gaze']['EG_Pitch_MPIC'],data_deserialized['Eye_gaze']['Poi_name'], data_deserialized['Eye_gaze']['Roi_name'],data_deserialized['Eye_gaze']['Poi_Point_Mpic'])
                            else:

                                self.process_image_payload(image_payload, ot_keys, mp4_db, ot_data,
                                                           data_deserialized['image_header']['frameNumber'],
                                                           data_deserialized['viewer_3d_variables'][
                                                               'valid_head_Tracking'],
                                                           data_deserialized['viewer_3d_variables']['head_center_mpic'])
                                                           # poi_mpic_point=data_deserialized['Eye_gaze']['Poi_Point_Mpic'])
                        else :
                            self.process_image_payload(image_payload, ot_keys, mp4_db, ot_data,data_deserialized['image_header']['frameNumber'])
                if self.generate_depth_video:
                    if data_deserialized['image_header'] != {'None': None} and data_deserialized['depth_header_kinect'] != {'None': None}:
                        if synced_bin_counter == self.synced_frame_sampler:
                            is_valid_bin = self.process_depth_image_payload(image_payload,
                                                                            kd_payload,
                                                                            kd_db,
                                                                            data_deserialized['image_header']['frameNumber'])
                            synced_bin_counter = 0
                        synced_bin_counter += 1
                # Update progress bar in terminal
                progress = no_of_files_processed.value
                total = len(file_paths)
                bar_length = 40
                filled_length = int(bar_length * progress // total)
                bar = '=' * filled_length + '-' * (bar_length - filled_length)
                print(f'\rProcessing files: |{bar}| {progress}/{total}', end='', flush=True) 
                
            if self.generate_video:
                self.logger.log("MPIC Video Generation done. Releasing Video Generator Object", logging.INFO)
                mp4_db.release_video()
            if self.generate_depth_video:
                self.logger.log("Depth Superimposition Video Generation done. Releasing Video Generator Object", logging.INFO)
                kd_db.release_video()
            self.logger.log("Saving dataframe.", logging.INFO)
            metadata_db.save()
        except Exception as err:
            self.logger.log(f"Some error occurred in read_data function. Error log - {traceback.format_exc()}", logging.ERROR)

            process_operation_success.value = False
            self.logger.log(f"read_data function ended in process {thread_number}", logging.INFO)

