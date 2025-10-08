from PyQt5.QtCore import *

import pandas as pd
import plotly.express as px
from plotly.graph_objs import Figure
from plotly.subplots import make_subplots
import plotly.graph_objects as go
# fig.add_trace( ... )
# fig.update_layout( ... )

import dash
from dash import html, dcc



# from ValidationEngine import validation_criteria


class FrameConsistencyValidation(QObject):
    fig: Figure
    # Validation status signal
    # FAIL = 0
    # PASS = 1
    # ERROR = 2
    # RUNNING = 3
    validation_status = Signal(int)

    def __init__(self):
        self.validation_result = {'MPIC_FRAME_CONSISTENCY_VALIDATION': {}, 'OPTI_FRAME_CONSISTENCY_VALIDATION': {}, 'KINECT_FRAME_CONSISTENCY_VALIDATION': {}}
        self.fig = make_subplots(rows=3, cols=2, subplot_titles=tuple([' ' for i in range(6)]))

        # print(dir(self.fig))
        self.count_row = self.count_col = 0
        self.count = 0

    def __plot_graph__(self):
        app = dash.Dash()
        app.layout = html.Div([
            dcc.Graph(figure=self.fig)
        ])

        app.run_server(debug=False, use_reloader=True)

    def __filter_data__(self, df, col):
        # print('---', df.shape, col)
        df.dropna(subset=[col], inplace=True)
        # print('++++', df.shape)
        df.sort_values(by=[col], inplace=True)
        df.reset_index(inplace=True)
        df = df.drop('index', axis=1)
        # print(df.values)
        return df

    def __trace_plot__(self, df, title):
        # print(title)
        row = self.count_row + 1
        col = self.count_col + 1
        # print(row, col)
        cols_list = df.columns
        self.fig.add_trace(trace = go.Scatter(x = df[cols_list[0]], y = df[cols_list[1]], mode="lines"), row=row, col=col)
        self.count_col = col
        self.count_col = self.count_col%2
        if not self.count_col: self.count_row += 1
        self.fig.update_xaxes(title_text=cols_list[0], row=row, col=col, automargin="width")
        self.fig.update_yaxes(title_text=cols_list[1], row=row, col=col, automargin="width")
        # print(self.count_col+self.count_row)
        # print(self.fig.layout)
        self.fig.layout.annotations[self.count].update(text=title)
        self.count += 1
        # fig.show()

    def __frame_drop__(self, df, flag=None):
        drop_flag_list = [[0 for j in range(len(df) - 1)] for i in range(len(df.columns))]
        frame_drops = [[0 for j in range(len(df) - 1)] for i in range(len(df.columns))]
        # sequence_drop_flag_list = [0 for i in range(len(df)-1)]
        # print(df)
        for col_idx in range(len(df.columns)):
            for idx in range(len(df) - 1):
                diff = df.iloc[idx + 1, col_idx] - df.iloc[idx, col_idx]
                if int(df.iloc[idx + 1, col_idx] - df.iloc[idx, col_idx]) != 1: drop_flag_list[col_idx][idx] = 1
                # if int(df.loc[idx + 1, 'SequenceNumber'] - df.loc[idx, 'SequenceNumber']) != 1: sequence_drop_flag_list[idx] = 1
                frame_drops[col_idx][idx] = diff

        if flag == 'MPIC':
            title = ['MPIC Frame Number Drop Rate', 'MPIC Sequence Number Drop Rate']
            for row in range(len(drop_flag_list)):
                plot_df = pd.DataFrame(
                    {'Data Points': [i for i in range(len(drop_flag_list[row]))],
                     'Frame Drop Flag': drop_flag_list[row]})

                self.__trace_plot__(plot_df, title[row])
            return {'MPIC_FRAME_NUMBER_DROP_COUNT': sum(drop_flag_list[0]),
                    'MPIC_FRAME_NUMBER_DROPS_PERCENTAGE': sum(drop_flag_list[0]) / len(drop_flag_list[0]) * 100,
                    'MPIC_SEQUENCE_NUMBER_DROP_COUNT': sum(drop_flag_list[1]),
                    'MPIC_SEQUENCE_NUMBER_DROP_PERCENTAGE': sum(drop_flag_list[1]) / len(drop_flag_list[1]) * 100}

        elif flag == 'OPTI':
            title = ['OptiTrack Frame Number Drop Rate']
            for row in range(len(drop_flag_list)):
                plot_df = pd.DataFrame(
                    {'Data Points': [i for i in range(len(drop_flag_list[row]))],
                     'Frame Drop Flag': drop_flag_list[row]})

                self.__trace_plot__(plot_df, title[row])
            return {'OPTI_FRAME_NUMBER_DROP_COUNT': sum(drop_flag_list[0]),
                    'OPTI_FRAME_NUMBER_DROPS_PERCENTAGE': sum(drop_flag_list[0]) / len(drop_flag_list[0]) * 100}

        elif flag == 'KINECT':
            title = ['Kinect Frame Number Drop Rate']
            for row in range(len(drop_flag_list)):
                plot_df = pd.DataFrame(
                    {'Data Points': [i for i in range(len(drop_flag_list[row]))],
                     'Frame Drop Flag': drop_flag_list[row]})

                self.__trace_plot__(plot_df, title[row])
            return {'KINECT_FRAME_NUMBER_DROP_COUNT': sum(drop_flag_list[0]),
                    'KINECT_FRAME_NUMBER_DROPS_PERCENTAGE': sum(drop_flag_list[0]) / len(drop_flag_list[0]) * 100}
        else:
            return None

    def __time_trigger__(self, df, flag=None):
        if flag == 'MPIC':
            true_val = 1 / 54
            delta = 2
        elif flag == 'OPTI':
            true_val = 1 / 120
            delta = 1
        min_threshold = true_val - delta
        max_threshold = true_val + delta
        array = [0 for i in range(len(df) - 1)]
        time_difference_array = [0 for i in range(len(df) - 1)]

        for idx in range(len(df) - 1):
            time_difference_array[idx] = df.iloc[idx + 1] - df.iloc[idx]
            if abs(df.iloc[idx + 1] - df.iloc[idx]) > max_threshold or abs(
                df.iloc[idx + 1] - df.iloc[idx]) < min_threshold: array[idx] = 1
            if abs(df.iloc[idx + 1] - df.iloc[idx]) > 2 * true_val: array[idx] = 0

        if flag == 'MPIC':
            title = 'MPIC Trigger Rate'
            plot_df = pd.DataFrame(
                {'Data Points': [i for i in range(len(time_difference_array))],
                 'Time Difference two consecutive frames': time_difference_array})

            self.__trace_plot__(plot_df, title)
            # return {'MPIC_NON-UNIFORM_TRIGGER_ARRAY':array, 'MPIC_NON-UNIFORM_TRIGGER_COUNT':sum(array)}
            return {'MPIC_NON-UNIFORM_TRIGGER_COUNT': sum(array),
                    'MPIC_NON-UNIFORM_TRIGGER_PERCENTAGE': sum(array)/len(array)}

        elif flag == 'OPTI':
            title = 'OptiTrack Non-Uniform Trigger Rate'
            plot_df = pd.DataFrame(
                {'Data Points': [i for i in range(len(array))],
                 'Tigger Failed Flag': array})

            self.__trace_plot__(plot_df, title)
            # return {'MPIC_NON-UNIFORM_TRIGGER_ARRAY':array, 'MPIC_NON-UNIFORM_TRIGGER_COUNT':sum(array)}
            return {'OPTI_NON-UNIFORM_TRIGGER_COUNT': sum(array),
                    'OPTI_NON-UNIFORM_TRIGGER_PERCENTAGE': sum(array)/len(array)}

        elif flag == 'KINECT':
            title = 'Kinect Non-Uniform Trigger Rate'
            plot_df = pd.DataFrame(
                {'Data Points': [i for i in range(len(array))],
                 'Tigger Failed Flag': array})

            self.__trace_plot__(plot_df, title)
            # return {'MPIC_NON-UNIFORM_TRIGGER_ARRAY':array, 'MPIC_NON-UNIFORM_TRIGGER_COUNT':sum(array)}
            return {'KINECT_NON-UNIFORM_TRIGGER_COUNT': sum(array),
                    'KINECT_NON-UNIFORM_TRIGGER_PERCENTAGE': sum(array)/len(array)}

        else:
            return None

    def __MPIC_Frame_Drops_Validation(self, df, data):
        filtered_data = df[['frameNumber', 'SequenceNumber']].copy(deep=True)
        filtered_data = self.__filter_data__(filtered_data, 'frameNumber')
        # print(len(filtered_data))
        return self.__frame_drop__(filtered_data, flag='MPIC')

    def __MPIC_Uniform_Trigger_Validation(self, df, data):
        filtered_data = df[['frameNumber', 'timestamp']].copy(deep=True)
        filtered_data = self.__filter_data__(filtered_data, 'frameNumber')
        return self.__time_trigger__(filtered_data['timestamp'], flag='MPIC')

    def __OptiTrack_Frame_Drop_Validation(self, df, data):
        filtered_data = df[['sOptiTrack.FrameNumber']].copy(deep=True)
        # print('xxxx', filtered_data.shape)
        filtered_data = self.__filter_data__(filtered_data, 'sOptiTrack.FrameNumber')
        # print(filtered_data.columns)
        return self.__frame_drop__(filtered_data, flag='OPTI')

    def __OptiTrack_Uniform_Trigger_Validation(self, df, data):
        filtered_data = df[['sOptiTrack.FrameNumber', 'sOptiTrack.Timestamp']].copy(deep=True)
        # print('oooo', filtered_data.shape)
        filtered_data = self.__filter_data__(filtered_data, 'sOptiTrack.FrameNumber')
        # print(filtered_data.columns)
        return self.__time_trigger__(filtered_data['sOptiTrack.Timestamp'], flag='OPTI')

    def __Kinect_Frame_Drop_Validation(self, df, data):
        pass

    def __Kinect_Uniform_Trigger_Validation(self, df, data):
        pass

    def validate(self, df, data):
        # self.validation_status.emit(3)
        self.validation_result['MPIC_FRAME_CONSISTENCY_VALIDATION'][
            'MPIC_Frame_Drops_Validation'] = self.__MPIC_Frame_Drops_Validation(df, data)
        self.validation_result['MPIC_FRAME_CONSISTENCY_VALIDATION'][
            'MPIC_Uniform_Trigger_Validation'] = self.__MPIC_Uniform_Trigger_Validation(df, data)
        self.validation_result['OPTI_FRAME_CONSISTENCY_VALIDATION'][
            'OptiTrack_Frame_Drops_Validation'] = self.__OptiTrack_Frame_Drop_Validation(df, data)
        self.validation_result['OPTI_FRAME_CONSISTENCY_VALIDATION'][
            'OptiTrack_Uniform_Trigger_Validation'] = self.__OptiTrack_Uniform_Trigger_Validation(df, data)
        self.fig.update_layout(height=1000, width=1300, title_text="Frame Consistency Validation", showlegend=False)
        self.__plot_graph__()


        self.validation_result['KINECT_FRAME_CONSISTENCY_VALIDATION'][
            'KINECT_Frame_Drops_Validation'] = {}

        self.validation_result['KINECT_FRAME_CONSISTENCY_VALIDATION'][
            'KINECT_Uniform_Trigger_Validation'] = {}
        # self.__Kinect_Frame_Drop_Validation(df, data)
        # self.__Kinect_Uniform_Trigger_Validation(df, data)
        return self.validation_result


if __name__ == '__main__':
    obj = FrameConsistencyValidation()

    df = pd.read_csv(r'C:\Users\YAMKOTA\Downloads\ValidationEngine\all_data.csv', low_memory=False)
    # print(df)
    print(obj.validate(df, ''))
    # print(obj.validation_result)


    import plotly.io as pio

# print(df['sOptiTrack.FrameNumber'].values))
