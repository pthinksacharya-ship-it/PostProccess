import sys
import subprocess
import time
import shutil
from pathlib import Path
from PyQt5.QtCore import QThread, pyqtSignal


def find_7z():
    """Find 7z executable dynamically"""
    exe_name = "7z.exe" if sys.platform.startswith("win") else "7z"
    if shutil.which(exe_name):
        return shutil.which(exe_name)

    common_paths = [
        r"C:\Program Files\7-Zip\7z.exe",
        r"C:\Program Files (x86)\7-Zip\7z.exe",
    ]
    for path in common_paths:
        if Path(path).exists():
            return path
    return None


class ZipThread(QThread):
    progress = pyqtSignal(str)

    def __init__(self, folder_path, output_file, password="W"):
        super().__init__()
        self.folder_path = folder_path
        self.output_file = output_file
        self.password = password

    def run(self):
        exe = find_7z()
        if not exe:
            self.progress.emit("7-Zip not found! Please install 7-Zip.")
            return

        try:
            cmd = [
                exe, "a", "-t7z",
                str(self.output_file),
                str(self.folder_path),
                f"-p{self.password}",
                "-mhe=on",
                "-mx=3",   # fast compression
                "-mmt=on"  # multithreading
            ]

            self.progress.emit("Compression started...")
            print("Running:", " ".join(cmd))

            # On Windows → force new console for 7-Zip
            creationflags = 0
            if sys.platform.startswith("win"):
                creationflags = subprocess.CREATE_NEW_CONSOLE

            start_time = time.time()
            process = subprocess.Popen(cmd, creationflags=creationflags)
            process.wait()
            elapsed_mins = round((time.time() - start_time) / 60, 2)

            if process.returncode == 0:
                self.progress.emit(f"Compression complete in {str(elapsed_mins)} minutes")
            else:
                self.progress.emit(f"Compression failed (code {str(process.returncode)})")

        except Exception as e:
            self.progress.emit(f"⚠ Error: {e}")


active_threads = []


def start_zipping(input_folder):
    output_file = f"{input_folder}.7z"
    print(f"Compressing {input_folder} : {output_file}")

    thread = ZipThread(input_folder, output_file)
    thread.progress.connect(print)

    active_threads.append(thread)

    def cleanup():
        print("Cleaning up thread...")
        if thread in active_threads:
            active_threads.remove(thread)

    thread.finished.connect(cleanup)
    thread.start()


# if __name__ == "__main__":
#     # Test: Replace with any folder you want to compress
#     start_zipping(r"C:\Users\ACHARPR\Desktop\1013\Tests_0000")
#
#     # Block the main thread until user presses Enter
#     # (since we don’t have a full PyQt app loop here)
#     input("Press Enter to exit...\n")
