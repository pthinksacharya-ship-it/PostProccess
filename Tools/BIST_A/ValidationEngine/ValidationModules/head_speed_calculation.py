import logging
from PyQt5.QtCore import *

import pandas as pd
import numpy as np
from Tools.BIST_A.ValidationEngine import validation_criteria
import plotly.express as px
import plotly.io as pio
from base64 import b64encode
import io

logger = logging.getLogger(__name__)

class HeadSpeedCalculation(QObject):
    # Validation status signal
    # FAIL = 0
    # PASS = 1
    # ERROR = 2
    # RUNNING = 3
    validation_status = pyqtSignal(int)

    def __init__(self, logger):
        self.logger = logger
        self.validation_result = {"Yaw_Speed": {"plot": "<div>NOT APPLICABLE</div>"},"Pitch_Speed":{"plot": "<div>NOT APPLICABLE</div>"},
                                  "Roll_Speed": {"plot": "<div>NOT APPLICABLE</div>"}}

    def validate(self, df, data, camera_connection_status):
        if camera_connection_status['SmartEye']:
            self.calculate_yaw_speed(df)
            self.calculate_pitch_speed(df)
            self.calculate_roll_speed(df)
        # elif camera_connection_status['OptiTrack']:
            # self.calculate_yaw_speed_opti(df)
            # self.calculate_pitch_speed_opti(df)
            # self.calculate_roll_speed_opti(df)
        return self.validation_result

    def calculate_yaw_speed_opti(self, df):
        for col in df.columns:
            print(col)
        # temp_df = df.copy()['sOptiTrack.HeadHeading']
        # temp_df = df.copy()['sOptiTrack.Timestamp']
        temp_df = df.copy()[['sOptiTrack.HeadHeading','sOptiTrack.Timestamp']]
        temp_df.dropna(subset=['sOptiTrack.HeadHeading','sOptiTrack.Timestamp'],inplace=True)
        temp_df['yaw_del'] = temp_df['sOptiTrack.HeadHeading'].diff().shift(-1)
        temp_df['time_del'] = temp_df['sOptiTrack.Timestamp'].diff().shift(-1)
        temp_df['yaw_speed'] = temp_df['yaw_del'] / temp_df['time_del']
        # temp_df['sSmartEyeGT.RealTimeClock'] = temp_df[['sSmartEyeGT.UserTimeStamp']].dropna(how='any')
        temp_df['time(x1e+15)'] = temp_df['sOptiTrack.Timestamp'] / 1e15
        temp_df = temp_df.reset_index()
        # temp_df['sSmartEyeGT.RealTimeClock_epoch'] = (temp_df['sSmartEyeGT.UserTimeStamp']-10000000*11644473600)*100 / 1e9
        # temp_df.to_csv('yaw_speed_stuff.csv')
        fig = px.line(temp_df, x='index', y="yaw_speed", title="Yaw Speed" + "graph")
        fig_str_html = pio.to_html(fig, include_plotlyjs=True, full_html=False)
        fig_str_svg = pio.to_image(fig, format='svg', width=900).decode()
        self.validation_result['Yaw_Speed']['plot'] = fig_str_svg

    def calculate_pitch_speed_opti(self,df):
        temp_df = df.copy()[['sOptiTrack.HeadPitch', 'sOptiTrack.Timestamp']]
        temp_df.dropna(subset=['sOptiTrack.HeadPitch', 'sOptiTrack.Timestamp'], inplace=True)
        temp_df.dropna()
        temp_df['pitch_del'] = temp_df['sOptiTrack.HeadPitch'].diff().shift(-1)
        temp_df['time_del'] = temp_df['sOptiTrack.Timestamp'].diff().shift(-1)
        temp_df['pitch_speed'] = temp_df['pitch_del'] / temp_df['time_del']
        temp_df['time(x1e+15)'] = temp_df['sOptiTrack.Timestamp'] / 1e15
        temp_df = temp_df.reset_index()
        fig = px.line(temp_df, x='index', y="pitch_speed", title="Pitch Speed" + "graph")
        fig_str_html = pio.to_html(fig, include_plotlyjs=True, full_html=False)
        fig_str_svg = pio.to_image(fig, format='svg', width=900).decode()
        self.validation_result['Pitch_Speed']['plot'] = fig_str_svg

    def calculate_roll_speed_opti(self,df):
        temp_df = df.copy()[['sOptiTrack.HeadRoll', 'sOptiTrack.Timestamp']]
        temp_df.dropna(subset=['sOptiTrack.HeadRoll', 'sOptiTrack.Timestamp'], inplace=True)
        temp_df.dropna()
        temp_df['roll_del'] = temp_df['sOptiTrack.HeadRoll'].diff().shift(-1)
        temp_df['time_del'] = temp_df['sOptiTrack.Timestamp'].diff().shift(-1)
        temp_df['roll_speed'] = temp_df['roll_del'] / temp_df['time_del']
        temp_df['time(x1e+15)'] = temp_df['sOptiTrack.Timestamp'] / 1e15
        temp_df = temp_df.reset_index()
        fig = px.line(temp_df, x='index', y="roll_speed", title="Yaw Speed" + "graph")
        fig_str_html = pio.to_html(fig, include_plotlyjs=True, full_html=False)
        fig_str_svg = pio.to_image(fig, format='svg', width=900).decode()
        self.validation_result['Roll_Speed']['plot'] = fig_str_svg


    def calculate_yaw_speed(self, df):
        temp_df = df.copy()[['sSmartEyeGT.HeadHeading', 'sSmartEyeGT.UserTimeStamp']]
        temp_df.dropna(subset=['sSmartEyeGT.HeadHeading', 'sSmartEyeGT.UserTimeStamp'], inplace=True)
        temp_df['yaw_del'] = temp_df['sSmartEyeGT.HeadHeading'].diff().shift(-1)
        temp_df['time_del'] = temp_df['sSmartEyeGT.UserTimeStamp'].diff().shift(-1)
        temp_df['yaw_speed'] = temp_df['yaw_del'] / temp_df['time_del']
        temp_df['sSmartEyeGT.RealTimeClock'] = temp_df[['sSmartEyeGT.UserTimeStamp']].dropna(how='any')
        temp_df['time(x1e+15)'] = temp_df['sSmartEyeGT.UserTimeStamp'] / 1e15
        # temp_df['sSmartEyeGT.RealTimeClock_epoch'] = (temp_df['sSmartEyeGT.UserTimeStamp']-10000000*11644473600)*100 / 1e9
        # temp_df.to_csv('yaw_speed_stuff.csv')
        fig = px.line(temp_df, x='time(x1e+15)', y="yaw_speed", title="Yaw Speed" + "graph")
        fig_str_html = pio.to_html(fig, include_plotlyjs=True, full_html=False)
        fig_str_svg = pio.to_image(fig, format='svg', width=900).decode()
        self.validation_result['Yaw_Speed']['plot'] = fig_str_svg

    def calculate_pitch_speed(self,df):
        temp_df = df.copy()[['sSmartEyeGT.HeadPitch', 'sSmartEyeGT.RealTimeClock']]
        temp_df.dropna(subset=['sSmartEyeGT.HeadPitch', 'sSmartEyeGT.RealTimeClock'],inplace=True)
        temp_df.dropna()
        temp_df['pitch_del'] = temp_df['sSmartEyeGT.HeadPitch'].diff().shift(-1)
        temp_df['time_del'] = temp_df['sSmartEyeGT.RealTimeClock'].diff().shift(-1)
        temp_df['pitch_speed'] = temp_df['pitch_del'] / temp_df['time_del']
        temp_df['time(x1e+15)'] = temp_df['sSmartEyeGT.RealTimeClock'] / 1e15
        fig = px.line(temp_df, x='time(x1e+15)', y="pitch_speed", title="Pitch Speed" + "graph")
        fig_str_html = pio.to_html(fig, include_plotlyjs=True, full_html=False)
        fig_str_svg = pio.to_image(fig, format='svg', width=900).decode()
        self.validation_result['Pitch_Speed']['plot'] = fig_str_svg

    def calculate_roll_speed(self, df):
        temp_df = df.copy()[['sSmartEyeGT.HeadRoll', 'sSmartEyeGT.RealTimeClock']]
        temp_df.dropna(subset=['sSmartEyeGT.HeadRoll', 'sSmartEyeGT.RealTimeClock'],inplace=True)
        temp_df.dropna()
        temp_df['roll_del'] = temp_df['sSmartEyeGT.HeadRoll'].diff().shift(-1)
        temp_df['time_del'] = temp_df['sSmartEyeGT.RealTimeClock'].diff().shift(-1)
        temp_df['roll_speed'] = temp_df['roll_del'] / temp_df['time_del']
        temp_df['time(x1e+15)'] = temp_df['sSmartEyeGT.RealTimeClock'] / 1e15
        fig = px.line(temp_df, x='time(x1e+15)', y="roll_speed", title="Yaw Speed" + "graph")
        fig_str_html = pio.to_html(fig, include_plotlyjs=True, full_html=False)
        fig_str_svg = pio.to_image(fig, format='svg', width=900).decode()
        self.validation_result['Roll_Speed']['plot'] = fig_str_svg













