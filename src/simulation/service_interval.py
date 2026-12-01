from dataclasses import dataclass


@dataclass(frozen=True)
class ServiceInterval:
    log: object
    start: float
    finish: float
