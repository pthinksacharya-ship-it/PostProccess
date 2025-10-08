import main
import pytest
from modules.logger import *
from pytestqt.qtbot import QtBot

MPIC_VIDEO_OPTION = "MPIC Video"
SUPERIMPOSED_VIDEO_OPTION = "Superimposed Video"
MPIC_KINECT_OPTION = "MPIC + Kinect"
MPIC_OPTITRACK_OPTION = "MPIC + Optitrack"
ALL_VIDEOS_OPTION = "All Videos"


#
# ####
# import os
# import cv2
# def is_video_corrupt(file_path):
#     try:
#         cap = cv2.VideoCapture(file_path)
#         if not cap.isOpened():
#             return True  # File is corrupt or cannot be opened
#         else:
#             return False  # File is not corrupt
#     except:
#         return True  # File is corrupt
# folder_path = r'C:\Users\VIGNAKU\Desktop\temp\Depth_temp\unit_video_testing\V223_345_1043121229_20231018_160540\Videos\\'
# file_names = ['V223_345_1043121229_20231018_160540depth_0.mp4', 'V223_345_1043121229_20231018_160540depth_1.mp4', 'V223_345_1043121229_20231018_160540depth_2.mp4', 'V223_345_1043121229_20231018_160540depth_3.mp4']
# # Replace these with the paths to your video files
#
# corrupt_files = []
#
# for file in file_names:
#     file_path = os.path.join(folder_path, file)
#     if is_video_corrupt(file_path):
#         corrupt_files.append(file_path)
#
# if corrupt_files:
#     print("The following video files are corrupt or cannot be opened:")
#     for file in corrupt_files:
#         print(file)
# else:
#     print("None of the video files are corrupt.")
#
#
# ####

@pytest.fixture()
def app(qtbot):
    logger = Logger("BIST-A", "bist-a.log")
    test_hello_app = main.MainWindow(logger)
    # test_hello_app = main.MainWindow()
    qtbot.addWidget(test_hello_app)
    # assert isinstance(test_hello_app,main.MainWindow(logger))
    # print(test_hello_app.logger)
    return test_hello_app

def test_all_label(app):
    print("checking all the fixed lables")
    assert app.ui.no_parallel_processes_label.text() == u"No of Parallel Processes"
    assert app.ui.rec_dir_label.text() == u"Recordings Path"
    assert app.ui.out_dir_label.text() == u"Video/Statistics Path"
    assert app.ui.video_type_label.text() == u"Video Type"
    assert app.ui.synced_frame_sampler_label.text() == u"Bin File Processing Interval"
    assert app.ui.vid_resolution_label.text() == u"Video Resolution"
    assert app.ui.filter_video_text.text() == u"Filter Videos"
    print("checking all the checkbox texts")
    assert app.ui.fiducial_pt_checkbox.text() == u"Draw Fiducial Points"
    assert app.ui.face_mesh_checkbox.text() == u"Draw Face Mesh"
    assert app.ui.optitrack_markers_checkbox.text() == u"Draw OT Markers"
    assert app.ui.only_tagged_frame_checkbox.text() == u"Only Tagged Frames"
    print("checking all the button texts")
    assert app.ui.open_video_gen_video_stat_button.text() == u"  Generate Video + Statistics"
    assert app.ui.open_video_gen_video_only_widget_button.text() == u"  Generate Only Video         "
    assert app.ui.open_video_gen_stat_only_widget_button.text() == u"  Generate Only Statistics    "
    assert app.ui.open_viewer_3d_widget_button.text() == u"  3D Visualization               "
    assert app.ui.open_video_gen_progress_widget_button.text() == u"  Progress                          "
    assert app.ui.select_all_button.text() == u" Select All"
    assert app.ui.remove_all_button.text() == u" Remove All"
    assert app.ui.start_generating_button.text() == u" Start Generating"
    assert app.ui.schedule_for_run_button.text() == u" Schedule for Run"
    assert app.ui.cancel_schedule_button.text() == u" Cancel"
    print("assert other element texts")
    assert app.ui.bist_a_logo_label.text() == u"BIST ANALYZER"
    assert app.ui.groupBox.title() == u"System Settings"
    assert app.ui.video_settings_group_box.title() == u"Video / Statistics Settings"
    assert app.ui.groupBox_3.title() == u"Files Selector"
    app.ui.video_type_combobox.setCurrentIndex(0)
    assert app.ui.video_type_combobox.currentText() == u"MPIC Video"
    assert app.ui.vid_resolution_combobox.currentText() == u"1296 x 972"
    print("changing the combo box to kinect and checking the labels")
    app.ui.video_type_combobox.setCurrentIndex(1)
    assert app.ui.video_type_combobox.currentText() == u"Superimposed Video"
    assert app.ui.filter_video_combobox.currentText() == u"MPIC + Kinect"

    app.ui.video_type_combobox.setCurrentIndex(0)

