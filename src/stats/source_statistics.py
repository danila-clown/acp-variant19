class SourceStatistics:
    """Статистика одного источника."""

    def __init__(self):
        self.generated = 0
        self.rejected = 0
        self.completed = 0
        self.waiting_sum = 0.0
        self.waiting_square_sum = 0.0
        self.service_sum = 0.0
        self.service_square_sum = 0.0
        self.system_time_sum = 0.0

    def record_generated(self):
        self.generated += 1

    def record_rejected(self):
        self.rejected += 1

    def record_service_start(self, log, time):
        waiting = time - log.buffer_entered_at          # Tбп
        self.waiting_sum += waiting
        self.waiting_square_sum += waiting * waiting

    def record_completed(self, log, time):
        service = time - log.service_started_at         # Tобсл
        self.service_sum += service
        self.service_square_sum += service * service
        self.system_time_sum += time - log.created_at   # Tпреб
        self.completed += 1

    def rejection_probability(self):
        return self.rejected / self.generated if self.generated else 0.0

    def _avg(self, total):
        return total / self.completed if self.completed else 0.0

    def average_waiting(self):
        return self._avg(self.waiting_sum)

    def average_service(self):
        return self._avg(self.service_sum)

    def average_system_time(self):
        return self._avg(self.system_time_sum)

    def waiting_variance(self):
        if not self.completed:
            return 0.0
        return max(0.0, self.waiting_square_sum / self.completed - self.average_waiting() ** 2)

    def service_variance(self):
        if not self.completed:
            return 0.0
        return max(0.0, self.service_square_sum / self.completed - self.average_service() ** 2)
