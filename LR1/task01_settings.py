"""Задача 1. Полное условие находится в README.md."""


import copy


def add_change(key, value, changes=None):
    if changes is None:
        changes = []
    changes.append((key, value))
    return changes


def apply_changes(settings, changes):
    for key, value in changes:
        settings[key] = value
    return settings


def build_settings(base, changes):
    result = copy.deepcopy(base)
    apply_changes(result, changes)
    return result
