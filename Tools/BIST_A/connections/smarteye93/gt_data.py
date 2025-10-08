import pandas as pd


class GT_Log:
    def __init__(self):
        self.df_keys = []
        # self.df_values = []
        self.sme_list = []
        self.opti_list = []
        self.total_keys = None
        self.difference_key = []
        self.idx = 0
        self.df_dict = dict()
        self.map_tuple_int_to_str = ['x', 'y', 'z', 'w']

    def find_key_value(self, DICT: dict, key_name=None):
        try:
            for k, v in DICT.items():
                
                if type(DICT[k]) == type(list()) or type(DICT[k]) == type(tuple()):
                    for i, ik in enumerate(DICT[k]):
                        if type(ik) == type(dict()):
                            self.find_key_value(ik, key_name + '.' + str(k) + '[' + str(i) + ']')
                        else:
                            if type(DICT[k]) == type(tuple()):
                                if key_name + '.' + str(k) + '.' + self.map_tuple_int_to_str[i] not in self.df_keys:
                                    self.df_keys.append(key_name + '.' + str(k) + '.' + self.map_tuple_int_to_str[i])
                                self.df_dict[key_name + '.' + str(k) + '.' + self.map_tuple_int_to_str[i]] = v[i]
                            else:
                                if key_name + '.' + str(k) + '[' + str(i) + ']' not in self.df_keys:
                                    self.df_keys.append(key_name + '.' + str(k) + '[' + str(i) + ']')
                                self.df_dict[key_name + '.' + str(k) + '[' + str(i) + ']'] = v[i]

                elif type(DICT[k]) == type(dict()):
                    if key_name is None:
                        self.df_dict['sSmartEyeGT.FrameNumber'] = k
                        self.find_key_value(DICT[k], 'sSmartEyeGT')
                    else:
                        self.find_key_value(DICT[k], key_name + '.' + str(k))
                else:
                    if key_name + '.' + str(k) not in self.df_keys:
                        self.df_keys.append(key_name + '.' + str(k))
                    k_ = key_name.split('.')
                    if k_[-1] in ['ObjectName', 'WorldPoint', 'ObjectPoint']: 
                      #print([*k_[:-1], k_[-1][0].lower()+k_[-1][1:]])
                      key_name = '.'.join([*k_[:-1], k_[-1][0].lower()+k_[-1][1:]])
                    self.df_dict[key_name + '.' + str(k)] = v

            return self.df_dict

        except Exception as err:
            print('The error is:', err)

    def insert_rows_in_sme(self):
        self.sme_list.append(self.df_dict)
        
    def insert_rows_in_opti(self):
        self.opti_list.append(self.df_dict)

    def reset_row_dict(self):
        self.df_dict = dict()

    def set_df(self):
        return pd.DataFrame(self.sme_list), pd.DataFrame(self.opti_list)

    def save_csv(self, PATH: str = './'):
        self.df.to_csv(PATH + '/GTTestLog.csv', index=False)
