from django.shortcuts import render, get_object_or_404
from django.views import generic
from .models import Workout, Exercise, Set
from django.urls import reverse_lazy
from django.urls import reverse
from django.views.generic.edit import UpdateView, DeleteView
from rest_framework import generics
from .serializers import WorkoutSerializer, ExerciseSerializer, SetSerializer
class WorkoutListView(generic.ListView):
    ordering = ["-date"]
    template_name = "workouts/workouts_list.html"
    context_object_name = "workouts"
    model = Workout
# Create your views here.
class WorkoutDetailView(generic.DetailView):
    model = Workout
    template_name = "workouts/workout_detail.html"
class WorkoutCreateView(generic.CreateView):
    model = Workout
    fields = ["date"]
    success_url = reverse_lazy("workouts:workout_list")
class ExerciseCreateView(generic.CreateView):
    model = Exercise
    fields = ["name"]
    def form_valid(self, form):
        form.instance.workout_id = self.kwargs["pk"]
        return super().form_valid(form)
    def get_success_url(self):
        return reverse("workouts:workout_detail", args=[self.kwargs["pk"]])
class SetCreateView(generic.CreateView):
    model = Set
    fields = ["weight", "reps"]
    def form_valid(self, form):
        form.instance.exercise_id = self.kwargs["pk"]   
        return super().form_valid(form)
    def get_success_url(self):
        return reverse("workouts:workout_detail", args=[self.object.exercise.workout_id])
class ExerciseUpdateView(UpdateView):
    model = Exercise
    fields = ["name"]
    def get_success_url(self):
        return reverse("workouts:workout_detail", args=[self.object.workout_id])
class ExerciseDeleteView(DeleteView):
    model = Exercise
    def get_success_url(self):
        return reverse("workouts:workout_detail", args=[self.object.workout_id])
class WorkoutDeleteView(DeleteView):
    model = Workout
    success_url = reverse_lazy("workouts:workout_list")
class WorkoutUpdateView(UpdateView):
    model = Workout
    fields = ["date"]
    def get_success_url(self):
        return reverse("workouts:workout_detail", args=[self.kwargs["pk"]])
class SetDeleteView(DeleteView):
    model = Set
    def get_success_url(self):
        return reverse("workouts:workout_detail", args=[self.object.exercise.workout_id])
class SetUpdateView(UpdateView):
    model = Set
    fields = ["weight", "reps"]
    def get_success_url(self):
        return reverse("workouts:workout_detail", args=[self.object.exercise.workout_id])
class WorkoutListAPIView(generics.ListCreateAPIView):
    def get_queryset(self):
        return Workout.objects.filter(user=self.request.user).prefetch_related("exercise_set__set_set")
    serializer_class = WorkoutSerializer
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
class WorkoutDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    def get_queryset(self):
        return Workout.objects.filter(user=self.request.user).prefetch_related("exercise_set__set_set")
    serializer_class = WorkoutSerializer
class ExerciseListAPIView(generics.ListCreateAPIView):
    def get_queryset(self):
        return Exercise.objects.filter(workout_id=self.kwargs["pk"], workout__user=self.request.user)
    def perform_create(self, serializer):
        workout = get_object_or_404(Workout, pk=self.kwargs["pk"], user=self.request.user)
        serializer.save(workout=workout)
    serializer_class = ExerciseSerializer
class ExerciseDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    def get_queryset(self):
        return Exercise.objects.filter(workout__user=self.request.user)
    serializer_class = ExerciseSerializer
class SetListAPIView(generics.ListCreateAPIView):
    def get_queryset(self):
        return Set.objects.filter(exercise_id=self.kwargs["pk"], exercise__workout__user=self.request.user)
    def perform_create(self, serializer):
        exercise = get_object_or_404(Exercise, pk=self.kwargs["pk"], workout__user=self.request.user)
        serializer.save(exercise=exercise)
    serializer_class = SetSerializer
class SetDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    def get_queryset(self):    
        return Set.objects.filter(exercise__workout__user=self.request.user)
    serializer_class = SetSerializer