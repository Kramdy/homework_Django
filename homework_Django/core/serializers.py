from django.core.serializers.json import DjangoJSONEncoder

from .models import Task


class TaskSerializer(DjangoJSONEncoder):
    def default(self, obj):
        if isinstance(obj, Task):
            return {
                "id": obj.id,
                "title": obj.title,
                "text": obj.text,
                "start_date": obj.start_date.isoformat(),
                "end_date": obj.end_date.isoformat(),
            }
        return super().default(obj)
