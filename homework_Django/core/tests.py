import json
from datetime import date

from django.test import TestCase

from .models import Task, data_dict, tasks
from .utils import custom_cache, rate_limit_storage


class HomeworkViewsTests(TestCase):
    def setUp(self):
        tasks.clear()
        tasks.extend(
            [
                Task(1, "Learn Django views", "Read lesson 7 and repeat examples.", date(2026, 6, 1), date(2026, 6, 5)),
                Task(2, "Build task manager", "Create routes for list, add and delete operations.", date(2026, 6, 4), date(2026, 6, 7)),
            ]
        )

        data_dict.clear()
        data_dict.update(
            {
                "language": "Python",
                "framework": "Django",
                "group": "PV412_411",
            }
        )

        custom_cache.storage.clear()
        rate_limit_storage.clear()

    def test_tasks_list_returns_existing_tasks(self):
        response = self.client.get("/tasks/")

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(len(payload), 2)
        self.assertEqual(payload[0]["title"], "Learn Django views")

    def test_add_task_creates_new_task(self):
        response = self.client.post(
            "/tasks/add/",
            data=json.dumps(
                {
                    "title": "Write tests",
                    "text": "Cover homework endpoints with Django tests.",
                    "start_date": "2026-06-04",
                    "end_date": "2026-06-06",
                }
            ),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(len(tasks), 3)
        self.assertEqual(response.json()["title"], "Write tests")

    def test_add_task_get_returns_html_form(self):
        response = self.client.get("/tasks/add/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "<form", html=False)
        self.assertContains(response, "Add new task")
        self.assertContains(response, 'placeholder="DD-MM-YYYY"', html=False)
        self.assertContains(response, 'style="width: 420px;"', html=False)

    def test_add_task_accepts_day_first_date_format(self):
        response = self.client.post(
            "/tasks/add/",
            data={
                "title": "Browser task",
                "text": "Check form date order.",
                "start_date": "04-06-2026",
                "end_date": "10-06-2026",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Task created")

    def test_delete_task_removes_item(self):
        response = self.client.post("/tasks/delete/1/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0].id, 2)

    def test_custom_cache_returns_cached_response_on_second_request(self):
        first_response = self.client.get("/data/item/42/")
        second_response = self.client.get("/data/item/42/")

        self.assertEqual(first_response.status_code, 200)
        self.assertEqual(first_response.json()["source"], "handler")
        self.assertEqual(second_response.json()["source"], "cache")

    def test_rate_limit_blocks_sixth_request(self):
        for _ in range(5):
            response = self.client.get("/restricted-area/", REMOTE_ADDR="127.0.0.1")
            self.assertEqual(response.status_code, 200)

        blocked_response = self.client.get("/restricted-area/", REMOTE_ADDR="127.0.0.1")
        self.assertEqual(blocked_response.status_code, 429)

    def test_normalize_user_data_formats_payload(self):
        response = self.client.post(
            "/normalize-user/",
            data=json.dumps({"name": "john", "age": "25"}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"name": "John", "age": 25})

    def test_mobile_user_agent_redirects_to_mobile_page(self):
        response = self.client.get(
            "/check-user-agent/",
            HTTP_USER_AGENT="Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) Mobile",
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/mobile-page/")

    def test_desktop_user_agent_returns_welcome_message(self):
        response = self.client.get(
            "/check-user-agent/",
            HTTP_USER_AGENT="Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/126.0",
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Everything works. Welcome to the homework website!")

    def test_data_routes_read_and_update_memory_dictionary(self):
        get_response = self.client.get("/data/language/")
        update_response = self.client.post(
            "/update-data/",
            data=json.dumps({"teacher": "Tetiana"}),
            content_type="application/json",
        )
        second_get_response = self.client.get("/data/teacher/")

        self.assertEqual(get_response.status_code, 200)
        self.assertEqual(get_response.json()["value"], "Python")
        self.assertEqual(update_response.status_code, 200)
        self.assertEqual(second_get_response.status_code, 200)
        self.assertEqual(second_get_response.json()["value"], "Tetiana")
