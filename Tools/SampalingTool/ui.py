import sys
import os
import re
import math
import ctypes
import traceback
from pathlib import Path
from datetime import datetime
from Tools.SampalingTool.config_handler import load_config, save_config
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QFileDialog, QComboBox, QListWidget, QListWidgetItem,
    QGroupBox, QProgressBar, QMessageBox, QGridLayout, QTextEdit,
    QStackedWidget, QDialog
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal,QTimer
from Tools.SampalingTool.backend import process_car_recording_folder, get_acqui_data
from Tools.SampalingTool.logger import Logger


class WorkerThread(QThread):
    """
    Threaded worker to handle processing of recording folders without freezing the UI.
    Emits progress and log updates to the main thread.
    """
    progress_update = pyqtSignal(str, str)
    log_update = pyqtSignal(str, str)
    storage_error = pyqtSignal(str, float, float)



    def __init__(self, folders, output_dir, num_workers):
        super().__init__()
        Logger.log_message(f"Started for WorkerTread", "INFO")
        self.folders = folders
        self.output_dir = Path(output_dir)
        self.num_workers = num_workers

    def run(self):
        """Process each folder and emit progress and log updates."""
        print(f"Started", "INFO")
        for  folder in self.folders:
            print(f"Started for {folder}","INFO")
            folder_path = Path(folder)
            folder_name = folder_path.name

            collection_type, isinTrainset = get_acqui_data(folder)
            # Emit progress that this folder has started processing
            print("In Progress", folder_name)
            print(f"Started processing: {folder_name}", "INFO")

            try:
                # Call the backend processing function
                success = process_car_recording_folder(folder_path, self.output_dir, self.num_workers)

                if collection_type not in ["MPIC_DMS_Eye_Tracking_Gaze", "MPIC_DMS_HO", "MPIC_DMS_HEAD_POSITION","DMS_EyeGazeLab"]:
                    status = "Failed"
                    print(f"Collection Type: {collection_type} is not valid for sampling. Skipping processing.", "ERROR")

                if success:
                    print(f"Completed: {folder_name}", "SUCCESS")
                    status = "Completed"
                    print(status, folder_name)
                else:
                    print(f"Failed: {folder_name}", "ERROR")
                    status = "Failed"
                    print(status, folder_name)

            except Exception as e:
                error_msg = str(e)
                print(f"Error processing {folder_name}: {error_msg}", "ERROR")

                if "Tagging_Info.xml is empty" in error_msg:
                    print(f"Tagging_Info.xml  {folder_name}. Skipping processing.", "ERROR")
                    status = "Failed"
                    print(status, folder_name)
                    continue

                # Check if this is a storage error
                if "Insufficient storage" in error_msg:
                    try:
                        match = re.search(r"Available: (\d+\.\d+) GB, Required: (\d+\.\d+) GB", error_msg)
                        if match:
                            available = float(match.group(1))
                            required = float(match.group(2))
                            status = "Failed"
                            print( status, folder_name)
                            print(folder_name, available, required)
                            print(f"Insufficient Storage for Sampling of {folder_name}: Available {available:.2f} GB, Required {required:.2f} GB", "ERROR")
                    except:
                        pass
                
            

                # self.log_update.emit(traceback.format_exc(), "DEBUG")
                status = "Failed"

            # Emit final status for this folder
            # self.progress_update.emit(idx, status, folder_name)


