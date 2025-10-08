# -*- coding: utf-8 -*-
"""
Created on Mon Oct 31 17:50:50 2022

@author: MANTSHA
"""
import numpy as np
from scipy import Rotation


def Eueler_angle_to_RotationMatrix_OptiTrack(yaw,pitch,roll):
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

def __Chessboard_EulerAngles_to_RotationMatrix(alpha, beta, gamma):

        """
        Refer GT concept documentation for details

        :param alpha: Rotation w.r.t. Chessboard Y axis
        :param beta:  Rotation w.r.t. Chessboard X axis
        :param gamma: Rotation w.r.t. Chessboard Z axis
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
    
    
def Transform_HO_OptiTrack(response_opti):
    
    
    #Transforming Quaternion to Eueler Angles
    r = Rotation.from_quat(np.array([response_opti[1]['rotation'][0], response_opti[1]['rotation'][1],
                                             response_opti[1]['rotation'][2], response_opti[1]['rotation'][3]]))

    roll, yaw, pitch = r.as_euler('zyx', degrees=False)
    
    #Rotation Matrix of OptiTrack
    R_opti = Eueler_angle_to_RotationMatrix_OptiTrack(yaw,pitch,roll)
    
    #SME Head Rotation @OptiTrack Neutral. Here, alpha,beta,gamma (Yaw,pitch,roll) from BIST json
    # SME-HO-Opti_Neutral
    R_SME_OptiN = __Chessboard_EulerAngles_to_RotationMatrix(-alpha*57,3,-beta*57.3,gamma*57.3)
    
    #Transformed Rotation Matrix. Here, self.R is Rotation Matrix from OptiTrack to Chessboard
    # OptiCalib.json
    R_transform = np.matmul(np.matmul(R,R_opti),np.matmul(R.T,R_SME_OptiN))
    
    #Extracting Angles from Transformed Matrix
    yaw_sme_transform = np.arctan(R_transform[0, 1] / R_transform[2, 1])
    pitch_sme_transform = -np.arcsin(R_transform[1, 1])
    roll_sme_transform = np.arctan(R_transform[1, 2] / R_transform[1, 0])
    
    return yaw_sme_transform, pitch_sme_transform, roll_sme_transform
    