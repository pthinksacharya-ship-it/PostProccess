import sqlite3
import pandas as pd
import os

from Instanciter.Instanceaes import Objects


class ReadSqlite3ForPreProccesing:

    @staticmethod
    def readSqlite3ForPreProccesing(sqlite3_paths_list, date):
        try:
            dataFrameCollector = []
            for sqlie3_path in sqlite3_paths_list:
                try:
                    Objects.logger.info(f"Reading sqlite3 file {sqlie3_path}")
                    Objects.logger.info(f"Setting connection for sqlite3 file {sqlie3_path}")
                    conn = sqlite3.connect(sqlie3_path)
                    if not conn:
                        Objects.logger.error(f"Unablve to connect sqlite3 file {sqlie3_path}")
                        continue
                    df = pd.read_sql_query(f"Select * from metadata_staging_table where date >= '{date}'", conn)
                    dataFrameCollector.append(df)
                    Objects.logger.info(f"Finished reading sqlite3 file {sqlie3_path} has {df.shape[0]} rows")
                    Objects.logger.info(f"closing conection for the sqlite3 file {sqlie3_path}")
                    conn.close()
                except Exception as e:
                    Objects.logger.error(f"Exception while reading sqlite3 file {sqlie3_path}")

            if dataFrameCollector:
                final_df = pd.concat(dataFrameCollector)
                carrecordingID_set = set(final_df['CarRecordingID'])
                return carrecordingID_set
            else:
                return None
        except Exception as e:
            Objects.logger.error(f"Exception while reading sqlite3 file {sqlie3_path}")


