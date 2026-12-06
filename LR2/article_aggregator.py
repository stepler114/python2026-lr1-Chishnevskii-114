def create_article(article_id, /, title, text, *, source, tags=None, **metadata):
    if tags is None:
        tags = []

    clean_title = " ".join(title.split())
    clean_text = text.strip()

    clean_tags = []
    seen = set()
    for tag in tags:
        clean_tag = tag.strip().lower()
        if clean_tag and clean_tag not in seen:
            seen.add(clean_tag)
            clean_tags.append(clean_tag)

    return {
        "id": article_id,
        "title": clean_title,
        "text": clean_text,
        "source": source,
        "tags": clean_tags,
        "metadata": dict(metadata),
    }


def make_pipeline(*functions):
    def pipeline(value):
        result = value
        for function in functions:
            result = function(result)
        return result

    return pipeline


def make_service_monitor(max_failures, /):
    successes = 0
    failures = 0
    consecutive_failures = 0

    def can_call():
        return consecutive_failures < max_failures

    def status():
        return {
            "successes": successes,
            "failures": failures,
            "consecutive_failures": consecutive_failures,
            "available": can_call(),
        }

    def record(success):
        nonlocal successes, failures, consecutive_failures

        if success:
            successes += 1
            consecutive_failures = 0
        else:
            failures += 1
            consecutive_failures += 1

        return can_call()

    def reset():
        nonlocal successes, failures, consecutive_failures
        successes = 0
        failures = 0
        consecutive_failures = 0
        return status()

    return {
        "record": record,
        "can_call": can_call,
        "status": status,
        "reset": reset,
    }


def build_application(sources, /, *, max_failures=3):
    sources = dict(sources)
    monitors = {name: make_service_monitor(max_failures) for name in sources}
    catalog = {}

    def make_normalizer(source_name):
        def normalize(raw):
            meta = {
                key: value
                for key, value in raw.items()
                if key not in ("id", "title", "text", "tags")
            }
            return create_article(
                raw["id"],
                raw["title"],
                raw["text"],
                source=source_name,
                tags=raw.get("tags"),
                **meta,
            )

        return make_pipeline(normalize)

    normalizers = {name: make_normalizer(name) for name in sources}

    def copy_article(article):
        return {
            "id": article["id"],
            "title": article["title"],
            "text": article["text"],
            "source": article["source"],
            "tags": list(article["tags"]),
            "metadata": dict(article["metadata"]),
        }

    def fetch(source_name):
        monitor = monitors[source_name]

        if not monitor["can_call"]():
            return {
                "status": "blocked",
                "source": source_name,
                "received": 0,
                "added": 0,
                "updated": 0,
            }

        data = sources[source_name]()

        if data is None:
            monitor["record"](False)
            return {
                "status": "unavailable",
                "source": source_name,
                "received": 0,
                "added": 0,
                "updated": 0,
            }

        monitor["record"](True)

        received = len(data)
        added = 0
        updated = 0
        normalize = normalizers[source_name]

        for raw in data:
            article = normalize(raw)
            if article["id"] in catalog:
                updated += 1
            else:
                added += 1
            catalog[article["id"]] = article

        return {
            "status": "ok",
            "source": source_name,
            "received": received,
            "added": added,
            "updated": updated,
        }

    def list_articles():
        return [copy_article(article) for article in catalog.values()]

    def search(query, source=None, tag=None):
        results = []
        query_lower = query.lower()

        for article in catalog.values():
            if source is not None and article["source"] != source:
                continue

            if tag is not None:
                normalized_tag = tag.strip().lower()
                if normalized_tag not in article["tags"]:
                    continue

            if query_lower:
                in_title = query_lower in article["title"].lower()
                in_text = query_lower in article["text"].lower()
                if not in_title and not in_text:
                    continue

            results.append(copy_article(article))

        return results

    def stats():
        by_source = {name: 0 for name in sources}

        for article in catalog.values():
            by_source[article["source"]] += 1

        return {
            "total_articles": len(catalog),
            "by_source": by_source,
            "available_sources": tuple(
                name for name in sources if monitors[name]["can_call"]()
            ),
        }

    def source_status(source_name):
        return monitors[source_name]["status"]()

    def reset_source(source_name):
        return monitors[source_name]["reset"]()

    def available_commands():
        return (
            "fetch",
            "list",
            "search",
            "stats",
            "status",
            "reset",
            "commands",
        )

    commands = {
        "fetch": fetch,
        "list": list_articles,
        "search": search,
        "stats": stats,
        "status": source_status,
        "reset": reset_source,
        "commands": available_commands,
    }

    def run(command, /, *args, **kwargs):
        return commands[command](*args, **kwargs)

    return run
