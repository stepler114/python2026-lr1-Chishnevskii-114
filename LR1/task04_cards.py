"""Задача 4. Полное условие находится в README.md."""


def make_card(code, labels=None):
    if labels is None:
        labels = []
    return (code, labels)


def add_label(card, label):
    card[1].append(label)
    return card


def change_code(card, new_code):
    return (new_code, card[1])


def clone_card(card):
    return (card[0], list(card[1]))
