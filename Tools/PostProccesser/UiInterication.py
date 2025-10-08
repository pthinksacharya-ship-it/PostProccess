import os.path
import sys
import shutil
from Interfaces.Interfaces import InterUiInteractionPostProcessing
from Instanciter.Instanceaes import Objects
from PyQt5.QtCore import QDate, Qt, pyqtSignal, QThread, QObject
# from Tools.BIST_A.RecordingAnalyzer import Analyze
from PyQt5.QtWidgets import ( QFileDialog,QMessageBox)
from CustomWidget.DataViwer import DataViewer
from multiprocessing import  Queue
from concurrent.futures import ThreadPoolExecutor
from Utillites.getRest_file_paths import GetRestFilePaths


class Worker(QObject):
    progress = pyqtSignal(int)
    finished = pyqtSignal()
    error = pyqtSignal(str)
    show_data_viewer = pyqtSignal(object, str, object)
    metadata_updated = pyqtSignal()
    startZippingSignal = pyqtSignal()
    folder_created = pyqtSignal()


    def __init__(self,PostProcessorUI,UiUpdates,PostProccesingDriver):
        super().__init__()
        self.ui = PostProcessorUI
        self.postProccesingDriver = PostProccesingDriver
        self.uiUpdates = UiUpdates
        self.queue = Queue()
        self.executor = ThreadPoolExecutor(max_workers=1)
        self.input_folder = None
        self.out_put_folder = None
        self.greater_then_date = None
        self.metascanOutput = None
        self.isMetadataUpdated = False
        progressBarValue = 0



    def check_box_update(self, checkBoxName, isSucess, inProgress):
        try:
            self.ui.logger.info("Check box update")
            self.ui.logger.info(f"Updating checkBox for the tool {checkBoxName} and result is {isSucess}")
            if isSucess:
                checkBoxName.setChecked(isSucess)
            elif inProgress:
                checkBoxName.setStyleSheet("""QCheckBox::indicator:unchecked {
                                                    border: 2px solid Orange;
                                                    background: Orange;
                                                    border-radius: 5px;
                                                }""")
            else:
                checkBoxName.setStyleSheet("""QCheckBox::indicator:unchecked {
                                    border: 2px solid red;
                                    background: red;
                                    border-radius: 5px;
                                }""")

                checkBoxName.setChecked(isSucess)

        except Exception as e:
            self.ui.logger.error(f"Exception in check_box_update: {e}")


    def transfer_remaing_recordings(self, input_folder, output_folder):
        try:
            # leftover_recordings = []
            self.ui.logger.info("Transfer remaing recordings started")
            sampled_recordings = os.listdir(output_folder)
            for folder in os.listdir(input_folder):
                if '.' not in folder and folder not in sampled_recordings:
                    self.progress.emit(3)
                    self.ui.logger.info(f"Transferring {folder} To {os.path.join(output_folder, folder)}")
                    shutil.copytree(os.path.join(input_folder, folder), os.path.join(output_folder, folder), dirs_exist_ok=True)

            self.ui.logger.info("Transfer remaing recordings ended successfully.")
        except Exception as e:
            self.ui.logger.error(f"Exception in transfer_remaing_recordings: {e}")

    def recordinglist(self, input_folder):
        try:
            self.ui.logger.info("Record listing started")
            recordingFolders = []
            for folder in os.listdir(input_folder):
                if '.' not in folder and  os.path.isdir(os.path.join(input_folder, folder, 'Binary')) and  os.path.isdir(os.path.join(input_folder, folder, 'Files')):
                    recordingFolders.append(folder)
                else:
                    self.ui.logger.info(f"Binary or Files is missing folder: {folder}")
            return recordingFolders
        except Exception as e:
            self.ui.logger.error(f"Exception in recordinglist: {e}")

    def run(self):
        try:
            # Analyze(r'C:\Users\ACHARPR\Desktop\1013\Tests_0000', r'C:\Users\ACHARPR\Desktop', ['V297_456_1063799546_20250707_174030','V297_456_1069646936_20250707_190333'])
            self.uiUpdates.disable_enable_button(False)
            # GetRestFilePaths.get_rest_file_paths(self.input_folder, self.ui.logger)
            dir_Name = self.input_folder.split('/')[-1].split('\\')[0]
            self.ui.progressBar.setVisible(True)
            self.out_put_folder = os.path.join(self.out_put_folder,dir_Name)
            self.sqlit3folder = os.path.join(os.path.join(self.out_put_folder,"Updated_Sqlite3"))
            self.progress.emit(1)
            if not os.path.isdir(self.out_put_folder):
                self.ui.logger.info(f"Creating output folder {self.out_put_folder}")
                os.makedirs(self.out_put_folder)
            self.progress.emit(1)

            if not os.path.isdir(self.sqlit3folder):
                self.ui.logger.info(f"Creating output folder {self.sqlit3folder}")
                os.makedirs(self.sqlit3folder)
                self.ui.logger.info(f"Created output folder {self.sqlit3folder}")

            if not os.path.isdir(os.path.join(self.out_put_folder, "Collection Evidence")):
                self.ui.logger.info('Collection Evidence folder not found Creating it......')
                os.makedirs(os.path.join(self.out_put_folder, "Collection Evidence"))
                self.ui.logger.info('Collection Evidence folder Created Scuessfully')
            self.progress.emit(5)
            self.metascanOutput = os.path.join(self.out_put_folder, "Collection Evidence")
            self.check_box_update(self.ui.metascan_check_box, False, True)
            self.result_dataframe ,self.metaDataErrorSheet ,self.metaScanIsSucess = self.postProccesingDriver.metaScan_tragger(self.input_folder,self.metascanOutput,self.greater_then_date)
            try:
                if self.metaScanIsSucess and self.metaDataErrorSheet.shape[0] > 0:
                    self.show_data_viewer.emit(
                        self.postProccesingDriver.sqlite3_paths_list[0],
                        self.sqlit3folder,
                        self.metaDataErrorSheet
                    )
                
            except Exception as e:
                self.ui.logger.error(f"Exception in view_data function: {str(e)}")
            self.check_box_update(self.ui.metascan_check_box, self.metaScanIsSucess, False)
            self.check_box_update(self.ui.sampling_check_box, False, True)
            self.progress.emit(1)
            self.sampaling_result, error_collector = self.postProccesingDriver.sampaling_tragger(self.input_folder,self.out_put_folder )
            self.transfer_remaing_recordings(self.input_folder,self.out_put_folder)
            self.progress.emit(1)
            self.check_box_update(self.ui.sampling_check_box, self.sampaling_result, False)
            recording_list = self.recordinglist(self.input_folder)
            self.ui.logger.info(f"Recording list: {len(recording_list)}::::{recording_list}")
            self.bistA_input = self.out_put_folder
            self.check_box_update(self.ui.bista_check_box, False, True)
            self.progress.emit(1)
            self.postProccesingDriver.bista_tragger(self.bistA_input, self.bistA_input, recording_list)
            self.progress.emit(1)
            self.check_box_update(self.ui.bista_check_box, True, False)


        except Exception as e:
            self.error.emit(str(e))

    def start_filetrasfering(self):
        try:
            self.ui.logger.info("Creating folder and zip started")
            self.check_box_update(self.ui.folder_careter_check_box, False, True)
            self.progress.emit(1)
            rest_file_dict = GetRestFilePaths.get_rest_file_paths(self.input_folder, self.ui.logger)
            self.progress.emit(1)
            self.isFolderStructureCreatedSuccess = self.postProccesingDriver.folder_file_transfer_creater_tragger(
                rest_file_dict, self.out_put_folder)
            self.progress.emit(1)
            self.check_box_update(self.ui.folder_careter_check_box, self.isFolderStructureCreatedSuccess, False)
            self.uiUpdates.disable_enable_button(True)
            self.folder_created.emit()
            self.ui.logger.info("Creating folder and zip ended successfully")
        except Exception as e:
            self.ui.logger.error(f"Exception in create_folder_and_zip: {e}")

    def startZipping(self):
        try:
            self.ui.logger.info("Started Zipping")
            self.check_box_update(self.ui.folder_zip_check_box, False, True)
            self.postProccesingDriver.zipping_trigger(self.out_put_folder)
            self.check_box_update(self.ui.folder_zip_check_box, True, False)
            self.finished.emit()
        except Exception as e:
            self.ui.logger.error(f"Exception in start_zipping: {e}")




