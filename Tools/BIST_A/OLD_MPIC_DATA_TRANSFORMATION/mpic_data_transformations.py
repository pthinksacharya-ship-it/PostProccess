"""
Module : Data Transformation Module
version : 4.3.1(Internal)
Description : Data Transformation module does the following

                    a. SmartEye_to_MPICCameraOpenCV_Point3D: Transform any 3D point from SmartEye to MPIC Camera Co-ordinate
                    b. MPICCameraOpenCV_Point3D_to_SmartEye: Transform any 3D point from MPIC Camera Co-ordinate system to Smarteye/Chessboard
                    c. SmartEye_to_MPICCameraOpenCV_HeadOrientation: Transform Head Orientation (Yaw, Pitch, Roll) from SmartEye to MPIC Camera Co-ordinate
                    d. SmartEye_to_MPICCameraOpenCV_EyeGaze: Transform Eye Gaze (Yaw, Pitch) from SmartEye to MPIC Camera Co-ordinate
                    e. SmartEye_TrueEyeGaze_EulerAngles: Transform true gaze vector to Yaw,Pitch in SmartEye
                    f. MPICCameraOpenCV_to_VCS_Point3D: Transform any 3D point from MPIC Camera Co-ordinate to VCS
                    g. MPICCameraOpenCV_to_VCS_HeadOrientation: Transform Head Orientation (Yaw, Pitch, Roll) from MPIC Camera Co-ordinate to VCS
                    h. MPICCameraOpenCV_to_VCS_EyeGaze: Transform Eye Gaze (Yaw, Pitch) from MPIC Camera Co-ordinate to VCS
                    i. VCS_to_SmartEye_Point3D: Transform any 3D point from VCS to SmartEye/Chessboard
                    j. Project_HeadOrientation_into_MPICImagePlane: Project Head co-ordinate frame from MPIC Camera co-ordinate system to image plane 
                    k. Project_EyeGaze_into_MPICImagePlane: Project Eye gaze vectors from MPIC Camera co-ordinate system into image plane 
                    l. Project_Point3D_into_MPICImagePlane: Project 3D facial landmarks from MPIC Camera co-ordinate system to image plane
                    m. generate_MPICCameraDepth: Depth data transformation from MS Kinect camera to MPIC camera (pixel correspondence support)
                    n. MPIC_HeadOrientation_in_Chessboard: HO transformed to MPIC definition
                    o. MPIC_HO_in_Chessboard_to_MPICCameraOpenCV: MPIC HO transformed to MPIC Coordinate system
                    p. Iris_points: Iris 2D points in MPIC image plane
                    q. Get_Single_Intersection_HO_3D: Get Single 3D intersection point of HO-Z vector with ROI and ROI namead 
                    r. Get_Closest_Intersection_HO_3D: Get closest 3D intersection point of HO-Z vector with ROI and ROI name
                    s. Get_Closest_Intersection_HO_2D: Get closest 2D intersection point of HO-Z vector with ROI
                    t. Get_All_World_Intersection_HO_3D: Get all 3D intersection point of HO-Z vector with ROI and ROI name
                    u. Get_All_World_Intersection_HO_2D: Get all 2D intersection point of HO-Z vector with ROI
                    v. OptiTrack_to_SmartEye_HeadOrientation: Transform Head Orientation (Yaw, Pitch, Roll) from OptiTrack (OptiTrack HeadFrame) to SmartEye Co-ordinate (SmartEye HeadFrame)
                    w. OptiTrack_to_Chessboard_Point3D: Transform any 3D point from OptiTrack to SmartEye Co-ordinate
                    x. OptiTrack_Point3D_annotation_tracking: Tracking any 3D point annotation done using probe in OptiTrack Coordinate System
                    y. Get_Single_Intersection_3D_MPIC: Get Single 3D intersection point of Gaze vector with ROI and intersected ROI name in MPIC coordinate system
                    z. Get_Single_Intersection_3D_VCS: Get Single 3D intersection point of Gaze vector with ROI and intersected ROI name in VCS
                    a1. Get_Single_Intersection_3D: Get Single 3D intersection point of Gaze vector with ROI and intersected ROI name in chessboard coordinate system
                    b1. Get_All_World_Intersection_EG_3D: Get All world intersection points of Gaze Vector with ROI and intersected ROI names
                    c1. OptiTrack_Point3D_annotation_tracking_MultipleFrames: 3D point transformation from OptiTrack to Smarteye coordinate for multiple frames
                    d1. OptiTrack_to_SmartEye_HeadOrientation_MultipleFrames: Transform y,p,r from OptiTrack to Smarteye coordinate for multiple frames
                    e1. SDC_HeadFrame_EulerAngles_Chessboard: OptiTrack fiducials to SDC y,p,r in Chessboard co-ordinate system
                    f1. MPICHeadFrame_EulerAngles_inChessboard: OptiTrack fiducials to MPIC HF y,p,r in Chessboard co-ordinate system
                    g1. Head_Bounding_Box: Gives output as HeadBB
                    h1. OT_MarkerBoundingBox_MPICImagePlane: Bounding box for markers in MPIC image
Author : Sharma, Manthan (623) <manthan.sharma@mercedes-benz.com>
Reviewer : Kota, Yamini Suguna (623) <yamini_suguna.kota@mercedes-benz.com>
Owner : Data Team - Ground Truth Systems
Release Date : <05/05/2023>
"""


import numpy as np
import cv2
from scipy.interpolate import interp1d
from scipy.spatial.transform import Rotation
from modules.logger import *


