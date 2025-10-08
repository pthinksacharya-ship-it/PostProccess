import traceback

from PyQt5.QtCore import *

import pandas as pd
import xml.etree.ElementTree as ET
import json
import logging

logger = logging.getLogger(__name__)

class SystemValidation(QObject):
    # Validation status signal
    # FAIL = 0
    # PASS = 1
    # ERROR = 2
    # RUNNING = 3
    validation_status = pyqtSignal(int)

    def __init__(self, logger):
        self.logger = logger
        self.validation_result = {}


    def validate(self, df, data):
        logger.info("System Validation started")
        self.validation_result['MPIC_System_validation'] = self.__MPIC_System_validation(data)
        self.validation_result['OptiTrack_System_validation'] = self.__OptiTrack_System_validation(data)
        self.validation_result['Kinect_System_validation'] = self.__Kinect_System_validation(data)
        self.validation_result['SmartEye_System_validation'] = self.__SmartEye_System_validation(data)
        self.validation_result['Intel_System_validation'] = self.__Intel_System_validation(data)
        logger.info("System Validation Completed")
        return self.validation_result

    #MPIC
    def __MPIC_System_validation(self, data):

        validation_result = {'System_Connection_and_Stability' : {}}
        try:
            mpic_conn_status = int(data['system_validation_info']['Validation']['ConnectionStatus']['MPIC']['Status_Cam0'])
            mpic_reprojection_status = data['system_validation_info']['Validation']['System']['RMSE_MPIC_Cam0']

            validation_result['System_Connection_and_Stability']['mpic_conn_status'] = mpic_conn_status
            validation_result['System_Connection_and_Stability']['mpic_reprojection_status'] = mpic_reprojection_status
            validation_result['System_Connection_and_Stability']['error'] = False
            validation_result['System_Connection_and_Stability']['error_msg'] = None

        except Exception as err:
            self.logger.log(f"Error occurred in __MPIC_System_validation.", logging.ERROR)
            self.logger.log(f"Error traceback : {traceback.format_exc()}.", logging.ERROR)
            #ToDo : Replicate try block here
            validation_result['System_Connection_and_Stability']['error'] = True
            validation_result['System_Connection_and_Stability']['error_msg'] = str(err)

        return validation_result

    #OptiTrack
    def __OptiTrack_System_validation(self, data):

        validation_result = {'System_Connection_and_Stability': {}}
        try:
            ot_conn_status = int(data['system_validation_info']['Validation']['ConnectionStatus']['OptiTrack']['Status_Cam0'])
            ot_reprojection_status = data['system_validation_info']['Validation']['System']['RMSE_Opti_Cam0']

            validation_result['System_Connection_and_Stability']['OptiTrack_conn_status'] = ot_conn_status
            validation_result['System_Connection_and_Stability']['OptiTrack_reprojection_status'] = ot_reprojection_status
            validation_result['System_Connection_and_Stability']['error'] = False
            validation_result['System_Connection_and_Stability']['error_msg'] = None

        except Exception as err:
            self.logger.log(f"Error occurred in __OptiTrack_System_validation.", logging.ERROR)
            self.logger.log(f"Error traceback : {traceback.format_exc()}.", logging.ERROR)
            validation_result['System_Connection_and_Stability']['error'] = True
            validation_result['System_Connection_and_Stability']['error_msg'] = str(err)

        return validation_result

    #Kinect
    def __Kinect_System_validation(self, data):

        validation_result = {'System_Connection_and_Stability': {}}
        try:
            kinect_conn_status = int(data['system_validation_info']['Validation']['ConnectionStatus']['DepthKinect']['Status_Cam0'])
            kinect_reprojection_status = data['system_validation_info']['Validation']['System']['RMSE_Kinect_Cam0']

            validation_result['System_Connection_and_Stability']['Kinect_conn_status'] = kinect_conn_status
            validation_result['System_Connection_and_Stability']['Kinect_reprojection_status'] = kinect_reprojection_status
            validation_result['System_Connection_and_Stability']['error'] = False
            validation_result['System_Connection_and_Stability']['error_msg'] = None

        except Exception as err:
            self.logger.log(f"Error occurred in __Kinect_System_validation.", logging.ERROR)
            self.logger.log(f"Error traceback : {traceback.format_exc()}.", logging.ERROR)
            validation_result['System_Connection_and_Stability']['error'] = True
            validation_result['System_Connection_and_Stability']['error_msg'] = str(err)

        return validation_result

    #SmartEye
    def __SmartEye_System_validation(self, data):
        validation_result = {'System_Connection_and_Stability': {}}
        try:
            sme_conn_status = int(data['system_validation_info']['Validation']['ConnectionStatus']['SME']['Status'])
            validation_result['System_Connection_and_Stability']['SmartEye_conn_status'] = sme_conn_status
            validation_result['System_Connection_and_Stability']['error'] = False
            validation_result['System_Connection_and_Stability']['error_msg'] = None

        except Exception as err:
            self.logger.log(f"Error occurred in __SmartEye_System_validation.", logging.ERROR)
            self.logger.log(f"Error traceback : {traceback.format_exc()}.", logging.ERROR)
            sme_conn_status = ''
            validation_result['System_Connection_and_Stability']['SmartEye_conn_status'] = sme_conn_status
            validation_result['System_Connection_and_Stability']['error'] = True
            validation_result['System_Connection_and_Stability']['error_msg'] = str(err)

        return validation_result

    #Intel
    def __Intel_System_validation(self, data):

        validation_result = {'System_Connection_and_Stability': {}}
        try:
            intel_conn_status = int(data['system_validation_info']['Validation']['ConnectionStatus']['DepthKinect']['Status_Cam0'])
            intel_reprojection_status = data['system_validation_info']['Validation']['System']['RMSE_Kinect_Cam0']

            validation_result['System_Connection_and_Stability']['Intel_conn_status'] = intel_conn_status
            validation_result['System_Connection_and_Stability']['Intel_reprojection_status'] = intel_reprojection_status
            validation_result['System_Connection_and_Stability']['error'] = False
            validation_result['System_Connection_and_Stability']['error_msg'] = None

        except Exception as err:
            validation_result['System_Connection_and_Stability']['error'] = True
            validation_result['System_Connection_and_Stability']['error_msg'] = str(err)

        return validation_result

if __name__ == '__main__':
    obj = SystemValidation()
    data = json.load(open(r'C:\WORK\MPIC\BIST-ANALYSER-OFFLINE-2.0\DataValidation\data.json', 'r'))
    # print(df.columns.values)
    obj.validate(None,data)
    print(obj.validation_result)