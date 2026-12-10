# Workout Tracker
This is a workout tracker, you can track your workouts, exercises and sets.

## Features
- You can create, delete, edit your workouts, exercises and sets
- It automatically calculates the personal record for each exercise
- REST API with full CRUD for workouts, exercises and sets.

## Tech Stack

- Python 3.15.0
- Django 6.1.3
- PostgreSQL
- Django REST Framework

## Getting started
Requires Python 3 and PostgreSQL
```bash
git clone https://github.com/leoch1h/workout-tracker.git
cd workout-tracker
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env #Then open .env and set your own SECRET_KEY
createdb workout_tracker
python manage.py migrate
python manage.py runserver
```

## Running tests
```bash
python manage.py test workouts
```

## Design decisions

- **Each set is a separate model** instead of a text field like "60 kg x 10 reps".
This keeps weight and reps as numbers, so the database can calculate the personal record with `Max`, and each set can be edited or deleted on its own.
- **The personal record is calculated by exercise name**, not by a single exercise object. Each workout creates its own "bench press" object, so a per-object record would show only the best set of one day. Matching by name collects sets across all workouts with the same exercise name.
- **Edit and delete urls for a set use the set's own id**, for example `sets/5/edit`. The id in the url points to exactly which set to change. Creating a set is different because the set doesn't exist yet, so that url uses the exercise id. 
- **The workout API uses `prefetch_related`** to avoid the N+1 problem. Without it, Django made one extra query per workout for its exercises and one per exercise for its sets. Now the whole list takes three queries, no matter how many workouts there are.
## What's next
- [x] Add a REST API with Django REST Framework
- [x] Switch from SQLite to PostgreSQL 
- [ ] Add user authentication
- [ ] Add Docker setup
- [ ] Make exercise names case-insensitive