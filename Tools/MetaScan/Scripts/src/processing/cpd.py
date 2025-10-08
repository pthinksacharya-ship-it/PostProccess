import pandas as pd

from .common_check_processor import CommonCheckProcessor


class CPD(CommonCheckProcessor):
    def __init__(self,logger, sqlite_file_path):
        super().__init__(logger, sqlite_file_path)

    def df_to_list(self, dataFrame, column_to_check):
            try:
                self.log.info("df_to_list Started")
                nested_list = []
                for column in column_to_check:
                   convertedToList = dataFrame[column].to_list()
                   nested_list.append(convertedToList)
                self.log.info("df_to_list Ended Successfully")
                return nested_list
            except Exception as e:
               self.log.error("Expection in MAIN Function: " + str(e))
               self.log.error(
                   type(e).__name__,         
                   __file__,                  
                   e.__traceback__.tb_lineno  
               )
               return None

    def cpd_kpi_duplicate_seat_occupancy(self,basic_dataframe, column_to_check):
        try: 
            self.log.info("cpd_kpi_duplicate_seat_occupancy check started")
            error_prticipantID_collector = []
            filtreed_data_frame = basic_dataframe[column_to_check]
            for index, row in filtreed_data_frame.iterrows():
                unique_values_row = row.unique()
                if unique_values_row.size > 4:
                   error_prticipantID_collector.append(row[0])
            if error_prticipantID_collector:
                errors = basic_dataframe['ParticipantID'].isin(error_prticipantID_collector)
                error_data_frame = basic_dataframe[errors]
                error_data_frame['ErrorDescription'] = "Multiple Seat Occupancy is tagged to same Participant"
                self.log.info("cpd_kpi_duplicate_seat_occupancy check ended Successfully")
                return error_data_frame
            else:
                self.log.info('THE ERROR COLLECTOR IS EMPTY')
                return None
        except Exception as e:
            self.log.error(f"Expection in MAIN Function: {str(e)}")
            self.log.error(
                type(e).__name__,         
                __file__,                  
                e.__traceback__.tb_lineno  
            )
            return None
        
    def kpi_sod_cpd_seat_occupany_value_check(self, kpi_dataframe, seat_occupancy_cols, constant_check_seat_values, error_message):
        try:
            self.log.info("kpi_sod_cpd_seat_occupany_value_check started")
            # Filtering the DF with only needed columns
            filtered_df = kpi_dataframe[['ParticipantID', 'CarRecordingID']+ seat_occupancy_cols]

            # Check for finding invalid values in each seat_occupancy column, row-by-row
            check = filtered_df[seat_occupancy_cols].apply(lambda row: ~row.isin(set(constant_check_seat_values)).any(), axis=1)
            error_list = filtered_df.loc[~check, ['ParticipantID', 'CarRecordingID']]

            # Get the rows from kpi_dataframe that match the error_list
            error_df = kpi_dataframe.merge(error_list[['ParticipantID', 'CarRecordingID']], on=['ParticipantID', 'CarRecordingID'], how='inner')
            error_df['ErrorDescription'] = error_message
            if not error_df.empty:
                return error_df
            else:
                return
        except Exception as e:
            self.log.error(f"Expection in Function: kpi_sod_cpd_seat_occupany_value_check {str(e)}")
            self.log.error(
                type(e).__name__,         
                __file__,                  
                e.__traceback__.tb_lineno  
            )
            return None
        
    def find_carrecordings_with_multiple_occupancy_values_same_seat(self, kpi_dataframe, seat_occupancy_cols, error_message):
        try:
            self.log.info("find_carrecordings_with_multiple_occupancy_values_same_seat check Started")
            ignore_values = [1, 48, 50, 51]

            car_ids_with_issues = set()

            # Iterate through each seat column
            for col in seat_occupancy_cols:
                # Filter out the value=1, 
                valid_values_df = kpi_dataframe[~kpi_dataframe[col].isin(ignore_values)]

                # Group by CarRecordingID and count unique values
                unique_counts = valid_values_df.groupby("CarRecordingID")[col].nunique()

                # Find CarRecordingIDs where more than one unique valid value exists
                multiple_valid_ids = unique_counts[unique_counts > 1].index.tolist()

                # Add them to the set to avoid duplicates
                car_ids_with_issues.update(multiple_valid_ids)

            car_ids_with_issues = list(car_ids_with_issues)

            # Filtering for the DF with error CarRecordingIDs
            error_df = kpi_dataframe[kpi_dataframe['CarRecordingID'].isin(car_ids_with_issues)]
            error_df['ErrorDescription'] = error_message
            if not error_df.empty:
                return error_df
            else:
                return

        except Exception as e:
            self.log.error(f"Expection in Function: find_carrecordingid_with_multiple_occupancy_values_same_seat {str(e)}")
            self.log.error(
                type(e).__name__,         
                __file__,                  
                e.__traceback__.tb_lineno  
            )
            return None

    def sod_cpd_participantid_kpi(self, df, columns_to_check = []):
        try:
            self.log.info("sod_cpd_participantid_kpi Started")
            def child_object_pid(x, columns_to_check):
                try:
                    for column in columns_to_check:
                        if any(x[column].isin([4,5,49])):
                            if any(x[column] == 4):
                                x['transform'] = column + '_' + 'ChildSeat' + '_0'
                            elif any(x[column] == 5):
                                x['transform'] = column + '_' + 'Object' + '_0'
                            elif any(x[column] == 49):
                                x['transform'] = column + '_' + 'BoosterSeat' + '_0'
                    return x
                except Exception as e:
                    print("Expection in sod_cpd_participantid_kpi Function: " + str(e))
                    print(
                        type(e).__name__,         
                        __file__,                  
                        e.__traceback__.tb_lineno  
                    )

            cpd_kpi_participantid_df = child_object_pid(df, columns_to_check=columns_to_check)
            error_cpd_kpi_participantid_df = cpd_kpi_participantid_df[cpd_kpi_participantid_df['ParticipantID'] != cpd_kpi_participantid_df['transform']]
            error_cpd_kpi_participantid_df['ErrorDescription'] = "Inconsistent Value in ParticipantID column"
            self.log.info("sod_cpd_participantid_kpi Ended Successfully")
            if not error_cpd_kpi_participantid_df.empty:
                return error_cpd_kpi_participantid_df
            else:
                return
        except Exception as e:
            print("Expection in sod_cpd_participantid_kpi Function: " + str(e))
            print(
                type(e).__name__,         
                __file__,                  
                e.__traceback__.tb_lineno  
            )
            return

    def child_adult_value_check_kpi(self, df, seat_occupancy_columns = [] , columns_to_check = [], values_to_check = [], errormessage = ''):
        try:
            self.log.info("child_adult_value_check_kpi Started")
            def helper_function(x):
                try:
                    for column in seat_occupancy_columns:
                        # adult - 2
                        # child - 3
                        if x[column] in [2,3]:
                            mask = x[columns_to_check].isin(values_to_check).all(axis = 0)
                            if mask:
                                x.loc['ErrorDescription'] = errormessage
                except Exception as errorMessage:
                    print(f"Error in the child_adult_value_check_kpi function while checking {column}")

                return x
                        
            child_adult_value_check_kpi_df = df.apply(lambda x: helper_function(x), axis =  1)
            self.log.info("child_adult_value_check_kpi Ended Successfully")
            if not child_adult_value_check_kpi_df.empty:
                return child_adult_value_check_kpi_df
            else:
                return
        except Exception as e:
                print(f"Expection in child_adult_value_check_kpi Function:{str(e)}")
                print(
                    type(e).__name__,
                    __file__,
                    e.__traceback__.tb_lineno
                )
                return None
    
    def object_c_seat_kpi(self, df, seat_occupancy_columns = [] , columns_to_check = [], values_to_check = []):
        self.log.info("object_c_seat_kpi started")
        def helper_function(x):
            for column in seat_occupancy_columns:
                # childseat - 4
                # object - 5
                # booster - 49
                if x[column] in ['4','5','49']:
                    mask = ~x[columns_to_check[:2]].isin(values_to_check[:2]).all(axis = 0)
                    if mask:
                        x.loc['ErrorDescription'] += "Age/Height Value should be zero"
                    mask2 = ~x[columns_to_check[2:]].isin(values_to_check[2:]).all(axis = 0)
                    if mask2:
                        x.loc['ErrorDescription'] += "Gender/Ethnicity Value should be NA"
     
            return x
                    
        object_c_seat_kpi_df = df.apply(lambda x: helper_function(x), axis= 1)
        if not object_c_seat_kpi_df.empty:
            return object_c_seat_kpi_df
        else:
            return
    
    def sod_drive_static_check_kpi(self, df, static_list = [], drive_list =[],errormessages = ''):
        try:
            def helper_function(x):
                if 'ErrorDescription' not in x:
                    x['ErrorDescription'] = ''
                try:
                    if x['Requirement_Number'] in drive_list:
                        # Indoor static - 1
                        # Outdoor drive - 3
                        mask = x['RecordingScenario_State'] != '3'
                        if mask:
                            x['ErrorDescription'] += errormessages['CpdkpiInconsistentStaticvalueErrorMessage']
                    elif x['Requirement_Number'] in static_list:
                        mask = x['RecordingScenario_State'] != '1' 
                        if mask:
                            x['ErrorDescription'] += errormessages['CpdkpiInconsistentDrivevalueErrorMessage']
                    else:
                        mask = x[x['RecordingScenario_State'].isin(['1','3'])]
                        if mask:
                            x['ErrorDescription'] += errormessages['CpdkpiInconsistentDriveStaticvalueErrorMessage']
                    return x
                except Exception as errorMessage:
                    print(f"Error in function helper_function of sod_drive_static_check_kpi {errorMessage}")
            sod_drive_static_check_kpi_df = df.apply(lambda x: helper_function(x), axis = 1)
            if not sod_drive_static_check_kpi_df.empty:
                return sod_drive_static_check_kpi_df
            else:
                return
        except Exception as errorMessage:
            print(f"Error in function sod_drive_static_check_kpi {errorMessage}")
   
    
    def object_null_check_kpi(self, df, columns_to_check = [] , dic_obj = {}):
        try:
            def helper_function(x):
                try:
                    for column in columns_to_check:
                        req_list = []
                        # Object - 5
                        if x[column] == 5:
                            if column == 'Driver':
                                req_list = dic_obj['Driver']
                            elif column == 'Passenger':
                                 req_list = dic_obj['Co-Driver']
                            elif column == 'MiddlePassenger':
                                 req_list = dic_obj['RearMiddle']
                            x_bool = x[['Requirement_Number']].isin(req_list).all(axis = 0)

                            if x_bool:
                                #  NA - 31
                                mask = x[['Objects']].isin([31]).all(axis = 0)
                                if mask:
                                    x.loc['ErrorDescription'] += 'Object value should not be null'
                                    return x
                              
                except Exception as errorMessage:
                    print(f'error in helper_function of object_null_check_kpi')
            object_null_check_kpi_df = df.apply(lambda x: helper_function(x), axis=1)
            if not object_null_check_kpi_df.empty:
                return object_null_check_kpi_df
            else:
                return
        except Exception as errorMessage:
                    print(f'error in of object_null_check_kpi')
    
    def childseat_booster_seat_kpi(self, df,columns_to_check, null_column_to_check, combined_dict):
            try:
                crs_null = {'Child_Restraint_Systems_Facing': 5, 'Child_Restraint_Systems_Occupant': 1, 'CRS_Type': 31}
                def helper_fn(x):
                    error_messages = []
                    try:
                        for column in columns_to_check:
                            if x[column] in [4, 49]: 
                                req_list = combined_dict.get(column, {}).get('req_list', [])
                                if req_list and x['Requirement_Number'] in req_list:
                                    for column_name in null_column_to_check:
                                        if x[column_name] == crs_null.get(column_name): 
                                            error_messages.append(f"{column_name} should not be null.")
                        if error_messages:
                            x['ErrorDescription'] = ', '.join(error_messages)  
                            return x
                    except Exception as errorMessage:
                        print(f"Error in the helper_fn of childseat_booster_seat_kpi{errorMessage}")
                error_df = df.apply(helper_fn, axis=1)
                print(error_df)
                return error_df
                
            except Exception as errorMessage:
                print('Error in the childseat_booster_seat_kpi function')
    
    def peeking_kpi(self, df, columns_to_check=[] ,requiremetNumber = []):
        try:
            def helper_fn(x):
                try:
                    if 'ErrorDescription' not in x:
                        x['ErrorDescription'] = ''  
                    if x['Requirement_Number'] in requiremetNumber:
                        if not x[columns_to_check].isin(['2', '3']).any():
                            x['ErrorDescription'] += "Peeking columns are NA"
                    return x
                except Exception as errorMessage:
                    print('Error in the helperFunction of peeking_kpi')
            peeking_kpi_df = df.apply(lambda x: helper_fn(x), axis=1)
            return peeking_kpi_df
        except Exception as errorMessage:
            print('Error in  peeking_kpi')
    
    def cpd_kpi_child_in_seat_checks(self,basic_dataframe, sod_cpd_kpi_json_data,errorMessage,isCountPartipantID,columns_to_check=[]):
        try:
            errorResult = []
            for  value in sod_cpd_kpi_json_data.values():
                filter = basic_dataframe['Requirement_Number'].isin(value['requirementNumber'])
                filtered_dataframe = basic_dataframe[filter]
                for carrecordingID , group in filtered_dataframe.groupby('CarRecordingID'):
                    if isCountPartipantID:
                        if (group[columns_to_check] != 1).sum().sum() != value['numberOfParticipantId']:
                            group['ErrorDescription'] = "Number of participants in recording is not as per requirement"
                            errorResult.append(group)
                   
 
                    nested_list = self.df_to_list(group, value['dbColumns'])
                    if not any(set(value['lookup']) & set(column) for column in nested_list):
                        group['ErrorDescription'] = errorMessage
                        errorResult.append(group)
            if errorResult:
                error_df = pd.concat(errorResult)
                return error_df
            else:
                print("THE ERRROR LIST IS EMPTY IN FUNCTION cpd_kpi_child_in_seat_checks")
                return
        except Exception as e:
            print("Expection in cpd_kpi_child_in_seat_checks Function: " + str(e))
            print(
                type(e).__name__,        
                __file__,                  
                e.__traceback__.tb_lineno  
            )
            return
   
    def cpd_kpi_duplicate_seat_occupancy(self,basic_dataframe, column_to_check):
        try:
            error_prticipantID_collector = []
            filtreed_data_frame = basic_dataframe[column_to_check]
            for index, row in filtreed_data_frame.iterrows():
                unique_values_row = row.unique()
                if unique_values_row.size > 4:
                   error_prticipantID_collector.append(row[0])
            if error_prticipantID_collector:
                errors = basic_dataframe['ParticipantID'].isin(error_prticipantID_collector)
                error_data_frame = basic_dataframe[errors]
                error_data_frame['ErrorDescription'] = "Multiple Seat Occupancy is tagged to same Participant"
                return error_data_frame
            else:
                print("THE ERRROR LIST IS EMPTY IN FUNCTION cpd_kpi_duplicate_seat_occupancy")
                return
        except Exception as e:
            print("Expection in MAIN Function: " + str(e))
            print(
                type(e).__name__,        
                __file__,                  
                e.__traceback__.tb_lineno  
            )
            return
       
    def cpd_kpi_age_check(self,basic_dataframe,sod_cpd_kpi_json_data,errorMessage):
        try:
            ageErrorResult = []
            for  value in sod_cpd_kpi_json_data.values():
                filter = basic_dataframe['Requirement_Number'].isin(value['requirementNumber'])
                filtered_dataframe = basic_dataframe[filter]
                if not any(filtered_dataframe['Age'].isin(value['ages'])):
                    filtered_dataframe['ErrorDescription'] = errorMessage
                    ageErrorResult.append(filtered_dataframe)
            if ageErrorResult:
                error_df = pd.concat(ageErrorResult)
                return error_df
            else:
                print("THE ERRROR LIST IS EMPTY IN FUNCTION cpd_kpi_age_check")
                return
        except Exception as e:
            print("Expection in MAIN Function: " + str(e))
            print(
                type(e).__name__,        
                __file__,                  
                e.__traceback__.tb_lineno  
            )
            return
    
    
