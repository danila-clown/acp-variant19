import math

from request.log_entry import LogEntry
from request.log_level import LogLevel


class LogSource:
    """Источник логов - один микросервис (ИБ, ИЗ1: пуассоновский поток).

    Каждый создаваемый лог - отдельная заявка."""

    def __init__(self, source_id, intensity):
        self.id = source_id
        self.level = LogLevel.for_source(source_id)
        self.intensity = intensity
        self.generated_count = 0
        self.generation_times = []

    def generate_log(self, time, log_id):
        self.generated_count += 1
        self.generation_times.append(time)
        return LogEntry(log_id, self.id, self.generated_count, self.level, time)

    def get_next_generation_time(self, current_time, rng):
        # ИЗ1: экспоненциальный интервал, -ln(U) / lambda
        return current_time - math.log(1.0 - rng.random()) / self.intensity
