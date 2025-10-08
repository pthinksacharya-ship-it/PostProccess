system_validation_criteria = dict(MPIC_System_Validation_criteria=[dict(reprojection_error_threshold=0.50)],
                                  OptiTrack_System_Validation_criteria=[dict(reprojection_error_threshold=0.50)],
                                  Kinect_System_Validation_criteria=[dict(reprojection_error_threshold=0.50)],
                                  Intel_System_Validation_criteria=[dict(reprojection_error_threshold=0.50)])


fps_validation_criteria = dict(MPIC_FPS_Validation_criteria=[dict(fps_bound=(52, 56), fps_threshold_pct=5)],
                               OptiTrack_FPS_Validation_criteria=[dict(fps_bound=(90, 126), fps_threshold_pct=5)],
                               SmartEye_FPS_Validation_criteria=[dict(fps_bound=(58, 62), fps_threshold_pct=5)],
                               Kinect_FPS_Validation_criteria=[dict(fps_bound=(28, 32), fps_threshold_pct=5)])


timesync_validation_criteria = dict(MPIC_OT_Timesync_Validation_criteria=[dict(timesync_bound=(-1/108, 1/108), timesync__threshold_pct=5)],
                                    MPIC_SME_Timesync_Validation_criteria=[dict(timesync_bound=(-1/120, 1/120), timesync__threshold_pct=5)],
                                    KINECT_MPIC_Timesync_Validation_criteria=[dict(timesync_bound=(-1/54, 1/54),timesync__threshold_pct=5)])


frame_consistency_validation_criteria = dict(MPIC_Frame_Consistency_Validation_criteria=[dict(consistency_bound=(16.5, 20.5), frame_drop_threshold_pct=5, sequence_drop_threshold_pct=5, nonuniform_trigger_threshold_pct=5)],
                                             OptiTrack_Frame_Consistency_Validation_criteria=[dict(consistency_bound=(6.33, 10.33),frame_drop_threshold_pct=5,nonuniform_trigger_threshold_pct=10)],
                                             Kinect_Frame_Consistency_Validation_criteria=[dict(consistency_bound=(-1/30, 1/30),frame_drop_threshold_pct=5,nonuniform_trigger_threshold_pct=5)])
                                             
optitrack_head_orientation_criteria = dict(Optitrack_HO_toggle_Validation_criteria=[dict(flip_three_axes_threshold=(52, 56, 53), flip_two_axes_threshold=150, toggle_threshold_pct = 5)],
                                           Optitrack_HO_RB_untracked_Validation_criteria=[dict(rigidbody_untracked_threshold_pct=5)])

optitrack_head_position_criteria = dict(Optitrack_HP_transition_Validation_criteria=[dict(distance_threshold=0.005, transition_threshold_pct = 5)])