import os

from PyQt5.QtWidgets import QApplication
from Tools.PostProccesser.scripts.Driver import PostProccesingDriver
from Tools.PostProccesser.UiInterication import UiInteraction
from Tools.PostProccesser.PosstProccesserUI import PostProcessorUI
from Tools.PostProccesser.Services.services import PostProccesserServer
from Utillites.getFilePaths import PathProvider
from Utillites.UidynamicUpdates import UiUpdates
import sys


class PostProccesser:

    def __init__(self):
        app = QApplication(sys.argv)
        qqs_file_path = PathProvider.provide_path(os.getcwd(),'QSS','style.qss')
        with open(qqs_file_path, "r") as f:
            style = f.read()
        app.setStyleSheet(style)
        self.postProccesingDriver = PostProccesingDriver(PostProccesserServer)
        self.uiInterface = UiInteraction(UiUpdates,PostProcessorUI,self.postProccesingDriver)
        self.uiInterface.ui.show()
        sys.exit(app.exec_())



if __name__ == '__main__':
    PostProccesser()


