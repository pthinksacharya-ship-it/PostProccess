import io
import traceback

from PyQt5.QtCore import *

import pandas as pd
# import validation_criteria
import plotly.express as px
import plotly.io as pio
from plotly.subplots import make_subplots
import plotly.graph_objects as go
from Tools.BIST_A.ValidationEngine import validation_criteria
import logging

logger = logging.getLogger(__name__)

class FrameConsistencyValidation(QObject):
    # Validation status signal
    # FAIL = 0
    # PASS = 1
    # ERROR = 2
    # RUNNING = 3
    validation_status = pyqtSignal(int)

    def __init__(self, logger):
        self.logger = logger
        self.validation_result = {'MPIC_FRAME_CONSISTENCY_VALIDATION': {'MPIC_Frame_Drops_Validation': {'MPIC_FRAME_NUMBER_DROP_COUNT': 'NOT APPLICABLE', 'MPIC_FRAME_NUMBER_DROPS_PERCENTAGE': 'NOT APPLICABLE', 'MPIC_SEQUENCE_NUMBER_DROP_COUNT' : 'NOT APPLICABLE', 'MPIC_SEQUENCE_NUMBER_DROP_PERCENTAGE' : 'NOT APPLICABLE', 'plot' : '<div>NOT APPLICABLE</div>', 'validation_status': 'NOT APPLICABLE'},
                                                                        'MPIC_Trigger_Validation' : {'MPIC_NON-UNIFORM_TRIGGER_COUNT': 'NOT APPLICABLE', 'MPIC_NON-UNIFORM_TRIGGER_PERCENTAGE': 'NOT APPLICABLE', 'plot' : '<div>NOT APPLICABLE</div>', 'validation_status': 'NOT APPLICABLE'}},
                                  'OPTI_FRAME_CONSISTENCY_VALIDATION': {'OPTI_Frame_Drops_Validation': {'OPTI_FRAME_NUMBER_DROP_COUNT': 'NOT APPLICABLE', 'OPTI_FRAME_NUMBER_DROPS_PERCENTAGE': 'NOT APPLICABLE', 'plot' : '<div>NOT APPLICABLE</div>', 'validation_status': 'NOT APPLICABLE'},
                                                                        'OPTI_Trigger_Validation': {'OPTI_NON-UNIFORM_TRIGGER_COUNT': 'NOT APPLICABLE', 'OPTI_NON-UNIFORM_TRIGGER_PERCENTAGE': 'NOT APPLICABLE', 'plot' : '<div>NOT APPLICABLE</div>', 'validation_status': 'NOT APPLICABLE'}},
                                  'KINECT_FRAME_CONSISTENCY_VALIDATION': {'KINECT_Frame_Drops_Validation': {'KINECT_FRAME_NUMBER_DROP_COUNT': 'NOT APPLICABLE', 'KINECT_FRAME_NUMBER_DROPS_PERCENTAGE': 'NOT APPLICABLE', 'plot': '<div>NOT APPLICABLE</div>', 'validation_status': 'NOT APPLICABLE'},
                                                                          'KINECT_Trigger_Validation': {'KINECT_NON-UNIFORM_TRIGGER_COUNT': 'NOT APPLICABLE', 'KINECT_NON-UNIFORM_TRIGGER_PERCENTAGE': 'NOT APPLICABLE', 'plot': '<div>NOT APPLICABLE</div>', 'validation_status': 'NOT APPLICABLE'}},
                                  'MPIC_FRAME_CONSISTENCY_VALIDATION_Tagged': {'MPIC_Frame_Drops_Validation': {'MPIC_FRAME_NUMBER_DROP_COUNT': 'NOT APPLICABLE','MPIC_FRAME_NUMBER_DROPS_PERCENTAGE': 'NOT APPLICABLE','MPIC_SEQUENCE_NUMBER_DROP_COUNT': 'NOT APPLICABLE','MPIC_SEQUENCE_NUMBER_DROP_PERCENTAGE': 'NOT APPLICABLE','validation_status': 'NOT APPLICABLE'},
                                                                               'MPIC_Trigger_Validation': {'MPIC_NON-UNIFORM_TRIGGER_COUNT': 'NOT APPLICABLE','MPIC_NON-UNIFORM_TRIGGER_PERCENTAGE': 'NOT APPLICABLE','validation_status': 'NOT APPLICABLE'}},
                                  'OPTI_FRAME_CONSISTENCY_VALIDATION_Tagged': {'OPTI_Frame_Drops_Validation': {'OPTI_FRAME_NUMBER_DROP_COUNT': 'NOT APPLICABLE','OPTI_FRAME_NUMBER_DROPS_PERCENTAGE': 'NOT APPLICABLE','validation_status': 'NOT APPLICABLE'},
                                                                               'OPTI_Trigger_Validation': {'OPTI_NON-UNIFORM_TRIGGER_COUNT': 'NOT APPLICABLE','OPTI_NON-UNIFORM_TRIGGER_PERCENTAGE': 'NOT APPLICABLE','validation_status': 'NOT APPLICABLE'}}

                                  }
        # self.validation_result_tagged = {'MPIC_FRAME_CONSISTENCY_VALIDATION_Tagged': {'MPIC_Frame_Drops_Validation': {'MPIC_FRAME_NUMBER_DROP_COUNT': 'NOT APPLICABLE', 'MPIC_FRAME_NUMBER_DROPS_PERCENTAGE': 'NOT APPLICABLE', 'MPIC_SEQUENCE_NUMBER_DROP_COUNT' : 'NOT APPLICABLE', 'MPIC_SEQUENCE_NUMBER_DROP_PERCENTAGE' : 'NOT APPLICABLE', 'validation_status': 'NOT APPLICABLE'},
        #                                                                 'MPIC_Trigger_Validation' : {'MPIC_NON-UNIFORM_TRIGGER_COUNT': 'NOT APPLICABLE', 'MPIC_NON-UNIFORM_TRIGGER_PERCENTAGE': 'NOT APPLICABLE', 'validation_status': 'NOT APPLICABLE'}},
        #                           'OPTI_FRAME_CONSISTENCY_VALIDATION_Tagged': {'OPTI_Frame_Drops_Validation': {'OPTI_FRAME_NUMBER_DROP_COUNT': 'NOT APPLICABLE', 'OPTI_FRAME_NUMBER_DROPS_PERCENTAGE': 'NOT APPLICABLE', 'validation_status': 'NOT APPLICABLE'},
        #                                                                 'OPTI_Trigger_Validation': {'OPTI_NON-UNIFORM_TRIGGER_COUNT': 'NOT APPLICABLE', 'OPTI_NON-UNIFORM_TRIGGER_PERCENTAGE': 'NOT APPLICABLE', 'validation_status': 'NOT APPLICABLE'}},
        #                           'KINECT_FRAME_CONSISTENCY_VALIDATION_Tagged': {'KINECT_Frame_Drops_Validation': {'KINECT_FRAME_NUMBER_DROP_COUNT': 'NOT APPLICABLE', 'KINECT_FRAME_NUMBER_DROPS_PERCENTAGE': 'NOT APPLICABLE', 'validation_status': 'NOT APPLICABLE'},
        #                                                                   'KINECT_Trigger_Validation': {'KINECT_NON-UNIFORM_TRIGGER_COUNT': 'NOT APPLICABLE', 'KINECT_NON-UNIFORM_TRIGGER_PERCENTAGE': 'NOT APPLICABLE', 'validation_status': 'NOT APPLICABLE'}}}

    def validate(self, df, data, camera_connection_status, generate_tagged_info_data, recording_intervals):
        logger.info("Frame Consistency Validation started")
        self.pause_resume_enabled = True
        if len(recording_intervals)==0:
            self.pause_resume_enabled = False
        self.recorded_segments = recording_intervals
        self.expected_drops = []
        for index in range(1, len(recording_intervals)):
            prev, next = recording_intervals[index-1], recording_intervals[index]
            self.expected_drops.append([next[0], prev[1]])

        #print('dkd666', self.expected_drops)

        self.to_generate_tagged_info_report = generate_tagged_info_data
        if self.to_generate_tagged_info_report:
            df['tagged_data'] = self.get_tagged_data_column(df['POI_Name'])
        if camera_connection_status['MPIC']:
            self.validation_result['MPIC_FRAME_CONSISTENCY_VALIDATION'] = self.__MPIC_Frame_Drop_validation(df, data, generate_tagged_info_data)
            self.validation_result['MPIC_FRAME_CONSISTENCY_VALIDATION'].update(self.__MPIC_uniform_trigger_validation(df, data))
            if generate_tagged_info_data:
                self.validation_result['MPIC_FRAME_CONSISTENCY_VALIDATION_Tagged'] = self.__MPIC_Frame_Drop_validation_tagged(df,data)
                self.validation_result['MPIC_FRAME_CONSISTENCY_VALIDATION_Tagged'].update(self.__MPIC_uniform_trigger_validation_tagged(df, data))

        if camera_connection_status['OptiTrack']:
            self.validation_result['OPTI_FRAME_CONSISTENCY_VALIDATION'] = self.__OptiTrack_Frame_Drop_Validation(df, data)
            self.validation_result['OPTI_FRAME_CONSISTENCY_VALIDATION'].update(self.__OptiTrack_Uniform_Trigger_Validation(df, data))
            if generate_tagged_info_data:
                self.validation_result['OPTI_FRAME_CONSISTENCY_VALIDATION_Tagged'] = self.__OptiTrack_Frame_Drop_Validation_tagged(df,data)
                self.validation_result['OPTI_FRAME_CONSISTENCY_VALIDATION_Tagged'].update(self.__OptiTrack_Uniform_Trigger_Validation_tagged(df, data))
        if camera_connection_status['Kinect']:
            self.validation_result['KINECT_FRAME_CONSISTENCY_VALIDATION'] = self.__Kinect_Frame_Drop_Validation(df,data)
            self.validation_result['KINECT_FRAME_CONSISTENCY_VALIDATION'].update(self.__Kinect_Uniform_Trigger_Validation(df,data))
        logger.info("Frame Consistency Validation Completed")
        return self.validation_result

    def get_tagged_data_column(self,ts_series: pd.Series):
        tagged_frame = [0 for i in range(len(ts_series))]
        if self.to_generate_tagged_info_report:
            for x in range(len(ts_series)):
                if str(ts_series[x]) != 'nan':
                    tagged_frame[x] = 1
                else:
                    tagged_frame[x] = 0
        return pd.Series(tagged_frame).astype(int)

    def __MPIC_Frame_Drop_validation(self, df, data, generate_tagged_info_data):
        validation_result = {'MPIC_Frame_Drops_Validation': {}}
        fig_str_svg = '<div></div>'
        try:
            filtered_data = df[['frameNumber', 'SequenceNumber']].copy(deep=True)
            filtered_data = self.__filter_data__(filtered_data, 'frameNumber')
            if self.to_generate_tagged_info_report:
                filtered_data['tagged_data'] = df['tagged_data'].copy(deep=True)
            response_data = self.calculate_frame_drop(filtered_data, 'MPIC', True, remove_frame_number_col=False)
            fig = response_data[0]
            fig_str_html = pio.to_html(fig, include_plotlyjs=True, full_html=False)
            fig_str_svg = pio.to_image(fig, format='svg', width=900).decode()

            drop_flag_list = response_data[1]
            validation_result['MPIC_Frame_Drops_Validation']['MPIC_FRAME_NUMBER_DROP_COUNT'] = sum(drop_flag_list[0])
            validation_result['MPIC_Frame_Drops_Validation']['MPIC_FRAME_NUMBER_DROPS_PERCENTAGE'] = float(round(float(sum(drop_flag_list[0]) / len(drop_flag_list[0]) * 100), 2))
            validation_result['MPIC_Frame_Drops_Validation']['MPIC_SEQUENCE_NUMBER_DROP_COUNT'] = sum(drop_flag_list[1])
            validation_result['MPIC_Frame_Drops_Validation']['MPIC_SEQUENCE_NUMBER_DROP_PERCENTAGE'] = sum(drop_flag_list[1]) / len(drop_flag_list[1]) * 100
            validation_result['MPIC_Frame_Drops_Validation']['error'] = False
            validation_result['MPIC_Frame_Drops_Validation']['error_msg'] = None
            validation_result['MPIC_Frame_Drops_Validation']['plot'] = fig_str_svg

        except Exception as err:
            self.logger.log(f"Error occurred in __MPIC_Frame_Drop_validation.", logging.ERROR)
            self.logger.log(f"Error traceback : {traceback.format_exc()}.", logging.ERROR)
            validation_result['MPIC_Frame_Drops_Validation']['MPIC_FRAME_NUMBER_DROP_COUNT'] = ''
            validation_result['MPIC_Frame_Drops_Validation']['MPIC_FRAME_NUMBER_DROPS_PERCENTAGE'] = ''
            validation_result['MPIC_Frame_Drops_Validation']['MPIC_SEQUENCE_NUMBER_DROP_COUNT'] =''
            validation_result['MPIC_Frame_Drops_Validation']['MPIC_SEQUENCE_NUMBER_DROP_PERCENTAGE'] = ''
            validation_result['MPIC_Frame_Drops_Validation']['error'] = True
            validation_result['MPIC_Frame_Drops_Validation']['error_msg'] = str(err)
            validation_result['MPIC_Frame_Drops_Validation']['plot'] = fig_str_svg
        return validation_result

    def __MPIC_Frame_Drop_validation_tagged(self,df, data):
        validation_result = {'MPIC_Frame_Drops_Validation': {}}
        try:
            temp_df = df.copy()
            temp_df['POI_Name'] = temp_df['POI_Name'].astype(str)
            temp_df2 = temp_df[temp_df['POI_Name'] != 'nan']
            filtered_data = temp_df2[['frameNumber', 'SequenceNumber']].copy(deep=True)
            filtered_data = self.__filter_data__(filtered_data, 'frameNumber')
            if self.to_generate_tagged_info_report:
                filtered_data['tagged_data'] = df['tagged_data'].copy(deep=True)
            response_data = self.calculate_frame_drop(filtered_data, 'MPIC', False, remove_frame_number_col=False)
            drop_flag_list = response_data[1]
            validation_result['MPIC_Frame_Drops_Validation']['MPIC_FRAME_NUMBER_DROP_COUNT'] = sum(drop_flag_list[0])
            validation_result['MPIC_Frame_Drops_Validation']['MPIC_FRAME_NUMBER_DROPS_PERCENTAGE'] = float(round(float(sum(drop_flag_list[0]) / len(drop_flag_list[0]) * 100), 2))
            validation_result['MPIC_Frame_Drops_Validation']['MPIC_SEQUENCE_NUMBER_DROP_COUNT'] = sum(drop_flag_list[1])
            validation_result['MPIC_Frame_Drops_Validation']['MPIC_SEQUENCE_NUMBER_DROP_PERCENTAGE'] = sum(drop_flag_list[1]) / len(drop_flag_list[1]) * 100
            validation_result['MPIC_Frame_Drops_Validation']['error'] = False
            validation_result['MPIC_Frame_Drops_Validation']['error_msg'] = None

        except Exception as err:
            self.logger.log(f"Error occurred in __MPIC_Frame_Drop_validation_tagged.", logging.ERROR)
            self.logger.log(f"Error traceback : {traceback.format_exc()}.", logging.ERROR)
            validation_result['MPIC_Frame_Drops_Validation']['MPIC_FRAME_NUMBER_DROP_COUNT'] = ''
            validation_result['MPIC_Frame_Drops_Validation']['MPIC_FRAME_NUMBER_DROPS_PERCENTAGE'] = ''
            validation_result['MPIC_Frame_Drops_Validation']['MPIC_SEQUENCE_NUMBER_DROP_COUNT'] =''
            validation_result['MPIC_Frame_Drops_Validation']['MPIC_SEQUENCE_NUMBER_DROP_PERCENTAGE'] = ''
            validation_result['MPIC_Frame_Drops_Validation']['error'] = True
            validation_result['MPIC_Frame_Drops_Validation']['error_msg'] = str(err)

        return validation_result




    def __MPIC_uniform_trigger_validation(self, df, data):
        validation_result = {'MPIC_Trigger_Validation': {}}
        fig_str_svg = '<div></div>'
        try:
            filtered_data = df[['frameNumber', 'timestamp']].copy(deep=True)
            filtered_data = self.__filter_data__(filtered_data, 'frameNumber')
            if self.to_generate_tagged_info_report:
                filtered_data['tagged_data'] = df['tagged_data'].copy(deep=True)
            filtered_data['intermediate_consecutive_timestamp_diff'] = filtered_data['timestamp'].diff(periods=1)/10**6
            filtered_data['consecutive_frame_diff'] = filtered_data['frameNumber'].diff(periods=1)
            filtered_data['consecutive_timestamp_diff'] = filtered_data['intermediate_consecutive_timestamp_diff']/filtered_data['consecutive_frame_diff']

            Consistency_LB = validation_criteria.frame_consistency_validation_criteria['MPIC_Frame_Consistency_Validation_criteria'][0]['consistency_bound'][0]
            Consistency_UB = validation_criteria.frame_consistency_validation_criteria['MPIC_Frame_Consistency_Validation_criteria'][0]['consistency_bound'][1]

            count_out_of_bounds_consistency = len(filtered_data) - filtered_data[filtered_data['consecutive_timestamp_diff'].between(Consistency_LB, Consistency_UB)]['frameNumber'].count()
            pct_out_of_bounds_consistency = 100 * (len(filtered_data) - filtered_data[filtered_data['consecutive_timestamp_diff'].between(Consistency_LB, Consistency_UB)]['frameNumber'].count()) / len(filtered_data)
            if self.to_generate_tagged_info_report:
                fig = make_subplots(rows=2, cols=1)
                if self.pause_resume_enabled:
                    # pause-resume enabled, hence draw each segment seperately
                    for item in self.recorded_segments:
                        temp_filtered_data = filtered_data.loc[filtered_data['frameNumber'].between(item[0], item[1])]
                        fig.add_trace(
                            go.Scatter(x=temp_filtered_data['frameNumber'], y=temp_filtered_data['consecutive_timestamp_diff']),
                            row=1, col=1)
                else:
                    # pause resume not enabled, draw 1 line
                    fig.add_trace(
                        go.Scatter(x=filtered_data['frameNumber'],
                                   y=filtered_data['consecutive_timestamp_diff']),
                        row=1, col=1)
                fig.update_traces(line_color='#0000ff',
                                  xaxis_title="frame number",
                                  yaxis_title="consecutive timestamp difference",
                                  layout_showlegend=False)
                #fig.add_trace(go.Scatter(x=filtered_data['frameNumber'], y=filtered_data['consecutive_timestamp_diff']), row=1, col=1)
                fig.update_layout(xaxis_title='FrameNumber', yaxis_title='consecutive_timestamp_diff')
                fig.add_hline(y=Consistency_LB, line_dash="dash", line_color="red")
                fig.add_hline(y=Consistency_UB, line_dash="dash", line_color="red")
                fig.add_trace(go.Scatter(x=df['frameNumber'], y=df['tagged_data']), row=2, col=1)
                fig.update_layout(height=800, width=900, title_text='MPIC Consistent Trigger Validation')

            else:
                fig = make_subplots(rows=1, cols=1)
                if self.pause_resume_enabled:
                    for item in self.recorded_segments:
                        temp_filtered_data = filtered_data.loc[filtered_data['frameNumber'].between(item[0], item[1])]
                        fig.add_trace(
                            go.Scatter(x=temp_filtered_data['frameNumber'], y=temp_filtered_data['consecutive_timestamp_diff']),
                            row=1, col=1)
                else:
                    fig.add_trace(
                        go.Scatter(x=filtered_data['frameNumber'],
                                   y=filtered_data['consecutive_timestamp_diff']),
                        row=1, col=1)
                fig.update_traces(line_color='#0000ff')
                fig.update(layout_showlegend=False)
                    #fig = px.line(temp_filtered_data, x='frameNumber', y="consecutive_timestamp_diff", title='MPIC Consistent Trigger Validation')
                fig.add_hline(y=Consistency_LB, line_dash="dash", line_color="red")
                fig.add_hline(y=Consistency_UB, line_dash="dash", line_color="red")
            fig_str_html = pio.to_html(fig, include_plotlyjs=True, full_html=False)
            fig_str_svg = pio.to_image(fig, format='svg', width=900).decode()

            validation_result['MPIC_Trigger_Validation']['MPIC_NON-UNIFORM_TRIGGER_COUNT'] = count_out_of_bounds_consistency
            validation_result['MPIC_Trigger_Validation']['MPIC_NON-UNIFORM_TRIGGER_PERCENTAGE'] = round(pct_out_of_bounds_consistency, 3)
            validation_result['MPIC_Trigger_Validation']['error'] = False
            validation_result['MPIC_Trigger_Validation']['error_msg'] = None
            validation_result['MPIC_Trigger_Validation']['plot'] = fig_str_svg
        except Exception as err:
            self.logger.log(f"Error occurred in __MPIC_uniform_trigger_validation.", logging.ERROR)
            self.logger.log(f"Error traceback : {traceback.format_exc()}.", logging.ERROR)
            validation_result['MPIC_Trigger_Validation']['MPIC_NON-UNIFORM_TRIGGER_COUNT'] = ''
            validation_result['MPIC_Trigger_Validation']['MPIC_NON-UNIFORM_TRIGGER_PERCENTAGE'] = ''
            validation_result['MPIC_Trigger_Validation']['error'] = True
            validation_result['MPIC_Trigger_Validation']['error_msg'] = str(err)
            validation_result['MPIC_Trigger_Validation']['plot'] = fig_str_svg
        return validation_result

    def __MPIC_uniform_trigger_validation_tagged(self, df, data):
        validation_result = {'MPIC_Trigger_Validation': {}}
        try:
            temp_df = df.copy()
            temp_df['POI_Name'] = temp_df['POI_Name'].astype(str)
            temp_df2 = temp_df[temp_df['POI_Name'] != 'nan']
            filtered_data = temp_df2[['frameNumber', 'timestamp']].copy(deep=True)
            filtered_data = self.__filter_data__(filtered_data, 'frameNumber')
            filtered_data['intermediate_consecutive_timestamp_diff'] = filtered_data['timestamp'].diff(periods=1) / 10 ** 6
            filtered_data['consecutive_frame_diff'] = filtered_data['frameNumber'].diff(periods=1)
            filtered_data['consecutive_timestamp_diff'] = filtered_data['intermediate_consecutive_timestamp_diff'] / filtered_data['consecutive_frame_diff']

            Consistency_LB = validation_criteria.frame_consistency_validation_criteria['MPIC_Frame_Consistency_Validation_criteria'][0]['consistency_bound'][0]
            Consistency_UB = validation_criteria.frame_consistency_validation_criteria['MPIC_Frame_Consistency_Validation_criteria'][0]['consistency_bound'][1]

            count_out_of_bounds_consistency = len(filtered_data) - filtered_data[filtered_data['consecutive_timestamp_diff'].between(Consistency_LB, Consistency_UB)]['frameNumber'].count()
            pct_out_of_bounds_consistency = 100 * (len(filtered_data) - filtered_data[filtered_data['consecutive_timestamp_diff'].between(Consistency_LB, Consistency_UB)]['frameNumber'].count()) / len(filtered_data)

            validation_result['MPIC_Trigger_Validation']['MPIC_NON-UNIFORM_TRIGGER_COUNT'] = count_out_of_bounds_consistency
            validation_result['MPIC_Trigger_Validation']['MPIC_NON-UNIFORM_TRIGGER_PERCENTAGE'] = round(pct_out_of_bounds_consistency, 3)
            validation_result['MPIC_Trigger_Validation']['error'] = False
            validation_result['MPIC_Trigger_Validation']['error_msg'] = None

        except Exception as err:
            self.logger.log(f"Error occurred in __MPIC_uniform_trigger_validation_tagged.", logging.ERROR)
            self.logger.log(f"Error traceback : {traceback.format_exc()}.", logging.ERROR)
            validation_result['MPIC_Trigger_Validation']['MPIC_NON-UNIFORM_TRIGGER_COUNT'] = ''
            validation_result['MPIC_Trigger_Validation']['MPIC_NON-UNIFORM_TRIGGER_PERCENTAGE'] = ''
            validation_result['MPIC_Trigger_Validation']['error'] = True
            validation_result['MPIC_Trigger_Validation']['error_msg'] = str(err)

        return validation_result



    def __OptiTrack_Frame_Drop_Validation(self, df, data):
        validation_result = {'OPTI_Frame_Drops_Validation': {}}
        fig_str_svg = '<div></div>'
        # try:
        filtered_data = df[['frameNumber', 'sOptiTrack.FrameNumber']].copy(deep=True)
        filtered_data = self.__filter_data__(filtered_data, 'sOptiTrack.FrameNumber')
        if self.to_generate_tagged_info_report:
            filtered_data['tagged_data'] = df['tagged_data'].copy(deep=True)
        response_data = self.calculate_frame_drop(filtered_data, 'OPTI', True, remove_frame_number_col=True)
        fig = response_data[0]
        fig_str_html = pio.to_html(fig, include_plotlyjs=True, full_html=False)
        fig_str_svg = pio.to_image(fig, format='svg', width=900).decode()

        drop_flag_list = response_data[1]

        validation_result['OPTI_Frame_Drops_Validation']['OPTI_FRAME_NUMBER_DROP_COUNT'] = sum(drop_flag_list[0])
        validation_result['OPTI_Frame_Drops_Validation']['OPTI_FRAME_NUMBER_DROPS_PERCENTAGE'] = float(round(float(sum(drop_flag_list[0]) / len(drop_flag_list[0]) * 100), 2))
        validation_result['OPTI_Frame_Drops_Validation']['error'] = False
        validation_result['OPTI_Frame_Drops_Validation']['error_msg'] = None
        validation_result['OPTI_Frame_Drops_Validation']['plot'] = fig_str_svg

        # except Exception as err:
        #     validation_result['OPTI_Frame_Drops_Validation']['OPTI_FRAME_NUMBER_DROP_COUNT'] = ''
        #     validation_result['OPTI_Frame_Drops_Validation']['OPTI_FRAME_NUMBER_DROPS_PERCENTAGE'] = ''
        #     validation_result['OPTI_Frame_Drops_Validation']['error'] = True
        #     validation_result['OPTI_Frame_Drops_Validation']['error_msg'] = str(err)
        #     validation_result['OPTI_Frame_Drops_Validation']['plot'] = fig_str_svg
        return validation_result

    def __OptiTrack_Frame_Drop_Validation_tagged(self, df, data):
        validation_result = {'OPTI_Frame_Drops_Validation': {}}
        try:
            temp_df = df.copy()
            temp_df['POI_Name'] = temp_df['POI_Name'].astype(str)
            temp_df2 = temp_df[temp_df['POI_Name'] != 'nan']
            filtered_data = temp_df2[['frameNumber', 'sOptiTrack.FrameNumber']].copy(deep=True)
            filtered_data = self.__filter_data__(filtered_data, 'sOptiTrack.FrameNumber')
            response_data = self.calculate_frame_drop(filtered_data, 'OPTI', False, remove_frame_number_col=True)

            drop_flag_list = response_data[1]

            validation_result['OPTI_Frame_Drops_Validation']['OPTI_FRAME_NUMBER_DROP_COUNT'] = sum(drop_flag_list[0])
            validation_result['OPTI_Frame_Drops_Validation']['OPTI_FRAME_NUMBER_DROPS_PERCENTAGE'] = float(
                round(float(sum(drop_flag_list[0]) / len(drop_flag_list[0]) * 100), 2))
            validation_result['OPTI_Frame_Drops_Validation']['error'] = False
            validation_result['OPTI_Frame_Drops_Validation']['error_msg'] = None
        except Exception as err:
            self.logger.log(f"Error occurred in __OptiTrack_Frame_Drop_Validation_tagged.", logging.ERROR)
            self.logger.log(f"Error traceback : {traceback.format_exc()}.", logging.ERROR)
            validation_result['OPTI_Frame_Drops_Validation']['OPTI_FRAME_NUMBER_DROP_COUNT'] = ''
            validation_result['OPTI_Frame_Drops_Validation']['OPTI_FRAME_NUMBER_DROPS_PERCENTAGE'] = ''
            validation_result['OPTI_Frame_Drops_Validation']['error'] = True
            validation_result['OPTI_Frame_Drops_Validation']['error_msg'] = str(err)

        return validation_result


    def __OptiTrack_Uniform_Trigger_Validation(self,df, data):
        validation_result = {'OPTI_Trigger_Validation': {}}
        fig_str_svg = '<div></div>'
        # try:
        filtered_data = df[['frameNumber', 'sOptiTrack.FrameNumber','sOptiTrack.Timestamp']].copy(deep=True)
        # filtered_data['sOptiTrack.Timestamp'] = filtered_data['Interpolated_TimeStamp']
        filtered_data['sOptiTrack.Timestamp'] = filtered_data['sOptiTrack.Timestamp'].astype('float64')
        filtered_data = self.__filter_data__(filtered_data, 'sOptiTrack.FrameNumber')
        filtered_data['intermediate_consecutive_timestamp_diff'] = filtered_data['sOptiTrack.Timestamp'].diff(periods=1) / 10 ** 6
        filtered_data['consecutive_frame_diff'] = filtered_data['sOptiTrack.FrameNumber'].diff(periods=1)
        filtered_data['consecutive_timestamp_diff'] = filtered_data['intermediate_consecutive_timestamp_diff'] / \
                                                      filtered_data['consecutive_frame_diff']


        Consistency_LB = validation_criteria.frame_consistency_validation_criteria['OptiTrack_Frame_Consistency_Validation_criteria'][0]['consistency_bound'][0]
        Consistency_UB = validation_criteria.frame_consistency_validation_criteria['OptiTrack_Frame_Consistency_Validation_criteria'][0]['consistency_bound'][1]

        count_out_of_bounds_consistency = len(filtered_data) - filtered_data[filtered_data['consecutive_timestamp_diff'].between(Consistency_LB, Consistency_UB)]['sOptiTrack.FrameNumber'].count()
        pct_out_of_bounds_consistency = 100 * (len(filtered_data) - filtered_data[filtered_data['consecutive_timestamp_diff'].between(Consistency_LB, Consistency_UB)]['sOptiTrack.FrameNumber'].count()) / len(filtered_data)
        #print(Consistency_LB, Consistency_UB, count_out_of_bounds_consistency, pct_out_of_bounds_consistency)
        # fig = px.line(filtered_data, x='sOptiTrack.FrameNumber', y="consecutive_timestamp_diff", title='OptiTrack Consistent Trigger Validation')
        if self.to_generate_tagged_info_report:
            fig = make_subplots(rows=2, cols=1)
            if self.pause_resume_enabled:
                for item in self.recorded_segments:
                    temp_filtered_data = filtered_data.loc[filtered_data['frameNumber'].between(item[0], item[1])]
                    fig.add_trace(
                        go.Scatter(x=temp_filtered_data['sOptiTrack.FrameNumber'], y=temp_filtered_data['consecutive_timestamp_diff']),
                        row=1, col=1)
            else:
                fig.add_trace(
                    go.Scatter(x=filtered_data['sOptiTrack.FrameNumber'],
                               y=filtered_data['consecutive_timestamp_diff']),
                               row=1, col=1)
            fig.update_traces(line_color='#0000ff')
            fig.update(xaxis_title="frame number",
                       yaxis_title="consecutive timestamp difference",
                       layout_showlegend=False)
            #fig.add_trace(go.Scatter(x=filtered_data['sOptiTrack.FrameNumber'], y=filtered_data['consecutive_timestamp_diff']),row=1, col=1)
            fig.update_layout(xaxis_title='OptiTrack FrameNumber', yaxis_title='consecutive_timestamp_diff')
            fig.add_hline(y=Consistency_LB, line_dash="dash", line_color="red")
            fig.add_hline(y=Consistency_UB, line_dash="dash", line_color="red")
            fig.add_trace(go.Scatter(x=df['sOptiTrack.FrameNumber'], y=df['tagged_data']), row=2, col=1)
            fig.update_layout(height=800, width=900, title_text='OptiTrack Consistent Trigger Validation')
        else:
            #fig = px.line(filtered_data, x='sOptiTrack.FrameNumber', y="consecutive_timestamp_diff",title='OptiTrack Consistent Trigger Validation')
            fig = make_subplots(rows=1, cols=1)
            if self.pause_resume_enabled:
                for item in self.recorded_segments:
                    temp_filtered_data = filtered_data.loc[filtered_data['frameNumber'].between(item[0], item[1])]
                    fig.add_trace(
                        go.Scatter(x=temp_filtered_data['sOptiTrack.FrameNumber'],
                                   y=temp_filtered_data['consecutive_timestamp_diff']),
                        row=1, col=1)
            else:
                fig.add_trace(
                    go.Scatter(x=filtered_data['sOptiTrack.FrameNumber'],
                               y=filtered_data['consecutive_timestamp_diff']),
                    row=1, col=1)
            fig.update_traces(line_color='#0000ff')
            fig.update(layout_showlegend=False)
            fig.add_hline(y=Consistency_LB, line_dash="dash", line_color="red")
            fig.add_hline(y=Consistency_UB, line_dash="dash", line_color="red")
        fig_str_html = pio.to_html(fig, include_plotlyjs=True, full_html=False)
        fig_str_svg = pio.to_image(fig, format='svg', width=900).decode()

        validation_result['OPTI_Trigger_Validation']['OPTI_NON-UNIFORM_TRIGGER_COUNT'] = count_out_of_bounds_consistency
        validation_result['OPTI_Trigger_Validation']['OPTI_NON-UNIFORM_TRIGGER_PERCENTAGE'] = pct_out_of_bounds_consistency
        validation_result['OPTI_Trigger_Validation']['error'] = False
        validation_result['OPTI_Trigger_Validation']['error_msg'] = None
        validation_result['OPTI_Trigger_Validation']['plot'] = fig_str_svg

        # except Exception as err:
        #     validation_result['OPTI_Trigger_Validation']['OPTI_NON-UNIFORM_TRIGGER_COUNT'] = ''
        #     validation_result['OPTI_Trigger_Validation']['OPTI_NON-UNIFORM_TRIGGER_PERCENTAGE'] = ''
        #     validation_result['OPTI_Trigger_Validation']['error'] = True
        #     validation_result['OPTI_Trigger_Validation']['error_msg'] = str(err)
        #     #print(validation_result['OPTI_Trigger_Validation'])
        #     validation_result['OPTI_Trigger_Validation']['plot'] = fig_str_svg

        return validation_result

    def __OptiTrack_Uniform_Trigger_Validation_tagged(self,df,data):
        validation_result = {'OPTI_Trigger_Validation': {}}
        try:
            temp_df = df.copy()
            temp_df['POI_Name'] = temp_df['POI_Name'].astype(str)
            temp_df2 = temp_df[temp_df['POI_Name'] != 'nan']
            filtered_data = temp_df2[['sOptiTrack.FrameNumber', 'Interpolated_TimeStamp']].copy(deep=True)
            filtered_data['sOptiTrack.Timestamp'] = filtered_data['Interpolated_TimeStamp']
            filtered_data['sOptiTrack.Timestamp'] = filtered_data['sOptiTrack.Timestamp'].astype('float64')
            filtered_data = self.__filter_data__(filtered_data, 'sOptiTrack.FrameNumber')
            filtered_data['intermediate_consecutive_timestamp_diff'] = filtered_data['sOptiTrack.Timestamp'].diff(
                periods=1) / 10 ** 6
            filtered_data['consecutive_frame_diff'] = filtered_data['sOptiTrack.FrameNumber'].diff(periods=1)
            filtered_data['consecutive_timestamp_diff'] = filtered_data['intermediate_consecutive_timestamp_diff'] / \
                                                          filtered_data['consecutive_frame_diff']

            Consistency_LB = validation_criteria.frame_consistency_validation_criteria['OptiTrack_Frame_Consistency_Validation_criteria'][0]['consistency_bound'][0]
            Consistency_UB = validation_criteria.frame_consistency_validation_criteria['OptiTrack_Frame_Consistency_Validation_criteria'][0]['consistency_bound'][1]

            count_out_of_bounds_consistency = len(filtered_data) - filtered_data[filtered_data['consecutive_timestamp_diff'].between(Consistency_LB, Consistency_UB)]['sOptiTrack.FrameNumber'].count()
            pct_out_of_bounds_consistency = 100 * (len(filtered_data) - filtered_data[filtered_data['consecutive_timestamp_diff'].between(Consistency_LB, Consistency_UB)]['sOptiTrack.FrameNumber'].count()) / len(filtered_data)

            validation_result['OPTI_Trigger_Validation']['OPTI_NON-UNIFORM_TRIGGER_COUNT'] = count_out_of_bounds_consistency
            validation_result['OPTI_Trigger_Validation']['OPTI_NON-UNIFORM_TRIGGER_PERCENTAGE'] = pct_out_of_bounds_consistency
            validation_result['OPTI_Trigger_Validation']['error'] = False
            validation_result['OPTI_Trigger_Validation']['error_msg'] = None

        except Exception as err:
            self.logger.log(f"Error occurred in __OptiTrack_Uniform_Trigger_Validation_tagged.", logging.ERROR)
            self.logger.log(f"Error traceback : {traceback.format_exc()}.", logging.ERROR)
            validation_result['OPTI_Trigger_Validation']['OPTI_NON-UNIFORM_TRIGGER_COUNT'] = ''
            validation_result['OPTI_Trigger_Validation']['OPTI_NON-UNIFORM_TRIGGER_PERCENTAGE'] = ''
            validation_result['OPTI_Trigger_Validation']['error'] = True
            validation_result['OPTI_Trigger_Validation']['error_msg'] = str(err)

        return validation_result



    def __Kinect_Frame_Drop_Validation(self, df, data):
        validation_result = {'KINECT_Frame_Drops_Validation': {}}
        fig_str_svg = '<div></div>'
        #add the try block here
        try:
            filtered_data = df[['frameNumber', 'Kinect_frameNumber']].copy(deep=True)
            filtered_data['Kinect_frameNumber'] = filtered_data['Kinect_frameNumber'].astype('float64')
            filtered_data = self.__filter_data__(filtered_data, 'Kinect_frameNumber')
            response_data = self.calculate_frame_drop(filtered_data, 'KINECT', True, remove_frame_number_col=True)
            fig = response_data[0]
            fig_str_html = pio.to_html(fig, include_plotlyjs=True, full_html=False)
            fig_str_svg = pio.to_image(fig, format='svg', width=900).decode()

            drop_flag_list = response_data[1]

            validation_result['KINECT_Frame_Drops_Validation']['KINECT_FRAME_NUMBER_DROP_COUNT'] = sum(drop_flag_list[0])
            validation_result['KINECT_Frame_Drops_Validation']['KINECT_FRAME_NUMBER_DROPS_PERCENTAGE'] = float(round(float(sum(drop_flag_list[0]) / len(drop_flag_list[0]) * 100), 2))
            validation_result['KINECT_Frame_Drops_Validation']['error'] = False
            validation_result['KINECT_Frame_Drops_Validation']['error_msg'] = None
            validation_result['KINECT_Frame_Drops_Validation']['plot'] = fig_str_svg

        except Exception as err:
            self.logger.log(f"Error occurred in __Kinect_Frame_Drop_Validation.", logging.ERROR)
            self.logger.log(f"Error traceback : {traceback.format_exc()}.", logging.ERROR)
            validation_result['KINECT_Frame_Drops_Validation']['KINECT_FRAME_NUMBER_DROP_COUNT'] = ''
            validation_result['KINECT_Frame_Drops_Validation']['KINECT_FRAME_NUMBER_DROPS_PERCENTAGE'] = ''
            validation_result['KINECT_Frame_Drops_Validation']['error'] = True
            validation_result['KINECT_Frame_Drops_Validation']['error_msg'] = str(err)
            validation_result['KINECT_Frame_Drops_Validation']['plot'] = fig_str_svg
        return validation_result


    def __Kinect_Uniform_Trigger_Validation(self, df, data):
        validation_result = {'KINECT_Trigger_Validation': {}}
        fig_str_svg = '<div></div>'
        try:
            filtered_data = df[['Kinect_frameNumber', 'Kinect_timestamp']].copy(deep=True)
            # filtered_data['Kinect_timestamp'] = filtered_data['Interpolated_TimeStamp']
            filtered_data['Kinect_frameNumber'] = filtered_data['Kinect_frameNumber'].astype('float64')
            filtered_data = self.__filter_data__(filtered_data, 'Kinect_frameNumber')

            filtered_data['intermediate_consecutive_timestamp_diff'] = filtered_data['Kinect_timestamp'].diff(periods=1) / 10 ** 6
            filtered_data['consecutive_frame_diff'] = filtered_data['Kinect_frameNumber'].diff(periods=1)
            filtered_data['consecutive_timestamp_diff'] = filtered_data['intermediate_consecutive_timestamp_diff'] / filtered_data['consecutive_frame_diff']
            Consistency_LB = validation_criteria.frame_consistency_validation_criteria['Kinect_Frame_Consistency_Validation_criteria'][0]['consistency_bound'][0]
            Consistency_UB = validation_criteria.frame_consistency_validation_criteria['Kinect_Frame_Consistency_Validation_criteria'][0]['consistency_bound'][1]

            count_out_of_bounds_consistency = len(filtered_data) - filtered_data[
                filtered_data['consecutive_timestamp_diff'].between(Consistency_LB, Consistency_UB)]['Kinect_frameNumber'].count()
            pct_out_of_bounds_consistency = 100 * (len(filtered_data) - filtered_data[
                filtered_data['consecutive_timestamp_diff'].between(Consistency_LB, Consistency_UB)][
                'Kinect_frameNumber'].count()) / len(filtered_data)

            fig = px.line(filtered_data, x='Kinect_frameNumber', y="consecutive_timestamp_diff",
                          title='KINECT Consistent Trigger Validation')
            fig.add_hline(y=Consistency_LB, line_dash="dash", line_color="red")
            fig.add_hline(y=Consistency_UB, line_dash="dash", line_color="red")
            fig_str_html = pio.to_html(fig, include_plotlyjs=True, full_html=False)
            fig_str_svg = pio.to_image(fig, format='svg', width=900).decode()

            validation_result['KINECT_Trigger_Validation']['KINECT_NON-UNIFORM_TRIGGER_COUNT'] = count_out_of_bounds_consistency
            validation_result['KINECT_Trigger_Validation']['KINECT_NON-UNIFORM_TRIGGER_PERCENTAGE'] = round(pct_out_of_bounds_consistency, 3)
            validation_result['KINECT_Trigger_Validation']['error'] = False
            validation_result['KINECT_Trigger_Validation']['error_msg'] = None
            validation_result['KINECT_Trigger_Validation']['plot'] = fig_str_svg
        except Exception as err:
            self.logger.log(f"Error occurred in __Kinect_Uniform_Trigger_Validation.", logging.ERROR)
            self.logger.log(f"Error traceback : {traceback.format_exc()}.", logging.ERROR)
            validation_result['KINECT_Trigger_Validation']['KINECT_NON-UNIFORM_TRIGGER_COUNT'] = ''
            validation_result['KINECT_Trigger_Validation']['KINECT_NON-UNIFORM_TRIGGER_PERCENTAGE'] = ''
            validation_result['KINECT_Trigger_Validation']['error'] = True
            validation_result['KINECT_Trigger_Validation']['error_msg'] = str(err)
            validation_result['KINECT_Trigger_Validation']['plot'] = fig_str_svg

        return validation_result



    def __filter_data__(self, df, col):
        # print('---', df.shape, col)
        df.dropna(subset=[col], inplace=True)
        # print('++++', df.shape)
        df.sort_values(by=[col], inplace=True)
        df.reset_index(inplace=True)
        df = df.drop('index', axis=1)
        # print(df.values)
        return df

    def calculate_frame_drop(self, df , flag, generate_graph, remove_frame_number_col = False):
        print(self.expected_drops)
        temp_df = df.copy()
        if remove_frame_number_col:
            df = df.drop('frameNumber', axis=1)
        drop_flag_list = [[0 for j in range(len(df) - 1)] for i in range(len(df.columns))]
        frame_drops = [[0 for j in range(len(df) - 1)] for i in range(len(df.columns))]
        for col_idx in range(len(df.columns)):
            col_name = df.columns[col_idx]
            for idx in range(len(df) - 1):
                frame_list = temp_df[temp_df[col_name].isin([df.iloc[idx, col_idx], df.iloc[idx + 1, col_idx]])]['frameNumber'].values.tolist()
                frame_list.reverse()
                diff = df.iloc[idx + 1, col_idx] - df.iloc[idx, col_idx]
                if int(df.iloc[idx + 1, col_idx] - df.iloc[idx, col_idx]) != 1:
                    if frame_list not in self.expected_drops:
                        drop_flag_list[col_idx][idx] = 1
                    else:
                        logger.info(
                            "Expected drop encountered {0}. Expected Drops are {1}".format(frame_list,
                                                                                           self.expected_drops))
                        diff = 1
                frame_drops[col_idx][idx] = diff
            if flag == 'MPIC':
                for row in range(len(drop_flag_list)):
                    plot_df = pd.DataFrame(
                        {'Data Points': [i for i in range(len(drop_flag_list[row]))],
                         'Frame Drop Flag': drop_flag_list[row]})
                    plot_df['min_thres'] = 1
                    plot_df['max_thres'] = 1
                    if generate_graph and self.to_generate_tagged_info_report:
                        fig = make_subplots(rows=2, cols=1)
                        fig.add_trace(go.Scatter(x=plot_df['Data Points'], y=plot_df['Frame Drop Flag']), row=1, col=1 )
                        fig.update_layout(xaxis_title='Data Points', yaxis_title='Frame Drop Flag')
                        # fig.add_hline(y=plot_df.loc[0, 'min_thres'], line_dash="dash", line_color="red")
                        # fig.add_hline(y=plot_df.loc[0, 'max_thres'], line_dash="dash", line_color="red")
                        fig.add_trace(go.Scatter(x=df['frameNumber'], y=df['tagged_data']), row=2, col=1)
                        fig.update_layout(height=800, width=900, title_text='MPIC Frame Number Drop Rate')
                        # fig.update_layout(xaxis_title = 'Data Points', yaxis_title = 'tagged info')
                    elif generate_graph and not self.to_generate_tagged_info_report:
                        fig = px.line(plot_df, 'Data Points', 'Frame Drop Flag')
                        fig.add_hline(y=plot_df.loc[0, 'min_thres'], line_dash="dash", line_color="red")
                        fig.add_hline(y=plot_df.loc[0, 'max_thres'], line_dash="dash", line_color="red")
                        graph_title = 'MPIC Frame Number Drop Rate'
                        fig.update_layout(title_text=graph_title)
                    else:
                        fig = '<div><div>'

                    # fig = px.line(plot_df, 'Data Points', 'Frame Drop Flag')
                    # fig.add_hline(y=plot_df.loc[0, 'min_thres'], line_dash="dash", line_color="red")
                    # fig.add_hline(y=plot_df.loc[0, 'max_thres'], line_dash="dash", line_color="red")
                    # graph_title = 'MPIC Frame Number Drop Rate'
                    # fig.update_layout(title_text=graph_title)
                    return [fig,drop_flag_list]

            elif flag == 'OPTI':
                for row in range(len(drop_flag_list)):
                    plot_df = pd.DataFrame(
                        {'Data Points': [i for i in range(len(drop_flag_list[row]))],
                         'Frame Drop Flag': drop_flag_list[row]})
                    plot_df['min_thres'] = 1
                    plot_df['max_thres'] = 1
                    if generate_graph and self.to_generate_tagged_info_report:
                        fig = make_subplots(rows=2, cols=1)
                        fig.add_trace(go.Scatter(x=plot_df['Data Points'], y=plot_df['Frame Drop Flag']), row=1, col=1)
                        fig.update_layout(xaxis_title='Data Points', yaxis_title='Frame Drop Flag')
                        fig.add_trace(go.Scatter(x=df['sOptiTrack.FrameNumber'], y=df['tagged_data']), row=2, col=1)
                        fig.update_layout(height=800, width=900, title_text='MPIC Frame Number Drop Rate')
                        # fig = px.line(plot_df, 'Data Points', 'Frame Drop Flag')
                        # fig.add_hline(y=plot_df.loc[0, 'min_thres'], line_dash="dash", line_color="red")
                        # fig.add_hline(y=plot_df.loc[0, 'max_thres'], line_dash="dash", line_color="red")
                        # graph_title = 'Optitrack Frame Number Drop Rate'
                        # fig.update_layout(title_text=graph_title)
                    elif generate_graph and not self.to_generate_tagged_info_report:
                        fig = px.line(plot_df, 'Data Points', 'Frame Drop Flag')
                        fig.add_hline(y=plot_df.loc[0, 'min_thres'], line_dash="dash", line_color="red")
                        fig.add_hline(y=plot_df.loc[0, 'max_thres'], line_dash="dash", line_color="red")
                        graph_title = 'Optitrack Frame Number Drop Rate'
                        fig.update_layout(title_text=graph_title)
                    else:
                        fig = '<div><div>'
                    return [fig, drop_flag_list]
            elif flag == 'KINECT':
                for row in range(len(drop_flag_list)):
                    plot_df = pd.DataFrame(
                        {'Data Points': [i for i in range(len(drop_flag_list[row]))],
                         'Frame Drop Flag': drop_flag_list[row]})
                    plot_df['min_thres'] = 1
                    plot_df['max_thres'] = 1
                    fig = px.line(plot_df, 'Data Points', 'Frame Drop Flag')
                    fig.add_hline(y=plot_df.loc[0, 'min_thres'], line_dash="dash", line_color="red")
                    fig.add_hline(y=plot_df.loc[0, 'max_thres'], line_dash="dash", line_color="red")
                    graph_title = 'Kinect Frame Number Drop Rate'
                    fig.update_layout(title_text=graph_title)
                    return [fig, drop_flag_list]


if __name__ == '__main__':
    obj = FrameConsistencyValidation()

    df = pd.read_csv(r'C:\Users\SARKASO\Desktop\workspace\Python_Applications\BISTAnalyzerOfflineV2.0.0_7Mar\all_data.csv', low_memory=False)
    # print(df)
    print(obj.validate(df,''))




