import dataclasses
import math

from simulation.simulation_engine import SimulationEngine


class AutoModeRunner:
    """ОР1. Если число логов на источник не задано, оно подбирается по формуле
    N = t^2 (1 - p) / (d^2 p), где t = 1.643, d = 0.1, N - общее число логов."""
    T = 1.643
    DELTA = 0.1
    START_N = 100
    MAX_N = 200000

    def __init__(self, config):
        self.config = config

    def run(self):
        """Выполняет прогоны и печатает итоговую таблицу."""
        if self.config.requests_per_source is not None:
            engine = self.run_once(self.config.requests_per_source, 0)
        else:
            engine = self.find_required_log_count()
        engine.statistics.print_summary(engine.workers, engine.current_time)

    def find_required_log_count(self):
        engine = self.run_once(self.per_source(self.START_N), 0)
        p0 = engine.statistics.total_rejection_probability()
        for iteration in range(1, 20):
            if p0 == 0:
                break                           # отказов нет - подбор не нужен
            n = self.per_source(min(self.estimate_count(p0), self.MAX_N))
            engine = self.run_once(n, iteration)
            p1 = engine.statistics.total_rejection_probability()
            if abs(p0 - p1) < 0.1 * p0:
                break
            p0 = p1
        return engine

    def estimate_count(self, p):
        return int(self.T ** 2 * (1 - p) / (self.DELTA ** 2 * p)) + 1

    def per_source(self, total):
        return max(1, math.ceil(total / self.config.source_count))

    def run_once(self, requests_per_source, iteration):
        seed = None if self.config.seed is None else self.config.seed + iteration
        cfg = dataclasses.replace(self.config, requests_per_source=requests_per_source, seed=seed)
        engine = SimulationEngine(cfg)
        engine.run(print_summary=False)
        return engine
