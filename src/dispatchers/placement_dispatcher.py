class PlacementDispatcher:
    """ДП: постановка лога в буфер (Д1ОЗ1, при переполнении Д1ОО1)."""

    def __init__(self, buffer, statistics):
        self.buffer = buffer
        self.statistics = statistics

    def place_log(self, log, time):
        position = self.buffer.find_free_slot()
        if position >= 0:
            self.buffer.put(log, position, time)
            return
        # Д1ОО1: буфер полон - выбиваем лог под указателем, новый встаёт на его место
        rejected = self.buffer.eject_under_pointer(time)
        if rejected is not None:
            self.statistics.record_rejected(rejected)
        self.buffer.put(log, self.buffer.put_pointer, time)
