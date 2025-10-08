"""
Module : Data Transformation Module
version : 7.0
Description : Data Transformation module does the following
             Transformations:
                    a. SmartEye_to_MPICCameraOpenCV_Point3D: Transform any 3D point from SmartEye/Chesssboard to MPIC Camera Co-ordinate
                    b. MPICCameraOpenCV_Point3D_to_SmartEye: Transform any 3D point from MPIC Camera Co-ordinate system to Smarteye/Chessboard
                    c. SmartEye_to_MPICCameraOpenCV_HeadOrientation: Transform Head Orientation (Yaw, Pitch, Roll) from SmartEye/Chessboard to MPIC Camera Co-ordinate
                    d. SmartEye_to_MPICCameraOpenCV_EyeGaze: Transform Eye Gaze (Yaw, Pitch) from SmartEye / Chessboard to MPIC Camera Co-ordinate
                    e. SmartEye_TrueEyeGaze_EulerAngles: Transform true gaze vector to Yaw,Pitch in SmartEye/ Chessboard
                    f. MPICCameraOpenCV_to_VCS_Point3D: Transform any 3D point from MPIC Camera Co-ordinate to VCS
                    g. MPICCameraOpenCV_to_VCS_HeadOrientation: Transform Head Orientation (Yaw, Pitch, Roll) from MPIC Camera Co-ordinate to VCS
                    h. MPICCameraOpenCV_to_VCS_EyeGaze: Transform Eye Gaze (Yaw, Pitch) from MPIC Camera Co-ordinate to VCS
                    i. VCS_to_SmartEye_Point3D: Transform any 3D point from VCS to SmartEye/Chessboard
                    j. Project_HeadOrientation_into_MPICImagePlane: Project Head co-ordinate frame from MPIC Camera co-ordinate system to image plane 
                    k. Project_EyeGaze_into_MPICImagePlane: Project Eye gaze vectors from MPIC Camera co-ordinate system into image plane 
                    l. Project_Point3D_into_MPICImagePlane: Project 3D facial landmarks from MPIC Camera co-ordinate system to image plane
                    m. generate_MPICCameraDepth: Depth data transformation from MS Kinect camera to MPIC camera (pixel correspondence support)
                    n. MPIC_HeadOrientation_in_Chessboard: HO transformed to SDC definition in Chessboard CS using SmartEye
                    o. MPIC_HO_in_Chessboard_to_MPICCameraOpenCV: SDC HO transformed to MPIC Coordinate system using SmartEye
                    p. Iris_points: Iris 2D points in MPIC image plane
                    q. Get_Single_Intersection_HO_3D: Get Single 3D intersection point of HO-Z vector with ROI and ROI name (Chessboard CS)
                    r. Get_Closest_Intersection_HO_3D: Get closest 3D intersection point of HO-Z vector with ROI and ROI name (Chessboard CS)
                    s. Get_Closest_Intersection_2D: Get closest 2D intersection point of HO-Z vector with ROI (Chessboard CS)
                    t. Get_All_World_Intersection_HO_3D: Get all 3D intersection point of HO-Z vector with ROI and ROI name (Chessboard CS)
                    u. Get_All_World_Intersection_HO_2D: Get all 2D intersection point of HO-Z vector with ROI (Chessboard CS)
                    v. OptiTrack_to_SmartEye_HeadOrientation: Transform Head Orientation (Yaw, Pitch, Roll) from OptiTrack (OptiTrack HeadFrame) to SmartEye Co-ordinate (SmartEye HeadFrame)
                    w. OptiTrack_to_Chessboard_Point3D: Transform any 3D point from OptiTrack to SmartEye Co-ordinate
                    x. OptiTrack_Point3D_annotation_tracking: Tracking any 3D point annotation done using probe in OptiTrack Coordinate System
                    y. Get_Single_Intersection_3D: Get Single 3D intersection point of Gaze vector with ROI and intersected ROI name in chessboard coordinate system
                    z. Get_Single_Intersection_3D_MPIC: Get Single 3D intersection point of Gaze vector with ROI and intersected ROI name in MPIC coordinate system
                    a1. Get_Single_Intersection_3D_VCS: Get Single 3D intersection point of Gaze vector with ROI and intersected ROI name in VCS
                    b1. Get_All_World_Intersection_3D_archive: (Function has been archived and a better version is avialable with the name Get_All_World_Intersection_3D) Get All world intersection points of Gaze Vector with ROI and intersected ROI names with inputs in MPIC coordinate system and available Calibration between MPIC and Chessboard
                    c1. OptiTrack_Point3D_annotation_tracking_MultipleFrames: 3D point transformation from reference frame to multiple frames for Optitrack CS
                    d1. OptiTrack_to_SmartEye_HeadOrientation_MultipleFrames: Transform y,p,r from OptiTrack to CB coordinate and MPIC headframe y,p,r for multiple frames
                    e1. SDC_HeadFrame_EulerAngles_Chessboard: OptiTrack fiducials (CB CS) to SDC y,p,r in Chessboard co-ordinate system 
                    f1. MPICHeadFrame_EulerAngles_inChessboard: OptiTrack fiducials (CB CS) to MPIC HF y,p,r in Chessboard co-ordinate system
                    g1. Head_Bounding_Box: Gives output as HeadBB
                    h1. OT_MarkerBoundingBox_MPICImagePlane: Bounding box for markers in MPIC image
                    i1. OT_MarkerBoundingBox_MPICImagePlane_2: Bounding box for markers in MPIC image approach 2 (Better)
                    j1: MPIC_TrueEyeGaze_EulerAngles: To get True gaze yaw,pitch values (MPIC CS) if POIs are in MPIC CS
                    k1: Get_All_World_Intersection_3D: Replacement to the archived function with better implementation to get all world intersection points of a Vector with ROI and intersected ROI names
                    l1: Get_All_World_Intersection_3D_VCS: Same function as above but for VCS
                    m1: ROImapping_3D_to_2D: Gives mapping from a 3D point to 2D on a ROI
                    n1: ROImapping_2D_to_3D: Gives mapping from a 2D point to 3D on a ROI
                    o1: MPICHeadFrame_EulerAngles_inMPIC: OptiTrack fiducials (MPIC CS) to MPIC HF y,p,r in MPIC co-ordinate system
                    p1: MPICCameraOpenCV_to_Chessboard_HeadOrientation: Transforms Yaw,pitch,roll from MPIC to Chessboard CS
                    q1: VCS_to_MPICCameraOpenCV_Point3D: Transforms a 3D point from VCS to OpenCV MPIC CS
                    r1: VCS_to_MPICCameraOpenCV_Orientation: Transforms Yaw,pitch,roll from VCS CS to MPIC CS
                    s1: Chessboard_to_VCS_Point3D: Transforms a 3D point from Chessboard to VCS
                    
            MBWorld:
                    a. Generate_WorldModel_from_MBW: To get worldmodel from the input MBW
                    b. Get_POIWorld_from_MBW: To get POI info from mbw into a dictionary format
                    c. Transform_MBW_MPIC_to_Chessboard: Transforms MBW from MPIC CS to CB CS
                    d. Transform_MBW_Chessboard_to_MPIC: Transforms MBW from CB CS to MPIC CS
                    e. flip_MBW: Flipping MBW file that is in MPIC CS and find out what POI falls in which ROI after flipping
                    f. Create_MBW_from_CADexcel: To create MBW file from Excel file with CAD details of a car
                    g. Transform_MBW_MPIC_to_VCS: Transforms MBW from MPIC CS to VCS
                    h: Transform_MBW_Chessboard_to_VCS: Transforms MBW from CB CS to VCS
                        
Author : Sharma, Manthan (623) <manthan.sharma@mercedes-benz.com>
Reviewer : Kumrawat, Anshul (623) <anshul.kumrawat@mercedes-benz.com> and Kumar, Vignan (623) <vignan.kumar@mercedes-benz.com>
Owner : Data Team - Ground Truth Systems
Release Date : <27/09/2024>
"""


import numpy as np
import cv2
from scipy.spatial.transform import Rotation
import os 
import pandas as pd
import logging


