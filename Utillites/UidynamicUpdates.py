from Instanciter.Instanceaes import Objects
from PyQt5.QtCore import pyqtSlot

class UiUpdates:

    def __init__(self, postProcessesUi):
        self.postProcessesUi = postProcessesUi
        self.progressBarValue = 0

    def progressBarUpdate(self):
        try:
            total_files = getattr(self, 'total_files', 1)  # Default to 1
            self.progressBarValue += 1
            progress_percent = int((self.progressBarValue / total_files) * 100)
            self.postProcessesUi.progressBar.setValue(progress_percent)
        except Exception as e:
            Objects.logger.error(f"Exception while updating progress bar: {e}")


    def disable_enable_button(self, isEnabled):
        try:
            self.postProcessesUi.run_button.setEnabled(isEnabled)
            self.postProcessesUi.select_input_folder_button.setEnabled(isEnabled)
            self.postProcessesUi.select_output_folder_button.setEnabled(isEnabled)
            self.postProcessesUi.select_date_push_button.setEnabled(isEnabled)
        except Exception as e:
            Objects.logger.error(f"Exception in disable_enable_button: {e}")


