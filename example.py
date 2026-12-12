from recommendation_engine.recommender import LearningRecommender


engine = LearningRecommender()

# Demo student ID. Use a unique ID for each student.
student_id = "demo_student_001"

# Sample student profile
student_profile = {
    "subject": "Python",
    "current_level": "Beginner",

    "recommendation_mode": "hybrid",

    "selected_topic": "Loops",

    "learning_goal": "I want to understand loops and solve simple problems",

    "available_minutes": 20,

    "quiz_scores": {
        "Loops": 42,
        "Conditional Statements": 45,
        "Variables and Data Types": 90
    },

    "preferred_formats": ["Video", "Practice"]
}


# Add a quiz result to history.
# Uncomment this section when you want to record a new attempt.
#
# engine.history_manager.add_quiz_result(
#     student_id,
#     "Python",
#     "Loops",
#     72
# )


# Display topic information
print("\n====================================")
print("       AURA NIYOMENT - V4")
print("  PERSONALIZED LEARNING ENGINE")
print("====================================")

# Use saved history when available.
saved_scores = engine.history_manager.get_latest_scores(
    student_id,
    student_profile["subject"]
)

scores = dict(student_profile["quiz_scores"])
scores.update(saved_scores)

print("\nQUIZ PERFORMANCE")

print("\nWeak Topics:")
print(engine.find_weak_topics(scores))

print("\nMastered Topics:")
print(engine.find_mastered_topics(scores))


# Show performance trends for topics with saved history.
print("\nPERFORMANCE TRACKING")

for topic in scores:
    history = engine.history_manager.get_topic_history(
        student_id,
        student_profile["subject"],
        topic
    )

    if history:
        analysis = engine.adaptive_engine.analyze_performance(history)

        print("\nTopic:", topic)
        print("Latest Score:", analysis["latest_score"])
        print("Status:", analysis["status"])
        print("Trend:", analysis["trend"])


# Generate recommendations
print("\nPERSONALIZED RECOMMENDATIONS")

recommendations = engine.recommend(
    student_profile,
    top_n=9,
    student_id=student_id
)

for number, item in enumerate(recommendations, start=1):

    print(f"\n{number}. {item['title']}")

    print("Score:", item["recommendation_score"], "%")

    print("Level:", item["level"])

    print("Format:", item["format"])

    print("Time:", item["estimated_minutes"], "minutes")

    print("Why:", "; ".join(item["reasons"]))

    print("Score Breakdown:")

    for factor, score in item["score_breakdown"].items():
        print(f"   {factor}: {score} points")

print("\n====================================")
print("       V4 EXECUTION COMPLETED")
print("====================================")