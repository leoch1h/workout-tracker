from django.test import TestCase
import datetime
from django.utils import timezone
from .models import Workout, Exercise
from django.urls import reverse
# Create your tests here.
class SetCreateViewTests(TestCase):
    def test_create_set(self):
        workout = Workout.objects.create()
        exercise = Exercise.objects.create(workout=workout, name="bench press")
        response = self.client.post(
            reverse("workouts:set_create", args=[exercise.id]),
            {"weight": 60, "reps": 10},
        )
        self.assertEqual(exercise.set_set.count(), 1)
        self.assertRedirects(response, reverse("workouts:workout_detail", args=[workout.id]))
    def test_create_set_fail(self):
        workout = Workout.objects.create()
        exercise = Exercise.objects.create(workout=workout, name="bench press")
        response = self.client.post(
            reverse("workouts:set_create", args=[exercise.id]),
            {"weight": "ab", "reps": 10},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(exercise.set_set.count(), 0)
