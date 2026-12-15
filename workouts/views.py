from django.shortcuts import render, get_object_or_404, redirect
from django.views import generic
from .models import Workout, Exercise, Set, Notes
from django.urls import reverse_lazy
from django.urls import reverse
from django.views.generic.edit import UpdateView, DeleteView, CreateView
from rest_framework import generics
from .serializers import (
    WorkoutSerializer,
    ExerciseSerializer,
    SetSerializer,
    Noteserializer,
)
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.forms import UserCreationForm
from rest_framework.exceptions import ValidationError


class WorkoutListView(LoginRequiredMixin, generic.ListView):
    def get_queryset(self):
        return Workout.objects.filter(user=self.request.user).order_by("-date")

    template_name = "workouts/workouts_list.html"
    context_object_name = "workouts"
    model = Workout


# Create your views here.
class WorkoutDetailView(LoginRequiredMixin, generic.DetailView):
    def get_queryset(self):
        return Workout.objects.filter(user=self.request.user)

    template_name = "workouts/workout_detail.html"


class WorkoutCreateView(LoginRequiredMixin, generic.CreateView):
    model = Workout
    fields = ["date"]
    success_url = reverse_lazy("workouts:workout_list")

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)


class ExerciseCreateView(LoginRequiredMixin, generic.CreateView):
    model = Exercise
    fields = ["name"]

    def form_valid(self, form):
        workout = get_object_or_404(
            Workout, pk=self.kwargs["pk"], user=self.request.user
        )
        form.instance.workout = workout
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("workouts:workout_detail", args=[self.kwargs["pk"]])


class SetCreateView(LoginRequiredMixin, generic.CreateView):
    model = Set
    fields = ["weight", "reps"]

    def form_valid(self, form):
        exercise = get_object_or_404(
            Exercise, pk=self.kwargs["pk"], workout__user=self.request.user
        )
        form.instance.exercise = exercise
        return super().form_valid(form)

    def get_success_url(self):
        return reverse(
            "workouts:workout_detail", args=[self.object.exercise.workout_id]
        )


class ExerciseUpdateView(LoginRequiredMixin, UpdateView):
    def get_queryset(self):
        return Exercise.objects.filter(workout__user=self.request.user)

    model = Exercise
    fields = ["name"]

    def get_success_url(self):
        return reverse("workouts:workout_detail", args=[self.object.workout_id])


class ExerciseDeleteView(LoginRequiredMixin, DeleteView):
    def get_queryset(self):
        return Exercise.objects.filter(workout__user=self.request.user)

    model = Exercise

    def get_success_url(self):
        return reverse("workouts:workout_detail", args=[self.object.workout_id])


class WorkoutDeleteView(LoginRequiredMixin, DeleteView):
    def get_queryset(self):
        return Workout.objects.filter(user=self.request.user)

    model = Workout
    success_url = reverse_lazy("workouts:workout_list")


class WorkoutUpdateView(LoginRequiredMixin, UpdateView):
    def get_queryset(self):
        return Workout.objects.filter(user=self.request.user)

    model = Workout
    fields = ["date"]

    def get_success_url(self):
        return reverse("workouts:workout_detail", args=[self.kwargs["pk"]])


class SetDeleteView(LoginRequiredMixin, DeleteView):
    def get_queryset(self):
        return Set.objects.filter(exercise__workout__user=self.request.user)

    model = Set

    def get_success_url(self):
        return reverse(
            "workouts:workout_detail", args=[self.object.exercise.workout_id]
        )


class SetUpdateView(LoginRequiredMixin, UpdateView):
    def get_queryset(self):
        return Set.objects.filter(exercise__workout__user=self.request.user)

    model = Set
    fields = ["weight", "reps"]

    def get_success_url(self):
        return reverse(
            "workouts:workout_detail", args=[self.object.exercise.workout_id]
        )


class WorkoutListAPIView(generics.ListCreateAPIView):
    def get_queryset(self):
        return (
            Workout.objects.filter(user=self.request.user)
            .prefetch_related("exercise_set__set_set")
            .order_by("-date")
        )

    serializer_class = WorkoutSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class WorkoutDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    def get_queryset(self):
        return Workout.objects.filter(user=self.request.user).prefetch_related(
            "exercise_set__set_set"
        )

    serializer_class = WorkoutSerializer


class ExerciseListAPIView(generics.ListCreateAPIView):
    def get_queryset(self):
        return Exercise.objects.filter(
            workout_id=self.kwargs["pk"], workout__user=self.request.user
        )

    def perform_create(self, serializer):
        workout = get_object_or_404(
            Workout, pk=self.kwargs["pk"], user=self.request.user
        )
        serializer.save(workout=workout)

    serializer_class = ExerciseSerializer


class ExerciseDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    def get_queryset(self):
        return Exercise.objects.filter(workout__user=self.request.user)

    serializer_class = ExerciseSerializer


class SetListAPIView(generics.ListCreateAPIView):
    def get_queryset(self):
        return Set.objects.filter(
            exercise_id=self.kwargs["pk"], exercise__workout__user=self.request.user
        )

    def perform_create(self, serializer):
        exercise = get_object_or_404(
            Exercise, pk=self.kwargs["pk"], workout__user=self.request.user
        )
        serializer.save(exercise=exercise)

    serializer_class = SetSerializer


class SetDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    def get_queryset(self):
        return Set.objects.filter(exercise__workout__user=self.request.user)

    serializer_class = SetSerializer


class SignUpView(CreateView):
    form_class = UserCreationForm
    template_name = "registration/signup.html"
    success_url = reverse_lazy("login")


class NotesCreateView(LoginRequiredMixin, generic.CreateView):
    model = Notes
    fields = ["notes"]

    def form_valid(self, form):
        workout = get_object_or_404(
            Workout, pk=self.kwargs["pk"], user=self.request.user
        )
        form.instance.workout = workout
        if Notes.objects.filter(workout=workout).exists():
            return redirect("workouts:workout_detail", workout.id)
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("workouts:workout_detail", args=[self.kwargs["pk"]])


class NotesDeleteView(LoginRequiredMixin, generic.DeleteView):
    def get_queryset(self):
        return Notes.objects.filter(workout__user=self.request.user)

    model = Notes

    def get_success_url(self):
        return reverse("workouts:workout_detail", args=[self.object.workout_id])


class NotesUpdateView(LoginRequiredMixin, generic.UpdateView):
    def get_queryset(self):
        return Notes.objects.filter(workout__user=self.request.user)

    model = Notes
    fields = ["notes"]

    def get_success_url(self):
        return reverse("workouts:workout_detail", args=[self.object.workout_id])


class NotesListAPIView(generics.ListCreateAPIView):
    def get_queryset(self):
        return Notes.objects.filter(
            workout_id=self.kwargs["pk"], workout__user=self.request.user
        )

    def perform_create(self, serializer):
        workout = get_object_or_404(
            Workout, pk=self.kwargs["pk"], user=self.request.user
        )
        if Notes.objects.filter(workout=workout).exists():
            raise ValidationError("Note already exists")
        serializer.save(workout=workout)

    serializer_class = Noteserializer


class NotesDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    def get_queryset(self):
        return Notes.objects.filter(workout__user=self.request.user)

    serializer_class = Noteserializer
