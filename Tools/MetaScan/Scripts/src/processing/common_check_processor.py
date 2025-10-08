import pandas as pd
import time
import sqlite3

class CommonCheckProcessor:
    def __init__(self, logger, sqlite_file_path, date):
        self.log = logger
        self.basic_dataframe = None
        self.date = date
        self.df_collector = []
        self.sqlite_paths = sqlite_file_path
        self.log.info(f'{type(sqlite_file_path)}')
        try:
            start_time = time.time()

            # Connect to SQLite database]
            logger.info(f"Start time is: {type(self.sqlite_paths)}")
            for path in self.sqlite_paths:
                try:
                    self.log.info(f"Estiblashing the sqlit3 collection for {path}")
                    sqlite_conn = sqlite3.connect(path)
                except Exception as e:
                    self.log.error(f"Error connecting to SQLite database: {e}")
                    return

                try:
                    # Read metadata table
                    if self.date:
                        query = f"SELECT * FROM metadata_staging_table where date >= '{self.date}'"
                        sqlite_df = pd.read_sql_query(query, sqlite_conn)
                        self.df_collector.append(sqlite_df)
                        self.log.info(f"SQL query for date {self.date}: {sqlite_df}")
                        sqlite_conn.close()
                    else:
                        query = f"SELECT * FROM metadata_staging_table"
                        sqlite_df = pd.read_sql_query(query, sqlite_conn)
                        self.df_collector.append(sqlite_df)
                        sqlite_conn.close()
                except Exception as e:
                    self.log.error(f"Error reading from SQLite database: {e}")
                    return
                finally:
                    sqlite_conn.close()


            self.basic_dataframe = pd.concat(self.df_collector) if self.df_collector else pd.DataFrame()

            num_records = self.basic_dataframe.shape[0]
            print(f"The number of records in the DataFrame: {num_records}")

            end_time = time.time()
            print(f"The time taken to filter out the recordings is {end_time - start_time:.2f} seconds")

        except Exception as e:
            self.log.error(f"Exception in CommonCheckProcessor.__init__: {e}")
            self.basic_dataframe = None
    # def __init__(self, logger, sqlite_file_path):
    #     try:
    #         start_time = time.time()
    #         self.log = logger
    #         '''Read all the records from given sqlite metadata table'''
    #         try:
    #             sqlite_conn = sqlite3.connect(sqlite_file_path)
    #         except Exception as e:
    #             self.log.error("Error connecting to sqlite database: {}".format(e))
    #             sqlite_conn = None
    #
    #         if sqlite_conn is not None:
    #             query = "SELECT * FROM metadata_staging_table"
    #             try:
    #                 sqlite_df = pd.read_sql_query(query, sqlite_conn)
    #             except Exception as e:
    #                 self.log.error("Error reading from sqlite database: {}".format(e))
    #                 return
    #             finally:
    #                 sqlite_conn.close()
    #
    #             if len(sqlite_df) >= 0:
    #                 self.basic_dataframe = sqlite_df
    #                 print(f"The number of recordings in the dataFrame:{self.basic_dataframe.shape[0]}")
    #             else:
    #                 self.basic_dataframe = sqlite_df
    #                 print(f"The number of recordings in the dataFrame: :{self.basic_dataframe.shape[0]} in the sqlite database.")
    #         else:
    #             self.log.error("The sqlite database is not connected.")
    #             self.basic_dataframe = None
    #
    #         end_time = time.time()
    #         print(f'The time taken filter out the recordings is {end_time-start_time}')
    #
    #     except Exception as e:
    #         self.log.error("Expection in CommonCheckProcessor.__init__ method: " + str(e))
    #         self.log = None
    #         self.basic_dataframe = None

    def replace_hyphen(self, CarID_Value):
        try:
            if CarID_Value is not None and '-' in CarID_Value:
                return CarID_Value.replace('-','_')
            else:
                return CarID_Value 
        except Exception as e:
            self.log.error(f"Error in replace_hyphen: {e}")



    def camera_supplies_check(self, errormessagesOfThecameraSuplier):
        try:
            self.log.info("camera_supplies_check is started")
            camera_supplier_error = self.basic_dataframe[self.basic_dataframe['Camera_Supplier'] != 1]
            camera_supplier_error["ErrorDescription"] = errormessagesOfThecameraSuplier['CameraSupplierErrorMessage']
            self.log.info("camera_supplies_check is ended Successfully")
            camera_supplier_error = camera_supplier_error[['ParticipantID','CarRecordingID','Camera_Version','ErrorDescription']]
            return camera_supplier_error

        except Exception as e:
            self.log.error(f"Error in camera_supplies_check: {e}")



    def carrecording_id_check(self,errormessagesOfTheCarrecordingId):
        try:
                # check for the field - CarRecordingID 
                self.log.info("carrecording_id_check is started")
                self.basic_dataframe["CarRecordingID_CarID"] = self.basic_dataframe['CarRecordingID'].str.split('_').str[:2].str.join('_')
                self.basic_dataframe["CarRecordingID_UniqueID"] = self.basic_dataframe['CarRecordingID'].str.split('_').str[2:3].str.join('_')
                self.basic_dataframe["CarRecordingID_Date"] = self.basic_dataframe['CarRecordingID'].str.split('_').str[3:4].str.join('_')
                self.basic_dataframe["CarRecordingID_TimeStamp"] = self.basic_dataframe['CarRecordingID'].str.split('_').str[4:5].str.join('_')
                self.basic_dataframe["Compare_CarID"] = self.basic_dataframe['CarID'].apply(self.replace_hyphen)
                self.basic_dataframe["Date"] = pd.to_datetime(self.basic_dataframe["Date"])
                self.basic_dataframe["Compare_Date"] = self.basic_dataframe["Date"].apply(lambda x: x.strftime('%Y%m%d') if pd.notnull(x) else '')

                """Checking the carrecrdingid and the date column are matching or not."""
                CarRecordingID_date_df = self.basic_dataframe[self.basic_dataframe["Compare_Date"] !=  self.basic_dataframe["CarRecordingID_Date"]]
                CarRecordingID_date_df["ErrorDescription"] = errormessagesOfTheCarrecordingId['CarRecordingIdDateMismatchErrorMessage']

                """Checking the carrecrdingid and the carid column are matching or not."""
                CarRecordingID_CarID_df = self.basic_dataframe[self.basic_dataframe['Compare_CarID'] != self.basic_dataframe['CarRecordingID_CarID']]
                CarRecordingID_CarID_df["ErrorDescription"] = errormessagesOfTheCarrecordingId['CarRecordingIdCaridMismatchErrorMessage']

                """Checking the carrecrdingid's unique number is 10 digits or not."""
                CarRecordingID_UniqueID_df = self.basic_dataframe[self.basic_dataframe["CarRecordingID_UniqueID"].str.len() != 10]
                CarRecordingID_UniqueID_df["ErrorDescription"] = errormessagesOfTheCarrecordingId['CarRecordingIdUniqueErrorMessage']

                """Checking the carrecrdingid's date having 8 char or not."""
                CarRecordingID_Date_df = self.basic_dataframe[(self.basic_dataframe["CarRecordingID_Date"].str.len() != 8)]
                CarRecordingID_Date_df["ErrorDescription"] = errormessagesOfTheCarrecordingId['CarRecordingIdDateLenMismatchErrorMessage']

                """Checking the carrecrdingid's timestamp having 6 char or not."""
                CarRecordingID_TimeStamp_df = self.basic_dataframe[self.basic_dataframe["CarRecordingID_TimeStamp"].str.len() != 6]
                CarRecordingID_TimeStamp_df["ErrorDescription"] = errormessagesOfTheCarrecordingId['CarRecordingIdTimestampMismatchErrorMessage']

                carrecordingID_error_df = pd.concat([CarRecordingID_date_df, CarRecordingID_UniqueID_df, CarRecordingID_Date_df, CarRecordingID_TimeStamp_df,CarRecordingID_CarID_df])

                if not carrecordingID_error_df.empty:
                    self.log.info("carrecording_id_check is ended Successfully")
                    return carrecordingID_error_df
                else:
                    self.log.info("No errors in carrecording_id_check  ended Successfully")
                    return

        except Exception as e:
             self.log.error(f"error in carrecording_id_check: {e}")
             

    def durationofframes_value_check(self,errormessageoddurationinframes):
        try:
                self.log.info("durationofframes_value_check is Started")
                duplicate_metadata_df = self.basic_dataframe.filter(['DurationIn_frames'])
                duplicate_metadata_df = duplicate_metadata_df[duplicate_metadata_df['DurationIn_frames'] >= 100000]
                error_durationIn_frames = self.basic_dataframe[self.basic_dataframe['DurationIn_frames'].isin(duplicate_metadata_df['DurationIn_frames'])]
                error_durationIn_frames["ErrorDescription"] = errormessageoddurationinframes
                self.log.info("durationofframes_value_check is ended Successfully")
                return error_durationIn_frames
        except Exception as e:
            self.log.error(f"error in durationofframes_value_check: {e}")
            return
    

    def validate_beard_based_gender(self,errormessages):
        try: 
            self.log.info("validate_beard_based_gender Check Started")
            filters = (self.basic_dataframe['Gender'] == 2) & (self.basic_dataframe['Beards'].isin([ 1,2,3,4,5,7])) | (self.basic_dataframe['Gender'] == 1) & (self.basic_dataframe['Beards'] == 6)
            beards = self.basic_dataframe.where(filters)
            beards_error = self.basic_dataframe['ParticipantID'].isin(beards['ParticipantID'])
            beards_error_df = self.basic_dataframe[beards_error]
            beards_error_df['ErrorDescription'] = errormessages
            self.log.info("validate_beard_based_gender Check is ended Successfully")
            if not beards_error_df.empty:
                return beards_error_df
            else:
                return

        except Exception as e:
             self.log.error(f"error in validate_beard_based_gender: {e}")
