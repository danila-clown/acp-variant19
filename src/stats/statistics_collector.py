from request.log_level import LogLevel
from request.log_status import LogStatus
from stats.source_statistics import SourceStatistics


class StatisticsCollector:
    def __init__(self, source_count):
        self.by_source = {i: SourceStatistics() for i in range(1, source_count + 1)}

    def record_generated(self, log):
        self.by_source[log.source_id].record_generated()

    def record_rejected(self, log):
        self.by_source[log.source_id].record_rejected()

    def record_service_start(self, log, worker, time):
        self.by_source[log.source_id].record_service_start(log, time)

    def record_completed(self, log, worker, time):
        log.completed_at = time
        log.status = LogStatus.COMPLETED
        self.by_source[log.source_id].record_completed(log, time)

    def total_generated(self):
        return sum(s.generated for s in self.by_source.values())

    def total_rejected(self):
        return sum(s.rejected for s in self.by_source.values())

    def total_completed(self):
        return sum(s.completed for s in self.by_source.values())

    def total_rejection_probability(self):
        g = self.total_generated()
        return self.total_rejected() / g if g else 0.0

    def print_summary(self, workers, total_time):
        """ОР1: сводная таблица результатов."""
        print()
        print("================ ИТОГОВАЯ СТАТИСТИКА (ОР1) ================")
        print(f"{'Источник':<9}{'Уровень':<10}{'Создано':>9}{'Отказы':>9}{'Pотк':>9}"
              f"{'Tпреб':>10}{'Tбп':>10}{'Tобсл':>10}{'Dбп':>10}{'Dобсл':>10}")
        for source_id, s in self.by_source.items():
            print(f"{'И' + str(source_id):<9}{LogLevel.for_source(source_id).name:<10}{s.generated:>9}{s.rejected:>9}"
                  f"{s.rejection_probability() * 100:>8.2f}%"
                  f"{s.average_system_time():>10.3f}{s.average_waiting():>10.3f}"
                  f"{s.average_service():>10.3f}{s.waiting_variance():>10.3f}"
                  f"{s.service_variance():>10.3f}")
        print("-" * 96)
        print(f"Всего сгенерировано: {self.total_generated()}")
        print(f"Всего обработано:    {self.total_completed()}")
        print(f"Всего отказов:       {self.total_rejected()}")
        print(f"Общая вероятность отказа: {self.total_rejection_probability() * 100:.2f}%")
        print(f"Общее время реализации: {total_time:.4f}")
        print("\nЗагрузка worker-процессов:")
        for w in workers:
            util = w.total_busy_time / total_time if total_time else 0.0
            print(f"П{w.id}: занято {w.total_busy_time:.4f}, загрузка {util * 100:.2f}%")
        print("=" * 59)
