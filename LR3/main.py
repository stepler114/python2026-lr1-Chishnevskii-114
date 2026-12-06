from helpdesk import HelpDesk, iter_batches


MENU = """
Меню:
1. Добавить заявку.
2. Начать работу над заявкой.
3. Закрыть заявку.
4. Найти и показать заявки.
5. Показать журнал.
6. Показать статистику.
0. Завершить программу.
"""


def format_ticket(item):
    return (
        f"  #{item['id']} | {item['title']} | {item['status']}"
        f" | {item['category']} | приоритет {item['priority']}"
    )


def format_record(record):
    return (
        f"  {record['number']}. {record['action']}"
        f" — заявка #{record['ticket_id']}, статус: {record['status']}"
    )


def show_batches(source, format_item):
    # вывод пачками по 2, после каждой полной пачки спрашиваем продолжение.
    # после последней неполной пачки спрашивать нечего — цикл сам закончится
    printed_any = False
    for batch in iter_batches(source, 2):
        printed_any = True
        for item in batch:
            print(format_item(item))
        if len(batch) == 2:
            if input("Enter — показать ещё, 0 — вернуться в меню: ").strip() == "0":
                break
    if not printed_any:
        print("Ничего не найдено.")


def add_ticket_menu(desk):
    title = input("Название заявки: ")
    category = input("Категория: ")
    raw_priority = input("Приоритет 1–3 (Enter — 1): ").strip()
    priority = int(raw_priority) if raw_priority else 1
    item = desk.add_ticket(title, category=category, priority=priority)
    print(f"Добавлена заявка #{item['id']}: {item['title']} [{item['category']}]")


def start_ticket_menu(desk):
    ticket_id = int(input("ID заявки: ").strip())
    item = desk.start_ticket(ticket_id)
    print(f"Заявка #{item['id']} теперь в работе.")


def close_ticket_menu(desk):
    ticket_id = int(input("ID заявки: ").strip())
    item = desk.close_ticket(ticket_id)
    print(f"Заявка #{item['id']} закрыта.")


def find_menu(desk):
    raw = input("Статус (new / in_progress / closed, Enter — все): ").strip()
    status = raw if raw else None
    print("Результаты поиска:")
    show_batches(desk.iter_tickets(status=status), format_ticket)


def history_menu(desk):
    print("Журнал действий:")
    show_batches(desk.iter_history(), format_record)


def summary_menu(desk):
    data = desk.summary()
    print(f"Всего заявок: {data['total']}")
    statuses = data["by_status"]
    print(
        "По статусам: "
        f"new = {statuses['new']}, "
        f"in_progress = {statuses['in_progress']}, "
        f"closed = {statuses['closed']}"
    )
    if data["by_category"]:
        parts = ", ".join(
            f"{name} — {count}" for name, count in data["by_category"].items()
        )
        print(f"По категориям: {parts}")
    else:
        print("По категориям: пока пусто")


def demo():
    # сквозной сценарий самопроверки из README
    print("--- Демонстрация ---")
    desk = HelpDesk()
    desk.add_ticket(" Не   работает Wi-Fi ", category=" Network ", priority=3)
    desk.add_ticket("Настроить почту", category="Mail", priority=2)
    desk.add_ticket("Открыть доступ", category="Accounts", priority=1)

    desk.start_ticket(1)
    desk.close_ticket(1)

    print(
        "Новые с приоритетом >= 2:",
        [item["id"] for item in desk.iter_tickets(status="new", min_priority=2)],
    )
    print("Поиск 'ПОЧТУ':", [item["id"] for item in desk.iter_tickets(query="ПОЧТУ")])
    print("Статистика:", desk.summary())
    print("Пакеты:", list(iter_batches([10, 20, 30, 40, 50], 2)))
    print("Пакеты из пустого источника:", list(iter_batches([], 2)))

    print("Журнал:")
    for record in desk.iter_history():
        print(" ", record)

    try:
        desk.close_ticket(2)
    except ValueError as error:
        print(f"Ожидаемая ошибка: {error}")
    print("Записей в журнале после ошибки:", len(list(desk.iter_history())))


def main():
    desk = HelpDesk()

    if input("Запустить демонстрацию? (Enter — пропустить): ").strip():
        demo()

    while True:
        print(MENU)
        choice = input("Выберите действие: ").strip()
        if choice == "0":
            print("Работа завершена.")
            break
        try:
            if choice == "1":
                add_ticket_menu(desk)
            elif choice == "2":
                start_ticket_menu(desk)
            elif choice == "3":
                close_ticket_menu(desk)
            elif choice == "4":
                find_menu(desk)
            elif choice == "5":
                history_menu(desk)
            elif choice == "6":
                summary_menu(desk)
            else:
                print("Нет такой команды, попробуйте снова.")
        except ValueError as error:
            print(f"Ошибка: {error}")
        except KeyError:
            print("Ошибка: заявка с таким ID не найдена.")


if __name__ == "__main__":
    main()
