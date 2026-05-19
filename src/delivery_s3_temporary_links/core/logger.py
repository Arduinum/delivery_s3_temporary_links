import logging
import logging.handlers
from os import path, makedirs
from pathlib import Path
from datetime import datetime


path_logs = f'{Path(__file__).resolve().parent.parent.parent.parent}/logs'

if not path.exists(path_logs):
    makedirs(name=path_logs)

format_date = '%Y-%m-%d_%H-%M-%S'
file_date = datetime.now().strftime(format_date)

format_log = ('%(asctime)s | [%(levelname)s] | %(name)s '
    '| (%(filename)s).%(funcName)s(%(lineno)d) | %(message)s')

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
formatter = logging.Formatter(format_log, datefmt=format_date)

console_logger = logging.StreamHandler()
console_logger.setLevel(logging.INFO)
console_logger.setFormatter(formatter)
logger.addHandler(console_logger)

file_handler = None

def ensure_file_handler():
    """Создаёт файловый обработчик логов с уровнем ERROR и добавляет 
    его к логгеру"""
    
    global file_handler
    if file_handler is None:
        filename = f'{path_logs}/log-{file_date}.log'
        file_handler = logging.handlers.RotatingFileHandler(
            filename=filename,
            mode='a',
            maxBytes=10 * 1024 * 1024,
            backupCount=10,
            encoding='utf-8'
        )
        file_handler.setLevel(logging.ERROR)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)


class ErrorFilter(logging.Filter):
    """Фильтр логгера, который при первом сообщении уровня ERROR и выше 
    создаёт файловый обработчик."""

    def filter(self, record):
        """При получении записи с уровнем ERROR создаёт файловый 
        обработчик."""

        if record.levelno >= logging.ERROR:
            ensure_file_handler()
        return True


logger.addFilter(ErrorFilter())
