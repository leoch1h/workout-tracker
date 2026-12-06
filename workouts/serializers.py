from rest_framework import serializers
from .models import Workout, Exercise, Set

class WorkoutSerializer(serializers.ModelSerializer):
    class Meta:
        model = Workout
        fields = ["id", "date"]
class ExerciseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Exercise
        fields = ["id", "name"]
class SetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Set
        fields = ["id", "weight", "reps"]