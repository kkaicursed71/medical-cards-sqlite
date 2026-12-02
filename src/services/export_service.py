"""
Универсальный сервис сериализации данных в форматы JSON, CSV, XML и YAML.
Работает с произвольным списком словарей (включая вложенные словари и списки)
и не требует переработки при изменении таблицы или набора полей.
"""

import csv
import json
import os
import xml.etree.ElementTree as ET
from typing import Any

from database.database import PROJECT_DIR, fetch_table_as_dicts
from repositories import medical_card_repository

DEFAULT_OUT_DIR = os.path.join(PROJECT_DIR, "out")


# ==================== 1. СЕРИАЛИЗАЦИЯ В JSON ====================


def export_to_json(records: list[dict[str, Any]], file_path: str):
    """Сохраняет список структурированных записей в файл JSON."""
    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(records, file, ensure_ascii=False, indent=2)


# ==================== 2. СЕРИАЛИЗАЦИЯ В CSV ====================


def _flatten_value_for_csv(record: dict[str, Any], prefix: str = "") -> dict[str, str]:
    """
    Универсально преобразует вложенный словарь в плоскую строку для CSV:
    - вложенные словари разворачиваются в колонки вида 'parent_field';
    - списки объединяются в одну строку через разделитель ';'.
    """
    flat: dict[str, str] = {}
    for key, value in record.items():
        col_name = f"{prefix}_{key}" if prefix else str(key)

        if isinstance(value, dict):
            flat.update(_flatten_value_for_csv(value, prefix=col_name))
        elif isinstance(value, list):
            parts = []
            for item in value:
                if isinstance(item, dict):
                    item_str = ", ".join(f"{k}={v}" for k, v in item.items())
                    parts.append(item_str)
                else:
                    parts.append(str(item))
            flat[col_name] = "; ".join(parts) if any(isinstance(x, dict) for x in value) else ";".join(parts)
        elif isinstance(value, bool):
            flat[col_name] = "true" if value else "false"
        elif value is None:
            flat[col_name] = ""
        else:
            flat[col_name] = str(value)

    return flat


def export_to_csv(records: list[dict[str, Any]], file_path: str):
    """Сохраняет список записей в файл CSV (UTF-8 с BOM для корректного открытия в Excel)."""
    flat_rows = [_flatten_value_for_csv(rec) for rec in records]

    # Собираем все уникальные заголовки колонок в порядке появления
    fieldnames: list[str] = []
    for row in flat_rows:
        for key in row.keys():
            if key not in fieldnames:
                fieldnames.append(key)

    with open(file_path, "w", encoding="utf-8-sig", newline="") as file:
        if not fieldnames:
            return
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(flat_rows)


# ==================== 3. СЕРИАЛИЗАЦИЯ В XML ====================


def _safe_xml_tag(name: str) -> str:
    """Формирует допустимое имя XML-тега из названия поля."""
    cleaned = "".join(ch if (ch.isalnum() or ch == "_") else "_" for ch in str(name).strip())
    if not cleaned or cleaned[0].isdigit():
        cleaned = f"field_{cleaned}"
    return cleaned


def _singular_tag(plural_name: str) -> str:
    """Определяет имя дочернего тега для элементов списка (например, visits -> visit)."""
    if plural_name.endswith("s") and len(plural_name) > 1:
        return plural_name[:-1]
    return "item"


def _append_xml_node(parent: ET.Element, key: str, value: Any):
    """Рекурсивно добавляет узел в XML-дерево для любого типа значения."""
    tag = _safe_xml_tag(key)

    if isinstance(value, dict):
        node = ET.SubElement(parent, tag)
        for sub_key, sub_val in value.items():
            _append_xml_node(node, sub_key, sub_val)
    elif isinstance(value, list):
        list_node = ET.SubElement(parent, tag)
        child_tag = _singular_tag(tag)
        for item in value:
            if isinstance(item, dict):
                item_node = ET.SubElement(list_node, child_tag)
                for sub_key, sub_val in item.items():
                    _append_xml_node(item_node, sub_key, sub_val)
            else:
                _append_xml_node(list_node, child_tag, item)
    else:
        node = ET.SubElement(parent, tag)
        if value is None:
            node.text = ""
        elif isinstance(value, bool):
            node.text = "true" if value else "false"
        else:
            node.text = str(value)


def export_to_xml(
    records: list[dict[str, Any]],
    file_path: str,
    root_tag: str = "records",
    item_tag: str = "record",
):
    """Сохраняет список структурированных записей в отформатированный файл XML."""
    root = ET.Element(_safe_xml_tag(root_tag))
    for rec in records:
        item_elem = ET.SubElement(root, _safe_xml_tag(item_tag))
        for key, val in rec.items():
            _append_xml_node(item_elem, key, val)

    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(file_path, encoding="utf-8", xml_declaration=True)


# ==================== 4. СЕРИАЛИЗАЦИЯ В YAML ====================


