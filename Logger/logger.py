import logging
import os
import sys
from Tools.MetaScan.Scripts.src.data.db_loader import ConfigLoader
class Logger:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Logger, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        try:

            self.logger = logging.getLogger("MetaValidatorLogger")
            self.logger.setLevel(logging.DEBUG)

            if not self.logger.handlers:
                if getattr(sys, 'frozen', False):
                    # Running as compiled .exe
                    base_path = os.path.dirname(sys.executable)
                else:
                    # Running as Python script
                    base_path = r"C:\Users\ACHARPR\Desktop\PostProccess"
                if os.path.exists(os.path.join(base_path,'LOGS')):
                    pass
                else:
                    os.makedirs(os.path.join(base_path,'LOGS'))

                log_dir = os.path.join(base_path,'LOGS')
                os.makedirs(log_dir, exist_ok=True)

                log_file = os.path.join(log_dir, "Logs.log")

                # File handler
                print('-'*20,log_file)
                file_handler = logging.FileHandler(log_file, mode='w')
                file_handler.setLevel(logging.DEBUG)

                # Console handler
                console_handler = logging.StreamHandler(sys.stdout)
                console_handler.setLevel(logging.DEBUG)

                # Formatter
                formatter = logging.Formatter(
                    '%(asctime)s -- %(filename)s %(levelname)s --Line %(lineno)d -- %(message)s'
                )
                file_handler.setFormatter(formatter)
                console_handler.setFormatter(formatter)

                # Attach handlers
                self.logger.addHandler(file_handler)
                self.logger.addHandler(console_handler)

                self.logger.propagate = False

        except Exception as e:
            print(f"Exception in Logger setup: {str(e)}")

    def get_logger(self):
        return self.logger
