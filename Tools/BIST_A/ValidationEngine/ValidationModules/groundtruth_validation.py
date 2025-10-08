import traceback

from PyQt5.QtCore import *
import pandas as pd
import plotly.io as pio
import plotly.express as px
import plotly.graph_objects as go
from Tools.BIST_A.ValidationEngine import MPIC_Data_Transformations
from Tools.BIST_A.ValidationEngine import validation_criteria
import logging

logger = logging.getLogger(__name__)

class GroundTruthValidation(QObject):
    # Validation status signal
    # FAIL = 0
    # PASS = 1
    # ERROR = 2
    # RUNNING = 3
    validation_status = pyqtSignal(int)

    def __init__(self, logger):
        self.logger = logger
        self.validation_result = {'OptitrackValidation' : {}}
        self.transformation = MPIC_Data_Transformations.Transformations()
        self.transformation.initialize()

    def validate(self, df, data, recorded_segments=[]):
        self.pause_resume_feature_enabled = True
        if recorded_segments == []:
            self.pause_resume_feature_enabled = False
        self.recorded_segments = recorded_segments
        logger.info("Groundtruth Validation started")
        self.validation_result['OptitrackValidation']['HeadOrientation_Validation'] = self.__Optitrack_HO_Validation(df)
        self.validation_result['OptitrackValidation']['HeadPosition_Validation'] = self.__Optitrack_HP_Validation(df)
        logger.info("GroundTruth Validation Completed")
        return self.validation_result

    def __Optitrack_HO_Validation(self, df):
        validation_result = {'RigidBody_Tracking': {},'RigidBody_Orientation':{}}
        validation_result['RigidBody_Tracking'] = self.__OT_RigidBodyTracking_Validation(df)
        validation_result['RigidBody_Orientation'] = self.__OT_HO_RigidBodyOrientation_Validation(df)

        return validation_result

    def __OT_RigidBodyTracking_Validation(self, df):
        validation_result = {'RigidBody_Untracked': {}}
        fig_str_svg = '<div></div>'
        try:
            temp_df = df[['sOptiTrack.FrameNumber','sOptiTrack.RigidBodyDetails.1002.tracking_valid']].copy()
            temp_df['FrameNumber'] = temp_df['sOptiTrack.FrameNumber']
            temp_df['RigidBody_ValidTracking'] = temp_df['sOptiTrack.RigidBodyDetails.1002.tracking_valid']
            temp_df = temp_df[['FrameNumber','RigidBody_ValidTracking']].dropna()
            print("came here executed")
            filtered_df_with_true = temp_df[temp_df['RigidBody_ValidTracking'] == True]
            print('finished this also')
            filtered_df_with_true = filtered_df_with_true['RigidBody_ValidTracking'].dropna()
            print("dropped the null columns")
            filtered_df_with_false = temp_df[temp_df['RigidBody_ValidTracking'] == False]
            print('repeat with false')
            filtered_df_with_false = filtered_df_with_false['RigidBody_ValidTracking'].dropna()
            print("falls Na are dropped")
            print("the 2 values are", filtered_df_with_true.count(), filtered_df_with_false.count())
            temp_df['untracked_rigidBody'] = filtered_df_with_false
            temp_df['Tracked_RigidBody'] = filtered_df_with_true
            untracked_rigidbody_count = temp_df['untracked_rigidBody'].count()
            # untracked_rigidbody_count = temp_df['RigidBody_ValidTracking'].count() - temp_df['RigidBody_ValidTracking'].sum()
            # temp_df.to_csv("rigidbody.csv")
            fig = px.line(temp_df, x='FrameNumber', y="RigidBody_ValidTracking", title='Optitrack-Rigid Body Tracking')
            # fig.title('Optitrack-SME Time Sync')
            # fig.add_hline(y=MPIC_SME_sync_LB, line_dash="dash", line_color="red")
            # fig.add_hline(y=MPIC_SME_sync_UB, line_dash="dash", line_color="red")
            # fig.show()
            fig_str_svg = pio.to_image(fig, format='svg', width=900).decode('utf-8')
            validation_result['RigidBody_Untracked']['pct_untracked_rigid_body'] = 100 - ((temp_df['Tracked_RigidBody'].count()/temp_df['FrameNumber'].count())*100)
            # validation_result['RigidBody_Untracked']['pct_untracked_rigid_body'] = (100 * untracked_rigidbody_count)/temp_df.shape[0]
            validation_result['RigidBody_Untracked']['count_untracked_rigid_body'] = untracked_rigidbody_count
            validation_result['RigidBody_Untracked']['error'] = False
            validation_result['RigidBody_Untracked']['error_msg'] = None
            validation_result['RigidBody_Untracked']['plot'] = fig_str_svg
        except Exception as err:
            self.logger.log(f"Error occurred in __OT_RigidBodyTracking_Validation.", logging.ERROR)
            self.logger.log(f"Error traceback : {traceback.format_exc()}.", logging.ERROR)
            validation_result['RigidBody_Untracked']['pct_untracked_rigid_body'] = ''
            validation_result['RigidBody_Untracked']['count_untracked_rigid_body'] = ''
            validation_result['RigidBody_Untracked']['error'] = True
            validation_result['RigidBody_Untracked']['error_msg'] = str(err)
            validation_result['RigidBody_Untracked']['plot'] = fig_str_svg

        return validation_result

    def __OT_HO_RigidBodyOrientation_Validation(self, df):
        validation_result = {'RigidBody_Orientation_Toggle': {}}
        fig_str_svg = '<div></div>'
        try:
            flip_three_axes_yaw_threshold = validation_criteria.optitrack_head_orientation_criteria['Optitrack_HO_toggle_Validation_criteria'][0]['flip_three_axes_threshold'][0]
            flip_three_axes_pitch_threshold = validation_criteria.optitrack_head_orientation_criteria['Optitrack_HO_toggle_Validation_criteria'][0]['flip_three_axes_threshold'][1]
            flip_three_axes_roll_threshold = validation_criteria.optitrack_head_orientation_criteria['Optitrack_HO_toggle_Validation_criteria'][0]['flip_three_axes_threshold'][2]
            flip_two_axes_threshold = validation_criteria.optitrack_head_orientation_criteria['Optitrack_HO_toggle_Validation_criteria'][0]['flip_two_axes_threshold']
            temp_df2 = df[['sOptiTrack.RigidBodyDetails.1002.rotation.x', 'sOptiTrack.RigidBodyDetails.1002.rotation.y',
                          'sOptiTrack.RigidBodyDetails.1002.rotation.z',
                          'sOptiTrack.RigidBodyDetails.1002.rotation.w']].copy()
            temp_df2 = temp_df2.dropna()
            temp_df1 = df['sOptiTrack.FrameNumber'].copy()
            temp_df1 = temp_df1.dropna()

            yaw, pitch, roll = self.transformation.OptiTrack_Quaternion_to_Euler_MultiplePoints(temp_df2)
            temp_df = pd.DataFrame()
            temp_df['FrameNumber'] = temp_df1[1:]
            temp_df['OptiTrack.RigidBodyDetails.1002.rotation.diffyaw'] = 57.3 * abs(yaw[1:] - yaw[:-1])
            temp_df['OptiTrack.RigidBodyDetails.1002.rotation.diffpitch'] = 57.3 * abs(pitch[1:] - pitch[:-1])
            temp_df['OptiTrack.RigidBodyDetails.1002.rotation.diffroll'] = 57.3 * abs(roll[1:] - roll[:-1])
            three_axes_flip = (temp_df['OptiTrack.RigidBodyDetails.1002.rotation.diffyaw'].__gt__(flip_three_axes_yaw_threshold) & temp_df['OptiTrack.RigidBodyDetails.1002.rotation.diffpitch'].__gt__(flip_three_axes_pitch_threshold) & temp_df['OptiTrack.RigidBodyDetails.1002.rotation.diffroll'].__gt__(flip_three_axes_roll_threshold)).sum()
            two_axes_flip = ((temp_df['OptiTrack.RigidBodyDetails.1002.rotation.diffyaw'].__gt__(flip_two_axes_threshold)
              & temp_df['OptiTrack.RigidBodyDetails.1002.rotation.diffpitch'].__gt__(flip_two_axes_threshold)
              & temp_df['OptiTrack.RigidBodyDetails.1002.rotation.diffroll'].__le__(flip_three_axes_roll_threshold))

             | (temp_df['OptiTrack.RigidBodyDetails.1002.rotation.diffyaw'].__gt__(flip_two_axes_threshold)
                & temp_df['OptiTrack.RigidBodyDetails.1002.rotation.diffpitch'].__le__(flip_three_axes_pitch_threshold)
                & temp_df['OptiTrack.RigidBodyDetails.1002.rotation.diffroll'].__gt__(flip_two_axes_threshold))

             | (temp_df['OptiTrack.RigidBodyDetails.1002.rotation.diffyaw'].__le__(flip_three_axes_yaw_threshold)
                & temp_df['OptiTrack.RigidBodyDetails.1002.rotation.diffpitch'].__gt__(flip_two_axes_threshold)
                & temp_df['OptiTrack.RigidBodyDetails.1002.rotation.diffroll'].__gt__(flip_two_axes_threshold))).sum()

            fig1 = px.line(temp_df, x='FrameNumber', y="OptiTrack.RigidBodyDetails.1002.rotation.diffyaw")
            fig2 = px.line(temp_df, x='FrameNumber', y="OptiTrack.RigidBodyDetails.1002.rotation.diffpitch")
            fig3 = px.line(temp_df, x='FrameNumber', y="OptiTrack.RigidBodyDetails.1002.rotation.diffroll")
            fig1.update_traces(line_color='#d62728')
            fig2.update_traces(line_color='#2ca02c')
            fig3.update_traces(line_color='#1f77b4')
            fig = go.Figure(data=fig1.data + fig2.data + fig3.data)
            fig['data'][0]['name'] = 'YAW'
            fig['data'][1]['name'] = 'PITCH'
            fig['data'][2]['name'] = 'ROLL'
            fig['data'][0]['showlegend'] = True
            fig['data'][1]['showlegend'] = True
            fig['data'][2]['showlegend'] = True

            fig.update_yaxes(range=[-5, max(flip_two_axes_threshold + 10, temp_df.max()[1:].max())])
            fig.update_xaxes(title_text='FrameNumber')

            fig.update_layout(title = 'Optitrack-Rigid Body Orientation Toggle')
            fig_str_svg = pio.to_image(fig, format='svg', width=900).decode('utf-8')


            # fig.show()

            validation_result['RigidBody_Orientation_Toggle']['pct_orientation_toggle'] = 100 * ((three_axes_flip + two_axes_flip)/2)/temp_df.shape[0]
            validation_result['RigidBody_Orientation_Toggle']['count_orientation_toggle'] = (three_axes_flip + two_axes_flip)/2
            validation_result['RigidBody_Orientation_Toggle']['error'] = False
            validation_result['RigidBody_Orientation_Toggle']['error_msg'] = None
            validation_result['RigidBody_Orientation_Toggle']['plot'] = fig_str_svg
        except Exception as err:
            self.logger.log(f"Error occurred in __OT_HO_RigidBodyOrientation_Validation.", logging.ERROR)
            self.logger.log(f"Error traceback : {traceback.format_exc()}.", logging.ERROR)
            validation_result['RigidBody_Orientation_Toggle']['pct_orientation_toggle'] = ''
            validation_result['RigidBody_Orientation_Toggle']['count_orientation_toggle'] = ''
            validation_result['RigidBody_Orientation_Toggle']['error'] = True
            validation_result['RigidBody_Orientation_Toggle']['error_msg'] = str(err)
            validation_result['RigidBody_Orientation_Toggle']['plot'] = fig_str_svg

        return validation_result

    def __Optitrack_HP_Validation(self, df):
        validation_result = {'RigidBody_Tracking': {}, 'RigidBody_Position': {}}
        validation_result['RigidBody_Tracking'] = self.__OT_RigidBodyTracking_Validation(df)
        validation_result['RigidBody_Position'] = self.__OT_HP_RigidBodyPosition_Validation(df)
        return validation_result

    def __OT_HP_RigidBodyPosition_Validation(self, df):
        validation_result = {'RigidBody_Position_Transition': {}}
        fig_str_svg = '<div></div>'
        try:
            temp_df2 = df[['sOptiTrack.RigidBodyDetails.1002.position.x', 'sOptiTrack.RigidBodyDetails.1002.position.y',
                           'sOptiTrack.RigidBodyDetails.1002.position.z']][1:].copy().dropna().reset_index(drop=True)
            temp_df3 = df[['sOptiTrack.RigidBodyDetails.1002.position.x', 'sOptiTrack.RigidBodyDetails.1002.position.y',
                           'sOptiTrack.RigidBodyDetails.1002.position.z']][:-1].copy().dropna().reset_index(drop=True)
            temp_df1 = df['sOptiTrack.FrameNumber'].copy()
            temp_df1 = temp_df1.dropna()
            temp_df = pd.DataFrame()
            temp_df['FrameNumber'] = temp_df1[1:]
            temp_df['Distance_from_previous_position'] = (pd.DataFrame.pow(temp_df2 - temp_df3,2).sum(axis = 1))**0.5
            distance_threshold = validation_criteria.optitrack_head_position_criteria['Optitrack_HP_transition_Validation_criteria'][0][
                'distance_threshold']
            # For the pause-resume feature, we need to remove the rows that calculates the head position intervals
            # between the last frame of before pause and the first frame after resume.
            mpic_frame_numbers_to_remove = [x[0] for x in self.recorded_segments]
            temp_df4 = df[['frameNumber', 'sOptiTrack.FrameNumber']]
            ot_frame_numbers_to_remove = temp_df4[temp_df4['frameNumber'].isin(mpic_frame_numbers_to_remove)]['sOptiTrack.FrameNumber']
            ot_frame_numbers_to_remove = ot_frame_numbers_to_remove.values.tolist()
            temp_df = temp_df[~temp_df['FrameNumber'].isin(ot_frame_numbers_to_remove)]

            fig = px.line(temp_df, x='FrameNumber', y="Distance_from_previous_position", title='Optitrack-Head Position Transition')
            # fig.title('Optitrack-SME Time Sync')
            fig.add_hline(y=distance_threshold, line_dash="dash", line_color="red")
            # fig.add_hline(y=MPIC_SME_sync_UB, line_dash="dash", line_color="red")

            fig.update_yaxes(range=[-1*distance_threshold, max(2*distance_threshold , temp_df.max()[1:].max())])
            # fig.show()
            fig_str_svg = pio.to_image(fig, format='svg', width=900).decode('utf-8')
            transition_count = (temp_df['Distance_from_previous_position'].__gt__(distance_threshold)).sum()
            validation_result['RigidBody_Position_Transition']['pct_position_transition'] = 100 * (transition_count / 2) /temp_df.shape[0]
            validation_result['RigidBody_Position_Transition']['count_position_transition'] = transition_count / 2
            validation_result['RigidBody_Position_Transition']['error'] = False
            validation_result['RigidBody_Position_Transition']['error_msg'] = None
            validation_result['RigidBody_Position_Transition']['plot'] = fig_str_svg
        except Exception as err:
            self.logger.log(f"Error occurred in __OT_HP_RigidBodyPosition_Validation.", logging.ERROR)
            self.logger.log(f"Error traceback : {traceback.format_exc()}.", logging.ERROR)
            validation_result['RigidBody_Position_Transition']['pct_position_transition'] = ''
            validation_result['RigidBody_Position_Transition']['count_position_transition'] = ''
            validation_result['RigidBody_Position_Transition']['error'] = True
            validation_result['RigidBody_Position_Transition']['error_msg'] = str(err)
            validation_result['RigidBody_Position_Transition']['plot'] = fig_str_svg
        return validation_result

if __name__ == '__main__':
    obj = GroundTruthValidation()
    df = pd.read_csv(r'C:\Users\YAMKOTA\Downloads\ValidationEngine\all_data.csv')

    obj.validate(df,None)
    print(obj.validation_result)

