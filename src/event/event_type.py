from enum import Enum


class EventType(Enum):
    # значение = порядок обработки при одинаковом времени
    WORKER_RELEASED = 0
    LOG_GENERATED = 1
