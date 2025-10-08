

try:
    from Instanciter.Instanceaes import Objects
    logger = Objects.logger
    from PyQt5.QtGui import QGuiApplication, QIcon, QPainter
    from Interfaces.Interfaces import *
    from PyQt5.QtWidgets import (
        QApplication, QWidget, QPushButton, QFileDialog, QLabel, QVBoxLayout,
        QHBoxLayout, QLineEdit, QTableWidget, QTableWidgetItem, QComboBox,QCheckBox,
        QListWidget, QListWidgetItem, QMessageBox, QSizePolicy, QHeaderView, QScrollBar, QScrollArea, QComboBox,
        QStackedWidget,
        QCalendarWidget, QRadioButton, QToolTip, QLayout, QProgressBar, QMainWindow
    )
    from PyQt5.QtCore import Qt, QDate, QPoint, QSize
    from PyQt5.QtGui import QPalette, QColor, QPixmap, QFont

except ModuleNotFoundError:
    logger.error("PyQt5 is not installed. Please install it using 'pip install PyQt5'.")





class PostProcessorUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.objects = Objects()
        self.logger = self.objects.logger
        self.objects.logger.info(f"Post_Proccessing started...")
        self.setObjectName("PostProccessingTool")

        self.postProcessing_main_widget = QWidget()
        self.demoWidget = QWidget()
        self.stackedMainWidgt = QStackedWidget()
        self.setCentralWidget(self.stackedMainWidgt)
        self.resize(650, 300)
        # self.setMinimumSize(900,700)



        #Layoutsssssssssss
        self.mainVlayout = QVBoxLayout()
        self.dateHolderHlayout = QHBoxLayout()
        self.progressLayout = QVBoxLayout()
        self.check_box_holder_layout = QHBoxLayout()






        #Widgetssssssssss
        self.msg = QMessageBox()
        self.progressBar = QProgressBar()
        self.progressBar.setMaximum(100)
        self.widget_progressLoader = QWidget()
        self.metascan_check_box = QCheckBox("Meta Scan")
        self.sampling_check_box = QCheckBox("Sampaling Tool")
        self.bista_check_box = QCheckBox("Bist A")
        self.folder_careter_check_box = QCheckBox("Folder Creater")
        self.folder_zip_check_box = QCheckBox("Folder Zipper")
        self.select_input_folder_button = QPushButton("Select Input Folder")
        self.select_output_folder_button = QPushButton("Select Output Folder")
        self.select_date_push_button = QPushButton("Select Date")
        self.run_button = QPushButton("Run")
        self.calendar = QCalendarWidget()
        self.date_holder_lable = QLabel()


        #Size Polycesssssssssssssss
        self.postProcessing_main_widget.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        self.select_date_push_button.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        self.select_input_folder_button.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        self.select_output_folder_button.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        self.run_button.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        self.adjustSize()



        #Layout and WidgetFixesssssss
        self.stackedMainWidgt.addWidget(self.postProcessing_main_widget)
        self.stackedMainWidgt.addWidget(self.demoWidget)
        self.progressLayout.addWidget(self.progressBar)
        self.widget_progressLoader.setLayout(self.progressLayout)
        self.stackedMainWidgt.addWidget(self.widget_progressLoader)
        self.check_box_holder_layout.addWidget(self.metascan_check_box)
        self.check_box_holder_layout.addWidget(self.sampling_check_box)
        self.check_box_holder_layout.addWidget(self.bista_check_box)
        self.check_box_holder_layout.addWidget(self.folder_careter_check_box)
        self.check_box_holder_layout.addWidget(self.folder_zip_check_box)
        self.dateHolderHlayout.addWidget(self.select_date_push_button)
        self.dateHolderHlayout.addWidget(self.date_holder_lable)
        self.dateHolderHlayout.addWidget(self.calendar)
        self.mainVlayout.addWidget(self.progressBar)
        self.mainVlayout.addLayout(self.check_box_holder_layout)
        self.mainVlayout.addWidget(self.select_input_folder_button)
        self.mainVlayout.addWidget(self.select_output_folder_button)
        self.mainVlayout.addLayout(self.dateHolderHlayout)
        self.mainVlayout.addWidget(self.run_button)



        #Visiabilitey and Enabilersssssss
        self.metascan_check_box.setEnabled(False)
        self.sampling_check_box.setEnabled(False)
        self.bista_check_box.setEnabled(False)
        self.folder_careter_check_box.setEnabled(False)
        self.folder_zip_check_box.setEnabled(False)
        self.calendar.setVisible(False)
        self.date_holder_lable.setVisible(False)
        self.run_button.setEnabled(False)
        self.progressBar.setVisible(False)






        self.postProcessing_main_widget.setLayout(self.mainVlayout)





