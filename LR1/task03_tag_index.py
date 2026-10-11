"""Задача 3. Полное условие находится в README.md."""


def build_tag_index(documents):
    index = {}
    for document in documents:
        for tag in document["tags"]:
            if tag not in index:
                index[tag] = []
            index[tag].append(document)
    return index


def attach_tag(document, tag, index):
    document["tags"].append(tag)
    if tag not in index:
        index[tag] = []
    index[tag].append(document)
    return index
