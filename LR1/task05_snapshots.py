"""Задача 5. Полное условие находится в README.md."""

def _deep_copy(obj):
    if isinstance(obj, dict):
        return {k: _deep_copy(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple, set)):
        return type(obj)(_deep_copy(v) for v in obj)
    return obj


def save_shallow(history, state):
    history.append(dict(state))
    return history


def save_deep(history, state):
    history.append(_deep_copy(state))
    return history


def restore(history, index):
    return _deep_copy(history[index])

