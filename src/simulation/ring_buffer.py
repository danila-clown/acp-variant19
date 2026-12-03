class RingBuffer:
    """Кольцевой буфер: Д1ОЗ1 - постановка по кольцу, Д1ОО1 - отказ под указателем."""

    def __init__(self, capacity):
        self.capacity = capacity
        self.slots = [None] * capacity
        self.put_pointer = 0

    def find_free_slot(self):
        """Д1ОЗ1: поиск свободного места по кольцу, начиная с put_pointer."""
        for offset in range(self.capacity):
            index = (self.put_pointer + offset) % self.capacity
            if self.slots[index] is None:
                return index
        return -1

    def put(self, log, position, time):
        self.slots[position] = log
        log.mark_buffered(time)
        self.put_pointer = (position + 1) % self.capacity

    def eject_under_pointer(self, time):
        """Д1ОО1: выбивает лог под put_pointer и возвращает его."""
        removed = self.slots[self.put_pointer]
        self.slots[self.put_pointer] = None
        if removed is not None:
            removed.mark_rejected(time)
        return removed

    def is_empty(self):
        return all(s is None for s in self.slots)

    def size(self):
        return sum(1 for s in self.slots if s is not None)

    def has_logs_of_source(self, source_id):
        """Есть ли в буфере хотя бы один лог источника (то есть не закончился ли его пакет)."""
        return any(s is not None and s.source_id == source_id for s in self.slots)

    def find_highest_priority_source(self):
        """Наименьший номер источника среди логов в буфере."""
        return min(s.source_id for s in self.slots if s is not None)

    def extract_oldest_of_source(self, source_id):
        """Извлекает ОДИН лог источника, дольше всех лежащий в буфере (FIFO внутри пакета).
        put_pointer не меняется."""
        candidates = [(s.buffer_entered_at, s.id, i)
                      for i, s in enumerate(self.slots)
                      if s is not None and s.source_id == source_id]
        _, _, index = min(candidates)
        log = self.slots[index]
        self.slots[index] = None
        return log

    def describe(self):
        return " | ".join(f"{i + 1:2d}: {s.label() if s else '—'}" for i, s in enumerate(self.slots))
