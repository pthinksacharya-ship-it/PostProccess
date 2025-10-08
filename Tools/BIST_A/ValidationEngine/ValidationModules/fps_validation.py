# from dash import Dash,dcc,html
import logging
import traceback

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
from PyQt5.QtCore import *
# from PySide6.examples.declarative.referenceexamples.coercion.main import engine
from plotly.subplots import make_subplots

from Tools.BIST_A.ValidationEngine import validation_criteria

# import numpy as np

logger = logging.getLogger(__name__)
class FPSValidation(QObject):

    #Validation status signal
    # FAIL = 0
    # PASS = 1
    # ERROR = 2
    # RUNNING = 3
    validation_status = pyqtSignal(int)

    def __init__(self, logger):
        self.logger = logger
        self.validation_result = {'MPIC_FPS_Validation' : {'FPS_OUT_OF_BOUNDS' : {'pct_out_of_bounds_fps' : 'NOT APPLICABLE', 'count_out_of_bounds_fps' : 'NOT APPLICABLE', 'plot' : '<div>NOT APPLICABLE</div>', 'validation_status' : 'NOT APPLICABLE'}},
                                  'OPTITRACK_FPS_Validation': {'FPS_OUT_OF_BOUNDS': {'pct_out_of_bounds_fps': 'NOT APPLICABLE', 'count_out_of_bounds_fps': 'NOT APPLICABLE', 'plot': '<div>NOT APPLICABLE</div>', 'validation_status' : 'NOT APPLICABLE'}},
                                  'KINECT_FPS_Validation': {'FPS_OUT_OF_BOUNDS': {'pct_out_of_bounds_fps': 'NOT APPLICABLE', 'count_out_of_bounds_fps': 'NOT APPLICABLE', 'plot': '<div>NOT APPLICABLE</div>', 'validation_status' : 'NOT APPLICABLE'}},
                                  'SMARTEYE_FPS_Validation': {'FPS_OUT_OF_BOUNDS': {'pct_out_of_bounds_fps': 'NOT APPLICABLE', 'count_out_of_bounds_fps': 'NOT APPLICABLE', 'plot': '<div>NOT APPLICABLE</div>', 'validation_status' : 'NOT APPLICABLE'}},
                                  }

    def validate(self, df, data, camera_connection_status, recorded_segments=[]):
        #self.validation_status.emit(3)
        #add a condition here to check with the connected device and allow the calls of only those functions which have the devices in them
        #self.validation_status.emit(3)
        self.logger.log("FPS Validation started", logging.INFO)
        self.pause_resume_enabled = True
        if len(recorded_segments) == 0:
            self.pause_resume_enabled = False
        self.recorded_segments = recorded_segments

        if camera_connection_status['MPIC']:
            self.validation_result['MPIC_FPS_Validation'] = self.__MPIC_FPS_Validation(df, data)

        if camera_connection_status['OptiTrack']:
            self.validation_result['OPTITRACK_FPS_Validation'] = self.__OptiTrack_FPS_Validation(df, data)

        if camera_connection_status['Kinect']:
            self.validation_result['KINECT_FPS_Validation'] = self.__Kinect_FPS_Validation(df, data)

        if camera_connection_status['SmartEye']:
            self.validation_result['SMARTEYE_FPS_Validation'] = self.__SmartEye_FPS_Validation(df, data)

        logger.info("FPS Validation Completed")

        return self.validation_result

    def __MPIC_FPS_Validation(self, df, data):
        self.logger.log("mpic fps validation started", logging.INFO)
        validation_result = {'FPS_OUT_OF_BOUNDS' : {}}
        fig_str_svg = '<div></div>'

        # First Validation :: FPS_OUT_OF_BOUNDS
        try:

            # Calculation

            temp_df = df.copy()


            # temp_df.index = pd.to_datetime(temp_df['timestamp'], unit='ns')

            # temp_df2 = temp_df[['frameNumber', 'timestamp']].groupby(pd.Grouper(freq='1000000000N')).agg(
            #     {'frameNumber': 'max', 'timestamp': 'count'})
            #
            # print(temp_df.columns.tolist())

            temp_df = temp_df.dropna(subset=['timestamp'])
            self.logger.log("mpic fps validation started timestamp called", logging.INFO)
            temp_df['timestamp'] = temp_df['timestamp'].apply(
                lambda x: int(x * 1e-9))
            frame_numbers_to_look_for = [each_element for each_segment in self.recorded_segments for each_element in
                                         each_segment]
            timestamps_to_not_consider = temp_df[temp_df['frameNumber'].isin(frame_numbers_to_look_for)]['timestamp'].tolist()
            temp_df2 = temp_df.groupby(['timestamp'])[
                ['frameNumber']].nunique().reset_index()

            # fig = self.draw_graph(temp_df2, 'frameNumber','fps', 'MPIC FPS Graph')
            # html_str = pio.to_html(fig, include_plotlyjs=True, full_html=False)

            temp_df2.reset_index(inplace=True)
            temp_df3 = temp_df2[1:-1]
            temp_df3.rename(columns={'frameNumber': 'fps', 'index': 'time'}, inplace=True)

            # Removing the incomplete seconds during pause-resume from the validation
            temp_df4 = temp_df3[~temp_df3['timestamp'].isin(timestamps_to_not_consider)]
            #temp_df5 = temp_df3[temp_df3['timestamp'].isin(timestamps_to_not_consider)]
            # Validation Logic
            FPS_LB = validation_criteria.fps_validation_criteria['MPIC_FPS_Validation_criteria'][0]['fps_bound'][0]
            FPS_UB = validation_criteria.fps_validation_criteria['MPIC_FPS_Validation_criteria'][0]['fps_bound'][1]
            count_out_of_bounds_fps = len(temp_df4) - temp_df4[temp_df4['fps'].between(FPS_LB, FPS_UB)]['fps'].count()
            pct_out_of_bounds_fps = 100 * (len(temp_df4) - temp_df4[temp_df4['fps'].between(FPS_LB, FPS_UB)]['fps'].count()) / len(temp_df3)

            if not self.pause_resume_enabled:
                self.logger.log("mpic fps validation trying to draw figure", logging.INFO)
                fig = px.line(temp_df3, x='time', y="fps", title='MPIC FPS Graph')
                self.logger.log("mpic fps validation started _inside if", logging.INFO)
            else:
                self.logger.log("mpic fps inside else", logging.INFO)
                fig = make_subplots(rows=1, cols=1)
                for idx in range(1, len(timestamps_to_not_consider),2):
                    lb, ub = timestamps_to_not_consider[idx-1], timestamps_to_not_consider[idx]
                    plot_segment_df = temp_df3[(temp_df3['timestamp']>=lb) & (temp_df3['timestamp']<=ub)]
                    if idx == 1:
                        fig.add_trace(go.Scatter(x=plot_segment_df['time'].iloc[:-1],
                                                 y=plot_segment_df['fps'].iloc[:-1],
                                                 line = dict(color='royalblue')),
                                      row = 1,
                                      col = 1)
                        fig.add_trace(go.Scatter(x=plot_segment_df['time'].iloc[-2:],
                                                 y=plot_segment_df['fps'].iloc[-2:],
                                                 line = dict(dash='dash',
                                                             color='firebrick')),
                                      row=1,
                                      col=1)
                    elif idx == (len(timestamps_to_not_consider)-1):
                        fig.add_trace(go.Scatter(x=plot_segment_df['time'].iloc[:2],
                                                 y=plot_segment_df['fps'].iloc[:2],
                                                 line=dict(dash='dash', color='firebrick')),
                                      row=1,
                                      col=1)
                        fig.add_trace(go.Scatter(x=plot_segment_df['time'].iloc[1:],
                                                 y=plot_segment_df['fps'].iloc[1:],
                                                 line = dict(color='royalblue')),
                                      row=1,
                                      col=1)
                    else:
                        fig.add_trace(go.Scatter(x=plot_segment_df['time'].iloc[:2],
                                                 y=plot_segment_df['fps'].iloc[:2],
                                                 line=dict(dash='dash', color='firebrick')),
                                      row=1,
                                      col=1)
                        fig.add_trace(go.Scatter(x=plot_segment_df['time'].iloc[1:-1],
                                                 y=plot_segment_df['fps'].iloc[1:-1],
                                                 line = dict(color='royalblue')),
                                      row=1,
                                      col=1)
                        fig.add_trace(go.Scatter(x=plot_segment_df['time'].iloc[-2:],
                                                 y=plot_segment_df['fps'].iloc[-2:],
                                                 line=dict(dash='dash', color='firebrick')),
                                      row=1,
                                      col=1)
                fig.update_layout(
                    title = "MPIC FPS Graph",
                    xaxis_title="time",
                    yaxis_title="fps",
                )
                self.logger.log("inside else fig finished", logging.INFO)

            fig.update(layout_showlegend=False)
            fig.add_hline(y=FPS_LB, line_dash="dash", line_color="red")
            self.logger.log("inside else  fig_add_hline finished", logging.DEBUG)
            fig.add_hline(y=FPS_UB, line_dash="dash", line_color="red")
            self.logger.log("inside else  fig_add_hline finished", logging.DEBUG)
            fig_str_html = pio.to_html(fig, include_plotlyjs=True, full_html=False)
            self.logger.log("inside else fig_str_html finished", logging.DEBUG)
            fig_str_svg = pio.to_image(fig, format='svg', width=900).decode() #stuckhere
            self.logger.log("inside else fig_str_svg finished", logging.DEBUG)
            # Validation Result
            validation_result['FPS_OUT_OF_BOUNDS']['pct_out_of_bounds_fps'] = pct_out_of_bounds_fps
            validation_result['FPS_OUT_OF_BOUNDS']['count_out_of_bounds_fps'] = count_out_of_bounds_fps
            validation_result['FPS_OUT_OF_BOUNDS']['error'] = False
            validation_result['FPS_OUT_OF_BOUNDS']['error_msg'] = None
            validation_result['FPS_OUT_OF_BOUNDS']['plot'] = fig_str_svg
            self.logger.log("mpic fps figure finished", logging.INFO)

        except Exception as err:
            self.logger.log(f"Error occurred in __MPIC_FPS_Validation.", logging.ERROR)
            self.logger.log(f"Error traceback : {traceback.format_exc()}.", logging.ERROR)
            validation_result['FPS_OUT_OF_BOUNDS']['pct_out_of_bounds_fps'] = ''
            validation_result['FPS_OUT_OF_BOUNDS']['count_out_of_bounds_fps'] = ''
            validation_result['FPS_OUT_OF_BOUNDS']['error'] = True
            validation_result['FPS_OUT_OF_BOUNDS']['error_msg'] = str(err)
            validation_result['FPS_OUT_OF_BOUNDS']['plot'] = fig_str_svg

        return validation_result

    def __OptiTrack_FPS_Validation(self, df, data):
        validation_result = {'FPS_OUT_OF_BOUNDS': {}}
        fig_str = None
        fig_str_svg = '<div></div>'
        try:
            temp_df = df.copy()[['frameNumber', 'sOptiTrack.FrameNumber', 'sOptiTrack.Timestamp']]
            # temp_df['sOptiTrack.Timestamp'] = temp_df['Interpolated_TimeStamp']
            temp_df['sOptiTrack.Timestamp'] = temp_df['sOptiTrack.Timestamp'].astype('float64')
            # temp_df.index = pd.to_datetime(temp_df['sOptiTrack.Timestamp'], unit='ns')
            # temp_df2 = temp_df[['sOptiTrack.FrameNumber', 'sOptiTrack.Timestamp']].groupby(
            #     pd.Grouper(freq='1000000000N')).agg(
            #     {'sOptiTrack.FrameNumber': 'max', 'sOptiTrack.Timestamp': 'count'})

            temp_df = temp_df.dropna(subset=['sOptiTrack.Timestamp'])
            temp_df['sOptiTrack.Timestamp_sec'] = temp_df['sOptiTrack.Timestamp'].apply(
                lambda x: int(x * 1e-9))
            timestamp_segments = []
            for segment in self.recorded_segments:
                segment_list = temp_df[temp_df['frameNumber'].between(segment[0], segment[1])]['sOptiTrack.Timestamp_sec'].tolist()
                segment_list = list(dict.fromkeys(segment_list))
                timestamp_segments.append(segment_list)
            timestamps_to_not_consider = []
            for segment in timestamp_segments:
                timestamps_to_not_consider.extend([segment[0], segment[-1]])
            temp_df2 = temp_df.groupby(['sOptiTrack.Timestamp_sec'])[
                ['sOptiTrack.FrameNumber']].nunique().reset_index()


            temp_df2.reset_index(inplace=True)
            temp_df3 = temp_df2[1:-1]
            temp_df3.rename(columns={'sOptiTrack.FrameNumber': 'fps', 'index': 'time'}, inplace=True)
            # print(temp_df2.head().to_string())
            # temp_df3 = temp_df2.copy(deep=True)

            # Removing the incomplete seconds during pause-resume from the validation
            temp_df4 = temp_df3[~temp_df3['sOptiTrack.Timestamp_sec'].isin(timestamps_to_not_consider)]

            FPS_LB = validation_criteria.fps_validation_criteria['OptiTrack_FPS_Validation_criteria'][0]['fps_bound'][0]
            FPS_UB = validation_criteria.fps_validation_criteria['OptiTrack_FPS_Validation_criteria'][0]['fps_bound'][1]
            count_out_of_bounds_fps = len(temp_df4) - temp_df4[temp_df4['fps'].between(FPS_LB, FPS_UB)][
                'fps'].count()
            pct_out_of_bounds_fps = 100 * (len(temp_df4) - temp_df4[temp_df4['fps'].between(FPS_LB, FPS_UB)][
                'fps'].count()) / len(temp_df4)

            # drawing graph
            #temp_df3 = temp_df4
            #fig = px.line(temp_df3, x='time', y="fps", title='OptiTrack FPS Graph')
            if not self.pause_resume_enabled:
                fig = px.line(temp_df3, x='time', y="fps", title='OptiTrack FPS Graph')
            else:
                fig = make_subplots(rows=1, cols=1)
                line_plot_dataframe = pd.DataFrame(columns=temp_df3.columns)
                dash_plot_dataframe = pd.DataFrame(columns=temp_df3.columns)
                for ind, segment in zip(range(len(timestamp_segments)), timestamp_segments):
                    indices = temp_df3.index[temp_df3['sOptiTrack.Timestamp_sec'].isin(segment)].tolist()
                    #print(indices, temp_df3.loc(indices[:-1]))
                    if ind == 0:
                        line_plot_dataframe = pd.concat([line_plot_dataframe, temp_df3.loc[indices[:-1]]])
                        dash_plot_dataframe = dash_plot_dataframe.append(temp_df3.loc[indices[-2:]])
                    elif ind == (len(timestamp_segments) - 1):
                        line_plot_dataframe = line_plot_dataframe.append(temp_df3.loc[indices[1:]])
                        dash_plot_dataframe = dash_plot_dataframe.append(temp_df3.loc[indices[:2]])
                    else:
                        dash_plot_dataframe = dash_plot_dataframe.append(temp_df3.loc[indices[:2]])
                        line_plot_dataframe = line_plot_dataframe.append(temp_df3.loc[indices[1:-1]])
                        dash_plot_dataframe = dash_plot_dataframe.append(temp_df3.loc[indices[-2:]])
                    dash_plot_dataframe = dash_plot_dataframe.append(pd.Series(), ignore_index=True)
                    line_plot_dataframe = line_plot_dataframe.append(pd.Series(), ignore_index=True)
                fig.add_trace(go.Scatter(x=line_plot_dataframe['time'],
                                         y=line_plot_dataframe['fps'],
                                         name="frames received in a complete second",
                                         line = dict(color='royalblue')),
                              row = 1,
                              col = 1)
                fig.add_trace(go.Scatter(x=dash_plot_dataframe['time'],
                                         y=dash_plot_dataframe['fps'],
                                         name="frames received in an incomplete second due to pause/resume",
                                         line=dict(dash='dash',
                                                   color='firebrick')),
                              row=1,
                              col=1)
                fig.update_layout(
                    title="OptiTrack FPS Graph",
                    xaxis_title="time",
                    yaxis_title="fps",
                )

            fig.update(layout_showlegend=False)
            fig.add_hline(y=FPS_LB, line_dash="dash", line_color="red")
            fig.add_hline(y=FPS_UB, line_dash="dash", line_color="red")
            fig_str_html = pio.to_html(fig, include_plotlyjs=True, full_html=False)
            fig_str_svg = pio.to_image(fig, format='svg', width=900).decode()

            validation_result['FPS_OUT_OF_BOUNDS']['pct_out_of_bounds_fps'] = pct_out_of_bounds_fps
            validation_result['FPS_OUT_OF_BOUNDS']['count_out_of_bounds_fps'] = count_out_of_bounds_fps
            validation_result['FPS_OUT_OF_BOUNDS']['error'] = False
            validation_result['FPS_OUT_OF_BOUNDS']['error_msg'] = None
            validation_result['FPS_OUT_OF_BOUNDS']['plot'] = fig_str_svg

        except Exception as err:
            self.logger.log(f"Error occurred in __OptiTrack_FPS_Validation.", logging.ERROR)
            self.logger.log(f"Error traceback : {traceback.format_exc()}.", logging.ERROR)
            validation_result['FPS_OUT_OF_BOUNDS']['pct_out_of_bounds_fps'] = ''
            validation_result['FPS_OUT_OF_BOUNDS']['count_out_of_bounds_fps'] = ''
            validation_result['FPS_OUT_OF_BOUNDS']['error'] = True
            validation_result['FPS_OUT_OF_BOUNDS']['error_msg'] = str(err)
            validation_result['FPS_OUT_OF_BOUNDS']['plot'] = fig_str_svg

        return validation_result

    def __Kinect_FPS_Validation(self, df, data):
        validation_result = {'FPS_OUT_OF_BOUNDS': {}}
        html_str = None
        fig_str_svg = '<div></div>'
        # try:
        temp_df = df.copy()[['frameNumber', 'Kinect_frameNumber', 'Kinect_timestamp']]
        # temp_df['Kinect_timestamp'] = temp_df['Interpolated_TimeStamp']
        temp_df = temp_df.dropna(subset=['Kinect_timestamp'])
        temp_df['Kinect_timestamp'] = temp_df['Kinect_timestamp'].apply(
            lambda x: int(x * 1e-9))
        timestamp_segments = []
        for segment in self.recorded_segments:
            segment_list = temp_df[temp_df['frameNumber'].between(segment[0], segment[1])][
                'Kinect_timestamp'].tolist()
            segment_list = list(dict.fromkeys(segment_list))
            timestamp_segments.append(segment_list)
        timestamps_to_not_consider = []
        for segment in timestamp_segments:
            timestamps_to_not_consider.extend([segment[0], segment[-1]])
        # print("timestamps_to_not_consider", timestamps_to_not_consider)

        temp_df2 = temp_df.groupby(['Kinect_timestamp'])[
            ['Kinect_frameNumber']].nunique().reset_index()

        temp_df2.reset_index(inplace=True)
        temp_df3 = temp_df2[1:-1]
        temp_df3.rename(columns={'Kinect_frameNumber': 'fps', 'index': 'time'}, inplace=True)

        # Removing the incomplete seconds during pause-resume from the validation
        temp_df4 = temp_df3[~temp_df3['Kinect_timestamp'].isin(timestamps_to_not_consider)]


        FPS_LB = validation_criteria.fps_validation_criteria['Kinect_FPS_Validation_criteria'][0]['fps_bound'][0]
        FPS_UB = validation_criteria.fps_validation_criteria['Kinect_FPS_Validation_criteria'][0]['fps_bound'][1]
        count_out_of_bounds_fps = len(temp_df3) - temp_df3[temp_df3['fps'].between(FPS_LB, FPS_UB)]['fps'].count()
        pct_out_of_bounds_fps = 100 * (len(temp_df3) - temp_df3[temp_df3['fps'].between(FPS_LB, FPS_UB)]['fps'].count()) / len(temp_df3)

        # drawing graph
        #fig = px.line(temp_df3, x='time', y="fps", title='Kinect FPS Graph')
        if not self.pause_resume_enabled:
            fig = px.line(temp_df3, x='time', y="fps", title='Kinect FPS Graph')
        else:
            fig = make_subplots(rows=1, cols=1)
            line_plot_dataframe = pd.DataFrame(columns=temp_df3.columns)
            dash_plot_dataframe = pd.DataFrame(columns=temp_df3.columns)
            for ind, segment in zip(range(len(timestamp_segments)), timestamp_segments):
                indices = temp_df3.index[temp_df3['Kinect_timestamp'].isin(segment)].tolist()
                # print(indices, temp_df3.loc(indices[:-1]))
                if ind == 0:
                    line_plot_dataframe = pd.concat([line_plot_dataframe, temp_df3.loc[indices[:-1]]], ignore_index=True)
                    dash_plot_dataframe = dash_plot_dataframe.append(temp_df3.loc[indices[-2:]])
                elif ind == (len(timestamp_segments) - 1):
                    line_plot_dataframe = line_plot_dataframe.append(temp_df3.loc[indices[1:]])
                    dash_plot_dataframe = dash_plot_dataframe.append(temp_df3.loc[indices[:2]])
                else:
                    dash_plot_dataframe = dash_plot_dataframe.append(temp_df3.loc[indices[:2]])
                    line_plot_dataframe = line_plot_dataframe.append(temp_df3.loc[indices[1:-1]])
                    dash_plot_dataframe = dash_plot_dataframe.append(temp_df3.loc[indices[-2:]])
                dash_plot_dataframe = dash_plot_dataframe.append(pd.Series(), ignore_index=True)
                line_plot_dataframe = line_plot_dataframe.append(pd.Series(), ignore_index=True)
            fig.add_trace(go.Scatter(x=line_plot_dataframe['time'],
                                     y=line_plot_dataframe['fps'],
                                     line=dict(color='royalblue')),
                          row=1,
                          col=1)
            fig.add_trace(go.Scatter(x=dash_plot_dataframe['time'],
                                     y=dash_plot_dataframe['fps'],
                                     line=dict(dash='dash',
                                               color='firebrick')),
                          row=1,
                          col=1)
        fig.update_layout(
            title="Kinect FPS Graph",
            xaxis_title="time",
            yaxis_title="fps",
        )
        fig.update(layout_showlegend=False)
        fig.add_hline(y=FPS_LB, line_dash="dash", line_color="red")
        fig.add_hline(y=FPS_UB, line_dash="dash", line_color="red")
        fig_str_html = pio.to_html(fig, include_plotlyjs=True, full_html=False)
        fig_str_svg = pio.to_image(fig, format='svg', width=900).decode()

        validation_result['FPS_OUT_OF_BOUNDS']['pct_out_of_bounds_fps'] = pct_out_of_bounds_fps
        validation_result['FPS_OUT_OF_BOUNDS']['count_out_of_bounds_fps'] = count_out_of_bounds_fps
        validation_result['FPS_OUT_OF_BOUNDS']['error'] = False
        validation_result['FPS_OUT_OF_BOUNDS']['error_msg'] = None
        validation_result['FPS_OUT_OF_BOUNDS']['plot'] = fig_str_svg

        # except Exception as err:
        #     self.logger.log(f"Error occurred in __Kinect_FPS_Validation.", logging.ERROR)
        #     self.logger.log(f"Error traceback : {traceback.format_exc()}.", logging.ERROR)
        #     validation_result['FPS_OUT_OF_BOUNDS']['pct_out_of_bounds_fps'] = ''
        #     validation_result['FPS_OUT_OF_BOUNDS']['count_out_of_bounds_fps'] = ''
        #     validation_result['FPS_OUT_OF_BOUNDS']['error'] = True
        #     validation_result['FPS_OUT_OF_BOUNDS']['error_msg'] = str(err)
        #     validation_result['FPS_OUT_OF_BOUNDS']['plot'] = fig_str_svg

        return validation_result


    def __SmartEye_FPS_Validation(self, df, data):
        validation_result = {'FPS_OUT_OF_BOUNDS': {}}
        fig_str_svg = '<div></div>'
        try:
            temp_df = df.copy()

            temp_df = temp_df[['frameNumber', 'sSmartEyeGT.FrameNumber', 'sSmartEyeGT.RealTimeClock']]
            temp_df = temp_df.dropna(how='any', subset=['sSmartEyeGT.FrameNumber', 'sSmartEyeGT.RealTimeClock']).sort_values(by=['sSmartEyeGT.FrameNumber'])
            temp_df['sSmartEyeGT.RealTimeClockEpoch'] = 100 * (
                        temp_df['sSmartEyeGT.RealTimeClock'] - 116444736000000000)
            # temp_df.index = pd.to_datetime(temp_df['sSmartEyeGT.RealTimeClockEpoch'], unit='ns')
            # temp_df2 = temp_df[['sSmartEyeGT.FrameNumber', 'sSmartEyeGT.RealTimeClockEpoch']].groupby(
            #     pd.Grouper(freq='1000000000N')).agg(
            #     {'sSmartEyeGT.FrameNumber': 'max', 'sSmartEyeGT.RealTimeClockEpoch': 'count'})

            temp_df = temp_df.dropna(subset=['sSmartEyeGT.RealTimeClockEpoch'])
            temp_df['sSmartEyeGT.RealTimeClockEpoch_sec'] = temp_df['sSmartEyeGT.RealTimeClockEpoch'].apply(
                lambda x: int(x * 1e-9))
            #print("dkd1234", self.recorded_segments)
            timestamp_segments = []
            for segment in self.recorded_segments:
                segment_list = temp_df[temp_df['frameNumber'].between(segment[0], segment[1])][
                    'sSmartEyeGT.RealTimeClockEpoch_sec'].tolist()
                segment_list = list(dict.fromkeys(segment_list))
                timestamp_segments.append(segment_list)
            timestamps_to_not_consider = []
            for segment in timestamp_segments:
                timestamps_to_not_consider.extend([segment[0], segment[-1]])
            #print("timestamps_to_not_consider", timestamps_to_not_consider)
            temp_df2 = temp_df.groupby(['sSmartEyeGT.RealTimeClockEpoch_sec'])[
                ['sSmartEyeGT.FrameNumber']].nunique().reset_index()
            temp_df2.reset_index(inplace=True)
            temp_df3 = temp_df2[1:-1]
            temp_df3.rename(columns={'sSmartEyeGT.FrameNumber': 'fps', 'index': 'time'}, inplace=True)
            # temp_df3 = temp_df2.copy(deep=True)

            # Removing the incomplete seconds during pause-resume from the validation
            temp_df4 = temp_df3[~temp_df3['sSmartEyeGT.RealTimeClockEpoch_sec'].isin(timestamps_to_not_consider)]

            # temp_df3['index'] = 1
            # print(temp_df3.shape)
            FPS_LB = \
            validation_criteria.fps_validation_criteria['SmartEye_FPS_Validation_criteria'][0]['fps_bound'][0]
            FPS_UB = \
            validation_criteria.fps_validation_criteria['SmartEye_FPS_Validation_criteria'][0]['fps_bound'][1]
            count_out_of_bounds_fps = len(temp_df4) - temp_df4[temp_df4['fps'].between(FPS_LB, FPS_UB)][
                'fps'].count()
            pct_out_of_bounds_fps = 100 * (len(temp_df4) - temp_df4[temp_df4['fps'].between(FPS_LB, FPS_UB)][
                'fps'].count()) / len(temp_df4)
            # drawing graph
            #fig = px.line(temp_df3, x='time', y='fps', title= 'Smart Eye FPS Graph')
            if not self.pause_resume_enabled:
                fig = px.line(temp_df3, x='time', y="fps", title='Smart Eye FPS Graph')
            else:
                fig = make_subplots(rows=1, cols=1)
                line_plot_dataframe = pd.DataFrame(columns=temp_df3.columns)
                dash_plot_dataframe = pd.DataFrame(columns=temp_df3.columns)
                for ind, segment in zip(range(len(timestamp_segments)), timestamp_segments):
                    indices = temp_df3.index[temp_df3['sSmartEyeGT.RealTimeClockEpoch_sec'].isin(segment)].tolist()
                    # print(indices, temp_df3.loc(indices[:-1]))
                    if ind == 0:
                        line_plot_dataframe = line_plot_dataframe.append(temp_df3.loc[indices[:-1]])
                        dash_plot_dataframe = dash_plot_dataframe.append(temp_df3.loc[indices[-2:]])
                    elif ind == (len(timestamp_segments) - 1):
                        line_plot_dataframe = line_plot_dataframe.append(temp_df3.loc[indices[1:]])
                        dash_plot_dataframe = dash_plot_dataframe.append(temp_df3.loc[indices[:2]])
                    else:
                        dash_plot_dataframe = dash_plot_dataframe.append(temp_df3.loc[indices[:2]])
                        line_plot_dataframe = line_plot_dataframe.append(temp_df3.loc[indices[1:-1]])
                        dash_plot_dataframe = dash_plot_dataframe.append(temp_df3.loc[indices[-2:]])
                    dash_plot_dataframe = dash_plot_dataframe.append(pd.Series(), ignore_index=True)
                    line_plot_dataframe = line_plot_dataframe.append(pd.Series(), ignore_index=True)
                fig.add_trace(go.Scatter(x=line_plot_dataframe['time'],
                                         y=line_plot_dataframe['fps'],
                                         line=dict(color='royalblue')),
                              row=1,
                              col=1)
                fig.add_trace(go.Scatter(x=dash_plot_dataframe['time'],
                                         y=dash_plot_dataframe['fps'],
                                         line=dict(dash='dash',
                                                   color='firebrick')),
                              row=1,
                              col=1)
            fig.update_layout(
                    title="Smart Eye FPS Graph",
                    xaxis_title="time",
                    yaxis_title="fps",
                )
            fig.update(layout_showlegend=False)
            # html_str = pio.to_html(pio.to_html(fig, include_plotlyjs=True, full_html=False))
            fig_str_html = pio.to_html(fig, include_plotlyjs=True, full_html=False)
            fig.add_hline(y=FPS_LB, line_dash="dash", line_color="red")
            fig.add_hline(y=FPS_UB, line_dash="dash", line_color="red")
            fig_str_svg = pio.to_image(fig, format='svg', width=900).decode()

            validation_result['FPS_OUT_OF_BOUNDS']['pct_out_of_bounds_fps'] = pct_out_of_bounds_fps
            validation_result['FPS_OUT_OF_BOUNDS']['count_out_of_bounds_fps'] = count_out_of_bounds_fps
            validation_result['FPS_OUT_OF_BOUNDS']['error'] = False
            validation_result['FPS_OUT_OF_BOUNDS']['error_msg'] = None
            validation_result['FPS_OUT_OF_BOUNDS']['plot'] = fig_str_svg

        except Exception as err:
            self.logger.log(f"Error occurred in __SmartEye_FPS_Validation.", logging.ERROR)
            self.logger.log(f"Error traceback : {traceback.format_exc()}.", logging.ERROR)
            validation_result['FPS_OUT_OF_BOUNDS']['pct_out_of_bounds_fps'] = ''
            validation_result['FPS_OUT_OF_BOUNDS']['count_out_of_bounds_fps'] = ''
            validation_result['FPS_OUT_OF_BOUNDS']['error'] = True
            validation_result['FPS_OUT_OF_BOUNDS']['error_msg'] = str(err)
            validation_result['FPS_OUT_OF_BOUNDS']['plot'] = fig_str_svg


        return validation_result

    def draw_graph(self, df, framenumber, fps, title):
        fig = px.line(df, x=framenumber, y=fps)
        graph_title = title
        fig.update_layout(xaxis_showticklabels=False, title_text=graph_title, title_y=1)
        return fig