class UiInteraction(InterUiInteractionPostProcessing):

    def __init__(self,UiUpdates,PostProcessorUI,PostProccesingDriver):
        super().__init__()
        self.ui = PostProcessorUI()
        self.postProccesingDriver = PostProccesingDriver
        self.uiUpdates = UiUpdates(self.ui)
        self.queue = Queue()
        self.executor = ThreadPoolExecutor(max_workers=1)
        self.input_folder = None
        self.out_put_folder = None
        self.greater_then_date = None
        self.single_slot_collection()
        self.metascanOutput = None
        self.metadata_updated_flag = False
        self.folder_created_flag = False

    def toggle_calendar(self, show: bool):
        if show:
            self.ui.dateHolderHlayout.addWidget(self.ui.calendar)
            self.ui.dateHolderHlayout.addWidget(self.ui.date_holder_lable)
            self.ui.calendar.show()
            self.ui.date_holder_lable.show()
        else:
            self.ui.dateHolderHlayout.removeWidget(self.ui.calendar)
            self.ui.dateHolderHlayout.removeWidget(self.ui.date_holder_lable)
            self.ui.calendar.setParent(None)
            self.ui.date_holder_lable.setParent(None)
        self.ui.adjustSize()




    def popUpJudgeMent(self, popUpReaction):
        try:
            self.ui.logger.info("popUpJudgeMent started")
            if not popUpReaction.text() == "OK":
                self.ui.logger.info(f"popUpJudgeMent: {popUpReaction.text()}")
            else:
                self.ui.logger.info(f"popUpJudgeMent: {popUpReaction.text()}")
            self.ui.logger.info("popUpJudgeMent ended sucessfully.")
        except Exception as e:
            self.ui.logger.error(f"Exception in popUpJudgeMent: {e}")

    def message_display(self, type, message, tittleOfMessage, buttons):
        try:
            self.ui.msg.setIcon(type)
            self.ui.msg.setTextFormat(Qt.TextFormat.RichText)
            designed_message = f"<div align='center'>{message}</div>"
            self.ui.msg.setText(designed_message)
            self.ui.msg.setWindowTitle(tittleOfMessage)
            self.ui.msg.setStandardButtons(buttons)
            self.ui.msg.buttonClicked.connect(self.popUpJudgeMent)
            return self.ui.msg.exec() == QMessageBox.Ok
        except Exception as e:
            self.ui.logger.info(f"Exception in message_display: {e}")

    def testButton(self):
        self.ui.logger.info("Test Button")

    


    def select_input_folder(self):
        try:
            self.ui.logger.info("Select Input Folder")
            self.input_folder = QFileDialog.getExistingDirectory(None, "Select Folder")

            if self.input_folder:
                self.message_display(QMessageBox.Icon.Information, f"<b>Input Folder</b><br>{self.input_folder}",
                                     "Selected Input Folder", QMessageBox.StandardButton.Ok)
                self.ui.logger.info(f"Selected Input Folder: {self.input_folder}")
            else:
                self.message_display(QMessageBox.Icon.Critical, f"No Input Folder selected", "ERROR", QMessageBox.StandardButton.Ok)
            self.update_run_state()
        except Exception as e:
            self.ui.logger.error(f"Exception in select_input_folder: {e}")

    def select_output_folder(self):
        try:
            self.ui.logger.info("Select Output Folder")
            self.out_put_folder = QFileDialog.getExistingDirectory(None, "Select Folder")
            if self.out_put_folder:
                self.message_display(QMessageBox.Icon.Information, f"<b>OutPut Folder</b><br>{self.out_put_folder}",
                                     "Selected Output Folder", QMessageBox.StandardButton.Ok)
                self.ui.logger.info(f"Selected Output Folder: {self.out_put_folder}")
            else:
                self.message_display(QMessageBox.Icon.Critical, f"No Output Folder selected", "ERROR", QMessageBox.StandardButton.Ok)
            self.update_run_state()
        except Exception as e:
            Objects.logger.error(f"Exception in select_output_folder: {e}")

    def visible_calendar(self):
        try:
            self.toggle_calendar(True)
            self.ui.date_holder_lable.setVisible(False)
            self.ui.select_date_push_button.setVisible(False)
            self.ui.logger.info("visible_calendar started")
            self.ui.calendar.setGridVisible(False)
            self.ui.calendar.setGeometry(10, 10, 800, 600)
            self.ui.calendar.setMaximumDate(QDate.currentDate())
            self.ui.logger.info("visible_calendar ended successfully")
        except Exception as e:
            self.ui.logger.error(f"Exception in visible_calendar: {e}")

    def update_run_state(self):
        try:
            self.ui.logger.info("Update Run Button")
            self.ui.run_button.setEnabled(
                bool(self.input_folder and self.out_put_folder and self.greater_then_date)
            )
        except Exception as e:
            self.ui.logger.error(f"Exception in update_run_state: {e}")

    def show_selected_date(self):
        try:

            self.ui.logger.info("show_selected_date started")
            self.selected_date = self.ui.calendar.selectedDate()
            self.greater_then_date = self.selected_date.toString("yyyy-MM-dd")
            self.ui.date_holder_lable.setText(self.greater_then_date)
            self.ui.date_holder_lable.setVisible(True)
            self.toggle_calendar(False)
            self.ui.select_date_push_button.setVisible(True)
            self.update_run_state()
            self.ui.logger.info("show_selected_date ended successfully")
        except Exception as e:
            self.ui.logger.error(f"Exception in show_selected_date: {e}")

    def single_slot_collection(self):
        try:
            self.ui.logger.info("Connecting Signals and Slots")
            self.ui.select_input_folder_button.clicked.connect(self.select_input_folder)
            self.ui.select_output_folder_button.clicked.connect(self.select_output_folder)
            self.ui.select_date_push_button.clicked.connect(self.visible_calendar)
            self.ui.calendar.selectionChanged.connect(self.show_selected_date)
            self.ui.run_button.clicked.connect(self.run_in_thread)
            # self.ui.run_button.clicked.connect(self.run)
            self.ui.logger.info("Signals and Slots connected successfully")
        except Exception as e:
            Objects.logger.error(f"Exception in single_slot_collection: {e}")

    def handle_worker_error(self, msg):
        self.ui.logger.error(f"Worker error: {msg}")



    def run_in_thread(self):
        file_list = os.listdir(self.input_folder)
        total_files = len(file_list)
        self.uiUpdates.total_files = total_files
        self.thread = QThread()
        self.worker = Worker(self.ui, self.uiUpdates, self.postProccesingDriver)
        # Set parameters before starting
        self.worker.input_folder = self.input_folder
        self.worker.out_put_folder = self.out_put_folder
        self.worker.greater_then_date = self.greater_then_date
        self.worker.moveToThread(self.thread)
        self.thread.started.connect(self.worker.run)
        self.worker.progress.connect(self.uiUpdates.progressBarUpdate)
        self.worker.show_data_viewer.connect(self.show_data_viewer_slot)
        self.worker.metadata_updated.connect(self.worker.start_filetrasfering)
        self.worker.startZippingSignal.connect(self.worker.startZipping)
        self.worker.folder_created.connect(self.on_folder_created)
        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)
        self.worker.error.connect(self.handle_worker_error)
        self.thread.start()

    def on_folder_created(self):
        self.ui.logger.info("Folder created flag set")
        self.folder_created_flag = True
        self.check_if_ready_to_zip()

    def check_if_ready_to_zip(self):
        if self.metadata_updated_flag and self.folder_created_flag:
            self.ui.logger.info("Both metadata and folder structure ready. Starting zipping...")
            self.worker.startZipping()

    def update_the_metadata_update_flag(self):
        self.ui.logger.info("update_the_metadata_update_flag")
        self.check_if_ready_to_zip()
        self.metadata_updated_flag = True
        self.worker.metadata_updated.emit()

    def show_data_viewer_slot(self, sqlite_path, sqlit3folder, metaDataErrorSheet):
        try:
            self.viewer = DataViewer(sqlite_path, sqlit3folder, metaDataErrorSheet)
            self.viewer.closed.connect(self.update_the_metadata_update_flag)
            self.viewer.show()

        except Exception as e:
            self.ui.logger.error(f"Exception in show_data_viewer_slot: {str(e)}")

