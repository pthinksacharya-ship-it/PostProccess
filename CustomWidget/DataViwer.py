import json
import sys
import os
import sqlite3
from logging import exception
from Instanciter.Instanceaes import Objects
import numpy as np
import pandas as pd
import shutil
import datetime
import time



try:
    logger = Objects.logger
except Exception as e:
    print(f"Exception in insalizing Logger: {str(e)}")

try:
    from PyQt5.QtGui import QGuiApplication, QIcon, QPainter
    from PyQt5.QtWidgets import (
        QApplication, QWidget, QPushButton, QFileDialog, QLabel, QVBoxLayout,
        QHBoxLayout, QLineEdit, QTableWidget, QTableWidgetItem, QComboBox,
        QListWidget, QListWidgetItem, QMessageBox, QSizePolicy, QHeaderView, QScrollBar, QScrollArea, QComboBox,QDialog,
        QStackedWidget,
        QCalendarWidget, QRadioButton, QToolTip, QLayout, QProgressBar, QMainWindow
    )
    from PyQt5.QtCore import Qt, QDate, QPoint, QSize, pyqtSignal
    from PyQt5.QtGui import QPalette, QColor, QPixmap, QFont
except ModuleNotFoundError:
    logger.error("PyQt5 is not installed. Please install it using 'pip install PyQt5'.")
    sys.exit(1)

ROWS_PER_PAGE = 50

