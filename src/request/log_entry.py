from dataclasses import dataclass

from request.log_level import LogLevel
from request.log_status import LogStatus


@dataclass
class LogEntry:
    """Заявка - лог от микросервиса."""
    id: int
    source_id: int
    sequence_number: int            # номер лога внутри источника
    level: LogLevel                 # уровень критичности лога
    created_at: float
    buffer_entered_at: float = 0.0
    service_started_at: float = 0.0
    completed_at: float = 0.0
    rejected_at: float = 0.0
    status: LogStatus = LogStatus.CREATED

    def label(self):
        return f"({self.source_id},{self.sequence_number})"

    def mark_buffered(self, time):
        self.status = LogStatus.IN_BUFFER
        self.buffer_entered_at = time

    def mark_processing(self, time):
        self.status = LogStatus.PROCESSING
        self.service_started_at = time

    def mark_completed(self, time):
        self.status = LogStatus.COMPLETED
        self.completed_at = time

    def mark_rejected(self, time):
        self.status = LogStatus.REJECTED
        self.rejected_at = time
