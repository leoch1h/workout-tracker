from django.test import TestCase
import datetime
from django.utils import timezone
from .models import Workout, Exercise, Set
from django.urls import reverse
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token

# Create your tests here.
class SetCreateViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="bob", password="1234")
        self.client.force_login(self.user)
    def test_create_set(self):
        workout = Workout.objects.create(user=self.user)
        exercise = Exercise.objects.create(workout=workout, name="bench press")
        response = self.client.post(
            reverse("workouts:set_create", args=[exercise.id]),
            {"weight": 60, "reps": 10},
        )
        self.assertEqual(exercise.set_set.count(), 1)
        self.assertRedirects(response, reverse("workouts:workout_detail", args=[workout.id]))
    def test_create_set_fail(self):
        workout = Workout.objects.create(user=self.user)
        exercise = Exercise.objects.create(workout=workout, name="bench press")
        response = self.client.post(
            reverse("workouts:set_create", args=[exercise.id]),
            {"weight": "ab", "reps": 10},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(exercise.set_set.count(), 0)
class ExerciseDeleteViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="bob", password="1234")
        self.client.force_login(self.user)    
    def test_delete_exercise(self):
        workout = Workout.objects.create(user=self.user)
        exercise = Exercise.objects.create(workout=workout, name="bench press")
        Set.objects.create(exercise=exercise, weight=60, reps=10)
        Set.objects.create(exercise=exercise, weight=65, reps=8)
        response = self.client.post(
            reverse("workouts:exercise_delete", args=[exercise.id]),
        )
        self.assertEqual(workout.exercise_set.count(), 0)
        self.assertEqual(Set.objects.count(), 0)
        self.assertRedirects(response, reverse("workouts:workout_detail", args=[workout.id]))
class WorkoutUpdateViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="bob", password="1234")
        self.client.force_login(self.user)
    def test_update_workout(self):
        workout = Workout.objects.create(user=self.user)
        response = self.client.post(
            reverse("workouts:workout_update", args=[workout.id]),
            data={"date":"2026-12-01"}
        )
        workout.refresh_from_db()
        self.assertEqual(workout.date, datetime.date(2026,12,1))
        self.assertRedirects(response, reverse("workouts:workout_detail", args=[workout.id]))
class WorkoutListViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="bob", password="1234")
        self.client.force_login(self.user)    
    def test_list_shows_workout(self):
        workout = Workout.objects.create(date=datetime.date(2026, 12, 1), user=self.user)
        response = self.client.get(reverse("workouts:workout_list"))
        self.assertContains(response, "Dec. 1, 2026")
        self.assertIn(workout, response.context["workouts"])
class PersonalRecordTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="bob", password="1234")
        self.client.force_login(self.user)    
    def test_personal_record_with_sets(self):
        workout = Workout.objects.create(date=datetime.date(2026,11,20), user=self.user)
        workout2 = Workout.objects.create(date=datetime.date(2026,11,25), user=self.user)
        exercise = Exercise.objects.create(workout=workout, name="bench press")
        exercise2 = Exercise.objects.create(workout=workout2, name="bench press")
        Set.objects.create(exercise=exercise, weight=60, reps=10)
        Set.objects.create(exercise=exercise, weight=65, reps=8)
        Set.objects.create(exercise=exercise2, weight=70, reps=5)
        self.assertEqual(exercise.personal_record(), 70) 
    def test_personal_record_without_sets(self):
        workout = Workout.objects.create(user=self.user)
        exercise = Exercise.objects.create(workout=workout, name="squat")

        self.assertIsNone(exercise.personal_record())
class WorkoutAPIListViewTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="bob", password="1234")
        self.client.force_authenticate(self.user)
    def test_workout_api_list(self):
        Workout.objects.create(user=self.user)
        response = self.client.get(reverse("workouts:workout_list_api"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
    def test_workout_api_different_user(self):
        user2 = User.objects.create_user(username="angel", password="4321")
        workout = Workout.objects.create(user=self.user)
        self.client.force_authenticate(user2)
        response = self.client.get(reverse("workouts:workout_detail_api", args=[workout.id]))
        self.assertEqual(response.status_code, 404)
class WorkoutAPICreateViewTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="bob", password="1234")
        self.client.force_authenticate(self.user)    
    def test_workout_api_create(self):
        response = self.client.post(
        reverse("workouts:workout_list_api"),
        format="json",
        data={"date":"2026-12-01"}
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Workout.objects.count(), 1)
        self.assertEqual(response.data["date"], "2026-12-01")
    def test_workout_api_create_fail(self):
        response = self.client.post(
            reverse("workouts:workout_list_api"),
            format="json",
            data={"date":"abc"}
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Workout.objects.count(), 0)
class ExerciseAPICreateViewTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="bob", password="1234")
        self.client.force_authenticate(self.user)
    def test_exercise_api_create(self):
        workout = Workout.objects.create(user=self.user)
        response = self.client.post(
            reverse("workouts:exercise_list_api", args=[workout.id]),
            data={"name": "bench press"},
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(workout.exercise_set.count(), 1)        
    
    def test_exercise_api_wrong_workout(self):
        Workout.objects.create(user=self.user)
        response = self.client.post(
            reverse("workouts:exercise_list_api", args=[999]),                    
            data={"name": "bench press"},
            format="json",
        )
        self.assertEqual(response.status_code, 404)
        self.assertEqual(Exercise.objects.count(), 0)
class SetAPICreateViewTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="bob", password="1234")
        self.client.force_authenticate(self.user)    
    def test_set_api_create(self):
        workout = Workout.objects.create(user=self.user)
        exercise = Exercise.objects.create(workout=workout, name="Triceps Push down with cable")
        response = self.client.post(
            reverse("workouts:set_list_api", args=[exercise.id]),
            data={"weight":"120", "reps":"12"},
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(exercise.set_set.count(), 1)
    def test_set_api_wrong_exercise(self):
        workout = Workout.objects.create(user=self.user)
        Exercise.objects.create(workout=workout, name="Triceps Push down with cable")
        response = self.client.post(
            reverse("workouts:set_list_api", args=[222]),
            data={"weight": 120, "reps": 12},
            format="json",
        )
        self.assertEqual(response.status_code, 404)
        self.assertEqual(Set.objects.count(), 0)
class OtherUserAccessTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username="bob", password="1234")
        self.other = User.objects.create_user(username="angel", password="4321")
        self.client.force_login(self.other)
    def test_other_user_access(self):
        workout = Workout.objects.create(user=self.owner)
        response = self.client.get(reverse("workouts:workout_detail", args=[workout.id])) 
        self.assertEqual(response.status_code, 404)
    def test_other_user_delete(self):
        workout = Workout.objects.create(user=self.owner)
        response = self.client.post(
            reverse("workouts:workout_delete", args=[workout.id])
        )
        self.assertEqual(response.status_code, 404)
        self.assertEqual(Workout.objects.count(), 1)
    def test_other_user_create_exercise(self):
        workout = Workout.objects.create(user=self.owner)
        response = self.client.post(
            reverse("workouts:exercise_create", args=[workout.id]),
            data={"name": "bench press"}
        )
        self.assertEqual(response.status_code, 404)
        self.assertEqual(Exercise.objects.count(), 0)
class TokenAPIViewTests(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username="bob", password="1234")
    def test_token(self):
        token = Token.objects.create(user=self.owner)
        self.client.credentials(HTTP_AUTHORIZATION="Token " + token.key)
        response = self.client.get(reverse("workouts:workout_list_api"))
        self.assertEqual(response.status_code, 200)