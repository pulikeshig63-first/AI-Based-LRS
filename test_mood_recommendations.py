
from recommendation_engine import LearningRecommender
from mood_aware_recommender import MoodAwareRecommender

# Create the V4 recommendation engine
learning_engine = LearningRecommender()

# Connect the mood-aware engine to V4
mood_engine = MoodAwareRecommender(learning_engine)

# Student profile
student_profile = {
    "subject": "Python",
    "current_level": "Beginner",
    "recommendation_mode": "hybrid",
    "selected_topic": "Loops",
    "learning_goal": "I want to understand loops",
    "available_minutes": 20,
    "quiz_scores": {
        "Loops": 42,
        "Variables and Data Types": 90,
        "Conditional Statements": 45
    },
    "preferred_formats": ["Video", "Practice"]
}

# Student manually selects their mood
selected_mood = "happy"

# Generate recommendations
recommendations = mood_engine.recommend(
    student_profile,
    selected_mood,
    top_n=5,
    student_id="demo_student_001"
)

# Display results
print("\nAURA NIYOMENT - MOOD AWARE RECOMMENDATIONS")
print("=" * 50)

print("Selected Mood:", selected_mood.title())

for number, item in enumerate(recommendations, start=1):
    print(f"\n{number}. {item['title']}")
    print("Level:", item["level"])
    print("Format:", item["format"])
    print("Duration:", item["estimated_minutes"], "minutes")
    print("Original Score:", item["original_score"], "%")
    print("Mood Score:", item["mood_score"], "%")
    print("Final Score:", item["recommendation_score"], "%")
