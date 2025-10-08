
import pandas as pd

from .common_check_processor import CommonCheckProcessor


class FID(CommonCheckProcessor):
 
    def __init__(self, logger, sqlite_file_path):
        super().__init__(logger, sqlite_file_path)
 
 
    def accessories_check_kpifid(self,df,errormessagesaccessories):
        try:
            filters = (df['Colletion_type'] == '19') & (df['isInTrainSet'] == 4)
            filter_df= df[filters]
            filter_df = filter_df[['CarRecordingID','Requirement_Number','Accessories','OpticalAids_Kpi_FaceID']]
            defeacted_participantID = []
            for index, rows in filter_df.iterrows():
                if rows[1] in  ['EA1_1','EA1_2']:
                    if rows[2] !='98' or rows[3] !='NA__NA':
                        defeacted_participantID.append(rows[0])
                elif rows[1] in ['EA2_1','EA2_2']:
                    # rows[1]_df = filter_df[filter_df[1] == 'EA2']
                    if rows[2] in '98' or rows[3] !='NA__NA':
                        defeacted_participantID.append(rows[0])
                elif rows[1] in ['EA3_1','EA3_2']:
                    if rows[2] == '98' or rows[3] =='NA__NA':
                        defeacted_participantID.append(rows[0])
                elif rows[1] in ['EA4_1','EA4_2'] :
                    if rows[2] != '98' or rows[3] == 'NA__NA':
                        defeacted_participantID.append(rows[0])
    
            if defeacted_participantID:
                requirement_error_df = df[df['CarRecordingID'].isin(defeacted_participantID)]
                requirement_error_df['ErrorDescription'] = errormessagesaccessories
                return requirement_error_df
            else:
                return None
 
        except Exception as e:
            print(type(e).__name__,        
                __file__,                  
                e.__traceback__.tb_lineno )