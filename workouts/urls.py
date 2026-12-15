from django.urls import path
from . import views
from rest_framework.authtoken.views import obtain_auth_token

app_name = "workouts"
urlpatterns = [
    path("", views.WorkoutListView.as_view(), name="workout_list"),
    path("<int:pk>/", views.WorkoutDetailView.as_view(), name="workout_detail"),
    path("new/", views.WorkoutCreateView.as_view(), name="workout_create"),
    path(
        "<int:pk>/exercise/new/",
        views.ExerciseCreateView.as_view(),
        name="exercise_create",
    ),
    path(
        "exercises/<int:pk>/set/new/", views.SetCreateView.as_view(), name="set_create"
    ),
    path(
        "exercises/<int:pk>/edit/",
        views.ExerciseUpdateView.as_view(),
        name="exercise_update",
    ),
    path(
        "exercises/<int:pk>/delete/",
        views.ExerciseDeleteView.as_view(),
        name="exercise_delete",
    ),
    path("<int:pk>/delete/", views.WorkoutDeleteView.as_view(), name="workout_delete"),
    path("<int:pk>/edit/", views.WorkoutUpdateView.as_view(), name="workout_update"),
    path("sets/<int:pk>/delete/", views.SetDeleteView.as_view(), name="set_delete"),
    path("sets/<int:pk>/edit/", views.SetUpdateView.as_view(), name="set_update"),
    path("api/", views.WorkoutListAPIView.as_view(), name="workout_list_api"),
    path(
        "api/<int:pk>/", views.WorkoutDetailAPIView.as_view(), name="workout_detail_api"
    ),
    path(
        "api/<int:pk>/exercises/",
        views.ExerciseListAPIView.as_view(),
        name="exercise_list_api",
    ),
    path(
        "api/exercises/<int:pk>/",
        views.ExerciseDetailAPIView.as_view(),
        name="exercise_detail_api",
    ),
    path(
        "api/exercises/<int:pk>/sets/",
        views.SetListAPIView.as_view(),
        name="set_list_api",
    ),
    path("api/sets/<int:pk>/", views.SetDetailAPIView.as_view(), name="set_detail_api"),
    path("api/token/", obtain_auth_token, name="token"),
    path("<int:pk>/notes/new/", views.NotesCreateView.as_view(), name="notes_create"),
    path(
        "notes/<int:pk>/delete/", views.NotesDeleteView.as_view(), name="notes_delete"
    ),
    path("notes/<int:pk>/edit/", views.NotesUpdateView.as_view(), name="notes_update"),
    path(
        "api/<int:pk>/notes/", views.NotesListAPIView.as_view(), name="notes_api_list"
    ),
    path(
        "api/notes/<int:pk>/",
        views.NotesDetailAPIView.as_view(),
        name="notes_api_detail",
    ),
]
