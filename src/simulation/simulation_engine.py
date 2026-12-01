import random

from dispatchers.placement_dispatcher import PlacementDispatcher
from dispatchers.selection_dispatcher import SelectionDispatcher
from event.event_calendar import EventCalendar
from event.event_type import EventType
from simulation.log_source import LogSource
from simulation.ring_buffer import RingBuffer
from simulation.simulation_config import SimulationConfig
from simulation.worker import Worker
from stats.statistics_collector import StatisticsCollector

WIDTH = 100                    # ширина временной диаграммы в символах
CURRENT_TIME_POSITION = 0.75   # где на диаграмме стоит текущее время


class SimulationEngine:
    def __init__(self, config: SimulationConfig, input_func=input):
        self.config = config
        self.input_func = input_func
        self.rng = random.Random(config.seed)
        self.current_time = 0.0
        self.next_log_id = 1
        self.sources = [LogSource(i, config.intensity) for i in range(1, config.source_count + 1)]
        self.workers = [Worker(i) for i in range(1, config.worker_count + 1)]
        self.calendar = EventCalendar()
        self.buffer = RingBuffer(config.buffer_capacity)
        self.statistics = StatisticsCollector(config.source_count)
        self.placement_dispatcher = PlacementDispatcher(self.buffer, self.statistics)
        self.selection_dispatcher = SelectionDispatcher(
            self.buffer, self.workers, self.calendar, self.statistics,
            config.service_min, config.service_max, self.rng)

    # ------------------------------------------------------------ основной цикл

    def run(self, print_summary=True):
        for source in self.sources:
            first_time = source.get_next_generation_time(0.0, self.rng)
            self.calendar.add_generation(first_time, source)

        batch = self.config.automatic
        if not batch:
            print("НАЧАЛЬНОЕ СОСТОЯНИЕ")
            self.print_state()

        while not self.calendar.is_empty():
            event = self.calendar.next()
            self.current_time = event.time
            description = event.describe()

            if event.type == EventType.LOG_GENERATED:
                self.process_generation(event)
            else:
                self.process_worker_release(event)

            if not batch:
                print(f"\nСобытие: {description}")
                print("=" * 60)
                try:
                    answer = self.input_func(
                        "Enter - следующий шаг, a - выполнить всё до конца, q - выход: ").strip().lower()
                except EOFError:
                    answer = "a"
                if answer == "q":
                    return
                if answer == "a":
                    batch = True
                    continue
                self.print_state()

        if not self.config.automatic and not batch:
            print("\nКалендарь событий пуст. Моделирование завершено.\n")
        if print_summary:
            self.statistics.print_summary(self.workers, self.current_time)

    # ------------------------------------------------------------ обработка событий

    def process_generation(self, event):
        """Подпроцесс А: генерация и постановка лога."""
        source = event.source
        log = source.generate_log(self.current_time, self.next_log_id)
        self.next_log_id += 1
        self.statistics.record_generated(log)

        if source.generated_count < self.config.requests_per_source:
            next_time = source.get_next_generation_time(self.current_time, self.rng)
            self.calendar.add_generation(next_time, source)

        self.placement_dispatcher.place_log(log, self.current_time)
        self.selection_dispatcher.dispatch(self.current_time)

    def process_worker_release(self, event):
        """Подпроцесс Б: освобождение worker."""
        worker = event.worker
        completed = worker.finish_processing()
        if completed is None:
            raise RuntimeError(f"Событие освобождения для свободного worker {worker.id}")
        self.statistics.record_completed(completed, worker, self.current_time)
        self.selection_dispatcher.dispatch(self.current_time)

    # ------------------------------------------------------------ ОД1: вывод состояния

    def print_state(self):
        print(f"Текущее модельное время: {self.current_time:.4f}")
        self.print_temporal_diagram()

        print("\nИсточники:")
        for s in self.sources:
            print(f"И{s.id} ({s.level.name}): сгенерировано {s.generated_count} / {self.config.requests_per_source}")

        print("\nКалендарь событий:")
        events = self.calendar.snapshot()
        for e in events:
            print("   " + e.describe())
        if not events:
            print("   (пуст)")

        print("\nБуфер (кольцо):")
        print(self.buffer.describe())
        print(f"Занято: {self.buffer.size()}/{self.buffer.capacity} | "
              f"Указатель постановки: {self.buffer.put_pointer + 1}")
        packet = self.selection_dispatcher.current_packet_source_id
        print(f"Текущий пакет (Д2Б5): {'И' + str(packet) if packet else 'нет'}")

        print("\nWorker-процессы:")
        for w in self.workers:
            if w.is_free():
                print(f"П{w.id}: СВОБОДЕН")
            else:
                print(f"П{w.id}: обрабатывает {w.current_log.label()}, "
                      f"завершение в t={w.busy_until:.4f}")

    def print_temporal_diagram(self):
        now = self.current_time
        duration = 5 * self.config.service_max
        window_start = now - duration * CURRENT_TIME_POSITION
        window_end = window_start + duration
        now_pos = self.timeline_position(now, window_start, window_end)

        print(f"Окно: {window_start:.4f} .. {window_end:.4f} | Текущее время: {now:.4f}")

        for source in self.sources:
            line = ["."] * WIDTH
            for t in source.generation_times:
                if window_start <= t <= window_end:
                    line[self.timeline_position(t, window_start, window_end)] = "*"
            if line[now_pos] in ".=>":
                line[now_pos] = "|"
            print(f"И{source.id:<3d} {''.join(line)}")

        for worker in self.workers:
            line = ["."] * WIDTH
            for interval in worker.service_history:
                visible_start = max(interval.start, window_start)
                visible_finish = min(interval.finish, window_end)
                if visible_start >= visible_finish:
                    continue
                a = self.timeline_position(visible_start, window_start, window_end)
                b = self.timeline_position(visible_finish, window_start, window_end)
                in_progress = interval.start <= now < interval.finish
                for x in range(a, b + 1):
                    line[x] = ">" if (x < now_pos and in_progress) else "="
                if window_start <= interval.start <= window_end:
                    for j, ch in enumerate(interval.log.label()):
                        if a + j <= b and a + j < WIDTH:
                            line[a + j] = ch
            if line[now_pos] in ".=>":
                line[now_pos] = "|"
            print(f"П{worker.id:<3d} {''.join(line)}")

        print("     " + f"{window_start:.2f}" + " " * max(1, WIDTH - 8) + f"{window_end:.2f}")
        print("     " + " " * now_pos + f"^ текущее время {now:.2f}")

    @staticmethod
    def timeline_position(time, window_start, window_end):
        relative = (time - window_start) / (window_end - window_start)
        return max(0, min(WIDTH - 1, round(relative * (WIDTH - 1))))
