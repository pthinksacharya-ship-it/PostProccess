
import pandas as pd
import json


class EG:
    def __init__(self, logger=''):
        self.log = logger

    def eg_Algo_Eye_power_check(self, dataFrame, errorMessage ,jsondata):
        try:
            self.log.info("eg_Algo_Eye_power_check started successfully")
            error_carrecordingIds = []
            temp_dataframe = dataFrame[
                ['ParticipantID', 'CarRecordingID', 'Eye_Power', 'LeftEye_Power', 'RightEye_Power','Collection_Campaign']]
            for index, row in temp_dataframe.iterrows():
                if row[2] == 'Yes':
                    Eg_Min_Max_Power_list = jsondata[row[5]]["EgPowerMinMaxForEyes"]
                    print("<"*20,row[3])
                    if (row[3] < Eg_Min_Max_Power_list[0] or row[4] > Eg_Min_Max_Power_list[1]) or (
                            row[3] < Eg_Min_Max_Power_list[0] or row[4] > Eg_Min_Max_Power_list[1]):
                        error_carrecordingIds.append(row[1])
            error_df = dataFrame[dataFrame['CarRecordingID'].isin(error_carrecordingIds)]
            error_df['ErrorDescription'] = errorMessage
            self.log.info('eg_Algo_Eye_power_check ended successfully')
            # error_df.to_excel('egR7_11_Algo_Eye_power_check.xlsx')
            return error_df
        except Exception as errorMessage:
            self.log.error(f'error in eg_Algo_Eye_power_check: {errorMessage}')

    def eg_Algo_Height_check(self, dataFrame, error_message, jsondata):
        try:
            self.log.info("eg_Algo_Height_check started successfully")
            error_carrecordingIds = []
            temp_dataframe = dataFrame[['ParticipantID', 'CarRecordingID', 'Height','Collection_Campaign']]
            for index, row in temp_dataframe.iterrows():
                Eg_Min_Max_Height_list = jsondata[row[3]]["EgMinAndMaxHeight"]
                if int(row[2]) < Eg_Min_Max_Height_list[0] or int(row[2]) > Eg_Min_Max_Height_list[1]:
                    error_carrecordingIds.append(row[1])
            error_df = dataFrame[dataFrame['CarRecordingID'].isin(error_carrecordingIds)]
            error_df['ErrorDescription'] = error_message
            self.log.info('eg_Algo_Height_check ended successfully')
            # error_df.to_excel('egR7_11_Algo_Eye_power_check.xlsx')
            return error_df
        except Exception as errorMessage:
            self.log.error(f'error in eg_Algo_Height_check: {errorMessage}')

    def eg_Algo_Requirement_number(self, dataFrame, requirementNumberMetadataIssues,
                                        numberOfRequirementNumberMetadataIssues,
                                        Dulicate_requirementNumberMetadata_issues, egJsonData, response_from_ui_entry):
        try:

            self.log.info('eg_Algo_Requirement_number Started')
            error_df = []
            participant_Id_List = list(dataFrame['ParticipantID'].unique())
            participant_Id_List.sort()
            for participantID in participant_Id_List:
                temp_df = dataFrame[dataFrame['ParticipantID'] == participantID]
                requirement_Number_list = temp_df['Requirement_Number'].to_list()
                requirement_Number_set = set(requirement_Number_list)
                # self.log.info('eg_Algo_Requirement_number for Duplicate requirement Number Started')
                # if len(requirement_Number_list) != len(requirement_Number_set):
                #     requirement_error_df = temp_df.copy()
                #     requirement_error_df['ErrorDescription'] = Dulicate_requirementNumberMetadata_issues
                #     requirement_error_df['Metadata_issues_id'] = 0
                #     error_df.append(requirement_error_df)
                # self.log.info(f'eg_Algo_Requirement_number for Duplicate requirement Number ended for participantID: {participantID}')

                if egJsonData[response_from_ui_entry[participantID][2]]['Number_of_requirementNumber'] != 0 and len(requirement_Number_list) != egJsonData[response_from_ui_entry[participantID][2]]['Number_of_requirementNumber']:
                    self.log.info('eg_Algo_Requirement_number for Number_of_requirementNumber Started')
                    number_of_requirement_Number_error_df = temp_df.copy()
                    number_of_requirement_Number_error_df['ErrorDescription'] = numberOfRequirementNumberMetadataIssues.format(Expected_requirement_number = egJsonData[response_from_ui_entry[participantID][2]]['Number_of_requirementNumber'], present_requirement_number = len(requirement_Number_list) )
                    number_of_requirement_Number_error_df['Metadata_issues_id'] = 0
                    error_df.append(number_of_requirement_Number_error_df)
                self.log.info('eg_Algo_Requirement_number for Number_of_requirementNumber ended sucessfully')
                # print('>'*20,response_from_ui_entry[participantID])
                if response_from_ui_entry[participantID][3] not in ["Demo","--Select--"]:
                    self.log.info('eg_Algo_Requirement_number for response_from_ui_entry Started')
                    difference = set(temp_df['Requirement_Number'].to_list()) - set(egJsonData[response_from_ui_entry[participantID][2]][response_from_ui_entry[participantID][1]][response_from_ui_entry[participantID][3]])
                    if difference:
                        missingRequirementNumberdf = temp_df.copy()
                        missingRequirementNumberdf['ErrorDescription'] = requirementNumberMetadataIssues.format(Missing = difference)
                        self.log.info(f"This is MIsshibsdbngfbsfbasbdcsa{difference}")
                        error_df.append(missingRequirementNumberdf)
                self.log.info('eg_Algo_Requirement_number for response_from_ui_entry ended sucessfully')

            if error_df:
                error_df = pd.concat(error_df, ignore_index=True)
                self.log.info('eg_Algo_Requirement_number  ended sucessfully')
                return error_df
            else:
                self.log.info("THE ERROR_COLLECTOR IS EMPTY OF FUNCTION eg_Algo_Requirement_number")
                return
        except Exception as errorMessage:
            self.log.error(f'Error in eg_Algo_Requirement_number: {errorMessage}')


