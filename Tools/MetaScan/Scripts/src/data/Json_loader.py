import json

class JsonLoader:
    def __init__(self,logger):
        self.log = logger

    def loadMultiJsonFiles(self, jsonFiles):
        try:
            jsonDataList = []
            for json_file in jsonFiles:
                self.log.info(f"Loading json file {json_file}")
                try:
                    with open(json_file) as jsondata:
                        data = json.load(jsondata)
                    self.log.info(f"Loaded json file {json_file} successfully")
                    jsonDataList.append(data)
                except Exception as e:
                    self.log.error(f'Error in loading the {json_file} error {e}')
            # self.log.info(f'{jsonDataList}')
            return jsonDataList
        except Exception as error:
            self.log.error(f'Error in loadJson')

    def load_json_file(self, json_file):
        try:
            self.log.info(f"Loaded_json_file {json_file} Started")
            with open(json_file) as jsondata:
                data = json.load(jsondata)
            self.log.info(f"Loaded_json_file {json_file} successfully")
            return data
        except Exception as e:
            self.log.error(f'Error in loadJson {e}')
            return None