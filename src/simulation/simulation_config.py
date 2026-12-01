from dataclasses import dataclass
from typing import Optional


@dataclass
class SimulationConfig:
    source_count: int = 3             # число источников (микросервисов)
    worker_count: int = 2             # число приборов (воркеров)
    buffer_capacity: int = 5          # размер кольцевого буфера
    requests_per_source: Optional[int] = 20   # логов от каждого источника (None - подбор в ОР1)
    intensity: float = 0.15           # lambda каждого источника
    service_min: float = 2.0          # ПЗ2: нижняя граница
    service_max: float = 8.0          # ПЗ2: верхняя граница
    automatic: bool = False           # True - автоматический режим (ОР1)
    seed: Optional[int] = None
