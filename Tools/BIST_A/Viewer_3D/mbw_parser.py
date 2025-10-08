import re
import numpy as np
import json
import pandas as pd
import matplotlib.pyplot as plt

### PART A ####
# Parsing a sew file

def get_car_type(mbw_dict):
    print("mbw dict",mbw_dict, type(mbw_dict))
    # mbw_dict = exec(mbw_dict)
    # print("mbw dict", mbw_dict, type(mbw_dict))
    return mbw_dict['car_type'].upper()

def get_world_model(mbw_dict,car_type='LHD'):
    """
    Converts sew_text to World Model
    """
    screen_detected = mbw_dict['ROI']
    screens_dict = dict()
    world_model_dict = dict()
    for each_screen in screen_detected:
        # each_screen = screen_detected[1]
        # each_screen = re.sub(r'(\s*Screen\s*:\s*{\s*)','', each_screen)
        # each_screen = re.sub(r'}','', each_screen)
        # screen_definitions = each_screen.split("\n")

        # for each_screen_definitions in screen_definitions:
        #     # print(each_screen_definitions)
        #     name = re.findall(r'(name\s*=\s*\"[a-zA-Z0-9 ,-_"()\n]+\")',each_screen_definitions)
        #     upperLeft = re.findall(r'(upperLeft\s*=\s*[a-zA-Z0-9 ,-_"()\n]+)',each_screen_definitions)
        #     xAxis = re.findall(r'(xAxis\s*=\s*[a-zA-Z0-9 ,-_"()\n]+)',each_screen_definitions)
        #     yAxis = re.findall(r'(yAxis\s*=\s*[a-zA-Z0-9 ,-_"()\n]+)',each_screen_definitions)
        #     size = re.findall(r'(size\s*=\s*[a-zA-Z0-9 ,-_"()\n]+)',each_screen_definitions)
        #     resolution = re.findall(r'(resolution\s*=\s*[a-zA-Z0-9 ,-_"()\n]+)',each_screen_definitions)
        #
        #     if len(name) > 0:
        #         name_info = re.sub(r'name\s*=\s*','',name[0]).replace('\"','').strip()
        #     if len(upperLeft) > 0:
        #         upperLeft_info = list(map(float,re.sub('upperLeft\s*=\s*','',upperLeft[0]).strip().split(",")))
        #     if len(xAxis) > 0:
        #         xAxis_info = list(map(float,re.sub('xAxis\s*=\s*','',xAxis[0]).strip().split(",")))
        #     if len(yAxis) > 0:
        #         yAxis_info = list(map(float,re.sub('yAxis\s*=\s*','',yAxis[0]).strip().split(",")))
        #     if len(size) > 0:
        #         size_info = list(map(float,re.sub('size\s*=\s*','',size[0]).strip().split(",")))
        #     if len(resolution) > 0:
        #         resolution_info = list(map(float,re.sub('resolution\s*=\s*','',resolution[0]).strip().split(",")))

        name_info = each_screen['name']
        upperLeft_info = each_screen['upperLeft']
        xAxis_info = each_screen['xAxis']
        yAxis_info = each_screen['yAxis']
        size_info = each_screen['size']
        resolution_info = each_screen['resolution']

        # print(name_info)
        # print({"upperLeft" : upperLeft_info, "xAxis" : xAxis_info, "yAxis": yAxis_info, "size": size_info, "resolution": resolution_info})
        screens_dict[name_info] = {"upperLeft" : upperLeft_info,
                                   "xAxis" : xAxis_info,
                                   "yAxis": yAxis_info,
                                   "size": size_info,
                                   "resolution": resolution_info}

        # Because we know all the sew created were in this format.
        # if we use some custom sew then calculation of pt_B and pt_C will vary.
        pt_A = np.array(upperLeft_info)
        pt_B = pt_A + np.array(xAxis_info)
        pt_C = pt_A - np.array(yAxis_info)
        # print(np.array(upperLeft_info)+np.array(xAxis_info))

        if car_type == 'LHD':

         world_model_dict[name_info] =  \
             {
                "x_A_LHD": pt_A[0],
                "x_A_RHD": 0,
                "y_A_LHD": pt_A[1],
                "y_A_RHD": 0,
                "z_A_LHD": pt_A[2],
                "z_A_RHD": 0,
                "x_B_LHD": pt_B[0],
                "x_B_RHD": 0,
                "y_B_LHD": pt_B[1],
                "y_B_RHD": 0,
                "z_B_LHD": pt_B[2],
                "z_B_RHD": 0,
                "x_C_LHD": pt_C[0],
                "x_C_RHD": 0,
                "y_C_LHD": pt_C[1],
                "y_C_RHD": 0,
                "z_C_LHD": pt_C[2],
                "z_C_RHD": 0,
                "x_A_LHD_VCS": 0,
                "y_A_LHD_VCS": 0,
                "z_A_LHD_VCS": 0,
                "x_B_LHD_VCS": 0,
                "y_B_LHD_VCS": 0,
                "z_B_LHD_VCS": 0,
                "x_C_LHD_VCS": 0,
                "y_C_LHD_VCS": 0,
                "z_C_LHD_VCS": 0,
                "X-Axis_x_LHD":xAxis_info[0],
                "X-Axis_y_LHD":xAxis_info[1],
                "X-Axis_z_LHD":xAxis_info[2],
                "Y-Axis_x_LHD":yAxis_info[0],
                "Y-Axis_y_LHD":yAxis_info[1],
                "Y-Axis_z_LHD":yAxis_info[2],
                "Length_x_LHD":size_info[0],
                "Length_y_LHD":size_info[1],
                "x_A_RHD_VCS": 0,
                "y_A_RHD_VCS": 0,
                "z_A_RHD_VCS": 0,
                "x_B_RHD_VCS": 0,
                "y_B_RHD_VCS": 0,
                "z_B_RHD_VCS": 0,
                "x_C_RHD_VCS": 0,
                "y_C_RHD_VCS": 0,
                "z_C_RHD_VCS": 0,
                "X-Axis_x_RHD": 0,
                "X-Axis_y_RHD": 0,
                "X-Axis_z_RHD": 0,
                "Y-Axis_x_RHD": 0,
                "Y-Axis_y_RHD": 0,
                "Y-Axis_z_RHD": 0,
                "Length_x_RHD": 0,
                "Length_y_RHD":0
            }
        else:
            world_model_dict[name_info] = \
                {
                    "x_A_LHD": 0,
                    "x_A_RHD": pt_A[0],
                    "y_A_LHD": 0,
                    "y_A_RHD": pt_A[1],
                    "z_A_LHD": 0,
                    "z_A_RHD": pt_A[2],
                    "x_B_LHD": 0,
                    "x_B_RHD": pt_B[0],
                    "y_B_LHD": 0,
                    "y_B_RHD": pt_B[1],
                    "z_B_LHD": 0,
                    "z_B_RHD": pt_B[2],
                    "x_C_LHD": 0,
                    "x_C_RHD": pt_C[0],
                    "y_C_LHD": 0,
                    "y_C_RHD": pt_C[1],
                    "z_C_LHD": 0,
                    "z_C_RHD": pt_C[2],
                    "x_A_LHD_VCS": 0,
                    "y_A_LHD_VCS": 0,
                    "z_A_LHD_VCS": 0,
                    "x_B_LHD_VCS": 0,
                    "y_B_LHD_VCS": 0,
                    "z_B_LHD_VCS": 0,
                    "x_C_LHD_VCS": 0,
                    "y_C_LHD_VCS": 0,
                    "z_C_LHD_VCS": 0,
                    "X-Axis_x_LHD": 0,
                    "X-Axis_y_LHD": 0,
                    "X-Axis_z_LHD": 0,
                    "Y-Axis_x_LHD": 0,
                    "Y-Axis_y_LHD": 0,
                    "Y-Axis_z_LHD": 0,
                    "Length_x_LHD": 0,
                    "Length_y_LHD": 0,
                    "x_A_RHD_VCS": 0,
                    "y_A_RHD_VCS": 0,
                    "z_A_RHD_VCS": 0,
                    "x_B_RHD_VCS": 0,
                    "y_B_RHD_VCS": 0,
                    "z_B_RHD_VCS": 0,
                    "x_C_RHD_VCS": 0,
                    "y_C_RHD_VCS": 0,
                    "z_C_RHD_VCS": 0,
                    "X-Axis_x_RHD": xAxis_info[0],
                    "X-Axis_y_RHD": xAxis_info[1],
                    "X-Axis_z_RHD": xAxis_info[2],
                    "Y-Axis_x_RHD": yAxis_info[0],
                    "Y-Axis_y_RHD": yAxis_info[1],
                    "Y-Axis_z_RHD": yAxis_info[2],
                    "Length_x_RHD": size_info[0],
                    "Length_y_RHD": size_info[1]
                }
        # break
    return world_model_dict

