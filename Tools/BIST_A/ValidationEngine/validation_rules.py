import Tools.BIST_A.ValidationEngine.validation_criteria as validation_criteria

class rules:
    def __init__(self, validation_result, data):
        self.validation_result = validation_result
        self.data = data
        self.smarteye_connection_status = int(data['system_validation_info']['Validation']['ConnectionStatus']['SME']['Status'])

    def get_validation_criteria(self):

        # System Validation Criteria
        self.MPIC_System_Validation_criteria_reprojection_error_threshold = validation_criteria.system_validation_criteria['MPIC_System_Validation_criteria'][0]['reprojection_error_threshold']
        self.OptiTrack_System_Validation_criteria_reprojection_error_threshold = validation_criteria.system_validation_criteria['OptiTrack_System_Validation_criteria'][0]['reprojection_error_threshold']
        self.Kinect_System_Validation_criteria_reprojection_error_threshold = validation_criteria.system_validation_criteria['Kinect_System_Validation_criteria'][0]['reprojection_error_threshold']
        self.Intel_System_Validation_criteria_reprojection_error_threshold = validation_criteria.system_validation_criteria['Intel_System_Validation_criteria'][0]['reprojection_error_threshold']


        # FPS Validation Criteria
        self.MPIC_FPS_Validation_criteria_fps_bound = validation_criteria.fps_validation_criteria['MPIC_FPS_Validation_criteria'][0]['fps_bound']
        self.MPIC_FPS_Validation_criteria_fps_threshold_pct = validation_criteria.fps_validation_criteria['MPIC_FPS_Validation_criteria'][0]['fps_threshold_pct']

        self.OptiTrack_FPS_Validation_criteria_fps_bound = validation_criteria.fps_validation_criteria['OptiTrack_FPS_Validation_criteria'][0]['fps_bound']
        self.OptiTrack_FPS_Validation_criteria_fps_threshold_pct = validation_criteria.fps_validation_criteria['OptiTrack_FPS_Validation_criteria'][0]['fps_threshold_pct']

        self.SmartEye_FPS_Validation_criteria_fps_bound = validation_criteria.fps_validation_criteria['SmartEye_FPS_Validation_criteria'][0]['fps_bound']
        self.SmartEye_FPS_Validation_criteria_fps_threshold_pct = validation_criteria.fps_validation_criteria['SmartEye_FPS_Validation_criteria'][0]['fps_threshold_pct']

        self.Kinect_FPS_Validation_criteria_fps_bound = validation_criteria.fps_validation_criteria['Kinect_FPS_Validation_criteria'][0]['fps_bound']
        self.Kinect_FPS_Validation_criteria_fps_threshold_pct = validation_criteria.fps_validation_criteria['Kinect_FPS_Validation_criteria'][0]['fps_threshold_pct']

        # Time Sync Validation Criteria
        self.MPIC_OT_Timesync_Validation_criteria_timesync_bound = validation_criteria.timesync_validation_criteria['MPIC_OT_Timesync_Validation_criteria'][0]['timesync_bound']
        self.MPIC_SME_Timesync_Validation_criteria_timesync_bound = validation_criteria.timesync_validation_criteria['MPIC_SME_Timesync_Validation_criteria'][0]['timesync_bound']
        self.MPIC_OT_Timesync_Validation_criteria_outOfBounds_threshold_pct = validation_criteria.timesync_validation_criteria['MPIC_OT_Timesync_Validation_criteria'][0]['timesync__threshold_pct']
        self.MPIC_SME_Timesync_Validation_criteria_outOfBounds_threshold_pct = validation_criteria.timesync_validation_criteria['MPIC_SME_Timesync_Validation_criteria'][0]['timesync__threshold_pct']
        self.KINECT_MPIC_Timesync_Validation_criteria_timesync_bound = validation_criteria.timesync_validation_criteria['KINECT_MPIC_Timesync_Validation_criteria'][0]['timesync_bound']
        self.KINECT_MPIC_Timesync_Validation_criteria_outOfBounds_threshold_pct = validation_criteria.timesync_validation_criteria['KINECT_MPIC_Timesync_Validation_criteria'][0]['timesync__threshold_pct']

        # Frame Consistency Validation Criteria
        self.MPIC_Frame_Consistency_Validation_criteria_consistency_bound = \
        validation_criteria.frame_consistency_validation_criteria['MPIC_Frame_Consistency_Validation_criteria'][0][
            'consistency_bound']
        self.OptiTrack_Frame_Consistency_Validation_criteria_consistency_bound = \
        validation_criteria.frame_consistency_validation_criteria['OptiTrack_Frame_Consistency_Validation_criteria'][0][
            'consistency_bound']
        self.Kinect_Frame_Consistency_Validation_criteria_consistency_bound = \
        validation_criteria.frame_consistency_validation_criteria['Kinect_Frame_Consistency_Validation_criteria'][0][
            'consistency_bound']

        self.MPIC_Frame_Consistency_Validation_criteria_framedrop_threshold_pct = \
            validation_criteria.frame_consistency_validation_criteria['MPIC_Frame_Consistency_Validation_criteria'][0][
                'frame_drop_threshold_pct']
        self.MPIC_Frame_Consistency_Validation_criteria_sequencedrop_threshold_pct = \
            validation_criteria.frame_consistency_validation_criteria['MPIC_Frame_Consistency_Validation_criteria'][0][
                'sequence_drop_threshold_pct']
        self.MPIC_Frame_Consistency_Validation_criteria_nonuniform_trigger_threshold_pct = \
            validation_criteria.frame_consistency_validation_criteria['MPIC_Frame_Consistency_Validation_criteria'][0][
                'nonuniform_trigger_threshold_pct']
        self.OptiTrack_Frame_Consistency_Validation_criteria_framedrop_threshold_pct = \
            validation_criteria.frame_consistency_validation_criteria[
                'OptiTrack_Frame_Consistency_Validation_criteria'][0][
                'frame_drop_threshold_pct']
        self.OptiTrack_Frame_Consistency_Validation_criteria_nonuniform_trigger_threshold_pct = \
            validation_criteria.frame_consistency_validation_criteria[
                'OptiTrack_Frame_Consistency_Validation_criteria'][0][
                'nonuniform_trigger_threshold_pct']
        self.Kinect_Frame_Consistency_Validation_criteria_framedrop_threshold_pct = \
            validation_criteria.frame_consistency_validation_criteria['Kinect_Frame_Consistency_Validation_criteria'][
                0][
                'frame_drop_threshold_pct']
        self.Kinect_Frame_Consistency_Validation_criteria_nonuniform_trigger_threshold_pct = \
            validation_criteria.frame_consistency_validation_criteria['Kinect_Frame_Consistency_Validation_criteria'][
                0][
                'nonuniform_trigger_threshold_pct']
        # Optitrack Ground Truth Validation Criteria
        self.OptiTrack_Head_Orientation_Validation_criteria_RigidBody_Untracked_pct = validation_criteria.optitrack_head_orientation_criteria['Optitrack_HO_RB_untracked_Validation_criteria'][0]['rigidbody_untracked_threshold_pct']
        self.OptiTrack_Head_Orientation_Validation_criteria_RigidBody_orientation_toggle_pct = validation_criteria.optitrack_head_orientation_criteria['Optitrack_HO_toggle_Validation_criteria'][0]['toggle_threshold_pct']
        self.OptiTrack_Head_Position_Validation_criteria_RigidBody_position_transition_pct = validation_criteria.optitrack_head_position_criteria['Optitrack_HP_transition_Validation_criteria'][0]['transition_threshold_pct']

    def apply_system_validation_rules(self):

        # MPIC
        try:
            if not self.validation_result['SystemValidation']['MPIC_System_validation']['System_Connection_and_Stability']['error']:
                if self.validation_result['SystemValidation']['MPIC_System_validation']['System_Connection_and_Stability']['mpic_conn_status']:
                    if float(self.validation_result['SystemValidation']['MPIC_System_validation']['System_Connection_and_Stability'][
                        'mpic_reprojection_status']) <= self.MPIC_System_Validation_criteria_reprojection_error_threshold:
                        self.validation_result['SystemValidation']['MPIC_System_validation']['System_Connection_and_Stability']['validation_status'] = 'PASS'
                    else:
                        self.validation_result['SystemValidation']['MPIC_System_validation']['System_Connection_and_Stability']['validation_status'] = 'FAIL'
                else:
                    self.validation_result['SystemValidation']['MPIC_System_validation']['System_Connection_and_Stability']['validation_status'] = 'NOT APPLICABLE'
            else:
                self.validation_result['SystemValidation']['MPIC_System_validation']['System_Connection_and_Stability'][
                    'validation_status'] = 'ERROR_IN_VALIDATION_CALCULATION'
        except Exception as err:
            self.validation_result['SystemValidation']['MPIC_System_validation']['System_Connection_and_Stability']['validation_status'] = 'ERROR_IN_VALIDATION_CHECK'

        # OptiTrack
        try:
            if not self.validation_result['SystemValidation']['OptiTrack_System_validation']['System_Connection_and_Stability']['error']:

                if self.validation_result['SystemValidation']['OptiTrack_System_validation']['System_Connection_and_Stability']['OptiTrack_conn_status']:
                    if float(self.validation_result['SystemValidation']['OptiTrack_System_validation']['System_Connection_and_Stability'][
                        'OptiTrack_reprojection_status']) <= self.OptiTrack_System_Validation_criteria_reprojection_error_threshold:
                        self.validation_result['SystemValidation']['OptiTrack_System_validation']['System_Connection_and_Stability']['validation_status'] = 'PASS'
                    else:
                        self.validation_result['SystemValidation']['OptiTrack_System_validation']['System_Connection_and_Stability']['validation_status'] = 'FAIL'
                else:
                    self.validation_result['SystemValidation']['OptiTrack_System_validation']['System_Connection_and_Stability']['validation_status'] = 'NOT APPLICABLE'
            else:
                self.validation_result['SystemValidation']['OptiTrack_System_validation']['System_Connection_and_Stability'][
                    'validation_status'] = 'ERROR_IN_VALIDATION_CALCULATION'
        except Exception as err:
            self.validation_result['SystemValidation']['OptiTrack_System_validation']['System_Connection_and_Stability']['validation_status'] = 'ERROR_IN_VALIDATION_CHECK'

        # Kinect
        try:
            if not self.validation_result['SystemValidation']['Kinect_System_validation']['System_Connection_and_Stability']['error']:
                if self.validation_result['SystemValidation']['Kinect_System_validation']['System_Connection_and_Stability']['Kinect_conn_status']:
                    if float(self.validation_result['SystemValidation']['Kinect_System_validation']['System_Connection_and_Stability'][
                        'Kinect_reprojection_status']) <= self.Kinect_System_Validation_criteria_reprojection_error_threshold:
                        self.validation_result['SystemValidation']['Kinect_System_validation']['System_Connection_and_Stability']['validation_status'] = 'PASS'
                    else:
                        self.validation_result['SystemValidation']['Kinect_System_validation']['System_Connection_and_Stability']['validation_status'] = 'FAIL'
                else:
                    self.validation_result['SystemValidation']['Kinect_System_validation']['System_Connection_and_Stability']['validation_status'] = 'NOT APPLICABLE'
            else:
                self.validation_result['SystemValidation']['Kinect_System_validation'][
                    'System_Connection_and_Stability'][
                    'validation_status'] = 'ERROR_IN_VALIDATION_CALCULATION'
        except Exception as err:
            self.validation_result['SystemValidation']['Kinect_System_validation']['System_Connection_and_Stability']['validation_status'] = 'ERROR_IN_VALIDATION_CHECK'

        # Intel
        try:
            if not self.validation_result['SystemValidation']['Intel_System_validation']['System_Connection_and_Stability']['error']:
                if self.validation_result['SystemValidation']['Intel_System_validation']['System_Connection_and_Stability']['Intel_conn_status']:
                    if float(self.validation_result['SystemValidation']['Intel_System_validation']['System_Connection_and_Stability']['Intel_reprojection_status']) <= self.Intel_System_Validation_criteria_reprojection_error_threshold:
                        self.validation_result['SystemValidation']['Intel_System_validation']['System_Connection_and_Stability']['validation_status'] = 'PASS'
                    else:
                        self.validation_result['SystemValidation']['Intel_System_validation']['System_Connection_and_Stability']['validation_status'] = 'FAIL'
                else:
                    self.validation_result['SystemValidation']['Intel_System_validation'][
                        'System_Connection_and_Stability']['validation_status'] = 'NOT APPLICABLE'
            else:
                self.validation_result['SystemValidation']['Intel_System_validation'][
                    'System_Connection_and_Stability'][
                    'validation_status'] = 'ERROR_IN_VALIDATION_CALCULATION'
        except Exception as err:
            self.validation_result['SystemValidation']['Intel_System_validation']['System_Connection_and_Stability']['validation_status'] = 'ERROR_IN_VALIDATION_CHECK'

        return self.validation_result

    def apply_fps_validation_rules(self):

        # MPIC
        if self.validation_result['SystemValidation']['MPIC_System_validation']['System_Connection_and_Stability']['mpic_conn_status']:
            try:
                if not self.validation_result['FPSValidation']['MPIC_FPS_Validation']['FPS_OUT_OF_BOUNDS']['error']:

                    if float(self.validation_result['FPSValidation']['MPIC_FPS_Validation']['FPS_OUT_OF_BOUNDS']['pct_out_of_bounds_fps']) <= self.MPIC_FPS_Validation_criteria_fps_threshold_pct:
                        self.validation_result['FPSValidation']['MPIC_FPS_Validation']['FPS_OUT_OF_BOUNDS']['validation_status'] = 'PASS'
                    else:
                        self.validation_result['FPSValidation']['MPIC_FPS_Validation']['FPS_OUT_OF_BOUNDS']['validation_status'] = 'FAIL'
                else:
                    self.validation_result['FPSValidation']['MPIC_FPS_Validation']['FPS_OUT_OF_BOUNDS']['validation_status'] = 'ERROR_IN_VALIDATION_CALCULATION'

            except Exception as err:
                self.validation_result['FPSValidation']['MPIC_FPS_Validation']['FPS_OUT_OF_BOUNDS']['validation_status'] = 'ERROR_IN_VALIDATION_CHECK'
        # else:
        #     self.validation_result['FPSValidation'].update({'MPIC_FPS_Validation' : {'FPS_OUT_OF_BOUNDS' : {'pct_out_of_bounds_fps' : 'NOT APPLICABLE',
        #                                                                                                     'count_out_of_bounds_fps' : 'NOT APPLICABLE',
        #                                                                                                     'validation_status' : 'NOT APPLICABLE',
        #                                                                                                     'plot' : '<div>NOT APPLICABLE</div>'
        #                                                                                                     }}})

        # Optitrack
        if self.validation_result['SystemValidation']['OptiTrack_System_validation']['System_Connection_and_Stability']['OptiTrack_conn_status']:
            try:
                if not self.validation_result['FPSValidation']['OPTITRACK_FPS_Validation']['FPS_OUT_OF_BOUNDS']['error']:

                    if float(self.validation_result['FPSValidation']['OPTITRACK_FPS_Validation']['FPS_OUT_OF_BOUNDS']['pct_out_of_bounds_fps']) <= self.OptiTrack_FPS_Validation_criteria_fps_threshold_pct:
                        self.validation_result['FPSValidation']['OPTITRACK_FPS_Validation']['FPS_OUT_OF_BOUNDS']['validation_status'] = 'PASS'
                    else:
                        self.validation_result['FPSValidation']['OPTITRACK_FPS_Validation']['FPS_OUT_OF_BOUNDS']['validation_status'] = 'FAIL'
                else:
                    self.validation_result['FPSValidation']['OPTITRACK_FPS_Validation']['FPS_OUT_OF_BOUNDS']['validation_status'] = 'ERROR_IN_VALIDATION_CALCULATION'

            except Exception as err:
                self.validation_result['FPSValidation']['OPTITRACK_FPS_Validation']['FPS_OUT_OF_BOUNDS']['validation_status'] = 'ERROR_IN_VALIDATION_CHECK'

        # else:
        #     self.validation_result['FPSValidation'].update({'OPTITRACK_FPS_Validation' : {'FPS_OUT_OF_BOUNDS': {'validation_status' : 'NOT APPLICABLE'}}})
        #     self.validation_result['FPSValidation'].update({'OPTITRACK_FPS_Validation' : {'FPS_OUT_OF_BOUNDS': {'plot' : '<div>NOT APPLICABLE</div>'}}})
        #     self.validation_result['FPSValidation'].update({'OPTITRACK_FPS_Validation': {'FPS_OUT_OF_BOUNDS': {'pct_out_of_bounds_fps': 'NOT APPLICABLE',
        #                                                                                                        'count_out_of_bounds_fps': 'NOT APPLICABLE',
        #                                                                                                        'validation_status': 'NOT APPLICABLE',
        #                                                                                                        'plot': '<div>NOT APPLICABLE</div>'
        #                                                                                                        }}})

        # SMARTEYE
        if self.validation_result['SystemValidation']['SmartEye_System_validation']['System_Connection_and_Stability']['SmartEye_conn_status']:
            try:
                if not self.validation_result['FPSValidation']['SMARTEYE_FPS_Validation']['FPS_OUT_OF_BOUNDS']['error']:

                    if float(self.validation_result['FPSValidation']['SMARTEYE_FPS_Validation']['FPS_OUT_OF_BOUNDS']['pct_out_of_bounds_fps']) <= self.SmartEye_FPS_Validation_criteria_fps_threshold_pct:
                        self.validation_result['FPSValidation']['SMARTEYE_FPS_Validation']['FPS_OUT_OF_BOUNDS']['validation_status'] = 'PASS'
                    else:
                        self.validation_result['FPSValidation']['SMARTEYE_FPS_Validation']['FPS_OUT_OF_BOUNDS']['validation_status'] = 'FAIL'
                else:
                    self.validation_result['FPSValidation']['SMARTEYE_FPS_Validation']['FPS_OUT_OF_BOUNDS']['validation_status'] = 'ERROR_IN_VALIDATION_CALCULATION'

            except Exception as err:
                self.validation_result['FPSValidation']['SMARTEYE_FPS_Validation']['FPS_OUT_OF_BOUNDS']['validation_status'] = 'ERROR_IN_VALIDATION_CHECK'
        # else:
        #     self.validation_result['FPSValidation'].update({'SMARTEYE_FPS_Validation' : {'FPS_OUT_OF_BOUNDS' : {'pct_out_of_bounds_fps' : 'NOT APPLICABLE',
        #                                                                                                     'count_out_of_bounds_fps' : 'NOT APPLICABLE',
        #                                                                                                     'validation_status' : 'NOT APPLICABLE',
        #                                                                                                     'plot' : '<div>NOT APPLICABLE</div>'
        #                                                                                                     }}})


        # Kinect
        if self.validation_result['SystemValidation']['Kinect_System_validation']['System_Connection_and_Stability']['Kinect_conn_status']:
            try:
                if not self.validation_result['FPSValidation']['KINECT_FPS_Validation']['FPS_OUT_OF_BOUNDS']['error']:
                    if float(self.validation_result['FPSValidation']['KINECT_FPS_Validation']['FPS_OUT_OF_BOUNDS']['pct_out_of_bounds_fps']) <= self.Kinect_FPS_Validation_criteria_fps_threshold_pct:
                        self.validation_result['FPSValidation']['KINECT_FPS_Validation']['FPS_OUT_OF_BOUNDS']['validation_status'] = 'PASS'
                    else:
                        self.validation_result['FPSValidation']['KINECT_FPS_Validation']['FPS_OUT_OF_BOUNDS']['validation_status'] = 'FAIL'
                else:
                    self.validation_result['FPSValidation']['KINECT_FPS_Validation']['FPS_OUT_OF_BOUNDS']['validation_status'] = 'ERROR_IN_VALIDATION_CALCULATION'

            except Exception as err:
                self.validation_result['FPSValidation']['KINECT_FPS_Validation']['FPS_OUT_OF_BOUNDS']['validation_status'] = 'ERROR_IN_VALIDATION_CHECK'
        # else:
        #     self.validation_result['FPSValidation'].update({'KINECT_FPS_Validation' : {'FPS_OUT_OF_BOUNDS' : {'pct_out_of_bounds_fps' : 'NOT APPLICABLE',
        #                                                                                                     'count_out_of_bounds_fps' : 'NOT APPLICABLE',
        #                                                                                                     'validation_status' : 'NOT APPLICABLE',
        #                                                                                                     'plot' : '<div>NOT APPLICABLE</div>'
        #                                                                                                     }}})

        return self.validation_result

    def apply_timesync_validation_rules(self, validation_rules_for_tagged_data):
        # MPIC OPTITRACK
        if self.validation_result['SystemValidation']['OptiTrack_System_validation']['System_Connection_and_Stability']['OptiTrack_conn_status']:
            try:
                if not self.validation_result['TimeSyncValidation']['MPIC_OT_Timesync_Validation']['Timesync_OUT_OF_BOUNDS']['error']:
                    if float(self.validation_result['TimeSyncValidation']['MPIC_OT_Timesync_Validation']['Timesync_OUT_OF_BOUNDS'][
                                 'pct_out_of_bounds_mpic_ot_sync']) <= self.MPIC_OT_Timesync_Validation_criteria_outOfBounds_threshold_pct:
                        self.validation_result['TimeSyncValidation']['MPIC_OT_Timesync_Validation']['Timesync_OUT_OF_BOUNDS']['validation_status'] = 'PASS'
                    else:
                        self.validation_result['TimeSyncValidation']['MPIC_OT_Timesync_Validation']['Timesync_OUT_OF_BOUNDS']['validation_status'] = 'FAIL'
                else:
                    self.validation_result['TimeSyncValidation']['MPIC_OT_Timesync_Validation']['Timesync_OUT_OF_BOUNDS']['validation_status'] = 'ERROR_IN_VALIDATION_CALCULATION'
            except Exception as err:
                self.validation_result['TimeSyncValidation']['MPIC_OT_Timesync_Validation']['Timesync_OUT_OF_BOUNDS']['validation_status'] = 'ERROR_IN_VALIDATION_CHECK'
        # else:
        #     self.validation_result['TimeSyncValidation']['MPIC_OT_Timesync_Validation'][
        #         'Timesync_OUT_OF_BOUNDS']['validation_status'] = 'NOT APPLICABLE'

        #MPIC OPTITRACK TAGGED
            if validation_rules_for_tagged_data:
                try:
                    if not self.validation_result['TimeSyncValidation']['MPIC_OT_Timesync_Validation_tagged']['Timesync_OUT_OF_BOUNDS']['error']:
                        if float(self.validation_result['TimeSyncValidation']['MPIC_OT_Timesync_Validation_tagged']['Timesync_OUT_OF_BOUNDS'][
                                     'pct_out_of_bounds_mpic_ot_sync']) <= self.MPIC_OT_Timesync_Validation_criteria_outOfBounds_threshold_pct:
                            self.validation_result['TimeSyncValidation']['MPIC_OT_Timesync_Validation_tagged']['Timesync_OUT_OF_BOUNDS']['validation_status'] = 'PASS'
                        else:
                            self.validation_result['TimeSyncValidation']['MPIC_OT_Timesync_Validation_tagged']['Timesync_OUT_OF_BOUNDS']['validation_status'] = 'FAIL'
                    else:
                        self.validation_result['TimeSyncValidation']['MPIC_OT_Timesync_Validation_tagged']['Timesync_OUT_OF_BOUNDS']['validation_status'] = 'ERROR_IN_VALIDATION_CALCULATION'
                except Exception as err:
                    self.validation_result['TimeSyncValidation']['MPIC_OT_Timesync_Validation_tagged']['Timesync_OUT_OF_BOUNDS'][
                        'validation_status'] = 'ERROR_IN_VALIDATION_CHECK'

        # MPIC SME
        if self.smarteye_connection_status:
            try:
                if not self.validation_result['TimeSyncValidation']['MPIC_SME_Timesync_Validation']['Timesync_OUT_OF_BOUNDS']['error']:
                    if float(self.validation_result['TimeSyncValidation']['MPIC_SME_Timesync_Validation']['Timesync_OUT_OF_BOUNDS'][
                                 'pct_out_of_bounds_mpic_sme_sync']) <= self.MPIC_SME_Timesync_Validation_criteria_outOfBounds_threshold_pct:
                        self.validation_result['TimeSyncValidation']['MPIC_SME_Timesync_Validation'][
                            'Timesync_OUT_OF_BOUNDS']['validation_status'] = 'PASS'
                    else:
                        self.validation_result['TimeSyncValidation']['MPIC_SME_Timesync_Validation'][
                            'Timesync_OUT_OF_BOUNDS']['validation_status'] = 'FAIL'
                else:
                    self.validation_result['TimeSyncValidation']['MPIC_SME_Timesync_Validation']['Timesync_OUT_OF_BOUNDS']['validation_status'] = 'ERROR_IN_VALIDATION_CALCULATION'
            except Exception as err:
                self.validation_result['TimeSyncValidation']['MPIC_SME_Timesync_Validation']['Timesync_OUT_OF_BOUNDS']['validation_status'] = 'ERROR_IN_VALIDATION_CHECK'
        # else:
        #     self.validation_result['TimeSyncValidation']['MPIC_SME_Timesync_Validation'][
        #         'Timesync_OUT_OF_BOUNDS']['validation_status'] = 'NOT APPLICABLE'
        #return self.validation_result

        #MPIC SME TAGGED
            if validation_rules_for_tagged_data:
                try:
                    if not self.validation_result['TimeSyncValidation']['MPIC_SME_Timesync_Validation_tagged']['Timesync_OUT_OF_BOUNDS']['error']:
                        if float(self.validation_result['TimeSyncValidation']['MPIC_SME_Timesync_Validation_tagged']['Timesync_OUT_OF_BOUNDS'][
                                     'pct_out_of_bounds_mpic_sme_sync']) <= self.MPIC_SME_Timesync_Validation_criteria_outOfBounds_threshold_pct:
                            self.validation_result['TimeSyncValidation']['MPIC_SME_Timesync_Validation_tagged']['Timesync_OUT_OF_BOUNDS']['validation_status'] = 'PASS'
                        else:
                            self.validation_result['TimeSyncValidation']['MPIC_SME_Timesync_Validation_tagged']['Timesync_OUT_OF_BOUNDS']['validation_status'] = 'FAIL'
                    else:
                        self.validation_result['TimeSyncValidation']['MPIC_SME_Timesync_Validation_tagged']['Timesync_OUT_OF_BOUNDS']['validation_status'] = 'ERROR_IN_VALIDATION_CALCULATION'
                except Exception as err:
                    self.validation_result['TimeSyncValidation']['MPIC_SME_Timesync_Validation_tagged']['Timesync_OUT_OF_BOUNDS']['validation_status'] = 'ERROR_IN_VALIDATION_CHECK'

    #MPIC Kinect
        if self.validation_result['SystemValidation']['Kinect_System_validation']['System_Connection_and_Stability']['Kinect_conn_status']:
            try:
                if not self.validation_result['TimeSyncValidation']['MPIC_KINECT_Timesync_Validation']['Timesync_OUT_OF_BOUNDS']['error']:
                    if float(self.validation_result['TimeSyncValidation']['MPIC_KINECT_Timesync_Validation']['Timesync_OUT_OF_BOUNDS']['pct_out_of_bounds_mpic_kinect_sync']) <= self.KINECT_MPIC_Timesync_Validation_criteria_outOfBounds_threshold_pct:
                        self.validation_result['TimeSyncValidation']['MPIC_KINECT_Timesync_Validation'][
                            'Timesync_OUT_OF_BOUNDS']['validation_status'] = 'PASS'
                    else:
                        self.validation_result['TimeSyncValidation']['MPIC_KINECT_Timesync_Validation'][
                            'Timesync_OUT_OF_BOUNDS']['validation_status'] = 'FAIL'
                else:
                    self.validation_result['TimeSyncValidation']['MPIC_KINECT_Timesync_Validation']['Timesync_OUT_OF_BOUNDS'][
                        'validation_status'] = 'ERROR_IN_VALIDATION_CALCULATION'
            except Exception as err:
                self.validation_result['TimeSyncValidation']['MPIC_KINECT_Timesync_Validation']['Timesync_OUT_OF_BOUNDS'][
                    'validation_status'] = 'ERROR_IN_VALIDATION_CHECK'
        # else:
        #     self.validation_result['TimeSyncValidation']['MPIC_SME_Timesync_Validation'][
        #         'Timesync_OUT_OF_BOUNDS']['validation_status'] = 'NOT APPLICABLE'
        #return self.validation_result

    def apply_optitrack_validation_rules(self):
        # OPTITRACK HO Rigid body untracked
        if self.validation_result['SystemValidation']['OptiTrack_System_validation']['System_Connection_and_Stability'][
            'OptiTrack_conn_status']:
            try:
                if not self.validation_result['GroundTruthValidation']['OptitrackValidation']['HeadOrientation_Validation']['RigidBody_Tracking']['RigidBody_Untracked'][
                    'error']:
                    if float(self.validation_result['GroundTruthValidation']['OptitrackValidation']['HeadOrientation_Validation']['RigidBody_Tracking']['RigidBody_Untracked'][
                                 'pct_untracked_rigid_body']) <= self.OptiTrack_Head_Orientation_Validation_criteria_RigidBody_Untracked_pct:
                        self.validation_result['GroundTruthValidation']['OptitrackValidation']['HeadOrientation_Validation']['RigidBody_Tracking']['RigidBody_Untracked']['validation_status'] = 'PASS'
                    else:
                        self.validation_result['GroundTruthValidation']['OptitrackValidation']['HeadOrientation_Validation']['RigidBody_Tracking']['RigidBody_Untracked']['validation_status'] = 'FAIL'
                else:
                    self.validation_result['GroundTruthValidation']['OptitrackValidation']['HeadOrientation_Validation']['RigidBody_Tracking']['RigidBody_Untracked'][
                        'validation_status'] = 'ERROR_IN_VALIDATION_CALCULATION'
            except Exception as err:
                self.validation_result['GroundTruthValidation']['OptitrackValidation']['HeadOrientation_Validation']['RigidBody_Tracking']['RigidBody_Untracked'][
                    'validation_status'] = 'ERROR_IN_VALIDATION_CHECK'
            # Optitrack HO toggle
            try:
                if not self.validation_result['GroundTruthValidation']['OptitrackValidation']['HeadOrientation_Validation']['RigidBody_Orientation']['RigidBody_Orientation_Toggle'][
                    'error']:
                    if float(self.validation_result['GroundTruthValidation']['OptitrackValidation']['HeadOrientation_Validation']['RigidBody_Orientation']['RigidBody_Orientation_Toggle'][
                                 'pct_orientation_toggle']) <= self.OptiTrack_Head_Orientation_Validation_criteria_RigidBody_orientation_toggle_pct:
                        self.validation_result['GroundTruthValidation']['OptitrackValidation']['HeadOrientation_Validation']['RigidBody_Orientation']['RigidBody_Orientation_Toggle']['validation_status'] = 'PASS'
                    else:
                        self.validation_result['GroundTruthValidation']['OptitrackValidation']['HeadOrientation_Validation']['RigidBody_Orientation']['RigidBody_Orientation_Toggle']['validation_status'] = 'FAIL'
                else:
                    self.validation_result['GroundTruthValidation']['OptitrackValidation']['HeadOrientation_Validation']['RigidBody_Orientation']['RigidBody_Orientation_Toggle'][
                        'validation_status'] = 'ERROR_IN_VALIDATION_CALCULATION'
            except Exception as err:
                self.validation_result['GroundTruthValidation']['OptitrackValidation']['HeadOrientation_Validation']['RigidBody_Orientation']['RigidBody_Orientation_Toggle'][
                    'validation_status'] = 'ERROR_IN_VALIDATION_CHECK'
            # head position
            try:
                if not self.validation_result['GroundTruthValidation']['OptitrackValidation']['HeadPosition_Validation']['RigidBody_Tracking']['RigidBody_Untracked'][
                    'error']:
                    if float(self.validation_result['GroundTruthValidation']['OptitrackValidation']['HeadPosition_Validation']['RigidBody_Tracking']['RigidBody_Untracked'][
                                 'pct_untracked_rigid_body']) <= self.OptiTrack_Head_Orientation_Validation_criteria_RigidBody_Untracked_pct:
                        self.validation_result['GroundTruthValidation']['OptitrackValidation']['HeadPosition_Validation']['RigidBody_Tracking']['RigidBody_Untracked']['validation_status'] = 'PASS'
                    else:
                        self.validation_result['GroundTruthValidation']['OptitrackValidation']['HeadPosition_Validation']['RigidBody_Tracking']['RigidBody_Untracked']['validation_status'] = 'FAIL'
                else:
                    self.validation_result['GroundTruthValidation']['OptitrackValidation']['HeadPosition_Validation']['RigidBody_Tracking']['RigidBody_Untracked'][
                        'validation_status'] = 'ERROR_IN_VALIDATION_CALCULATION'
            except Exception as err:
                self.validation_result['GroundTruthValidation']['OptitrackValidation']['HeadPosition_Validation']['RigidBody_Tracking']['RigidBody_Untracked'][
                    'validation_status'] = 'ERROR_IN_VALIDATION_CHECK'

            try:
                if not self.validation_result['GroundTruthValidation']['OptitrackValidation']['HeadPosition_Validation']['RigidBody_Position']['RigidBody_Position_Transition'][
                    'error']:
                    if float(self.validation_result['GroundTruthValidation']['OptitrackValidation']['HeadPosition_Validation']['RigidBody_Position']['RigidBody_Position_Transition'][
                                 'pct_position_transition']) <= self.OptiTrack_Head_Position_Validation_criteria_RigidBody_position_transition_pct:
                        self.validation_result['GroundTruthValidation']['OptitrackValidation']['HeadPosition_Validation']['RigidBody_Position']['RigidBody_Position_Transition']['validation_status'] = 'PASS'
                    else:
                        self.validation_result['GroundTruthValidation']['OptitrackValidation']['HeadPosition_Validation']['RigidBody_Position']['RigidBody_Position_Transition']['validation_status'] = 'FAIL'
                else:
                    self.validation_result['GroundTruthValidation']['OptitrackValidation']['HeadPosition_Validation']['RigidBody_Position']['RigidBody_Position_Transition'][
                        'validation_status'] = 'ERROR_IN_VALIDATION_CALCULATION'
            except Exception as err:
                self.validation_result['GroundTruthValidation']['OptitrackValidation']['HeadPosition_Validation']['RigidBody_Position']['RigidBody_Position_Transition'][
                    'validation_status'] = 'ERROR_IN_VALIDATION_CHECK'
        else:
            self.validation_result['GroundTruthValidation']['OptitrackValidation']['HeadOrientation_Validation'][
                'RigidBody_Tracking']['RigidBody_Untracked']['validation_status'] = 'NOT APPLICABLE'
            self.validation_result['GroundTruthValidation']['OptitrackValidation']['HeadOrientation_Validation'][
                'RigidBody_Orientation']['RigidBody_Orientation_Toggle']['validation_status'] = 'NOT APPLICABLE'
            self.validation_result['GroundTruthValidation']['OptitrackValidation']['HeadPosition_Validation'][
                'RigidBody_Tracking']['RigidBody_Untracked']['validation_status'] = 'NOT APPLICABLE'
            self.validation_result['GroundTruthValidation']['OptitrackValidation']['HeadPosition_Validation'][
                'RigidBody_Position']['RigidBody_Position_Transition']['validation_status'] = 'NOT APPLICABLE'

        return self.validation_result

    def apply_frame_consistency_validation_rules(self, validation_rules_for_tagged_data):

        # MPIC
        if self.validation_result['SystemValidation']['MPIC_System_validation']['System_Connection_and_Stability']['mpic_conn_status']:
            try:
                if not self.validation_result['FrameConsistencyValidation']['MPIC_FRAME_CONSISTENCY_VALIDATION']['MPIC_Frame_Drops_Validation']['error']:
                    if self.validation_result['FrameConsistencyValidation']['MPIC_FRAME_CONSISTENCY_VALIDATION']['MPIC_Frame_Drops_Validation']['MPIC_FRAME_NUMBER_DROPS_PERCENTAGE'] <= self.MPIC_Frame_Consistency_Validation_criteria_framedrop_threshold_pct:
                        self.validation_result['FrameConsistencyValidation']['MPIC_FRAME_CONSISTENCY_VALIDATION']['MPIC_Frame_Drops_Validation']['validation_status'] = 'PASS'
                    else:
                        self.validation_result['FrameConsistencyValidation']['MPIC_FRAME_CONSISTENCY_VALIDATION']['MPIC_Frame_Drops_Validation']['validation_status'] = 'FAIL'
                else:
                    self.validation_result['FrameConsistencyValidation']['MPIC_FRAME_CONSISTENCY_VALIDATION']['MPIC_Frame_Drops_Validation']['validation_status'] = 'ERROR_IN_VALIDATION_CALCULATION'

            except Exception as err:
                self.validation_result['FrameConsistencyValidation']['MPIC_FRAME_CONSISTENCY_VALIDATION']['MPIC_Frame_Drops_Validation']['validation_status'] = 'ERROR_IN_VALIDATION_CHECK'

            try:
                if not self.validation_result['FrameConsistencyValidation']['MPIC_FRAME_CONSISTENCY_VALIDATION']['MPIC_Trigger_Validation']['error']:
                    if self.validation_result['FrameConsistencyValidation']['MPIC_FRAME_CONSISTENCY_VALIDATION']['MPIC_Trigger_Validation']['MPIC_NON-UNIFORM_TRIGGER_PERCENTAGE'] <= self.MPIC_Frame_Consistency_Validation_criteria_nonuniform_trigger_threshold_pct:
                        self.validation_result['FrameConsistencyValidation']['MPIC_FRAME_CONSISTENCY_VALIDATION']['MPIC_Trigger_Validation']['validation_status'] = 'PASS'
                    else:
                        self.validation_result['FrameConsistencyValidation']['MPIC_FRAME_CONSISTENCY_VALIDATION']['MPIC_Trigger_Validation']['validation_status'] = 'FAIL'
                else:
                    self.validation_result['FrameConsistencyValidation']['MPIC_FRAME_CONSISTENCY_VALIDATION']['MPIC_Trigger_Validation']['validation_status'] = 'ERROR_IN_VALIDATION_CALCULATION'
            except Exception as err:
                self.validation_result['FrameConsistencyValidation']['MPIC_FRAME_CONSISTENCY_VALIDATION']['MPIC_Trigger_Validation']['validation_status'] = 'ERROR_IN_VALIDATION_CHECK'


        # else:
        #     self.validation_result['FrameConsistencyValidation']['MPIC_FRAME_CONSISTENCY_VALIDATION']['MPIC_Frame_Drops_Validation']['validation_status'] = 'NOT APPLICABLE'
        #     self.validation_result['FrameConsistencyValidation']['MPIC_FRAME_CONSISTENCY_VALIDATION']['MPIC_Trigger_Validation']['validation_status'] = 'NOT APPLICABLE'

        #MPIC TAGGED
            if validation_rules_for_tagged_data:
                try:
                    if not self.validation_result['FrameConsistencyValidation']['MPIC_FRAME_CONSISTENCY_VALIDATION_Tagged']['MPIC_Frame_Drops_Validation']['error']:
                        if self.validation_result['FrameConsistencyValidation']['MPIC_FRAME_CONSISTENCY_VALIDATION_Tagged']['MPIC_Frame_Drops_Validation']['MPIC_FRAME_NUMBER_DROPS_PERCENTAGE'] <= self.MPIC_Frame_Consistency_Validation_criteria_framedrop_threshold_pct:
                            self.validation_result['FrameConsistencyValidation']['MPIC_FRAME_CONSISTENCY_VALIDATION_Tagged']['MPIC_Frame_Drops_Validation']['validation_status'] = 'PASS'
                        else:
                            self.validation_result['FrameConsistencyValidation']['MPIC_FRAME_CONSISTENCY_VALIDATION_Tagged']['MPIC_Frame_Drops_Validation']['validation_status'] = 'FAIL'
                    else:
                        self.validation_result['FrameConsistencyValidation']['MPIC_FRAME_CONSISTENCY_VALIDATION_Tagged']['MPIC_Frame_Drops_Validation']['validation_status'] = 'ERROR_IN_VALIDATION_CALCULATION'

                except Exception as err:
                    self.validation_result['FrameConsistencyValidation']['MPIC_FRAME_CONSISTENCY_VALIDATION_Tagged']['MPIC_Frame_Drops_Validation']['validation_status'] = 'ERROR_IN_VALIDATION_CHECK'

                try:
                    if not self.validation_result['FrameConsistencyValidation']['MPIC_FRAME_CONSISTENCY_VALIDATION_Tagged']['MPIC_Trigger_Validation']['error']:
                        if self.validation_result['FrameConsistencyValidation']['MPIC_FRAME_CONSISTENCY_VALIDATION_Tagged']['MPIC_Trigger_Validation']['MPIC_NON-UNIFORM_TRIGGER_PERCENTAGE'] <= self.MPIC_Frame_Consistency_Validation_criteria_nonuniform_trigger_threshold_pct:
                            self.validation_result['FrameConsistencyValidation']['MPIC_FRAME_CONSISTENCY_VALIDATION_Tagged']['MPIC_Trigger_Validation']['validation_status'] = 'PASS'
                        else:
                            self.validation_result['FrameConsistencyValidation']['MPIC_FRAME_CONSISTENCY_VALIDATION_Tagged']['MPIC_Trigger_Validation']['validation_status'] = 'FAIL'
                    else:
                        self.validation_result['FrameConsistencyValidation']['MPIC_FRAME_CONSISTENCY_VALIDATION_Tagged']['MPIC_Trigger_Validation']['validation_status'] = 'ERROR_IN_VALIDATION_CALCULATION'
                except Exception as err:
                    self.validation_result['FrameConsistencyValidation']['MPIC_FRAME_CONSISTENCY_VALIDATION_Tagged']['MPIC_Trigger_Validation']['validation_status'] = 'ERROR_IN_VALIDATION_CHECK'


        # OPTI
        if self.validation_result['SystemValidation']['OptiTrack_System_validation']['System_Connection_and_Stability']['OptiTrack_conn_status']:
            try:
                if not self.validation_result['FrameConsistencyValidation']['OPTI_FRAME_CONSISTENCY_VALIDATION']['OPTI_Frame_Drops_Validation']['error']:
                    if self.validation_result['FrameConsistencyValidation']['OPTI_FRAME_CONSISTENCY_VALIDATION']['OPTI_Frame_Drops_Validation']['OPTI_FRAME_NUMBER_DROPS_PERCENTAGE'] <= self.OptiTrack_Frame_Consistency_Validation_criteria_framedrop_threshold_pct:
                        self.validation_result['FrameConsistencyValidation']['OPTI_FRAME_CONSISTENCY_VALIDATION']['OPTI_Frame_Drops_Validation']['validation_status'] = 'PASS'
                    else:
                        self.validation_result['FrameConsistencyValidation']['OPTI_FRAME_CONSISTENCY_VALIDATION']['OPTI_Frame_Drops_Validation']['validation_status'] = 'FAIL'
                else:
                    self.validation_result['FrameConsistencyValidation']['OPTI_FRAME_CONSISTENCY_VALIDATION']['OPTI_Frame_Drops_Validation']['validation_status'] = 'ERROR_IN_VALIDATION_CALCULATION'

            except Exception as err:
                self.validation_result['FrameConsistencyValidation']['OPTI_FRAME_CONSISTENCY_VALIDATION']['OPTI_Frame_Drops_Validation']['validation_status'] = 'ERROR_IN_VALIDATION_CHECK'

            #print(self.validation_result['FrameConsistencyValidation']['OPTI_FRAME_CONSISTENCY_VALIDATION']['OPTI_Frame_Drops_Validation'])
            try:
                if not self.validation_result['FrameConsistencyValidation']['OPTI_FRAME_CONSISTENCY_VALIDATION'][
                    'OPTI_Trigger_Validation']['error']:
                    if self.validation_result['FrameConsistencyValidation']['OPTI_FRAME_CONSISTENCY_VALIDATION'][
                        'OPTI_Trigger_Validation'][
                        'OPTI_NON-UNIFORM_TRIGGER_PERCENTAGE'] <= self.OptiTrack_Frame_Consistency_Validation_criteria_nonuniform_trigger_threshold_pct:
                        self.validation_result['FrameConsistencyValidation']['OPTI_FRAME_CONSISTENCY_VALIDATION'][
                            'OPTI_Trigger_Validation']['validation_status'] = 'PASS'
                    else:
                        self.validation_result['FrameConsistencyValidation']['OPTI_FRAME_CONSISTENCY_VALIDATION'][
                            'OPTI_Trigger_Validation']['validation_status'] = 'FAIL'
                else:
                    self.validation_result['FrameConsistencyValidation']['OPTI_FRAME_CONSISTENCY_VALIDATION']['OPTI_Trigger_Validation']['validation_status'] = 'ERROR_IN_VALIDATION_CALCULATION'
            except Exception as err:
                self.validation_result['FrameConsistencyValidation']['OPTI_FRAME_CONSISTENCY_VALIDATION']['OPTI_Trigger_Validation']['validation_status'] = 'ERROR_IN_VALIDATION_CHECK'


        # else:
        #     self.validation_result['FrameConsistencyValidation']['OPTI_FRAME_CONSISTENCY_VALIDATION'][
        #         'OPTI_Frame_Drops_Validation']['validation_status'] = 'NOT APPLICABLE'
        #     self.validation_result['FrameConsistencyValidation']['OPTI_UNIFORM_TRIGGER_VALIDATION'][
        #         'OPTI_Trigger_Validation']['validation_status'] = 'NOT APPLICABLE'

        #OPTI Tagged
            if validation_rules_for_tagged_data:
                try:
                    if not self.validation_result['FrameConsistencyValidation']['OPTI_FRAME_CONSISTENCY_VALIDATION_Tagged']['OPTI_Frame_Drops_Validation']['error']:
                        if self.validation_result['FrameConsistencyValidation']['OPTI_FRAME_CONSISTENCY_VALIDATION_Tagged']['OPTI_Frame_Drops_Validation']['OPTI_FRAME_NUMBER_DROPS_PERCENTAGE'] <= self.OptiTrack_Frame_Consistency_Validation_criteria_framedrop_threshold_pct:
                            self.validation_result['FrameConsistencyValidation']['OPTI_FRAME_CONSISTENCY_VALIDATION_Tagged']['OPTI_Frame_Drops_Validation']['validation_status'] = 'PASS'
                        else:
                            self.validation_result['FrameConsistencyValidation']['OPTI_FRAME_CONSISTENCY_VALIDATION_Tagged']['OPTI_Frame_Drops_Validation']['validation_status'] = 'FAIL'
                    else:
                        self.validation_result['FrameConsistencyValidation']['OPTI_FRAME_CONSISTENCY_VALIDATION_Tagged']['OPTI_Frame_Drops_Validation']['validation_status'] = 'ERROR_IN_VALIDATION_CALCULATION'

                except Exception as err:
                    self.validation_result['FrameConsistencyValidation']['OPTI_FRAME_CONSISTENCY_VALIDATION_Tagged']['OPTI_Frame_Drops_Validation']['validation_status'] = 'ERROR_IN_VALIDATION_CHECK'

                #print(self.validation_result['FrameConsistencyValidation']['OPTI_FRAME_CONSISTENCY_VALIDATION']['OPTI_Frame_Drops_Validation'])
                try:
                    if not self.validation_result['FrameConsistencyValidation']['OPTI_FRAME_CONSISTENCY_VALIDATION_Tagged'][
                        'OPTI_Trigger_Validation']['error']:
                        if self.validation_result['FrameConsistencyValidation']['OPTI_FRAME_CONSISTENCY_VALIDATION_Tagged'][
                            'OPTI_Trigger_Validation']['OPTI_NON-UNIFORM_TRIGGER_PERCENTAGE'] <= self.OptiTrack_Frame_Consistency_Validation_criteria_nonuniform_trigger_threshold_pct:
                            self.validation_result['FrameConsistencyValidation']['OPTI_FRAME_CONSISTENCY_VALIDATION_Tagged'][
                                'OPTI_Trigger_Validation']['validation_status'] = 'PASS'
                        else:
                            self.validation_result['FrameConsistencyValidation']['OPTI_FRAME_CONSISTENCY_VALIDATION_Tagged'][
                                'OPTI_Trigger_Validation']['validation_status'] = 'FAIL'
                    else:
                        self.validation_result['FrameConsistencyValidation']['OPTI_FRAME_CONSISTENCY_VALIDATION_Tagged']['OPTI_Trigger_Validation']['validation_status'] = 'ERROR_IN_VALIDATION_CALCULATION'
                except Exception as err:
                    self.validation_result['FrameConsistencyValidation']['OPTI_FRAME_CONSISTENCY_VALIDATION_Tagged']['OPTI_Trigger_Validation']['validation_status'] = 'ERROR_IN_VALIDATION_CHECK'

        # KINECT
        try:
            if self.validation_result['SystemValidation']['Kinect_System_validation'][
                'System_Connection_and_Stability'][
                'Kinect_conn_status']:
                if float(self.validation_result['FrameConsistencyValidation'][
                             'KINECT_FRAME_CONSISTENCY_VALIDATION'][
                             'KINECT_Frame_Drops_Validation'][
                             'KINECT_FRAME_NUMBER_DROPS_PERCENTAGE']) <= self.Kinect_Frame_Consistency_Validation_criteria_framedrop_threshold_pct:
                    self.validation_result['FrameConsistencyValidation']['KINECT_FRAME_CONSISTENCY_VALIDATION'][
                        'KINECT_Frame_Drops_Validation'][
                        'validation_status'] = 'PASS'
                else:
                    self.validation_result['FrameConsistencyValidation']['KINECT_FRAME_CONSISTENCY_VALIDATION'][
                        'KINECT_Frame_Drops_Validation'][
                        'validation_status'] = 'FAIL'

                if float(self.validation_result['FrameConsistencyValidation'][
                             'KINECT_FRAME_CONSISTENCY_VALIDATION'][
                             'KINECT_Trigger_Validation'][
                             'KINECT_NON-UNIFORM_TRIGGER_PERCENTAGE']) <= self.Kinect_Frame_Consistency_Validation_criteria_nonuniform_trigger_threshold_pct:
                    self.validation_result['FrameConsistencyValidation']['KINECT_FRAME_CONSISTENCY_VALIDATION'][
                        'KINECT_Trigger_Validation'][
                        'validation_status'] = 'PASS'
                else:
                    self.validation_result['FrameConsistencyValidation']['KINECT_FRAME_CONSISTENCY_VALIDATION'][
                        'KINECT_Trigger_Validation'][
                        'validation_status'] = 'FAIL'
            else:
                self.validation_result['FrameConsistencyValidation']['KINECT_FRAME_CONSISTENCY_VALIDATION'][
                    'KINECT_Frame_Drops_Validation'][
                    'validation_status'] = 'NOT APPLICABLE'
                self.validation_result['FrameConsistencyValidation']['KINECT_FRAME_CONSISTENCY_VALIDATION'][
                    'KINECT_Trigger_Validation'][
                    'validation_status'] = 'NOT APPLICABLE'
        except Exception as err:
            self.validation_result['FrameConsistencyValidation']['KINECT_FRAME_CONSISTENCY_VALIDATION'][
                'KINECT_Frame_Drops_Validation'][
                'validation_status'] = 'ERROR_IN_VALIDATION_CHECK'
            self.validation_result['FrameConsistencyValidation']['KINECT_FRAME_CONSISTENCY_VALIDATION'][
                'KINECT_Trigger_Validation'][
                'validation_status'] = 'ERROR_IN_VALIDATION_CHECK'
        return self.validation_result
