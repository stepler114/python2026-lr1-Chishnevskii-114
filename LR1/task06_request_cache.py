"""Задача 6. Полное условие находится в README.md."""


def make_request_key(request):
    path = request["path"]
    fields = tuple(request["fields"])
    tags = frozenset(request["tags"])
    options = tuple(sorted(request["options"].items()))
    return (path, fields, tags, options)


def group_requests(requests):
    groups = {}
    for request in requests:
        key = make_request_key(request)
        if key not in groups:
            groups[key] = []
        groups[key].append(request)
    return groups