class SettingsDialog(QDialog):
    """Dialog for editing configuration settings"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Configuration Settings")
        self.setMinimumWidth(500)
        self.setMinimumHeight(300)

        # Main layout
        layout = QVBoxLayout()

        # Settings grid
        settings_layout = QGridLayout()

        # SIZES section
        settings_layout.addWidget(QLabel("<b>SIZES Section</b>"), 0, 0, 1, 2)

        settings_layout.addWidget(QLabel("EG Bin Size:"), 1, 0)
        self.eg_bin_size_field = QLineEdit()
        settings_layout.addWidget(self.eg_bin_size_field, 1, 1)

        settings_layout.addWidget(QLabel("HO/HP Bin Size:"), 2, 0)
        self.ho_hp_bin_size_field = QLineEdit()
        settings_layout.addWidget(self.ho_hp_bin_size_field, 2, 1)

        settings_layout.addWidget(QLabel("Sampling bin out of 1 / "), 3, 0)
        self.ho_hp_sampling = QLineEdit()
        settings_layout.addWidget(self.ho_hp_sampling, 3, 1)

        # Add some space
        settings_layout.setVerticalSpacing(15)
        settings_layout.setContentsMargins(20, 20, 20, 20)

        # Buttons
        button_layout = QHBoxLayout()
        self.save_btn = QPushButton("Save")
        self.save_btn.clicked.connect(self.accept)
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.clicked.connect(self.reject)

        button_layout.addWidget(self.save_btn)
        button_layout.addWidget(self.cancel_btn)

        # Add layouts to main layout
        layout.addLayout(settings_layout)
        layout.addStretch()
        layout.addLayout(button_layout)

        self.setLayout(layout)

        # Load the current config
        self.load_config()

    def load_config(self):
        """Load configuration values into fields"""
        config = load_config()

        if config.has_section("SIZES"):
            sizes = config["SIZES"]
            self.eg_bin_size_field.setText(sizes.get("eg_bin_size", "8"))
            self.ho_hp_bin_size_field.setText(sizes.get("ho_hp_bin_size", "10"))
            self.ho_hp_sampling.setText(sizes.get("ho_hp_bin_sampled", "3"))

        else:
            self.eg_bin_size_field.setText("8")
            self.ho_hp_bin_size_field.setText("10")
            self.ho_hp_sampling.setText("3")

    def get_values(self):
        """Return the current values from the dialog"""
        return {
            "eg_bin_size": self.eg_bin_size_field.text(),
            "ho_hp_bin_size": self.ho_hp_bin_size_field.text(),
            "ho_hp_bin_sampled": self.ho_hp_sampling.text()
        }


class SamplingTool(QWidget):
    """
    Main application UI for the Online Sampling Tool.
    Provides user controls, file browsing, progress tracking, and logging.
    """
    def __init__(self,input, output):
        super().__init__()
        self.setWindowTitle("Onsite Sampling Tool V1.0.2")
        # self.setGeometry(200, 200, 1400, 800)

        self.worker = None
        self.total = 0
        self.done = 0
        self.status_map = {}
        self.input = input
        self.output = output
        # self.init_ui()
        self.load_config_values()
        # self.showMaximized()

    def init_ui(self):
        """Initialize the UI layout, widgets, and connect slots."""
        self.layout = QGridLayout()
        self.main_widget = QWidget()
        self.main_widget.setLayout(self.layout)

        # self.init_system_group()
        # self.init_file_group()
        # self.init_processing_view()
        # self.init_logging_and_stack()

        # Add a timer to periodically update storage info
        self.storage_timer = QTimer()
        self.storage_timer.timeout.connect(self.check_output_storage)
        self.storage_timer.start(10000)

    def init_system_group(self):
        """System settings section for selecting paths and thread count."""
        self.system_group = QGroupBox("System Settings")
        system_layout = QGridLayout()
        system_layout.setVerticalSpacing(10)
        system_layout.setContentsMargins(10, 10, 10, 10)

        self.input_field = QLineEdit()
        self.input_browse = QPushButton("Browse")
        self.input_browse.clicked.connect(self.select_input_folder)

        self.output_field = QLineEdit()
        self.output_browse = QPushButton("Browse")
        self.output_browse.clicked.connect(self.select_output_folder)

        self.parallel_dropdown = QComboBox()
        cpu_count = os.cpu_count() or 1  # fallback in case os.cpu_count() returns None
        seventy_five_percent = max(1, math.floor(cpu_count * 0.75))

        self.parallel_dropdown.addItems([str(i) for i in range(1, seventy_five_percent + 1)])

        system_layout.addWidget(QLabel("Recordings Path"), 0, 0)
        system_layout.addWidget(self.input_field, 0, 1)
        system_layout.addWidget(self.input_browse, 0, 2)

        system_layout.addWidget(QLabel("Output Path"), 1, 0)
        system_layout.addWidget(self.output_field, 1, 1)
        system_layout.addWidget(self.output_browse, 1, 2)

        system_layout.addWidget(QLabel("Max Workers"), 2, 0)
        system_layout.addWidget(self.parallel_dropdown, 2, 1)

        system_layout.addWidget(QLabel("Available Storage:"), 3, 0)

        self.system_group.setLayout(system_layout)
        self.layout.addWidget(self.system_group, 0, 0)

    def init_file_group(self):
        """UI for listing valid recordings found in the selected input directory."""
        self.file_group = QGroupBox("Recordings to Process")
        file_layout = QVBoxLayout()

        self.recording_list = QListWidget()
        self.recording_list.setSelectionMode(QListWidget.MultiSelection)

        button_layout = QHBoxLayout()
        self.select_all_btn = QPushButton("Select All")
        self.remove_all_btn = QPushButton("Remove All")
        self.refresh_btn = QPushButton("Refresh")
        self.select_all_btn.clicked.connect(self.select_all)
        self.remove_all_btn.clicked.connect(self.remove_all)
        self.refresh_btn.clicked.connect(self.refresh_recordings)

        button_layout.addWidget(self.select_all_btn)
        button_layout.addWidget(self.remove_all_btn)
        button_layout.addWidget(self.refresh_btn)
        file_layout.addLayout(button_layout)
        file_layout.addWidget(self.recording_list)

        self.file_group.setLayout(file_layout)
        self.layout.addWidget(self.file_group, 0, 1)

    def init_processing_view(self):
        """UI shown while processing is ongoing."""
        self.processing_view = QWidget()
        self.processing_layout = QVBoxLayout()
        self.processing_view.setLayout(self.processing_layout)

        self.status_list = QListWidget()
        self.processing_layout.addWidget(QLabel("Processing Status"))
        self.processing_layout.addWidget(self.status_list)

        self.processing_progress_bar = QProgressBar()
        self.processing_layout.addWidget(self.processing_progress_bar)

        self.processing_log_console = QTextEdit()
        self.processing_log_console.setReadOnly(True)
        self.processing_layout.addWidget(QLabel("Logs"))
        self.processing_layout.addWidget(self.processing_log_console)

        self.back_btn = QPushButton("\u2190 Back")
        self.back_btn.clicked.connect(self.back_to_main)
        self.processing_layout.addWidget(self.back_btn, alignment=Qt.AlignRight)

    def init_logging_and_stack(self):
        """Set up log consoles and view switching using QStackedWidget."""
        self.start_button = QPushButton("Start Sampling")
        self.start_button.clicked.connect(self.start_processing)

        self.progress_bar = QProgressBar()
        self.log_console = QTextEdit()
        self.log_console.setReadOnly(True)

        # Add settings button next to max workers dropdown
        self.settings_btn = QPushButton("Config Settings")
        self.settings_btn.clicked.connect(self.open_settings_dialog)


        self.layout.addWidget(self.progress_bar, 1, 0, 1, 2)
        self.layout.addWidget(self.log_console, 2, 0, 1, 2)
        self.layout.addWidget(self.start_button, 3, 0, 1, 2, alignment=Qt.AlignCenter)
        self.layout.addWidget(self.settings_btn, 3, 0, 1, 2 , alignment=Qt.AlignRight)

        self.synced_log_consoles = [self.log_console, self.processing_log_console]
        self.synced_progress_bars = [self.progress_bar, self.processing_progress_bar]

        self.stacked_widget = QStackedWidget()
        self.stacked_widget.addWidget(self.main_widget)
        self.stacked_widget.addWidget(self.processing_view)

        main_layout = QVBoxLayout()
        main_layout.addWidget(self.stacked_widget)
        self.setLayout(main_layout)

    def open_settings_dialog(self):
        """Open the settings dialog and save changes if accepted"""
        dialog = SettingsDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            # Get the values from the dialog
            values = dialog.get_values()

            # Save the configuration with both old and new values
            try:
                save_config(
                    values["eg_bin_size"],
                    values["ho_hp_bin_size"],
                    values["ho_hp_bin_sampled"]
                )
                QMessageBox.information(self, "Settings Saved", "Settings Saved. Please relaunch tool to apply changes.")
                Logger.log_message("Configuration saved successfully.", "SUCCESS")
            except Exception as e:
                Logger.log_message(f"Error saving configuration: {str(e)}", "ERROR")
                QMessageBox.critical(self, "Error", f"Failed to save configuration: {str(e)}")

    def load_config_values(self):
        """Load values from config.ini into UI fields"""
        config = load_config()

        # Load settings section
        if config.has_section("settings"):
            settings = config["settings"]
        else:
            settings = {}



            # Load bin size values from SIZES section
            eg_bin_size = "8"  # Default value
            ho_hp_bin_size = "10"  # Default value
            ho_hp_bin_sampled = "3"  # Default value

            if config.has_section("SIZES"):
                sizes = config["SIZES"]
                eg_bin_size = sizes.get("eg_bin_size", eg_bin_size)
                ho_hp_bin_size = sizes.get("ho_hp_bin_size", ho_hp_bin_size)
                ho_hp_bin_sampled = sizes.get("ho_hp_bin_sampled", ho_hp_bin_sampled)

            # Display config info on startup
            # QMessageBox.about(
            #     self,
            #     "Configuration Loaded",
            #     f"Loaded configuration: EG Bin Size Threshold = {eg_bin_size} MB, HO/HP Bin Size Threshold = {ho_hp_bin_size} MB"
            # )

            # Also log this information
            Logger.log_message(
                f"Configuration loaded: EG Bin Size = {eg_bin_size} MB, HO/HP Bin Size = {ho_hp_bin_size} MB, Number of HO/HP bin files filtered is = {ho_hp_bin_sampled}", "INFO")

    def closeEvent(self, event):
        """Override of closeEvent to save configuration on exit"""
        try:
            # Get current SIZES section values from the config file
            config = load_config()
            eg_bin_size = config["SIZES"].get("eg_bin_size", "8") if config.has_section("SIZES") else "8"
            ho_hp_bin_size = config["SIZES"].get("ho_hp_bin_size", "10") if config.has_section("SIZES") else "10"
            ho_hp_bin_sampled = config["SIZES"].get("ho_hp_bin_sampled", "3") if config.has_section("SIZES") else "3"

            save_config(
                eg_bin_size,
                ho_hp_bin_size,
                ho_hp_bin_sampled
            )
        except Exception as e:
            Logger.log_message(f"Error saving configuration during exit: {str(e)}", "ERROR")
        event.accept()

    def log_message(self, message: str, level: str = "INFO"):
        """Append timestamped and styled logs to both log consoles and save to file."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        style_map = {
            "INFO": ("#90caf9", "\u2139\ufe0f"),
            "SUCCESS": ("#66bb6a", "\u2705"),
            "ERROR": ("#ef5350", "\u274c"),
            "WARNING": ("#ffa726", "\u26a0\ufe0f")
        }
        color, icon = style_map.get(level.upper(), ("#ffffff", "\ud83d\udd39"))
        html_msg = f'<span style="color:{color};">{icon} [{timestamp}] {message}</span><br>'

        for console in self.synced_log_consoles:
            console.append(html_msg)

        with open("ui_logs.log", "a") as log_file:
            log_file.write(f"[{timestamp}] {level.upper()}: {message}\n")


    def handle_storage_error(self, folder_name, available_gb, required_gb):
        """Handle insufficient storage error with a user-friendly message"""
        QMessageBox.critical(
            self,
            "Insufficient Storage",
            f"Cannot process folder '{folder_name}' because there is not enough storage space.\n\n"
            f"Available: {available_gb:.2f} GB\n"
            f"Required: {required_gb:.2f} GB\n\n"
            "Please free up some disk space and try again."
        )



    def get_available_storage(self, path):
        """Returns available disk space in GB for the given path."""
        try:
            if not os.path.exists(path):
                Logger.log_message(f"Path does not exist: {path}", "ERROR")
                return "Invalid path"

            if sys.platform == "win32":

                free_bytes = ctypes.c_ulonglong(0)
                total_bytes = ctypes.c_ulonglong(0)
                available_bytes = ctypes.c_ulonglong(0)

                ctypes.windll.kernel32.GetDiskFreeSpaceExW(
                    ctypes.c_wchar_p(os.path.abspath(path)),
                    ctypes.byref(available_bytes),
                    ctypes.byref(total_bytes),
                    ctypes.byref(free_bytes)
                )
                available_gb = available_bytes.value / (1024 ** 3)
            else:
                stats = os.statvfs(path)
                available_gb = (stats.f_bavail * stats.f_frsize) / (1024 ** 3)

            if available_gb < 2:
                QMessageBox.warning(self, "Low Storage", "Available storage is less than 2 GB.")

            return f"{available_gb:.2f} GB"

        except PermissionError:
            Logger.log_message(f"Permission denied accessing path: {path}", "ERROR")
            return "Permission Denied"
        except Exception as e:
            Logger.log_message(f"Error checking available storage for path '{path}': {e}", "ERROR")
            # Logger.log_message(traceback.format_exc(), "DEBUG")
            return "Unavailable"



    def select_input_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Recordings Directory")

        if os.path.isdir(self.input):
            self.input_field.setText(self.input)
            Logger.log_message(f"Input folder selected: {folder}", "INFO")

    def select_output_folder(self):
        # folder = QFileDialog.getExistingDirectory(self, "Select Output Directory")
        if os.path.isdir(self.output):
            self.output_field.setText(self.output)
            Logger.log_message(f"Output folder selected: {self.output}", "INFO")

    def populate_recording_list(self, base_path):
        self.recording_list = []
        count = 0
        for entry in base_path.iterdir():
                recording_id = entry.name
                collection_type,isinTrainset = get_acqui_data(str(entry))

                if len(entry.name) < 34:
                    Logger.log_message(f" {recording_id} is not a Recording. Skipping it !!", "INFO")
                    continue

                if not os.path.exists(entry / "Binary") or not os.path.exists(entry / "Files"/ "Acqui_Metadata.json"):
                    Logger.log_message(f"Recording {recording_id} is not a valid recording. Either Binary or Files are missing Skipping it !!", "INFO")
                    continue

                if os.path.exists(entry / "Files"/ "sampling_info.json"):
                    Logger.log_message(f"Recording {recording_id} is already sampled. Skipping it !!", "INFO")
                    continue

                if isinTrainset != 0 :
                    Logger.log_message(f"Recording {recording_id} is KPI Data. Skipping it !!", "INFO")
                    continue

                # Check if the entry is a directory and contains the required folders
                if (entry / "Binary").exists() and (entry / "Files" / "Acqui_Metadata.json").exists():
                    if isinTrainset == 0:
                        item_text = f"{recording_id} - ({collection_type})"
                        item = QListWidgetItem(item_text)
                        item.setCheckState(Qt.Checked)
                        count += 1
        Logger.log_message(f"{count} valid recordings found and listed.", "INFO")

    def select_all(self):
        for i in range(len(self.recording_list)):
            self.recording_list[i].setCheckState(Qt.Checked)
        Logger.log_message("All items selected.", "INFO")

    def remove_all(self):
        for i in range(self.recording_list.count()):
            self.recording_list.item(i).setCheckState(Qt.Unchecked)
        Logger.log_message("All selections cleared.", "INFO")

    def start_processing(self, input_path, output_path, NumberOfProcess):
        input_path = Path(input_path)
        output_path = Path(output_path)


        if not input_path.exists() or not output_path:
            QMessageBox.warning(self, "Input Error", "Please provide valid input and output paths.")
            return

        selected_folders = []
        self.recording_list = os.listdir(input_path)
        for i in range(len(self.recording_list)):
            item = self.recording_list[i]
            folder_name = str(item).split(" - ")[0]
            selected_folders.append(os.path.join(input_path , folder_name))

        if not selected_folders:
            QMessageBox.warning(self, "No Selection", "Please select at least one recording.")
            return

        self.status_map = {}
        self.total = len(selected_folders)
        self.done = 0



        num_workers = NumberOfProcess
        self.worker = WorkerThread(selected_folders, output_path, num_workers)
        self.worker.start()

        Logger.log_message(f"Started processing {self.total} folders with {num_workers} workers.", "INFO")

    def update_progress(self, idx, status, folder_name):
        Logger.log_message(f"Progress Update: Index={idx}, Status={status}, Folder={folder_name}", "INFO")
        if folder_name in self.status_map:
            item = self.status_map[folder_name]
            if status == "In Progress":
                item.setText(f"{folder_name} - \u23f3 In Progress")
                item.setForeground(Qt.darkYellow)
            elif status == "Completed":
                item.setText(f"{folder_name} - \u2705 Completed")
                item.setForeground(Qt.darkGreen)
                self.done += 1
                # Logger.log_message(f"self.done incremented to: {self.done}", "INFO")
            elif status == "Failed":
                item.setText(f"{folder_name} - \u274c Failed")
                item.setForeground(Qt.red)
                self.done += 1
                # Logger.log_message(f"self.done incremented to: {self.done}", "INFO")

            self.progress_bar.setValue(self.done)
            self.processing_progress_bar.setValue(self.done)

            if self.done == self.total:
                Logger.log_message("All folders processed.", "SUCCESS")
                QMessageBox.information(self, "Processing Complete", "All folders have been processed. ")
                self.stacked_widget.setCurrentWidget(self.main_widget)
                folder = os.path.join(self.output_field.text(), "Sampled_Data")
                if os.path.exists(folder):
                    os.startfile(folder)


    def back_to_main(self):
        if self.worker and self.worker.isRunning():
            confirm = QMessageBox.question(
                self,
                "Processing in Progress",
                "Processing is still running. Are you sure you want to go back? This will NOT stop the ongoing process.",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            if confirm == QMessageBox.No:
                return

        self.stacked_widget.setCurrentWidget(self.main_widget)
        Logger.log_message("Returned to configuration screen.", "INFO")

