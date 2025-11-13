import logging


class Logger:
    __instance = None

    def __new__(cls, *args, **kwargs):
        if not cls.__instance:
            cls.__instance = super().__new__(cls)
        return cls.__instance

    def __init__(self):
        if not hasattr(self, "initialized"):
            self.format = '%(asctime)s - %(levelname)s - %(message)s'
            self.level = 'INFO'
            self.logger = logging.getLogger()
            self.logger.setLevel(self.level)
            formatter = logging.Formatter(self.format)
            stream_handler = logging.StreamHandler()
            stream_handler.setFormatter(formatter)
            self.logger.addHandler(stream_handler)
            self.initialized = True
