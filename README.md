# Система агрегации и анализа логов микросервисов (Log Aggregation Pipeline)
Онищук Данила Андреевич, группа 5130904/40102, **вариант 19**

## Вариант задания

| Код | Расшифровка |
| --- | --- |
| ИБ | бесконечный источник |
| ИЗ1 | пуассоновский поток (экспоненциальные интервалы между заявками) |
| ПЗ2 | равномерный закон времени обслуживания |
| Д1ОЗ1 | постановка в буфер по кольцу (Ring Buffer) |
| Д1ОО1 | отказ под указателем |
| Д2П1 | приоритет по номеру прибора |
| Д2Б5 | приоритет по номеру источника, заявки пакетом |
| ОР1 | автоматический режим: сводная таблица результатов |
| ОД1 | пошаговый режим: календарь событий, буфер, состояние приборов |

Предметная область: микросервисы (источники И1–И3 по уровням Critical, Warning, Info)
шлют логи воркерам-парсерам. Если все воркеры заняты, логи попадают в кольцевой буфер

## Структура репозитория

```bash
~/code/edu/acp$
├── diagrams
│   ├── images
│   │   ├── диаграмма_1_общий_цикл.svg
│   │   ├── диаграмма_2_подпроцесс_генерации_и_постановки_лога.svg
│   │   ├── диаграмма_3_подпроцесс_выбора_и_освобождения_worker.svg
│   │   ├── диаграмма_4_последовательность.svg
│   │   └── диаграмма_классов.svg
│   └── sources
│       ├── class-diagram-variant-19.puml
│       ├── general-event-modeling-flowchart.puml
│       ├── subprocess-a-log-generation-and-placement.puml
│       ├── subprocess-b-selection-service-and-worker-release.puml
│       └── system-processing-sequence-diagram.puml
├── docs
│   ├── business-domain.md
│   └── mapping.md
└── README.md
```

### `docs/`

Текстовое описание предметной области

| Файл | Содержание |
| --- | --- |
| [business-domain.md](docs/business-domain.md) | Бизнес-домен: описание системы, элементы СМО (источники, буфер, приборы, дисциплины, заявка, отображение результатов) |
| [mapping.md](docs/mapping.md) | Маппинг элементов СМО на сущности бизнес-домена |

### `diagrams/sources/`

Исходники диаграмм в формате PlantUML (`.puml`)

### `diagrams/images/`

Диаграммы в формате SVG, собранные из исходников

## Диаграммы

| Диаграмма | Исходник | Изображение |
| --- | --- | --- |
| Диаграмма классов: структура программы и имена сущностей для реализации | [class-diagram-variant-19.puml](diagrams/sources/class-diagram-variant-19.puml) | [диаграмма_классов.svg](diagrams/images/диаграмма_классов.svg) |
| Диаграмма 1. Общий цикл событийного моделирования (в т. ч. подбор числа заявок для ОР1 и вывод ОД1) | [general-event-modeling-flowchart.puml](diagrams/sources/general-event-modeling-flowchart.puml) | [диаграмма_1_общий_цикл.svg](diagrams/images/диаграмма_1_общий_цикл.svg) |
| Диаграмма 2. Подпроцесс А: генерация лога и постановка (Д2П1, Д1ОЗ1, Д1ОО1) | [subprocess-a-log-generation-and-placement.puml](diagrams/sources/subprocess-a-log-generation-and-placement.puml) | [диаграмма_2_подпроцесс_генерации_и_постановки_лога.svg](diagrams/images/диаграмма_2_подпроцесс_генерации_и_постановки_лога.svg) |
| Диаграмма 3. Подпроцесс Б: выбор лога из буфера пакетом (Д2Б5), обслуживание (ПЗ2) и освобождение worker | [subprocess-b-selection-service-and-worker-release.puml](diagrams/sources/subprocess-b-selection-service-and-worker-release.puml) | [диаграмма_3_подпроцесс_выбора_и_освобождения_worker.svg](diagrams/images/диаграмма_3_подпроцесс_выбора_и_освобождения_worker.svg) |
| Диаграмма 4. Последовательность взаимодействия компонентов системы | [system-processing-sequence-diagram.puml](diagrams/sources/system-processing-sequence-diagram.puml) | [диаграмма_4_последовательность.svg](diagrams/images/диаграмма_4_последовательность.svg) |

Диаграммы 2 и 3 раскрывают соответствующие шаги диаграммы 1
