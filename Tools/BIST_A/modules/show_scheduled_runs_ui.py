# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'scheduled_runs_widgetznNoPi.ui'
##
## Created by: Qt User Interface Compiler version 6.5.2
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PyQt5.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PyQt5.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PyQt5.QtWidgets import (QApplication, QFrame, QHBoxLayout, QHeaderView,
    QSizePolicy, QTableWidget, QTableWidgetItem, QVBoxLayout,
    QWidget)

class Ui_show_scheduled_runs_widget(object):
    def setupUi(self, show_scheduled_runs_widget):
        if not show_scheduled_runs_widget.objectName():
            show_scheduled_runs_widget.setObjectName(u"show_scheduled_runs_widget")
        show_scheduled_runs_widget.resize(1022, 541)
        self.horizontalLayout = QHBoxLayout(show_scheduled_runs_widget)
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.frame = QFrame(show_scheduled_runs_widget)
        self.frame.setObjectName(u"frame")
        self.frame.setFrameShape(QFrame.StyledPanel)
        self.frame.setFrameShadow(QFrame.Raised)
        self.verticalLayout = QVBoxLayout(self.frame)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.scheduled_runs_table = QTableWidget(self.frame)
        if (self.scheduled_runs_table.columnCount() < 3):
            self.scheduled_runs_table.setColumnCount(3)
        __qtablewidgetitem = QTableWidgetItem()
        self.scheduled_runs_table.setHorizontalHeaderItem(0, __qtablewidgetitem)
        __qtablewidgetitem1 = QTableWidgetItem()
        self.scheduled_runs_table.setHorizontalHeaderItem(1, __qtablewidgetitem1)
        __qtablewidgetitem2 = QTableWidgetItem()
        self.scheduled_runs_table.setHorizontalHeaderItem(2, __qtablewidgetitem2)
        self.scheduled_runs_table.setObjectName(u"scheduled_runs_table")
        self.scheduled_runs_table.setEnabled(True)
        self.scheduled_runs_table.setAlternatingRowColors(False)
        self.scheduled_runs_table.horizontalHeader().setCascadingSectionResizes(True)
        self.scheduled_runs_table.horizontalHeader().setProperty("showSortIndicator", False)
        self.scheduled_runs_table.horizontalHeader().setStretchLastSection(True)

        self.verticalLayout.addWidget(self.scheduled_runs_table)


        self.horizontalLayout.addWidget(self.frame)

        self.frame_2 = QFrame(show_scheduled_runs_widget)
        self.frame_2.setObjectName(u"frame_2")
        self.frame_2.setFrameShape(QFrame.StyledPanel)
        self.frame_2.setFrameShadow(QFrame.Raised)
        self.verticalLayout_2 = QVBoxLayout(self.frame_2)
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.system_video_settings_table = QTableWidget(self.frame_2)
        if (self.system_video_settings_table.columnCount() < 2):
            self.system_video_settings_table.setColumnCount(2)
        __qtablewidgetitem3 = QTableWidgetItem()
        self.system_video_settings_table.setHorizontalHeaderItem(0, __qtablewidgetitem3)
        __qtablewidgetitem4 = QTableWidgetItem()
        self.system_video_settings_table.setHorizontalHeaderItem(1, __qtablewidgetitem4)
        self.system_video_settings_table.setObjectName(u"system_video_settings_table")
        self.system_video_settings_table.horizontalHeader().setCascadingSectionResizes(False)
        self.system_video_settings_table.horizontalHeader().setStretchLastSection(True)

        self.verticalLayout_2.addWidget(self.system_video_settings_table)

        self.selected_videos_table = QTableWidget(self.frame_2)
        if (self.selected_videos_table.columnCount() < 2):
            self.selected_videos_table.setColumnCount(2)
        __qtablewidgetitem5 = QTableWidgetItem()
        self.selected_videos_table.setHorizontalHeaderItem(0, __qtablewidgetitem5)
        __qtablewidgetitem6 = QTableWidgetItem()
        self.selected_videos_table.setHorizontalHeaderItem(1, __qtablewidgetitem6)
        self.selected_videos_table.setObjectName(u"selected_videos_table")
        self.selected_videos_table.horizontalHeader().setStretchLastSection(True)
        self.selected_videos_table.verticalHeader().setCascadingSectionResizes(False)

        self.verticalLayout_2.addWidget(self.selected_videos_table)


        self.horizontalLayout.addWidget(self.frame_2)


        self.retranslateUi(show_scheduled_runs_widget)

        QMetaObject.connectSlotsByName(show_scheduled_runs_widget)
    # setupUi

    def retranslateUi(self, show_scheduled_runs_widget):
        show_scheduled_runs_widget.setWindowTitle(QCoreApplication.translate("show_scheduled_runs_widget", u"Show Scheduled Runs", None))
        ___qtablewidgetitem = self.scheduled_runs_table.horizontalHeaderItem(0)
        ___qtablewidgetitem.setText(QCoreApplication.translate("show_scheduled_runs_widget", u"Run ID", None));
        ___qtablewidgetitem1 = self.scheduled_runs_table.horizontalHeaderItem(1)
        ___qtablewidgetitem1.setText(QCoreApplication.translate("show_scheduled_runs_widget", u"Scheduled at", None));
        ___qtablewidgetitem2 = self.scheduled_runs_table.horizontalHeaderItem(2)
        ___qtablewidgetitem2.setText(QCoreApplication.translate("show_scheduled_runs_widget", u"Status", None));
        ___qtablewidgetitem3 = self.system_video_settings_table.horizontalHeaderItem(0)
        ___qtablewidgetitem3.setText(QCoreApplication.translate("show_scheduled_runs_widget", u"Key", None));
        ___qtablewidgetitem4 = self.system_video_settings_table.horizontalHeaderItem(1)
        ___qtablewidgetitem4.setText(QCoreApplication.translate("show_scheduled_runs_widget", u"Value", None));
        ___qtablewidgetitem5 = self.selected_videos_table.horizontalHeaderItem(0)
        ___qtablewidgetitem5.setText(QCoreApplication.translate("show_scheduled_runs_widget", u"Selected Videos", None));
        ___qtablewidgetitem6 = self.selected_videos_table.horizontalHeaderItem(1)
        ___qtablewidgetitem6.setText(QCoreApplication.translate("show_scheduled_runs_widget", u"Result", None));
    # retranslateUi

