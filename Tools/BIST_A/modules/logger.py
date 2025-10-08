import os
import sys
import logging
import inspect




class Logger:
    def __init__(self, name, log_file=None, log_level=logging.DEBUG):
        self.logger = logging.getLogger(name)
        sys.excepthook = self.custom_excepthook
        self.logger.setLevel(log_level)

        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

        # Create a handler for logging to a file if log_file is provided
        if log_file:
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)

        # Create a handler for logging to the console
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)

    def custom_excepthook(self, type, value, traceback):
        self.logger.error("Uncaught exception", exc_info=(type, value, traceback))

    def log(self, message, log_level=logging.INFO):
        frame = inspect.currentframe()
        while frame:
            co = frame.f_code
            filename = co.co_filename
            if filename == __file__:
                frame = frame.f_back
            else:
                break

        if frame:
            caller_file = filename
        else:
            caller_file = "unknown"
        caller_file = os.path.basename(str(caller_file))
        lineno = frame.f_lineno
        message = "{} - line {} - ".format(caller_file, lineno) + message
        if log_level == logging.DEBUG:
            self.logger.debug(message)
        elif log_level == logging.INFO:
            self.logger.info(message)
        elif log_level == logging.WARNING:
            self.logger.warning(message)
        elif log_level == logging.ERROR:
            self.logger.error(message)
        elif log_level == logging.CRITICAL:
            self.logger.critical(message)
        else:
            raise ValueError("Invalid log level")

    def close_logger_file(self):
        for handler in self.logger.handlers[:]:
            self.logger.removeHandler(handler)
            handler.close()


if __name__ == "__main__":
    # Example usage of the custom logger
    my_logger = Logger("MyApp", log_file="myapp.log", log_level=logging.DEBUG)

    my_logger.log("This is a debug message.", logging.DEBUG)
    my_logger.log("This is an info message.", logging.INFO)
    my_logger.log("This is a warning message.", logging.WARNING)
    my_logger.log("This is an error message.", logging.ERROR)
    my_logger.log("This is a critical message.", logging.CRITICAL)