@pytest.fixture()
def prerequisites_for_kinect_testcases(app):

    app.ui.rec_directory_line_edit.setText("C:\\Users\\vingopa\\Desktop\\recordings\\test_recording")
    app.ui.out_dir_line_edit.setText("C:\\Users\\vingopa\\Desktop\\recordings\\Output_video")
    # assert app.ui.rec_directory_line_edit.text() == u"C:\\Users\\vingopa\\Desktop\\recordings\\test_recording"
    # assert app.ui.out_dir_line_edit.text() == u"C:\\Users\\vingopa\\Desktop\\recordings\\Output_video"
    app.ui.no_of_process_spinbox.setValue(4)
    app.ui.synced_frame_sampler_spinbox.setValue(30)
    app.ui.vid_resolution_combobox.setCurrentIndex(0)
    app.ui.video_type_combobox.setCurrentText(SUPERIMPOSED_VIDEO_OPTION)


def test_kinect_assersions(app,prerequisites_for_kinect_testcases):
##super imposed
    assert app.ui.rec_directory_line_edit.text() == u"C:\\Users\\vingopa\\Desktop\\recordings\\test_recording"
    assert app.ui.out_dir_line_edit.text() == u"C:\\Users\\vingopa\\Desktop\\recordings\\Output_video"
    expected_out = ['V177_0005_1202227212_20230802_171054',
                    'V177_8774_1404721770_20230801_120309']
    assert len(app.ui.all_recording_checkboxes) == 2
    for item in app.ui.all_recording_checkboxes:
        # print(item.text())
        assert item.text() in expected_out
    print("passed the item testing part")
    # reset_application(app)

# def test_reset_application(app):
#     app.ui.rec_directory_line_edit.setText("")
#     assert app.ui.rec_directory_line_edit.text() == u""
#     app.ui.out_dir_line_edit.setText("")
#     assert app.ui.out_dir_line_edit.text() == u""
#     app.ui.video_type_combobox.setCurrentIndex(0)
#     assert app.ui.video_type_combobox.currentText() == u"MPIC Video"



def test_kinect_output(app,prerequisites_for_kinect_testcases):
    app.ui.select_all_button.click()
    app.ui.start_generating_button.click()
    print("entering the for loop")
    # for item in app.ui.all_recording_checkboxes:
    app.ui.video_gen_progress_bar.valueChanged.connect(video_completed)
    # app.ui.report_gen_progress_bar.valueChanged.connect(video_completed)

# ### Mpic
#     app.ui.video_type_combobox.setCurrentText(MPIC_VIDEO_OPTION)
#     expected_out = ['X118_596_1014914679_20230808_100526',
#                     'X118_596_1020215071_20230808_093650',
#                     'X118_596_1062944942_20230808_100006',
#                     'X118_596_1067591007_20230808_095738']
#     assert len(app.ui.all_recording_checkboxes) == 4
#     for item in app.ui.all_recording_checkboxes:
#         # print(item.text())
#         assert item.text() in expected_out

def video_completed(value):
    print("entered the function")
    # print("the value is",value)


##################3

####
import os
import cv2
def is_video_corrupt(file_path):
    try:
        cap = cv2.VideoCapture(file_path)
        if not cap.isOpened():
            return True  # File is corrupt or cannot be opened
        else:
            return False  # File is not corrupt
    except:
        return True  # File is corrupt


def test_video_corrupt(app):
    app.ui.rec_directory_line_edit.setText("C:\\Users\\VIGNAKU\\Desktop\\recordings")
    app.ui.out_dir_line_edit.setText("C:\\Users\\VIGNAKU\\Desktop\\temp\\Depth_temp")

    ###super imposed
    app.ui.video_type_combobox.setCurrentText(SUPERIMPOSED_VIDEO_OPTION)

    app.ui.start_generating_button.click()



    # folder_path = r'C:\Users\VIGNAKU\Desktop\temp\Depth_temp\unit_video_testing\V223_345_1043121229_20231018_160540\Videos\\'
    # file_names = ['V223_345_1043121229_20231018_160540depth_0.mp4', 'V223_345_1043121229_20231018_160540depth_1.mp4',
    #               'V223_345_1043121229_20231018_160540depth_2.mp4', 'V223_345_1043121229_20231018_160540depth_3.mp4']
    # # Replace these with the paths to your video files
    #
    # corrupt_files = []
    #
    # for file in file_names:
    #     file_path = os.path.join(folder_path, file)
    #     if is_video_corrupt(file_path):
    #         corrupt_files.append(file_path)
    #
    # if corrupt_files:
    #     print("The following video files are corrupt or cannot be opened:")
    #     for file in corrupt_files:
    #         print(file)
    # else:
    #     print("None of the video files are corrupt.")