class Transformations:
    def __init__(self, logger) :
        self.logger = logger
        # Is WCS offset present in SmartEye data ?
        self.wcs_offset = False
        self.HD = 'RHD'
        # Rotation Matrix from Chessboard to MPIC Camera OpenCV - Default (Camera Yaw = 0, Pitch = 180, Roll = 0)
        self.R_Chessboard_to_MPICCameraOpenCV = self.Chessboard_EulerAngles_to_RotationMatrix(0, 180, 0)
        #self.R_Chessboard_to_MPICCameraOpenCV = np.array([[1,0,0],[0,-1,0],[0,0,-1]])

        # Translation Vector from Chessboard to MPIC Camera OpenCV - Default (No translation)
        self.T_Chessboard_to_MPICCameraOpenCV = np.array([0, 0, 0]).reshape(3,1)

        # Rotation Matrix from VCS to MPIC Camera CAD - Default (Camera Yaw = 0, Pitch = 0, Roll = 0)
        self.R_VCS_to_MPICCameraCAD = self.VCS_EulerAngles_to_RotationMatrix(0, 0, 0)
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
        print('WARNING :: Please initialize with initialize() method before using ... \n')
        print('Expected inputs :')
        print(':param wcs_offset: Expected input True/False')
        print(':param R_Chessboard_to_MPICCameraOpenCV: Expected input as numpy array of size (3,3)')
        print(':param T_Chessboard_to_MPICCameraOpenCV: Expected input as numpy array of size (3,1)')
        print(':param R_VCS_to_MPICCameraCAD: Expected input Camera_Yaw, Camera_Pitch, Camera_Roll as numpy array of size (3,1)')
        print(':param T_VCS_to_MPICCameraCAD: Expected input Camera_x, Camera_y, Camera_z as numpy array of size (3,1)')
        print(':param R_MPICCameraOpenCV_to_MPICCameraCAD:')
        print(':param T_MPICCameraOpenCV_to_MPICCameraCAD:')
        print(':param R_Chessboard_to_KinectCameraColor:')
        print(':param T_Chessboard_to_KinectCameraColor:')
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
            print('WCS offset is not set. Will default to {}\n'.format(str(self.wcs_offset)))
        else:
            self.wcs_offset = wcs_offset
            print('WCS offset is set to {}\n'.format(str(self.wcs_offset)))

        # Initializing R_Chessboard_to_MPICCameraOpenCV
        if R_Chessboard_to_MPICCameraOpenCV is None:
            print('R_Chessboard_to_MPICCameraOpenCV is not set. Will default to \n{}\n'.format(str(self.R_Chessboard_to_MPICCameraOpenCV)))
        else:

            self.R_Chessboard_to_MPICCameraOpenCV = R_Chessboard_to_MPICCameraOpenCV
            print('R_Chessboard_to_MPICCameraOpenCV is set to \n{}\n'.format(str(self.R_Chessboard_to_MPICCameraOpenCV)))

        #Initializing T_Chessboard_to_MPICCameraOpenCV
        if T_Chessboard_to_MPICCameraOpenCV is None:
            print('T_Chessboard_to_MPICCameraOpenCV is not set. Will default to {}\n'.format(str(self.T_Chessboard_to_MPICCameraOpenCV)))
        else:
            self.T_Chessboard_to_MPICCameraOpenCV = T_Chessboard_to_MPICCameraOpenCV
            print('T_Chessboard_to_MPICCameraOpenCV is set to {}\n'.format(str(self.T_Chessboard_to_MPICCameraOpenCV)))

        # Initializing R_VCS_to_MPICCameraCAD
        if R_VCS_to_MPICCameraCAD is None:
            print('R_VCS_to_MPICCameraCAD is not set. Will default to \n{}\n'.format(str(self.R_VCS_to_MPICCameraCAD)))
        else:
            self.R_VCS_to_MPICCameraCAD = self.VCS_EulerAngles_to_RotationMatrix(R_VCS_to_MPICCameraCAD[0],
                                                                                   R_VCS_to_MPICCameraCAD[1],
                                                                                   R_VCS_to_MPICCameraCAD[2])
            print('R_VCS_to_MPICCameraCAD is set to \n{}\n'.format(str(self.R_VCS_to_MPICCameraCAD)))

        # Initializing T_VCS_to_MPICCameraCAD
        if T_VCS_to_MPICCameraCAD is None:
            print('T_VCS_to_MPICCameraCAD is not set. Will default to \n{}\n'.format(str(self.T_VCS_to_MPICCameraCAD)))
        else:
            self.T_VCS_to_MPICCameraCAD = T_VCS_to_MPICCameraCAD
            print('T_VCS_to_MPICCameraCAD is set to \n{}\n'.format(str(self.T_VCS_to_MPICCameraCAD)))

        # Initializing R_MPICCameraOpenCV_to_MPICCameraCAD
        if R_MPICCameraOpenCV_to_MPICCameraCAD is None:
            print('R_MPICCameraOpenCV_to_MPICCameraCAD is not set. Will default to \n{}\n'.format(str(self.R_MPICCameraOpenCV_to_MPICCameraCAD)))
        else:
            self.R_MPICCameraOpenCV_to_MPICCameraCAD = R_MPICCameraOpenCV_to_MPICCameraCAD
            print('R_MPICCameraOpenCV_to_MPICCameraCAD is set to \n{}\n'.format(str(self.R_MPICCameraOpenCV_to_MPICCameraCAD)))

        # Initializing T_MPICCameraOpenCV_to_MPICCameraCAD
        if T_MPICCameraOpenCV_to_MPICCameraCAD is None:
            print('T_MPICCameraOpenCV_to_MPICCameraCAD is not set. Will default to {}\n'.format(str(self.T_MPICCameraOpenCV_to_MPICCameraCAD)))
        else:
            self.T_MPICCameraOpenCV_to_MPICCameraCAD= T_MPICCameraOpenCV_to_MPICCameraCAD
            print('T_MPICCameraOpenCV_to_MPICCameraCAD is set to {}\n'.format(str(self.T_MPICCameraOpenCV_to_MPICCameraCAD)))

        # Initializing MPICCameraOpenCV_to_VCS
        self.R_MPICCameraOpenCV_to_VCS = np.matmul(self.R_VCS_to_MPICCameraCAD, self.R_MPICCameraOpenCV_to_MPICCameraCAD)
        print('R_MPICCameraOpenCV_to_VCS is set to \n{}\n'.format(str(self.R_MPICCameraOpenCV_to_VCS)))

        # Initializing R_Chessboard_to_KinectCameraColor
        if R_Chessboard_to_KinectCameraColor is None:
            print('R_Chessboard_to_KinectCameraColor is not set. Will default to \n{}\n'.format(str(self.R_Chessboard_to_KinectCameraColor)))
        else:
            self.R_Chessboard_to_KinectCameraColor = R_Chessboard_to_KinectCameraColor
            print(
                'R_Chessboard_to_KinectCameraColor is set to \n{}\n'.format(str(self.R_Chessboard_to_KinectCameraColor)))

        # Initializing T_Chessboard_to_KinectCameraColor
        if T_Chessboard_to_KinectCameraColor is None:
            print('T_Chessboard_to_KinectCameraColor is not set. Will default to {}\n'.format(str(self.T_Chessboard_to_KinectCameraColor)))
        else:
            self.T_Chessboard_to_KinectCameraColor = T_Chessboard_to_KinectCameraColor
            print('T_Chessboard_to_KinectCameraColor is set to {}\n'.format(str(self.T_Chessboard_to_KinectCameraColor)))
        
            
        
        # Initializing R_OptiTrack_to_Chessboard
        if R_OptiTrack_to_Chessboard is None:
            print('R_OptiTrack_to_Chessboard is not set. Will default to \n{}\n'.format(str(self.R_OptiTrack_to_Chessboard)))
        else:
            self.R_OptiTrack_to_Chessboard = R_OptiTrack_to_Chessboard
            print('R_OptiTrack_to_Chessboard is set to \n{}\n'.format(str(self.R_OptiTrack_to_Chessboard)))

        # Initializing T_OptiTrack_to_Chessboard
        if T_OptiTrack_to_Chessboard is None:
            print('T_OptiTrack_to_Chessboard is not set. Will default to {}\n'.format(str(self.T_OptiTrack_to_Chessboard)))
        else:
            self.T_OptiTrack_to_Chessboard = T_OptiTrack_to_Chessboard
            print('T_OptiTrack_to_Chessboard is set to {}\n'.format(str(self.T_OptiTrack_to_Chessboard)))
        
        if yaw_Sme_at_OptiNeutral is None:
            print('yaw_Sme_at_OptiNeutral is not set. Will default to {}\n'.format(str(self.yaw_Sme_at_OptiNeutral)))
        else:
            self.yaw_Sme_at_OptiNeutral = yaw_Sme_at_OptiNeutral
            print('yaw_Sme_at_OptiNeutral is set to {}\n'.format(str(self.yaw_Sme_at_OptiNeutral)))
            
        if pitch_Sme_at_OptiNeutral is None:
            print('pitch_Sme_at_OptiNeutral is not set. Will default to {}\n'.format(str(self.pitch_Sme_at_OptiNeutral)))
        else:
            self.pitch_Sme_at_OptiNeutral = pitch_Sme_at_OptiNeutral
            print('pitch_Sme_at_OptiNeutral is set to {}\n'.format(str(self.pitch_Sme_at_OptiNeutral)))
            
        if roll_Sme_at_OptiNeutral is None:
            print('roll_Sme_at_OptiNeutral is not set. Will default to {}\n'.format(str(self.roll_Sme_at_OptiNeutral)))
        else:
            self.roll_Sme_at_OptiNeutral = roll_Sme_at_OptiNeutral
            print('roll_Sme_at_OptiNeutral is set to {}\n'.format(str(self.roll_Sme_at_OptiNeutral)))
        
        
        if worldmodel_data is None:
            print('worldmodel_data is not set. Will default to None')
        else:
           self.worldmodel_data = worldmodel_data
           print('worldmodel_data is set')
           
        if flip is None:
            print('flip flag is not set. Will default to 0 i.e. Unflipped')
        else:
           self.flip = flip
           print('flip flag is set to {}\n'.format(str(self.flip)))
           
        if img_size is None:
            print('Image size is not set. Will default to (2592,1944)')
        else:
           self.img_size = img_size
           print('Image size is set to {}'.format(str(self.img_size)))

        if HD is None:
            print('HD is not set. Will default to {}\n'.format(str(self.HD)))
        else:
            self.HD = HD
            print('HD is set to {}\n'.format(str(self.HD)))
            

    def SmartEye_to_MPICCameraOpenCV_Point3D(self, point):
        """
        Refer GT concept documentation for details

        :param point: SmartEye 3D point as numpy array of size (3,N)
        :return: Transformed point in MPIC camera OpenCV as numpy array of size (3,N)
        """
        if self.flip==0:
            return np.matmul(self.R_Chessboard_to_MPICCameraOpenCV, point) + self.T_Chessboard_to_MPICCameraOpenCV.reshape(3,1)
        else:
            pt= np.matmul(self.R_Chessboard_to_MPICCameraOpenCV, point) + self.T_Chessboard_to_MPICCameraOpenCV.reshape(3,1)
            pt[0,:]=-1*pt[0,:]
            return pt
        
    def MPICCameraOpenCV_Point3D_to_SmartEye(self, point):
        """
        Refer GT concept documentation for details

        :param point: MPIC 3D point as numpy array of size (3,N)
        :return: Transformed point in SME OpenCV as numpy array of size (3,N)
        """
        return np.matmul(self.R_Chessboard_to_MPICCameraOpenCV.T, point.reshape(3,1)- self.T_Chessboard_to_MPICCameraOpenCV.reshape(3,1)) 

    def SmartEye_to_MPICCameraOpenCV_HeadOrientation(self, alpha, beta, gamma):
        """
        Refer GT concept documentation for details

        :param alpha: SmartEye head yaw w.r.t. chessboard Y axis. Counter clockwise rotation is considered -ve in SmartEye. Unit : Degrees
        :param beta:  SmartEye head pitch w.r.t. chessboard X axis. Counter clockwise rotation is considered -ve in SmartEye. Unit : Degrees
        :param gamma: SmartEye head roll w.r.t. chessboard Z axis. Unit : Degree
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

        :param alpha: SmartEye head yaw w.r.t. chessboard Y axis. Counter clockwise rotation is considered -ve in SmartEye. Unit : Degrees
        :param beta:  SmartEye head pitch w.r.t. chessboard X axis. Counter clockwise rotation is considered -ve in SmartEye. Unit : Degrees
        :param gamma: SmartEye head roll w.r.t. chessboard Z axis. Unit : Degree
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

        :param alpha: SmartEye eye yaw w.r.t. chessboard Y axis. Counter clockwise rotation is considered -ve in SmartEye. Unit : Degrees
        :param beta:  SmartEye head pitch w.r.t. chessboard X axis. Counter clockwise rotation is considered -ve in SmartEye. Unit : Degrees
        :return: Eye gaze Yaw, Pitch w.r.t. MPIC camera co-ordinate OpenCV. Unit : Degrees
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

        :param alpha: SmartEye eye yaw w.r.t. chessboard Y axis. Counter clockwise rotation is considered -ve in SmartEye. Unit : Degrees
        :param beta:  SmartEye head pitch w.r.t. chessboard X axis. Counter clockwise rotation is considered -ve in SmartEye. Unit : Degrees
        :return: Eye gaze Yaw, Pitch w.r.t. MPIC camera co-ordinate OpenCV. Unit : Degrees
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

        :param vector: SmartEye True Eye Gaze Vector as numpy array of size (3,1)
        :return: True Eye Gaze Heading and True Eye Gaze Pitch in SmartEye convention as numpy array of size (2,1). Unit in degrees.
        """
        alpha = (180/np.pi)*np.arctan(vector[0]/vector[2])
        beta = -(180/np.pi)*np.arctan(vector[1]/(np.sqrt(vector[0]**2 + vector[2]**2)))

        return np.vstack([-alpha, -beta])

    def SmartEye_TrueEyeGaze_EulerAngles_tan2(self, vector):
        """
        Refer GT concept documentation for details

        :param vector: SmartEye/Chessboard True Eye Gaze Vector as numpy array of size (3,1)
        :return: True Eye Gaze Headibnh ng and True Eye Gaze Pitch in SmartEye convention and CB CS as numpy array of size (2,1). Unit in degrees.
        """
        alpha = (180 / np.pi) * np.arctan2(vector[0], vector[2])
        beta = (180 / np.pi) * np.arctan2(-vector[1], (np.sqrt(vector[0] ** 2 + vector[2] ** 2)))

        return np.vstack([-alpha, -beta])

    
    def MPICCameraOpenCV_to_VCS_Point3D(self, point):
        """

        :param point: MPIC Camera OpenCV 3D point as numpy array of size (3,1)
        :return: Transformed point in VCS as numpy array of size (3,1)
        """
        return np.matmul(self.R_MPICCameraOpenCV_to_VCS, point) + self.T_VCS_to_MPICCameraCAD

    def MPICCameraOpenCV_to_VCS_HeadOrientation(self, alpha, beta, gamma):
        """
        Refer GT concept documentation for details

        :param alpha: Head orientation yaw w.r.t. MPIC camera OpenCV Y axis
        :param beta: Head orientation pitch w.r.t. MPIC camera OpenCV X axis
        :param gamma: Head orientation roll w.r.t. MPIC camera OpenCV Z axis
        :return:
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

        :param alpha: Head orientation yaw w.r.t. MPIC camera OpenCV Y axis
        :param beta: Head orientation pitch w.r.t. MPIC camera OpenCV X axis
        :param gamma: Head orientation roll w.r.t. MPIC camera OpenCV Z axis
        :return:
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


        :param alpha: Eye yaw w.r.t. MPIC camera OpenCV Y axis.
        :param beta: Eye pitch w.r.t. MPIC camera OpenCV X axis
        :param gamma: Eye roll w.r.t. MPIC camera OpenCV Z axis
        :return:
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


        :param alpha: Eye yaw w.r.t. MPIC camera OpenCV Y axis.
        :param beta: Eye pitch w.r.t. MPIC camera OpenCV X axis
        :param gamma: Eye roll w.r.t. MPIC camera OpenCV Z axis
        :return:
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

        :param point: VCS 3D point as numpy array of size (3,N)
        :return: Transformed point in SmartEye as numpy array of size (3,N)
        """
        point_MPICCameraOpenCV = np.matmul(self.R_MPICCameraOpenCV_to_VCS.T, point- self.T_VCS_to_MPICCameraCAD)
        point_SmartEye = self.MPICCameraOpenCV_Point3D_to_SmartEye(point_MPICCameraOpenCV)

        return point_SmartEye

    def Project_HeadOrientation_into_MPICImagePlane(self, Head_center_aptiv, Ho, intrinsic_params, basis = np.array([[1,0,0], [0,1,0], [0,0,1]])):
        """
        Refer GT concept documentation for details

        :param Head_center_aptiv: Head center in MPIC coordinate system which is also head co-ordinate frame origin as numpy array of size (1,3)
        :param Ho: Head orientation in MPIC coordinate system as dictionary of Head Yaw, Pitch and Roll. Unit : Radians
        :param intrinsic_params: A dictionary containing camera matrix and distortion co-efficients.
                                 Camera matrix should be of size (3,3).
                                 Distortion co-efficients should be of size (14,)
        :return: 3 vectors of length 0.1 meters along SmartEye basis rotated according to head orientation, transformed w.r.t.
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

        :param Gaze_center_aptiv: Left or right eye gaze origin in MPIC coordinate system, shape (3,)
        :param Gaze_orientation: Left or right eye gaze orientation in MPIC coordinate system, as dictionary of eye gaze Yaw and Pitch. Unit : Radians
        :param intrinsic_params: A dictionary containing camera matrix and distortion co-efficients.
                                 Camera matrix should be of size (3,3).
                                 Distortion co-efficients should be of size (14,)
        :return: 1 vector of length 0.1 meters along SmartEye basis (0,0,1) rotated according to eye gaze orientation, transformed w.r.t.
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

        :param pt: MPIC camera OpenCV 3D point as numpy array of size (N,3)
        :param intrinsic_params: A dictionary containing camera matrix and distortion co-efficients.
                                 Camera matrix should be of size (3,3).
                                 Distortion co-efficients should be of size (14,)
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

        :param intrinsic_params_depthcamera: intrinsics of Depth Camera
        :param intrinsic_params_mpiccamera: intrinsics of MPIC Camera
        :return: Kinect Depth transformed into MPIC image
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

        :param lei: LeftEyeInnerCorner3D from SME/Chessboard of size (3,)
        :param rei: RightEyeInnerCorner3D from SME/Chessboard of size (3,)
        :param reo: RightEyeOuterCorner3D from SME/Chessboard of size (3,)
        :param leo: LeftEyeOuterCorner3D from SME/Chessboard of size (3,)
        :param alpha: Head Heading from SME/Chessboard
        :param alpha: Head Pitch from SME/Chessboard
        :param alpha: Head Roll from SME/Chessboard
        :return: ROI name (String) and 3D intersection point of HO Z-axis and ROI
        """
        data=self.worldmodel_data
        HD=self.HD
        origin=(lei+leo+rei+reo)/4
        alpha=-57.3*alpha
        beta=-57.3*beta
        gama=57.3*gama
        direction=self.Chessboard_EulerAngles_to_RotationMatrix(alpha,beta,gama).T[2]
        targetpoints=[]
        targetROI=[]
        if self.HD=='RHD':
            for i in data.keys():
                normal=np.cross(np.array((data[i]['X-Axis_x_RHD'],data[i]['X-Axis_y_RHD'],data[i]['X-Axis_z_RHD'])),
                           np.array((data[i]['Y-Axis_x_RHD'],data[i]['Y-Axis_y_RHD'],data[i]['Y-Axis_z_RHD'])))

                a=np.dot((np.array((data[i]['x_A_RHD'],data[i]['y_A_RHD'],data[i]['z_A_RHD']))-origin),normal)/(np.dot(direction,normal))
                if a>0:
                    intersection_point=origin+a*direction
                    
                    if self.__On_Screen_Check(intersection_point, data[i]):
                        targetpoints.append(intersection_point)
                        targetROI.append(i)
        else:
            
            for i in data.keys():
                normal=np.cross(np.array((data[i]['X-Axis_x_LHD'],data[i]['X-Axis_y_LHD'],data[i]['X-Axis_z_LHD'])),
                           np.array((data[i]['Y-Axis_x_LHD'],data[i]['Y-Axis_y_LHD'],data[i]['Y-Axis_z_LHD'])))

                a=np.dot((np.array((data[i]['x_A_LHD'],data[i]['y_A_LHD'],data[i]['z_A_LHD']))-origin),normal)/(np.dot(direction,normal))
                if a>0:
                    
                    intersection_point=origin+a*direction
                    if self.__On_Screen_Check(intersection_point, data[i]):
                        #print("match found in LHD")lei
                        targetpoints.append(intersection_point)
                        targetROI.append(i)
        #print(targetROI)
        if len(targetpoints)==0:
            return str("nan"),np.array([0,0,0])
        elif len(targetpoints)==1:
            return targetROI[0],targetpoints[0]
        else:
            comp=[]
            for j in targetpoints:
                comp.append(np.linalg.norm(j-origin))
            #print(comp,targetpoints)
            #if len(targetpoints)==2 and sorted(targetROI)[1]=='7_Mirror_Driver' or '8_Mirror_Passenger':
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
        
        :param lei: LeftEyeInnerCorner3D from SME/Chessboard of size (3,)
        :param rei: RightEyeInnerCorner3D from SME/Chessboard of size (3,)
        :param reo: RightEyeOuterCorner3D from SME/Chessboard of size (3,)
        :param leo: LeftEyeOuterCorner3D from SME/Chessboard of size (3,)
        :param alpha: Head Heading from SME/Chessboard
        :param alpha: Head Pitch from SME/Chessboard 
        :param alpha: Head Roll from SME/Chessboard
        :return: ROI name (String) and 3D intersection point of HO Z-axis and ROI
        """
        data=self.worldmodel_data
        HD=self.HD
        origin=(lei+leo+rei+reo)/4
        alpha=-57.3*alpha
        beta=-57.3*beta
        gama=57.3*gama
        direction=self.Chessboard_EulerAngles_to_RotationMatrix(alpha,beta,gama).T[2]
        targetpoints=[]
        targetROI=[]
        if self.HD=='RHD':
            for i in data.keys():     
                normal=np.cross(np.array((data[i]['X-Axis_x_RHD'],data[i]['X-Axis_y_RHD'],data[i]['X-Axis_z_RHD'])),
                           np.array((data[i]['Y-Axis_x_RHD'],data[i]['Y-Axis_y_RHD'],data[i]['Y-Axis_z_RHD'])))
             
                a=np.dot((np.array((data[i]['x_A_RHD'],data[i]['y_A_RHD'],data[i]['z_A_RHD']))-origin),normal)/(np.dot(direction,normal))
                intersection_point=origin+a*direction
                if self.__On_Screen_Check(intersection_point, data[i]):
                    targetpoints.append(intersection_point)
                    targetROI.append(i)
        else:
            for i in data.keys():     
                normal=np.cross(np.array((data[i]['X-Axis_x_LHD'],data[i]['X-Axis_y_LHD'],data[i]['X-Axis_z_LHD'])),
                           np.array((data[i]['Y-Axis_x_LHD'],data[i]['Y-Axis_y_LHD'],data[i]['Y-Axis_z_LHD'])))
             
                a=np.dot((np.array((data[i]['x_A_LHD'],data[i]['y_A_LHD'],data[i]['z_A_LHD']))-origin),normal)/(np.dot(direction,normal))
                intersection_point=origin+a*direction
                if self.__On_Screen_Check(intersection_point, data[i]):
                    targetpoints.append(intersection_point)
                    targetROI.append(i)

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
        
        :param lei: LeftEyeInnerCorner3D from SME/Chessboard of size (3,)
        :param rei: RightEyeInnerCorner3D from SME/Chessboard of size (3,)
        :param reo: RightEyeOuterCorner3D from SME/Chessboard of size (3,)
        :param leo: LeftEyeOuterCorner3D from SME/Chessboard of size (3,)
        :param alpha: Head Heading from SME/Chessboard
        :param alpha: Head Pitch from SME/Chessboard 
        :param alpha: Head Roll from SME/Chessboard
        :return: list of ROI names (String) and 3D intersection points of HO Z-axis and ROIs
        """
        data=self.worldmodel_data
        origin=(lei+leo+rei+reo)/4
        alpha=-57.3*alpha
        beta=-57.3*beta
        gama=57.3*gama
        direction=self.Chessboard_EulerAngles_to_RotationMatrix(alpha,beta,gama).T[2]
        intersection_list=[]
        if self.HD=='RHD':
            for i in data.keys():     
                normal=np.cross(np.array((data[i]['X-Axis_x_RHD'],data[i]['X-Axis_y_RHD'],data[i]['X-Axis_z_RHD'])),
                           np.array((data[i]['Y-Axis_x_RHD'],data[i]['Y-Axis_y_RHD'],data[i]['Y-Axis_z_RHD'])))
             
                a=np.dot((np.array((data[i]['x_A_RHD'],data[i]['y_A_RHD'],data[i]['z_A_RHD']))-origin),normal)/(np.dot(direction,normal))
                intersection_point=origin+a*direction
                if self.__On_Screen_Check(intersection_point, data[i]):
                    intersection_list.append([i,intersection_point])
        else:
            for i in data.keys():     
                normal=np.cross(np.array((data[i]['X-Axis_x_LHD'],data[i]['X-Axis_y_LHD'],data[i]['X-Axis_z_LHD'])),
                           np.array((data[i]['Y-Axis_x_LHD'],data[i]['Y-Axis_y_LHD'],data[i]['Y-Axis_z_LHD'])))
             
                a=np.dot((np.array((data[i]['x_A_LHD'],data[i]['y_A_LHD'],data[i]['z_A_LHD']))-origin),normal)/(np.dot(direction,normal))
                intersection_point=origin+a*direction
                if self.__On_Screen_Check(intersection_point, data[i]):
                    intersection_list.append([i,intersection_point])
        if len(intersection_list)==0:
            return None
        else:
            #print('total number of intersection points',len(intersection_list),)
            return intersection_list
    
    def Get_All_World_Intersection_HO_2D(self,intersection_point):
        """
        Refer GT concept documentation for details
        
        :param intersection_point: AllWorldIntersection Worldpoints - Ouput from Get_All_World_Intersection_HO_3D
        :return: list of ROI names (String) and 2D intersection points of HO Z-axis and ROIs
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

        :param point: OptiTrack 3D point as numpy array of size (3,N)
        :return: Transformed point in Chessboard as numpy array of size (3,N)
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

        :param gaze_origin: Origin of vector - Gaze_Origin or Head Center from Chessboard of size (3,)
        :param gaze_yaw: Gaze Yaw from Chessboard
        :param gaze_pitch: Gaze Pitch from Chessboard
        :param gaze_roll: Gaze Roll from Chessboard
        :return: ROI name (String) and 3D intersection point of Gaze vector and ROI
        """
        data=self.worldmodel_data
        HD=self.HD
        origin=gaze_origin
        alpha=57.3*gaze_yaw
        beta=57.3*gaze_pitch
        gama=57.3*gaze_roll
        #direction=np.matmul(self.R_Chessboard_to_MPICCameraOpenCV.T,self.MPICCameraOpenCV_EulerAngles_to_RotationMatrix(alpha,beta,gama)).T[2]
        #print(self.Chessboard_EulerAngles_to_RotationMatrix(alpha,beta,gama))
        direction=self.Chessboard_EulerAngles_to_RotationMatrix(alpha,beta,gama).T[2]
        #print(direction)
        targetpoints=[]
        targetROI=[]
        if self.HD=='RHD':
            for i in data.keys():
                normal=np.cross(np.array((data[i]['X-Axis_x_RHD'],data[i]['X-Axis_y_RHD'],data[i]['X-Axis_z_RHD'])),
                           np.array((data[i]['Y-Axis_x_RHD'],data[i]['Y-Axis_y_RHD'],data[i]['Y-Axis_z_RHD'])))
                
                a=np.dot((np.array((data[i]['x_A_RHD'],data[i]['y_A_RHD'],data[i]['z_A_RHD']))-origin),normal)/(np.dot(direction,normal))
                
                intersection_point=origin+a*direction

                if a>0:
                    if self.__On_Screen_Check(intersection_point, data[i]):
                        targetpoints.append(intersection_point)
                        targetROI.append(i)
        else:
            
            for i in data.keys():
                normal=np.cross(np.array((data[i]['X-Axis_x_LHD'],data[i]['X-Axis_y_LHD'],data[i]['X-Axis_z_LHD'])),
                           np.array((data[i]['Y-Axis_x_LHD'],data[i]['Y-Axis_y_LHD'],data[i]['Y-Axis_z_LHD'])))

                a=np.dot((np.array((data[i]['x_A_LHD'],data[i]['y_A_LHD'],data[i]['z_A_LHD']))-origin),normal)/(np.dot(direction,normal))
                intersection_point=origin+a*direction
                if self.__On_Screen_Check(intersection_point, data[i]):
                    #print("match found in LHD")
                    targetpoints.append(intersection_point)
                    targetROI.append(i)
        

        if len(targetpoints)==0:
            return str("nan"),np.array([0,0,0])
        elif len(targetpoints)==1:
            return targetROI[0],targetpoints[0]
        else:
            comp=[]
            for j in targetpoints:
                comp.append(np.linalg.norm(j-origin))
            
            #print(comp)
            #if len(targetpoints)==2 and sorted(targetROI)[1]=='7_Mirror_Driver' or '8_Mirror_Passenger':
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

        :param gaze_origin: Origin of vector - Gaze_Origin or Head Center from Algo/MPIC of size (3,)
        :param gaze_yaw: Gaze Yaw from algo/MPIC
        :param gaze_pitch: Gaze Pitch from algo/MPIC
        :param gaze_roll: Gaze Roll from algo/MPIC
        :return: ROI name (String) and 3D intersection point of Gaze vector and ROI
        """
        data=self.worldmodel_data
        HD=self.HD
        origin=gaze_origin
        alpha=57.3*gaze_yaw
        beta=57.3*gaze_pitch
        gama=57.3*gaze_roll
        #direction=np.matmul(self.R_Chessboard_to_MPICCameraOpenCV.T,self.MPICCameraOpenCV_EulerAngles_to_RotationMatrix(alpha,beta,gama)).T[2]
        direction=self.MPICCameraOpenCV_EulerAngles_to_RotationMatrix(alpha,beta,gama)[:,2]
        targetpoints=[]
        targetROI=[]
        if self.HD=='RHD':
            for i in data.keys():
                normal=np.cross(np.array((data[i]['X-Axis_x_RHD'],data[i]['X-Axis_y_RHD'],data[i]['X-Axis_z_RHD'])),
                           np.array((data[i]['Y-Axis_x_RHD'],data[i]['Y-Axis_y_RHD'],data[i]['Y-Axis_z_RHD'])))

                a=np.dot((np.array((data[i]['x_A_RHD'],data[i]['y_A_RHD'],data[i]['z_A_RHD']))-origin),normal)/(np.dot(direction,normal))
                if a>0:
                    intersection_point=origin+a*direction
                    if self.__On_Screen_Check(intersection_point, data[i]):
                        targetpoints.append(intersection_point)
                        targetROI.append(i)
        else:
            
            for i in data.keys():
                normal=np.cross(np.array((data[i]['X-Axis_x_LHD'],data[i]['X-Axis_y_LHD'],data[i]['X-Axis_z_LHD'])),
                           np.array((data[i]['Y-Axis_x_LHD'],data[i]['Y-Axis_y_LHD'],data[i]['Y-Axis_z_LHD'])))

                a=np.dot((np.array((data[i]['x_A_LHD'],data[i]['y_A_LHD'],data[i]['z_A_LHD']))-origin),normal)/(np.dot(direction,normal))
                if a>0:
                    intersection_point=origin+a*direction
                    if self.__On_Screen_Check(intersection_point, data[i]):
                        #print("match found in LHD")
                        targetpoints.append(intersection_point)
                        targetROI.append(i)

        if len(targetpoints)==0:
            return str("nan"),np.array([0,0,0])
        elif len(targetpoints)==1:
            return targetROI[0],targetpoints[0]
        else:
            comp=[]
            for j in targetpoints:
                comp.append(np.linalg.norm(j-origin))
            #print(comp)
            #if len(targetpoints)==2 and sorted(targetROI)[1]=='7_Mirror_Driver' or '8_Mirror_Passenger':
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

        :param gaze_origin: Origin of vector - Gaze_Origin or Head Center from VCS of size (3,)
        :param gaze_yaw: Gaze Yaw from VCS
        :param gaze_pitch: Gaze Pitch from VCS 
        :param gaze_roll: Gaze Roll from VCS
        :return: ROI name (String) and 3D intersection point of Gaze vector and ROI
        """
        data=self.worldmodel_data
        HD=self.HD
        origin=gaze_origin
        alpha=57.3*gaze_yaw
        beta=57.3*gaze_pitch
        gama=57.3*gaze_roll
        #direction=np.matmul(self.R_Chessboard_to_MPICCameraOpenCV.T,self.MPICCameraOpenCV_EulerAngles_to_RotationMatrix(alpha,beta,gama)).T[2]
        #direction=self.MPICCameraOpenCV_EulerAngles_to_RotationMatrix(alpha,beta,gama)[:,2]
        direction = self.__VCS_EulerAngles_to_RotationMatrix(alpha,beta,gama).T[0]*(-1)
        targetpoints=[]
        targetROI=[]
        if self.HD=='RHD':
            for i in data.keys():
                normal=np.cross(np.array((data[i]['X-Axis_x_RHD'],data[i]['X-Axis_y_RHD'],data[i]['X-Axis_z_RHD'])),
                           np.array((data[i]['Y-Axis_x_RHD'],data[i]['Y-Axis_y_RHD'],data[i]['Y-Axis_z_RHD'])))

                a=np.dot((np.array((data[i]['x_A_RHD'],data[i]['y_A_RHD'],data[i]['z_A_RHD']))-origin),normal)/(np.dot(direction,normal))
                if a>0:
                    intersection_point=origin+a*direction
                    if self.__On_Screen_Check(intersection_point, data[i]):
                        targetpoints.append(intersection_point)
                        targetROI.append(i)
        else:
            
            for i in data.keys():
                normal=np.cross(np.array((data[i]['X-Axis_x_LHD'],data[i]['X-Axis_y_LHD'],data[i]['X-Axis_z_LHD'])),
                           np.array((data[i]['Y-Axis_x_LHD'],data[i]['Y-Axis_y_LHD'],data[i]['Y-Axis_z_LHD'])))

                a=np.dot((np.array((data[i]['x_A_LHD'],data[i]['y_A_LHD'],data[i]['z_A_LHD']))-origin),normal)/(np.dot(direction,normal))
                if a>0:
                    intersection_point=origin+a*direction
                    if self.__On_Screen_Check(intersection_point, data[i]):
                        #print("match found in LHD")
                        targetpoints.append(intersection_point)
                        targetROI.append(i)

        if len(targetpoints)==0:
            return str("nan"),np.array([0,0,0])
        elif len(targetpoints)==1:
            return targetROI[0],targetpoints[0]
        else:
            comp=[]
            for j in targetpoints:
                comp.append(np.linalg.norm(j-origin))
            #print(comp)
            #if len(targetpoints)==2 and sorted(targetROI)[1]=='7_Mirror_Driver' or '8_Mirror_Passenger':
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
                
    def Get_All_World_Intersection_3D(self,gaze_origin,gaze_yaw,gaze_pitch,gaze_roll=0):
        """
        Refer GT concept documentation for details
        
        :param gaze_origin: Origin of vector - Gaze_Origin or Head Center from algo/MPIC of size (3,)
        :param gaze_yaw: Gaze Yaw from algo/MPIC
        :param gaze_pitch: Gaze Pitch from algo/MPIC
        :return: list of ROI names (String) and 3D intersection points of Gaze vector and ROIs
        """
        data=self.worldmodel_data
        
        origin=gaze_origin
        alpha=57.3*gaze_yaw
        beta=57.3*gaze_pitch
        gama=57.3*gaze_roll
        direction=np.matmul(self.R_Chessboard_to_MPICCameraOpenCV.T,self.MPICCameraOpenCV_EulerAngles_to_RotationMatrix(alpha,beta,gama)).T[2]
        intersection_list=[]
        if self.HD=='RHD':
            for i in data.keys():     
                normal=np.cross(np.array((data[i]['X-Axis_x_RHD'],data[i]['X-Axis_y_RHD'],data[i]['X-Axis_z_RHD'])),
                           np.array((data[i]['Y-Axis_x_RHD'],data[i]['Y-Axis_y_RHD'],data[i]['Y-Axis_z_RHD'])))
             
                a=np.dot((np.array((data[i]['x_A_RHD'],data[i]['y_A_RHD'],data[i]['z_A_RHD']))-origin),normal)/(np.dot(direction,normal))
                intersection_point=origin+a*direction
                if self.__On_Screen_Check(intersection_point, data[i]):
                    intersection_list.append([i,intersection_point])
        else:
            for i in data.keys():     
                normal=np.cross(np.array((data[i]['X-Axis_x_LHD'],data[i]['X-Axis_y_LHD'],data[i]['X-Axis_z_LHD'])),
                           np.array((data[i]['Y-Axis_x_LHD'],data[i]['Y-Axis_y_LHD'],data[i]['Y-Axis_z_LHD'])))
             
                a=np.dot((np.array((data[i]['x_A_LHD'],data[i]['y_A_LHD'],data[i]['z_A_LHD']))-origin),normal)/(np.dot(direction,normal))
                intersection_point=origin+a*direction
                if self.__On_Screen_Check(intersection_point, data[i]):
                    intersection_list.append([i,intersection_point])
        if len(intersection_list)==0:
            return None
        else:
            #print('total number of intersection points',len(intersection_list),)
            return intersection_list
    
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
    
        Returns: Yaw_sdc,Pitch_sdc,Roll_sdc in CB
        -------
    
        """
        #Create AAS HeadFrame matrix w.r.t CB
        y_axis=((Le_InnerCorner+Le_OuterCorner)/2)-((Re_InnerCorner+Re_OuterCorner)/2)
        y_axis=-y_axis/np.linalg.norm(y_axis)
        
        sdc_head_center=(Le_InnerCorner+Le_OuterCorner+Re_InnerCorner+Re_OuterCorner)/4
        
        z_axis=sdc_head_center - Philtrum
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

    def MPICHeadFrame_EulerAngles_inChessboard(self, LeftEar3D, RightEar3D, Philthrum3D):
        # Inputs points are in Chessboard coordinate systems
        """
        Parameters
        ----------
        LeftEar3D : np.array(3,1)
            DESCRIPTION: Chessboard coordinate systems
        RightEar3D : np.array(3,1)
            DESCRIPTION: Chessboard coordinate systems
        Philthrum3D : np.array(3,1)
            DESCRIPTION: Chessboard coordinate systems

        Returns: Yaw_mpic,Pitch_mpic,Roll_mpic in CB
        -------

        """

        head_center = (LeftEar3D + RightEar3D).reshape(3, 1) / 2
        x_axis = LeftEar3D.reshape(3, 1) - RightEar3D.reshape(3, 1)
        x_axis = x_axis / np.linalg.norm(x_axis)
        z_axis = Philthrum3D.reshape(3, 1) - head_center.reshape(3, 1)
        z_axis = z_axis / np.linalg.norm(z_axis)
        y_axis = np.cross(z_axis.reshape(-1), x_axis.reshape(-1))
        R = x_axis.reshape(3, 1)
        R = np.hstack((R, y_axis.reshape(3, 1)))
        R = np.hstack((R, z_axis.reshape(3, 1)))
        pitch = -np.arcsin(R[1, 2])
        yaw = np.arctan2(R[0, 2], R[2, 2])
        roll = np.arctan2(R[1, 0], R[1, 1])

        return -yaw * 57.3, -57.3 * pitch, 57.3 * roll

    def Head_Bounding_Box(self,fiducial_points,Hr_sme,Head_Position_Mpic,x_range=[25,15],y_range=[5,40]):
        """
        Refer GT concept documentation for details
        :param fiducial_points: All fiducial points and the Marker points from OptiTrack (N,2)
        :param Hr_sme: OT_CHES_D_MPICHeadFrame_ [Yaw, Pitch, Roll] in Degrees size(3,)
        :param Head_Position_Mpic : Head position transformed to MPIC size (3,)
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

    def OT_MarkerBoundingBox_MPICImagePlane(self, pt, img, quat, intrinsic_params, marker_size=0.012):
        """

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
        pt = pt.reshape((-1, 3))
        marker_size = marker_size / 2

        yaw, pitch, roll = self.OptiTrack_Quaternion_to_Euler(quat)

        R_opti = self.OptiTrack_EulerAngles_to_RotationMatrix(yaw, pitch, roll)
        R_opti_chess = np.matmul(self.R_OptiTrack_to_Chessboard, R_opti)
        R_opti_mpic = np.matmul(self.R_Chessboard_to_MPICCameraOpenCV, R_opti_chess).reshape(3, 3)

        markers_edges3D = pt
        N = 16
        pts_on_circle = self.points_onCircle(N)
        for k in range((3 * N) - 6):
            markers_edges3D = np.vstack(
                [markers_edges3D, pt + np.matmul(R_opti_mpic, pts_on_circle[k].reshape(3, 1)).reshape(-1, 3)])

        markers_edges2D = self.Project_Point3D_into_MPICImagePlane(markers_edges3D, intrinsic_params)
        size = int(markers_edges2D.shape[0] / (3 * N - 5))
        markers_edges2D_rearranged = markers_edges2D[:size]
        for u in range(1, 3 * N - 5):
            markers_edges2D_rearranged = np.hstack(
                [markers_edges2D_rearranged, markers_edges2D[u * size:(u + 1) * size]])

        markers_edges2D_rearranged = np.where(markers_edges2D_rearranged < 0, 0, markers_edges2D_rearranged)
        pixel_max = np.round(markers_edges2D_rearranged.max(axis=1))
        pixel_min = np.round(markers_edges2D_rearranged.min(axis=1))
        pixel_cols_rows = np.round(pixel_max - pixel_min)
        pixel_cols = pixel_cols_rows[:, 0]
        pixel_rows = pixel_cols_rows[:, 1]
        self.bb_size_scale = 1.5
        pixel_min_cols_rows = pixel_min - (pixel_cols_rows * (self.bb_size_scale - 1) / 2)
        pixel_cols = np.where(pixel_min_cols_rows[:, 0] < 0, pixel_cols + pixel_min_cols_rows[:, 0], pixel_cols)
        pixel_rows = np.where(pixel_min_cols_rows[:, 1] < 0, pixel_rows + pixel_min_cols_rows[:, 1], pixel_rows)
        pixel_min_cols_rows = np.where(pixel_min_cols_rows < 0, 0, pixel_min_cols_rows)
        #print(self.bb_size_scale * pixel_rows, self.bb_size_scale * pixel_cols, self.bb_size_scale, pixel_rows, pixel_cols)
        valid_marker = self.OT_validBoundingBox(img, pixel_min_cols_rows, self.bb_size_scale * pixel_rows,
                                                self.bb_size_scale * pixel_cols)

        return [pixel_min_cols_rows, self.bb_size_scale * pixel_rows, self.bb_size_scale * pixel_cols, valid_marker]

    def OT_validBoundingBox(self, img, pixel_topLeft, pixel_rows, pixel_cols):

        """

        :return:
            Valid flag for the markers

        """

        N = pixel_rows.shape[0]
        valid = np.zeros((N, 1))
        tight_crop_y1 = (pixel_topLeft[:, 1] + pixel_rows * ((self.bb_size_scale - 1) / 2) / (self.bb_size_scale))
        tight_crop_x1 = (pixel_topLeft[:, 0] + pixel_cols * ((self.bb_size_scale - 1) / 2) / (self.bb_size_scale))
        for j in range(0, N):
            #print(pixel_cols ,pixel_rows)
            if pixel_rows[j] > 0 and pixel_cols[j] > 0:

                img_crop = img[int(tight_crop_y1[j]):int(tight_crop_y1[j] + pixel_rows[j] / (self.bb_size_scale)),
                           int(tight_crop_x1[j]):int(tight_crop_x1[j] + pixel_cols[j] / (self.bb_size_scale))]
                try:
                    if img_crop.shape[1] != 0 and img_crop.max() > 950:
                        valid[j] = 1
                except:
                    pass
        return valid


    # def OT_MarkerBoundingBox_MPICImagePlane(self,pt,img,quat,intrinsic_params,marker_size = 0.012):
    #     """
    #
    #     :param pt: OT marker center 3D in MPIC coordinate system  (N,3)
    #                MPIC image
    #                corresponding quat (4,)
    #                intrinsic params for the recording
    #     :return: List of 1.) left top corner of the bounding box (N,2)
    #                      2.) number of rows (height) of the bounding box
    #                      3.) number of columns (width) of the bounding box
    #                      4.) Valid marker flag
    #     """
    #     input_exists = ~np.isnan(pt).any(axis=1)
    #     pt = pt[~np.isnan(pt).any(axis=1)]
    #     pt = pt.reshape((-1,3))
    #     marker_size=marker_size/2
    #
    #     yaw,pitch,roll = self.OptiTrack_Quaternion_to_Euler(quat)
    #
    #     R_opti = self.OptiTrack_EulerAngles_to_RotationMatrix(yaw,pitch,roll)
    #     R_opti_chess = np.matmul(self.R_OptiTrack_to_Chessboard,R_opti)
    #     R_opti_mpic = np.matmul(self.R_Chessboard_to_MPICCameraOpenCV, R_opti_chess).reshape(3,3)
    #
    #     markers_edges3D = pt
    #     N = 16
    #     pts_on_circle = self.points_onCircle(N)
    #     for k in range((3*N)-6):
    #         markers_edges3D = np.vstack([markers_edges3D,pt+np.matmul(R_opti_mpic,pts_on_circle[k].reshape(3,1)).reshape(-1,3)])
    #
    #     markers_edges2D = self.Project_Point3D_into_MPICImagePlane(markers_edges3D,intrinsic_params)
    #     size = int(markers_edges2D.shape[0]/(3*N-5))
    #     markers_edges2D_rearranged = markers_edges2D[:size]
    #     for u in range(1,3*N-5):
    #         markers_edges2D_rearranged = np.hstack([markers_edges2D_rearranged,markers_edges2D[u*size:(u+1)*size]])
    #
    #     markers_edges2D_rearranged=np.where(markers_edges2D_rearranged<0,0,markers_edges2D_rearranged)
    #     pixel_max = np.round(markers_edges2D_rearranged.max(axis=1))
    #     pixel_min = np.round(markers_edges2D_rearranged.min(axis=1))
    #     pixel_cols_rows = np.round(pixel_max-pixel_min)
    #     pixel_cols = pixel_cols_rows[:,0]
    #     pixel_rows = pixel_cols_rows[:,1]
    #     self.bb_size_scale=1.5
    #     pixel_min_cols_rows=pixel_min-(pixel_cols_rows*(self.bb_size_scale-1)/2)
    #     pixel_cols= np.where(pixel_min_cols_rows[:,0]<0,pixel_cols+pixel_min_cols_rows[:,0],pixel_cols)
    #     pixel_rows= np.where(pixel_min_cols_rows[:,1]<0,pixel_rows+pixel_min_cols_rows[:,1],pixel_rows)
    #     pixel_min_cols_rows=np.where(pixel_min_cols_rows<0,0,pixel_min_cols_rows)
    #     valid_marker = self.OT_validBoundingBox(img,pixel_min_cols_rows,self.bb_size_scale*pixel_rows,self.bb_size_scale*pixel_cols)
    #     out_pixel_min_cols_rows = np.zeros((input_exists.shape[0],pixel_min_cols_rows.shape[1])) + np.array([np.NaN])
    #     out_pixel_rows = np.zeros((input_exists.shape[0],)) + np.array([np.NaN])
    #     out_pixel_cols = np.zeros((input_exists.shape[0],)) + np.array([np.NaN])
    #     out_valid_marker = np.zeros((input_exists.shape[0], valid_marker.shape[1])) + np.array([np.NaN])
    #     count = 0
    #     for i in range(input_exists.shape[0]):
    #         if input_exists[i]:
    #             out_pixel_min_cols_rows[i] = pixel_min_cols_rows[count]
    #             out_pixel_rows[i] = pixel_rows[count]
    #             out_pixel_cols[i] = pixel_cols[count]
    #             out_valid_marker[i] = valid_marker[count]
    #             count += 1
    #     return [out_pixel_min_cols_rows,self.bb_size_scale*out_pixel_rows,self.bb_size_scale*out_pixel_cols,out_valid_marker]
    #
    #
    # def OT_validBoundingBox(self,img,pixel_topLeft,pixel_rows,pixel_cols):
    #
    #     """
    #
    #     :return:
    #         Valid flag for the markers
    #
    #     """
    #
    #     N = pixel_rows.shape[0]
    #     valid = np.zeros((N,1))
    #     tight_crop_y1 = (pixel_topLeft[:,1] + pixel_rows*((self.bb_size_scale-1)/2)/(self.bb_size_scale))
    #     tight_crop_x1 = (pixel_topLeft[:,0] + pixel_cols*((self.bb_size_scale-1)/2)/(self.bb_size_scale))
    #     for j in range(0,N):
    #         # print("dkd1", pixel_cols[j],pixel_rows[j], tight_crop_y1[j], tight_crop_x1[j], img.shape)
    #         # print("dkd3", int(tight_crop_y1[j]), int(tight_crop_y1[j]+pixel_rows[j]/(self.bb_size_scale)),
    #         #       int(tight_crop_x1[j]),
    #         #       int(tight_crop_x1[j]+pixel_cols[j]/(self.bb_size_scale)))
    #         if pixel_rows[j]>0 and pixel_cols[j]>0:
    #
    #             img_crop = img[int(tight_crop_y1[j]):int(tight_crop_y1[j]+pixel_rows[j]/(self.bb_size_scale)),int(tight_crop_x1[j]):int(tight_crop_x1[j]+pixel_cols[j]/(self.bb_size_scale))]
    #
    #             # print("dkd2", img_crop, img_crop.shape)
    #             try:
    #                 if img_crop.max()>950 :
    #                     valid[j] = 1
    #             except:
    #                 valid[j] = 0
    #     return valid
    #
    
    def points_onCircle(self,N=16,radius=0.006):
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
    
    
    def __On_Screen_Check(self,intersection_point,screen):
       
        if self.HD=='RHD':
            x_axis=np.array((screen['X-Axis_x_RHD'],screen['X-Axis_y_RHD'],screen['X-Axis_z_RHD']))
            y_axis=-1* np.array((screen['Y-Axis_x_RHD'],screen['Y-Axis_y_RHD'],screen['Y-Axis_z_RHD']))
            l1,l2=screen['Length_x_RHD'],screen['Length_y_RHD']
            upperleft=np.array((screen['x_A_RHD'],screen['y_A_RHD'],screen['z_A_RHD']))
        else:
            x_axis = np.array((screen['X-Axis_x_LHD'], screen['X-Axis_y_LHD'], screen['X-Axis_z_LHD']))
            y_axis = -1 * np.array((screen['Y-Axis_x_LHD'], screen['Y-Axis_y_LHD'], screen['Y-Axis_z_LHD']))
            l1, l2 = screen['Length_x_LHD'], screen['Length_y_LHD']
            upperleft = np.array((screen['x_A_LHD'], screen['y_A_LHD'], screen['z_A_LHD']))
        proj_of_ip_on_x =np.dot(intersection_point-upperleft, x_axis)/((np.linalg.norm(x_axis))**2)*x_axis
        proj_of_ip_on_y =np.dot(intersection_point-upperleft, y_axis)/((np.linalg.norm(y_axis))**2)*y_axis
        x_angle=np.arccos(np.dot((intersection_point-upperleft)/(np.linalg.norm(intersection_point-upperleft)), x_axis/np.linalg.norm(x_axis)))
        y_angle=np.arccos(np.dot((intersection_point-upperleft)/(np.linalg.norm(intersection_point-upperleft)), y_axis/np.linalg.norm(y_axis)))
        if 90>x_angle*57.3>0 and 90>y_angle*57.3>0:
            if np.linalg.norm(proj_of_ip_on_x)<l1 and np.linalg.norm(proj_of_ip_on_y)<l2:
                return True
        else:
            return False
    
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

        :param alpha:
        :param beta:
        :param gamma:
        :return:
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
        :return:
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
        
        :return: Yaw,Pitch,Roll: OptiTrack CoordinateSystem & OptiTrack HeadFrame in Radians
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
    
    

        

    
    

