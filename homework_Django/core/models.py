from datetime import date


class Task:
    def __init__(self, task_id: int, title: str, text: str, start_date: date, end_date: date):
        self.id = task_id
        self.title = title
        self.text = text
        self.start_date = start_date
        self.end_date = end_date


tasks = [
    Task(1, "Learn Django views", "Read lesson 7 and repeat examples.", date(2026, 6, 1), date(2026, 6, 5)),
    Task(2, "Build task manager", "Create routes for list, add and delete operations.", date(2026, 6, 4), date(2026, 6, 7)),
]


data_dict = {
    "language": "Python",
    "framework": "Django",
    "group": "PV412_411",
}


item_data = {
    42: {"id": 42, "name": "Meaningful item", "description": "Used to demonstrate custom caching."},
    7: {"id": 7, "name": "Lesson item", "description": "Example object returned without database usage."},
}