def get_poi_model(mbw_dict):
    points_detected = mbw_dict['POI']
    points_dict = dict()
    for each_point in points_detected:
        # each_point = points_detected[0]
        pt_name_info = each_point['name']
        center_info = each_point['center']
        points_dict[pt_name_info]= {'x': center_info[0] ,
                                    'y': center_info[1] ,
                                    'z': center_info[2]
                                    }
        # points_dict[pt_name_info]['y'] = center_info[1]
        # points_dict[pt_name_info]['z'] = center_info[2]


    # print(points_dict)
    return points_dict

def get_roi_from_poi(mbw_dict):
    points_detected = mbw_dict['POI']
    points_dict = dict()
    for each_point in points_detected:
        pt_name_info = each_point['name']
        roi_name_info = each_point['Parent_ROI']
        points_dict[pt_name_info] = roi_name_info
    return points_dict

### PART B ####
# Finding the point in 3D and 2D measured in ROI plane.
def get_projected_pt_on_ROI(P, ROI, world_model,car_type='LHD'):

    A = np.array(
        [world_model[ROI][f'x_A_{car_type}'],
         world_model[ROI][f'y_A_{car_type}'],
         world_model[ROI][f'z_A_{car_type}']])
    B = np.array(
        [world_model[ROI][f'x_B_{car_type}'],
         world_model[ROI][f'y_B_{car_type}'],
         world_model[ROI][f'z_B_{car_type}']])
    C = np.array(
        [world_model[ROI][f'x_C_{car_type}'],
         world_model[ROI][f'y_C_{car_type}'],
         world_model[ROI][f'z_C_{car_type}']])
    X_axis = np.array(
        [world_model[ROI][f'X-Axis_x_{car_type}'],
         world_model[ROI][f'X-Axis_y_{car_type}'],
         world_model[ROI][f'X-Axis_z_{car_type}']])

    Y_axis = np.array(
        [world_model[ROI][f'Y-Axis_x_{car_type}'],
         world_model[ROI][f'Y-Axis_y_{car_type}'],
         world_model[ROI][f'Y-Axis_z_{car_type}']])*-1

    Length_x = world_model[ROI][f'Length_x_{car_type}']
    Length_y = world_model[ROI][f'Length_y_{car_type}']

    X_axis_hat = X_axis / np.linalg.norm(X_axis)
    Y_axis_hat = Y_axis / np.linalg.norm(Y_axis)

    N = np.cross(X_axis_hat, Y_axis_hat)
    V = P - A

    dist = np.dot(N, V)
    projected_P = P - dist * N

    # print(np.linalg.norm(projected_P-A))
    # check = np.dot(projected_P-A,N)
    # print(check)

    s1 = np.linalg.norm(A - projected_P)
    s2 = np.linalg.norm(A - B)
    s3 = np.linalg.norm(B - projected_P)

    s = (s1 + s2 + s3) / 2
    area = (s * (s - s1) * (s - s2) * (s - s3)) ** 0.5

    y = (area * 2) / s2

    s1 = np.linalg.norm(A - projected_P)
    s2 = np.linalg.norm(A - C)
    s3 = np.linalg.norm(C - projected_P)

    s = (s1 + s2 + s3) / 2
    area = (s * (s - s1) * (s - s2) * (s - s3)) ** 0.5
    x = (area * 2) / s2

    projected_P_2D = (x / Length_x, y / Length_y)
    # print(projected_P_2D)

    return projected_P, projected_P_2D


# spain_mbw_file = open("C:\\Users\\SARKASO\\Documents\\Viewer_3D\\mbw_files\\ROI_World_Model_LHD_118_596_13032023.mbw","r")
# spain_mbw_dict = json.load(spain_mbw_file)
# spain_car_type = get_car_type(spain_mbw_dict)
# spain_world_model = get_world_model(spain_mbw_dict,car_type='RHD')
# print(spain_car_type)
# print(spain_world_model)
# print(spain_mbw_dict['POI'])
# india_car_type = get_car_type(india_sew_text)
# print(get_world_model(india_sew_text,car_type='LHD'))
# print(india_car_type)
#
# spain_sew_file = open("C:\\Users\\SARKASO\\Desktop\\CheckSew\\X118-596_13102022.sew","r")
# spain_sew_text = spain_sew_file.read()
# spain_car_type = get_car_type(spain_sew_text)
# print(spain_car_type)