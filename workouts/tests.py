from django.test import TestCase
import datetime
from .models import Workout, Exercise, Set, Notes
from django.urls import reverse
from django.contrib.auth.models import User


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
        self.assertRedirects(
            response, reverse("workouts:workout_detail", args=[workout.id])
        )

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
        self.assertRedirects(
            response, reverse("workouts:workout_detail", args=[workout.id])
        )


class WorkoutUpdateViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="bob", password="1234")
        self.client.force_login(self.user)

    def test_update_workout(self):
        workout = Workout.objects.create(user=self.user)
        response = self.client.post(
            reverse("workouts:workout_update", args=[workout.id]),
            data={"date": "2026-12-01"},
        )
        workout.refresh_from_db()
        self.assertEqual(workout.date, datetime.date(2026, 12, 1))
        self.assertRedirects(
            response, reverse("workouts:workout_detail", args=[workout.id])
        )


class WorkoutListViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="bob", password="1234")
        self.client.force_login(self.user)

    def test_list_shows_workout(self):
        workout = Workout.objects.create(
            date=datetime.date(2026, 12, 1), user=self.user
        )
        response = self.client.get(reverse("workouts:workout_list"))
        self.assertContains(response, "Dec. 1, 2026")
        self.assertIn(workout, response.context["workouts"])

    def test_list_shows_correct_order_by(self):
        workout2 = Workout.objects.create(
            user=self.user, date=datetime.date(2026, 12, 1)
        )
        workout = Workout.objects.create(
            user=self.user, date=datetime.date(2026, 12, 10)
        )
        response = self.client.get(reverse("workouts:workout_list"))
        self.assertEqual(list(response.context["workouts"]), [workout, workout2])


class PersonalRecordTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="bob", password="1234")
        self.client.force_login(self.user)

    def test_personal_record_with_sets(self):
        workout = Workout.objects.create(
            date=datetime.date(2026, 11, 20), user=self.user
        )
        workout2 = Workout.objects.create(
            date=datetime.date(2026, 11, 25), user=self.user
        )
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

    def test_personal_record_ignores_case(self):
        workout = Workout.objects.create(user=self.user)
        workout2 = Workout.objects.create(user=self.user)
        exercise = Exercise.objects.create(workout=workout, name="bench press")
        exercise2 = Exercise.objects.create(workout=workout2, name="Bench press")
        Set.objects.create(exercise=exercise, weight=60, reps=10)
        Set.objects.create(exercise=exercise2, weight=70, reps=5)
        self.assertEqual(exercise.personal_record(), 70)

    def test_personal_record_ignores_other_users(self):
        user2 = User.objects.create_user(username="bobby", password="3822")
        workout = Workout.objects.create(user=self.user)
        workout2 = Workout.objects.create(user=user2)
        exercise = Exercise.objects.create(workout=workout, name="bench press")
        exercise2 = Exercise.objects.create(workout=workout2, name="bench press")
        Set.objects.create(exercise=exercise, weight=60, reps=10)
        Set.objects.create(exercise=exercise2, weight=20, reps=2)
        self.assertEqual(exercise2.personal_record(), 20)
        self.assertEqual(exercise.personal_record(), 60)


class OtherUserAccessTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username="bob", password="1234")
        self.other = User.objects.create_user(username="angel", password="4321")
        self.client.force_login(self.other)

    def test_other_user_access(self):
        workout = Workout.objects.create(user=self.owner)
        response = self.client.get(
            reverse("workouts:workout_detail", args=[workout.id])
        )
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
            data={"name": "bench press"},
        )
        self.assertEqual(response.status_code, 404)
        self.assertEqual(Exercise.objects.count(), 0)


class NotesCreateViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="bob", password="12321")
        self.client.force_login(self.user)

    def test_create_notes(self):
        workout = Workout.objects.create(user=self.user)
        response = self.client.post(
            reverse("workouts:notes_create", args=[workout.id]), data={"notes": "hi"}
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Notes.objects.count(), 1)

    def test_create_two_notes(self):
        workout = Workout.objects.create(user=self.user)
        Notes.objects.create(workout=workout, notes="bye")
        response = self.client.post(
            reverse("workouts:notes_create", args=[workout.id]), data={"notes": "hi"}
        )
        self.assertEqual(Notes.objects.get().notes, "bye")
        self.assertRedirects(
            response, reverse("workouts:workout_detail", args=[workout.id])
        )