class DataViewer(QWidget):
    closed = pyqtSignal()
    def __init__(self,lastSqlite3,download_folder, df):
        super().__init__()
        logger.info('DataViewer Started')
        self.download_folder = download_folder
        self.df = df
        self.filtered_df = df.copy()
        self.current_page = 0
        self.column_widths = {}
        self.sort_section = -1
        self.sort_order = Qt.AscendingOrder
        self.selected_items = set()
        self.sqlite_file = lastSqlite3
        # self.table_name = table_name
        self.updated_value_list = []
        self.pre_conn = sqlite3.connect(self.sqlite_file)
        self.temp_df_columns = df.columns.tolist()
        self.carIDdf = pd.read_sql_query("SELECT * FROM CarID ", self.pre_conn)
        self.required_filtered_columns = self.temp_df_columns
        self.initUI()

    def closeEvent(self, event):
        self.closed.emit()
        super().closeEvent(event)

    def initUI(self):
        try:
            logger.info('Setting up UI elements')
            self.setWindowTitle("Data Viewer")
            self.resize(1200, 700)

            self.setStyleSheet("""
                QWidget { 
                    font-size: 14px; 
                    font-weight: bold;
                }
                QPushButton {
                    padding: 8px;
                    background-color: black;
                    color: white;
                    border-radius: 4px;
                }
                QPushButton:hover {
                    background-color: #333333;
                }
                QPushButton:disabled {
                    background-color: #555555;
                    color: #aaaaaa;
                }
            """)







            self.column_filter_input = QLineEdit(self)
            self.column_filter_input.setPlaceholderText("Filter columns...")
            self.column_filter_input.textChanged.connect(self.filter_column_list)

            self.column_list = QListWidget()
            self.column_list.setSelectionMode(QListWidget.MultiSelection)
            self.column_list.setMaximumHeight(150)

            for col in self.required_filtered_columns:
                item = QListWidgetItem(col)
                item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
                item.setCheckState(Qt.Checked)
                self.column_list.addItem(item)
            self.column_list.itemChanged.connect(self.update_visible_columns)
            self.clear_filters_btn = QPushButton("Clear All Filters")
            self.clear_filters_btn.clicked.connect(self.clear_filters)

            self.select_all_filters_btn = QPushButton("Select All Filters")
            self.select_all_filters_btn.clicked.connect(self.select_all_filters)


            self.search_input = QLineEdit(self)
            self.search_input.setPlaceholderText("Search...")
            self.search_input.textChanged.connect(self.search_data)

            self.table = QTableWidget(self)
            self.table.itemChanged.connect(self.handle_item_changed)
            self.table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

            self.prev_btn = QPushButton("Previous")
            self.prev_btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            self.prev_btn.clicked.connect(self.prev_page)

            self.next_btn = QPushButton("Next")
            self.next_btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            self.next_btn.clicked.connect(self.next_page)


            self.Update_table = QPushButton("Update")
            self.Update_table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            self.Update_table.clicked.connect(self.update_staging_table)



            nav_layout = QHBoxLayout()
            nav_layout.addWidget(self.prev_btn)
            nav_layout.addWidget(self.next_btn)
            nav_layout.addWidget(self.Update_table)

            layout = QVBoxLayout()
            layout.setContentsMargins(10, 10, 10, 10)
            layout.setSpacing(10)
            layout.addWidget(QLabel("Filter & Select Columns:"))
            layout.addWidget(self.column_filter_input)
            layout.addWidget(self.column_list)

            filter_btn_layout = QHBoxLayout()
            filter_btn_layout.addWidget(self.clear_filters_btn)
            filter_btn_layout.addWidget(self.select_all_filters_btn)
            layout.addLayout(filter_btn_layout)
            layout.addWidget(QLabel("Search Text:"))
            layout.addWidget(self.search_input)
            layout.addWidget(self.table)
            layout.addLayout(nav_layout)

            self.setLayout(layout)
            self.update_table()
        except Exception as e:
            print("Exception: {}".format(e))

    def select_all_filters(self):
        self.column_list.blockSignals(True)
        for i in range(self.column_list.count()):
            self.column_list.item(i).setCheckState(Qt.Checked)
        self.column_list.blockSignals(False)
        self.update_visible_columns()

    def clear_filters(self):
        self.column_list.blockSignals(True)
        for i in range(self.column_list.count()):
            self.column_list.item(i).setCheckState(Qt.Unchecked)
        self.column_list.blockSignals(False)
        self.update_visible_columns()

    def filter_column_list(self):
        filter_text = self.column_filter_input.text().lower()
        for i in range(self.column_list.count()):
            item = self.column_list.item(i)
            item.setHidden(filter_text not in item.text().lower())

    def update_backup_sqlite3_staging_table(self, connection, carrecordingID, df):
        try:
            logger.info(f"Updateing  {carrecordingID}")
            cursor = connection.cursor()
            for index, row in df.iterrows():
                try:
                    sql = f"UPDATE metadata_staging_table SET \"{row['Columns']}\" = ? WHERE CarRecordingID = ?"
                    cursor.execute(sql, (row['NewValues'], carrecordingID))
                except Exception as error:
                    logger.error(f"Issue while updating {carrecordingID}:{row['Columns']} to {row['NewValues']} {error}")
            connection.commit()
        except Exception as error:
            logger.error(f"Exception in while carrecordingID {carrecordingID}: {error}")

    def resource_path(self,relative_path):
        base_path = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
        return os.path.join(base_path, relative_path)


    def update_staging_table(self):
        if not self.sqlite_file:
            QMessageBox.warning(self, "No Database", "No SQLite file provided.")
            return

        try:
            logger.info('Updateing the staging_started..')
            update_df = pd.DataFrame(self.updated_value_list, columns=['CarrecordingID', 'Columns', 'NewValues'])
            logger.info(f'Updateing list \n{update_df}')
            print('?' * 50, '\n', update_df)

            seqlite_output_file_name = f'{datetime.datetime.now().strftime("%Y%d%m")}_Updated'

            shutil.copyfile(self.sqlite_file, os.path.join(self.download_folder, f"{seqlite_output_file_name}.sqlite3"))
            updated_sqlite_path = os.path.join(self.download_folder, f"{seqlite_output_file_name}.sqlite3")
            if os.path.exists(updated_sqlite_path):
                logger.info(f'updated_sqlite3 avliable going a head with process.')
                updated_sqlite3_conn = sqlite3.connect(updated_sqlite_path)
                for carrecodingId, df in update_df.groupby('CarrecordingID'):
                    try:
                        self.update_backup_sqlite3_staging_table(updated_sqlite3_conn, carrecodingId, df)
                    except Exception as error:
                        logger.error(f'Exception in update_staging_table {error}')
                logger.info(f"Updated Sqlite3 successfully")
                msg = QMessageBox(self)
                msg.setStyleSheet('''QPushButton {
                    padding: 8px;
                    background-color: White;
                    color: white;
                    border: 1px solid #1a1919;
                    border-radius: 4px;
                }''')
                msg.setWindowTitle("Link Message")
                msg.setText(updated_sqlite_path)
                msg.setTextFormat(Qt.RichText)
                msg.setTextInteractionFlags(Qt.TextBrowserInteraction)
                copy_button = QPushButton()

                def handle_copy():
                    QGuiApplication.clipboard().setText(updated_sqlite_path)
                    copy_button.setToolTip("Copied!")
                    QToolTip.showText(copy_button.mapToGlobal(QPoint(0, copy_button.height())), "Copied!", copy_button)

                copy_button.setIcon(QIcon(self.resource_path("Icons/copyIcon.png")))
                copy_button.setToolTip("Copy Path!")
                msg.addButton(copy_button, QMessageBox.ActionRole)
                # ok_button = msg.addButton(QMessageBox.Ok)
                # copy_button.setFixedSize(ok_button.sizeHint())
                copy_button.clicked.connect(handle_copy)
                msg.exec()
            else:
                logger.error(f"The backupSqliute3 file is not copyed!!")

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to update staging table:\n{e}")

    def get_selected_columns(self):
        return [self.column_list.item(i).text() for i in range(self.column_list.count())
                if self.column_list.item(i).checkState() == Qt.Checked]

    def search_data(self):
        search_text = self.search_input.text().lower()
        selected_cols = self.get_selected_columns()
        if not search_text or not selected_cols:
            self.filtered_df = self.df.copy()
        else:
            self.filtered_df = self.df[self.df[selected_cols].apply(
                lambda row: row.astype(str).str.contains(search_text, case=False).any(), axis=1)]
        self.current_page = 0
        self.update_table()


    def store_column_widths(self):
        for col in range(self.table.columnCount()):
            self.column_widths[col] = self.table.columnWidth(col)

    def store_selected_cells(self):
        self.selected_items = set((item.row(), item.column())
                                  for item in self.table.selectedItems())

    def update_visible_columns(self):
        selected_cols = self.get_selected_columns()
        if selected_cols:
            self.filtered_df = self.df[selected_cols].copy()
        else:
            self.filtered_df = pd.DataFrame(columns=self.df.columns)
        self.current_page = 0
        self.update_table()


    def update_table(self):
        try:
            try:
                # Disconnect to avoid triggering on programmatic changes
                self.table.itemChanged.disconnect(self.handle_item_changed)
            except Exception:
                pass
            # logger.info(f"Updateing Table")
            # logger.info(f"Table is \n {self.df}\n\n\n{self.filtered_df}")
            self.store_column_widths()
            self.store_selected_cells()

            start = self.current_page * ROWS_PER_PAGE
            end = start + ROWS_PER_PAGE
            self.page_df = self.filtered_df.iloc[start:end]

            self.table.clear()
            self.table.setRowCount(len(self.page_df))
            self.table.setColumnCount(len(self.page_df.columns))

            self.table.setHorizontalHeaderLabels(list(map(str, list(self.page_df.columns))))



            for i, row in enumerate(self.page_df.itertuples(index=False)):
                for j, val in enumerate(row):
                    item = QTableWidgetItem(str(val))
                    item.setFlags(item.flags() | Qt.ItemIsEditable)
                    self.table.setItem(i, j, item)

            for col, width in self.column_widths.items():
                if col < self.table.columnCount():
                    self.table.setColumnWidth(col, width)

            self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Interactive)

            self.prev_btn.setEnabled(self.current_page > 0)
            self.next_btn.setEnabled(end < len(self.filtered_df))
            self.table.itemChanged.connect(self.handle_item_changed)
        except Exception as e:
            print("Exception in update_table: {}".format(e))

    def next_page(self):
        self.current_page += 1
        self.update_table()

    def prev_page(self):
        if self.current_page > 0:
            self.current_page -= 1
            self.update_table()

    def handle_item_changed(self, item):
        try:
            row = self.current_page * ROWS_PER_PAGE + item.row()
            col = item.column()
            new_value = item.text()

            self.filtered_df.iat[row, col] = new_value

            original_index = self.filtered_df.index[row]
            column_name = self.filtered_df.columns[col]

            self.df.at[original_index, column_name] = new_value

            carrecording_id = self.df.at[original_index, "CarRecordingID"]

            if isinstance(carrecording_id, pd.Series):
                carrecording_id = carrecording_id.iloc[0]

            if not hasattr(self, "updated_changes"):
                self.updated_changes = {}

            if carrecording_id not in self.updated_changes:
                self.updated_changes[carrecording_id] = {}

            self.updated_changes[carrecording_id][column_name] = new_value

            self.updated_value_list.append([carrecording_id, column_name, new_value])

            logger.info(f"Updated  CarRecordingID={carrecording_id}")


        except Exception as e:
            logger.error(f"Error updating DataFrame: {e}")
