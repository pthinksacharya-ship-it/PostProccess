import sqlite3
import pandas as pd


class Sqlite3Reader:

    def readSqlite3Payload(self,sqlite3Path,log):
        try:
            df_collector = []
            log.info(f"readSqlite3Payload for {sqlite3Path}")
            conn = sqlite3.connect(sqlite3Path)
            df = pd.read_sql("select * from Files", conn)
            df_collector.append(df)
            log.info(f"readingSqlite3Payload for {sqlite3Path} ended sucessfully")
            return df_collector
        except Exception as e:
            log.error(f"Exceptin in readSqlite3Payload: {e} while reading {sqlite3Path}")