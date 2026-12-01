from simulation.service_interval import ServiceInterval


class Worker:
    """Прибор-воркер."""

    def __init__(self, worker_id):
        self.id = worker_id
        self.current_log = None
        self.busy_until = 0.0
        self.total_busy_time = 0.0
        self.service_history = []

    def is_free(self):
        return self.current_log is None

    def start_processing(self, log, time, service_min, service_max, rng):
        """ПЗ2: равномерное время обслуживания U[min; max]. Возвращает момент завершения."""
        duration = service_min + rng.random() * (service_max - service_min)
        self.current_log = log
        self.busy_until = time + duration
        self.total_busy_time += duration
        self.service_history.append(ServiceInterval(log, time, self.busy_until))
        return self.busy_until

    def finish_processing(self):
        finished = self.current_log
        self.current_log = None
        return finished
