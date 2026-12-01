from enum import Enum


class LogStatus(Enum):
    CREATED = "CREATED"
    IN_BUFFER = "IN_BUFFER"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    REJECTED = "REJECTED"
