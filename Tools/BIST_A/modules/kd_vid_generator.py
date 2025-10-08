import os

import cv2
import numpy as np
import matplotlib.pyplot as plt
# from OLD_MPIC_DATA_TRANSFORMATION import mpic_data_transformations
from Tools.BIST_A.modules.MPIC_Data_Transformations_V7_0 import *
import copy


class KDVideoGenerator:
    def __init__(self, thread_number, frame_size, data, video_dir, image_scale, video_file_name, mpic_frame_rate):
        self.image_scale = image_scale
        self.video = cv2.VideoWriter(os.path.join(video_dir, '{}_kinect_depth_{}.mp4'.format(video_file_name,
                                                                                             thread_number)),
                                     cv2.VideoWriter_fourcc(*'mp4v'), mpic_frame_rate, frame_size)
        self.transformation = Transformations()
        self.data = data

    def TransformDepthFrame(self, depth_intrin, depth_dist, depth_image, R1, T1, R_CD, T_CD, R2, T2, mpic_intrinsics,
                            mpic_dist,framenumber):
        """ Function returns the Transformed depth values and 2DPoint cloud Matched Pixels of Depth w.r.t MPIC.

        Args:
            depth_intrin (array): Specify 'DepthCameraMatrix' value.
            depth_dist (array): Specify 'DepthDisCoeffs' value.
            depth_image (_type_): Specify Depth Image.
            R1 (array): Specify 'Rotational' value of Depth.
            T1 (array): Specify 'Translational' value of Depth.
            R_CD (array): Specify 'RotationalColorToDepth' value of Depth.
            T_CD (array): Specify 'TranslationColorToDepth' value of Depth.
            R2 (array): Specify 'Rotational' value of MPIC.
            T2 (array): Specify 'Translational' value of MPIC.
            mpic_intrinsics (array): Specify 'cameraMatrix' value of MPIC.
            mpic_dist (array): Specify 'distCoeffs' value of MPIC.

        Returns:
            final_depth (array): Returns Transformed depth values w.r.t MPIC.
            Matched_Pixels (array): Returns 2DPoint cloud Matched Pixels of Depth w.r.t MPIC.
        """
        # Check if depth_image(z) value is greater than 2.5m then convert it into 0 otherwise keep as it is.
        deptharray = np.where(depth_image < 2500, depth_image, 0) / 1000

        # Width and height of Depth Image.
        w, h = deptharray.shape[0], deptharray.shape[1]

        # Method 1 to undistort the image
        deptharray = cv2.undistort(deptharray, depth_intrin, depth_dist, None, depth_intrin)
        # cv2.imwrite("images\\transformed_depth_frame1" + str(framenumber) + ".jpeg", deptharray)

        # Find 3D Point Cloud for Depth Image.
        xd = (deptharray / depth_intrin[0][0]) * (
                    ((np.arange(0, deptharray.shape[1])) * np.ones((deptharray.shape[0], 1))) -
                    depth_intrin[0][2] * np.ones(
                (deptharray.shape[0], deptharray.shape[1])))  # -----> (deptharray.shape[0], deptharray.shape[1])
        yd = (deptharray / depth_intrin[1][1]) * (
                    (np.arange(0, deptharray.shape[0]) * np.ones((deptharray.shape[1], 1))).T -
                    depth_intrin[1][2] * np.ones(
                (deptharray.shape[0], deptharray.shape[1])))  # -----> (deptharray.shape[0], deptharray.shape[1])
        zd = deptharray  # -----> (deptharray.shape[0], deptharray.shape[1])
        point_3d = np.stack([xd, yd, zd])
        totalpixel = w * h
        fpoint = point_3d.reshape(3, totalpixel)

        # Transform point cloud 3D from Kinectcolor camera to chessboard.
        point_colorcam = np.matmul(
            R_CD.T, fpoint - T_CD.reshape(3, 1) @ np.ones((1, totalpixel)))  # ----> (3, totalpixel)
        point_chessboard = np.matmul(
            R1.T, point_colorcam - T1.reshape(3, 1) @ np.ones((1, totalpixel)))  # ----> (3, totalpixel)
        point_aptive = np.matmul(R2, point_chessboard) + T2.reshape(3, 1) @ np.ones(
            (1, totalpixel))  # ----> (3, totalpixel)

        # Transform point cloud 3D from chessboard to MPIC camera
        point_aptive1 = point_aptive.reshape(3, deptharray.shape[0],
                                             deptharray.shape[1])  # ----> (3, deptharray.shape[0], deptharray.shape[1])
        final_depth = point_aptive1[2]

        # Project 3d points from 3D to 2D
        point_aptive_2d, _ = cv2.projectPoints(point_chessboard, R2, T2, mpic_intrinsics, mpic_dist)
        return final_depth * (np.where(deptharray == 0, deptharray, 1000)), np.squeeze(point_aptive_2d, axis=1).T


    def Generate_MpicDepth(self, points2dn, Transformed_depth_frame, kinect_img_size, mpic_img_size):
        """ Function used to Generate Transformed Depth Image (2592, 1944) having pixel correspondence with MPIC camera.

        Args:
            points2dn (array): Specify Matched Pixels value of Depth w.r.t MPIC returned by TransformDepthFrame().
            Transformed_depth_frame (_type_): Specify Transformed depth image values w.r.t MPIC returned by TransformDepthFrame().

        Returns:
            Transformed_Image: Returns Transformed Depth Image (2592, 1944) having pixel correspondence with MPIC camera.
        """

        x = np.arange(kinect_img_size[0])
        x = np.repeat(x, kinect_img_size[0])

        y = np.arange(0, kinect_img_size[1], 1)
        y = np.tile(y, kinect_img_size[1])

        MpicDepth_Transformed_Image = np.zeros((mpic_img_size[0], mpic_img_size[1]))
        points2dn[0][np.argwhere((points2dn[1] > mpic_img_size[0] - 1) | (points2dn[1] < 0) | (
                points2dn[0] > mpic_img_size[1] - 1) | (points2dn[0] < 0))] = 0
        points2dn[1][np.argwhere((points2dn[1] > mpic_img_size[0] - 1) | (points2dn[1] < 0) | (
                points2dn[0] > mpic_img_size[1] - 1) | (points2dn[0] < 0))] = 0

        MpicDepth_Transformed_Image[points2dn[1].astype(int), points2dn[0].astype(int)] = Transformed_depth_frame[
            x.astype(int), y.astype(int)]
        min_val = 0.0
        max_val = 1500
        norm = plt.Normalize(vmin=min_val, vmax=max_val)
        colors = norm(MpicDepth_Transformed_Image)
        non_zero_indices = np.argwhere(colors)
        # cmap = plt.get_cmap('Wistia')
        cmap = plt.get_cmap('jet')
        zero_color = cmap(0)
        output_image = np.multiply(np.ones((*MpicDepth_Transformed_Image.shape, 3)), zero_color[:3])
        non_zero_colors = cmap(MpicDepth_Transformed_Image[non_zero_indices[:, 0], non_zero_indices[:, 1]])
        output_image[non_zero_indices[:, 0], non_zero_indices[:, 1], :] = non_zero_colors[:, :3]
        colors = np.multiply(output_image, 255).astype(np.uint8)
        return colors

    def mpic8bitImage(self, mpicImage):
        mpic_8 = (mpicImage * 0.25).astype(np.uint8)
        return mpic_8

    def findContours(self,transformedDepth):
        tfdepth8 = (transformedDepth*0.10).astype('uint8')

        #get threshold image
        _,thresh_img = cv2.threshold(tfdepth8, 70, 120, cv2.THRESH_BINARY)
        #find contours
        contours, _ = cv2.findContours(thresh_img, cv2.RETR_TREE, cv2.CHAIN_APPROX_NONE)
        return contours

    def filteredContour(self, contours):
        filtered_contours = []
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > 1500:  # Define your desired area threshold
                filtered_contours.append(contour)

        smoothened_contours = []
        # Adjust the epsilon value as needed
        for contour in filtered_contours:
            epsilon = 0.0001 * cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, epsilon, True)
            smoothened_contours.append(approx)
        return smoothened_contours

    def transformFilteredContours(self, contour, matchedPixels, kinect_img_size):
        tfcontour = copy.deepcopy(contour)
        for i in range(len(contour)):
            for j in range(len(contour[i])):
                temp = contour[i][j][0][0]+ kinect_img_size[1]*contour[i][j][0][1]
                tfcontour[i][j][0][0] = matchedPixels[0][temp]
                tfcontour[i][j][0][1] = matchedPixels[1][temp]
        return tfcontour

    def Plot_Superimposed_Image(self, mpic_img, depth_img, mpicDepth_transformed_image):
        """ Function used to Generate Superimposed Image of Depth on MPIC Camera and Plot pixel correspondence and Superimposed Image.
        Args:
            mpic_img (_type_): Specify MPIC Image.
            depth_img (_type_): Specify Depth Image.
            mpicDepth_transformed_image (_type_):Specify Transformed Depth Image(2592, 1944) having pixel correspondence with MPIC camera returned by Generate_MpicDepth().

        Returns:
            BlendedImage (_type_): Returns the Superimposed Image of Depth on MPIC.
         """

        def norm(x): return (x - np.min(x)) / (np.max(x) - np.min(x))

        # ---> used to adjust the contrast of Image
        def log_contrast(x): return np.log(x.clip(0.001, 1))

        # --->used to control the overall brightness of an Image
        def gamma_correction(x): return np.power(x, 0.5)

        trdp_img = (1 * mpicDepth_transformed_image).astype(np.uint16)

        clahe = cv2.createCLAHE(clipLimit=5)
        final_ir_img = clahe.apply(mpic_img) + 30
        final_ir_img = (255 * norm(log_contrast(norm(final_ir_img)))).astype(np.uint8)
        final_ir_img = final_ir_img

        final_trdp_img = clahe.apply(trdp_img) + 30
        final_trdp_img = (255 * norm(log_contrast(norm(final_trdp_img)))).astype(np.uint8)
        final_trdp_img = final_trdp_img
        blended_img = cv2.addWeighted(final_ir_img, 0.2, final_trdp_img, 0.8, 0)

        return blended_img

    def merge_Depth_MPIC(self, mpic_img, kd_img, framenumber):
        data_img_kinect = kd_img
        depth_intrinsics = self.data['Calib_Kinect_Cam0']['depth_intrinsics']
        depth_dist = self.data['Calib_Kinect_Cam0']['depth_dist']
        R1 = self.data['Calib_Kinect_Cam0']['R1']
        T1 = self.data['Calib_Kinect_Cam0']['T1']
        R_CD = self.data['Calib_Kinect_Cam0']['R_CD']
        T_CD = self.data['Calib_Kinect_Cam0']['T_CD']
        mpic_intrinsics = self.data['Calib_MPIC_Cam0']['cameraMatrix_superimpose']
        mpic_dist = self.data['Calib_MPIC_Cam0']['distCoeffs_superimpose']
        R2 = self.data['Calib_MPIC_Cam0']['R2']
        T2 = self.data['Calib_MPIC_Cam0']['T2']
        # print()

        transformedDepthFrame, matchedpixel = self.TransformDepthFrame(depth_intrinsics, depth_dist, data_img_kinect,
                                                                       R1, T1, R_CD, T_CD, R2, T2, mpic_intrinsics,
                                                                       mpic_dist,framenumber)
        # print("the min and max of transformeddepth frame is",transformedDepthFrame.min(),transformedDepthFrame.max())
        coloredMpicDepth_SuperimposedImage = self.Generate_MpicDepth(matchedpixel, transformedDepthFrame, (512, 512),
                                                                     (1944, 2592))
        mpic_8bit = self.mpic8bitImage(mpic_img)
        # mpic_3channel = cv2.cvtColor(mpic_8bit.astype(np.uint8), cv2.COLOR_GRAY2RGB)
        # print('type of',mpic_8bit.dtype,mpic_8bit)

        # cv2.imwrite("images\\mpic_img_" + str(framenumber)+".png", mpic_8bit)
        # cv2.imwrite("images\\depth_img_"+str(framenumber)+".png",kd_img)
        # transformedDepthFrame_8bit = (((transformedDepthFrame - transformedDepthFrame.min()) / (transformedDepthFrame.max() - transformedDepthFrame.min())) * 255).astype(np.uint8)
        # # transformedDepthFrame_8bit = transformedDepthFrame.astype(np.uint8)
        # # transformedDepthFrame_8bit = kd_img.astype(np.uint8)
        # print("the min and max of 8bit is",transformedDepthFrame_8bit.min(), transformedDepthFrame_8bit.max())
        # # color_transfordepth = cv2.cvtColor(transformedDepthFrame.astype(np.uint8),cv2.COLOR_GRAY2RGB)
        # cmap = plt.get_cmap('jet')


        # depth_colored = cmap(transformedDepthFrame_8bit)

        # print("min and max of kd_depth ",kd_img.min(),kd_img.max())
        # depth_colored = cmap(transformedDepthFrame_8bit)
        # mpic_3channel = cv2.resize(mpic_3channel, (int(2592/3.7), int(1944/3.7)))
        # x = np.zeros(mpic_3channel.shape)
        # x[:512,:512,:3] = depth_colored[:,:,:3]
        # x= (x*255).astype(np.uint8)
        # con_cat_img = np.concatenate((mpic_3channel, x),axis=1)
        # print("the pixel values are of depth colored", depth_colored)
        # cv2.imwrite("images\\depth_img_" + str(framenumber) + ".png", con_cat_img)

        # plt.imsave("images\\transformed_side_by_side_mpic_depth" + str(framenumber) + ".png",con_cat_img)
        # colored_depth_image = ((depth_colored)*255).astype(np.uint8)
        # cv2.imwrite("images\\transformed_depth_frame" + str(framenumber) + ".png", transformedDepthFrame_8bit)

        # cv2.imwrite("images\\transformed_depth_frame_color" + str(framenumber) + ".png", colored_depth_image)
        contours = self.findContours(transformedDepthFrame)
        filtered_contours = self.filteredContour(contours)
        tfFilteredContours = self.transformFilteredContours(filtered_contours, matchedpixel, (512, 512))
        contour_SuperimposedImage = cv2.cvtColor(mpic_8bit, cv2.COLOR_GRAY2RGB)
        cv2.drawContours(contour_SuperimposedImage, tfFilteredContours, -1, (0, 255, 0), 3)
        final_img = cv2.addWeighted(contour_SuperimposedImage, 0.3, coloredMpicDepth_SuperimposedImage, 0.7, 0)
        return final_img

    def add_frame_to_video(self, image):
        self.video.write(image)

    def release_video(self):
        self.video.release()

