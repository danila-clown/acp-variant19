"""Точка входа.

Пошаговый режим (ОД1):
    python main.py
    python main.py --source-count 4 --worker-count 2 --buffer-capacity 3

Автоматический режим (ОР1):
    python main.py --automatic
    python main.py --automatic --source-count 10 --requests-per-source 500

Если в автоматическом режиме не указан --requests-per-source,
число логов подбирается автоматически по вероятности отказа.
"""

import argparse
import random
import sys

from simulation.auto_mode_runner import AutoModeRunner
from simulation.simulation_config import SimulationConfig
from simulation.simulation_engine import SimulationEngine

DEFAULT_REQUESTS_PER_SOURCE = 20


def int_in_range(low, high):
    def parse(text):
        try:
            value = int(text)
        except ValueError:
            raise argparse.ArgumentTypeError("должно быть целым числом")
        if not low <= value <= high:
            raise argparse.ArgumentTypeError(f"должно быть в диапазоне от {low} до {high}")
        return value
    return parse


def positive_float(text):
    try:
        value = float(text.replace(",", "."))
    except ValueError:
        raise argparse.ArgumentTypeError("должно быть числом")
    if not value > 0 or value == float("inf"):
        raise argparse.ArgumentTypeError("должно быть положительным числом")
    return value


def parse_args():
    d = SimulationConfig()
    p = argparse.ArgumentParser(description="СМО, вариант 19: агрегация логов микросервисов")
    p.add_argument("--source-count", type=int_in_range(1, 1000), default=d.source_count,
                   help="число источников (микросервисов), по умолчанию %(default)s")
    p.add_argument("--worker-count", type=int_in_range(1, 100), default=d.worker_count,
                   help="число worker-процессов, по умолчанию %(default)s")
    p.add_argument("--buffer-capacity", type=int_in_range(1, 10000), default=d.buffer_capacity,
                   help="размер кольцевого буфера, по умолчанию %(default)s")
    p.add_argument("--requests-per-source", type=int_in_range(1, 1000000), default=None,
                   help="сколько логов создаёт каждый источник (по умолчанию 20; в автоматическом "
                        "режиме без этого параметра подбирается автоматически)")
    p.add_argument("--lambda", dest="intensity", type=positive_float, default=d.intensity,
                   help="интенсивность lambda каждого источника, по умолчанию %(default)s")
    p.add_argument("--service-min", type=positive_float, default=d.service_min,
                   help="минимальное время обслуживания, по умолчанию %(default)s")
    p.add_argument("--service-max", type=positive_float, default=d.service_max,
                   help="максимальное время обслуживания, по умолчанию %(default)s")
    p.add_argument("--automatic", action="store_true", help="автоматический режим (ОР1)")
    p.add_argument("--seed", type=int, default=None,
                   help="зерно генератора случайных чисел (по умолчанию случайное)")
    args = p.parse_args()
    if args.service_max < args.service_min:
        p.error("--service-max не может быть меньше --service-min")
    return args


def print_params(config):
    print("Используемые параметры:")
    print(f"Количество источников (микросервисов): {config.source_count}")
    print(f"Количество worker-процессов: {config.worker_count}")
    print(f"Вместимость буфера: {config.buffer_capacity}")
    if config.requests_per_source is None:
        print("Логов от каждого источника: подбирается автоматически")
    else:
        print(f"Логов от каждого источника: {config.requests_per_source}")
    print(f"Интенсивность lambda (каждого источника): {config.intensity}")
    print(f"Время обслуживания: U[{config.service_min}; {config.service_max}]")
    print(f"Режим: {'Автоматический (ОР1)' if config.automatic else 'Пошаговый (ОД1)'}")
    print(f"Зерно генератора (seed): {config.seed}\n")


def main():
    args = parse_args()
    seed = args.seed if args.seed is not None else random.randrange(1, 1_000_000)
    requests = args.requests_per_source
    if requests is None and not args.automatic:
        requests = DEFAULT_REQUESTS_PER_SOURCE
    config = SimulationConfig(
        source_count=args.source_count,
        worker_count=args.worker_count,
        buffer_capacity=args.buffer_capacity,
        requests_per_source=requests,
        intensity=args.intensity,
        service_min=args.service_min,
        service_max=args.service_max,
        automatic=args.automatic,
        seed=seed,
    )
    print_params(config)
    if config.automatic:
        AutoModeRunner(config).run()
    else:
        SimulationEngine(config).run()


if __name__ == "__main__":
    sys.exit(main())
