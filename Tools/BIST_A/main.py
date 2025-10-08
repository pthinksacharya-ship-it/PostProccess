from PyQt5.QtWidgets import QMainWindow, QApplication
import multiprocessing
from contextlib import redirect_stdout
from modules.ui_interactions import *
from modules.process_video import *
from modules.rc_icons import *
from modules.logger import *
import os
import sys
import glob
import logging
from datetime import datetime
from Utillites.getFilePaths import PathProvider

def cleanup_log_files_if_size_exceeded(max_size, window, logger):
    log_files = []
    log_files.extend(glob.glob('bist-a.log'))
    log_files.extend(glob.glob('bist-a_console_logs.log'))
    log_files.extend(glob.glob('bist-a_console_logs_subprocess_*.log'))
    log_files.extend(glob.glob('bist-a_subprocess_*.log'))
    total_size = 0
    for filepath in log_files:
        total_size += os.path.getsize(filepath)
    total_size_in_mb = total_size / (1024 * 1024)
    if total_size_in_mb > max_size:
        dlg = CustomDialog(f"Size of log files exceed {max_size} MB. Would you like to clear them before proceeding?",
                           window)
        if dlg.exec():
            logger.close_logger_file()
            for filepath in log_files:
                os.remove(filepath)
            dlg1 = FeedbackCustomDialog("Log files cleared. Click Ok to continue.", window)
            dlg1.exec()
            return True
        else:
            dlg1 = FeedbackCustomDialog("Log files will not be cleared. Click Ok to continue.", window)
            dlg1.exec()
    return False


class MainWindow(QMainWindow):
    def __init__(self, logger):
        QMainWindow.__init__(self)
        self.ui = Ui_inherited(logger)
        self.ui.setupUi(self)
        self.logger = logger


if __name__ == "__main__":
    sys.stdout = open("bist-a_console_logs.log", 'a')
    all_log_path = PathProvider.get_dir_path("LOGS")
    logger = Logger("BIST-A", os.path.join(all_log_path,"bist-a.log"))
    launch_time = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
    launch_username = os.getlogin()
    logger.log("\n\n" + "-" * 120, logging.INFO)
    logger.log("BIST-A Launched", logging.INFO)
    logger.log(f"Launched at {launch_time}", logging.INFO)
    logger.log(f"Launched by {launch_username}", logging.INFO)
    app = QApplication([])
    version = "5.5.0(beta)"
    title_name = "BIST Analyzer v{}".format(version)
    logger.log("BIST-A Version : {}".format(version))
    window = MainWindow(logger)
    window.setWindowTitle(title_name)
    window.ui.bist_a_version_label.setText("Version : {}".format(version))
    style_sheet = open("dark_orange.qss", 'r').read()
    multiprocessing.freeze_support()
    window.setStyleSheet(style_sheet)
    window.show()
    sys.stdout.close()
    sys.stdout = sys.__stdout__
    # Ask whether to clean up log files if total size exceeds 100 MB.
    cleared = cleanup_log_files_if_size_exceeded(100, window, logger)
    if cleared:
        sys.stdout = open("bist-a_console_logs.log", 'a')
        # Add the logs back which were removed due to log clearing
        logger = Logger("BIST-A", os.path.join(all_log_path,"bist-a.log"))
        logger.log("BIST-A Launched", logging.INFO)
        logger.log(f"Launched at {launch_time}", logging.INFO)
        logger.log(f"Launched by {launch_username}", logging.INFO)
        logger.log("BIST-A Version : {}".format(version))
        logger.log("Setting up UI")
    app.exec()
