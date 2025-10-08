import traceback

import plotly.io
from PyQt5.QtCore import *

import pandas as pd
import numpy as np
import plotly.express as px
import plotly.io as pio
from plotly.subplots import make_subplots
import plotly.graph_objects as go
from Tools.BIST_A.ValidationEngine import validation_criteria
import logging

logger = logging.getLogger(__name__)
class TimeSyncValidation(QObject):

    #Validation status signal
    # FAIL = 0
    # PASS = 1
    # ERROR = 2
    # RUNNING = 3
    validation_status = pyqtSignal(int)

    def __init__(self, logger):
        self.logger = logger
        self.validation_result = {'MPIC_OT_Timesync_Validation' : {'Timesync_OUT_OF_BOUNDS' : {'pct_out_of_bounds_mpic_ot_sync' : 'NOT APPLICABLE', 'count_out_of_bounds_mpic_ot_sync' : 'NOT APPLICABLE', 'plot' : '<div>NOT APPLICABLE</div>', 'validation_status' : 'NOT APPLICABLE'}},
                                  'MPIC_SME_Timesync_Validation': {'Timesync_OUT_OF_BOUNDS': {'pct_out_of_bounds_mpic_sme_sync': 'NOT APPLICABLE', 'count_out_of_bounds_mpic_sme_sync': 'NOT APPLICABLE', 'plot': '<div>NOT APPLICABLE</div>', 'validation_status' : 'NOT APPLICABLE'}},
                                  'MPIC_KINECT_Timesync_Validation':{'Timesync_OUT_OF_BOUNDS':{'pct_out_of_bounds_mpic_kinect_sync':'NOT APPLICABLE','count_out_of_bounds_mpic_kinect_sync': 'NOT APPLICABLE','plot': '<div>NOT APPLICABLE</div>', 'validation_status' : 'NOT APPLICABLE'}},
                                  'MPIC_OT_Timesync_Validation_tagged': {'Timesync_OUT_OF_BOUNDS': {'pct_out_of_bounds_mpic_ot_sync': 'NOT APPLICABLE','count_out_of_bounds_mpic_ot_sync': 'NOT APPLICABLE','validation_status': 'NOT APPLICABLE'}},
                                  'MPIC_SME_Timesync_Validation_tagged': {'Timesync_OUT_OF_BOUNDS': {'pct_out_of_bounds_mpic_sme_sync': 'NOT APPLICABLE','count_out_of_bounds_mpic_sme_sync': 'NOT APPLICABLE','validation_status': 'NOT APPLICABLE'}}
                                  }

    def validate(self, df, data, camera_connection_status, generate_tagged_info_data):
        #self.validation_status.emit(3)
        logger.info("TimeSync Validation started")
        self.to_generate_tagged_info_report = generate_tagged_info_data
        if self.to_generate_tagged_info_report:
            df['tagged_data'] = self.get_tagged_data_column(df['POI_Name'])
        if camera_connection_status['MPIC'] & camera_connection_status['OptiTrack']:
            self.validation_result['MPIC_OT_Timesync_Validation'] = self.__MPIC_OT_Timesync_Validation(df, data)
            if generate_tagged_info_data:
                self.validation_result['MPIC_OT_Timesync_Validation_tagged'] = self.__MPIC_OT_Timesync_Validation_tagged_frames(df,data)
        if camera_connection_status['MPIC'] & camera_connection_status['SmartEye']:
            self.validation_result['MPIC_SME_Timesync_Validation'] = self.__MPIC_SME_Timesync_Validation(df, data)
            if generate_tagged_info_data:
                self.validation_result['MPIC_SME_Timesync_Validation_tagged'] = self.__MPIC_SME_Timesync_Validation_tagged_frames(df,data)
        if camera_connection_status['MPIC'] & camera_connection_status['Kinect']:
            self.validation_result['MPIC_KINECT_Timesync_Validation'] = self.__MPIC_Kinect_Timesync_Validation(df, data)
        logger.info("TimeSync Validation Completed")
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


    def __MPIC_OT_Timesync_Validation(self, df, data):

        validation_result = {'Timesync_OUT_OF_BOUNDS' : {}}
        fig_str_svg = '<div></div>'
        # First Validation :: Timesync_OUT_OF_BOUNDS
        try:
            temp_df = df.copy()
            # temp_df['sOptiTrack.Timestamp'] = temp_df['Interpolated_TimeStamp']
            # Calculation

            # temp_df.index = pd.to_datetime(temp_df['timestamp'], unit='ns')
            temp_df['timestamp'] = temp_df['timestamp'].astype('float64')
            temp_df['sOptiTrack.Timestamp'] = temp_df['sOptiTrack.Timestamp'].astype('float64')

            # Calculate Timestamp diff between OT and MPIC

            temp_df['opti_mpic_difference'] = np.array(temp_df['timestamp'] - (temp_df['sOptiTrack.Timestamp'])) / 1e9



            # Get the subset of the df as per required
            if self.to_generate_tagged_info_report:
                temp_df = temp_df[['frameNumber','sOptiTrack.Timestamp', 'timestamp', 'opti_mpic_difference', 'tagged_data']].dropna()
            else:
                temp_df = temp_df[['frameNumber', 'sOptiTrack.Timestamp', 'timestamp', 'opti_mpic_difference']].dropna()

            MPIC_OT_sync_LB = validation_criteria.timesync_validation_criteria['MPIC_OT_Timesync_Validation_criteria'][0]['timesync_bound'][0]
            MPIC_OT_sync_UB = validation_criteria.timesync_validation_criteria['MPIC_OT_Timesync_Validation_criteria'][0]['timesync_bound'][1]

            count_out_of_bounds_mpic_ot_sync = len(temp_df) - temp_df[temp_df['opti_mpic_difference'].between(MPIC_OT_sync_LB, MPIC_OT_sync_UB)]['frameNumber'].count()

            pct_out_of_bounds_mpic_ot_sync = 100 * (
                        len(temp_df) - temp_df[temp_df['opti_mpic_difference'].between(MPIC_OT_sync_LB, MPIC_OT_sync_UB)]['frameNumber'].count()) / \
                                             len(temp_df)


            temp_df.rename(columns={'timestamp': 'time'}, inplace=True)
            temp_df['time'] = temp_df['time'].apply(lambda x: int(x * 1e-9))
            temp_df.reset_index(inplace=True)
            temp_df.rename(columns={'index': 'time_in_ms'}, inplace=True)

            if self.to_generate_tagged_info_report:
                fig = make_subplots(rows=2, cols=1)
                fig.add_trace(go.Scatter(x= temp_df['time_in_ms'], y = temp_df['opti_mpic_difference']),row=1,col=1)
                fig.update_layout(xaxis_title='Time in ms', yaxis_title='opti_mpic_difference')
                fig.add_hline(y=MPIC_OT_sync_LB, line_dash="dash", line_color="red")
                fig.add_hline(y=MPIC_OT_sync_UB, line_dash="dash", line_color="red")
                fig.add_trace(go.Scatter(x=temp_df['time_in_ms'], y=temp_df['tagged_data']), row=2,col=1)
                fig.update_layout(height = 800, width = 900, title_text= 'MPIC-Optitrack Time Sync')
            else:
                fig = px.line(temp_df, x='time_in_ms', y="opti_mpic_difference", title='MPIC-Optitrack Time Sync')
                fig.add_hline(y=MPIC_OT_sync_LB, line_dash="dash", line_color="red")
                fig.add_hline(y=MPIC_OT_sync_UB, line_dash="dash", line_color="red")



            fig_str_html = pio.to_html(fig, include_plotlyjs=True, full_html=False)
            fig_str_svg = pio.to_image(fig, format='svg', width=900).decode('utf-8')

            # # Validation Result
            validation_result['Timesync_OUT_OF_BOUNDS']['pct_out_of_bounds_mpic_ot_sync'] = pct_out_of_bounds_mpic_ot_sync
            validation_result['Timesync_OUT_OF_BOUNDS']['count_out_of_bounds_mpic_ot_sync'] = count_out_of_bounds_mpic_ot_sync
            validation_result['Timesync_OUT_OF_BOUNDS']['error'] = False
            validation_result['Timesync_OUT_OF_BOUNDS']['error_msg'] = None
            validation_result['Timesync_OUT_OF_BOUNDS']['plot'] = fig_str_svg

        except Exception as err:
            self.logger.log(f"Error occurred in __MPIC_SME_Timesync_Validation.", logging.ERROR)
            self.logger.log(f"Error traceback : {traceback.format_exc()}.", logging.ERROR)
            validation_result['Timesync_OUT_OF_BOUNDS']['pct_out_of_bounds_mpic_ot_sync'] = ''
            validation_result['Timesync_OUT_OF_BOUNDS']['count_out_of_bounds_mpic_ot_sync'] = ''
            validation_result['Timesync_OUT_OF_BOUNDS']['error'] = True
            validation_result['Timesync_OUT_OF_BOUNDS']['error_msg'] = str(err)
            validation_result['Timesync_OUT_OF_BOUNDS']['plot'] = fig_str_svg

        return validation_result

    def __MPIC_OT_Timesync_Validation_tagged_frames(self,df, data):
        validation_result = {'Timesync_OUT_OF_BOUNDS': {}}
        try:
            temp_df = df.copy()
            temp_df['POI_Name'] = temp_df['POI_Name'].astype(str)
            temp_df2 = temp_df[temp_df['POI_Name']!='nan']
            temp_df2['timestamp'] = temp_df2['timestamp'].astype('float64')
            temp_df2['sOptiTrack.Timestamp'] = temp_df2['sOptiTrack.Timestamp'].astype('float64')
            temp_df2['opti_mpic_difference'] = np.array(temp_df2['timestamp'] - (temp_df2['sOptiTrack.Timestamp'])) / 1e9
            temp_df2 = temp_df2[['frameNumber', 'sOptiTrack.Timestamp', 'timestamp', 'opti_mpic_difference']].dropna()

            MPIC_OT_sync_LB = validation_criteria.timesync_validation_criteria['MPIC_OT_Timesync_Validation_criteria'][0]['timesync_bound'][0]
            MPIC_OT_sync_UB = validation_criteria.timesync_validation_criteria['MPIC_OT_Timesync_Validation_criteria'][0]['timesync_bound'][1]
            count_out_of_bounds_mpic_ot_sync = len(temp_df2) - temp_df2[temp_df2['opti_mpic_difference'].between(MPIC_OT_sync_LB, MPIC_OT_sync_UB)]['frameNumber'].count()
            pct_out_of_bounds_mpic_ot_sync = 100 * (
                    len(temp_df2) - temp_df2[temp_df2['opti_mpic_difference'].between(MPIC_OT_sync_LB, MPIC_OT_sync_UB)]['frameNumber'].count()) / \
                    len(temp_df2)

            validation_result['Timesync_OUT_OF_BOUNDS']['pct_out_of_bounds_mpic_ot_sync'] = pct_out_of_bounds_mpic_ot_sync
            validation_result['Timesync_OUT_OF_BOUNDS'][
                'count_out_of_bounds_mpic_ot_sync'] = count_out_of_bounds_mpic_ot_sync
            validation_result['Timesync_OUT_OF_BOUNDS']['error'] = False
            validation_result['Timesync_OUT_OF_BOUNDS']['error_msg'] = None

        except Exception as err:
            self.logger.log(f"Error occurred in __MPIC_OT_Timesync_Validation_tagged_frames.", logging.ERROR)
            self.logger.log(f"Error traceback : {traceback.format_exc()}.", logging.ERROR)
            validation_result['Timesync_OUT_OF_BOUNDS']['pct_out_of_bounds_mpic_ot_sync'] = ''
            validation_result['Timesync_OUT_OF_BOUNDS']['count_out_of_bounds_mpic_ot_sync'] = ''
            validation_result['Timesync_OUT_OF_BOUNDS']['error'] = True
            validation_result['Timesync_OUT_OF_BOUNDS']['error_msg'] = str(err)

        return validation_result


    def __MPIC_Kinect_Timesync_Validation(self, df, data):
        validation_result = {'Timesync_OUT_OF_BOUNDS': {}}
        fig_str_svg = '<div></div>'
        # First Validation :: Timesync_OUT_OF_BOUNDS
        try:
            temp_df = df.copy()
            # temp_df['Kinect_timestamp'] = temp_df['Interpolated_TimeStamp']
            # Calculation
            # temp_df.index = pd.to_datetime(temp_df['timestamp'], unit='ns')
            temp_df['timestamp'] = temp_df['timestamp'].astype('float64')
            temp_df['Kinect_timestamp'] = temp_df['Kinect_timestamp'].astype('float64')

            # Calculate Timestamp diff between OT and MPIC

            temp_df['kinect_mpic_difference'] = np.array(temp_df['timestamp'] - (temp_df['Kinect_timestamp'])) / 1e9

            # Get the subset of the df as per required
            temp_df = temp_df[['frameNumber','Kinect_timestamp', 'timestamp', 'kinect_mpic_difference']].dropna()

            KINECT_OT_sync_LB = validation_criteria.timesync_validation_criteria['KINECT_MPIC_Timesync_Validation_criteria'][0]['timesync_bound'][0]
            KINECT_OT_sync_UB = validation_criteria.timesync_validation_criteria['KINECT_MPIC_Timesync_Validation_criteria'][0]['timesync_bound'][1]

            count_out_of_bounds_mpic_kinect_sync = len(temp_df) - temp_df[temp_df['kinect_mpic_difference'].between(KINECT_OT_sync_LB, KINECT_OT_sync_UB)]['frameNumber'].count()

            pct_out_of_bounds_mpic_kinect_sync = 100 * (len(temp_df) - temp_df[temp_df['kinect_mpic_difference'].between(KINECT_OT_sync_LB, KINECT_OT_sync_UB)]['frameNumber'].count()) / len(temp_df)

            temp_df.rename(columns={'timestamp': 'time'}, inplace=True)
            temp_df['time'] = temp_df['time'].apply(lambda x: int(x * 1e-9))
            # temp_df.rename(columns={'index': 'time_in_ms'}, inplace=True)
            temp_df.reset_index(inplace=True)
            temp_df.rename(columns={'index': 'time_in_ms'}, inplace=True)
            # fig = make_subplots(rows=2, cols=1)
            # fig.add_trace(go.Scatter(x=temp_df['time_in_ms'], y=temp_df['kinect_mpic_difference']), row=1, col=1)
            # fig.add_hline(y=KINECT_OT_sync_LB, line_dash="dash", line_color="red")
            # fig.add_hline(y=KINECT_OT_sync_UB, line_dash="dash", line_color="red")
            # fig.add_trace(go.Scatter(x=temp_df['frameNumber'], y=temp_df['tagged_data']), row=2, col=1)
            # fig.update_layout(height=800, width=900, title_text='MPIC-Kinect Time Sync')

            fig = px.line(temp_df, x='time_in_ms', y="kinect_mpic_difference",title='MPIC-Kinect Time Sync')
            fig.add_hline(y=KINECT_OT_sync_LB, line_dash="dash", line_color="red")
            fig.add_hline(y=KINECT_OT_sync_UB, line_dash="dash", line_color="red")

            fig_str_html = pio.to_html(fig, include_plotlyjs=True, full_html=False)
            fig_str_svg = pio.to_image(fig, format='svg', width=900).decode('utf-8')

            # # Validation Result
            validation_result['Timesync_OUT_OF_BOUNDS']['pct_out_of_bounds_mpic_kinect_sync'] = pct_out_of_bounds_mpic_kinect_sync
            validation_result['Timesync_OUT_OF_BOUNDS']['count_out_of_bounds_mpic_kinect_sync'] = count_out_of_bounds_mpic_kinect_sync
            validation_result['Timesync_OUT_OF_BOUNDS']['error'] = False
            validation_result['Timesync_OUT_OF_BOUNDS']['error_msg'] = None
            validation_result['Timesync_OUT_OF_BOUNDS']['plot'] = fig_str_svg

        except Exception as err:
            self.logger.log(f"Error occurred in __MPIC_Kinect_Timesync_Validation.", logging.ERROR)
            self.logger.log(f"Error traceback : {traceback.format_exc()}.", logging.ERROR)
            validation_result['Timesync_OUT_OF_BOUNDS']['pct_out_of_bounds_mpic_kinect_sync'] = ''
            validation_result['Timesync_OUT_OF_BOUNDS']['count_out_of_bounds_mpic_kinect_sync'] = ''
            validation_result['Timesync_OUT_OF_BOUNDS']['error'] = True
            validation_result['Timesync_OUT_OF_BOUNDS']['error_msg'] = str(err)
            validation_result['Timesync_OUT_OF_BOUNDS']['plot'] = fig_str_svg

        return validation_result



    def __MPIC_SME_Timesync_Validation(self, df, data):
        validation_result = {'Timesync_OUT_OF_BOUNDS': {}}
        fig_str_svg = '<div></div>'
        # First Validation :: Timesync_OUT_OF_BOUNDS
        try:
            temp_df = df.copy()
            # Calculation

            # temp_df.index = pd.to_datetime(temp_df['timestamp'], unit='ns')
            # print(temp_df.head().to_string())

            # Calculate Timestamp diff between OT and MPIC
            temp_df['sme_mpic_difference'] = np.array(temp_df['timestamp'] - ((temp_df['sSmartEyeGT.UserTimeStamp']-10000000*11644473600)*100))/ 1e9

            # Get the subset of the df as per required
            if self.to_generate_tagged_info_report:
                temp_df = temp_df[['frameNumber', 'sSmartEyeGT.UserTimeStamp', 'timestamp', 'sme_mpic_difference','tagged_data']].dropna()
            else:
                temp_df = temp_df[['frameNumber', 'sSmartEyeGT.UserTimeStamp', 'timestamp', 'sme_mpic_difference',]].dropna()
            # print(temp_df.head().to_string())
            MPIC_SME_sync_LB = validation_criteria.timesync_validation_criteria['MPIC_SME_Timesync_Validation_criteria'][0]['timesync_bound'][0]
            MPIC_SME_sync_UB = validation_criteria.timesync_validation_criteria['MPIC_SME_Timesync_Validation_criteria'][0]['timesync_bound'][1]

            count_out_of_bounds_mpic_sme_sync = len(temp_df) - temp_df[temp_df['sme_mpic_difference'].between(MPIC_SME_sync_LB, MPIC_SME_sync_UB)]['frameNumber'].count()
            pct_out_of_bounds_mpic_sme_sync = 100 * (len(temp_df) - temp_df[temp_df['sme_mpic_difference'].between(MPIC_SME_sync_LB, MPIC_SME_sync_UB)]['frameNumber'].count()) / len(temp_df)

            temp_df.rename(columns={'timestamp': 'time'}, inplace=True)
            temp_df['time'] = temp_df['time'].apply(lambda x: int(x * 1e-9))
            temp_df.reset_index(inplace=True)
            temp_df.rename(columns={'index': 'time_in_ms'}, inplace=True)
            # print(count_out_of_bounds_mpic_sme_sync)
            if self.to_generate_tagged_info_report:
                fig = make_subplots(rows=2, cols=1)
                fig.add_trace(go.Scatter(x=temp_df['time_in_ms'], y=temp_df['sme_mpic_difference']), row=1, col=1)
                fig.update_layout(xaxis_title='Time in ms', yaxis_title='sme_mpic_difference')
                fig.add_hline(y=MPIC_SME_sync_LB, line_dash="dash", line_color="red")
                fig.add_hline(y=MPIC_SME_sync_UB, line_dash="dash", line_color="red")
                fig.add_trace(go.Scatter(x=temp_df['time_in_ms'], y=temp_df['tagged_data']), row=2, col=1)
                fig.update_layout(height=800, width=900, title_text='MPIC-SME Time Sync')
            else:
                fig = px.line(temp_df, x='time_in_ms', y="sme_mpic_difference",title='MPIC-SmartEye Time Sync')
                fig.add_hline(y=MPIC_SME_sync_LB, line_dash="dash", line_color="red")
                fig.add_hline(y=MPIC_SME_sync_UB, line_dash="dash", line_color="red")
            fig_str_html = pio.to_html(fig, include_plotlyjs=True, full_html=False)
            fig_str_svg = pio.to_image(fig, format='svg', width=900).decode('utf-8')
            #fig_str = plotly.io.to_html(fig, include_plotlyjs=True, full_html=False)


            # fig.show()
            # # Validation Result
            validation_result['Timesync_OUT_OF_BOUNDS']['pct_out_of_bounds_mpic_sme_sync'] = pct_out_of_bounds_mpic_sme_sync
            validation_result['Timesync_OUT_OF_BOUNDS']['count_out_of_bounds_mpic_sme_sync'] = count_out_of_bounds_mpic_sme_sync
            validation_result['Timesync_OUT_OF_BOUNDS']['error'] = False
            validation_result['Timesync_OUT_OF_BOUNDS']['error_msg'] = None
            validation_result['Timesync_OUT_OF_BOUNDS']['plot'] = fig_str_svg

        except Exception as err:
            self.logger.log(f"Error occurred in __MPIC_SME_Timesync_Validation.", logging.ERROR)
            self.logger.log(f"Error traceback : {traceback.format_exc()}.", logging.ERROR)
            validation_result['Timesync_OUT_OF_BOUNDS']['pct_out_of_bounds_mpic_sme_sync'] = ''
            validation_result['Timesync_OUT_OF_BOUNDS']['count_out_of_bounds_mpic_sme_sync'] = ''
            validation_result['Timesync_OUT_OF_BOUNDS']['error'] = True
            validation_result['Timesync_OUT_OF_BOUNDS']['error_msg'] = str(err)
            validation_result['Timesync_OUT_OF_BOUNDS']['plot'] = fig_str_svg

        return validation_result

    def __MPIC_SME_Timesync_Validation_tagged_frames(self,df, data):
        validation_result = {'Timesync_OUT_OF_BOUNDS': {}}
        try:
            temp_df = df.copy()
            temp_df['POI_Name'] = temp_df['POI_Name'].astype(str)
            temp_df2 = temp_df[temp_df['POI_Name']!='nan']
            temp_df2['sme_mpic_difference'] = np.array(temp_df2['timestamp'] - ((temp_df2['sSmartEyeGT.UserTimeStamp']-10000000*11644473600)*100))/ 1e9
            temp_df2 = temp_df2[['frameNumber', 'sSmartEyeGT.UserTimeStamp', 'timestamp', 'sme_mpic_difference','tagged_data']].dropna()

            MPIC_SME_sync_LB = validation_criteria.timesync_validation_criteria['MPIC_SME_Timesync_Validation_criteria'][0][
                'timesync_bound'][0]
            MPIC_SME_sync_UB = validation_criteria.timesync_validation_criteria['MPIC_SME_Timesync_Validation_criteria'][0]['timesync_bound'][1]

            count_out_of_bounds_mpic_sme_sync = len(temp_df2) - temp_df2[temp_df2['sme_mpic_difference'].between(MPIC_SME_sync_LB, MPIC_SME_sync_UB)]['frameNumber'].count()


            pct_out_of_bounds_mpic_sme_sync = 100 * (len(temp_df2) - temp_df2[
                temp_df2['sme_mpic_difference'].between(MPIC_SME_sync_LB, MPIC_SME_sync_UB)][
                'frameNumber'].count()) / len(temp_df2)

            validation_result['Timesync_OUT_OF_BOUNDS']['pct_out_of_bounds_mpic_sme_sync'] = pct_out_of_bounds_mpic_sme_sync
            validation_result['Timesync_OUT_OF_BOUNDS'][
                'count_out_of_bounds_mpic_sme_sync'] = count_out_of_bounds_mpic_sme_sync
            validation_result['Timesync_OUT_OF_BOUNDS']['error'] = False
            validation_result['Timesync_OUT_OF_BOUNDS']['error_msg'] = None

        except Exception as err:
            self.logger.log(f"Error occurred in __MPIC_SME_Timesync_Validation_tagged_frames.", logging.ERROR)
            self.logger.log(f"Error traceback : {traceback.format_exc()}.", logging.ERROR)
            validation_result['Timesync_OUT_OF_BOUNDS']['pct_out_of_bounds_mpic_sme_sync'] = ''
            validation_result['Timesync_OUT_OF_BOUNDS']['count_out_of_bounds_mpic_sme_sync'] = ''
            validation_result['Timesync_OUT_OF_BOUNDS']['error'] = True
            validation_result['Timesync_OUT_OF_BOUNDS']['error_msg'] = str(err)

        return validation_result


if __name__ == "__main__":
    obj = TimeSyncValidation()
    df = pd.read_csv(r'C:\Users\vingopa\Desktop\bist_analyser_offiline\souvik_changes\BISTAnalyzerOfflineV2.2.1_19april\all_df_2.csv')
    # print(df.columns.values)
    camera_connection_status = {
        'MPIC': 1,
        'OptiTrack':1,
        'Kinect':0,
        'SmartEye':1
        }
    obj.validate(df,'',camera_connection_status)
    print(obj.validation_result)
