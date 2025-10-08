import os
import json
import pprint
import logging
import pandas as pd
from numpyencoder import NumpyEncoder

class metadata_database:
    def __init__(self, csv_filename, logger):
        self.dictionary = {}
        self.dataframe = None
        self.csv_filename = csv_filename
        self.req_number = 0
        self.tagging_info_data_present = False
        self.tagging_info_data = None
        self.logger = logger

    def push(self, data):
        temp_dict = {}
        if data['image_header'] != {'None': None}:
            temp_dict['image_header'] = data['image_header']
        if data['sme_data'] != {'None': None}:
            temp_dict['sme_data'] = data['sme_data']
        if data['opti_track_data'] != {'None': None}:
            temp_dict['opti_track_data'] = data['opti_track_data']
        if data['depth_header_kinect'] != {'None': None}:
            temp_dict['depth_header_kinect'] = data['depth_header_kinect']
        if data['viewer_3d_variables'] != {'None': None}:
            temp_dict['viewer_3d_variables'] = data['viewer_3d_variables']
        if data['Eye_gaze'] != {'None': None}:
            temp_dict['Eye_gaze'] = data['Eye_gaze']
        self.dictionary[data['file_path']] = temp_dict

    def convert_dict_to_df(self):
        no_of_elems = len(self.dictionary)
        result_list = [{}] * no_of_elems
        ind = 0
        for key, value in self.dictionary.items():
            keys = value.keys()
            result_list[ind] = {'file_path' : key}
            if 'image_header' in keys:
                result_list[ind].update(value['image_header'])
            if 'sme_data' in keys:
                result_list[ind].update(value['sme_data'])
            if 'opti_track_data' in keys:
                result_list[ind].update(value['opti_track_data'])
            if 'depth_header_kinect' in keys:
                result_list[ind].update(value['depth_header_kinect'])
            if 'viewer_3d_variables' in keys:
                result_list[ind].update(value['viewer_3d_variables'])
            if 'Eye_gaze' in keys:
                result_list[ind].update(value['Eye_gaze'])
            ind += 1
        self.dataframe = pd.DataFrame.from_dict(result_list)
        if self.tagging_info_data_present:
            self.dataframe = self.dataframe.merge(self.tagging_info_data, how='left', on='frameNumber')
            # self.dataframe.to_csv("trail.csv")

    def push1(self, data):
        dfs_to_concatenate = []
        temp_df0 = pd.DataFrame(columns=['file_path'])
        temp_df0.loc[0] = [data['file_path']]
        dfs_to_concatenate.append(temp_df0)
        if data['image_header'] != {'None': None}:
            temp_df1 = pd.DataFrame([data['image_header']], columns=data['image_header'].keys())
            dfs_to_concatenate.append(temp_df1)
        if data['sme_data'] != {'None': None}:
            temp_df2 = pd.DataFrame([data['sme_data']], columns=data['sme_data'].keys())
            dfs_to_concatenate.append(temp_df2)
        if data['opti_track_data'] != {'None': None}:
            temp_df3 = pd.DataFrame([data['opti_track_data']], columns=data['opti_track_data'].keys())
            dfs_to_concatenate.append(temp_df3)
        if data['depth_header_kinect'] != {'None': None}:
            temp_df4 = pd.DataFrame([data['depth_header_kinect']], columns=data['depth_header_kinect'].keys())
            dfs_to_concatenate.append(temp_df4)
        if not self.dataframe is None:
            temp_df = pd.concat(dfs_to_concatenate, axis=1).reset_index(drop=True)
            self.dataframe = pd.concat([self.dataframe, temp_df], axis=0)
        else:
            self.dataframe = pd.concat(dfs_to_concatenate, axis=1).reset_index(drop=True)
        if self.req_number % 100 == 0:
            self.save()
        self.req_number += 1

    def save(self):
        self.logger.log("Converting metadata dictionary to dataframe", logging.INFO)
        self.convert_dict_to_df()
        self.logger.log("Conversion successful", logging.INFO)
        with open(self.csv_filename.replace(".csv",".json"), "w") as outfile:
            dict_string = json.dumps(self.dictionary, cls=NumpyEncoder)
            json.dump(dict_string, outfile, indent=4)
            self.logger.log(f"{os.path.basename(self.csv_filename.replace('.csv','.json'))} saved.", logging.INFO)
        self.dataframe.to_csv(self.csv_filename)
        self.logger.log(f"{os.path.basename(self.csv_filename)} saved.", logging.INFO)

    def add_tagging_info_to_df(self, tagging_info):
        self.tagging_info_data = tagging_info
        self.tagging_info_data_present = True


