from PyQt5.QtCore import *

import pandas as pd
import numpy as np
from Tools.BIST_A.ValidationEngine import validation_criteria
import plotly.express as px
import plotly.io as pio
# from dash import Dash,dcc,html
from base64 import b64encode
import io
import logging

logger = logging.getLogger(__name__)

class AngularErrorValidation(QObject):
    # Validation status signal
    # FAIL = 0
    # PASS = 1
    # ERROR = 2
    # RUNNING = 3
    validation_status = pyqtSlot(int)

    def __init__(self, logger):
        self.logger = logger
        self.validation_result = {}

    def validate(self, df, data):
        poi_list = df['POI_Name'].tolist()
        self.unique_poi_names = list(set(poi_list))
        temp_df = df.copy()[['frameNumber', 'POI_Name', 'AngularAccuracy']]
        temp_df2 = temp_df.groupby(['POI_Name'])
        for poi in self.unique_poi_names:
            if str(poi) != 'nan':
                fig_str_svg = '<div></div>'
                unique_poi_dict = {'average_error':'NOT APPLICABLE','plot' : '<div>NOT APPLICABLE</div>'}
                poi_group_df = temp_df2.get_group(poi)
                average_angular_error = poi_group_df['AngularAccuracy'].mean()
                average_angular_error = average_angular_error.round(3)
                fig = px.line(poi_group_df, x='frameNumber', y="AngularAccuracy", title=poi+"graph")
                fig_str_html = pio.to_html(fig, include_plotlyjs=True, full_html=False)
                fig_str_svg = pio.to_image(fig, format='svg', width=900).decode()
                unique_poi_dict['average_error'] = average_angular_error
                unique_poi_dict['plot'] = fig_str_svg
                self.validation_result[str(poi)] = unique_poi_dict
        return self.validation_result