from dataclasses import dataclass

from event.event_type import EventType


@dataclass
class ScheduledEvent:
    time: float
    type: EventType
    source: object = None       # LogSource для LOG_GENERATED
    worker: object = None       # Worker для WORKER_RELEASED

    def describe(self):
        if self.type == EventType.LOG_GENERATED:
            return f"t={self.time:9.4f}  LOG_GENERATED   источник И{self.source.id}"
        return f"t={self.time:9.4f}  WORKER_RELEASED  Worker {self.worker.id}"
