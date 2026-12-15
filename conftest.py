import pytest
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from workouts.models import Workout, Exercise, Notes
from rest_framework.authtoken.models import Token


@pytest.fixture
def user(db):
    return User.objects.create_user(username="test", password="pass")


@pytest.fixture
def user2(db):
    return User.objects.create_user(username="bob2", password="1234")


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def workout(user):
    return Workout.objects.create(user=user)


@pytest.fixture
def auth_client(api_client, user):
    api_client.force_authenticate(user)
    return api_client


@pytest.fixture
def exercise(workout):
    return Exercise.objects.create(workout=workout, name="bench press")


@pytest.fixture
def token(user2):
    return Token.objects.create(user=user2)

@pytest.fixture
def notes(workout):
    return Notes.objects.create(workout=workout, notes="Hi")