def _format_yaml_scalar(value: Any) -> str:
    """Форматирует скалярное значение по правилам спецификации YAML 1.2."""
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)

    text = str(value)
    if text == "":
        return '""'

    yaml_keywords = {"true", "false", "null", "yes", "no", "on", "off", "~"}
    special_starts = tuple("-?:,[]{}#&*!|>'\"%@`+")
    needs_quotes = (
        text.lower() in yaml_keywords
        or text.isdigit()
        or text != text.strip()
        or text.startswith(special_starts)
        or ":" in text
        or " #" in text
        or "\n" in text
        or "\r" in text
    )
    if needs_quotes:
        return json.dumps(text, ensure_ascii=False)
    return text


def _to_yaml_lines(value: Any, indent: int = 0) -> list[str]:
    """Рекурсивно преобразует произвольную структуру Python (dict/list/scalar) в строки YAML."""
    prefix = " " * indent
    lines: list[str] = []

    if isinstance(value, dict):
        if not value:
            return [f"{prefix}{{}}"]
        for key, val in value.items():
            if isinstance(val, dict):
                if not val:
                    lines.append(f"{prefix}{key}: {{}}")
                else:
                    lines.append(f"{prefix}{key}:")
                    lines.extend(_to_yaml_lines(val, indent + 2))
            elif isinstance(val, list):
                if not val:
                    lines.append(f"{prefix}{key}: []")
                else:
                    lines.append(f"{prefix}{key}:")
                    lines.extend(_to_yaml_lines(val, indent + 2))
            else:
                lines.append(f"{prefix}{key}: {_format_yaml_scalar(val)}")

    elif isinstance(value, list):
        if not value:
            return [f"{prefix}[]"]
        for item in value:
            if isinstance(item, dict) and item:
                dict_lines = _to_yaml_lines(item, indent + 2)
                lines.append(f"{prefix}- {dict_lines[0].lstrip()}")
                lines.extend(dict_lines[1:])
            elif isinstance(item, (dict, list)):
                if not item:
                    empty_repr = "{}" if isinstance(item, dict) else "[]"
                    lines.append(f"{prefix}- {empty_repr}")
                else:
                    lines.append(f"{prefix}-")
                    lines.extend(_to_yaml_lines(item, indent + 2))
            else:
                lines.append(f"{prefix}- {_format_yaml_scalar(item)}")

    else:
        lines.append(f"{prefix}{_format_yaml_scalar(value)}")

    return lines


def export_to_yaml(records: list[dict[str, Any]], file_path: str):
    """Сохраняет список структурированных записей в файл YAML."""
    yaml_text = "\n".join(_to_yaml_lines(records)) + "\n"
    with open(file_path, "w", encoding="utf-8") as file:
        file.write(yaml_text)


# ==================== ОБЩИЕ ФУНКЦИИ ЭКСПОРТА ====================


def export_records_to_all_formats(
    records: list[dict[str, Any]],
    out_dir: str = DEFAULT_OUT_DIR,
    root_tag: str = "records",
    item_tag: str = "record",
) -> dict[str, str]:
    """
    Автоматически создаёт папку out (если её нет) и сохраняет переданные данные
    в четыре файла: data.json, data.csv, data.xml, data.yaml.
    Возвращает словарь {формат: путь_к_файлу}.
    """
    os.makedirs(out_dir, exist_ok=True)

    paths = {
        "json": os.path.join(out_dir, "data.json"),
        "csv": os.path.join(out_dir, "data.csv"),
        "xml": os.path.join(out_dir, "data.xml"),
        "yaml": os.path.join(out_dir, "data.yaml"),
    }

    export_to_json(records, paths["json"])
    export_to_csv(records, paths["csv"])
    export_to_xml(records, paths["xml"], root_tag=root_tag, item_tag=item_tag)
    export_to_yaml(records, paths["yaml"])

    return paths


def export_medical_cards(out_dir: str = DEFAULT_OUT_DIR) -> tuple[int, dict[str, str]]:
    """
    Извлекает все медицинские карты со связанными таблицами (patients и visits)
    и экспортирует их в JSON, CSV, XML и YAML в папку out/.
    """
    records = medical_card_repository.get_all_with_relations()
    paths = export_records_to_all_formats(
        records,
        out_dir=out_dir,
        root_tag="medical_cards",
        item_tag="medical_card",
    )
    return len(records), paths


def export_any_table(table_name: str, out_dir: str = DEFAULT_OUT_DIR) -> tuple[int, dict[str, str]]:
    """Экспортирует любую произвольную таблицу базы данных во все 4 формата."""
    records = fetch_table_as_dicts(table_name)
    item_tag = _singular_tag(table_name)
    paths = export_records_to_all_formats(
        records,
        out_dir=out_dir,
        root_tag=table_name,
        item_tag=item_tag,
    )
    return len(records), paths
