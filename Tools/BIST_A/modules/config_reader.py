import os
import glob
import configparser

class Configuration:
    def __init__(self, file_name):
        self.config = configparser.ConfigParser()
        self.config.read(file_name)

    def get_no_of_threads(self):
        no_of_threads = self.config['system_settings']['no_of_threads']
        if not no_of_threads.isdigit():
            print("INVALID CONFIG : Invalid no_of_threads in config file. no_of_threads has to be a number!")
            return False, -1
        no_of_threads = int(no_of_threads)
        if no_of_threads <= 0:
            print("INVALID CONFIG : Invalid no_of_threads in config file. It has to be > 1. Setting it to 4 (default setting)!")
            return False, -1
        return True, no_of_threads

    def get_video_input_directory(self):
        video_dir = self.config['system_settings']['videos_path']
        if not os.path.exists(video_dir):
            print("INVALID CONFIG : Invalid videos_path in config file." + video_dir + " does not exist. Please check if the path exists!")
            return False, ''
        else:
            bin_dirs = glob.glob(os.path.join(video_dir, '*', "Binary"))
            if len(bin_dirs) == 0:
                print("INVALID CONFIG : Invalid videos_path in config file. No valid recordings found in the directory {}".format(video_dir))
                return False, ''
            return True, video_dir

    def get_video_output_directory(self):
        video_dir = self.config['system_settings']['output_path']
        if not os.path.exists(video_dir):
            print("INVALID CONFIG : Invalid output_path in config file." + video_dir + " does not exist.")
            return False, ''
        else:
            return True, video_dir

    def get_generate_only_tagged_frames(self):
        flag = self.config['video_settings']['generate_only_tagged_frames']
        if flag.strip() != "True" and flag.strip() != "False":
            print("INVALID CONFIG : Invalid generate_only_tagged_frames in config file. Allowed Values are 'True' or 'False'.")
            return False, False
        return True, eval(flag)

    def get_image_scale(self):
        img_scale = self.config['video_settings']['image_scale']
        if not img_scale.isdigit():
            print("INVALID CONFIG : Invalid image_scale in config file. image_scale has to be one of the following numbers [1,2,4,8].")
            return False, -1
        img_scale = int(img_scale)
        if img_scale not in [1,2,4,8]:
            print("INVALID CONFIG : Invalid image_scale in config file. It has to be one of the following numbers [1,2,4,8].")
            return False, -1
        return True, img_scale

    def get_draw_fiducial_points(self):
        flag = self.config['video_settings']['draw_fiducial_points']
        if flag.strip() != "True" and flag != "False":
            print("INVALID CONFIG : Invalid draw_fiducial_points in config file. Allowed Values are 'True' or 'False'.")
            return False, False
        return True, eval(flag)

    def get_draw_face_mesh(self):
        flag = self.config['video_settings']['draw_face_mesh']
        if flag.strip() != "True" and flag != "False":
            print("INVALID CONFIG : Invalid draw_face_mesh in config file. Allowed Values are 'True' or 'False'.")
            return False, False
        return True, eval(flag)

    def get_draw_optitrack_markers(self):
        flag = self.config['video_settings']['draw_optitrack_markers']
        if flag.strip() != "True" and flag != "False":
            print("INVALID CONFIG : Invalid draw_optitrack_markers in config file. Allowed Values are 'True' or 'False'.")
            return False, False
        return True, eval(flag)

    def get_generate_validation_report(self):
        flag = self.config['video_settings']['generate_validation_report']
        if flag.strip() != "True" and flag != "False":
            print("INVALID CONFIG : Invalid generate_validation_report in config file. Allowed Values are 'True' or 'False'.")
            return False, False
        return True, eval(flag)

    def get_generate_video(self):
        flag = self.config['video_settings']['generate_video']
        if flag.strip() != "True" and flag != "False":
            print("INVALID CONFIG : Invalid generate_video in config file. Allowed Values are 'True' or 'False'.")
            return False, False
        return True, eval(flag)

    def get_generate_depth_video(self):
        flag = self.config['video_settings']['generate_depth_video']
        if flag.strip() != "True" and flag != "False":
            print("INVALID CONFIG : Invalid generate_depth_video in config file. Allowed Values are 'True' or 'False'.")
            return False, False
        return True, eval(flag)

    def get_synced_frame_samplr(self):
        synced_frame_samplr = self.config['video_settings']['synced_frame_samplr']
        if not synced_frame_samplr.isdigit():
            print(
                "INVALID CONFIG : Invalid synced_frame_samplr in config file. synced_frame_samplr has to be a number!")
            return False, -1
        synced_frame_samplr = int(synced_frame_samplr)
        if synced_frame_samplr <= 0:
            print(
                "INVALID CONFIG : Invalid synced_frame_samplr in config file. It has to be >= 1. Setting it to 1 ("
                "default setting)!")
            return False, -1
        # synced_frame_samplr = '15'
        return True, synced_frame_samplr

    def get_df_only_video(self):
        flag = self.config['video_settings']['only_viewer_3d_data']
        if flag.strip() != "True" and flag != "False":
            print("INVALID CONFIG : Invalid generate_video in config file. Allowed Values are 'True' or 'False'.")
            return False, False
        return True, eval(flag)


    def get_videos_to_process(self):
        videos = [x.strip() for x in self.config['video_settings']['videos_to_process'].split('\n')]
        return True, videos



