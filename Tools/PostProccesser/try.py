import sys, os, time
from multiprocessing import Process, Queue
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QPushButton, QProgressBar, QLabel
from PyQt5.QtCore import QTimer


def scan_files(folder, q):
    """Background worker function"""
    files = [f for f in os.listdir(folder) if os.path.isfile(os.path.join(folder, f))]
    total = len(files)

    for i, f in enumerate(files, 1):
        time.sleep(0.3)  # simulate heavy read
        q.put(("progress", i, total))  # send progress
    q.put(("done",))  # signal finished


class MainWindow(QWidget):
    def __init__(self, folder):
        super().__init__()
        self.folder = folder
        self.queue = Queue()

        self.layout = QVBoxLayout(self)
        self.label = QLabel("Idle")
        self.layout.addWidget(self.label)

        self.progress = QProgressBar()
        self.layout.addWidget(self.progress)

        self.btn = QPushButton("Start Scan")
        self.btn.clicked.connect(self.start_scan)
        self.layout.addWidget(self.btn)

        # timer to poll messages from backend
        self.timer = QTimer()
        self.timer.timeout.connect(self.check_queue)

    def start_scan(self):
        self.btn.setEnabled(False)
        self.label.setText("Scanning...")
        self.progress.setValue(0)

        # start worker process
        self.process = Process(target=scan_files, args=(self.folder, self.queue))
        self.process.start()

        # start polling queue
        self.timer.start(100)  # check every 100ms

    def check_queue(self):
        while not self.queue.empty():
            msg = self.queue.get()
            if msg[0] == "progress":
                _, i, total = msg
                self.progress.setMaximum(total)
                self.progress.setValue(i)
            elif msg[0] == "done":
                self.label.setText("Done ✅")
                self.btn.setEnabled(True)
                self.timer.stop()
                self.process.join()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = MainWindow(r"C:\Users\ACHARPR\Desktop\ROI_POI_VALIDATION")  
    win.show()
    sys.exit(app.exec_())
