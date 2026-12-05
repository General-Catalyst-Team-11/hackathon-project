"""Ingredient x stage grid: every rule becomes a question about one row."""
from .normalize import ingredient


def grid(rec):
    g = {}
    for stage in rec["_stages"]:
        for item in rec["medication_lists"][stage]:
            item = dict(item, ingredient=ingredient(item["drug"]))
            g.setdefault(item["ingredient"], {}).setdefault(stage, []).append(item)
    return g


def active(items):
    return [i for i in items or [] if i.get("status") == "active"]
