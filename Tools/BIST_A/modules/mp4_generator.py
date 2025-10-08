import json
import cv2
import numpy as np
from Tools.BIST_A.modules.MPIC_Data_Transformations_V7_0 import *
from Tools.BIST_A.modules.logger import *
from Tools.BIST_A.modules.bist_analyzer_utils import RecordingData


class Mp4Generator:
    def __init__(self, thread_number, frame_size, data, video_dir, image_scale, video_file_name, mpic_frame_rate, logger):
        self.image_scale = image_scale
        self.video = cv2.VideoWriter(os.path.join(video_dir, '{}_{}.mp4'.format(video_file_name, thread_number)),
                                     cv2.VideoWriter_fourcc(*'mp4v'), mpic_frame_rate, frame_size)
        self.logger = logger
        self.transformation = Transformations(self.logger)
        self.data = data
        self.collection_type = None
        self.recording_data = RecordingData(self.data['recording_path'], self.logger)
        self._initialize_collection_type()
        self.no_of_markers_found=0
        self.isinTrainset = self.recording_data.get_data_info()


    def _initialize_collection_type(self):
        self.collection_type = self.recording_data.get_collection_type()
        self.logger.log(f"Collection type: {self.collection_type}", logging.INFO)
        print(f"Collection type: {self.collection_type}")

    def write_frame_number(self, image, frame_number, POI='', ROI='', valid_head_tracking=True, head_center_mpic=None,
                           eye_gaze_yaw="No Tagging", eye_gaze_pitch="No Tagging", poi_name="No Tagging", roi_name=None,
                           poi_mpic_point=None, head_orientation=None, Head_Mount_Tracked_Markers=None, coordinate_system=None):
        # Modern styling configuration
        style = {
            'font': cv2.FONT_HERSHEY_SIMPLEX,
            'font_scale': 0.5 if self.image_scale == 4 else 0.8,
            'thickness': 1 if self.image_scale == 4 else 1,
            'padding': {'top': 80, 'bottom': 30, 'left': 20, 'right': 20},
            'line_spacing': 10,
            'colors': {
                'text': (255, 255, 255),  # White text
                'valid': (0, 255, 180),  # Cyan-green for valid
                'invalid': (0, 82, 255),  # Orange-red for invalid
                'overlay': (40, 40, 40),  # Dark gray overlay
                'header': (255, 220, 0)  # Yellow-gold for headers
            },
            'border_radius': 15,  # Rounded corners
            'blur_amount': 41,  # Blur kernel size
            'opacity': 0.1  # Overlay opacity
        }

        # Process input data
        head_center_mpic = np.multiply(head_center_mpic.flatten(),1).astype(int) if head_center_mpic is not None else None
        head_orientation = np.round(head_orientation, 2) if head_orientation is not None else None
        poi_mpic_point = np.multiply(np.nan_to_num(poi_mpic_point.flatten()), 1000).astype(int) if poi_mpic_point is not None else None

        # self.logger.log(f"Collection type: {valid_head_tracking}", logging.INFO)
        eye_gaze_yaw = np.round(float(eye_gaze_yaw), 3) if eye_gaze_yaw is not None else None
        eye_gaze_pitch = np.round(float(eye_gaze_pitch), 3) if eye_gaze_pitch is not None else None





        # Modify values based on head tracking validity
        if not valid_head_tracking:
            head_center_mpic = "NA"
            head_orientation = "NA"
            eye_gaze_yaw = "NA"
            eye_gaze_pitch = "NA"

        # Determine which texts to display based on collection type
        if self.collection_type in ["MPIC_DMS_Eye_Tracking_Gaze", "EG_Drive_Passenger"]:
            texts = [
                ("Collection Type", self.collection_type),
                ("Frame No", str(frame_number)),
                ("Head Mount Tracked Markers", str(self.no_of_markers_found)),
                ("Head Tracking", str(valid_head_tracking)),
                ("Head Center (mm)", str(head_center_mpic)),
                ("Head Orientation ", str(head_orientation)),
                ("Co-ordinate System", 'MPIC'),
                ("Gaze Yaw", str(eye_gaze_yaw)),
                ("Gaze Pitch", str(eye_gaze_pitch)),
                ("POI", str(poi_name)),
                ("ROI", str(roi_name)),
                ("POI Coordinates (mm)", str(poi_mpic_point)),
            ]

        elif self.collection_type == "MPIC_DMS_EyeLid_Mouth" and "Evaluation" in self.isinTrainset:
            texts = [
                ("Collection Type", self.collection_type),
                ("Frame No", str(frame_number)),
                ("Head Mount Tracked Markers", str(self.no_of_markers_found)),
                ("Head Tracking", str(valid_head_tracking)),
                ("Head Center", str(head_center_mpic)),
                ("Head Orientation", str(head_orientation)),
            ]

        elif self.collection_type in ["DMS_EyeGazeLab"]:
            texts = [
                ("Collection Type", self.collection_type),
                ("Frame No", str(frame_number)),
                ("Head Mount Tracked Markers", str(self.no_of_markers_found)),
                ("Head Tracking", str(valid_head_tracking)),
                ("Head Center (mm)", str(head_center_mpic)),
                ("Head Orientation ", str(head_orientation)),
                ("Co-ordinate System", 'CHESSBOARD'),
                ("Gaze Yaw", str(eye_gaze_yaw)),
                ("Gaze Pitch", str(eye_gaze_pitch)),
                ("POI", str(poi_name)),
                ("ROI", str(roi_name)),
                ("POI Coordinates (mm)", str(poi_mpic_point)),
            ]

        elif self.collection_type in ["MPIC_DMS_HO", "HO_Drive_Passenger", "MPIC_DMS_HEAD_POSITION",
                                      "HP_Drive_Passenger"]:
            texts = [
                ("Collection Type", self.collection_type),
                ("Frame No", str(frame_number)),
                ("Head Mount Tracked Markers", str(self.no_of_markers_found)),
                ("Head Tracking", str(valid_head_tracking)),
                ("Head Center", str(head_center_mpic)),
                ("Head Orientation", str(head_orientation)),
            ]
        else:
            texts = [
                ("Collection Type", self.collection_type),
                ("Frame No", str(frame_number))
            ]

        # Calculate text block dimensions
        img_height, _ = image.shape[:2]
        max_width = 0
        total_height = 0
        line_heights = []

        for label, value in texts:
            text = f"{label}: {value}"
            (_, h), _ = cv2.getTextSize(text, style['font'], style['font_scale'], style['thickness'])
            total_height += h + style['line_spacing']
            line_heights.append(h)
            # Define a fixed card width
            fixed_card_width = 600  # Adjust as needed

            # Calculate card position and dimensions
            card_x1 = style['padding']['left']
            card_y1 = img_height - total_height - style['padding']['bottom'] - style['padding']['top']
            card_x2 = card_x1 + fixed_card_width  # Use fixed width
            card_y2 = img_height - style['padding']['bottom']

        # Create and apply background blur
        roi = image[card_y1:card_y2, card_x1:card_x2]
        blurred_roi = cv2.GaussianBlur(roi, (style['blur_amount'], style['blur_amount']), 0)
        image[card_y1:card_y2, card_x1:card_x2] = blurred_roi

        # Create semi-transparent overlay
        overlay = image.copy()
        cv2.rectangle(overlay, (card_x1, card_y1), (card_x2, card_y2),
                      style['colors']['overlay'], -1)
        cv2.addWeighted(overlay, style['opacity'], image, 1 - style['opacity'], 0, image)

        # Draw text
        current_y = card_y1 + style['padding']['top'] // 2
        for label, value in texts:
            text = f"{label}: {value}"

            # Choose text color based on content
            if "Head Tracking" in label:
                color = style['colors']['valid'] if valid_head_tracking else style['colors']['invalid']
            else:
                color = style['colors']['text']

            # Draw text shadow
            cv2.putText(image, text,
                        (card_x1 + style['padding']['left'] + 2, current_y + 2),
                        style['font'], style['font_scale'], (0, 0, 0),
                        style['thickness'] + 1, cv2.LINE_AA)

            # Draw main text
            cv2.putText(image, text,
                        (card_x1 + style['padding']['left'], current_y),
                        style['font'], style['font_scale'], color,
                        style['thickness'], cv2.LINE_AA)

            current_y += line_heights[texts.index((label, value))] + style['line_spacing']

        # Call participants_details function
        image = self.participants_details(image)

        return image

    def participants_details(self, image):
        recording_data = RecordingData(self.data['recording_path'], self.logger)
        participant_details = recording_data.get_participant_details()
        bista_version= "5.5.0"
        if participant_details:
            texts = [
                ("BIST-A Ver", bista_version ),
                ("Participant ID", participant_details['participant_id']),
                ("Height", participant_details['height']),
                ("Age", participant_details['age']),
                ("Req Num", participant_details['requirement_number'])
            ]

            # Modern styling configuration similar to write_frame_number
            style = {
                'font': cv2.FONT_HERSHEY_SIMPLEX,
                'font_scale': 0.5 if self.image_scale == 4 else 0.8,
                'thickness': 1 if self.image_scale == 4 else 1,
                'padding': {'top': 80, 'bottom': 30, 'left': 20, 'right': 20},
                'line_spacing': 10,
                'colors': {
                    'text': (255, 255, 255),
                    'overlay': (40, 40, 40),
                    'header': (255, 220, 0)
                },
                'border_radius': 15,
                'blur_amount': 41,
                'opacity': 0.1
            }

            img_height, img_width = image.shape[:2]
            total_height = 0
            line_heights = []
            for label, value in texts:
                text = f"{label}: {value}"
                (_, h), _ = cv2.getTextSize(text, style['font'], style['font_scale'], style['thickness'])
                total_height += h + style['line_spacing']
                line_heights.append(h)

            fixed_card_width = 400  # adjust width as needed

            # Position the card at the bottom right
            card_x2 = img_width - style['padding']['right']
            card_y2 = img_height - style['padding']['bottom']
            card_x1 = card_x2 - fixed_card_width
            card_y1 = card_y2 - total_height - style['padding']['top']

            # Create and apply background blur
            roi = image[card_y1:card_y2, card_x1:card_x2]
            blurred_roi = cv2.GaussianBlur(roi, (style['blur_amount'], style['blur_amount']), 0)
            image[card_y1:card_y2, card_x1:card_x2] = blurred_roi

            # Create semi-transparent overlay
            overlay = image.copy()
            cv2.rectangle(overlay, (card_x1, card_y1), (card_x2, card_y2),
                          style['colors']['overlay'], -1)
            cv2.addWeighted(overlay, style['opacity'], image, 1 - style['opacity'], 0, image)

            # Draw text
            current_y = card_y1 + style['padding']['top'] // 2
            for idx, (label, value) in enumerate(texts):
                text = f"{label}: {value}"
                # Draw text shadow
                cv2.putText(image, text,
                            (card_x1 + style['padding']['left'] + 2, current_y + 2),
                            style['font'], style['font_scale'], (0, 0, 0),
                            style['thickness'] + 1, cv2.LINE_AA)
                # Draw main text
                cv2.putText(image, text,
                            (card_x1 + style['padding']['left'], current_y),
                            style['font'], style['font_scale'], style['colors']['text'],
                            style['thickness'], cv2.LINE_AA)
                current_y += line_heights[idx] + style['line_spacing']
        return image


    def write_no_gt_found(self, image):
        offset = 30
        thickness_map = {2: 2, 4: 1}
        font_scale_map = {2: 0.8, 4: 0.4}


        cv2.putText(image, "NO GT FOUND", (20, 20 + offset), cv2.FONT_HERSHEY_DUPLEX,
                    font_scale_map[self.image_scale], (0,0,255), thickness_map[self.image_scale])

        image = self.participants_details(image)


        return image

    def prepare_annotation_list(self, ot_response):
        self.transformation.R_OptiTrack_to_Chessboard = np.array(
            self.data["Calib_Opti_Cam0"]['R_OptiTrack_to_Chessboard']).reshape(3, 3)
        self.transformation.T_OptiTrack_to_Chessboard = np.array(
            self.data["Calib_Opti_Cam0"]['T_OptiTrack_to_Chessboard']).reshape(3, 1)
        quat_opti_cur = np.array([ot_response['sOptiTrack.RigidBodyDetails.1002.rotation.x'],
                                  ot_response['sOptiTrack.RigidBodyDetails.1002.rotation.y'],
                                  ot_response['sOptiTrack.RigidBodyDetails.1002.rotation.z'],
                                  ot_response['sOptiTrack.RigidBodyDetails.1002.rotation.w']])

        yaw_cur, pitch_cur, roll_cur = self.transformation.OptiTrack_Quaternion_to_Euler(quat_opti_cur)
        R_Ho_Opti_cur = self.transformation.OptiTrack_EulerAngles_to_RotationMatrix(yaw_cur, pitch_cur,
                                                                                    roll_cur).reshape(3, 3)
        HP_Opti_Cur = np.array([ot_response['sOptiTrack.RigidBodyDetails.1002.position.x'],
                                ot_response['sOptiTrack.RigidBodyDetails.1002.position.y'],
                                ot_response['sOptiTrack.RigidBodyDetails.1002.position.z']]).reshape(3,
                                                                                                     1)

        annotation_pt_chessboard_list = []
        annotation_pt_tag_list = []
        for annotation_tag in self.data["Annotations3D_Opti_Cam0"].keys():
            annotation_pt_opti = np.matmul(R_Ho_Opti_cur,
                                           self.data["Annotations3D_Opti_Cam0"][annotation_tag]['neutral_vec'].reshape(
                                               3, 1)) + HP_Opti_Cur
            annotation_pt_chessboard = self.transformation.OptiTrack_to_Chessboard_Point3D(
                annotation_pt_opti.reshape(3, 1))
            # print("the annotation tag is",annotation_tag)
            # print("the chess board co",annotation_pt_chessboard)
            annotation_pt_chessboard_list.append(annotation_pt_chessboard)
            annotation_pt_tag_list.append(annotation_tag)

        annotation_pt_2D_list = cv2.projectPoints(np.array(annotation_pt_chessboard_list).reshape(-1, 3),
                                                  np.array(self.data["Calib_MPIC_Cam0"][
                                                               'R_Chessboard_to_MPICCameraOpenCV']).reshape(3, 3),
                                                  np.array(self.data["Calib_MPIC_Cam0"][
                                                               'T_Chessboard_to_MPICCameraOpenCV']).reshape(3, 1),
                                                  np.array(self.data["Calib_MPIC_Cam0"]['cameraMatrix']).reshape(3, 3),
                                                  np.array(self.data["Calib_MPIC_Cam0"]['distCoeffs']))[0]

        self.annotation_pt_2D_list = np.array(annotation_pt_2D_list).reshape(-1, 2)
        self.annotation_pt_dict = dict(zip(annotation_pt_tag_list, annotation_pt_2D_list))
        # print("the dict is",self.annotation_pt_dict)

    def draw_fiducial_points(self, image, valid_head_tracking=True):
        if not valid_head_tracking:
            self.logger.log(f">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>> {valid_head_tracking}", logging.INFO)

        point_color = (0, 255, 0)
        point_radius = {1: 4, 2: 2, 4: 1}
        for item in self.annotation_pt_2D_list:
            row, col = [round(x / self.image_scale) for x in item]
            cv2.circle(image, (row, col), point_radius[self.image_scale], point_color, -1)
        return image



    def draw_face_mesh(self, image, valid_head_tracking=True):
        if not valid_head_tracking:
            return image
        line_thickness = {1: 4, 2: 2, 4: 1}
        # list of all lines to be drawn as part of face mesh
        # format : [starting point of the line, ending point of the line, color of the line]
        red_color = (0, 0, 255)
        cyan_color = (255, 255,0)
        lines_to_be_drawn = [['LeftEyeInnerCorner3D', 'LeftEyeOuterCorner3D', red_color],
                             ['RightEyeInnerCorner3D', 'RightEyeOuterCorner3D', red_color],
                             ['RightEyeOuterCorner3D', 'RightEar3D', red_color],
                             ['LeftEyeOuterCorner3D', 'LeftEar3D', red_color],
                             ['RightEyeInnerCorner3D', 'NoseTip3D', cyan_color],
                             ['LeftEyeInnerCorner3D', 'NoseTip3D', cyan_color],
                             ['LeftMouthCorner3D', 'LeftEar3D', red_color],
                             ['RightMouthCorner3D', 'RightEar3D', red_color],
                             ['LeftMouthCorner3D', 'NoseTip3D', cyan_color],
                             ['RightMouthCorner3D', 'NoseTip3D', cyan_color],
                             ['RightMouthCorner3D', 'LeftMouthCorner3D', red_color],
                             ['LeftEyeInnerCorner3D', 'RightEyeInnerCorner3D', red_color]]
        for line in lines_to_be_drawn:
            start_point, end_point, line_color = line
            if start_point in self.annotation_pt_dict and end_point in self.annotation_pt_dict:
                temp_points = [int(self.annotation_pt_dict[start_point][0][0] / self.image_scale),
                               int(self.annotation_pt_dict[start_point][0][1] / self.image_scale),
                               int(self.annotation_pt_dict[end_point][0][0] / self.image_scale),
                               int(self.annotation_pt_dict[end_point][0][1] / self.image_scale)]
                image = cv2.line(image,
                                 [temp_points[0],
                                  temp_points[1]],
                                 [temp_points[2],
                                  temp_points[3]],
                                 line_color, line_thickness[self.image_scale])
        return image

    def draw_optitrack_markers(self, image, original_image, ot_response, valid_head_tracking=True):
        if not valid_head_tracking:
            return image
        marker_points = json.loads(ot_response['sOptiTrack.ModelName.MarkerInfo'])
        marker_point_list = []
        self.point_mpic = np.empty([8, 3])
        point_mpic_empty_flag = True
        no_of_markers_found = 0
        for i in range(1, 9):
            key_string_template = 'Model ID 1002 [Marker ID: {}]'
            key_string = key_string_template.format(i)
            if key_string in marker_points.keys():
                no_of_markers_found += 1
                position_marker_value = marker_points['Model ID 1002 [Marker ID: ' + str(i) + ']'][11:-1]
                marker_list = position_marker_value.split(',')
                marker_list = [float(x) for x in marker_list]
                marker = np.array(marker_list).reshape(3, 1)
                optiSME_R = np.array(self.data["Calib_Opti_Cam0"]['R_OptiTrack_to_Chessboard']).reshape(3, 3)
                optiSME_T = np.array(self.data["Calib_Opti_Cam0"]['T_OptiTrack_to_Chessboard']).reshape(3, 1)
                point_sme = np.matmul(optiSME_R, (marker - optiSME_T))
                mpic_rotation_transform = np.array(
                    self.data["Calib_MPIC_Cam0"]['R_Chessboard_to_MPICCameraOpenCV']).reshape(3, 3)
                mpic_translation_transform = np.array(
                    self.data["Calib_MPIC_Cam0"]['T_Chessboard_to_MPICCameraOpenCV']).reshape(3, 1)
                if point_mpic_empty_flag:
                    self.point_mpic = np.matmul(mpic_rotation_transform, point_sme) + mpic_translation_transform
                    point_mpic_empty_flag = False
                else:
                    self.point_mpic = np.append(self.point_mpic,
                                                np.matmul(mpic_rotation_transform, point_sme) + mpic_translation_transform)
        if not point_mpic_empty_flag:
            pt = self.point_mpic.reshape(no_of_markers_found, 3)
            no_of_rows_to_add = 7 - no_of_markers_found
            pt = np.append(pt, pt[0:no_of_rows_to_add], axis=0)
            quat = np.array([ot_response['sOptiTrack.RigidBodyDetails.1002.rotation.x'],
                             ot_response['sOptiTrack.RigidBodyDetails.1002.rotation.y'],
                             ot_response['sOptiTrack.RigidBodyDetails.1002.rotation.z'],
                             ot_response['sOptiTrack.RigidBodyDetails.1002.rotation.w']]).reshape(4)
            intrinsic_params = dict()
            intrinsic_params['camera_matrix'] = np.array(self.data["Calib_MPIC_Cam0"]['cameraMatrix']).reshape(3, 3)
            intrinsic_params['dist_coeffs'] = np.array(self.data["Calib_MPIC_Cam0"]["distCoeffs"])
            outlist = self.transformation.OT_MarkerBoundingBox_MPICImagePlane(pt, original_image, quat, intrinsic_params)
            left_points_array = np.flip(outlist[0], axis=1)
            height_array = outlist[1]
            width_array = outlist[2]
            bounding_box_color = (255, 0, 0)
            bounding_box_thickness = {1: 4, 2: 2, 4: 1}
            for point, height, width in zip(left_points_array, height_array, width_array):
                top_left_point = [round(x / self.image_scale) for x in point]
                top_left_point.reverse()
                height = round(height / self.image_scale)
                width = round(width / self.image_scale)
                bottom_right_point = [top_left_point[0] + height, top_left_point[1] + width]
                image = cv2.rectangle(image,
                                      top_left_point,
                                      bottom_right_point,
                                      bounding_box_color,
                                      bounding_box_thickness[self.image_scale])
        self.no_of_markers_found = no_of_markers_found
        # self.logger.log(f"Collection type: {self.no_of_markers_found}", logging.INFO)

        return image

    def add_frame_to_video(self, image):
        self.video.write(image)

    def release_video(self):
        self.video.release()