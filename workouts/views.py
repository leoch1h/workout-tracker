from django.shortcuts import render
from django.views import generic
from .models import Workout
class WorkoutListView(generic.ListView):
    ordering = ["-date"]
    template_name = "workouts/workouts_list.html"
    context_object_name = "workouts"
    model = Workout
# Create your views here.
class WorkoutDetailView(generic.DetailView):
    model = Workout
    template_name = "workouts/workout_detail.html"