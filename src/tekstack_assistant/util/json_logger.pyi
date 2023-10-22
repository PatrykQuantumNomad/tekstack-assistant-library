from pythonjsonlogger import jsonlogger

class JsonFormatter(jsonlogger.JsonFormatter):
    def __init__(self, *args, **kwargs) -> None: ...
