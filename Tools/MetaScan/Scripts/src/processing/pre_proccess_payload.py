import pandas as pd

class PreProccessPayload:
    def __init__(self,logger,preProccessingSqliteConnection):
        self.preProccessingSqliteConnection = preProccessingSqliteConnection
        self.logger = logger

    def run_queres(self):
        try:
            looup_dfs ={}
            collection_type_query = "select Description from collection_type where DBName = 'Mpic_Sod_Prod_080321' and ActiveStatus = 2 and Work_Package is not Null"

            looup_dfs["collection_typeDF"] = pd.read_sql_query(collection_type_query, self.preProccessingSqliteConnection)


            return looup_dfs
        except Exception as e:
            self.logger.error(f"Exception reading from SQLite database: {e}")
            return

    def preprocess_collector(self):
        try:
            self.logger.info("pre_proccessing_payload started")
            preprocess_payload_dict = self.run_queres()


            self.logger.info("pre_proccessing_payload ended Sucessfully")
            return preprocess_payload_dict
        except Exception as e:
            self.logger.error(f"Exception in preprocess_collector: {e}")
            return