class Transformations:
    def __init__(self,display_flag=True):

        
        self.display_flag=display_flag
        self.wcs_offset = False
        self.HD = 'LHD'
        # Rotation Matrix from Chessboard to MPIC Camera OpenCV - Default (Camera Yaw = 0, Pitch = 180, Roll = 0)
        self.R_Chessboard_to_MPICCameraOpenCV = self.Chessboard_EulerAngles_to_RotationMatrix(0, 180, 0)
        #self.R_Chessboard_to_MPICCameraOpenCV = np.array([[1,0,0],[0,-1,0],[0,0,-1]])

        # Translation Vector from Chessboard to MPIC Camera OpenCV - Default (No translation)
        self.T_Chessboard_to_MPICCameraOpenCV = np.array([0, 0, 0]).reshape(3,1)

        # Rotation Matrix from VCS to MPIC Camera CAD - Default (Camera Yaw = 0, Pitch = 0, Roll = 0)
        #self.R_VCS_to_MPICCameraCAD = self.VCS_EulerAngles_to_RotationMatrix(0, 0, 0)
        self.R_VCS_to_MPICCameraCAD = self.VCS_EulerAngles_to_RotationMatrix(-1, 8, 0)

        # Translation Vector from VCS to MPIC Camera CAD - Default (No translation)
        self.T_VCS_to_MPICCameraCAD = np.array([0, 0, 0]).reshape(3,1)

        # Rotation Matrix from MPIC Camera OpenCV to MPIC Camera CAD - Default
        self.R_MPICCameraOpenCV_to_MPICCameraCAD = np.array([[ 0, 0, 1],
                                                             [-1, 0, 0],
                                                             [ 0,-1, 0]])

        # Translation Vector from MPIC Camera OpenCV to MPIC Camera CAD - Default (No Translation)
        self.T_MPICCameraOpenCV_to_MPICCameraCAD = np.array([0,0,0]).reshape(3,1)

        # Rotation Matrix from MPIC Camera OpenCV to VCS - Default
        self.R_MPICCameraOpenCV_to_VCS = np.identity(3)

        # Rotation Matrix from Chessboard to Kinect Camera Color - Default
        self.R_Chessboard_to_KinectCameraColor = np.identity(3)

        # Translation Vector from Chessboard to Kinect Camera Color - Default
        self.T_Chessboard_to_KinectCameraColor = np.array([0,0,0]).reshape(3,1)

        # Rotation Matrix from Kinect Camera Color to Depth - Default
        self.R_KinectCameraColor_to_KinectCameraDepth = np.array([[0.99999315, -0.0035523318, 0.0010230618],
                                                                  [0.0036268004, 0.99633116, -0.085504815],
                                                                  [-0.00071556686, 0.085507944, 0.99633723]])

        # Translation Vector from Kinect Camera Color to Depth - Default
        self.T_KinectCameraColor_to_KinectCameraDepth = np.array([0.032127731,0.0026160334,-0.0038315516]).reshape(3,1)
		
		# OptiTrack to Chessboard Transformations- Default
        self.R_OptiTrack_to_Chessboard=np.eye(3)
        self.T_OptiTrack_to_Chessboard= np.array([0,0,0])

		# Image flipping- Default
        self.flip=0
        
		# Image size- Default
        self.img_size=np.array([2592,1944])
        
        #SME y,p,r at OptiTrack neutral position
        self.yaw_Sme_at_OptiNeutral=0
        self.pitch_Sme_at_OptiNeutral=0
        self.roll_Sme_at_OptiNeutral=0
        
        self.dist=[0.2 ,0.4, 0.8, 1.]
        self.mf=[2901.197052,1494.77844238,774.94462331,656.87306722]
        #self.func=interp1d(self.dist,self.mf,kind='cubic')
        self.func=np.poly1d(np.polyfit(self.dist, self.mf, 3))
        if self.display_flag:
            print('WARNING :: Please initialize with initialize() method before using ... \n')
            print('Expected inputs :')
            print(':param wcs_offset: Expected input True/False')
            print(':param R_Chessboard_to_MPICCameraOpenCV: Expected input as numpy array of size (3,3)')
            print(':param T_Chessboard_to_MPICCameraOpenCV: Expected input as numpy array of size (3,1)')
            print(':param R_VCS_to_MPICCameraCAD: Expected input Camera_Yaw, Camera_Pitch, Camera_Roll as numpy array of size (3,1) in Degrees')
            print(':param T_VCS_to_MPICCameraCAD: Expected input Camera_x, Camera_y, Camera_z as numpy array of size (3,1)')
            print(':param R_MPICCameraOpenCV_to_MPICCameraCAD:')
            print(':param T_MPICCameraOpenCV_to_MPICCameraCAD:')
            print(':param R_Chessboard_to_KinectCameraColor:')
            print(':param T_Chessboard_to_KinectCameraColor:')
            print(':param R_KinectCameraColor_to_KinectCameraDepth:')
            print(':param T_KinectCameraColor_to_KinectCameraDepth:')
            print(':param R_OptiTrack_to_Chessboard:')
            print(':param T_OptiTrack_to_Chessboard:')
            print(':param yaw_Sme_at_OptiNeutral:')
            print(':param pitch_Sme_at_OptiNeutral:')
            print(':param roll_Sme_at_OptiNeutral:')
            print(':param worldmodel_data:')
            print(':param flip:')
            print(':param img_size:')
            print(':param HD:')

    def initialize(self, wcs_offset=None,
                   R_Chessboard_to_MPICCameraOpenCV=None,
                   T_Chessboard_to_MPICCameraOpenCV=None,
                   R_VCS_to_MPICCameraCAD=None,
                   T_VCS_to_MPICCameraCAD=None,
                   R_MPICCameraOpenCV_to_MPICCameraCAD=None,
                   T_MPICCameraOpenCV_to_MPICCameraCAD=None,
                   R_Chessboard_to_KinectCameraColor=None,
                   T_Chessboard_to_KinectCameraColor=None,
                   R_KinectCameraColor_to_KinectCameraDepth=None,
                   T_KinectCameraColor_to_KinectCameraDepth=None,
                   R_OptiTrack_to_Chessboard=None,
                   T_OptiTrack_to_Chessboard=None,
                   yaw_Sme_at_OptiNeutral= None,
                   pitch_Sme_at_OptiNeutral= None,
                   roll_Sme_at_OptiNeutral= None,
                   worldmodel_data=None,
                   flip=None,
                   img_size=None,
                   HD=None):


        """
        Refer GT concept documentation for details

        :param wcs_offset: Expected input True/False
        :param R_Chessboard_to_MPICCameraOpenCV: Expected input as numpy array of size (3,3)
        :param T_Chessboard_to_MPICCameraOpenCV: Expected input as numpy array of size (3,1)
        :param R_VCS_to_MPICCameraCAD: Expected input Camera_Yaw, Camera_Pitch, Camera_Roll as numpy array of size (3,1)
        :param T_VCS_to_MPICCameraCAD: Expected input Camera_x, Camera_y, Camera_z as numpy array of size (3,1)
        :param R_MPICCameraOpenCV_to_MPICCameraCAD: Expected input as numpy array of size (3,3)
        :param T_MPICCameraOpenCV_to_MPICCameraCAD: Expected input as numpy array of size (3,1)
        :param R_Chessboard_to_KinectCameraColor: Expected input as numpy array of size (3,3)
        :param T_Chessboard_to_KinectCameraColor: Expected input as numpy array of size (3,1)
        :param R_KinectCameraColor_to_KinectCameraDepth: Excpected input as numpy array of size (3,3)
        :param T_KinectCameraColor_to_KinectCameraDepth: Expected input as numpy array of size (3,1)
        :param R_OptiTrack_to_Chessboard: Expected input as numpy array of size (3,3)
        :param T_OptiTrack_to_Chessboard: Expected input as numpy array of size (3,1)
        :param yaw_Sme_at_OptiNeutral: Expected input Sme yaw in radians
        :param pitch_Sme_at_OptiNeutral: Expected input Sme pitch in radians
        :param roll_Sme_at_OptiNeutral: Expected input Sme roll in radians
        :param worldmodel_data: Expected input .sew file in JSON format
        :param flip: Expected input 0 (for unflipped) or 1 (for fipped)
        :param img_size: Expected input shape of image as numpy array of size (2,)
        :param HD: Expected input steering type LHD or RHD in string format
        :return: Shows what all params are set by user and what all params are set to default
        """
        
        # Initializing WCS offset
        if wcs_offset is None:
            if self.display_flag:
                print('WCS offset is not set. Will default to {}\n'.format(str(self.wcs_offset)))
        else:
            self.wcs_offset = wcs_offset
            if self.display_flag:
                print('WCS offset is set to {}\n'.format(str(self.wcs_offset)))

        # Initializing R_Chessboard_to_MPICCameraOpenCV
        if R_Chessboard_to_MPICCameraOpenCV is None:
            if self.display_flag:
                print('R_Chessboard_to_MPICCameraOpenCV is not set. Will default to \n{}\n'.format(str(self.R_Chessboard_to_MPICCameraOpenCV)))
        else:
            self.R_Chessboard_to_MPICCameraOpenCV = R_Chessboard_to_MPICCameraOpenCV
            if self.display_flag:
                print('R_Chessboard_to_MPICCameraOpenCV is set to \n{}\n'.format(str(self.R_Chessboard_to_MPICCameraOpenCV)))

        #Initializing T_Chessboard_to_MPICCameraOpenCV
        if T_Chessboard_to_MPICCameraOpenCV is None:
            if self.display_flag:
                print('T_Chessboard_to_MPICCameraOpenCV is not set. Will default to {}\n'.format(str(self.T_Chessboard_to_MPICCameraOpenCV)))
        else:
            self.T_Chessboard_to_MPICCameraOpenCV = T_Chessboard_to_MPICCameraOpenCV
            if self.display_flag:
                print('T_Chessboard_to_MPICCameraOpenCV is set to {}\n'.format(str(self.T_Chessboard_to_MPICCameraOpenCV)))

        # Initializing R_VCS_to_MPICCameraCAD
        if R_VCS_to_MPICCameraCAD is None:
            if self.display_flag:
                print('R_VCS_to_MPICCameraCAD is not set. Will default to \n{}\n'.format(str(self.R_VCS_to_MPICCameraCAD)))
        else:
            self.R_VCS_to_MPICCameraCAD = self.VCS_EulerAngles_to_RotationMatrix(R_VCS_to_MPICCameraCAD[0],
                                                                                   R_VCS_to_MPICCameraCAD[1],
                                                                                   R_VCS_to_MPICCameraCAD[2])
            if self.display_flag:
                print('R_VCS_to_MPICCameraCAD is set to \n{}\n'.format(str(self.R_VCS_to_MPICCameraCAD)))

        # Initializing T_VCS_to_MPICCameraCAD
        if T_VCS_to_MPICCameraCAD is None:
            if self.display_flag:
                print('T_VCS_to_MPICCameraCAD is not set. Will default to \n{}\n'.format(str(self.T_VCS_to_MPICCameraCAD)))
        else:
            self.T_VCS_to_MPICCameraCAD = T_VCS_to_MPICCameraCAD
            if self.display_flag:
                print('T_VCS_to_MPICCameraCAD is set to \n{}\n'.format(str(self.T_VCS_to_MPICCameraCAD)))

        # Initializing R_MPICCameraOpenCV_to_MPICCameraCAD
        if R_MPICCameraOpenCV_to_MPICCameraCAD is None:
            if self.display_flag:
                print('R_MPICCameraOpenCV_to_MPICCameraCAD is not set. Will default to \n{}\n'.format(str(self.R_MPICCameraOpenCV_to_MPICCameraCAD)))
        else:
            self.R_MPICCameraOpenCV_to_MPICCameraCAD = R_MPICCameraOpenCV_to_MPICCameraCAD
            if self.display_flag:
                print('R_MPICCameraOpenCV_to_MPICCameraCAD is set to \n{}\n'.format(str(self.R_MPICCameraOpenCV_to_MPICCameraCAD)))

        # Initializing T_MPICCameraOpenCV_to_MPICCameraCAD
        if T_MPICCameraOpenCV_to_MPICCameraCAD is None:
            if self.display_flag:
                print('T_MPICCameraOpenCV_to_MPICCameraCAD is not set. Will default to {}\n'.format(str(self.T_MPICCameraOpenCV_to_MPICCameraCAD)))
        else:
            self.T_MPICCameraOpenCV_to_MPICCameraCAD= T_MPICCameraOpenCV_to_MPICCameraCAD
            if self.display_flag:
                print('T_MPICCameraOpenCV_to_MPICCameraCAD is set to {}\n'.format(str(self.T_MPICCameraOpenCV_to_MPICCameraCAD)))

        # Initializing MPICCameraOpenCV_to_VCS
        self.R_MPICCameraOpenCV_to_VCS = np.matmul(self.R_VCS_to_MPICCameraCAD, self.R_MPICCameraOpenCV_to_MPICCameraCAD)
        if self.display_flag:
            print('R_MPICCameraOpenCV_to_VCS is set to \n{}\n'.format(str(self.R_MPICCameraOpenCV_to_VCS)))

        # Initializing R_Chessboard_to_KinectCameraColor
        if R_Chessboard_to_KinectCameraColor is None:
            if self.display_flag:
                print('R_Chessboard_to_KinectCameraColor is not set. Will default to \n{}\n'.format(str(self.R_Chessboard_to_KinectCameraColor)))
        else:
            self.R_Chessboard_to_KinectCameraColor = R_Chessboard_to_KinectCameraColor
            if self.display_flag:
                print('R_Chessboard_to_KinectCameraColor is set to \n{}\n'.format(str(self.R_Chessboard_to_KinectCameraColor)))

        # Initializing T_Chessboard_to_KinectCameraColor
        if T_Chessboard_to_KinectCameraColor is None:
            if self.display_flag:
                print('T_Chessboard_to_KinectCameraColor is not set. Will default to {}\n'.format(str(self.T_Chessboard_to_KinectCameraColor)))
        else:
            self.T_Chessboard_to_KinectCameraColor = T_Chessboard_to_KinectCameraColor
            if self.display_flag:
                print('T_Chessboard_to_KinectCameraColor is set to {}\n'.format(str(self.T_Chessboard_to_KinectCameraColor)))
                
        # Initializing R_Chessboard_to_KinectCameraColor
        if R_KinectCameraColor_to_KinectCameraDepth is None:
            if self.display_flag:
                print('R_KinectCameraColor_to_KinectCameraDepth is not set. Will default to \n{}\n'.format(str(self.R_KinectCameraColor_to_KinectCameraDepth)))
        else:
            self.R_KinectCameraColor_to_KinectCameraDepth = R_KinectCameraColor_to_KinectCameraDepth
            if self.display_flag:
                print('R_Chessboard_to_KinectCameraColor is set to \n{}\n'.format(str(self.R_KinectCameraColor_to_KinectCameraDepth)))

        # Initializing T_Chessboard_to_KinectCameraColor
        if T_KinectCameraColor_to_KinectCameraDepth is None:
            if self.display_flag:
                print('T_KinectCameraColor_to_KinectCameraDepth is not set. Will default to {}\n'.format(str(self.T_KinectCameraColor_to_KinectCameraDepth)))
        else:
            self.T_KinectCameraColor_to_KinectCameraDepth = T_KinectCameraColor_to_KinectCameraDepth
            if self.display_flag:
                print('T_Chessboard_to_KinectCameraColor is set to {}\n'.format(str(self.T_KinectCameraColor_to_KinectCameraDepth)))
        
        # Initializing R_OptiTrack_to_Chessboard
        if R_OptiTrack_to_Chessboard is None:
            if self.display_flag:
                print('R_OptiTrack_to_Chessboard is not set. Will default to \n{}\n'.format(str(self.R_OptiTrack_to_Chessboard)))
        else:
            self.R_OptiTrack_to_Chessboard = R_OptiTrack_to_Chessboard
            if self.display_flag:
                print('R_OptiTrack_to_Chessboard is set to \n{}\n'.format(str(self.R_OptiTrack_to_Chessboard)))

        # Initializing T_OptiTrack_to_Chessboard
        if T_OptiTrack_to_Chessboard is None:
            if self.display_flag:
                print('T_OptiTrack_to_Chessboard is not set. Will default to {}\n'.format(str(self.T_OptiTrack_to_Chessboard)))
        else:
            self.T_OptiTrack_to_Chessboard = T_OptiTrack_to_Chessboard
            if self.display_flag:
                print('T_OptiTrack_to_Chessboard is set to {}\n'.format(str(self.T_OptiTrack_to_Chessboard)))
        
        if yaw_Sme_at_OptiNeutral is None:
            if self.display_flag:
                print('yaw_Sme_at_OptiNeutral is not set. Will default to {}\n'.format(str(self.yaw_Sme_at_OptiNeutral)))
        else:
            self.yaw_Sme_at_OptiNeutral = yaw_Sme_at_OptiNeutral
            if self.display_flag:
                print('yaw_Sme_at_OptiNeutral is set to {}\n'.format(str(self.yaw_Sme_at_OptiNeutral)))
            
        if pitch_Sme_at_OptiNeutral is None:
            if self.display_flag:
                print('pitch_Sme_at_OptiNeutral is not set. Will default to {}\n'.format(str(self.pitch_Sme_at_OptiNeutral)))
        else:
            self.pitch_Sme_at_OptiNeutral = pitch_Sme_at_OptiNeutral
            if self.display_flag:
                print('pitch_Sme_at_OptiNeutral is set to {}\n'.format(str(self.pitch_Sme_at_OptiNeutral)))
            
        if roll_Sme_at_OptiNeutral is None:
            if self.display_flag:
                print('roll_Sme_at_OptiNeutral is not set. Will default to {}\n'.format(str(self.roll_Sme_at_OptiNeutral)))
        else:
            self.roll_Sme_at_OptiNeutral = roll_Sme_at_OptiNeutral
            if self.display_flag:
                print('roll_Sme_at_OptiNeutral is set to {}\n'.format(str(self.roll_Sme_at_OptiNeutral)))
        
        
        if worldmodel_data is None:
            if self.display_flag:
                print('worldmodel_data is not set. Will default to None')
        else:
           obj_temp=MBWorld()
           worldmodel_data=obj_temp.Generate_WorldModel_from_MBW(worldmodel_data)
           self.worldmodel_data = worldmodel_data
           if self.display_flag:
               print('worldmodel_data is set')
           
        if flip is None:
            if self.display_flag:
                print('flip flag is not set. Will default to 0 i.e. Unflipped')
        else:
           self.flip = flip
           if self.display_flag:
               print('flip flag is set to {}\n'.format(str(self.flip)))
           
        if img_size is None:
            if self.display_flag:
                print('Image size is not set. Will default to (2592,1944)')
        else:
           self.img_size = img_size
           if self.display_flag:
               print('Image size is set to {}'.format(str(self.img_size)))

        if HD is None:
            if self.display_flag:
                print('HD is not set. Will default to {}\n'.format(str(self.HD)))
        else:
            self.HD = HD
            if self.display_flag:
                print('HD is set to {}\n'.format(str(self.HD)))
            

    def SmartEye_to_MPICCameraOpenCV_Point3D(self, point):
        """
        Refer GT concept documentation for details
        
        :Intialization required: R_Chessboard_to_MPICCameraOpenCV and T_Chessboard_to_MPICCameraOpenCV. Flip flag: Flip flag: If needed

        :param point: Chessboard 3D point as numpy array of size (3,N)
        :return: Transformed point in MPIC camera OpenCV as numpy array of size (3,N). Unit of the output will be same as the unit of  T_Chessboard_to_MPICCameraOpenCV
        """
        if self.flip==0:
            return np.matmul(self.R_Chessboard_to_MPICCameraOpenCV, point.reshape(3,-1)) + self.T_Chessboard_to_MPICCameraOpenCV.reshape(3,1)
        else:
            pt= np.matmul(self.R_Chessboard_to_MPICCameraOpenCV, point.reshape(3,-1)) + self.T_Chessboard_to_MPICCameraOpenCV.reshape(3,1)
            pt[0,:]=-1*pt[0,:]
            return pt
        
    def MPICCameraOpenCV_Point3D_to_SmartEye(self, point):
        """
        Refer GT concept documentation for details
        
        :Intialization required: R_Chessboard_to_MPICCameraOpenCV and T_Chessboard_to_MPICCameraOpenCV.

        :param point: MPIC 3D point as numpy array of size (3,N)
        :return: Transformed point in Chessboard as numpy array of size (3,N). Unit of the output will be same as the unit of  T_Chessboard_to_MPICCameraOpenCV
        """
        return np.matmul(self.R_Chessboard_to_MPICCameraOpenCV.T, point.reshape(3,-1)- self.T_Chessboard_to_MPICCameraOpenCV.reshape(3,1)) 

    def SmartEye_to_MPICCameraOpenCV_HeadOrientation(self, alpha, beta, gamma):
        """
        Refer GT concept documentation for details
        
        :Intialization required: R_Chessboard_to_MPICCameraOpenCV. Flip flag: If needed
        
        :param alpha: SmartEye/Chessboard head yaw w.r.t. chessboard Y axis. Counter clockwise rotation is considered -ve in Chessboard. Unit : Degrees
        :param beta:  SmartEye/Chessboard head pitch w.r.t. chessboard X axis. Counter clockwise rotation is considered -ve in Chessboard. Unit : Degrees
        :param gamma: SmartEye/Chessboard head roll w.r.t. chessboard Z axis. Unit : Degree
        :return: Head orientation Yaw, Pitch and Roll w.r.t. MPIC camera co-ordinate OpenCV. Unit : Degrees
        """

        alpha = -alpha
        beta = -beta

        # Equivalent rotation matrix of the concerned head orientation (yaw, pitch, roll) in SmartEye
        R_HO_Chessboard = self.Chessboard_EulerAngles_to_RotationMatrix(alpha, beta, gamma)

        # Transformed rotation matrix w.r.t. MPIC camera OpenCV
        R_HO_MPICCameraOpenCV = np.matmul(self.R_Chessboard_to_MPICCameraOpenCV, R_HO_Chessboard)

        # Calculate rotations from transformed head orientation rotation matrix in MPIC Camera OpenCV
        alpha_MPICCameraOpenCV = np.arctan(R_HO_MPICCameraOpenCV[0,2]/R_HO_MPICCameraOpenCV[2,2])
        beta_MPICCameraOpenCV = np.arcsin(R_HO_MPICCameraOpenCV[1,2])
        gamma_MPICCameraOpenCV = -np.arctan(R_HO_MPICCameraOpenCV[1,0]/R_HO_MPICCameraOpenCV[1,1])
        
        if not self.flip:
        # Return output
            return (180/np.pi)*alpha_MPICCameraOpenCV, (180/np.pi)*beta_MPICCameraOpenCV, (180/np.pi)*gamma_MPICCameraOpenCV
        else:
            return -(180/np.pi)*alpha_MPICCameraOpenCV, (180/np.pi)*beta_MPICCameraOpenCV, -(180/np.pi)*gamma_MPICCameraOpenCV


    def SmartEye_to_MPICCameraOpenCV_HeadOrientation_tan2(self, alpha, beta, gamma):
        """
        Refer GT concept documentation for details
        
        :Intialization required: R_Chessboard_to_MPICCameraOpenCV. Flip flag: If needed

        :param alpha: SmartEye/Chessboard head yaw w.r.t. chessboard Y axis. Counter clockwise rotation is considered -ve in Chessboard. Unit : Degrees
        :param beta:  SmartEye/Chessboard head pitch w.r.t. chessboard X axis. Counter clockwise rotation is considered -ve in Chessboard. Unit : Degrees
        :param gamma: SmartEye/Chessboard head roll w.r.t. chessboard Z axis. Unit : Degree
        :return: Head orientation Yaw, Pitch and Roll w.r.t. MPIC camera co-ordinate OpenCV. Unit : Degrees
        """

        alpha = -alpha
        beta = -beta

        # Equivalent rotation matrix of the concerned head orientation (yaw, pitch, roll) in SmartEye
        R_HO_Chessboard = self.Chessboard_EulerAngles_to_RotationMatrix(alpha, beta, gamma)

        # Transformed rotation matrix w.r.t. MPIC camera OpenCV
        R_HO_MPICCameraOpenCV = np.matmul(self.R_Chessboard_to_MPICCameraOpenCV, R_HO_Chessboard)

        # Calculate rotations from transformed head orientation rotation matrix in MPIC Camera OpenCV
        alpha_MPICCameraOpenCV = np.arctan2(-R_HO_MPICCameraOpenCV[0,2],-R_HO_MPICCameraOpenCV[2,2])
        beta_MPICCameraOpenCV = np.arcsin(R_HO_MPICCameraOpenCV[1,2])
        gamma_MPICCameraOpenCV = np.arctan2(R_HO_MPICCameraOpenCV[1,0],-R_HO_MPICCameraOpenCV[1,1])
        
        if not self.flip:
        # Return output
            return (180/np.pi)*alpha_MPICCameraOpenCV, (180/np.pi)*beta_MPICCameraOpenCV, (180/np.pi)*gamma_MPICCameraOpenCV
        else:
            return -(180/np.pi)*alpha_MPICCameraOpenCV, (180/np.pi)*beta_MPICCameraOpenCV, -(180/np.pi)*gamma_MPICCameraOpenCV
        
    
    def SmartEye_to_MPICCameraOpenCV_EyeGaze(self, alpha, beta):
        """
        Refer GT concept documentation for details
        
        :Intialization required: R_Chessboard_to_MPICCameraOpenCV. Flip flag: If needed

        :param alpha: SmartEye/Chessboard eye yaw w.r.t. chessboard Y axis. Counter clockwise rotation is considered -ve in Chessboard. Unit : Degrees
        :param beta:  SmartEye/Chessboard head pitch w.r.t. chessboard X axis. Counter clockwise rotation is considered -ve in Chessboard. Unit : Degrees
        :return: Eye gaze Yaw, Pitch, Roll=0 w.r.t. MPIC camera co-ordinate OpenCV. Unit : Degrees
        """

        alpha = -alpha
        beta = -beta
        gamma = 0

        # Equivalent rotation matrix of the concerned eye gaze (yaw, pitch) in SmartEye
        R_EG_Chessboard = self.Chessboard_EulerAngles_to_RotationMatrix(alpha, beta, gamma)

        # Transformed rotation matrix w.r.t. MPIC camera OpenCV
        R_EG_MPICCameraOpenCV = np.matmul(self.R_Chessboard_to_MPICCameraOpenCV, R_EG_Chessboard)

        # Calculate rotations from transformed eye gaze rotation matrix in MPIC Camera OpenCV
        alpha_MPICCameraOpenCV = np.arctan(R_EG_MPICCameraOpenCV[0,2]/R_EG_MPICCameraOpenCV[2,2])
        beta_MPICCameraOpenCV = np.arcsin(R_EG_MPICCameraOpenCV[1,2])
        gamma_MPICCameraOpenCV = 0
        
        if self.flip==0:
            return (180/np.pi)*alpha_MPICCameraOpenCV, (180/np.pi)*beta_MPICCameraOpenCV, (180/np.pi)*gamma_MPICCameraOpenCV
        else:
            return -(180/np.pi)*alpha_MPICCameraOpenCV, (180/np.pi)*beta_MPICCameraOpenCV, (180/np.pi)*gamma_MPICCameraOpenCV
        
    def SmartEye_to_MPICCameraOpenCV_EyeGaze_tan2(self, alpha, beta):
        """
        Refer GT concept documentation for details
        
        :Intialization required: R_Chessboard_to_MPICCameraOpenCV. Flip flag: If needed

        :param alpha: SmartEye/Chessboard eye yaw w.r.t. chessboard Y axis. Counter clockwise rotation is considered -ve in Chessboard. Unit : Degrees
        :param beta:  SmartEye/Chessboard head pitch w.r.t. chessboard X axis. Counter clockwise rotation is considered -ve in Chessboard. Unit : Degrees
        :return: Eye gaze Yaw, Pitch, Roll=0 w.r.t. MPIC camera co-ordinate OpenCV. Unit : Degrees
        """

        alpha = -alpha
        beta = -beta
        gamma = 0

        # Equivalent rotation matrix of the concerned eye gaze (yaw, pitch) in SmartEye
        R_EG_Chessboard = self.Chessboard_EulerAngles_to_RotationMatrix(alpha, beta, gamma)

        # Transformed rotation matrix w.r.t. MPIC camera OpenCV
        R_EG_MPICCameraOpenCV = np.matmul(self.R_Chessboard_to_MPICCameraOpenCV, R_EG_Chessboard)

        # Calculate rotations from transformed eye gaze rotation matrix in MPIC Camera OpenCV
        alpha_MPICCameraOpenCV = np.arctan2(-R_EG_MPICCameraOpenCV[0,2],-R_EG_MPICCameraOpenCV[2,2])
        beta_MPICCameraOpenCV = np.arcsin(R_EG_MPICCameraOpenCV[1,2])
        gamma_MPICCameraOpenCV = 0
        
        if self.flip==0:
            return (180/np.pi)*alpha_MPICCameraOpenCV, (180/np.pi)*beta_MPICCameraOpenCV, (180/np.pi)*gamma_MPICCameraOpenCV
        else:
            return -(180/np.pi)*alpha_MPICCameraOpenCV, (180/np.pi)*beta_MPICCameraOpenCV, (180/np.pi)*gamma_MPICCameraOpenCV


    def SmartEye_TrueEyeGaze_EulerAngles(self, vector):
        """
        Refer GT concept documentation for details

        :param vector: SmartEye/Chessboard True Eye Gaze Vector as numpy array of size (3,1)
        :return: True Eye Gaze Heading and True Eye Gaze Pitch in CB CS as numpy array of size (2,1). Unit in degrees.
        """
        alpha = (180/np.pi)*np.arctan(vector[0]/vector[2])
        beta = -(180/np.pi)*np.arctan(vector[1]/(np.sqrt(vector[0]**2 + vector[2]**2)))

        return np.vstack([-alpha, -beta])
    
    def SmartEye_TrueEyeGaze_EulerAngles_tan2(self, vector):
        """
        Refer GT concept documentation for details

        :param vector: SmartEye/Chessboard True Eye Gaze Vector as numpy array of size (3,1)
        :return: True Eye Gaze Headibnh ng and True Eye Gaze Pitch in CB CS as numpy array of size (2,1). Unit in degrees.
        """
        alpha = (180/np.pi)*np.arctan2(vector[0],vector[2])
        beta = (180/np.pi)*np.arctan2(-vector[1],(np.sqrt(vector[0]**2 + vector[2]**2)))

        return np.vstack([-alpha, -beta])

    
    def MPICCameraOpenCV_to_VCS_Point3D(self, point):
        """
        
        :Intialization required: R_VCS_to_MPICCameraCAD and T_VCS_to_MPICCameraCAD

        :param point: MPIC Camera OpenCV 3D point as numpy array of size (3,1). Unit to be same as T_VCS_to_MPICCameraCAD
        :return: Transformed point in VCS as numpy array of size (3,1). Unit of point would be same as T_VCS_to_MPICCameraCAD
        """
        return np.matmul(self.R_MPICCameraOpenCV_to_VCS, point) + self.T_VCS_to_MPICCameraCAD

    def MPICCameraOpenCV_to_VCS_HeadOrientation(self, alpha, beta, gamma):
        """
        Refer GT concept documentation for details

        :Intialization required: R_VCS_to_MPICCameraCAD
        
        :param alpha: Head orientation yaw w.r.t. MPIC camera OpenCV Y axis in degrees
        :param beta: Head orientation pitch w.r.t. MPIC camera OpenCV X axis in degrees
        :param gamma: Head orientation roll w.r.t. MPIC camera OpenCV Z axis in degrees
        :return: Transformed yaw,pitch,roll in VCS in degrees
        """

        # Equivalent head rotation matrix for given head yaw, pitch, roll w.r.t. MPIC Camera OpenCV co-ordinates
        R_HO_MPICCameraOpenCV = self.MPICCameraOpenCV_EulerAngles_to_RotationMatrix(alpha, beta, gamma)

        # Transformed head rotation matrix in VCS
        R_HO_VCS = np.matmul(self.R_MPICCameraOpenCV_to_VCS, R_HO_MPICCameraOpenCV)

        # Calculate rotations from transformed head orientation rotation matrix in VCS
        alpha_vcs = np.arctan(R_HO_VCS[1,2]/R_HO_VCS[0,2])
        beta_vcs = np.arcsin(R_HO_VCS[2,2])
        gamma_vcs = -np.arctan(R_HO_VCS[2,0]/R_HO_VCS[2,1])

        return (180/np.pi)*alpha_vcs, (180/np.pi)*beta_vcs, (180/np.pi)*gamma_vcs
    
    def MPICCameraOpenCV_to_VCS_HeadOrientation_tan2(self, alpha, beta, gamma):
        """
        Refer GT concept documentation for details
        
        :Intialization required: R_VCS_to_MPICCameraCAD
        
        :param alpha: Head orientation yaw w.r.t. MPIC camera OpenCV Y axis in degrees
        :param beta: Head orientation pitch w.r.t. MPIC camera OpenCV X axis in degrees
        :param gamma: Head orientation roll w.r.t. MPIC camera OpenCV Z axis in degrees
        :return: Transformed yaw,pitch,roll in VCS in degrees
        """

        # Equivalent head rotation matrix for given head yaw, pitch, roll w.r.t. MPIC Camera OpenCV co-ordinates
        R_HO_MPICCameraOpenCV = self.MPICCameraOpenCV_EulerAngles_to_RotationMatrix(alpha, beta, gamma)

        # Transformed head rotation matrix in VCS
        R_HO_VCS = np.matmul(self.R_MPICCameraOpenCV_to_VCS, R_HO_MPICCameraOpenCV)

        # Calculate rotations from transformed head orientation rotation matrix in VCS
        alpha_vcs = np.arctan2(-R_HO_VCS[1,2],-R_HO_VCS[0,2])
        beta_vcs = np.arcsin(R_HO_VCS[2,2])
        gamma_vcs = np.arctan2(-R_HO_VCS[2,0],R_HO_VCS[2,1])

        return (180/np.pi)*alpha_vcs, (180/np.pi)*beta_vcs, (180/np.pi)*gamma_vcs

    def MPICCameraOpenCV_to_VCS_EyeGaze(self, alpha, beta):
        """
        Refer GT concept documentation for details

        :Intialization required: R_VCS_to_MPICCameraCAD        

        :param alpha: Eye yaw w.r.t. MPIC camera OpenCV Y axis. In degrees
        :param beta: Eye pitch w.r.t. MPIC camera OpenCV X axis. In degrees
        :return: Transformed Yaw,Pitch in VCS in degrees
        """

        gamma = 0

        # Equivalent eye gaze rotation matrix for given eye gaze yaw, pitch w.r.t. MPIC Camera OpenCV co-ordinates
        R_EG_MPICCameraOpenCV = self.MPICCameraOpenCV_EulerAngles_to_RotationMatrix(alpha, beta, gamma)

        # Transformed eye gaze rotation matrix in VCS
        R_EG_VCS = np.matmul(self.R_MPICCameraOpenCV_to_VCS, R_EG_MPICCameraOpenCV)

        # Calculate rotations from transformed head orientation rotation matrix in VCS
        alpha_vcs = np.arctan(R_EG_VCS[1, 2] / R_EG_VCS[0, 2])
        beta_vcs = np.arcsin(R_EG_VCS[2, 2])
        gamma_vcs = 0

        return (180 / np.pi) * alpha_vcs, (180 / np.pi) * beta_vcs, (180 / np.pi) * gamma_vcs,
    
    def MPICCameraOpenCV_to_VCS_EyeGaze_tan2(self, alpha, beta):
        """
        Refer GT concept documentation for details

        :Intialization required: R_VCS_to_MPICCameraCAD

        :param alpha: Eye yaw w.r.t. MPIC camera OpenCV Y axis. In degrees
        :param beta: Eye pitch w.r.t. MPIC camera OpenCV X axis. In degrees
        :return: Transformed Yaw,Pitch in VCS in degrees
        """                                

        gamma = 0

        # Equivalent eye gaze rotation matrix for given eye gaze yaw, pitch w.r.t. MPIC Camera OpenCV co-ordinates
        R_EG_MPICCameraOpenCV = self.MPICCameraOpenCV_EulerAngles_to_RotationMatrix(alpha, beta, gamma)

        # Transformed eye gaze rotation matrix in VCS
        R_EG_VCS = np.matmul(self.R_MPICCameraOpenCV_to_VCS, R_EG_MPICCameraOpenCV)

        # Calculate rotations from transformed head orientation rotation matrix in VCS
        alpha_vcs = np.arctan2(-R_EG_VCS[1, 2],-R_EG_VCS[0, 2])
        beta_vcs = np.arcsin(R_EG_VCS[2, 2])
        gamma_vcs = 0

        return (180 / np.pi) * alpha_vcs, (180 / np.pi) * beta_vcs, (180 / np.pi) * gamma_vcs,


    def VCS_to_SmartEye_Point3D(self, point):
        """
        Refer GT concept documentation for details
        
        :Intialization required: R_VCS_to_MPICCameraCAD and T_VCS_to_MPICCameraCAD
        
        :param point: VCS 3D point as numpy array of size (3,N). Unit to be same as T_VCS_to_MPICCameraCAD
        :return: Transformed point in SmartEye/Chessboard/ as numpy array of size (3,N). Unit will be same as T_VCS_to_MPICCameraCAD
        """
        point_MPICCameraOpenCV = np.matmul(self.R_MPICCameraOpenCV_to_VCS.T, point- self.T_VCS_to_MPICCameraCAD)
        point_SmartEye = self.MPICCameraOpenCV_Point3D_to_SmartEye(point_MPICCameraOpenCV)

        return point_SmartEye

    def Project_HeadOrientation_into_MPICImagePlane(self, Head_center_aptiv, Ho, intrinsic_params, basis = np.array([[1,0,0], [0,1,0], [0,0,1]])):
        """
        Refer GT concept documentation for details
        
        :Intialization required: Flip flag: If needed

        :param Head_center_aptiv: Head center in MPIC coordinate system which is also head co-ordinate frame origin as numpy array of size (1,3)
        :param Ho: Head orientation in MPIC coordinate system as dictionary of Head Yaw, Pitch and Roll. Unit : Radians
        :param intrinsic_params: A dictionary containing camera matrix and distortion co-efficients.
                                 Camera matrix should be of size (3,3).
                                 Distortion co-efficients should be of size (14,)
        :return: 3 vectors of length 0.1 meters from head center along HeadFrame basis rotated according to head orientation, transformed w.r.t.
                 MPIC camera OpenCV and projected into image plane.
        """
        yaw = Ho['yaw'] * (180 / np.pi)
        pitch = Ho['pitch'] * (180 / np.pi)
        roll = Ho['roll'] * (180 / np.pi)

        K = intrinsic_params['camera_matrix']
        dist = intrinsic_params['dist_coeffs']
        
        R = self.MPICCameraOpenCV_EulerAngles_to_RotationMatrix(yaw, pitch, roll)
        x_dir = np.matmul(R, basis[0])
        y_dir = np.matmul(R, basis[1])
        z_dir = np.matmul(R, basis[2])
        if self.flip==0:
            yaw = Ho['yaw'] * (180 / np.pi)
            pitch = Ho['pitch'] * (180 / np.pi)
            roll = Ho['roll'] * (180 / np.pi)
            R = self.MPICCameraOpenCV_EulerAngles_to_RotationMatrix(yaw, pitch, roll)
            
            x_pt= cv2.projectPoints(0.1 * x_dir.reshape(3, 1) + Head_center_aptiv.reshape(3, 1), np.eye(3),
                                     np.array([0., 0., 0.]), K, dist)[0]
            y_pt= cv2.projectPoints(0.1 * y_dir.reshape(3, 1) + Head_center_aptiv.reshape(3, 1), np.eye(3),
                                     np.array([0., 0., 0.]), K, dist)[0]
            z_pt = cv2.projectPoints(0.1 * z_dir.reshape(3, 1) + Head_center_aptiv.reshape(3, 1), np.eye(3),
                                     np.array([0., 0., 0.]), K, dist)[0]
            
        else:
            K[0,2]=-1*K[0,2]
            x_pt= cv2.projectPoints(0.1 * x_dir.reshape(3, 1) + Head_center_aptiv.reshape(3, 1), np.eye(3),
                                     np.array([0., 0., 0.]), K, dist)[0]
            y_pt= cv2.projectPoints(0.1 * y_dir.reshape(3, 1) + Head_center_aptiv.reshape(3, 1), np.eye(3),
                                     np.array([0., 0., 0.]), K, dist)[0]
            z_pt = cv2.projectPoints(0.1 * z_dir.reshape(3, 1) + Head_center_aptiv.reshape(3, 1), np.eye(3),
                                     np.array([0., 0., 0.]), K, dist)[0]
            x_pt= x_pt.reshape(len(x_pt),2)
            y_pt= y_pt.reshape(len(y_pt),2)
            z_pt= z_pt.reshape(len(z_pt),2)
            x_pt[:,0]=self.img_size[0]+x_pt[:,0]
            y_pt[:,0]=self.img_size[0]+y_pt[:,0]
            z_pt[:,0]=self.img_size[0]+z_pt[:,0]
            K[0,2]=-1*K[0,2]
            
        return x_pt, y_pt, z_pt

    def Project_EyeGaze_into_MPICImagePlane(self, Gaze_center_aptiv, Gaze_orientation, intrinsic_params):
        """
        Refer GT concept documentation for details
        
        :Intialization required: Flip flag: If needed

        :param Gaze_center_aptiv: Left or right eye gaze origin in MPIC coordinate system, shape (3,)
        :param Gaze_orientation: Left or right eye gaze orientation in MPIC coordinate system, as dictionary of eye gaze Yaw and Pitch. Unit : Radians
        :param intrinsic_params: A dictionary containing camera matrix and distortion co-efficients.
                                 Camera matrix should be of size (3,3).
                                 Distortion co-efficients should be of size (14,)
        :return: 1 vector of length 0.1 meters along HeadFrame basis (0,0,1) rotated according to eye gaze orientation, transformed w.r.t.
                 MPIC camera OpenCV and projected into image plane.
        """
        yaw = Gaze_orientation['yaw'] * (180 / np.pi)
        pitch = Gaze_orientation['pitch'] * (180 / np.pi)
        roll = 0

        K = intrinsic_params['camera_matrix']
        dist = intrinsic_params['dist_coeffs']

        R = self.MPICCameraOpenCV_EulerAngles_to_RotationMatrix(yaw, pitch, roll)

        Gaze_dir = np.matmul(R, np.array([0, 0, 1]))
        
        if self.flip==0:
            Gaze_pt = cv2.projectPoints(0.1 * Gaze_dir.reshape(3, 1) + Gaze_center_aptiv.reshape(3, 1), np.eye(3),
                                        np.array([0., 0., 0.]), K, dist)[0]
        else:
            K[0,2]=-1*K[0,2]
            Gaze_pt = cv2.projectPoints(0.1 * Gaze_dir.reshape(3, 1) + Gaze_center_aptiv.reshape(3, 1), np.eye(3),
                                        np.array([0., 0., 0.]), K, dist)[0]
            Gaze_pt=Gaze_pt.reshape(len(Gaze_pt),2)
            Gaze_pt[:,0]=self.img_size[0]+Gaze_pt[:,0]
            K[0,2]=-1*K[0,2]
            
        return Gaze_pt

    def Project_Point3D_into_MPICImagePlane(self, pt, intrinsic_params):
        """
        Refer GT concept documentation for details
        
        :Intialization required: Flip flag: If needed

        :param pt: MPIC camera OpenCV 3D point as numpy array of size (N,3)
        :param intrinsic_params: A dictionary containing camera matrix and distortion co-efficients.
                                 Camera matrix should be of size (3,3). With key name 'camera_matrix'
                                 Distortion co-efficients should be of size (14,). With key name 'dist_coeffs'
        :return: Projected points (U,V) as numpy array of size (N,1,2)
        """
        K = intrinsic_params['camera_matrix']
        dist = intrinsic_params['dist_coeffs']
        if self.flip==0:
            pt_img = cv2.projectPoints(pt, np.eye(3), np.array([0., 0., 0.]), K, dist)[0]
        else:
            K[0,2]=-1*K[0,2]
            pt_img = cv2.projectPoints(pt, np.eye(3), np.array([0., 0., 0.]), K, dist)[0]
            pt_img=pt_img.reshape(len(pt_img),2)
            pt_img[:,0]=self.img_size[0]+pt_img[:,0]
            K[0,2]=-1*K[0,2]
        return pt_img

    
    def generate_MPICCameraDepth(self, intrinsic_params_depthcamera, intrinsic_params_mpiccamera, depth_image):
        """
        Refer GT concept documentation for details
        
        :Initialization required: R_Chessboard_to_KinectCameraColor,T_Chessboard_to_KinectCameraColor,
                                    R_KinectCameraColor_to_KinectCameraDepth,T_KinectCameraColor_to_KinectCameraDepth and,
                                    R_Chessboard_to_MPICCameraOpenCV, T_Chessboard_to_MPICCameraOpenCV
        
        :param intrinsic_params_depthcamera: intrinsics of Depth Camera in a dictionary with key names 'camera_matrix' and 'dist_coeffs'
        :param intrinsic_params_mpiccamera: intrinsics of MPIC Camera in a dictionary with key names 'camera_matrix' and 'dist_coeffs'
        :return: Kinect Depth transformed into MPIC image with MPIC image size
        """

        Transformed_depth_frame,points2dn=self.__TransformDepthframe(intrinsic_params_depthcamera, intrinsic_params_mpiccamera, depth_image)
        x = np.zeros(512)
        for i in range(511):
            x = np.hstack([x, (i + 1) * np.ones(512)])
        y = np.arange(0, 512, 1)
        for i in range(511):
            y = np.hstack([y, np.arange(0, 512, 1)])
        mat = np.zeros((1944, 2592))
        points2dn[0][
            np.argwhere((points2dn[1] > 1943) | (points2dn[1] < 0) | (points2dn[0] > 2591) | (points2dn[0] < 0))] = 0
        points2dn[1][
            np.argwhere((points2dn[1] > 1943) | (points2dn[1] < 0) | (points2dn[0] > 2591) | (points2dn[0] < 0))] = 0
        mat[points2dn[1].astype(int), points2dn[0].astype(int)] = Transformed_depth_frame[x.astype(int), y.astype(int)]
        return mat

    def MPIC_HeadOrientation_in_Chessboard(self, R_SME_at_MPIC_Neutral=None, alpha=None, beta=None, gamma=None):
        """
        
        #Functionality not in use anymore

        :param R_SME_at_MPIC_Neutral: SmartEye rotation matrix at MPIC HO neutral position i.e.
               x-axis of SmartEye is parallel to negative of y-axis of MPIC HO(VCS), y-axis of SmartEye is parallel to
               positive of z-axis of MPIC HO(VCS) and z-axis of SmartEye is parallel to negative x-axis of MPIC HO(VCS).
        :param alpha: Head rotation yaw in SmartEye head frame w.r.t. chessboard co-ordinate
        :param beta: Head rotation pitch in SmartEye head frame w.r.t. chessboard co-ordinate
        :param gamma: Head rotation roll in SmartEye head frame w.r.t. chessboard co-ordinates
        :return: Head yaw, pitch, roll in MPIC head frame w.r.t. chessboard co-ordinates
        """
        alpha = -alpha
        beta = -beta
        try:
            R_MPIC_HeadOrientation = np.matmul(self.Chessboard_EulerAngles_to_RotationMatrix(alpha, beta, gamma),np.matmul(self.MPICHO_EulerAngles_to_RotationMatrix(0,0,0),R_SME_at_MPIC_Neutral.T).T)
            # Calculate rotations from transformed head orientation rotation matrix in MPIC
            
            R_final=R_MPIC_HeadOrientation
            alpha_MPIC = np.arctan(R_final[0,0]/R_final[2,0])
            beta_MPIC = np.arcsin(R_final[1,0])
            gamma_MPIC = -np.arctan(R_final[1,1]/R_final[1,2])
            
            return (180 / np.pi) * alpha_MPIC, (180 / np.pi) * beta_MPIC, (180 / np.pi) * gamma_MPIC
        except : 
            return (0,0,0)
        
    def MPIC_HeadOrientation_in_Chessboard_tan2(self, R_SME_at_MPIC_Neutral=None, alpha=None, beta=None, gamma=None):
        """
        #Functionality not in use anymore
        
        :param R_SME_at_MPIC_Neutral: SmartEye rotation matrix at MPIC HO neutral position i.e.
               x-axis of SmartEye is parallel to negative of y-axis of MPIC HO(VCS), y-axis of SmartEye is parallel to
               positive of z-axis of MPIC HO(VCS) and z-axis of SmartEye is parallel to negative x-axis of MPIC HO(VCS).
        :param alpha: Head rotation yaw in SmartEye head frame w.r.t. chessboard co-ordinate
        :param beta: Head rotation pitch in SmartEye head frame w.r.t. chessboard co-ordinate
        :param gamma: Head rotation roll in SmartEye head frame w.r.t. chessboard co-ordinates
        :return: Head yaw, pitch, roll in MPIC head frame w.r.t. chessboard co-ordinates
        """
        alpha = -alpha
        beta = -beta
        try:
            R_MPIC_HeadOrientation = np.matmul(self.Chessboard_EulerAngles_to_RotationMatrix(alpha, beta, gamma),np.matmul(self.MPICHO_EulerAngles_to_RotationMatrix(0,0,0),R_SME_at_MPIC_Neutral.T).T)
            # Calculate rotations from transformed head orientation rotation matrix in MPIC
            
            R_final=R_MPIC_HeadOrientation
            alpha_MPIC = np.arctan2(-R_final[0,0],-R_final[2,0])
            beta_MPIC = np.arcsin(R_final[1,0])
            gamma_MPIC = np.arctan2(-R_final[1,1],R_final[1,2])
            
            return (180 / np.pi) * alpha_MPIC, (180 / np.pi) * beta_MPIC, (180 / np.pi) * gamma_MPIC
        except : 
            return (0,0,0)
    
    def MPIC_HO_in_Chessboard_to_MPICCameraOpenCV(self, R_SME_at_MPIC_Neutral=None,alpha=None, beta=None, gamma=None):
        """
        #Functionality not in use anymore
        
        :param R_SME_at_MPIC_Neutral: SmartEye rotation matrix at MPIC HO neutral position i.e.
               x-axis of SmartEye is parallel to negative of y-axis of MPIC HO(VCS), y-axis of SmartEye is parallel to
               positive of z-axis of MPIC HO(VCS) and z-axis of SmartEye is parallel to negative x-axis of MPIC HO(VCS).
        :param alpha: Head rotation yaw in SmartEye head frame w.r.t. chessboard co-ordinate
        :param beta: Head rotation pitch in SmartEye head frame w.r.t. chessboard co-ordinate
        :param gamma: Head rotation roll in SmartEye head frame w.r.t. chessboard co-ordinates
        :return: Head yaw, pitch, roll in MPIC head frame w.r.t. MPIC OpenCV co-ordinates
        """
        alpha_MPIC,beta_MPIC,gamma_MPIC=self.MPIC_HeadOrientation_in_Chessboard(R_SME_at_MPIC_Neutral,alpha, beta, gamma)
        return self.SmartEye_to_MPICCameraOpenCV_HeadOrientation_tan2(-alpha_MPIC,-beta_MPIC,gamma_MPIC)
    
    def MPIC_HO_in_Chessboard_to_MPICCameraOpenCV_tan2(self, R_SME_at_MPIC_Neutral=None,alpha=None, beta=None, gamma=None):
        """
        #Functionality not in use anymore
        
        :param R_SME_at_MPIC_Neutral: SmartEye rotation matrix at MPIC HO neutral position i.e.
               x-axis of SmartEye is parallel to negative of y-axis of MPIC HO(VCS), y-axis of SmartEye is parallel to
               positive of z-axis of MPIC HO(VCS) and z-axis of SmartEye is parallel to negative x-axis of MPIC HO(VCS).
        :param alpha: Head rotation yaw in SmartEye head frame w.r.t. chessboard co-ordinate
        :param beta: Head rotation pitch in SmartEye head frame w.r.t. chessboard co-ordinate
        :param gamma: Head rotation roll in SmartEye head frame w.r.t. chessboard co-ordinates
        :return: Head yaw, pitch, roll in MPIC head frame w.r.t. MPIC OpenCV co-ordinates
        """
        alpha_MPIC,beta_MPIC,gamma_MPIC=self.MPIC_HeadOrientation_in_Chessboard_tan2(R_SME_at_MPIC_Neutral,alpha, beta, gamma)
        return self.SmartEye_to_MPICCameraOpenCV_HeadOrientation(-alpha_MPIC,-beta_MPIC,gamma_MPIC)
    
    def Iris_points(self,n, Gaze_origins,Gaze_rotations,intrinsic_params,N=8):
        """
        #Functionality not in use anymore
        
        :param n: n is the number of Images for which Iris points need to be found
        :param Gaze_rotations: numpy array of size n*2, with eye_yaw as the first column and eye_pitch as the second column in Chessboard
        :param Gaze_origins: It is a numpy array of n*3 in Chessboard Coordinate system
        :param intrinsic_params: A dictionary containing camera matrix and distortion co-efficients.
                                 Camera matrix should be of size (3,3).
                                 Distortion co-efficients should be of size (14,)
        :return: n*N*2. (N iris 2d points for each iris center provided)                  
        """
        K = intrinsic_params['camera_matrix']
        dist = intrinsic_params['dist_coeffs']
        
        
        angles = []
        for i in range(int(N / 2) + 1):
            angles.append(i * np.pi / int(N / 2))
        a = [x * (-1) for x in angles[1:int(N / 2)]]
        angles = [angles[0]] + a + angles[1:][::-1]
        radius=6/1000
        pt = np.array([radius, 0])
        pts_on_circle = []
        for theta in angles:
            R = np.array([[np.cos(theta), -np.sin(theta)], [np.sin(theta), np.cos(theta)]]).reshape(2, 2)
            pts_on_circle.append(np.vstack((np.matmul(R, pt.reshape(2, 1)), 0)).reshape(3, 1))
        pts_on_circle = np.broadcast_to(np.array(pts_on_circle)[:, :, 0], (n, N, 3)).transpose(0, 2, 1)
        e_roll=0
        
        iris_rot_matrix=[]
        for e_yaw, e_pitch in Gaze_rotations:
            Eye_rotation = np.array(
                    [[np.cos(e_yaw) * np.cos(e_roll) + np.sin(e_yaw) * np.sin(e_pitch) * np.sin(e_roll),
                      np.cos(e_roll) * np.sin(e_yaw) * np.sin(e_pitch) - np.sin(e_roll) * np.cos(e_yaw),
                      np.sin(e_yaw) * np.cos(e_pitch)],
                     [np.cos(e_pitch) * np.sin(e_roll), np.cos(e_pitch) * np.cos(e_roll), -np.sin(e_pitch)],
                     [np.cos(e_yaw) * np.sin(e_pitch) * np.sin(e_roll) - np.sin(e_yaw) * np.cos(e_roll),
                      np.cos(e_yaw) * np.sin(e_pitch) * np.cos(e_roll) + np.sin(e_yaw) * np.sin(e_roll),
                      np.cos(e_yaw) * np.cos(e_pitch)]
                     ]).reshape(3, 3)
            iris_rot_matrix.append(Eye_rotation)
            
        iris_rot_matrix = np.array(iris_rot_matrix)
        pts_transformed = np.matmul(iris_rot_matrix, pts_on_circle.reshape(n, 3, N)) + np.broadcast_to(np.array(Gaze_origins)[:, :, None], (n, 3, N))
        pts_transformed = pts_transformed.transpose(0, 2, 1)
        
        if self.flip==0:
            pts_project = cv2.projectPoints(pts_transformed.reshape(n * N, -1),np.eye(3),np.array([0., 0., 0.]), K, dist)[0]
            pts_project = pts_project.reshape(n, N, 2)
        else:
            K[0,2]=-1*K[0,2]
            pts_project = cv2.projectPoints(pts_transformed.reshape(n * N, -1),np.eye(3),np.array([0., 0., 0.]), K, dist)[0]
            K[0,2]=-1*K[0,2]
            pts_project = pts_project.reshape(n, N, 2)
            pts_project[:,:,0]=self.img_size[0]+pts_project[:,:,0]
        
        return pts_project
        

    def Get_Single_Intersection_HO_3D(self,lei,leo,rei,reo,alpha,beta,gama):
        """
        Refer GT concept documentation for details
        
        :Initialization required: worldmodel_data (MBW file) and HD(Driving hand). MBW file should be in CB CS

        :param lei: LeftEyeInnerCorner3D from SME/Chessboard of size (3,)
        :param rei: RightEyeInnerCorner3D from SME/Chessboard of size (3,)
        :param reo: RightEyeOuterCorner3D from SME/Chessboard of size (3,)
        :param leo: LeftEyeOuterCorner3D from SME/Chessboard of size (3,)
        :param alpha: Head Heading from SME/Chessboard in radians
        :param alpha: Head Pitch from SME/Chessboard in radians
        :param alpha: Head Roll from SME/Chessboard inn radians
        :return: ROI name (String) and 3D intersection point of HO Z-axis and ROI
        """

        origin=(lei+leo+rei+reo)/4
        alpha=-57.3*alpha
        beta=-57.3*beta
        gama=57.3*gama
        direction=self.Chessboard_EulerAngles_to_RotationMatrix(alpha,beta,gama).T[2]
        
        targetROI,targetpoints=self.Get_All_World_Intersection_3D(origin, direction)

        if len(targetpoints)==0:
            return str("nan"),np.array([0,0,0])
        elif len(targetpoints)==1:
            return targetROI[0],targetpoints[0]
        else:
            comp=[]
            for j in targetpoints:
                comp.append(np.linalg.norm(j-origin))

            if '7_Mirror_Driver' in targetROI or '8_Mirror_Passenger' in targetROI:
                return targetROI[comp.index(max(comp))],targetpoints[comp.index(max(comp))]
            elif '1_Display_Driver' in targetROI:
                return '1_Display_Driver', targetpoints[targetROI.index('1_Display_Driver')]
            elif '6_Display_Headunit' in targetROI:
                return '6_Display_Headunit', targetpoints[targetROI.index('6_Display_Headunit')]
            else:
                return targetROI[comp.index(min(comp))],targetpoints[comp.index(min(comp))]

    def Get_Closest_Intersection_HO_3D(self,lei,leo,rei,reo,alpha,beta,gama):
        """
        Refer GT concept documentation for details
        
        :Initialization required: worldmodel_data (MBW file) and HD(Driving hand). MBW file should be in CB CS
        
        :param lei: LeftEyeInnerCorner3D from SME/Chessboard of size (3,)
        :param rei: RightEyeInnerCorner3D from SME/Chessboard of size (3,)
        :param reo: RightEyeOuterCorner3D from SME/Chessboard of size (3,)
        :param leo: LeftEyeOuterCorner3D from SME/Chessboard of size (3,)
        :param alpha: Head Heading from SME/Chessboard in radians
        :param alpha: Head Pitch from SME/Chessboard in radians
        :param alpha: Head Roll from SME/Chessboard in radinas
        :return: ROI name (String) and 3D intersection point of HO Z-axis and ROI
        """

        origin=(lei+leo+rei+reo)/4
        alpha=-57.3*alpha
        beta=-57.3*beta
        gama=57.3*gama
        direction=self.Chessboard_EulerAngles_to_RotationMatrix(alpha,beta,gama).T[2]
        
        targetROI,targetpoints=self.Get_All_World_Intersection_3D(origin, direction)

        if len(targetpoints)==0:
            return str("nan"),np.array([0,0,0])
        elif len(targetpoints)==1:
            return targetROI[0],targetpoints[0]
        else:
            comp=[]
            for j in targetpoints:
                comp.append(np.linalg.norm(j-origin))
            return targetROI[comp.index(min(comp))],targetpoints[comp.index(min(comp))]
    
    def Get_Closest_Intersection_2D(self,intersection_point, ROI):
        """
        Refer GT concept documentation for details
        
        :Initialization required: worldmodel_data (MBW file) and HD(Driving hand). MBW file should be in CB CS
        
        :param intersection_point: ClosesWorldIntersection Worldpoints - 3D point of intersection
        :param ROI: ClosesWorldIntersection ObjectName - Intresected ROI in string format
        
        :return: 2D intersection point of HO Z-axis and ROI
        """
        data=self.worldmodel_data
        if ROI!='nan':
            if self.HD=='RHD':
                origin=np.array((data[ROI]['x_A_RHD'],data[ROI]['y_A_RHD'],data[ROI]['z_A_RHD']))
                x_axis=np.array((data[ROI]['X-Axis_x_RHD'],data[ROI]['X-Axis_y_RHD'],data[ROI]['X-Axis_z_RHD']))
                y_axis=-1*np.array((data[ROI]['Y-Axis_x_RHD'],data[ROI]['Y-Axis_y_RHD'],data[ROI]['Y-Axis_z_RHD']))
                l1,l2=data[ROI]['Length_x_RHD'],data[ROI]['Length_y_RHD']
            else:
                origin=np.array((data[ROI]['x_A_LHD'],data[ROI]['y_A_LHD'],data[ROI]['z_A_LHD']))
                x_axis=np.array((data[ROI]['X-Axis_x_LHD'],data[ROI]['X-Axis_y_LHD'],data[ROI]['X-Axis_z_LHD']))
                y_axis=-1*np.array((data[ROI]['Y-Axis_x_LHD'],data[ROI]['Y-Axis_y_LHD'],data[ROI]['Y-Axis_z_LHD']))
                l1,l2=data[ROI]['Length_x_LHD'],data[ROI]['Length_y_LHD']
            proj_of_ip_on_x =np.dot(intersection_point-origin, x_axis)/((np.linalg.norm(x_axis))**2)*x_axis
            proj_of_ip_on_y =np.dot(intersection_point-origin, y_axis)/((np.linalg.norm(y_axis))**2)*y_axis
            x_distance=np.linalg.norm(proj_of_ip_on_x)/l1
            y_distance=np.linalg.norm(proj_of_ip_on_y)/l2
            return x_distance,y_distance
    
        else:
            return str("nan"),str("nan")
        
    def Get_All_World_Intersection_HO_3D(self,lei,leo,rei,reo,alpha,beta,gama):
        """
        Refer GT concept documentation for details
        
        :Initialization required: worldmodel_data (MBW file) and HD(Driving hand). MBW file should be in CB CS
        
        :param lei: LeftEyeInnerCorner3D from SME/Chessboard of size (3,)
        :param rei: RightEyeInnerCorner3D from SME/Chessboard of size (3,)
        :param reo: RightEyeOuterCorner3D from SME/Chessboard of size (3,)
        :param leo: LeftEyeOuterCorner3D from SME/Chessboard of size (3,)
        :param alpha: Head Heading from SME/Chessboard in radians
        :param alpha: Head Pitch from SME/Chessboard in radians
        :param alpha: Head Roll from SME/Chessboard in radians
        :return: list of ROI names (String) and 3D intersection points of HO Z-axis and ROIs
        """
        #data=self.worldmodel_data
        origin=(lei+leo+rei+reo)/4
        alpha=-57.3*alpha
        beta=-57.3*beta
        gama=57.3*gama
        direction=self.Chessboard_EulerAngles_to_RotationMatrix(alpha,beta,gama).T[2]
        targetROI,targetpoints=self.Get_All_World_Intersection_3D(origin, direction)

        if len(targetpoints)==0:
            return None
        else:
            return targetROI,targetpoints
    
    def Get_All_World_Intersection_HO_2D(self,intersection_point):
        """
        Refer GT concept documentation for details
        
        :Initialization required: worldmodel_data (MBW file) and HD(Driving hand). MBW file should be in CB CS
        
        :param intersection_point: AllWorldIntersection Worldpoints - Ouput from Get_All_World_Intersection_HO_3D
        :return: list of ROI names (String) and 2D intersection points between (0,1) of HO Z-axis and ROIs
        """
        data=self.worldmodel_data
        
        if intersection_point:
            for i in range(len(intersection_point)):
                ROI=intersection_point[i][0]
                if self.HD=='RHD':
                    origin=np.array((data[ROI]['x_A_RHD'],data[ROI]['y_A_RHD'],data[ROI]['z_A_RHD']))
                    x_axis=np.array((data[ROI]['X-Axis_x_RHD'],data[ROI]['X-Axis_y_RHD'],data[ROI]['X-Axis_z_RHD']))
                    y_axis=-1*np.array((data[ROI]['Y-Axis_x_RHD'],data[ROI]['Y-Axis_y_RHD'],data[ROI]['Y-Axis_z_RHD']))
                    l1,l2=data[ROI]['Length_x_RHD'],data[ROI]['Length_y_RHD']
                else:
                    origin=np.array((data[ROI]['x_A_LHD'],data[ROI]['y_A_LHD'],data[ROI]['z_A_LHD']))
                    x_axis=np.array((data[ROI]['X-Axis_x_LHD'],data[ROI]['X-Axis_y_LHD'],data[ROI]['X-Axis_z_LHD']))
                    y_axis=-1*np.array((data[ROI]['Y-Axis_x_LHD'],data[ROI]['Y-Axis_y_LHD'],data[ROI]['Y-Axis_z_LHD']))
                    l1,l2=data[ROI]['Length_x_LHD'],data[ROI]['Length_y_LHD']
                
                proj_of_ip_on_x =np.dot(intersection_point[i][1]-origin, x_axis)/((np.linalg.norm(x_axis))**2)*x_axis
                proj_of_ip_on_y =np.dot(intersection_point[i][1]-origin, y_axis)/((np.linalg.norm(y_axis))**2)*y_axis
                x_distance=np.linalg.norm(proj_of_ip_on_x)/l1
                y_distance=np.linalg.norm(proj_of_ip_on_y)/l2
                intersection_point[i][1]=np.array((x_distance,y_distance))
            return intersection_point
    
        else:
            return str("nan"),str("nan")
        
        
    
    def OptiTrack_to_SmartEye_HeadOrientation(self,quat):
        
        """
        #Functionality not in use anymore
        
        Refer GT concept documentation for details
        
        :param quat: Quaternion from OptiTrack (4,)
        
        :return: Head orientation Yaw, Pitch and Roll w.r.t. Chessboard Coordinate System and SME HeadFrame. Unit : Degrees
        """
        #Transforming Quaternion to Eueler Angles
        yaw,pitch,roll=self.OptiTrack_Quaternion_to_Euler(quat)
        
       
        #Rotation Matrix of OptiTrack
        R_opti=self.OptiTrack_EulerAngles_to_RotationMatrix(yaw,pitch,roll)
        
        #SME Head Rotation @OptiTrack Neutral. Here, alpha,beta,gamma (Yaw,pitch,roll) from BIST json
        R_SME_OptiN=self.Chessboard_EulerAngles_to_RotationMatrix(-self.yaw_Sme_at_OptiNeutral*57.3,-self.pitch_Sme_at_OptiNeutral*57.3,self.roll_Sme_at_OptiNeutral*57.3)  
        
        #Transformed Rotation Matrix. Here, self.R is Rotation Matrix from OptiTrack to Chessboard
        R_transform = np.matmul(np.matmul(self.R_OptiTrack_to_Chessboard,R_opti),np.matmul(self.R_OptiTrack_to_Chessboard.T,R_SME_OptiN))
        
        #Extracting Angles from Transformed Matrix
        yaw_sme_transform = np.arctan(R_transform[0, 2] / R_transform[2, 2])
        pitch_sme_transform = -np.arcsin(R_transform[1, 2])
        roll_sme_transform = np.arctan(R_transform[1, 0] / R_transform[1, 1])
        
        return -yaw_sme_transform*57.3, -pitch_sme_transform*57.3, roll_sme_transform*57.3
    
    def OptiTrack_to_SmartEye_HeadOrientation_tan2(self,quat):
        
        """
        #Functionality not in use anymore
        
        Refer GT concept documentation for details
        
        :param quat: Quaternion from OptiTrack (4,)
        
        :return: Head orientation Yaw, Pitch and Roll w.r.t. Chessboard Coordinate System and SME HeadFrame. Unit : Degrees 
        """
        #Transforming Quaternion to Eueler Angles
        yaw,pitch,roll=self.OptiTrack_Quaternion_to_Euler(quat)
        
       
        #Rotation Matrix of OptiTrack
        R_opti=self.OptiTrack_EulerAngles_to_RotationMatrix(yaw,pitch,roll)
        
        #SME Head Rotation @OptiTrack Neutral. Here, alpha,beta,gamma (Yaw,pitch,roll) from BIST json
        R_SME_OptiN=self.Chessboard_EulerAngles_to_RotationMatrix(-self.yaw_Sme_at_OptiNeutral*57.3,-self.pitch_Sme_at_OptiNeutral*57.3,self.roll_Sme_at_OptiNeutral*57.3)  
        
        #Transformed Rotation Matrix. Here, self.R is Rotation Matrix from OptiTrack to Chessboard
        R_transform = np.matmul(np.matmul(self.R_OptiTrack_to_Chessboard,R_opti),np.matmul(self.R_OptiTrack_to_Chessboard.T,R_SME_OptiN))
        
        #Extracting Angles from Transformed Matrix
        yaw_sme_transform = np.arctan(R_transform[0, 2],R_transform[2, 2])
        pitch_sme_transform = np.arcsin(-R_transform[1, 2])
        roll_sme_transform = np.arctan2(R_transform[1, 0],R_transform[1, 1])
        
        return -yaw_sme_transform*57.3, -pitch_sme_transform*57.3, roll_sme_transform*57.3
    
    def OptiTrack_to_Chessboard_Point3D(self,point):
        """
        Refer GT concept documentation for details
        
        :Initialization required: R_OptiTrack_to_Chessboard and T_OptiTrack_to_Chessboard

        :param point: OptiTrack 3D point as numpy array of size (3,N). Unit to be same as T_OptiTrack_to_Chessboard
        :return: Transformed point in Chessboard as numpy array of size (3,N). Unit will be same as T_OptiTrack_to_Chessboard
        """
        return np.matmul(self.R_OptiTrack_to_Chessboard, point - self.T_OptiTrack_to_Chessboard)
    
    def OptiTrack_Point3D_annotation_tracking(self,point,Quat_Opti_Cur,Quat_Opti_ref,HP_Opti_Cur,HP_Opti_ref):
        
        """
        Refer GT concept documentation for details
        
        :param point: OptiTrack 3D annotated point as numpy array of size (3,1): Will come from BIST .json or DB
        :param Quat_Opti_Cur: OptiTrack Quaternion for RigidBody corresponding to the current frame
        :param Quat_Opti_ref: OptiTrack Quaternion for RigidBody corresponding to the reference frame for this point: Will come from BIST .json or DB
        :param HP_Opti_Cur: OptiTrack RigidBodyPosition corresponding to current frame
        :param HP_Opti_ref: OptiTrack RigidBodyPosition corresponding to reference frame for this point:Will come from BIST .json or DB
        :return: Transformed point in Current RigidBody Orientation as numpy array of size (3,1) in the OptiTrack Coordinate System

        """
        
        yaw_cur,pitch_cur,roll_cur=self.OptiTrack_Quaternion_to_Euler(Quat_Opti_Cur)
        yaw_ref,pitch_ref,roll_ref=self.OptiTrack_Quaternion_to_Euler(Quat_Opti_ref)
        R_Ho_Opti_cur=self.OptiTrack_EulerAngles_to_RotationMatrix(yaw_cur,pitch_cur,roll_cur)
        R_Ho_Opti_ref=self.OptiTrack_EulerAngles_to_RotationMatrix(yaw_ref,pitch_ref,roll_ref)
        neutral_vec=np.matmul(R_Ho_Opti_ref.T,point-HP_Opti_ref)
        cur_pt= np.matmul(R_Ho_Opti_cur,neutral_vec)+HP_Opti_Cur
        
        return cur_pt

    def Get_Single_Intersection_3D(self,gaze_origin,gaze_yaw,gaze_pitch,gaze_roll=0):
        """
        Refer GT concept documentation for details
        
        :Initialization required: worldmodel_data (MBW file) and HD(Driving hand). MBW file should be in CB CS

        :param gaze_origin: Origin of vector - Gaze_Origin or Head Center from Chessboard of size (3,) in meters
        :param gaze_yaw: Gaze Yaw or HeadYaw from Chessboard in radians
        :param gaze_pitch: Gaze Pitch or HeadPitch from Chessboard in radians
        :param gaze_roll: Head Roll or Gaze roll=0 from Chessboard in radians
        :return: ROI name (String) and 3D intersection point (in meters) of Gaze vector and ROI
        """
        
        origin=gaze_origin
        alpha=-1*57.3*gaze_yaw
        beta=-1*57.3*gaze_pitch
        gama=57.3*gaze_roll
        #direction=np.matmul(self.R_Chessboard_to_MPICCameraOpenCV.T,self.MPICCameraOpenCV_EulerAngles_to_RotationMatrix(alpha,beta,gama)).T[2]
        #print(self.Chessboard_EulerAngles_to_RotationMatrix(alpha,beta,gama))
        direction=self.Chessboard_EulerAngles_to_RotationMatrix(alpha,beta,gama).T[2]

        targetROI,targetpoints=self.Get_All_World_Intersection_3D(origin, direction)


        if len(targetpoints)==0:
            return str("nan"),np.array([0,0,0])
        elif len(targetpoints)==1:
            return targetROI[0],targetpoints[0]
        else:
            comp=[]
            for j in targetpoints:
                
                comp.append(np.linalg.norm(j-origin))
                #print(targetpoints)

            if '7_Mirror_Driver' in targetROI or '8_Mirror_Passenger' in targetROI:
                return targetROI[comp.index(max(comp))],targetpoints[comp.index(max(comp))]
            elif '1_Display_Driver' in targetROI:
                return '1_Display_Driver', targetpoints[targetROI.index('1_Display_Driver')]
            elif '6_Display_Headunit' in targetROI:
                return '6_Display_Headunit', targetpoints[targetROI.index('6_Display_Headunit')]
            elif '9_Mirror_Rear' in targetROI:
                return '9_Mirror_Rear', targetpoints[targetROI.index('9_Mirror_Rear')]
            else:
                
                return targetROI[comp.index(min(comp))],targetpoints[comp.index(min(comp))]
    
    
    def Get_Single_Intersection_3D_MPIC(self,gaze_origin,gaze_yaw,gaze_pitch,gaze_roll=0):
        """
        Refer GT concept documentation for details
        
        :Initialization required: worldmodel_data (MBW file) and HD(Driving hand). MBW file should be in MPIC CS

        :param gaze_origin: Origin of vector - Gaze_Origin or Head Center from Algo/MPIC of size (3,) in meters
        :param gaze_yaw: Gaze Yaw or HeadYaw from algo/MPIC in radians
        :param gaze_pitch: Gaze Pitch or HeadPitch from algo/MPIC in radians
        :param gaze_roll: Head Roll or Gaze roll=0 from algo/MPIC in radians
        :return: ROI name (String) and 3D intersection point (in meters) of Gaze vector and ROI
        """

        origin=gaze_origin
        alpha=57.3*gaze_yaw
        beta=57.3*gaze_pitch
        gama=57.3*gaze_roll
        #direction=np.matmul(self.R_Chessboard_to_MPICCameraOpenCV.T,self.MPICCameraOpenCV_EulerAngles_to_RotationMatrix(alpha,beta,gama)).T[2]
        direction=self.MPICCameraOpenCV_EulerAngles_to_RotationMatrix(alpha,beta,gama)[:,2]
        targetROI,targetpoints=self.Get_All_World_Intersection_3D(origin, direction)
        print(targetROI)

        if len(targetpoints)==0:
            return str("nan"),np.array([0,0,0])
        elif len(targetpoints)==1:
            return targetROI[0],targetpoints[0]
        else:
            comp=[]
            for j in targetpoints:
                comp.append(np.linalg.norm(j-origin))

            if '7_Mirror_Driver' in targetROI or '8_Mirror_Passenger' in targetROI:
                return targetROI[comp.index(max(comp))],targetpoints[comp.index(max(comp))]
            elif '1_Display_Driver' in targetROI:
                return '1_Display_Driver', targetpoints[targetROI.index('1_Display_Driver')]
            elif '6_Display_Headunit' in targetROI:
                return '6_Display_Headunit', targetpoints[targetROI.index('6_Display_Headunit')]
            elif '9_Mirror_Rear' in targetROI:
                return '9_Mirror_Rear', targetpoints[targetROI.index('9_Mirror_Rear')]
            else:
                return targetROI[comp.index(min(comp))],targetpoints[comp.index(min(comp))]
    
    def Get_Single_Intersection_3D_VCS(self,gaze_origin,gaze_yaw,gaze_pitch,gaze_roll=0):
        """
        Refer GT concept documentation for details
        
        :Initialization required: worldmodel_data (MBW file) and HD(Driving hand). MBW file should be in VCS CS

        :param gaze_origin: Origin of vector - Gaze_Origin or Head Center from VCS of size (3,) in meters
        :param gaze_yaw: Gaze Yaw or HeadYaw from VCS in radians
        :param gaze_pitch: Gaze Pitch or HeadPitch from VCS in radians
        :param gaze_roll: Head Roll or Gaze roll=0 from VCS in radians
        :return: ROI name (String) and 3D intersection point (in meters) of Gaze vector and ROI
        """

        origin=gaze_origin
        alpha=57.3*gaze_yaw
        beta=57.3*gaze_pitch
        gama=57.3*gaze_roll
        #direction=np.matmul(self.R_Chessboard_to_MPICCameraOpenCV.T,self.MPICCameraOpenCV_EulerAngles_to_RotationMatrix(alpha,beta,gama)).T[2]
        #direction=self.MPICCameraOpenCV_EulerAngles_to_RotationMatrix(alpha,beta,gama)[:,2]
        direction = self.VCS_EulerAngles_to_RotationMatrix(alpha,beta,gama).T[0]*(-1)
        #print(direction)
        targetROI,targetpoints=self.Get_All_World_Intersection_3D(origin, direction)
        
        print(targetROI)

        if len(targetpoints)==0:
            return str("nan"),np.array([0,0,0])
        elif len(targetpoints)==1:
            return targetROI[0],targetpoints[0]
        else:
            comp=[]
            for j in targetpoints:
                comp.append(np.linalg.norm(j-origin))
    
            if '7_Mirror_Driver' in targetROI or '8_Mirror_Passenger' in targetROI:
                return targetROI[comp.index(max(comp))],targetpoints[comp.index(max(comp))]
            elif '1_Display_Driver' in targetROI:
                return '1_Display_Driver', targetpoints[targetROI.index('1_Display_Driver')]
            elif '6_Display_Headunit' in targetROI:
                return '6_Display_Headunit', targetpoints[targetROI.index('6_Display_Headunit')]
            elif '9_Mirror_Rear' in targetROI:
                return '9_Mirror_Rear', targetpoints[targetROI.index('9_Mirror_Rear')]
            else:
                return targetROI[comp.index(min(comp))],targetpoints[comp.index(min(comp))]
            
            
    def Get_All_World_Intersection_3D_archive(self,gaze_origin,gaze_yaw,gaze_pitch,gaze_roll=0):
        """
        #Functionality not in use anymore
        
        ###Use only if world model file is in Chessboard CS and Calibration is done for MPIC and CB
        
        Refer GT concept documentation for details
        
        :param gaze_origin: Origin of vector - Gaze_Origin or Head Center from algo/MPIC of size (3,)
        :param gaze_yaw: Gaze Yaw from algo/MPIC in radians
        :param gaze_pitch: Gaze Pitch from algo/MPIC in radians
        :return: list of ROI names (String) and 3D intersection points of Gaze vector and ROIs
        """

        
        origin=gaze_origin
        alpha=57.3*gaze_yaw
        beta=57.3*gaze_pitch
        gama=57.3*gaze_roll
        direction=np.matmul(self.R_Chessboard_to_MPICCameraOpenCV.T,self.MPICCameraOpenCV_EulerAngles_to_RotationMatrix(alpha,beta,gama)).T[2]
        
        targetROI,targetpoints=self.Get_All_World_Intersection_3D(origin, direction)
        if len(targetpoints)==0:
            return None
        else:
            #print('total number of intersection points',len(intersection_list),)
            return targetROI,targetpoints
    
    def OptiTrack_Point3D_annotation_tracking_MultipleFrames(self,point,Quat_Opti_Cur,Quat_Opti_ref,HP_Opti_Cur,HP_Opti_ref):
        
        """
        Refer GT concept documentation for details
        
        :param point: OptiTrack 3D annotated point as numpy array of size (3,1): Will come from BIST .json or DB
        :param Quat_Opti_Cur: OptiTrack Quaternion for RigidBody corresponding to all frames (N,4)
        :param Quat_Opti_ref: OptiTrack Quaternion for RigidBody corresponding to the reference frame for this point: Will come from BIST .json(1,4) or DB
        :param HP_Opti_Cur: OptiTrack RigidBodyPosition corresponding to all frames (N,3)
        :param HP_Opti_ref: OptiTrack RigidBodyPosition corresponding to reference frame for this point:Will come from BIST .json (1,3) or DB
        :return: Transformed point in Current RigidBody Orientation for all frames as numpy array of size (N,3,1) in the OptiTrack Coordinate System

        """
        N=len(Quat_Opti_Cur)
        #Obtaining y,p,r from Quaternions for current and reference frame
        yaw_cur,pitch_cur,roll_cur=self.OptiTrack_Quaternion_to_Euler_MultiplePoints(Quat_Opti_Cur)
        yaw_ref,pitch_ref,roll_ref=self.OptiTrack_Quaternion_to_Euler_MultiplePoints(Quat_Opti_ref)
        
        #Converting y,p,r to Rotation matrix for current and reference frame
        R_Ho_Opti_cur=self.OptiTrack_EulerAngles_to_RotationMatrix_MultiplePoints(yaw_cur,pitch_cur,roll_cur)
        R_Ho_Opti_ref=self.OptiTrack_EulerAngles_to_RotationMatrix_MultiplePoints(yaw_ref,pitch_ref,roll_ref)
        
        
        HP_Opti_Cur=HP_Opti_Cur[...,np.newaxis]
        
        #Transforming the vectors to neutral position
        neutral_vec=np.matmul(R_Ho_Opti_ref.T.reshape(3,3),point.reshape(3,1)-HP_Opti_ref.reshape(3,1))
        neutral_vec=np.repeat(np.array(neutral_vec).reshape(1,3),N,axis=0)
        neutral_vec=neutral_vec[...,np.newaxis]
      
        #Transforming the neutral vectors to current position
        cur_pt= np.matmul(R_Ho_Opti_cur,neutral_vec)+HP_Opti_Cur
        
        return cur_pt

    def OptiTrack_to_SmartEye_HeadOrientation_MultipleFrames(self,quat):
        
        """
        #Functionality not in use anymore 
        
        Refer GT concept documentation for details
        
        :param quat: Quaternion from OptiTrack (N,4)
        
        :return: Head orientation Yaw, Pitch and Roll w.r.t. Chessboard Coordinate System and SME HeadFrame. Unit : Degrees
        """
        N=len(quat)
        #Transforming Quaternion to Eueler Angles
        yaw,pitch,roll=self.OptiTrack_Quaternion_to_Euler_MultiplePoints(quat)
        
       
        #Rotation Matrix of OptiTrack
        R_opti=self.OptiTrack_EulerAngles_to_RotationMatrix_MultiplePoints(yaw, pitch, roll)
        
        #SME Head Rotation @OptiTrack Neutral. Here, alpha,beta,gamma (Yaw,pitch,roll) from BIST json
        R_SME_OptiN=self.Chessboard_EulerAngles_to_RotationMatrix(-self.yaw_Sme_at_OptiNeutral*57.3,-self.pitch_Sme_at_OptiNeutral*57.3,self.roll_Sme_at_OptiNeutral*57.3)  
        
        R_Opti_to_CB=self.R_OptiTrack_to_Chessboard[np.newaxis,:,:]
        R_Opti_to_CB= np.repeat(R_Opti_to_CB,N,axis=0)
        #Transformed Rotation Matrix. Here, self.R is Rotation Matrix from OptiTrack to Chessboard
        R_transform = np.matmul(np.matmul(R_Opti_to_CB,R_opti),np.matmul(self.R_OptiTrack_to_Chessboard.T,R_SME_OptiN))
        
        #Extracting Angles from Transformed Matrix
        yaw_sme_transform = np.arctan(R_transform[:,0, 2]/R_transform[:,2, 2])
        pitch_sme_transform = -np.arcsin(R_transform[:,1, 2])
        roll_sme_transform = np.arctan(R_transform[:,1, 0]/R_transform[:,1, 1])
        
        return -yaw_sme_transform*57.3, -pitch_sme_transform*57.3, roll_sme_transform*57.3
    
    def OptiTrack_to_SmartEye_HeadOrientation_MultipleFrames_tan2(self,quat):
        
        """
        #Functionality not in use anymore 
        
        Refer GT concept documentation for details
        
        :param quat: Quaternion from OptiTrack (N,4)
        
        :return: Head orientation Yaw, Pitch and Roll w.r.t. Chessboard Coordinate System and SME HeadFrame. Unit : Degrees
        """
        N=len(quat)
        #Transforming Quaternion to Eueler Angles
        yaw,pitch,roll=self.OptiTrack_Quaternion_to_Euler_MultiplePoints(quat)
        
       
        #Rotation Matrix of OptiTrack
        R_opti=self.OptiTrack_EulerAngles_to_RotationMatrix_MultiplePoints(yaw, pitch, roll)
        
        #SME Head Rotation @OptiTrack Neutral. Here, alpha,beta,gamma (Yaw,pitch,roll) from BIST json
        R_SME_OptiN=self.Chessboard_EulerAngles_to_RotationMatrix(-self.yaw_Sme_at_OptiNeutral*57.3,-self.pitch_Sme_at_OptiNeutral*57.3,self.roll_Sme_at_OptiNeutral*57.3)  
        
        R_Opti_to_CB=self.R_OptiTrack_to_Chessboard[np.newaxis,:,:]
        R_Opti_to_CB= np.repeat(R_Opti_to_CB,N,axis=0)
        #Transformed Rotation Matrix. Here, self.R is Rotation Matrix from OptiTrack to Chessboard
        R_transform = np.matmul(np.matmul(R_Opti_to_CB,R_opti),np.matmul(self.R_OptiTrack_to_Chessboard.T,R_SME_OptiN))
        
        #Extracting Angles from Transformed Matrix
        yaw_sme_transform = np.arctan2(R_transform[:,0, 2],R_transform[:,2, 2])
        pitch_sme_transform = -np.arcsin(R_transform[:,1, 2])
        roll_sme_transform = np.arctan2(R_transform[:,1, 0],R_transform[:,1, 1])
        
        return -yaw_sme_transform*57.3, -pitch_sme_transform*57.3, roll_sme_transform*57.3
    
    
    def SDC_HeadFrame_EulerAngles_Chessboard(self,Philtrum,Le_OuterCorner,Le_InnerCorner,Re_OuterCorner,Re_InnerCorner):
        """
        Parameters
        ----------
        Philtrum : np.array(3,1) 
            DESCRIPTION: Chessboard coordinate systems
        Le_OuterCorner : np.array(3,1)
            DESCRIPTION: Chessboard coordinate systems
        Le_innerCorner : np.array(3,1)
            DESCRIPTION: Chessboard coordinate systems
        Re_OuterConrer : np.array(3,1)
            DESCRIPTION: Chessboard coordinate systems
        Re_InnerCorner : np.array(3,1)
            DESCRIPTION: Chessboard coordinate systems
    
        Returns: Yaw_sdc,Pitch_sdc,Roll_sdc in CB CS in dergees
        -------

        """
        #Create AAS HeadFrame matrix w.r.t CB
        y_axis=((Le_InnerCorner.reshape(3,1)+Le_OuterCorner.reshape(3,1))/2)-((Re_InnerCorner.reshape(3,1)+Re_OuterCorner.reshape(3,1))/2)
        y_axis=-y_axis/np.linalg.norm(y_axis)

        rightEyeCenter=(Re_InnerCorner.reshape(3,1)+Re_OuterCorner.reshape(3,1))/2
        v=Philtrum.reshape(3,1)-rightEyeCenter
        pt_foot=rightEyeCenter+(np.dot(v.reshape(-1),y_axis.reshape(-1))*y_axis)
        z_axis=Philtrum.reshape(3,1)-pt_foot
        z_axis=z_axis/np.linalg.norm(z_axis)
        x_axis=np.cross(y_axis.reshape(-1),z_axis.reshape(-1))
        R=x_axis.reshape(3,1)
        R=np.hstack((R,y_axis.reshape(3,1)))
        R=np.hstack((R,z_axis.reshape(3,1)))
        
        alpha_aas = np.arctan2(-R[0,0],-R[2,0])
        beta_aas= np.arcsin(R[1,0])
        gamma_aas = np.arctan2(-R[1,1],R[1,2])
    

        R=self.Chessboard_EulerAngles_to_RotationMatrix(alpha_aas*180/np.pi, beta_aas*180/np.pi, gamma_aas*180/np.pi)
        
        #Transform AAS HF to SDC 
        R_final=np.matmul(R,self.Chessboard_EulerAngles_to_RotationMatrix(0, -36, 0).T)
        
        alpha_sdc = np.arctan2(R_final[0,2],R_final[2,2])
        beta_sdc= -np.arcsin(R_final[1,2])
        gamma_sdc = np.arctan2(R_final[1,0],R_final[1,1])
        
        
        return -alpha_sdc*57.3,-beta_sdc*57.3,gamma_sdc*57.3
    
    def MPICHeadFrame_EulerAngles_inChessboard(self,LeftEar3D,RightEar3D,Philthrum3D):
        #Inputs points are in Chessboard coordinate systems
        """
        Parameters
        ----------
        LeftEar3D : np.array(3,1)
            DESCRIPTION: Chessboard coordinate systems
        RightEar3D : np.array(3,1)
            DESCRIPTION: Chessboard coordinate systems
        Philthrum3D : np.array(3,1)
            DESCRIPTION: Chessboard coordinate systems
    
        Returns: Yaw_mpic,Pitch_mpic,Roll_mpic in CB CS in degrees
        -------
    
        """
        
        LeftEar3D=LeftEar3D.reshape(3,1)
        RightEar3D=RightEar3D.reshape(3,1)
        Philthrum3D=Philthrum3D.reshape(3,1)
        x_axis=LeftEar3D-RightEar3D
        x_axis=x_axis/np.linalg.norm(x_axis)
        v=Philthrum3D-LeftEar3D
        pt_foot=LeftEar3D+(np.dot(v.reshape(-1),x_axis.reshape(-1))*x_axis)
        z_axis=Philthrum3D-pt_foot
        z_axis=z_axis/np.linalg.norm(z_axis)
        y_axis=np.cross(z_axis.reshape(-1),x_axis.reshape(-1))
        R=x_axis.reshape(3,1)
        R=np.hstack((R,y_axis.reshape(3,1)))
        R=np.hstack((R,z_axis.reshape(3,1)))
        pitch=-np.arcsin(R[1,2])
        yaw=np.arctan2(R[0,2],R[2,2])
        roll=np.arctan2(R[1,0],R[1,1])
        
        return -yaw*57.3,-57.3*pitch,57.3*roll
    
    def Head_Bounding_Box(self,fiducial_points,Hr_sme,Head_Position_Mpic,x_range=[25,15],y_range=[5,40]):
        """
        Refer GT concept documentation for details
        :param fiducial_points: All fiducial points and the Marker points from OptiTrack (N,2)
        :param Hr_sme: OT_CHES_D_MPICHeadFrame_ [Yaw, Pitch, Roll] in Degrees size(3,)
        :param Head_Position_Mpic : Head position transformed to MPIC CS. Size (3,)
        :return: 
            1.) Top Left corner point x valye
            2.) Top left corner point y value
            3.) Height of BB
            4.) Width of BB
        """
        Pos_yaw_func_xmin=np.poly1d(np.polyfit([0,30,50,70,90],[25,22,20,10,5],3))
        Pos_yaw_func_xmax=np.poly1d(np.polyfit([0,30,50,70,90],[10,15,40,80,100],3))
    
        Neg_yaw_func_xmin=np.poly1d(np.polyfit([0,-10,-30,-50,-70,-90],[20,60,70,80,95,100],3))
        Neg_yaw_func_xmax=np.poly1d(np.polyfit([0,-30,-50,-70,-90],[25,18,15,13,11],3))

        fiducial_points = np.array(np.array(fiducial_points,dtype=np.float32)[np.logical_not(np.isnan(np.array(fiducial_points,dtype=np.float32)))]).reshape(-1,2)
        Head_rotations=np.array(Hr_sme)
    
        x_data=fiducial_points[:,0]
        y_data=fiducial_points[:,1]
        
        pt_x_min = np.amin(x_data)
        pt_x_max = np.amax(x_data)
        
        pt_y_min = np.amin(y_data)
        pt_y_max = np.amax(y_data)
        x_pt_min = np.array([x_data[np.where(x_data == pt_x_min)], y_data[np.where(x_data == pt_x_min)]]).reshape(-1)
        x_pt_max = np.array([x_data[np.where(x_data == pt_x_max)], y_data[np.where(x_data == pt_x_max)]]).reshape(-1)
        y_pt_min = np.array([x_data[np.where(y_data == pt_y_min)], y_data[np.where(y_data == pt_y_min)]]).reshape(-1)
        y_pt_max = np.array([x_data[np.where(y_data == pt_y_max)], y_data[np.where(y_data == pt_y_max)]]).reshape(-1)
        
        
        x_min = x_range[0]
        x_max = x_range[1]
        y_min = y_range[0]
        y_max = y_range[1]

        z_head=Head_Position_Mpic[2]
        mf_cur=self.func(z_head)

        #Finding out the corners of the BB based on current Yaw,Pitch,Roll of the Head
        y_max = y_max - 0.1* np.abs(int(Head_rotations[2]))
        y_min = y_min + 0.45 * np.abs(int(Head_rotations[2]))
        
        if Head_rotations[0]>0:
            x_min=Pos_yaw_func_xmin(Head_rotations[0])
            x_max=Pos_yaw_func_xmax(Head_rotations[0])

        else:
            x_min=Neg_yaw_func_xmin(Head_rotations[0])
            x_min=x_min - int(0.5* Head_rotations[0])
            x_max=Neg_yaw_func_xmax(Head_rotations[0])
            
        if Head_rotations[2]>0:
            x_min = x_min + 0.7* np.abs(int(Head_rotations[2]))
            x_max = x_max +0.25* np.abs(int(Head_rotations[2]))
        else:
            x_min = x_min + 0.25 * np.abs(int(Head_rotations[2]))
            x_max = x_max - 0.35 * np.abs(int(Head_rotations[2]))

        if Head_rotations[1]>0:
            y_min= y_min - 0.25* abs(int(Head_rotations[1]))
            y_max = y_max - 0.45 * abs(int(Head_rotations[1]))
        else:
            y_min= y_min + 0.15* abs(int(Head_rotations[1]))
            y_max = y_max - 0.2 * abs(int(Head_rotations[1]))
        
        #Modifying the corner of the Bounding Box according to the distance from the camera
        x_min = x_min * mf_cur / 1050
        x_max = x_max * mf_cur / 1050
        y_max = y_max * mf_cur / 1050
        y_min = y_min * mf_cur / 1050
        

        #Four lines of the Bounding box
        if x_pt_min[0]-x_min<0:
            x_min=0
        if y_pt_min[1]-y_min<0:
            y_min=0
        if x_pt_min[0]<0:
            x_pt_min[0]=6
        if y_pt_min[1]<0:
            y_pt_min[1]=4
            
        #To return 4 lines
        # line_1=[[x_pt_min[0]-x_min,x_pt_min[0]-x_min],[y_pt_min[1]-y_min,y_pt_max[1]+y_max]]
        # line_2=[[x_pt_max[0]+x_max,x_pt_max[0]+x_max],[y_pt_min[1]-y_min,y_pt_max[1]+y_max]]
        # line_3= [[x_pt_min[0]-x_min,x_pt_max[0]+x_max],[y_pt_min[1]-y_min,y_pt_min[1]-y_min]]
        # line_4= [[x_pt_min[0]-x_min,x_pt_max[0]+x_max],[y_pt_max[1]+y_max,y_pt_max[1]+y_max]]
        
        pt=[x_pt_min[0]-x_min,y_pt_min[1]-y_min]
        height=y_pt_max[1]+y_max-(y_pt_min[1]-y_min)
        width=x_pt_max[0]+x_max-(x_pt_min[0]-x_min)
        
        return pt[0],pt[1],height,width
    
    
    def OT_MarkerBoundingBox_MPICImagePlane(self,pt,img,quat,intrinsic_params,marker_size = 0.012):
        """
        #Functionality not in use anymore
    
        :param pt: OT marker center 3D in MPIC coordinate system  (N,3)
                   MPIC image
                   corresponding quat (4,)
                   intrinsic params for the recording
        :return: List of 1.) left top corner of the bounding box (N,2)
                         2.) number of rows (height) of the bounding box
                         3.) number of columns (width) of the bounding box
                         4.) Valid marker flag
        """
        pt = pt[~np.isnan(pt).any(axis=1)]
        pt = pt.reshape((-1,3))
        marker_size=marker_size/2
        
        yaw,pitch,roll = self.OptiTrack_Quaternion_to_Euler(quat)
        
        R_opti = self.OptiTrack_EulerAngles_to_RotationMatrix(yaw,pitch,roll)
        R_opti_chess = np.matmul(self.R_OptiTrack_to_Chessboard,R_opti)
        R_opti_mpic = np.matmul(self.R_Chessboard_to_MPICCameraOpenCV, R_opti_chess).reshape(3,3)
    
        markers_edges3D = pt
        N = 16
        pts_on_circle = self.__points_onCircle(N)
        for k in range((3*N)-6):
            markers_edges3D = np.vstack([markers_edges3D,pt+np.matmul(R_opti_mpic,pts_on_circle[k].reshape(3,1)).reshape(-1,3)])
    
        markers_edges2D = self.Project_Point3D_into_MPICImagePlane(markers_edges3D,intrinsic_params)
        size = int(markers_edges2D.shape[0]/(3*N-5))
        markers_edges2D_rearranged = markers_edges2D[:size]
        for u in range(1,3*N-5):
            markers_edges2D_rearranged = np.hstack([markers_edges2D_rearranged,markers_edges2D[u*size:(u+1)*size]])
    
        markers_edges2D_rearranged=np.where(markers_edges2D_rearranged<0,0,markers_edges2D_rearranged)
        pixel_max = np.round(markers_edges2D_rearranged.max(axis=1))
        pixel_min = np.round(markers_edges2D_rearranged.min(axis=1))
        pixel_cols_rows = np.round(pixel_max-pixel_min)
        pixel_cols = pixel_cols_rows[:,0]
        pixel_rows = pixel_cols_rows[:,1]
        self.bb_size_scale=1.5
        pixel_min_cols_rows=pixel_min-(pixel_cols_rows*(self.bb_size_scale-1)/2)
        pixel_cols= np.where(pixel_min_cols_rows[:,0]<0,pixel_cols+pixel_min_cols_rows[:,0],pixel_cols)
        pixel_rows= np.where(pixel_min_cols_rows[:,1]<0,pixel_rows+pixel_min_cols_rows[:,1],pixel_rows)
        pixel_min_cols_rows=np.where(pixel_min_cols_rows<0,0,pixel_min_cols_rows)
        valid_marker = self.__OT_validBoundingBox(img,pixel_min_cols_rows,self.bb_size_scale*pixel_rows,self.bb_size_scale*pixel_cols)
        return [pixel_min_cols_rows,self.bb_size_scale*pixel_rows,self.bb_size_scale*pixel_cols,valid_marker]
    
        
    def __OT_validBoundingBox(self,img,pixel_topLeft,pixel_rows,pixel_cols):
        
        """
    
        :return: 
            Valid flag for the OptiTrack markers
            
        """
        
        N = pixel_rows.shape[0]
        valid = np.zeros((N,1))
        tight_crop_y1 = (pixel_topLeft[:,1] + pixel_rows*((self.bb_size_scale-1)/2)/(self.bb_size_scale))
        tight_crop_x1 = (pixel_topLeft[:,0] + pixel_cols*((self.bb_size_scale-1)/2)/(self.bb_size_scale))
        for j in range(0,N):
            #print(pixel_cols[j],pixel_rows[j])
            if pixel_rows[j]>0 and pixel_cols[j]>0:
                
                img_crop = img[int(tight_crop_y1[j]):int(tight_crop_y1[j]+pixel_rows[j]/(self.bb_size_scale)),int(tight_crop_x1[j]):int(tight_crop_x1[j]+pixel_cols[j]/(self.bb_size_scale))]

                if img_crop.size > 0:
                    if img_crop.max()>950 :
                        valid[j] = 1
        return valid
    
    
    def __points_onCircle(self,N=16,radius=0.006):
        """
    
        :return: 
            3D points on a sphere of radius 6mm (default)
             NOTE: Output size will vary based on N input (default (42,3))
            
        """
        
        angles = []
        for i in range(int(N / 2) + 1):
            angles.append(i * np.pi / int(N / 2))
        a = [x * (-1) for x in angles[1:int(N / 2)]]
        angles = [angles[0]] + a + angles[1:][::-1]
        
        pt = np.array([radius, 0])
        pts_on_circle = []
        for theta in angles:
            R = np.array([[np.cos(theta), -np.sin(theta)], [np.sin(theta), np.cos(theta)]]).reshape(2, 2)
            pts_on_circle.append(np.vstack((np.matmul(R, pt.reshape(2, 1)), 0)).reshape(3, 1))
            
            if abs(theta) != np.pi and abs(theta) != 0: 
                pts_on_circle.append(np.vstack((0,np.matmul(R, pt.reshape(2, 1)))).reshape(3, 1))
            if abs(theta) != np.pi and abs(theta) != 0 and abs(theta) != np.pi/2: 
                pts_on_circle.append(np.vstack((np.matmul(R, pt.reshape(2, 1))[0],0,np.matmul(R, pt.reshape(2, 1))[1])).reshape(3, 1))

        return np.array(pts_on_circle).reshape(-1,3)
    
    
    def OT_MarkerBoundingBox_MPICImagePlane_2(self,marker_positions_2D,HeadRotation_CHES,HeadPosition_MPIC,img):
        """
            
        Parameters
        ----------
        marker_positions_2D : All marker positions of OT in 2D MPIC image
            
        HeadRotation_CHES : MPIC headframe Y,P,R in Chessboard coordinate system in meters
            
        HeadPosition_MPIC : SDC Head Center 3D in MPIC coordinate system in Degrees
        
        img : MPIC image 8 bit (1944,2592)

        Returns
        -------
        x_min_list : x coordinate of Top Left corner of all Marker Bounding boxes (Pixel)
            
        y_min_list : x coordinate of Top Left corner of all Marker Bounding boxes (Pixel)
        
        height_list : height of all Marker Bounding boxes (in pixels)
        
        width_list : width of all Marker Bounding boxes (in pixels)
            
        """
        
        marker_positions_2D=np.array(marker_positions_2D).reshape(-1,2)
        CropBB=self.Head_Bounding_Box(marker_positions_2D,HeadRotation_CHES,HeadPosition_MPIC,x_range=[25,15],y_range=[5,40])
        
        x_min_crop=int(CropBB[0]-70)
        y_min_crop=int(CropBB[1]-40)
        
        if x_min_crop<0:
            x_min_crop=0
        if y_min_crop<0:
            y_min_crop=0
        
        offset_x=x_min_crop
        offset_y=y_min_crop
        img_crop=img[y_min_crop:int(CropBB[1]+CropBB[2]+25),x_min_crop:int(CropBB[0]+CropBB[3]+70)]
        
        #Find contour
        #cur_img_crop=(img_crop/4).astype(np.uint8) #If the image is 10bit
        ret, gray_crop = cv2.threshold(img_crop, 235, 255, cv2.THRESH_BINARY)
        contours, hier = cv2.findContours(gray_crop, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        
        mean_dist_all=[]
        for c in range(len(contours)-1,-1,-1):
            cnt=contours[c]
            cnt=np.array(cnt).reshape(-1,2)
            if len(cnt)>20:
                mean_dist=10000
                mean_cnt=np.mean(cnt,axis=0)
                for m in marker_positions_2D:
                    cur_dist=np.linalg.norm(np.array([mean_cnt[0]+offset_x,mean_cnt[1]+offset_y])-m)
                    if cur_dist<mean_dist:
                        mean_dist=cur_dist
                mean_dist_all.append(mean_dist)
        idx=0
        x_min_list=[]
        y_min_list=[]
        height_list=[]
        width_list=[]
        for c in range(len(contours)-1,-1,-1):
            cnt=contours[c]
            cnt=np.array(cnt).reshape(-1,2)
            if len(cnt)>20:
                mean_dist=mean_dist_all[idx]
                idx=idx+1
                if mean_dist>np.array(mean_dist_all).min()*2 and mean_dist>np.array(mean_dist_all).min()+25:
                    continue
                x_min=cnt[:,0].min()
                x_max=cnt[:,0].max()
                y_min=cnt[:,1].min()
                y_max=cnt[:,1].max()
                width=x_max-x_min
                height=y_max-y_min
                """x_min=x_min-0.2*width
                x_max=x_max+0.1*width
                y_min=y_min-0.2*height
                y_max=y_max+0.1*height"""
                width=x_max-x_min
                height=y_max-y_min
                x_min_list.append(x_min+offset_x)
                
                y_min_list.append(y_min+offset_y)
                height_list.append(height)
                width_list.append(width)
                
                
        return x_min_list,y_min_list,height_list,width_list
    
            
    def MPIC_TrueEyeGaze_EulerAngles_tan2(self, poi_point_mpic,head_center_mpic):
        """
        Refer GT concept documentation for details

        :param poi_point_mpic: POI point in MPIC CS as numpy array of size (3,1)
        :param head_center_mpic: Head center in MPIC CS as numpy array of size (3,1)
        :return: True Eye Gaze Heading and True Eye Gaze Pitch in MPIC CS as numpy array of size (2,1). Unit: Degrees.
        """
        vector_mpic=np.array(poi_point_mpic).reshape(3,1)-np.array(head_center_mpic).reshape(3,1)
        vector_mpic=vector_mpic/np.linalg.norm(vector_mpic)

        alpha_mpic = (180/np.pi)*np.arctan2(-vector_mpic[0],-vector_mpic[2])
        beta_mpic = (180/np.pi)*np.arctan2(vector_mpic[1],(np.sqrt(vector_mpic[0]**2 + vector_mpic[2]**2)))

        return np.vstack([alpha_mpic, beta_mpic])

    
    def Get_All_World_Intersection_3D(self, origin, direction):
        """
        
        ##### Works for ChessBoard/MPIC CS and any other CS (except VCS). world_model should be in the same CS as origin and direction

        Parameters
        ----------
        origin : 
            Origin of the vector for which intersection are supposed to be found Shape (3,)
        direction : 
            Direction of the vector for which intersection are supposed to be found Shape (3,)

        Returns
        -------
        targetROI : 
            Name of the intersecting ROI
        targetpoints : 
            3D point of intersection on the ROI (CS will be same as world_model file)

        """
        data = self.worldmodel_data
        #print(data)
        targetpoints = []
        targetROI = []
        for i in data.keys():
            x_axis = np.array((data[i]['X-Axis_x_' + self.HD], data[i]['X-Axis_y_' + self.HD], data[i]['X-Axis_z_' + self.HD]))
            y_axis = -1 * np.array((data[i]['Y-Axis_x_'+self.HD], data[i]['Y-Axis_y_'+self.HD], data[i]['Y-Axis_z_'+self.HD]))
            upperleft = np.array((data[i]['x_A_' + self.HD], data[i]['y_A_' + self.HD], data[i]['z_A_' + self.HD]))
            normal = np.cross(x_axis, y_axis)
            a = np.dot((upperleft - origin), normal) / (np.dot(direction, normal))
            if a > 0:
                intersection_point = origin + a * direction
                if self.__On_Screen_Check_v2(intersection_point, data[i]):
                    targetpoints.append(intersection_point)
                    targetROI.append(i)
        return targetROI, targetpoints
    
    def Get_All_World_Intersection_3D_VCS(self, origin, direction):
        """
        #Functionality not in use anymore. Function Get_All_World_Intersection_3D works for VCS as well
        
        ##### Works for VCS
        
        Parameters
        ----------
        origin : 
            Origin of the vector for which intersection are supposed to be found Shape (3,)
        direction : 
            Direction of the vector for which intersection are supposed to be found Shape (3,)

        Returns
        -------
        targetROI : 
            Name of the intersecting ROI
        targetpoints : 
            3D point of intersection on the ROI in VCS

        """
        data = self.worldmodel_data
        targetpoints = []
        targetROI = []
        for i in data.keys():
            screen=data[i]
            upperleft = np.array((screen['x_A_'+self.HD+'_VCS'], screen['y_A_'+self.HD+'_VCS'], screen['z_A_'+self.HD+'_VCS']))
            upperright = np.array((screen['x_B_'+self.HD+'_VCS'], screen['y_B_'+self.HD+'_VCS'], screen['z_B_'+self.HD+'_VCS']))
            lowerleft = np.array((screen['x_C_'+self.HD+'_VCS'], screen['y_C_'+self.HD+'_VCS'], screen['z_C_'+self.HD+'_VCS']))
            x_axis = upperright-upperleft
            x_axis = x_axis/np.linalg.norm(x_axis)
            y_axis = upperleft-lowerleft
            y_axis = y_axis/np.linalg.norm(y_axis)
            
            normal = np.cross(x_axis, y_axis)
            a = np.dot((upperleft - origin), normal) / (np.dot(direction, normal))
            if a > 0:
                intersection_point = origin + a * direction
                if self.__On_Screen_Check_v2(intersection_point, data[i]):
                    targetpoints.append(intersection_point)
                    targetROI.append(i)
        return targetROI, targetpoints
    
        
        
    def ROImapping_3D_to_2D(self, roi, point_3d):
        """
        
        :Initialization required: worldmodel_data (MBW file) in any CS

        Parameters
        ----------
        roi : 
            ROI name as in world model file
            
        point_3d : 
            3D point on the ROI plane. It should be in the same CS as the world model file

        Returns
        -------
            2D point (meters) on the ROI plane from Top left corner of the plane

        """
        
        ROI_x_axis = np.array([self.worldmodel_data[roi]['X-Axis_x_' + self.HD],
                               self.worldmodel_data[roi]['X-Axis_y_' + self.HD],
                               self.worldmodel_data[roi]['X-Axis_z_' + self.HD]])
        ROI_y_axis = np.array([self.worldmodel_data[roi]['Y-Axis_x_' + self.HD],
                               self.worldmodel_data[roi]['Y-Axis_y_' + self.HD],
                               self.worldmodel_data[roi]['Y-Axis_z_' + self.HD]])
        ROI_A_point = np.array([self.worldmodel_data[roi]['x_A_' + self.HD],
                                self.worldmodel_data[roi]['y_A_' + self.HD],
                                self.worldmodel_data[roi]['z_A_' + self.HD]])

        ROI_x_axis = ROI_x_axis / np.linalg.norm(ROI_x_axis)
        ROI_y_axis = ROI_y_axis / np.linalg.norm(ROI_y_axis)
        ROI_y_length = self.worldmodel_data[roi]['Length_y_' + self.HD]

        x_part = np.linalg.norm(np.dot((point_3d - ROI_A_point) , ROI_x_axis))
        y_part = ROI_y_length - np.linalg.norm(np.dot((point_3d - ROI_A_point) , ROI_y_axis))

        return np.array([x_part, y_part])
        
    def ROImapping_2D_to_3D(self, roi, x_part, y_part):
        
        """
        :Initialization required: worldmodel_data (MBW file) in any CS
        
        Parameters
        ----------
        roi : 
            ROI name as in world model file
        
        x_part : 
            Physical length of the point from the bottom left corner of plane in meters in x direction
            [x direction: Top left to Top Right]
            
        y_part : 
            Physical length of the point from the bottom left corner of plane in meters in y direction
            [y direction: Bottom left to Top left]
            
        Returns
        -------
        roi_point3d : 
            3D point of the ROI plane in same CS as the initialized world model

        """

        ROI_x_axis = np.array([self.worldmodel_data[roi]['X-Axis_x_' + self.HD],
                              self.worldmodel_data[roi]['X-Axis_y_' + self.HD],
                              self.worldmodel_data[roi]['X-Axis_z_' + self.HD]])
        ROI_y_axis = np.array([self.worldmodel_data[roi]['Y-Axis_x_' + self.HD],
                              self.worldmodel_data[roi]['Y-Axis_y_' + self.HD],
                              self.worldmodel_data[roi]['Y-Axis_z_' + self.HD]])
        ROI_A_point = np.array([self.worldmodel_data[roi]['x_A_' + self.HD],
                               self.worldmodel_data[roi]['y_A_' + self.HD],
                               self.worldmodel_data[roi]['z_A_' + self.HD]])

        ROI_y_length = np.array([self.worldmodel_data[roi]['Length_y_' + self.HD]])

        ROI_x_axis = ROI_x_axis/np.linalg.norm(ROI_x_axis)
        ROI_y_axis = ROI_y_axis / np.linalg.norm(ROI_y_axis)
        roi_point3d = ROI_A_point + x_part * ROI_x_axis - (ROI_y_length - y_part)*ROI_y_axis

        return roi_point3d
    
    def MPICHeadFrame_EulerAngles_inMPIC(self,LeftEar3D,RightEar3D,Philthrum3D):
        #Inputs points are in MPIC coordinate systems
        """
        Parameters
        ----------
        LeftEar3D : np.array(3,1)
            DESCRIPTION: MPIC coordinate systems
        RightEar3D : np.array(3,1)
            DESCRIPTION: MPIC coordinate systems
        Philthrum3D : np.array(3,1)
            DESCRIPTION: MPIC coordinate systems
    
        Returns: Yaw_mpic,Pitch_mpic,Roll_mpic in MPIC CS in degrees
        -------
    
        """
        
        LeftEar3D=LeftEar3D.reshape(3,1)
        RightEar3D=RightEar3D.reshape(3,1)
        Philthrum3D=Philthrum3D.reshape(3,1)
        x_axis=LeftEar3D-RightEar3D
        x_axis=x_axis/np.linalg.norm(x_axis)
        v=Philthrum3D-LeftEar3D
        pt_foot=LeftEar3D+(np.dot(v.reshape(-1),x_axis.reshape(-1))*x_axis)
        z_axis=Philthrum3D-pt_foot
        z_axis=z_axis/np.linalg.norm(z_axis)
        y_axis=np.cross(z_axis.reshape(-1),x_axis.reshape(-1))
        R=x_axis.reshape(3,1)
        R=np.hstack((R,y_axis.reshape(3,1)))
        R=np.hstack((R,z_axis.reshape(3,1)))
        
        pitch= np.arcsin(R[1,2])
        yaw=np.arctan2(-R[0,2],-R[2,2])
        roll=np.arctan2(R[1,0],-R[1,1])
        
        return yaw*57.3, 57.3*pitch, 57.3*roll
    
    def MPICCameraOpenCV_to_Chessboard_HeadOrientation(self,yaw,pitch,roll=0):
        """
        Parameters
        ----------
        Initialization required: R_Chessboard_to_MPICCameraOpenCV
            
        yaw : Head/Gaze Yaw angle in degrees in MPIC CS
        pitch : Head/Gaze Pitch angle in degrees in MPIC CS
        roll : Head Roll angle in degrees in MPIC CS

        Returns
        -------
        Yaw,pitch, roll transformed to Chessboard CS in degrees

        """
        alpha,beta,gamma=yaw,pitch,roll
        R_HO_MPIC=self.MPICCameraOpenCV_EulerAngles_to_RotationMatrix(alpha, beta, gamma)
        
        R_HO_CB=np.matmul(self.R_Chessboard_to_MPICCameraOpenCV.T,R_HO_MPIC)

        pitch=-np.arcsin(R_HO_CB[1,2])
        yaw=np.arctan2(R_HO_CB[0,2],R_HO_CB[2,2])
        roll=np.arctan2(R_HO_CB[1,0],R_HO_CB[1,1])
        
        return -yaw*57.3,-57.3*pitch,57.3*roll

    def VCS_to_MPICCameraOpenCV_Point3D(self, point):
        """

        :Intialization required: R_VCS_to_MPICCameraCAD and T_VCS_to_MPICCameraCAD

        :param point: VCS 3D point as numpy array of size (3,1). Unit to be same as T_VCS_to_MPICCameraCAD
        :return: Transformed point in MPIC Camera OpenCV as numpy array of size (3,1). Unit of point would be same as T_VCS_to_MPICCameraCAD
        """
        return np.matmul(self.R_MPICCameraOpenCV_to_VCS.T, point.reshape(3,1)-self.T_VCS_to_MPICCameraCAD)

    def VCS_to_MPICCameraOpenCV_Orientation(self, alpha, beta, gamma=0):
        """
        Refer GT concept documentation for details

        :Intialization required: R_VCS_to_MPICCameraCAD

        :param alpha: Yaw w.r.t. VCS Z axis in degrees
        :param beta: Pitch w.r.t. VCS Y axis in degrees
        :param gamma: Roll w.r.t. VCS X axis in degrees
        :return: Transformed yaw,pitch,roll in MPIC camera OpenCV in degrees
        """

        # Equivalent rotation matrix for given head/gaze yaw, pitch, roll w.r.t. VCS co-ordinates
        R_VCS = self.VCS_EulerAngles_to_RotationMatrix(alpha,beta,gamma)

        # Transformed rotation matrix in MPIC co-ordinates
        R_MPIC = np.matmul(self.R_MPICCameraOpenCV_to_VCS.T, R_VCS)

        alpha_vcs = np.arctan2(R_MPIC[0, 0], R_MPIC[2, 0])
        beta_vcs = -np.arcsin(R_MPIC[1,0])
        gamma_vcs = np.arctan2(-R_MPIC[1,1],-R_MPIC[1,2])

        return (180/np.pi)*alpha_vcs, (180/np.pi)*beta_vcs, (180/np.pi)*gamma_vcs

    def Chessboard_to_VCS_Point3D(self, point):
        """
        Refer GT concept documentation for details

        :Intialization required: R_VCS_to_MPICCameraCAD and T_VCS_to_MPICCameraCAD, R_Chessboard_to_MPICCameraOpenCV, T_Chessboard_to_MPICCameraOpenCV

        :param point: Chessboard 3D point as numpy array of size (3,1). Unit to be same as T_VCS_to_MPICCameraCAD
        :return: Transformed point in VCS as numpy array of size (3,1). Unit will be same as T_VCS_to_MPICCameraCAD
        """
        point_MPICCameraOpenCV = self.SmartEye_to_MPICCameraOpenCV_Point3D(point)
        point_VCS = self.MPICCameraOpenCV_to_VCS_Point3D(point_MPICCameraOpenCV.reshape(3,1))

        return point_VCS
        
    def __On_Screen_Check(self,intersection_point,screen):
        
        """
        Finds whether a point is inside a ROI or not by checking if the projection of the point in x and y direction of screen is less than the length and width respectively.
        Works for any CS except VCS. Depends on CS of world_model
        
        """
       
        x_axis = np.array((screen['X-Axis_x_'+self.HD], screen['X-Axis_y_'+self.HD], screen['X-Axis_z_'+self.HD]))
        y_axis = -1 * np.array((screen['Y-Axis_x_'+self.HD], screen['Y-Axis_y_'+self.HD], screen['Y-Axis_z_'+self.HD]))
        l1, l2 = screen['Length_x_'+self.HD], screen['Length_y_'+self.HD]
        upperleft = np.array((screen['x_A_'+self.HD], screen['y_A_'+self.HD], screen['z_A_'+self.HD]))
        
        proj_of_ip_on_x =np.dot(intersection_point-upperleft, x_axis)/((np.linalg.norm(x_axis))**2)*x_axis
        proj_of_ip_on_y =np.dot(intersection_point-upperleft, y_axis)/((np.linalg.norm(y_axis))**2)*y_axis
        x_angle=np.arccos(np.dot((intersection_point-upperleft)/(np.linalg.norm(intersection_point-upperleft)), x_axis/np.linalg.norm(x_axis)))
        y_angle=np.arccos(np.dot((intersection_point-upperleft)/(np.linalg.norm(intersection_point-upperleft)), y_axis/np.linalg.norm(y_axis)))
        if 90>x_angle*57.3>0 and 90>y_angle*57.3>0:
            if np.linalg.norm(proj_of_ip_on_x)<l1 and np.linalg.norm(proj_of_ip_on_y)<l2:
                return True
        else:
            return False
        
    def __On_Screen_Check_v2(self, intersection_point, screen):
        
        """
        Finds whether a point is inside a ROI or not by cheking if the point is between the 4 edges of the ROI.
        Works for any CS except VCS. Depends on CS of world_model
        
        """
        
        x_axis = np.array((screen['X-Axis_x_'+self.HD], screen['X-Axis_y_'+self.HD], screen['X-Axis_z_'+self.HD]))
        y_axis = -1 * np.array((screen['Y-Axis_x_'+self.HD], screen['Y-Axis_y_'+self.HD], screen['Y-Axis_z_'+self.HD]))
        l1, l2 = screen['Length_x_'+self.HD], screen['Length_y_'+self.HD]
        upperleft = np.array((screen['x_A_'+self.HD], screen['y_A_'+self.HD], screen['z_A_'+self.HD]))
        upperright = np.array((screen['x_B_'+self.HD], screen['y_B_'+self.HD], screen['z_B_'+self.HD]))
        lowerleft = np.array((screen['x_C_'+self.HD], screen['y_C_'+self.HD], screen['z_C_'+self.HD]))
        lowerright = ((upperright + l2 * (y_axis/np.linalg.norm(y_axis))) + (lowerleft + l1 * (x_axis/np.linalg.norm(x_axis))))/2
        normal = np.cross(x_axis, -1 * y_axis)
        normal = normal/np.linalg.norm(normal)
        corners = [upperleft, upperright, lowerright, lowerleft]

        for index in range(4):
            vector_ip_corner = intersection_point - corners[index]
            vector_ip_corner = vector_ip_corner/np.linalg.norm(vector_ip_corner)
            edge = corners[(index + 1) % 4] - corners[index]
            edge = edge/np.linalg.norm(edge)
            cross_product = np.cross(vector_ip_corner, edge)
            cross_product = cross_product/np.linalg.norm(cross_product)
            dot_product_with_normal = np.dot(cross_product, normal)
            if dot_product_with_normal < 0:
                return False
        return True
    
    def __On_Screen_Check_VCS(self,intersection_point,screen):
        
        """
        Finds whether a point is inside a ROI or not by checking if the projection of the point in x and y direction of screen is less than the length and width respectively.
        Works for any CS except VCS. Depends on CS of world_model
        
        """
       
        upperleft = np.array((screen['x_A_'+self.HD+'_VCS'], screen['y_A_'+self.HD+'_VCS'], screen['z_A_'+self.HD+'_VCS']))
        upperright = np.array((screen['x_B_'+self.HD+'_VCS'], screen['y_B_'+self.HD+'_VCS'], screen['z_B_'+self.HD+'_VCS']))
        lowerleft = np.array((screen['x_C_'+self.HD+'_VCS'], screen['y_C_'+self.HD+'_VCS'], screen['z_C_'+self.HD+'_VCS']))
        x_axis = upperright-upperleft
        x_axis = x_axis/np.linalg.norm(x_axis)
        y_axis = upperleft-lowerleft
        y_axis = y_axis/np.linalg.norm(y_axis)
        l1, l2 = screen['Length_x_'+self.HD], screen['Length_y_'+self.HD]
        
        
        proj_of_ip_on_x =np.dot(intersection_point-upperleft, x_axis)/((np.linalg.norm(x_axis))**2)*x_axis
        proj_of_ip_on_y =np.dot(intersection_point-upperleft, y_axis)/((np.linalg.norm(y_axis))**2)*y_axis
        x_angle=np.arccos(np.dot((intersection_point-upperleft)/(np.linalg.norm(intersection_point-upperleft)), x_axis/np.linalg.norm(x_axis)))
        y_angle=np.arccos(np.dot((intersection_point-upperleft)/(np.linalg.norm(intersection_point-upperleft)), y_axis/np.linalg.norm(y_axis)))
        if 90>x_angle*57.3>0 and 90>y_angle*57.3>0:
            if np.linalg.norm(proj_of_ip_on_x)<l1 and np.linalg.norm(proj_of_ip_on_y)<l2:
                return True
        else:
            return False
    
    def __On_Screen_Check_v2_VCS(self, intersection_point, screen):
        
        """
        Finds whether a point is inside a ROI or not by checking if the projection of the point in x and y direction of screen is less than the length and width respectively.
        Works for VCS. World model should be in VCS
        
        """
        
        #x_axis = np.array((screen['X-Axis_x_'+self.HD], screen['X-Axis_y_'+self.HD], screen['X-Axis_z_'+self.HD]))
        #y_axis = -1 * np.array((screen['Y-Axis_x_'+self.HD], screen['Y-Axis_y_'+self.HD], screen['Y-Axis_z_'+self.HD]))
        l1, l2 = screen['Length_x_'+self.HD], screen['Length_y_'+self.HD]
        upperleft = np.array((screen['x_A_'+self.HD+'_VCS'], screen['y_A_'+self.HD+'_VCS'], screen['z_A_'+self.HD+'_VCS']))
        upperright = np.array((screen['x_B_'+self.HD+'_VCS'], screen['y_B_'+self.HD+'_VCS'], screen['z_B_'+self.HD+'_VCS']))
        lowerleft = np.array((screen['x_C_'+self.HD+'_VCS'], screen['y_C_'+self.HD+'_VCS'], screen['z_C_'+self.HD+'_VCS']))
        x_axis = upperright-upperleft
        x_axis = x_axis/np.linalg.norm(x_axis)
        y_axis = upperleft-lowerleft
        y_axis = y_axis/np.linalg.norm(y_axis)
        lowerright = ((upperright + l2 * (y_axis/np.linalg.norm(y_axis))) + (lowerleft + l1 * (x_axis/np.linalg.norm(x_axis))))/2
        normal = np.cross(x_axis, -1 * y_axis)
        normal = normal/np.linalg.norm(normal)
        corners = [upperleft, upperright, lowerright, lowerleft]

        for index in range(4):
            vector_ip_corner = intersection_point - corners[index]
            vector_ip_corner = vector_ip_corner/np.linalg.norm(vector_ip_corner)
            edge = corners[(index + 1) % 4] - corners[index]
            edge = edge/np.linalg.norm(edge)
            cross_product = np.cross(vector_ip_corner, edge)
            cross_product = cross_product/np.linalg.norm(cross_product)
            dot_product_with_normal = np.dot(cross_product, normal)
            if dot_product_with_normal < 0:
                return False
        return True
    
    def VCS_EulerAngles_to_RotationMatrix(self, alpha, beta, gamma):

        """
        Refer GT concept documentation for details

        :param alpha: Rotation w.r.t. VCS Z axis (degrees)
        :param beta:  Rotation w.r.t. VCS Y axis (degrees)
        :param gamma: Rotation w.r.t. VCS X axis (degrees)
        :return: Intrinsic rotation matrix of size (3,3)
        """
        alpha = alpha / (180/np.pi)
        beta = beta / (180/np.pi)
        gamma = gamma / (180/np.pi)

        sin_alpha = np.sin(alpha)
        cos_alpha = np.cos(alpha)

        sin_beta = np.sin(beta)
        cos_beta = np.cos(beta)

        sin_gamma = np.sin(gamma)
        cos_gamma = np.cos(gamma)

        # Elementary rotation matrix for alpha
        R_alpha = np.array([[cos_alpha, -sin_alpha, 0],
                            [sin_alpha, cos_alpha, 0],
                            [0, 0, 1]])

        # Elementary rotation matrix for beta
        R_beta = np.array([[cos_beta, 0, sin_beta],
                           [0, 1, 0],
                           [-sin_beta, 0, cos_beta]])

        # Elementary rotation matrix for gamma
        R_gamma = np.array([[1, 0, 0],
                            [0, cos_gamma, -sin_gamma],
                            [0, sin_gamma, cos_gamma]])

        # Intrinsic rotation matrix
        R = np.matmul(R_alpha, np.matmul(R_beta, R_gamma))

        return R.reshape(3,3)

    def MPICHO_EulerAngles_to_RotationMatrix(self, alpha, beta, gamma):
        
        
        """
        #Functionality not in use anymore
            Internal 
            
        Returns: Intrinsic rotation matrix of size (3,3)
        """

        alpha = alpha / (180 / np.pi)
        beta = beta / (180 / np.pi)
        gamma = gamma / (180 / np.pi)

        sin_alpha = np.sin(alpha)
        cos_alpha = np.cos(alpha)

        sin_beta = np.sin(beta)
        cos_beta = np.cos(beta)

        sin_gamma = np.sin(gamma)
        cos_gamma = np.cos(gamma)

        R = np.array([[sin_alpha*cos_gamma - sin_gamma*cos_alpha*sin_beta, sin_alpha*sin_gamma+cos_alpha*sin_beta*cos_gamma, -cos_alpha*cos_beta],
                     [-cos_alpha*cos_gamma-sin_alpha*sin_beta*sin_gamma, -sin_gamma*cos_alpha+cos_gamma*sin_alpha*sin_beta, -sin_alpha*cos_beta],
                     [-sin_gamma*cos_beta, cos_beta*cos_gamma, sin_beta]])

        return R.reshape(3,3)

    def Chessboard_EulerAngles_to_RotationMatrix(self, alpha, beta, gamma):

        """
        Refer GT concept documentation for details

        :param alpha: Rotation w.r.t. Chessboard Y axis (degrees)
        :param beta:  Rotation w.r.t. Chessboard X axis (degrees)
        :param gamma: Rotation w.r.t. Chessboard Z axis (degrees)
        :return: Intrinsic rotation matrix of size (3,3)
        """
        alpha = alpha / (180/np.pi)
        beta = beta / (180/np.pi)
        gamma = gamma / (180/np.pi)

        sin_alpha = np.sin(alpha)
        cos_alpha = np.cos(alpha)

        sin_beta = np.sin(beta)
        cos_beta = np.cos(beta)

        sin_gamma = np.sin(gamma)
        cos_gamma = np.cos(gamma)

        # Elementary rotation matrix for alpha
        R_alpha = np.array([[cos_alpha, 0, sin_alpha],
                            [0, 1, 0],
                            [-sin_alpha, 0, cos_alpha]])

        # Elementary rotation matrix for beta
        R_beta = np.array([[1, 0, 0],
                           [0, cos_beta, -sin_beta],
                           [0, sin_beta, cos_beta]])

        R_gamma = np.array([[cos_gamma, -sin_gamma, 0],
                            [sin_gamma, cos_gamma, 0],
                            [0, 0, 1]])

        # Elementary rotation matrix for gamma
        R = np.matmul(R_alpha, np.matmul(R_beta, R_gamma))

        return R.reshape(3,3)

    def MPICCameraOpenCV_EulerAngles_to_RotationMatrix(self, alpha, beta, gamma):
        """

        :param alpha: Rotation w.r.t. MPIC openCV Y axis (degrees)
        :param beta:  Rotation w.r.t. MPIC openCV X axis (degrees)
        :param gamma: Rotation w.r.t. MPIC openCV Z axis (degrees)
        :return: RotationMatrix of size(3,3)
        """
        alpha = alpha / (180/np.pi)
        beta = beta / (180/np.pi)
        gamma = gamma / (180/np.pi)

        sin_alpha = np.sin(alpha)
        cos_alpha = np.cos(alpha)

        sin_beta = np.sin(beta)
        cos_beta = np.cos(beta)

        sin_gamma = np.sin(gamma)
        cos_gamma = np.cos(gamma)


        R_MPICCameraOpenCV = np.array([[cos_alpha*cos_gamma+sin_alpha*sin_beta*sin_gamma, -sin_alpha*cos_gamma*sin_beta+cos_alpha*sin_gamma, -sin_alpha*cos_beta],
                                       [cos_beta*sin_gamma, -cos_beta*cos_gamma, sin_beta],
                                       [sin_beta*cos_alpha*sin_gamma-sin_alpha*cos_gamma, -sin_alpha*sin_gamma-sin_beta*cos_alpha*cos_gamma, -cos_alpha*cos_beta]])

        return R_MPICCameraOpenCV.reshape(3,3)

    def __TransformDepthframe(self, intrinsic_params_depthcamera, intrinsic_params_mpiccamera, depth_image):

        """

        :param intrinsic_params_depthcamera:
        :param intrinsic_params_mpiccamera:
        :param depth_image:
        :return:
        """

        DEPTH_CUTOFF = 2500

        # Reading camera matrix and distortion co-efficients
        K_depth = intrinsic_params_depthcamera['camera_matrix']
        dist_depth = intrinsic_params_depthcamera['dist_coeff']
        K_mpic = intrinsic_params_mpiccamera['camera_matrix']
        dist_mpic = intrinsic_params_mpiccamera['dist_coeff']

        # Replace all depth with 0 where depth values are > DEPTH_CUTOFF
        deptharray=np.where(depth_image<2500,depth_image,0)/1000
        w, h=deptharray.shape[0],deptharray.shape[1]

        #newcameramtx, roi = cv2.getOptimalNewCameraMatrix(K_depth, dist_depth, (w,h),   1, (w,h))

        # Un-distort depth image
        deptharray = cv2.undistort(deptharray, K_depth, dist_depth, None, K_depth)

        # Calculate point cloud from depth
        xd=(deptharray/K_depth[0][0])*(((np.arange(0,deptharray.shape[1]))*np.ones((deptharray.shape[0],1)))-K_depth[0][2]*np.ones((deptharray.shape[0],deptharray.shape[1])))
        yd=(deptharray/K_depth[1][1])*((np.arange(0,deptharray.shape[0])*np.ones((deptharray.shape[1],1))).T-K_depth[1][2]*np.ones((deptharray.shape[0],deptharray.shape[1])))
        zd = deptharray
        point_3d = np.stack([xd,yd,zd])

        # Flatten out each channel of point cloud array
        totalpixel=deptharray.shape[0]*deptharray.shape[1]
        fpoint=point_3d.reshape(3,totalpixel)

        # Transform point cloud 3D from Kinect depth camera to kinect color camera
        point_colorcam=np.matmul(self.R_KinectCameraColor_to_KinectCameraDepth.T,fpoint-self.T_KinectCameraColor_to_KinectCameraDepth@np.ones((1,totalpixel)))

        # Transform point cloud 3D from Kinect color camera to chessboard
        point_chessboard =np.matmul(self.R_Chessboard_to_KinectCameraColor.T, point_colorcam-self.T_Chessboard_to_KinectCameraColor@np.ones((1,totalpixel)))

        # Transform point cloud 3D from chessboard to MPIC camera OpenCV
        point_aptive = np.matmul(self.R_Chessboard_to_MPICCameraOpenCV,point_chessboard)+self.T_Chessboard_to_MPICCameraOpenCV@np.ones((1,totalpixel))

        # Reconstruct matrix for each channel
        point_aptive1=point_aptive.reshape(3,deptharray.shape[0],deptharray.shape[1])

        # Get depth data only
        final_depth=point_aptive1[2]

        # Project 3D point into MPIC camera image plane to get the U,V
        point_aptive_2d = cv2.projectPoints(point_chessboard, self.R_Chessboard_to_MPICCameraOpenCV,
                                              self.T_Chessboard_to_MPICCameraOpenCV, K_mpic, dist_mpic)[0]

        # Return final depth image w.r.t. MPIC camera OpenCV co-ordinate frame and in millimeters keeping the holes in original image as holes only
        # Return corresponding pixel co-ordinate in MPIC camera image plane
        return final_depth*(np.where(deptharray==0, deptharray, 1000)), np.squeeze(point_aptive_2d, axis=1).T

    def MPICCameraCAD_EulerAngles_to_RotattionMatrix(self, alpha, beta, gamma):
        """

        :param alpha: Rotation w.r.t. MPIC CAD Z axis (degrees)
        :param beta:  Rotation w.r.t. MPIC CAD Y axis (degrees)
        :param gamma: Rotation w.r.t. MPIC CAD X axis (degrees)
        :return: RotationMatrix of size(3,3)
        """
        alpha = alpha / (180/np.pi)
        beta = beta / (180/np.pi)
        gamma = gamma / (180/np.pi)

        sin_alpha = np.sin(alpha)
        cos_alpha = np.cos(alpha)

        sin_beta = np.sin(beta)
        cos_beta = np.cos(beta)

        sin_gamma = np.sin(gamma)
        cos_gamma = np.cos(gamma)


        R_MPICCameraCAD = np.array([[-sin_alpha*cos_beta,-(cos_alpha*cos_gamma+sin_alpha*sin_beta*sin_gamma) , -(-sin_alpha*cos_gamma*sin_beta+cos_alpha*sin_gamma)],
                                 [sin_beta, -cos_beta*sin_gamma , cos_beta*cos_gamma],
                                 [-cos_alpha*cos_beta, -(sin_beta*cos_alpha*sin_gamma-sin_alpha*cos_gamma), -(-sin_alpha*sin_gamma-sin_beta*cos_alpha*cos_gamma)]])
        return R_MPICCameraCAD.reshape(3,3)
    
    def OptiTrack_EulerAngles_to_RotationMatrix(self,yaw,pitch,roll):
        """

        :param yaw: Rotation w.r.t. OptiTrack Y axis (Radians)
        :param pitch:  Rotation w.r.t. OptiTrack X axis (Radians)
        :param roll: Rotation w.r.t. OptiTrack Z axis (Radians)
        :return: RotationMatrix of size(3,3)
        """
        
        sin_yaw = np.sin(yaw)
        cos_yaw = np.cos(yaw)
    
        sin_pitch = np.sin(pitch)
        cos_pitch = np.cos(pitch)
    
        sin_roll = np.sin(roll)
        cos_roll = np.cos(roll)
    
        # Elementary rotation matrix for yaw
        R_yaw = np.array([[cos_yaw, 0, sin_yaw],
                          [0, 1, 0],
                          [-sin_yaw, 0, cos_yaw]])
    
        # Elementary rotation matrix for pitch
        R_pitch = np.array([[1, 0, 0],
                            [0, cos_pitch, -sin_pitch],
                            [0, sin_pitch, cos_pitch]])
    
        R_roll = np.array([[cos_roll, -sin_roll, 0],
                           [sin_roll, cos_roll, 0],
                           [0, 0, 1]])
    
        # Elementary rotation matrix for roll
        R_opti = np.matmul(R_pitch, np.matmul(R_yaw, R_roll))
        return R_opti
    
    def OptiTrack_Quaternion_to_Euler(self,quat):
        """
        :param quat: Quaternion from OptiTrack (4,)
        
        :return: Yaw,Pitch,Roll: OptiTrack CoordinateSystem & x HeadFrame in Radians
        """
        
        #Transforming Quaternion to Eueler Angles
        r = Rotation.from_quat(np.array([quat[0], quat[1],quat[2], quat[3]]))
    
        roll, yaw, pitch = r.as_euler('zyx', degrees=False)
        
        return yaw,pitch,roll
    
    def OptiTrack_Quaternion_to_Euler_MultiplePoints(self,quats):
        """
        :param quat: Quaternion from OptiTrack (N,4)
        
        :return: Yaw,Pitch,Roll: OptiTrack CoordinateSystem & OptiTrack HeadFrame (N,3) in Radians
        """
        
        #Transforming Quaternion to Eueler Angles
        r = Rotation.from_quat(np.array(quats))
    
        ypr = r.as_euler('zyx', degrees=False)
        
        return ypr[:,1],ypr[:,2],ypr[:,0]
    
    
    def OptiTrack_EulerAngles_to_RotationMatrix_MultiplePoints(self,yaw,pitch,roll):
        
        """

        :param yaw: Rotation w.r.t. OptiTrack Y axis (Radians) of size Nx1
        :param pitch:  Rotation w.r.t. OptiTrack X axis (Radians) of size Nx1
        :param roll: Rotation w.r.t. OptiTrack Z axis (Radians) of size Nx1
        :return: RotationMatrix of size(N,3,3)
        """
        
        sin_yaw = np.sin(yaw)
        cos_yaw = np.cos(yaw)
    
        sin_pitch = np.sin(pitch)
        cos_pitch = np.cos(pitch)
    
        sin_roll = np.sin(roll)
        cos_roll = np.cos(roll)
        
        N=len(yaw)
        
        #Elementary matrices
        R_yaw = np.array([[cos_yaw, np.zeros(N), sin_yaw],
                  [np.zeros(N), np.ones(N), np.zeros(N)],
                  [-sin_yaw, np.zeros(N), cos_yaw]])
        
        R_pitch = np.array([[np.ones(N), np.zeros(N), np.zeros(N)],
                            [np.zeros(N), cos_pitch, -sin_pitch],
                            [np.zeros(N), sin_pitch, cos_pitch]])
        
        R_roll = np.array([[cos_roll, -sin_roll, np.zeros(N)],
                           [sin_roll, cos_roll, np.zeros(N)],
                           [np.zeros(N), np.zeros(N), np.ones(N)]])
    
    
        # Elementary rotation matrix for roll
        R_yaw=R_yaw.transpose(2,0,1)
        R_pitch=R_pitch.transpose(2,0,1)
        R_roll=R_roll.transpose(2,0,1)
        R_opti = np.matmul(R_pitch, np.matmul(R_yaw, R_roll))
        return R_opti
    
    
    
    
class MBWorld:
    
    def __init__(self,display_flag=True):
        self.display_flag=display_flag
        self.transformation_obj = Transformations(display_flag=0) 
        self.R_Chessboard_to_MPICCameraOpenCV=np.eye(3)
        self.T_Chessboard_to_MPICCameraOpenCV=np.zeros(3).reshape(3,1)
        
        # Rotation Matrix from VCS to MPIC Camera CAD - Default (Camera Yaw = 0, Pitch = 0, Roll = 0)
        self.R_VCS_to_MPICCameraCAD = np.array([0.,0.,0.])
        # Translation Vector from VCS to MPIC Camera CAD - Default (No translation)
        self.T_VCS_to_MPICCameraCAD = np.array([0, 0, 0]).reshape(3,1)

        # Rotation Matrix from MPIC Camera OpenCV to MPIC Camera CAD - Default
        self.R_MPICCameraOpenCV_to_MPICCameraCAD = np.array([[ 0, 0, 1],
                                                             [-1, 0, 0],
                                                             [ 0,-1, 0]])
        # Translation Vector from MPIC Camera OpenCV to MPIC Camera CAD - Default (No Translation)
        self.T_MPICCameraOpenCV_to_MPICCameraCAD = np.array([0,0,0]).reshape(3,1)

        # Rotation Matrix from MPIC Camera OpenCV to VCS - Default
        self.R_MPICCameraOpenCV_to_VCS = np.identity(3)
        
        self.HD='LHD'
        
    def initialize(self,R_Chessboard_to_MPICCameraOpenCV=None,
                   T_Chessboard_to_MPICCameraOpenCV=None,
                   R_VCS_to_MPICCameraCAD=None,
                   T_VCS_to_MPICCameraCAD=None,
                   HD=None):
        
        # Initializing R_Chessboard_to_MPICCameraOpenCV
        if R_Chessboard_to_MPICCameraOpenCV is None:
            if self.display_flag:
                print('R_Chessboard_to_MPICCameraOpenCV is not set. Will default to \n{}\n'.format(str(self.R_Chessboard_to_MPICCameraOpenCV)))
        else:
            self.R_Chessboard_to_MPICCameraOpenCV = R_Chessboard_to_MPICCameraOpenCV
            if self.display_flag:
                print('R_Chessboard_to_MPICCameraOpenCV is set to \n{}\n'.format(str(self.R_Chessboard_to_MPICCameraOpenCV)))

        #Initializing T_Chessboard_to_MPICCameraOpenCV
        if T_Chessboard_to_MPICCameraOpenCV is None:
            if self.display_flag:
                print('T_Chessboard_to_MPICCameraOpenCV is not set. Will default to {}\n'.format(str(self.T_Chessboard_to_MPICCameraOpenCV)))
        else:
            self.T_Chessboard_to_MPICCameraOpenCV = T_Chessboard_to_MPICCameraOpenCV
            if self.display_flag:
                print('T_Chessboard_to_MPICCameraOpenCV is set to {}\n'.format(str(self.T_Chessboard_to_MPICCameraOpenCV)))
                
        # Initializing R_VCS_to_MPICCameraCAD
        if R_VCS_to_MPICCameraCAD is None:
            if self.display_flag:
                print('R_VCS_to_MPICCameraCAD is not set. Will default to \n{}\n'.format(str(self.R_VCS_to_MPICCameraCAD)))
        else:
            self.R_VCS_to_MPICCameraCAD = R_VCS_to_MPICCameraCAD
            
            if self.display_flag:
                print('R_VCS_to_MPICCameraCAD is set to \n{}\n'.format(str(self.R_VCS_to_MPICCameraCAD)))

        # Initializing T_VCS_to_MPICCameraCAD
        if T_VCS_to_MPICCameraCAD is None:
            if self.display_flag:
                print('T_VCS_to_MPICCameraCAD is not set. Will default to \n{}\n'.format(str(self.T_VCS_to_MPICCameraCAD)))
        else:
            self.T_VCS_to_MPICCameraCAD = T_VCS_to_MPICCameraCAD
            if self.display_flag:
                print('T_VCS_to_MPICCameraCAD is set to \n{}\n'.format(str(self.T_VCS_to_MPICCameraCAD)))
                
        # Initializing MPICCameraOpenCV_to_VCS
        # self.R_MPICCameraOpenCV_to_VCS = np.matmul(self.R_VCS_to_MPICCameraCAD, self.R_MPICCameraOpenCV_to_MPICCameraCAD)
        # if self.display_flag:
        #     print('R_MPICCameraOpenCV_to_VCS is set to \n{}\n'.format(str(self.R_MPICCameraOpenCV_to_VCS)))

        if HD is None:
            if self.display_flag:
                print('HD is not set. Will default to {}\n'.format(str(self.HD)))
        else:
            self.HD = HD
            if self.display_flag:
                print('HD is set to {}\n'.format(str(self.HD)))
        self.transformation_obj.initialize(R_Chessboard_to_MPICCameraOpenCV=self.R_Chessboard_to_MPICCameraOpenCV, T_Chessboard_to_MPICCameraOpenCV=self.T_Chessboard_to_MPICCameraOpenCV,R_VCS_to_MPICCameraCAD=self.R_VCS_to_MPICCameraCAD ,
        T_VCS_to_MPICCameraCAD=self.T_VCS_to_MPICCameraCAD,HD=self.HD)
        

    def Generate_WorldModel_from_MBW(self,mbw_dict):
        if 'car_type' in mbw_dict.keys():
            car_type = mbw_dict['car_type'].upper()
        else:
            print('car_type is not present in keys in the MBW')
            return
        if 'ROI' in mbw_dict.keys():
            screen_detected = mbw_dict['ROI']
        else:
            screen_detected=[]
            print('ROI is not present in keys in the MBW')

        screens_dict = dict()
        world_model_dict = dict()
        for each_screen in screen_detected:
            name_info = each_screen['name']
            upperLeft_info = each_screen['upperLeft']
            xAxis_info = each_screen['xAxis']
            yAxis_info = each_screen['yAxis']
            size_info = each_screen['size']
            resolution_info = each_screen['resolution']

            screens_dict[name_info] = {"upperLeft" : upperLeft_info,
                                       "xAxis" : xAxis_info,
                                       "yAxis": yAxis_info,
                                       "size": size_info,
                                       "resolution": resolution_info}
    
            pt_A = np.array(upperLeft_info)
            pt_B = pt_A + size_info[0]*np.array(xAxis_info)/np.linalg.norm(xAxis_info)
            pt_C = pt_A - size_info[1]*np.array(yAxis_info)/np.linalg.norm(yAxis_info)
        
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
        
        return world_model_dict
    
    def Get_POIWorld_from_MBW(self,mbw_dict):
        if 'POI' in mbw_dict.keys():
            points_detected = mbw_dict['POI']
        else:
            points_detected=[]
            print('key POI is not present in the MBW')
        points_dict = dict()
        for each_point in points_detected:
            pt_name_info = each_point['name']
            center_info = each_point['center']
            points_dict[pt_name_info]= {'x': center_info[0] ,
                                        'y': center_info[1] ,
                                        'z': center_info[2]
                                        }
            points_dict[pt_name_info]['color'] = each_point['color']
 
        return points_dict
    

        
    def Transform_MBW_MPIC_to_Chessboard(self,mpic_mbw_dict):
        """
        :Initialization required: R_Chessboard_to_MPICCameraOpenCV, T_Chessboard_to_MPICCameraOpenCV

        Parameters
        ----------
        mpic_mbw_dict : MBW file in MPIC CS

        Returns
        -------
        mbw_dict_ch : MBW file in CB CS

        """
        if 'car_type' in mpic_mbw_dict.keys():
            car_type = mpic_mbw_dict['car_type'].upper()
        else:
            print('car_type is not present in keys in the MBW')
            return
        if 'ROI' in mpic_mbw_dict.keys():
            screen_detected = mpic_mbw_dict['ROI']
        else:
            screen_detected=[]
        version = "v1.0.3"
        mbw_dict_ch = dict()
        mbw_dict_ch['car_type'] = car_type
        if 'car_id' in mpic_mbw_dict.keys():
            mbw_dict_ch['car_id']=mpic_mbw_dict['car_id']
        mbw_dict_ch['coordinate'] = "CH"
        mbw_dict_ch['version'] = version
        mbw_dict_ch['ROI'] = []
        mbw_dict_ch['POI'] = []
        
    
        for each_screen in screen_detected:
            
            name_info = each_screen['name']
            upperLeft_info = np.array(each_screen['upperLeft']).reshape(3,1)
            xAxis_info = np.array(each_screen['xAxis']).reshape(3,1)
            yAxis_info = np.array(each_screen['yAxis']).reshape(3,1)
            size_info = each_screen['size']
            resolution_info = each_screen['resolution']
    
    
            pt_A = np.array(upperLeft_info)
            pt_A_ch = self.transformation_obj.MPICCameraOpenCV_Point3D_to_SmartEye(pt_A.reshape(3,1)).reshape(-1)
    
            if np.any(np.array(xAxis_info)):
                pt_B = pt_A + float(size_info[0]) * np.array(xAxis_info) / np.linalg.norm(np.array(xAxis_info))
                pt_B_ch = self.transformation_obj.MPICCameraOpenCV_Point3D_to_SmartEye(pt_B.reshape(3,1)).reshape(-1)
                xAxis_info_ch = float(size_info[0])*np.array(pt_B_ch - pt_A_ch)/ np.linalg.norm(np.array(pt_B_ch - pt_A_ch))
            else:
                xAxis_info_ch = np.array([0.0, 0.0, 0.0])
                #pt_B_ch = self.transformation_obj.MPICCameraOpenCV_Point3D_to_SmartEye(pt_B.reshape(3,1)).reshape(-1)
    
            if np.any(np.array(yAxis_info)):
                pt_C = pt_A - float(size_info[1]) * np.array(yAxis_info) / np.linalg.norm(np.array(yAxis_info))
                pt_C_ch = self.transformation_obj.MPICCameraOpenCV_Point3D_to_SmartEye(pt_C.reshape(3,1)).reshape(-1)
                yAxis_info_ch = float(size_info[1])*np.array(pt_A_ch - pt_C_ch)/ np.linalg.norm(np.array(pt_A_ch - pt_C_ch))
            else:
                yAxis_info_ch = np.array([0.0, 0.0, 0.0])
                #pt_C_ch = self.transformation_obj.MPICCameraOpenCV_Point3D_to_SmartEye(pt_C.reshape(3,1)).reshape(-1)

            # xAxis_info_ch = np.array(pt_B_ch - pt_A_ch)/ np.linalg.norm(np.array(pt_B_ch - pt_A_ch))
            # yAxis_info_ch = np.array(pt_A_ch - pt_C_ch)/ np.linalg.norm(np.array(pt_A_ch - pt_C_ch))
    
            each_roi_details = {
                "name": name_info,
                "upperLeft": list(pt_A_ch),
                "xAxis": list(xAxis_info_ch),
                "yAxis": list(yAxis_info_ch),
                "size": size_info,
                "resolution": resolution_info
                }

            mbw_dict_ch['ROI'].append(each_roi_details)

    
        if 'POI' in mpic_mbw_dict.keys() and len(mpic_mbw_dict['POI']) > 0:
    
            points_detected = mpic_mbw_dict['POI']
    
            for each_point in points_detected:
                # each_point = points_detected[0]
                pt_name_info = each_point['name']
                center_info = [float(each_point['center'][0]),float(each_point['center'][1]),float(each_point['center'][2])]
                color_info = each_point['color']
                parent_roi_info = each_point['Parent_ROI']
                #print(center_info)
                #self.
                center_info_ch = self.transformation_obj.MPICCameraOpenCV_Point3D_to_SmartEye(np.array(center_info).reshape(3,1)).reshape(-1)
                center_info_ch_str=[str(center_info_ch[0]),str(center_info_ch[1]),str(center_info_ch[2])]
                each_poi_data = {"name": pt_name_info,
                            "color": color_info,
                            "center": list(center_info_ch_str),
                            "Parent_ROI": parent_roi_info}
    
                mbw_dict_ch['POI'].append(each_poi_data)
    
        return mbw_dict_ch
        
        
    def Transform_MBW_Chessboard_to_MPIC(self,ches_mbw_dict):
        
        """
        :Initialization required: R_Chessboard_to_MPICCameraOpenCV, T_Chessboard_to_MPICCameraOpenCV

        Parameters
        ----------
        mpic_mbw_dict : MBW file in CB CS

        Returns
        -------
        mbw_dict_ch : MBW file in MPIC CS

        """
        
        if 'car_type' in ches_mbw_dict.keys():
            car_type = ches_mbw_dict['car_type'].upper()
        else:
            print('car_type is not present in keys in the MBW')
            return
        if 'ROI' in ches_mbw_dict.keys():
            screen_detected = ches_mbw_dict['ROI']
        else:
            screen_detected=[]
        version = "v1.0.3"
        mbw_dict_mpic = dict()
        mbw_dict_mpic['car_type'] = car_type
        if 'car_id' in ches_mbw_dict.keys():
            mbw_dict_mpic['car_id']=ches_mbw_dict['car_id']
        mbw_dict_mpic['coordinate'] = "MPIC"
        mbw_dict_mpic['version'] = version
        mbw_dict_mpic['ROI'] = []
        mbw_dict_mpic['POI'] = []
        
    
        for each_screen in screen_detected:
            
            name_info = each_screen['name']
            upperLeft_info = each_screen['upperLeft']
            xAxis_info = np.array(each_screen['xAxis']).reshape(3,1)
            yAxis_info = np.array(each_screen['yAxis']).reshape(3,1)
            size_info = each_screen['size']
            resolution_info = each_screen['resolution']

            pt_A = np.array(upperLeft_info).reshape(3,1)
            pt_A_mpic = self.transformation_obj.SmartEye_to_MPICCameraOpenCV_Point3D(pt_A).reshape(-1)
    
            if np.any(np.array(xAxis_info)):
                pt_B = pt_A + float(size_info[0]) * (np.array(xAxis_info) / np.linalg.norm(np.array(xAxis_info)))
                pt_B_mpic = self.transformation_obj.SmartEye_to_MPICCameraOpenCV_Point3D(pt_B.reshape(3,1)).reshape(-1)
                xAxis_info_mpic = float(size_info[0])*np.array(pt_B_mpic - pt_A_mpic)/ np.linalg.norm(np.array(pt_B_mpic - pt_A_mpic))
            else:
                xAxis_info_mpic = np.array([0.0, 0.0, 0.0])
                #pt_B_mpic = self.transformation_obj.SmartEye_to_MPICCameraOpenCV_Point3D(pt_B.reshape(3,1)).reshape(-1)
                
            if np.any(np.array(yAxis_info)):
                #print('here')
                pt_C = pt_A - float(size_info[1]) * (np.array(yAxis_info) / np.linalg.norm(np.array(yAxis_info)))
                pt_C_mpic = self.transformation_obj.SmartEye_to_MPICCameraOpenCV_Point3D(pt_C.reshape(3,1)).reshape(-1)
                yAxis_info_mpic = float(size_info[1])*np.array(pt_A_mpic - pt_C_mpic)/ np.linalg.norm(np.array(pt_A_mpic - pt_C_mpic))
            else:
                yAxis_info_mpic = np.array([0.0, 0.0, 0.0])


    
            each_roi_details = {
                "name": name_info,
                "upperLeft": list(pt_A_mpic),
                "xAxis": list(xAxis_info_mpic),
                "yAxis": list(yAxis_info_mpic),
                "size": size_info,
                "resolution": resolution_info
                }

            mbw_dict_mpic['ROI'].append(each_roi_details)

    
        if 'POI' in ches_mbw_dict.keys() and len(ches_mbw_dict['POI']) > 0:
    
            points_detected = ches_mbw_dict['POI']
    
            for each_point in points_detected:
                pt_name_info = each_point['name']
                center_info = [float(each_point['center'][0]),float(each_point['center'][1]),float(each_point['center'][2])]
                color_info = each_point['color']
                parent_roi_info = each_point['Parent_ROI']
                center_info_mpic = list(self.transformation_obj.SmartEye_to_MPICCameraOpenCV_Point3D(np.array(center_info).reshape(3,1)).reshape(-1))
                center_info_mpic_float=[float(center_info_mpic[0]),float(center_info_mpic[1]),float(center_info_mpic[2])]
                center_info_mpic_str=[str(center_info_mpic[0]),str(center_info_mpic[1]),str(center_info_mpic[2])]
                each_poi_data = {"name": pt_name_info,
                            "color": color_info,
                            "center": center_info_mpic_str,
                            "Parent_ROI": parent_roi_info}
    
                mbw_dict_mpic['POI'].append(each_poi_data)
    
        return mbw_dict_mpic
    
        
    def flip_MBW(self,mpic_mbw_dict):
        """
        
        Parameters
        ----------
        mpic_mbw_dict : MBW file in MPIC CS

        Returns
        -------
        mbw_dict_flip : MBW file in MPIC CS but flipped and also changes the POI mapping with ROIs

        """
        
        if 'car_type' in mpic_mbw_dict.keys():
            car_type = mpic_mbw_dict['car_type'].upper()
        else:
            print('car_type is not present in keys in the MBW')
            return
        if 'ROI' in mpic_mbw_dict.keys():
            screen_detected = mpic_mbw_dict['ROI']
        else:
            screen_detected=[]
        version = "v2.0.0"
        mbw_dict_flip = dict()
        mbw_dict_flip['car_type'] = car_type
        if 'car_id' in mpic_mbw_dict.keys():
            mbw_dict_flip['car_id']=mpic_mbw_dict['car_id']
        mbw_dict_flip['coordinate'] = "MPIC"
        mbw_dict_flip['flip_flag'] = "1"
        mbw_dict_flip['version'] = version
        mbw_dict_flip['ROI'] = []
        mbw_dict_flip['POI'] = []
        
    
        for each_screen in screen_detected:
            
            name_info = each_screen['name']
            upperLeft_info = np.array(each_screen['upperLeft']).reshape(3,1)
            #upperLeft_info[0]=-1*upperLeft_info[0]
            xAxis_info = np.array(each_screen['xAxis']).reshape(-1)
            yAxis_info = np.array(each_screen['yAxis']).reshape(-1)
            size_info = each_screen['size']
            resolution_info = each_screen['resolution']
            
            pt_A_old = np.array(upperLeft_info).reshape(-1)
            pt_B=np.array(pt_A_old)
            pt_B[0]=-1*pt_B[0]

            
            if np.any(np.array(xAxis_info)):
                pt_B_old = pt_A_old + (float(size_info[0])*(np.array(xAxis_info) / np.linalg.norm(np.array(xAxis_info))))
                pt_A=np.array(pt_B_old).reshape(-1)

                pt_A[0]=-1*pt_A[0]

                xAxis_info = (float(size_info[0])*np.array(pt_B - pt_A))/ np.linalg.norm(np.array(pt_B - pt_A))
                xAxis_info=xAxis_info.reshape(-1)
                
            else:
                pt_A= np.array([0.0, 0.0, 0.0]).reshape(-1)
                xAxis_info = np.array([0.0, 0.0, 0.0])
                
            if np.any(np.array(yAxis_info)):
                pt_D_old = pt_B_old - (float(size_info[1]) * (np.array(yAxis_info) / np.linalg.norm(np.array(yAxis_info))))
                pt_C = np.array(pt_D_old).reshape(-1)
                
                pt_C[0]=-1*pt_C[0]
                
                yAxis_info = (float(size_info[1])*np.array(pt_A - pt_C))/ np.linalg.norm(np.array(pt_A - pt_C))
                yAxis_info=yAxis_info.reshape(-1)
            else:
                yAxis_info = np.array([0.0, 0.0, 0.0])
                    
            each_roi_details = {
                "name": name_info,
                "upperLeft": list(pt_A),
                "xAxis": list(xAxis_info),
                "yAxis": list(yAxis_info),
                "size": size_info,
                "resolution": resolution_info
                }

            mbw_dict_flip['ROI'].append(each_roi_details)
    
    
        if 'POI' in mpic_mbw_dict.keys() and len(mpic_mbw_dict['POI']) > 0:
    
            points_detected = mpic_mbw_dict['POI']
            self.transformation_obj.initialize(R_Chessboard_to_MPICCameraOpenCV=self.R_Chessboard_to_MPICCameraOpenCV, T_Chessboard_to_MPICCameraOpenCV=self.T_Chessboard_to_MPICCameraOpenCV,worldmodel_data=mbw_dict_flip,HD=self.HD)
            for each_point in points_detected:
                # each_point = points_detected[0]
                pt_name_info = each_point['name']
                center_info = [float(each_point['center'][0]),float(each_point['center'][1]),float(each_point['center'][2])]
                #center_info[0]=-1*center_info[0]
                center_info=np.array(center_info).reshape(-1)
                #origin=-1*self.T_Chessboard_to_MPICCameraOpenCV
                origin=self.T_Chessboard_to_MPICCameraOpenCV
                origin[0]=-1*origin[0]
                #origin[1]=origin[1]-0.15
                origin=np.array(origin).reshape(-1)
                direction=(center_info-origin)/np.linalg.norm(center_info-origin)
                #print(origin.shape,direction.shape)
                #self.transformation_obj.worldmodel_data=mbw_dict_flip
                
                targetROI,targetpoints=self.transformation_obj.Get_All_World_Intersection_3D(origin, direction)
                
                
                if len(targetpoints)==0:
                    resultant_ROI=str("nan")
                elif len(targetpoints)==1:
                    resultant_ROI=targetROI[0]
                else:
                    comp=[]
                    for j in targetpoints:
                        comp.append(np.linalg.norm(j-origin))

                    if '7_Mirror_Driver' in targetROI or '8_Mirror_Passenger' in targetROI:
                        resultant_ROI=targetROI[comp.index(max(comp))]
                    elif '1_Display_Driver' in targetROI:
                        resultant_ROI='1_Display_Driver'
                    elif '6_Display_Headunit' in targetROI:
                        resultant_ROI='6_Display_Headunit'
                    elif '9_Mirror_Rear' in targetROI:
                        resultant_ROI='9_Mirror_Rear'
                    else:
                        resultant_ROI=targetROI[comp.index(min(comp))]
                color_info = each_point['color']
                parent_roi_info = resultant_ROI
                #print(center_info)
                #center_info_ch = self.transformation_obj.MPICCameraOpenCV_Point3D_to_SmartEye(np.array(center_info).reshape(3,1)).reshape(-1)
                center_info_str=[str(each_point['center'][0]),str(each_point['center'][1]),str(each_point['center'][2])]
                each_poi_data = {"name": pt_name_info,
                            "color": color_info,
                            "center": list(center_info_str),
                            "Parent_ROI": parent_roi_info}
    
                mbw_dict_flip['POI'].append(each_poi_data)
    
        return mbw_dict_flip
    
    def Create_MBW_from_CADexcel(self,excel_path,car_id,coordinateSystem_flag='VCS'):
        """
        :Initialization required: 
                    If MBW required in Chessboard CS: R_Chessboard_to_MPICCameraOpenCV, T_Chessboard_to_MPICCameraOpenCV
                    If MBW required in MPIC CS: R_VCS_to_MPICCameraCAD, T_VCS_to_MPICCameraCAD
                    If MBW required in VCS CS: None
                    Hand drive (HD): LHD or RHD
        
        Parameters
        ----------
        excel_path : Path of the excel sheet that has CAD coordinates for ROIs
        coordinateSystem_flag: flag to specify in which CS the MBW needs to be created i.e. 'VCS' or 'MPIC' or 'CH'

        Returns
        -------
        MBW : MBW file in the desired CS

        """
        
        if not (coordinateSystem_flag!='VCS' or coordinateSystem_flag!='MPIC' or coordinateSystem_flag!='CH'):
            print('Coordinate system flag is not valid. Please check function description')
            return
        
        if not os.path.isfile(excel_path):
            print('File path is incorrect. Please enter correct path and try again')
            return
        else:
            try:
                df = pd.read_excel(excel_path)
            except:
                print('File is not an excel file. Please load the correct file')
                return
            headers = df.iloc[1]
            df  = pd.DataFrame(df.values[2:], columns=headers)
            df = df.fillna('')
            df['raw values Protics \n[RHD] '] = df['raw values Protics \n[RHD] '].astype(str)
            df['raw values Protics \n[LHD]'] = df['raw values Protics \n[LHD]'].astype(str)
            screen_details = self.__updateROIDictionary(self.__createROIDictionary(df),coordinateSystem_flag)
            return self.__create_mbw_format(screen_details,car_id, coordinateSystem_flag)

    def Transform_MBW_MPIC_to_VCS(self, mpic_mbw_dict):
        """
        :Initialization required: R_Chessboard_to_MPICCameraOpenCV, T_Chessboard_to_MPICCameraOpenCV

        Parameters
        ----------
        mpic_mbw_dict : MBW file in MPIC CS

        Returns
        -------
        mbw_dict_vcs : MBW file in Vehicle CS

        """
        if 'car_type' in mpic_mbw_dict.keys():
            car_type = mpic_mbw_dict['car_type'].upper()
        else:
            print('car_type is not present in keys in the MBW')
            return
        if 'ROI' in mpic_mbw_dict.keys():
            screen_detected = mpic_mbw_dict['ROI']
        else:
            screen_detected = []
        version = "v1.0.3"
        mbw_dict_vcs = dict()
        mbw_dict_vcs['car_type'] = car_type
        if 'car_id' in mpic_mbw_dict.keys():
            mbw_dict_vcs['car_id'] = mpic_mbw_dict['car_id']
        mbw_dict_vcs['coordinate'] = "VCS"
        mbw_dict_vcs['version'] = version
        mbw_dict_vcs['ROI'] = []
        mbw_dict_vcs['POI'] = []

        for each_screen in screen_detected:

            name_info = each_screen['name']
            upperLeft_info = np.array(each_screen['upperLeft']).reshape(3, 1)
            xAxis_info = np.array(each_screen['xAxis']).reshape(3, 1)
            yAxis_info = np.array(each_screen['yAxis']).reshape(3, 1)
            size_info = each_screen['size']
            resolution_info = each_screen['resolution']

            pt_A = np.array(upperLeft_info)
            pt_A_vcs = self.transformation_obj.MPICCameraOpenCV_to_VCS_Point3D(pt_A.reshape(3, 1)).reshape(-1)

            if np.any(np.array(xAxis_info)):
                pt_B = pt_A + float(size_info[0]) * np.array(xAxis_info) / np.linalg.norm(np.array(xAxis_info))
                pt_B_vcs = self.transformation_obj.MPICCameraOpenCV_to_VCS_Point3D(pt_B.reshape(3, 1)).reshape(-1)
                xAxis_info_vcs = float(size_info[0]) * np.array(pt_B_vcs - pt_A_vcs) / np.linalg.norm(np.array(pt_B_vcs - pt_A_vcs))
            else:
                xAxis_info_vcs = np.array([0.0, 0.0, 0.0])

            if np.any(np.array(yAxis_info)):
                pt_C = pt_A - float(size_info[1]) * np.array(yAxis_info) / np.linalg.norm(np.array(yAxis_info))
                pt_C_vcs = self.transformation_obj.MPICCameraOpenCV_to_VCS_Point3D(pt_C.reshape(3, 1)).reshape(-1)
                yAxis_info_vcs = float(size_info[1]) * np.array(pt_A_vcs - pt_C_vcs) / np.linalg.norm(np.array(pt_A_vcs - pt_C_vcs))
            else:
                yAxis_info_vcs = np.array([0.0, 0.0, 0.0])


            each_roi_details = {
                "name": name_info,
                "upperLeft": list(pt_A_vcs),
                "xAxis": list(xAxis_info_vcs),
                "yAxis": list(yAxis_info_vcs),
                "size": size_info,
                "resolution": resolution_info
            }

            mbw_dict_vcs['ROI'].append(each_roi_details)

        if 'POI' in mpic_mbw_dict.keys() and len(mpic_mbw_dict['POI']) > 0:

            points_detected = mpic_mbw_dict['POI']

            for each_point in points_detected:
                # each_point = points_detected[0]
                pt_name_info = each_point['name']
                center_info = [float(each_point['center'][0]), float(each_point['center'][1]),
                               float(each_point['center'][2])]
                color_info = each_point['color']
                parent_roi_info = each_point['Parent_ROI']
                # print(center_info)
                # self.
                center_info_vcs = self.transformation_obj.MPICCameraOpenCV_to_VCS_Point3D(
                    np.array(center_info).reshape(3, 1)).reshape(-1)
                center_info_vcs_str = [str(center_info_vcs[0]), str(center_info_vcs[1]), str(center_info_vcs[2])]
                each_poi_data = {"name": pt_name_info,
                                 "color": color_info,
                                 "center": list(center_info_vcs_str),
                                 "Parent_ROI": parent_roi_info}

                mbw_dict_vcs['POI'].append(each_poi_data)

        return mbw_dict_vcs

    def Transform_MBW_Chessboard_to_VCS(self, ch_mbw_dict):
        """
        :Initialization required: R_Chessboard_to_MPICCameraOpenCV, T_Chessboard_to_MPICCameraOpenCV

        Parameters
        ----------
        mpic_mbw_dict : MBW file in Chessboard CS

        Returns
        -------
        mbw_dict_vcs : MBW file in Vehicle CS

        """
        if 'car_type' in ch_mbw_dict.keys():
            car_type = ch_mbw_dict['car_type'].upper()
        else:
            print('car_type is not present in keys in the MBW')
            return
        if 'ROI' in ch_mbw_dict.keys():
            screen_detected = ch_mbw_dict['ROI']
        else:
            screen_detected = []
        version = "v1.0.3"
        mbw_dict_vcs = dict()
        mbw_dict_vcs['car_type'] = car_type
        if 'car_id' in ch_mbw_dict.keys():
            mbw_dict_vcs['car_id'] = ch_mbw_dict['car_id']
        mbw_dict_vcs['coordinate'] = "VCS"
        mbw_dict_vcs['version'] = version
        mbw_dict_vcs['ROI'] = []
        mbw_dict_vcs['POI'] = []

        for each_screen in screen_detected:

            name_info = each_screen['name']
            upperLeft_info = np.array(each_screen['upperLeft']).reshape(3, 1)
            xAxis_info = np.array(each_screen['xAxis']).reshape(3, 1)
            yAxis_info = np.array(each_screen['yAxis']).reshape(3, 1)
            size_info = each_screen['size']
            resolution_info = each_screen['resolution']

            pt_A = np.array(upperLeft_info)
            pt_A_vcs = self.transformation_obj.Chessboard_to_VCS_Point3D(pt_A.reshape(3, 1)).reshape(-1)

            if np.any(np.array(xAxis_info)):
                pt_B = pt_A + float(size_info[0]) * np.array(xAxis_info) / np.linalg.norm(np.array(xAxis_info))
                pt_B_vcs = self.transformation_obj.Chessboard_to_VCS_Point3D(pt_B.reshape(3, 1)).reshape(-1)
                xAxis_info_vcs = float(size_info[0]) * np.array(pt_B_vcs - pt_A_vcs) / np.linalg.norm(np.array(pt_B_vcs - pt_A_vcs))
            else:
                xAxis_info_vcs = np.array([0.0, 0.0, 0.0])

            if np.any(np.array(yAxis_info)):
                pt_C = pt_A - float(size_info[1]) * np.array(yAxis_info) / np.linalg.norm(np.array(yAxis_info))
                pt_C_vcs = self.transformation_obj.Chessboard_to_VCS_Point3D(pt_C.reshape(3, 1)).reshape(-1)
                yAxis_info_vcs = float(size_info[1]) * np.array(pt_A_vcs - pt_C_vcs) / np.linalg.norm(np.array(pt_A_vcs - pt_C_vcs))
            else:
                yAxis_info_vcs = np.array([0.0, 0.0, 0.0])


            each_roi_details = {
                "name": name_info,
                "upperLeft": list(pt_A_vcs),
                "xAxis": list(xAxis_info_vcs),
                "yAxis": list(yAxis_info_vcs),
                "size": size_info,
                "resolution": resolution_info
            }

            mbw_dict_vcs['ROI'].append(each_roi_details)

        if 'POI' in ch_mbw_dict.keys() and len(ch_mbw_dict['POI']) > 0:

            points_detected = ch_mbw_dict['POI']

            for each_point in points_detected:
                # each_point = points_detected[0]
                pt_name_info = each_point['name']
                center_info = [float(each_point['center'][0]), float(each_point['center'][1]),
                               float(each_point['center'][2])]
                color_info = each_point['color']
                parent_roi_info = each_point['Parent_ROI']
                # print(center_info)
                # self.
                center_info_vcs = self.transformation_obj.Chessboard_to_VCS_Point3D(
                    np.array(center_info).reshape(3, 1)).reshape(-1)
                center_info_vcs_str = [str(center_info_vcs[0]), str(center_info_vcs[1]), str(center_info_vcs[2])]
                each_poi_data = {"name": pt_name_info,
                                 "color": color_info,
                                 "center": list(center_info_vcs_str),
                                 "Parent_ROI": parent_roi_info}

                mbw_dict_vcs['POI'].append(each_poi_data)

        return mbw_dict_vcs
    def __createROIDictionary(self,df):
        set_ROI_Name = None
    
        screen_details = dict()
    
        for ind in df.index:
            df['ROI Name'][ind] = df['ROI Name'][ind].replace('\n',' ')
            if df['raw values Protics \n[LHD]'][ind] == '':
                df['raw values Protics \n[LHD]'][ind] = '0'
            if df['raw values Protics \n[RHD] '][ind] == '':
                df['raw values Protics \n[RHD] '][ind] = '0'
    
            if set_ROI_Name == None and df['ROI Name'][ind] == '':
                continue
            elif df['ROI Name'][ind] != '':
                set_ROI_Name = df['ROI Name'][ind]
                screen_name = (df['Segment'][ind].replace('gaze ROI params ', '') + '_' + set_ROI_Name + ' ').strip()
                screen_name = screen_name.strip().replace(" ","_")
                screen_details[screen_name] = dict()
            else:
                screen_name = (df['Segment'][ind].replace('gaze ROI params ','')+'_'+set_ROI_Name + ' ').strip()
                screen_name = screen_name.strip().replace(" ","_")
                if 'x A' in df['Fragment'][ind]:
                    screen_details[screen_name]['x_A_LHD'] = float(df['raw values Protics \n[LHD]'][ind].replace(',','.').replace('\'','.'))/1000
                    screen_details[screen_name]['x_A_RHD'] = float(df['raw values Protics \n[RHD] '][ind].replace(',','.').replace('\'','.'))/1000
                elif 'y A' in df['Fragment'][ind]:
                    screen_details[screen_name]['y_A_LHD'] = float(df['raw values Protics \n[LHD]'][ind].replace(',','.').replace('\'','.'))/1000
                    screen_details[screen_name]['y_A_RHD'] = float(df['raw values Protics \n[RHD] '][ind].replace(',','.').replace('\'','.'))/1000
                elif 'z A' in df['Fragment'][ind]:
                    screen_details[screen_name]['z_A_LHD'] = float(df['raw values Protics \n[LHD]'][ind].replace(',','.').replace('\'','.'))/1000
                    screen_details[screen_name]['z_A_RHD'] = float(df['raw values Protics \n[RHD] '][ind].replace(',','.').replace('\'','.'))/1000
                elif 'x B' in df['Fragment'][ind]:
                    screen_details[screen_name]['x_B_LHD'] = float(df['raw values Protics \n[LHD]'][ind].replace(',','.').replace('\'','.'))/1000
                    screen_details[screen_name]['x_B_RHD'] = float(df['raw values Protics \n[RHD] '][ind].replace(',','.').replace('\'','.'))/1000
                elif 'y B' in df['Fragment'][ind]:
                    screen_details[screen_name]['y_B_LHD'] = float(df['raw values Protics \n[LHD]'][ind].replace(',','.').replace('\'','.'))/1000
                    screen_details[screen_name]['y_B_RHD'] = float(df['raw values Protics \n[RHD] '][ind].replace(',','.').replace('\'','.'))/1000
                elif 'z B' in df['Fragment'][ind]:
                    screen_details[screen_name]['z_B_LHD'] = float(df['raw values Protics \n[LHD]'][ind].replace(',','.').replace('\'','.'))/1000
                    screen_details[screen_name]['z_B_RHD'] = float(df['raw values Protics \n[RHD] '][ind].replace(',','.').replace('\'','.'))/1000
                elif 'x C' in df['Fragment'][ind]:
                    screen_details[screen_name]['x_C_LHD'] = float(df['raw values Protics \n[LHD]'][ind].replace(',','.').replace('\'','.'))/1000
                    screen_details[screen_name]['x_C_RHD'] = float(df['raw values Protics \n[RHD] '][ind].replace(',','.').replace('\'','.'))/1000
                elif 'y C' in df['Fragment'][ind]:
                    screen_details[screen_name]['y_C_LHD'] = float(df['raw values Protics \n[LHD]'][ind].replace(',','.').replace('\'','.'))/1000
                    screen_details[screen_name]['y_C_RHD'] = float(df['raw values Protics \n[RHD] '][ind].replace(',','.').replace('\'','.'))/1000
                elif 'z C' in df['Fragment'][ind]:
                    screen_details[screen_name]['z_C_LHD'] = float(df['raw values Protics \n[LHD]'][ind].replace(',','.').replace('\'','.'))/1000
                    screen_details[screen_name]['z_C_RHD'] = float(df['raw values Protics \n[RHD] '][ind].replace(',','.').replace('\'','.'))/1000
                
        return screen_details
    
    def __Transform_Point(self,point_data,CS_flag):
        if CS_flag=='VCS':
            transformed_cur_pt=np.array(point_data)
            return transformed_cur_pt.reshape(-1)
        elif CS_flag=='MPIC':
            transformed_cur_pt=np.matmul(self.transformation_obj.R_MPICCameraOpenCV_to_VCS.T,np.array(point_data).reshape(3,1)-self.T_VCS_to_MPICCameraCAD)
            return transformed_cur_pt.reshape(-1)
        elif CS_flag=='CH':
            transformed_cur_pt_mpic=np.matmul(self.transformation_obj.R_MPICCameraOpenCV_to_VCS.T,np.array(point_data).reshape(3,1)-self.T_VCS_to_MPICCameraCAD)
            transformed_cur_pt_cb=self.transformation_obj.MPICCameraOpenCV_Point3D_to_SmartEye(transformed_cur_pt_mpic)
            return transformed_cur_pt_cb.reshape(-1)
        
    def __updateROIDictionary(self,screen_details,CS_flag):

        for each_screen in screen_details.keys():
            # print(each_screen)
            screen_details[each_screen]['x_A_LHD_VCS'], \
            screen_details[each_screen]['y_A_LHD_VCS'], \
            screen_details[each_screen]['z_A_LHD_VCS'] = screen_details[each_screen]['x_A_LHD'], \
                                                         screen_details[each_screen]['y_A_LHD'], \
                                                         screen_details[each_screen]['z_A_LHD']

            #print("VCS:",screen_details[each_screen]['x_A_LHD_VCS'],screen_details[each_screen]['y_A_LHD_VCS'],screen_details[each_screen]['z_A_LHD_VCS'])

            screen_details[each_screen]['x_B_LHD_VCS'], \
            screen_details[each_screen]['y_B_LHD_VCS'], \
            screen_details[each_screen]['z_B_LHD_VCS'] = screen_details[each_screen]['x_B_LHD'], \
                                                         screen_details[each_screen]['y_B_LHD'], \
                                                         screen_details[each_screen]['z_B_LHD']

            screen_details[each_screen]['x_C_LHD_VCS'], \
            screen_details[each_screen]['y_C_LHD_VCS'], \
            screen_details[each_screen]['z_C_LHD_VCS'] = screen_details[each_screen]['x_C_LHD'], \
                                                         screen_details[each_screen]['y_C_LHD'], \
                                                         screen_details[each_screen]['z_C_LHD']

            screen_details[each_screen]['x_A_LHD'], \
            screen_details[each_screen]['y_A_LHD'], \
            screen_details[each_screen]['z_A_LHD'] = self.__Transform_Point([screen_details[each_screen]['x_A_LHD'],
                                                                          screen_details[each_screen]['y_A_LHD'],
                                                                          screen_details[each_screen]['z_A_LHD']],CS_flag).tolist()

            #print("Chessboard:", screen_details[each_screen]['x_A_LHD'], screen_details[each_screen]['y_A_LHD'],screen_details[each_screen]['z_A_LHD'])

            screen_details[each_screen]['x_B_LHD'], \
            screen_details[each_screen]['y_B_LHD'], \
            screen_details[each_screen]['z_B_LHD'] = self.__Transform_Point([screen_details[each_screen]['x_B_LHD'],
                                                                      screen_details[each_screen]['y_B_LHD'],
                                                                      screen_details[each_screen]['z_B_LHD']],CS_flag).tolist()

            screen_details[each_screen]['x_C_LHD'], \
            screen_details[each_screen]['y_C_LHD'], \
            screen_details[each_screen]['z_C_LHD'] = self.__Transform_Point([screen_details[each_screen]['x_C_LHD'],
                                                                      screen_details[each_screen]['y_C_LHD'],
                                                                      screen_details[each_screen]['z_C_LHD']],CS_flag).tolist()


            screen_details[each_screen]['X-Axis_x_LHD'] = screen_details[each_screen]['x_B_LHD'] - screen_details[each_screen]['x_A_LHD']
            screen_details[each_screen]['X-Axis_y_LHD'] = screen_details[each_screen]['y_B_LHD'] - screen_details[each_screen]['y_A_LHD']
            screen_details[each_screen]['X-Axis_z_LHD'] = screen_details[each_screen]['z_B_LHD'] - screen_details[each_screen]['z_A_LHD']

            screen_details[each_screen]['Y-Axis_x_LHD'] = screen_details[each_screen]['x_A_LHD'] - screen_details[each_screen]['x_C_LHD']
            screen_details[each_screen]['Y-Axis_y_LHD'] = screen_details[each_screen]['y_A_LHD'] - screen_details[each_screen]['y_C_LHD']
            screen_details[each_screen]['Y-Axis_z_LHD'] = screen_details[each_screen]['z_A_LHD'] - screen_details[each_screen]['z_C_LHD']

            screen_details[each_screen]['Length_x_LHD'] = np.linalg.norm(
                                                                    np.array([screen_details[each_screen]['x_A_LHD'],
                                                                             screen_details[each_screen]['y_A_LHD'],
                                                                             screen_details[each_screen]['z_A_LHD']]) -
                                                                    np.array([screen_details[each_screen]['x_B_LHD'],
                                                                             screen_details[each_screen]['y_B_LHD'],
                                                                             screen_details[each_screen]['z_B_LHD']]))
            screen_details[each_screen]['Length_y_LHD'] = np.linalg.norm(
                                                                    np.array([screen_details[each_screen]['x_A_LHD'],
                                                                             screen_details[each_screen]['y_A_LHD'],
                                                                             screen_details[each_screen]['z_A_LHD']]) -
                                                                    np.array([screen_details[each_screen]['x_C_LHD'],
                                                                             screen_details[each_screen]['y_C_LHD'],
                                                                             screen_details[each_screen]['z_C_LHD']]))
            #name = each_screen.strip().replace(" ", "_")
            #each_screen_text_LHD = f"\nScreen : {{ \nname = \"{name}\" \nupperLeft = {screen_details[each_screen]['x_A_LHD']},{screen_details[each_screen]['y_A_LHD']},{screen_details[each_screen]['z_A_LHD']} \nxAxis = {screen_details[each_screen]['X-Axis_x_LHD']},{screen_details[each_screen]['X-Axis_y_LHD']},{screen_details[each_screen]['X-Axis_z_LHD']} \nyAxis = {screen_details[each_screen]['Y-Axis_x_LHD']},{screen_details[each_screen]['Y-Axis_y_LHD']},{screen_details[each_screen]['Y-Axis_z_LHD']} \nsize = {screen_details[each_screen]['Length_x_LHD']},{screen_details[each_screen]['Length_y_LHD']} \nresolution = 1,1 \n}} \n"

            screen_details[each_screen]['x_A_RHD_VCS'], \
            screen_details[each_screen]['y_A_RHD_VCS'], \
            screen_details[each_screen]['z_A_RHD_VCS'] = screen_details[each_screen]['x_A_RHD'], \
                                                         screen_details[each_screen]['y_A_RHD'], \
                                                         screen_details[each_screen]['z_A_RHD']

            # print("VCS:", screen_details[each_screen]['x_A_RHD_VCS'], screen_details[each_screen]['y_A_RHD_VCS'],
            #       screen_details[each_screen]['z_A_RHD_VCS'])

            screen_details[each_screen]['x_B_RHD_VCS'], \
            screen_details[each_screen]['y_B_RHD_VCS'], \
            screen_details[each_screen]['z_B_RHD_VCS'] = screen_details[each_screen]['x_B_RHD'], \
                                                         screen_details[each_screen]['y_B_RHD'], \
                                                         screen_details[each_screen]['z_B_RHD']

            screen_details[each_screen]['x_C_RHD_VCS'], \
            screen_details[each_screen]['y_C_RHD_VCS'], \
            screen_details[each_screen]['z_C_RHD_VCS'] = screen_details[each_screen]['x_C_RHD'], \
                                                         screen_details[each_screen]['y_C_RHD'], \
                                                         screen_details[each_screen]['z_C_RHD']

            screen_details[each_screen]['x_A_RHD'], \
            screen_details[each_screen]['y_A_RHD'], \
            screen_details[each_screen]['z_A_RHD'] = self.__Transform_Point([screen_details[each_screen]['x_A_RHD'],
                                                                      screen_details[each_screen]['y_A_RHD'],
                                                                      screen_details[each_screen]['z_A_RHD']], CS_flag).tolist()


            screen_details[each_screen]['x_B_RHD'], \
            screen_details[each_screen]['y_B_RHD'], \
            screen_details[each_screen]['z_B_RHD'] = self.__Transform_Point([screen_details[each_screen]['x_B_RHD'],
                                                                      screen_details[each_screen]['y_B_RHD'],
                                                                      screen_details[each_screen]['z_B_RHD']], CS_flag).tolist()

            screen_details[each_screen]['x_C_RHD'], \
            screen_details[each_screen]['y_C_RHD'], \
            screen_details[each_screen]['z_C_RHD'] = self.__Transform_Point([screen_details[each_screen]['x_C_RHD'],
                                                                      screen_details[each_screen]['y_C_RHD'],
                                                                      screen_details[each_screen]['z_C_RHD']], CS_flag).tolist()
            # print("MPIC:", screen_details[each_screen]['x_A_RHD'], screen_details[each_screen]['y_A_RHD'],
            #       screen_details[each_screen]['z_A_RHD'])



            screen_details[each_screen]['X-Axis_x_RHD'] = screen_details[each_screen]['x_B_RHD'] - screen_details[each_screen]['x_A_RHD']
            screen_details[each_screen]['X-Axis_y_RHD'] = screen_details[each_screen]['y_B_RHD'] - screen_details[each_screen]['y_A_RHD']
            screen_details[each_screen]['X-Axis_z_RHD'] = screen_details[each_screen]['z_B_RHD'] - screen_details[each_screen]['z_A_RHD']

            screen_details[each_screen]['Y-Axis_x_RHD'] = screen_details[each_screen]['x_A_RHD'] - screen_details[each_screen]['x_C_RHD']
            screen_details[each_screen]['Y-Axis_y_RHD'] = screen_details[each_screen]['y_A_RHD'] - screen_details[each_screen]['y_C_RHD']
            screen_details[each_screen]['Y-Axis_z_RHD'] = screen_details[each_screen]['z_A_RHD'] - screen_details[each_screen]['z_C_RHD']

            screen_details[each_screen]['Length_x_RHD'] = np.linalg.norm(
                                                                np.array([screen_details[each_screen]['x_A_RHD'],
                                                                          screen_details[each_screen]['y_A_RHD'],
                                                                          screen_details[each_screen]['z_A_RHD']]) -
                                                                np.array([screen_details[each_screen]['x_B_RHD'],
                                                                          screen_details[each_screen]['y_B_RHD'],
                                                                          screen_details[each_screen]['z_B_RHD']]))
            screen_details[each_screen]['Length_y_RHD'] = np.linalg.norm(
                                                                np.array([screen_details[each_screen]['x_A_RHD'],
                                                                          screen_details[each_screen]['y_A_RHD'],
                                                                          screen_details[each_screen]['z_A_RHD']]) -
                                                                np.array([screen_details[each_screen]['x_C_RHD'],
                                                                          screen_details[each_screen]['y_C_RHD'],
                                                                          screen_details[each_screen]['z_C_RHD']]))
            #name = each_screen.strip().replace(" ","_")
            #each_screen_text_RHD = f"\nScreen : {{ \nname = \"{name}\" \nupperLeft = {screen_details[each_screen]['x_A_RHD']},{screen_details[each_screen]['y_A_RHD']},{screen_details[each_screen]['z_A_RHD']} \nxAxis = {screen_details[each_screen]['X-Axis_x_RHD']},{screen_details[each_screen]['X-Axis_y_RHD']},{screen_details[each_screen]['X-Axis_z_RHD']} \nyAxis = {screen_details[each_screen]['Y-Axis_x_RHD']},{screen_details[each_screen]['Y-Axis_y_RHD']},{screen_details[each_screen]['Y-Axis_z_RHD']} \nsize = {screen_details[each_screen]['Length_x_RHD']},{screen_details[each_screen]['Length_y_RHD']}\nresolution = 1,1 \n}} \n"
            if "not in use" in each_screen.lower():
                continue

        return screen_details
    
    def __create_mbw_format(self,updated_screen_details,car_id,CS_flag):
        version = "v1.0.3"
        mbw_dict = dict()
        mbw_dict['car_type'] = self.HD
        mbw_dict['car_id']=car_id
        mbw_dict['coordinate'] = CS_flag
        mbw_dict['version'] = version
        mbw_dict['ROI'] = []
        mbw_dict['POI'] = []
        roi_list_LHD = []
        roi_list_RHD = []
        for each_roi in updated_screen_details.keys():
            each_roi_details_LHD = {
                "name" : each_roi,
                "upperLeft" : [float(updated_screen_details[each_roi]['x_A_LHD']),
                               float(updated_screen_details[each_roi]['y_A_LHD']),
                               float(updated_screen_details[each_roi]['z_A_LHD'])] ,
                "xAxis" : [ float(updated_screen_details[each_roi]['X-Axis_x_LHD']),
                            float(updated_screen_details[each_roi]['X-Axis_y_LHD']),
                            float(updated_screen_details[each_roi]['X-Axis_z_LHD'])],
                "yAxis": [float(updated_screen_details[each_roi]['Y-Axis_x_LHD']),
                          float(updated_screen_details[each_roi]['Y-Axis_y_LHD']),
                          float(updated_screen_details[each_roi]['Y-Axis_z_LHD'])],
                "size": [float(updated_screen_details[each_roi]['Length_x_LHD']),
                          float(updated_screen_details[each_roi]['Length_y_LHD'])],
                "resolution" : [1,1]
                }
            each_roi_details_RHD = {
                "name": each_roi,
                "upperLeft": [float(updated_screen_details[each_roi]['x_A_RHD']),
                              float(updated_screen_details[each_roi]['y_A_RHD']),
                              float(updated_screen_details[each_roi]['z_A_RHD'])],
                "xAxis": [float(updated_screen_details[each_roi]['X-Axis_x_RHD']),
                          float(updated_screen_details[each_roi]['X-Axis_y_RHD']),
                          float(updated_screen_details[each_roi]['X-Axis_z_RHD'])],
                "yAxis": [float(updated_screen_details[each_roi]['Y-Axis_x_RHD']),
                          float(updated_screen_details[each_roi]['Y-Axis_y_RHD']),
                          float(updated_screen_details[each_roi]['Y-Axis_z_RHD'])],
                "size": [float(updated_screen_details[each_roi]['Length_x_RHD']),
                         float(updated_screen_details[each_roi]['Length_y_RHD'])],
                "resolution": [1, 1]
            }

            roi_list_LHD.append(each_roi_details_LHD)
            roi_list_RHD.append(each_roi_details_RHD)

        

        
        
        if self.HD=='LHD':
            mbw_dict['ROI'] = roi_list_LHD
            mbw_dict['POI'] = [{
               "name": "POI_Dummy1",
               "color": "red",
               "center": [0, 0, 0],
               "Parent_ROI": "4_Windshield_Driver"
           }, {
               "name": "POI_Dummy2",
               "color": "purple",
               "center": [0, 0, 0],
               "Parent_ROI": "5_Windshield_Passenger"
           }]

            # with open('ParserOutput/World_Model_LHD.mbw', 'w') as outfile:
            #     outfile.write(json.dumps(mbw_text_lhd, indent=4))
            return mbw_dict
        if self.HD=='RHD':
            mbw_dict['ROI'] = roi_list_RHD
            mbw_dict['POI'] = [{
               "name": "POI_Dummy1",
               "color": "red",
               "center": [0, 0, 0],
               "Parent_ROI": "4_Windshield_Driver"
           }, {
               "name": "POI_Dummy2",
               "color": "purple",
               "center": [0, 0, 0],
               "Parent_ROI": "5_Windshield_Passenger"
           }]
            # with open('ParserOutput/World_Model_RHD.mbw', 'w') as outfile:
            #     outfile.write(json.dumps(mbw_text_rhd, indent=4))
            return mbw_dict
    
    
    

        

    
    

