from django.shortcuts import render
from django.views import generic
from .models import Workout
from django.urls import reverse_lazy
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