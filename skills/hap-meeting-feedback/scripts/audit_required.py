#!/usr/bin/env python3
"""Report missing required HAP values without blocking writes or changing records."""

import argparse
import json
from pathlib import Path
import sys


CONTAINER_FIELDS = {
    "SingleSelect", "MultipleSelect", "Dropdown", "Collaborator", "Department",
    "OrgRole", "Relation", "SubTable", "Attachment",
}


def has_value(value):
    if value is None:
        return False
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, dict):
        return any(has_value(item) for item in value.values())
    if isinstance(value, list):
        return any(has_value(item) for item in value)
    return True


def read_field_value(value, field_type):
    if isinstance(value, str) and field_type in CONTAINER_FIELDS:
        raw = value.strip()
        if raw == "null" or raw.startswith(("[", "{")):
            try:
                return json.loads(raw)
            except json.JSONDecodeError:
                pass
    return value


def audit(data):
    fields, rows = data["fields"], data["rows"]
    if not isinstance(fields, list) or not fields or not isinstance(rows, list):
        raise ValueError("fields must be a non-empty list and rows must be a list")
    by_id = {field["id"]: field for field in fields}
    if len(by_id) != len(fields) or any(not field_id for field_id in by_id):
        raise ValueError("worksheet field IDs must be unique and non-empty")

    row_keys = [row.get("rowId") or row.get("draftId") for row in rows]
    if not all(isinstance(key, str) and key.strip() for key in row_keys):
        raise ValueError("each row must have a rowId or draftId")
    if len(set(row_keys)) != len(rows):
        raise ValueError("row identifiers must be unique")

    conditional = data.get("conditional_required", {})
    for row_key, field_ids in conditional.items():
        if row_key not in row_keys:
            raise ValueError(f"unknown conditional row: {row_key}")
        for field_id in field_ids:
            if field_id not in by_id:
                raise ValueError(f"unknown conditional field: {field_id}")

    title_field = next((field["id"] for field in fields if field.get("isTitle")), "")
    label_field = data.get("label_field", "")
    missing = []
    for key, row in zip(row_keys, rows):
        required_for_row = set(conditional.get(key, []))
        gaps = []
        for field_id, field in by_id.items():
            if field_id not in required_for_row and field.get("required") is not True:
                continue
            field_type = field.get("type", "")
            if has_value(read_field_value(row.get(field_id), field_type)):
                continue
            config = field.get("config") or {}
            choices = [option.get("value", option.get("Value"))
                       for option in field.get("options") or []]
            gaps.append({
                "id": field_id,
                "name": field["name"],
                "type": field_type,
                "choices": [value for value in choices if isinstance(value, str) and value.strip()],
                "multiple": field_type == "MultipleSelect" or config.get("isMultiple") is True,
                "user_fillable": not (field.get("isReadOnly") or field.get("isHidden")
                                      or field_type == "AutoNumber"),
            })
        if gaps:
            missing.append({"row": key, "label": row.get(label_field) or key,
                            "title": row.get(title_field, ""), "fields": gaps})
    return {"checked": len(rows), "missing": missing}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", type=Path, help="JSON file, defaults to stdin")
    args = parser.parse_args()
    try:
        if args.input is None:
            data = json.load(sys.stdin)
        else:
            with args.input.open(encoding="utf-8") as handle:
                data = json.load(handle)
        print(json.dumps(audit(data), ensure_ascii=False, indent=2))
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as error:
        parser.exit(2, f"输入无效：{error}\n")


if __name__ == "__main__":
    main()
