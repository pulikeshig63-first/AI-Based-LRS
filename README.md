# AURA NIYOMENT – AI Recommendation Engine (Version 1)

This is an independent Python module for personalized learning recommendations.
It focuses on subject, learning goal, knowledge level, quiz performance,
available study time, and preferred resource format.

Mood analysis is intentionally not included because it belongs to a separate
teammate's module.

## 1. Setup (Windows / VS Code)

Open this folder in VS Code. Open the terminal and run:

```bash
python -m venv venv
```

Activate the environment:

PowerShell:
```powershell
.\venv\Scripts\Activate.ps1
```

Command Prompt:
```bat
venv\Scripts\activate
```

Install the dependency:
```bash
pip install -r requirements.txt
```

Run the example:
```bash
python example.py
```

You should see a list of ranked learning resources and explanations.

## 2. Inputs expected by the engine

```python
student_profile = {
    "subject": "Python",
    "current_level": "Beginner",
    "learning_goal": "Understand loops",
    "available_minutes": 20,
    "quiz_scores": {"Loops": 42, "Variables and Data Types": 78},
    "preferred_formats": ["Video", "Practice"]
}
```

Supported subjects:
- Python
- C Programming
- Java
- Data Structures
- Operating Systems
- Computer Networks
- Mathematics

Supported levels: Beginner, Intermediate, Advanced.

## 3. Use it from another Python file

```python
from recommendation_engine import LearningRecommender

engine = LearningRecommender()
results = engine.recommend(student_profile, top_n=5)
```

The returned value is a list of dictionaries. Your backend teammate can later
convert this list to JSON and return it from a Flask API.

## 4. Important project notes

- Version 1 uses TF-IDF content matching and a transparent weighted ranking formula.
- The starter resource catalogue contains sample resource descriptions, not verified
  external video or course links. Replace or extend it with reviewed resources.
- The score is a ranking score, not a probability that a student will succeed.
- The initial weights are design choices. Evaluate and tune them using real testing.
- Do not claim that a trained predictive model exists yet. A future version can learn
  from anonymized quiz outcomes, clicks, completions, and student feedback.
