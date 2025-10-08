import pandas as pd



class LookUpChecks:
    def __init__(self,sqlite_file_path, logger, preProccessing_sqlite3_connection):
        self.logger = logger
        try:
            self.sqlite_conn = preProccessing_sqlite3_connection
            self.lookup_dfs = self.run_queres()
        except Exception as e:
            self.logger.error(f"Error connecting to SQLite database: {e}")
            return

    def run_queres(self):
        try:
            looup_dfs ={}
            acuqi_users_query = "SELECT * FROM acqui_users"

            looup_dfs["acuqi_users_sqlite_df"] = pd.read_sql_query(acuqi_users_query, self.sqlite_conn)

            return looup_dfs
        except Exception as e:
            self.logger.error(f"Error reading from SQLite database: {e}")
            return
       

    def check_acqui_Lookup_users(self, dataframe):
        try:
            self.logger.info(f"check_acqui_Lookup_users started")
            acqui_users_in_lookup_set = set(self.lookup_dfs["acuqi_users_sqlite_df"]["username"])
            difference_in_acqui_user = set(dataframe["User_Login"]).difference(acqui_users_in_lookup_set)
            if len(difference_in_acqui_user) > 0:
                self.logger.info(f"UserLogin Not Present sending feedBack ti ui : {difference_in_acqui_user}")
                return [True,f"User is <b>not Registred</b> Please register in Acqui Tool<br><b>UserName: </b>{difference_in_acqui_user}"]
            else:
                return [False]
        except Exception as e:
            self.logger.error(f"exception for check_acqui_Lookup_users: {str(e)}")