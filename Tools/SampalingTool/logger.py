from Instanciter.Instanceaes import Objects



class Logger:

    @staticmethod
    def log_message(message: str, level: str = "INFO"):
        """Append timestamped and styled logs to both log consoles and save to file."""
        # timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        # style_map = {
        #     "INFO": ("#90caf9", "\u2139\ufe0f"),
        #     "SUCCESS": ("#66bb6a", "\u2705"),
        #     "ERROR": ("#ef5350", "\u274c"),
        #     "WARNING": ("#ffa726", "\u26a0\ufe0f")
        # }
        # color, icon = style_map.get(level.upper(), ("#ffffff", "\ud83d\udd39"))
        # html_msg = f'<span style="color:{color};">{icon} [{timestamp}] {message}</span><br>'
        #
        # for console in self.synced_log_consoles:
        #     console.append(html_msg)
        #
        # with open("ui_logs.log", "a") as log_file:
        #     log_file.write(f"[{timestamp}] {level.upper()}: {message}\n")
        try:
            match level.upper():
                case 'INFO':
                    Objects.logger.info(message)
                case 'SUCCESS':
                    Objects.logger.info(message)
                case 'ERROR':
                    Objects.logger.error(message)
                case 'WARNING':
                    Objects.logger.warning(message)
        except Exception as e:
            Objects.logger.error(f"Exception in log_message: {e}", "ERROR")