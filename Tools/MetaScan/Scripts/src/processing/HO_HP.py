import pandas as pd



class HOHP:
    def __init__(self, logger):
        self.log = logger

    def seating_arrgement_check(self):
        pass

    def accessaries_checks(self, dataFrame, errorMessage,payload ,protocalJsonData):
        try:
            self.log.info("The accessaries_checks Started")
            for index, row in dataFrame.iterrows():
                pass
            self.log.info("The accessaries_checks ended successfully")
        except Exception as e:
            pass
