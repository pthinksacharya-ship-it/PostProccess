import pandas as pd
from .eg import EG



class Utilities:
    def __init__(self, logger):
        self.log = logger
        self.eg_Validater = EG(self.log)


    def validate_NA_value_check(self,df,json_data,naCheckValues,errorMessage):
        try:
            self.log.info('validate_NA_value_check is Started.')
            result_frames = []

            for column in naCheckValues:
               try:
                   filter = df[column] == json_data['NaValueMapping'][column]
                   na_df = df.where(filter)
                   na_error = df['ParticipantID'].isin(na_df['ParticipantID'])
                   na_error_df = df[na_error]
                   na_error_df['ErrorDescription'] = errorMessage.format(columns = column)
                   result_frames.append(na_error_df)
               except Exception as ErrorMessage:
                   print(f'Expection in Utilities.validate_NA_value_check for column : {column}')

            if result_frames:
                final_df = pd.concat(result_frames, ignore_index=True)
                self.log.info('validate_NA_value_check ended Successfully.')
                return final_df   
            else:
                empty_df = pd.DataFrame(columns=df.columns)
                self.log.info('validate_NA_value_check result_frames list is Empty.')
                return empty_df
            
        except Exception as e:
            self.log.error(f"Expection in Utilities.validate_NA_value_check: {str(e)}")
            self.log.error(
                type(e).__name__,         
                __file__,                  
                e.__traceback__.tb_lineno  
            )
            return 
        
    def validate_diver_check(self,basic_dataframe,error_message):
        try:
            self.log.info('validate_diver_check is Started.')
            driver_error = basic_dataframe[basic_dataframe['Driver'] != 2] 
            driver_error['ErrorDescription'] = error_message
            self.log.info('validate_diver_check ended Successfully.') 
            return driver_error
        except Exception as e:
            print("Expection in Utilities.validate_diver_check: " + str(e))
            print(
                type(e).__name__,         
                __file__,                  
                e.__traceback__.tb_lineno  
            )
            return 
        
    def validate_null_values(self, df, columns_to_check, error_message, isnull):
            try:
                '''Check columns having Null Values'''
                self.log.info('validate_null_values is Started.')
                result_frames = []
                # find null values
                if isnull:
                    for column in columns_to_check:
                        column_null_value_mask = df[column].isna()
                        null_column_rows_df = df[column_null_value_mask]
                        if not null_column_rows_df.empty:
                            null_column_rows_df.loc[:, 'ErrorDescription'] = error_message.format(columns=column)
                            result_frames.append(null_column_rows_df)
                    if result_frames:
                        self.log.info('validate_null_values ended Successfully.') 
                        return pd.concat(result_frames, ignore_index=True)
                    else:
                        self.log.info('validate_null_values result_frames list is Empty.')
                        return
                # should have null values
                else:
                    for column in columns_to_check: 
                        column_should_null_value = df[column] != 1
                        column_should_null_value = column_should_null_value[column_should_null_value].index
                        should_null_column_rows_df = df[df['ParticipantID'].isin(column_should_null_value)].copy()
                        if not should_null_column_rows_df.empty:
                            should_null_column_rows_df.loc[:, 'ErrorDescription'] = error_message.format(columns = column)
                            result_frames.append(should_null_column_rows_df)
                    if result_frames:
                        self.log.info('validate_null_values ended Successfully.') 
                        return pd.concat(result_frames, ignore_index=True)
                    else:
                        self.log.info('validate_null_values result_frames list is Empty.')
                        return
                    
            except Exception as e:
                self.log.error(f"Exception in Utilities.validate_null_values: {str(e)}")
                return
            
    def unique_value_check(self, df, uniqueValuesToCheck, errorMessage):
        try:
            '''Check columns having Null Values'''
            self.log.info('unique_value_check is Started.')
            result_frames = []
            for column in uniqueValuesToCheck:
                uniquecolumn_row_df = df.groupby('ParticipantID')[column].nunique()
                uniquecolumn_row_df = uniquecolumn_row_df[(uniquecolumn_row_df>1)].index
                filtered_rows = df[df['ParticipantID'].isin(uniquecolumn_row_df)].copy()
                if not filtered_rows.empty:
                    filtered_rows.loc[:, 'ErrorDescription'] = errorMessage.format(columns = column)
                    result_frames.append(filtered_rows)
            if  result_frames:
                final_df = pd.concat(result_frames, ignore_index=True)
                self.log.info('unique_value_check ended Successfully.') 
                return final_df
            else:
                self.log.info('unique_value_check result_frames list is Empty.')
                return
            
        except Exception as e:
            self.log.error(f"Expection in Utilities.unique_value_check: {str(e)}")
            return
    

    # Define the [16,22,18,28] in comments
    def validate_Recording_Scenario(self,dataframe,errormessages):
        try:
            self.log.info('validate_Recording_Scenario is Started.')
            filters = (dataframe['Colletion_type'].isin(['16','22','18','28'])) & (dataframe['isInTrainSet'] == 4)
            Recording_Scenario_df = dataframe[filters]
            Recording_Scenario_error = Recording_Scenario_df['Recording_Scenario_id'] == 2
            Recording_Scenario_error_df = Recording_Scenario_df[Recording_Scenario_error]
            Recording_Scenario_error_df ['ErrorDescription'] = errormessages
            self.log.info('validate_Recording_Scenario ended Successfully.') 
            return Recording_Scenario_error_df
 
        except Exception as e:
             self.log.error(f"Error in validate_Recording_Scenario: {str(e)}")
    
    # Define the [16,22,18,28] in comments
    def validate_Lighting_Conditions(self,dataframe,errormessages):
        try:
            self.log.info('validate_Lighting_Conditions is Started.')
            filters = (dataframe['Colletion_type'].isin(['16','22','18','28'])) & (dataframe['isInTrainSet'] == 4)
            Lighting_Conditions_df = dataframe[filters]
            Lighting_Conditions_error = (Lighting_Conditions_df['Lighting_Conditions'] == 19) | (Lighting_Conditions_df['Lighting_Conditions'] == 20)
            Lighting_Conditions_error_df = Lighting_Conditions_df[Lighting_Conditions_error]
            Lighting_Conditions_error_df ['ErrorDescription'] = errormessages
            self.log.info('validate_Lighting_Conditions ended Successfully.') 
            return Lighting_Conditions_error_df
 
        except Exception as e:
             self.log.error(f"Error in validate_Lighting_Conditions: {str(e)}" )


    def protocal_Based_Validater(self,dataframe, errormessages, jsondata, metadata_chunk):
        try:
            self.log.info('protocal_Based_Validater is Started.')
            errordf_collector = []
            if metadata_chunk:
               eg_requirementErrordf =  self.eg_Validater.eg_Algo_Requirement_number(dataframe,errormessages['EgMissingRequirementNumberErrorMessage'],errormessages['EgNumberOFAlgoRequirementNumberErrorMessage'],errormessages['EgAlgoduplicateRequirementNumberErrorMessage'],jsondata,metadata_chunk)
               eg_heightErrordf = self.eg_Validater.eg_Algo_Height_check(dataframe,errormessages['EgHeightErrorMessage'],jsondata)
               # eg_eyePowerErrordf = self.eg_Validater.eg_Algo_Eye_power_check(dataframe,errormessages['EgEyePowerErrorMessage'],jsondata)
               eg_camera_version = self.camera_version(dataframe,errormessages['EgCameraversionErrorMessage'],metadata_chunk ,jsondata)
               errordf_collector.extend([eg_requirementErrordf,eg_heightErrordf,eg_camera_version])
            else:
                self.log.info("metadata_chunk is empty.")
                self.log.info('protocal_Based_Validater ended Successfully.')
                return

            if errordf_collector:
                error_df = pd.concat(errordf_collector, ignore_index=True)
                self.log.info('protocal_Based_Validater ended Successfully.')
                return error_df
            else:
                self.log.info('errordf_collector is empty.')
                self.log.info('protocal_Based_Validater ended Successfully.')
                return

        except Exception as e:
            self.log.error(f"Error in protocal_Based_Validater: {str(e)}" )

    def collection_campaing(self, dataframe, errorMessage, jsondata):
            try:
                self.log.info('eg7_11_Algo_collection_campaing Started')
                error_df_collector = []
                collection_campaing_error_flag = False
                participantID_group = dataframe.groupby('ParticipantID')
                for index, group in participantID_group:
                    for index, row in group.iterrows():
                        if row['Collection_Campaign'] != jsondata[row['Collection_Campaign']['collection_campaing']]:
                            collection_campaing_error_flag = True
                    if collection_campaing_error_flag:
                        error_df_collector.append(group)
                if error_df_collector:
                    error_df = pd.concat(error_df_collector)
                    error_df['ErrorDescription'] = errorMessage
                    error_df['Metadata_issues_id'] = 0
                    self.log.info('eg7_11_Algo_collection_campaing ended sucessfully')
                    return error_df
                else:
                    self.log.info('ERROR_COLLECTOR of eg7_11_Algo_collection_campaing is empty')
                    self.log.info('eg7_11_Algo_collection_campaing ended sucessfully')
            except Exception as errorMassage:
                self.log.error('Error in eg7_11_Algo_collection_campaing')

    def camera_version(self, dataframe, errorMessage, metadata_chunck, jsondata):
        try:
            self.log.info('eg7_11_Algo_camera_version Started')
            error_df_collector = []
            participantID_group = dataframe.groupby('ParticipantID')
            for index, group in participantID_group:
                camera_version_flag = False
                for index, row in group.iterrows():
                    # print(">"*20,jsondata[metadata_chunck[row['ParticipantID']][2]]['camera_version'])
                    cameraVersion = jsondata[metadata_chunck[row['ParticipantID']][2]]['camera_version']
                    if row['Camera_Version'] != cameraVersion:
                        camera_version_flag = True
                if camera_version_flag:
                    error_df_collector.append(group)
            if error_df_collector:
                error_df = pd.concat(error_df_collector)
                error_df['ErrorDescription'] = errorMessage
                self.log.info('eg7_11_Algo_camera_version ended sucessfully')
                return error_df
            else:
                self.log.info('ERROR_COLLECTOR of eg7_11_Algo_camera_version is empty')
                self.log.info('eg7_11_Algo_camera_version ended sucessfully')
        except Exception as errorMassage:
            self.log.error(f'Error in eg7_11_Algo_camera_version {errorMassage}')

    def requirement_number_checks_DMS_KPI(self, df, requirement_numbers_to_check, error_message_missing_rno,
                                          error_messages_number_of_rno, number_of_requirement_numbers):
        try:
            self.log.info('The requirement_number_checks_DMS_KPI started')
            groups_bsed_on_participantID = df.groupby('ParticipantID', as_index=False)
            error_df = []
            try:
                for index, group in groups_bsed_on_participantID:
                    # print(type(group['Requirement_Number']))
                    if len(group['Requirement_Number']) == number_of_requirement_numbers:
                        missing_requirement_numbers = list(
                            set(group['Requirement_Number'].to_list()) - set(requirement_numbers_to_check))
                        if missing_requirement_numbers:
                            group['ErrorDescription'] = error_message_missing_rno.format(
                                requirement=missing_requirement_numbers)
                            error_df.append(group)
                    else:
                        group['ErrorDescription'] = error_messages_number_of_rno.format(
                            count_of_requirement_number=len(group['Requirement_Number'].to_list()))
                        error_df.append(group)
                if error_df:
                    requirement_number_error_df = pd.concat(error_df)
                    self.log.info('requirement_number_checks_DMS_KPI endded sucessfully .')
                    return requirement_number_error_df
                else:
                    self.log.info('The ERROR_COLLECTOR of requirement_number_checks_DMS_KPI is empty.')
                    self.log.info('requirement_number_checks_DMS_KPI endded sucessfully .')
                    return
            except Exception as error:
                self.log.error(f'Error while checking group : {group}')
                return
        except Exception as error:
            self.log.error(f'Error in requirement_number_checks_DMS_KPI : {error}')
            return

    def requirement_number_colletion_type_error_check_Dms_kpi(self, df, error_message, column_names,
                                                              collection_type_json_data, collection_campaing):
        try:
            self.log.info('requirement_number_colletion_type_error_check started')
            df = df[df["Collection_Campaign"] == collection_campaing]
            if not df.empty:
                filtered_df = df[column_names]
                error_carrecordingID = []
                try:
                    for index, row in filtered_df.iterrows():
                        requirement_number = row[1].split('_')
                        if row[2] != collection_type_json_data[requirement_number[0]]:
                            error_carrecordingID.append(row[0])
                    error_df = df[df['CarRecordingID'].isin(error_carrecordingID)]
                    error_df['ErrorDescription'] = error_message
                    error_df['Metadata_issues_id'] = 0
                    self.log.info('requirement_number_colletion_type_error_check ended sucessfully')
                    return error_df
                except Exception as errorMessage:
                    self.log.error(f'Exception in function requirement_number_colletion_type_error_check:{errorMessage}')
                    return
            else:
                self.log.info("The collection campaign not tagged as per protocal")
                self.log.info('requirement_number_colletion_type_error_check ended sucessfully')

        except Exception as errorMessage:
            self.log.error(f'Exception in function requirement_number_colletion_type_error_check:{errorMessage}')
            return

    def duplicate_requirement_number(self, dataFrame, errorMessage):
        try:
            self.log.info('duplicate_requirement_number Started')
            error_df = []
            groupParticipantID = dataFrame.groupby('ParticipantID')
            for index, group in groupParticipantID:
                duplicate_requirement_errorFlag = False
                tempdf = group.copy()
                requirement_numberList = list(tempdf['Requirement_Number'])
                requirement_numberSet = set(tempdf['Requirement_Number'])
                if len(requirement_numberList) != len(requirement_numberSet):
                    duplicate_requirement_errorFlag = True
                if duplicate_requirement_errorFlag:
                    tempdf['ErrorDescription'] = errorMessage
                    tempdf['Metadata_issues_id'] = 0
                    error_df.append(tempdf)
            if error_df:
                condensed_error_df = pd.concat(error_df)
                self.log.info('duplicate_requirement_number Ended successfully')
                return condensed_error_df
            else:
                self.log.info('Error_collector is Empty of duplicate_requirement_number')
                self.log.info('duplicate_requirement_number Ended successfully')
                return
        except Exception as error:
            self.log.error(f'Error in duplicate_requirement_number {error}')