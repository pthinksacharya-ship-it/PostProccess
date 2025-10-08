
import pandas as pd

from .common_check_processor import CommonCheckProcessor

class SOD(CommonCheckProcessor):
    def __init__(self,  logger, sqlite_file_path):
        super().__init__(logger, sqlite_file_path)
        
    def validate_childseat_check(self,df,errormessageschildseat):
        try:
            # sod - 17
            # cpd - 26
            # kpi - 4
            filters = (df['Colletion_type'].isin(['17','26'])) & (df['isInTrainSet'] == 4)
            childseat_df = df[filters]
            error_df_collector = []
            try:
                for ParticipantID in childseat_df['ParticipantID'].unique().tolist():
                   if 'ChildSeat' in ParticipantID:
                        if any(childseat_df['CRS_Type'].isna() | childseat_df['Child_Restraint_Systems_Occupant'].isna() | childseat_df['Child_Restraint_Systems_Facing'].isna()):
                            childseat_error_df=df[df['ParticipantID'].isin([ParticipantID])]
                            childseat_error_df['ErrorDescription'] = errormessageschildseat
                            error_df_collector.append(childseat_error_df)
            except Exception as errorMessage:
                print(f"Error in validate_childseat_check function for participantID: {ParticipantID}")
            if error_df_collector:
                error_df = pd.concat(error_df_collector)
                return error_df
            else:
                print("THE ERROR COLLECTOR IS EMPTY OF FUNCTION validate_childseat_check")
                return 
               
        except Exception as e:
                return
 
    def validate_objects_check(self,df,errormessagesobjects):
        try:
            # sod - 17
            # cpd - 26
            # kpi - 4
            filters = (df['Colletion_type'].isin(['17','26'])) & (df['isInTrainSet'] == 4)
            object_df = df[filters]
            error_df_collector = []
            try:
                for ParticipantID in df['ParticipantID'].unique().tolist():         
                    if  'Object' in ParticipantID:
                        if any(object_df['Objects'].isna()):
                            error_df=df['ParticipantID'].isin([ParticipantID])
                            object_error_df = df[error_df]
                            object_error_df['ErrorDescription'] = errormessagesobjects
                            error_df_collector.append(object_error_df)
                if error_df_collector:
                    error_df = pd.concat(error_df_collector)
                    return error_df
                else:
                    print("THE ERROR COLLECTOR IS EMPTY OF FUNCTION validate_objects_check")
                    return
            except Exception as errorMessage:
                print(f"{errorMessage} in  validate_objects_check function for participantID: {ParticipantID}")
                return
        except Exception as e:
                print(type(e).__name__,        
                __file__,                  
                e.__traceback__.tb_lineno )
                return None
        
    def participantid_zero(self, dataframe, errormessage, requirementNumber):
        try:
            if any(dataframe["Requirement_Number"] == requirementNumber) and any(dataframe['ParticipantID'] != '0'):
                dataframe['Error_description'] = errormessage
            return dataframe
        except Exception as errorMessage:
            print(f"Error in function participantid_zero {errorMessage}")
 