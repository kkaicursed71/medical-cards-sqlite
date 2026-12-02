"""
Скрипт автоматической выгрузки данных из SQLite в JSON, CSV, XML и YAML (Лабораторная работа №5).

Примеры запуска из корня проекта:
    python src/export_data.py           # выгрузка medical_cards со вложенными patients и visits
    python src/export_data.py doctors   # универсальная выгрузка любой другой таблицы БД
"""

import sys

from database.database import init_db
from services import export_service


def main():
    init_db()

    if len(sys.argv) > 1:
        table_name = sys.argv[1].strip()
        count, paths = export_service.export_any_table(table_name)
        source_desc = f"таблицы «{table_name}»"
    else:
        count, paths = export_service.export_medical_cards()
        source_desc = "таблицы «medical_cards» (со вложенными patients и visits)"

    print(f"Успешно экспортировано записей из {source_desc}: {count}")
    print("Созданы файлы:")
    for fmt, path in paths.items():
        print(f"  [{fmt.upper():<4}] {path}")


if __name__ == "__main__":
    main()
