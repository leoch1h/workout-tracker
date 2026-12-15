from django.db import models
from django.db.models import Max, Min
from datetime import date
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator


class Workout(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    date = models.DateField(default=date.today)

    def __str__(self):
        return str(self.date)


class Exercise(models.Model):
    workout = models.ForeignKey(Workout, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

    def personal_record(self):
        return Set.objects.filter(
            exercise__name__iexact=self.name, exercise__workout__user=self.workout.user
        ).aggregate(Max("weight"))["weight__max"]


class Set(models.Model):
    exercise = models.ForeignKey(Exercise, on_delete=models.CASCADE)
    weight = models.DecimalField(
        max_digits=4, decimal_places=1, validators=[MinValueValidator(0)]
    )
    reps = models.PositiveIntegerField(validators=[MinValueValidator(1)])

    def __str__(self):
        return f"{self.weight} kg {self.reps} reps"


class Notes(models.Model):
    workout = models.OneToOneField(Workout, on_delete=models.CASCADE)
    notes = models.CharField(max_length=200)

    def __str__(self):
        return self.notes


# Create your models here.
