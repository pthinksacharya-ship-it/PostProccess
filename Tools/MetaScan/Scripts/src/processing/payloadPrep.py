import numpy as np
import pandas as pd
from ..data.Json_loader import JsonLoader

class PreparePayload:
    def prepare_payload(self, payload,subjectIdJsonFilePath ,logger):
        try:
            logger.info(f'The prepare_payload started')
            json_loader = JsonLoader(logger)
            temp_dict = {

            }
            participantIDList = payload['ParticipantID'].unique().tolist()
            subjectIDs_data = json_loader.load_json_file(subjectIdJsonFilePath)
            # logger.info(subjectIDs_data)
            for participantID in participantIDList:
                # logger.info(f'ParticipantID: {participantID}')
                sub_df = payload[payload['ParticipantID'] == participantID]

                if sub_df.empty:
                    logger.warning(f'No data found for ParticipantID: {participantID}')
                    continue
                gender = sub_df['Gender'].iloc[0]
                isintrainset = sub_df['isInTrainSet'].iloc[0]
                collection_campaing = sub_df['Collection_Campaign'].iloc[0]
                if  pd.notna(gender) or pd.notna(isintrainset) or pd.notna(collection_campaing):
                    temp_dict[str(participantID)] = [
                        str(int(gender)) if pd.notna(gender) else "NA",
                        str(int(isintrainset)) if pd.notna(isintrainset) else "NA",
                        collection_campaing if pd.notna(collection_campaing) else "NA"
                    ]
            logger.info(f'The prepare_payload ended successfully')
            return temp_dict ,subjectIDs_data
        except Exception as e:
            logger.error(f'error in prepare_payload function of PreparePayload {e}')

