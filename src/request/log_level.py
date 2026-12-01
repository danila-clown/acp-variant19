from enum import Enum


class LogLevel(Enum):
    CRITICAL = "CRITICAL"
    WARNING = "WARNING"
    INFO = "INFO"

    @staticmethod
    def for_source(source_id):
        """Уровень логов источника: И1 - Critical, И2 - Warning, остальные - Info."""
        if source_id == 1:
            return LogLevel.CRITICAL
        if source_id == 2:
            return LogLevel.WARNING
        return LogLevel.INFO
