from django.urls import reverse
from workouts.models import Workout, Exercise, Set, Notes
import pytest

def test_workout_list_requires_login(client,db):
    response = client.get(reverse("workouts:workout_list_api"))
    assert response.status_code == 403


def test_user_sees_only_own_workouts(auth_client, user, user2):
    Workout.objects.create(user=user)
    Workout.objects.create(user=user2)
    response = auth_client.get(reverse("workouts:workout_list_api"))
    assert response.status_code == 200
    assert len(response.data) == 1


def test_workout_api_create(auth_client):
    response = auth_client.post(
        reverse("workouts:workout_list_api"),
        format="json",
        data={"date":"2026-12-12"}
    )
    assert response.status_code == 201
    assert Workout.objects.count() == 1
    assert response.data["date"] == "2026-12-12"


def test_workout_api_create_fail(auth_client):
    response = auth_client.post(
        reverse("workouts:workout_list_api"),
        format="json",
        data={"date":"abc"}
    )
    assert response.status_code == 400
    assert Workout.objects.count() == 0


def test_exercise_api_create(auth_client, workout):
    response = auth_client.post(
        reverse("workouts:exercise_list_api", args=[workout.id]),
        format="json",
        data={"name":"bench press"}
    )
    assert response.status_code == 201
    assert Exercise.objects.count() == 1
    assert response.data["name"] == "bench press"



def test_exercise_api_wrong_workout(auth_client):
    response = auth_client.post(
        reverse("workouts:exercise_list_api", args=[999]),
        format="json",
        data={"name":"bench press"}
    )
    assert response.status_code == 404
    assert Exercise.objects.count() == 0



def test_set_api_create(auth_client, exercise):
    response = auth_client.post(
        reverse("workouts:set_list_api", args=[exercise.id]),
        format="json",
        data = {"weight": 120, "reps": 12}
    )
    assert response.status_code == 201
    assert Set.objects.count() == 1
    assert response.data["weight"] == "120.0"
    assert response.data["reps"] == 12



def test_set_api_wrong_exercise(auth_client):
    response = auth_client.post(
        reverse("workouts:set_list_api", args=[999]),
        format="json",
        data = {"weight": 120, "reps": 12}
    )
    assert response.status_code == 404
    assert Set.objects.count() == 0


def test_workout_different_user(user2, workout, auth_client):
    auth_client.force_authenticate(user=user2)
    response = auth_client.get(reverse("workouts:workout_detail_api", args=[workout.id]))
    assert response.status_code == 404


def test_token(token, api_client):
    api_client.credentials(HTTP_AUTHORIZATION="Token " + token.key)
    response = api_client.get(reverse("workouts:workout_list_api"))
    assert response.status_code == 200

@pytest.mark.parametrize("weight, reps", [
    (-20, 10),
    (60, -1),
])
def test_negative_set_api(exercise, auth_client, weight, reps):
    response = auth_client.post(
        reverse("workouts:set_list_api", args=[exercise.id]),
        format="json",
        data={"weight": weight, "reps": reps}
        )
    assert response.status_code == 400
    assert Set.objects.count() == 0
def test_notes_api_create(auth_client, workout):
    response = auth_client.post(
        reverse("workouts:notes_api_list", args=[workout.id]),
        format="json",
        data={"notes": "Hi"}
    )
    assert response.status_code == 201
    assert Notes.objects.count() == 1
def test_notes_api_update(auth_client, notes):
    response = auth_client.put(
        reverse("workouts:notes_api_detail", args=[notes.id]),
        format="json",
        data={"notes": "Nooo"}
    )
    assert response.status_code == 200
    assert response.data["notes"] == "Nooo"
def test_notes_api_wrong_user(api_client, user2, user):
    workout = Workout.objects.create(user=user2)
    api_client.force_authenticate(user)
    response = api_client.post(
        reverse("workouts:notes_api_list", args=[workout.id]),
        format="json",
        data={"notes": "fdkfd"}
    )
    assert response.status_code == 404
    assert Notes.objects.count() == 0
def test_notes_api_delete(auth_client, notes):
    response = auth_client.delete(reverse("workouts:notes_api_detail", args=[notes.id]))
    assert response.status_code == 204
    assert Notes.objects.count() == 0
def test_api_creating_many_notes(auth_client, workout):
    Notes.objects.create(workout=workout, notes="bye")
    response = auth_client.post(
        reverse("workouts:notes_api_list", args=[workout.id]),
        data={"notes": "fdfa"},
        format="json"
    )
    assert response.status_code == 400
    assert Notes.objects.count() == 1
    assert "Note already exists" in str(response.data)