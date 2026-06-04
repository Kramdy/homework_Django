from django.urls import path

from . import views


urlpatterns = [
    path("", views.index, name="home"),
    path("tasks/", views.TaskListView.as_view(), name="tasks-list"),
    path("tasks/add/", views.TaskCreateView.as_view(), name="tasks-add"),
    path("tasks/delete/<int:task_id>/", views.TaskDeleteView.as_view(), name="tasks-delete"),
    path("data/item/<int:item_id>/", views.cached_item_view, name="cached-item"),
    path("restricted-area/", views.restricted_area, name="restricted-area"),
    path("normalize-user/", views.normalize_user_data, name="normalize-user"),
    path("check-user-agent/", views.user_agent_router, name="check-user-agent"),
    path("mobile-page/", views.mobile_page, name="mobile-page"),
    path("update-data/", views.update_data, name="update-data"),
    path("data/<str:key>/", views.data_by_key, name="data-by-key"),
]
