class SelectionDispatcher:
    """ДВ: выбор worker (Д2П1) и лога (Д2Б5, пакетом по номеру источника).

    Терминология:
    - заявка - один лог; воркер обслуживает ровно одну заявку за раз;
    - пакет - не единица обслуживания, а правило выбора (Д2Б5): все логи одного
      источника, лежащие в буфере. Они обслуживаются по одному, подряд, пока логи
      этого источника есть в буфере; после этого выбирается источник с наименьшим
      номером среди оставшихся логов.
    """

    def __init__(self, buffer, workers, calendar, statistics,
                 service_min, service_max, rng):
        self.buffer = buffer
        self.workers = workers
        self.calendar = calendar
        self.statistics = statistics
        self.service_min = service_min
        self.service_max = service_max
        self.rng = rng
        self.current_packet_source_id = None

    def dispatch(self, time):
        """Вызывается после постановки лога в буфер и после освобождения worker."""
        while not self.buffer.is_empty():
            worker = self.find_free_worker_by_priority()
            if worker is None:
                break
            source_id = self.choose_packet_source()
            log = self.buffer.extract_oldest_of_source(source_id)
            self.start_service(worker, log, time)
        if self.buffer.is_empty():
            self.current_packet_source_id = None

    def find_free_worker_by_priority(self):
        # Д2П1: поиск всегда начинается с Worker 1
        for worker in self.workers:
            if worker.is_free():
                return worker
        return None

    def choose_packet_source(self):
        cur = self.current_packet_source_id
        if cur is None or not self.buffer.has_logs_of_source(cur):
            cur = self.buffer.find_highest_priority_source()
            self.current_packet_source_id = cur
        return cur

    def start_service(self, worker, log, time):
        log.mark_processing(time)
        finish_time = worker.start_processing(
            log, time, self.service_min, self.service_max, self.rng)
        self.statistics.record_service_start(log, worker, time)
        self.calendar.add_worker_release(finish_time, worker)
