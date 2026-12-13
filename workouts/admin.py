from django.contrib import admin
from .models import Workout, Exercise, Set


class ExerciseInLine(admin.TabularInline):
    model = Exercise
    extra = 3


class WorkoutAdmin(admin.ModelAdmin):
    inlines = [ExerciseInLine]


class SetInline(admin.TabularInline):
    model = Set
    extra = 3


class ExerciseAdmin(admin.ModelAdmin):
    inlines = [SetInline]


admin.site.register(Workout, WorkoutAdmin)
admin.site.register(Exercise, ExerciseAdmin)
# Register your models here.
