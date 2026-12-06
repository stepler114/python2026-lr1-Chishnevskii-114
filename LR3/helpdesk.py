import functools


def audit_action(action):
    # фабрика: запоминает название действия и возвращает готовый декоратор
    def decorator(method):
        @functools.wraps(method)  # сохраняет имя и докстринг исходного метода
        def wrapper(self, *args, **kwargs):
            # сначала сам метод. если он бросит исключение — до журнала
            # выполнение не дойдёт, и запись не появится
            result = method(self, *args, **kwargs)

            # отдельный словарь, а не весь result — иначе журнал
            # менялся бы вместе с заявкой
            record = {
                "number": len(self._history) + 1,
                "action": action,
                "ticket_id": result["id"],
                "status": result["status"],
            }
            self._history.append(record)
            return result

        return wrapper

    return decorator


class Ticket:
    def __init__(self, ticket_id, title, *, category, priority=1):
        # типы по условию правильные, проверяем только значения
        if ticket_id <= 0:
            raise ValueError("ID заявки должен быть положительным числом")

        clean_title = " ".join(title.split())
        if not clean_title:
            raise ValueError("Название заявки не может быть пустым")

        clean_category = category.strip().lower()
        if not clean_category:
            raise ValueError("Категория не может быть пустой")

        if not 1 <= priority <= 3:
            raise ValueError("Приоритет должен быть от 1 до 3")

        self.ticket_id = ticket_id
        self.title = clean_title
        self.category = clean_category
        self.priority = priority
        self.status = "new"  # при создании всегда new

    def start(self):
        # из new можно только начать работу, остальные переходы запрещены
        if self.status != "new":
            raise ValueError("Начать работу можно только у новой заявки")
        self.status = "in_progress"

    def close(self):
        # закрыть можно только то, что в работе
        if self.status != "in_progress":
            raise ValueError("Закрыть можно только заявку в работе")
        self.status = "closed"

    def to_dict(self):
        # новый словарь при каждом вызове: правка словаря снаружи
        # не должна менять объект. в словаре ключ id,
        # хотя атрибут называется ticket_id
        return {
            "id": self.ticket_id,
            "title": self.title,
            "category": self.category,
            "priority": self.priority,
            "status": self.status,
        }


class HelpDesk:
    def __init__(self):
        # всё создаётся здесь, а не как атрибуты класса —
        # иначе два desk делили бы один журнал и нумерацию
        self._tickets = {}  # id -> Ticket, порядок вставки = порядок создания
        self._next_id = 1
        self._history = []

    @audit_action("create")
    def add_ticket(self, title, *, category, priority=1):
        ticket = Ticket(self._next_id, title, category=category, priority=priority)
        # Ticket может бросить ValueError прямо в конструкторе —
        # тогда сюда не доходим и ID не тратится
        self._tickets[ticket.ticket_id] = ticket
        self._next_id += 1
        return ticket.to_dict()

    def get_ticket(self, ticket_id):
        return self._find(ticket_id).to_dict()

    @audit_action("start")
    def start_ticket(self, ticket_id):
        ticket = self._find(ticket_id)
        ticket.start()
        return ticket.to_dict()

    @audit_action("close")
    def close_ticket(self, ticket_id):
        ticket = self._find(ticket_id)
        ticket.close()
        return ticket.to_dict()

    def _find(self, ticket_id):
        # KeyError вылетит сам, если ID нет — перепаковывать не нужно
        return self._tickets[ticket_id]

    def iter_tickets(self, *, status=None, category=None, min_priority=1, query=""):
        query_lower = query.strip().lower()
        category_clean = category.strip().lower() if category is not None else None

        for ticket in self._tickets.values():
            if status is not None and ticket.status != status:
                continue
            if category_clean is not None and ticket.category != category_clean:
                continue
            if ticket.priority < min_priority:
                continue
            # пустой запрос подходит всем
            if query_lower and query_lower not in ticket.title.lower():
                continue
            # копия создаётся только в момент выдачи заявки
            yield ticket.to_dict()

    def iter_history(self):
        for record in self._history:
            yield dict(record)  # копия: снаружи журнал не испортить

    def summary(self):
        by_status = {"new": 0, "in_progress": 0, "closed": 0}
        by_category = {}

        for ticket in self._tickets.values():
            by_status[ticket.status] += 1
            if ticket.category not in by_category:
                by_category[ticket.category] = 0
            by_category[ticket.category] += 1

        return {
            "total": len(self._tickets),
            "by_status": by_status,
            "by_category": by_category,
        }


def iter_batches(iterable, size):
    batch = []
    for item in iterable:
        batch.append(item)
        if len(batch) == size:
            yield tuple(batch)
            batch = []
    # хвост, не дотягивающий до полного пакета
    if batch:
        yield tuple(batch)
