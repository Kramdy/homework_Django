from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import redirect
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import csrf_exempt

from .models import Task, data_dict, item_data, tasks
from .serializers import TaskSerializer
from .utils import custom_cache, get_next_task_id, parse_iso_date, parse_json_body


def index(request):
    return HttpResponse("<h1>Django Homework 7</h1><p>Open /tasks/ to work with tasks.</p>")


class TaskListView(View):
    def get(self, request):
        return JsonResponse(tasks, encoder=TaskSerializer, safe=False)


@method_decorator(csrf_exempt, name="dispatch")
class TaskCreateView(View):
    def get(self, request):
        return HttpResponse(
            """
            <html lang="en">
                <head>
                    <meta charset="utf-8">
                    <title>Add Task</title>
                </head>
                <body>
                    <h1>Add new task</h1>
                    <form method="post" action="/tasks/add/">
                        <p>
                            <label>Title:<br><input type="text" name="title" style="width: 420px;" required></label>
                        </p>
                        <p>
                            <label>Text:<br><textarea name="text" rows="4" cols="40" style="width: 420px;" required></textarea></label>
                        </p>
                        <p>
                            <label>Start date:<br><input type="text" name="start_date" placeholder="DD-MM-YYYY" pattern="\\d{2}-\\d{2}-\\d{4}" title="Use DD-MM-YYYY format" required></label>
                        </p>
                        <p>
                            <label>End date:<br><input type="text" name="end_date" placeholder="DD-MM-YYYY" pattern="\\d{2}-\\d{2}-\\d{4}" title="Use DD-MM-YYYY format" required></label>
                        </p>
                        <button type="submit">Create task</button>
                    </form>
                </body>
            </html>
            """
        )

    def post(self, request):
        if request.content_type and "application/json" in request.content_type:
            payload, error = parse_json_body(request)
            if error:
                response = JsonResponse({"message": error})
                response.status_code = 400
                return response
        else:
            payload = {
                "title": request.POST.get("title"),
                "text": request.POST.get("text"),
                "start_date": request.POST.get("start_date"),
                "end_date": request.POST.get("end_date"),
            }

        required_fields = ("title", "text", "start_date", "end_date")
        missing_fields = [field for field in required_fields if field not in payload]
        if missing_fields:
            response = JsonResponse({"message": f"Missing fields: {', '.join(missing_fields)}"})
            response.status_code = 400
            return response

        if not isinstance(payload["title"], str) or not payload["title"].strip():
            response = JsonResponse({"message": "title must be a non-empty string."})
            response.status_code = 400
            return response

        if not isinstance(payload["text"], str) or not payload["text"].strip():
            response = JsonResponse({"message": "text must be a non-empty string."})
            response.status_code = 400
            return response

        start_date, start_error = parse_iso_date(payload["start_date"], "start_date")
        if start_error:
            response = JsonResponse({"message": start_error})
            response.status_code = 400
            return response

        end_date, end_error = parse_iso_date(payload["end_date"], "end_date")
        if end_error:
            response = JsonResponse({"message": end_error})
            response.status_code = 400
            return response

        if start_date > end_date:
            response = JsonResponse({"message": "start_date cannot be later than end_date."})
            response.status_code = 400
            return response

        new_task = Task(
            task_id=get_next_task_id(tasks),
            title=payload["title"].strip(),
            text=payload["text"].strip(),
            start_date=start_date,
            end_date=end_date,
        )
        tasks.append(new_task)

        if not request.content_type or "application/x-www-form-urlencoded" in request.content_type or "multipart/form-data" in request.content_type:
            return HttpResponse(
                f"""
                <html lang="en">
                    <head>
                        <meta charset="utf-8">
                        <title>Task created</title>
                    </head>
                    <body>
                        <h1>Task created</h1>
                        <p>ID: {new_task.id}</p>
                        <p>Title: {new_task.title}</p>
                        <p><a href="/tasks/">Open tasks list</a></p>
                        <p><a href="/tasks/add/">Add one more task</a></p>
                    </body>
                </html>
                """
            )

        response = JsonResponse(new_task, encoder=TaskSerializer, safe=False)
        response.status_code = 201
        return response


@method_decorator(csrf_exempt, name="dispatch")
class TaskDeleteView(View):
    def post(self, request, task_id: int):
        return self._delete_task(task_id)

    def delete(self, request, task_id: int):
        return self._delete_task(task_id)

    @staticmethod
    def _delete_task(task_id: int):
        task = next((item for item in tasks if item.id == task_id), None)
        if task is None:
            response = JsonResponse({"message": "Task not found."})
            response.status_code = 404
            return response

        tasks.remove(task)
        return JsonResponse({"message": f"Task {task_id} deleted."})


def cached_item_view(request, item_id: int):
    cache_key = request.path
    cached_response = custom_cache.get(cache_key)
    if cached_response is not None:
        return JsonResponse({"source": "cache", "data": cached_response})

    item = item_data.get(item_id)
    if item is None:
        response = JsonResponse({"message": "Item not found."})
        response.status_code = 404
        return response

    result = {
        "item": item,
        "details": f"Generated response for item {item_id}.",
    }
    custom_cache.set(cache_key, result, ttl_seconds=120)
    return JsonResponse({"source": "handler", "data": result})


def restricted_area(request):
    return JsonResponse({"message": "You have access to the restricted area."})


@csrf_exempt
def normalize_user_data(request):
    if request.method != "POST":
        response = JsonResponse({"message": "Use POST for this endpoint."})
        response.status_code = 405
        return response

    payload, error = parse_json_body(request)
    if error:
        response = JsonResponse({"message": error})
        response.status_code = 400
        return response

    if not isinstance(payload, dict):
        response = JsonResponse({"message": "JSON body must be an object."})
        response.status_code = 400
        return response

    if "name" not in payload or "age" not in payload:
        response = JsonResponse({"message": "Fields name and age are required."})
        response.status_code = 400
        return response

    if not isinstance(payload["name"], str) or not payload["name"].strip():
        response = JsonResponse({"message": "name must be a non-empty string."})
        response.status_code = 400
        return response

    try:
        age = int(payload["age"])
    except (TypeError, ValueError):
        response = JsonResponse({"message": "age must be an integer or integer string."})
        response.status_code = 400
        return response

    normalized_data = {
        "name": payload["name"].strip().title(),
        "age": age,
    }
    return JsonResponse(normalized_data)


def user_agent_router(request):
    user_agent = request.META.get("HTTP_USER_AGENT", "").lower()
    mobile_keywords = ("android", "iphone", "ipad", "mobile")

    if any(keyword in user_agent for keyword in mobile_keywords):
        return redirect("/mobile-page/")
    return HttpResponse("Everything works. Welcome to the homework website!")


def mobile_page(request):
    return HttpResponse("Mobile version of the page.")


def data_by_key(request, key: str):
    if key not in data_dict:
        raise Http404("Key not found.")
    return JsonResponse({"key": key, "value": data_dict[key]})


@csrf_exempt
def update_data(request):
    if request.method != "POST":
        response = JsonResponse({"message": "Use POST for this endpoint."})
        response.status_code = 405
        return response

    payload, error = parse_json_body(request)
    if error:
        response = JsonResponse({"message": error})
        response.status_code = 400
        return response

    if not isinstance(payload, dict):
        response = JsonResponse({"message": "JSON body must be an object."})
        response.status_code = 400
        return response

    data_dict.update(payload)
    return JsonResponse({"message": "Dictionary updated.", "data": data_dict})
