from rest_framework import serializers
from .models import Workout, Exercise, Set, Notes


class Noteserializer(serializers.ModelSerializer):
    class Meta:
        model = Notes
        fields = ["id", "notes"]


class SetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Set
        fields = ["id", "weight", "reps"]


class ExerciseSerializer(serializers.ModelSerializer):
    sets = SetSerializer(source="set_set", many=True, read_only=True)

    class Meta:
        model = Exercise
        fields = ["id", "name", "sets"]


class WorkoutSerializer(serializers.ModelSerializer):
    exercises = ExerciseSerializer(source="exercise_set", many=True, read_only=True)
    notes = Noteserializer(read_only=True)

    class Meta:
        model = Workout
        fields = ["id", "date", "exercises", "notes"]
