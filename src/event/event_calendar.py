import heapq

from event.event_type import EventType
from event.scheduled_event import ScheduledEvent


class EventCalendar:
    def __init__(self):
        self.events = []
        self.next_sequence_number = 0

    def add_generation(self, time, source):
        self._add(ScheduledEvent(time, EventType.LOG_GENERATED, source=source))

    def add_worker_release(self, time, worker):
        self._add(ScheduledEvent(time, EventType.WORKER_RELEASED, worker=worker))

    def _add(self, event):
        key = (event.time, event.type.value, self.next_sequence_number)
        heapq.heappush(self.events, (key, event))
        self.next_sequence_number += 1

    def next(self):
        return heapq.heappop(self.events)[1]

    def is_empty(self):
        return not self.events

    def snapshot(self):
        return [e for _, e in sorted(self.events, key=lambda x: x[0])]
