from recommendation_engine import LearningRecommender


# Mood-based learning strategies
MOOD_STRATEGIES = {
    "happy": {
        "stages": ["Challenge", "Guided Practice", "Foundations"],
        "formats": ["Practice", "Project", "Video"],
        "target_minutes": 30
    },
    "neutral": {
        "stages": ["Foundations", "Guided Practice", "Challenge"],
        "formats": ["Video", "Practice", "Text"],
        "target_minutes": 25
    },
    "stressed": {
        "stages": ["Foundations", "Guided Practice"],
        "formats": ["Video", "Text"],
        "target_minutes": 10
    },
    "tired": {
        "stages": ["Foundations", "Guided Practice"],
        "formats": ["Video", "Text"],
        "target_minutes": 10
    },
    "sad": {
        "stages": ["Foundations", "Guided Practice"],
        "formats": ["Video", "Practice"],
        "target_minutes": 10
    },
    "motivated": {
        "stages": ["Challenge", "Guided Practice", "Foundations"],
        "formats": ["Practice", "Project", "Video"],
        "target_minutes": 35
    },
    "anxious": {
        "stages": ["Foundations", "Guided Practice"],
        "formats": ["Video", "Text"],
        "target_minutes": 10
    },
    "bored": {
        "stages": ["Challenge", "Guided Practice"],
        "formats": ["Practice", "Project"],
        "target_minutes": 20
    },
    "confused": {
        "stages": ["Foundations", "Guided Practice"],
        "formats": ["Video", "Text"],
        "target_minutes": 15
    }
}


class MoodAwareRecommender:
    """Adjusts existing learning recommendations using a detected mood."""

    def __init__(self, engine=None):
        self.engine = engine if engine else LearningRecommender()

    def get_stage(self, resource):
        title = resource.get("title", "").lower()

        if "foundations" in title:
            return "Foundations"
        if "guided practice" in title:
            return "Guided Practice"
        if "challenge" in title:
            return "Challenge"

        return "Other"

    
    def calculate_mood_score(self, resource, strategy, available_minutes=None):
        score = 0.0

        # 1. Learning-stage suitability
        stage = self.get_stage(resource)
        stages = strategy["stages"]

        if stage in stages:
           stage_score = 1.0 - stages.index(stage) * 0.15
        else:
           stage_score = 0.25

        score += 0.40 * stage_score

        # 2. Learning-format suitability
        preferred_formats = strategy["formats"]
        resource_format = resource.get("format", "").lower()
        matching_formats = [item.lower() for item in preferred_formats]

        if resource_format in matching_formats:
            format_score = 1.0
        else:
            format_score = 0.35

        score += 0.25 * format_score

        # 3. Session-duration suitability
        mood_target = strategy["target_minutes"]

        if available_minutes is None:
           available_minutes = mood_target

        effective_target = min(mood_target, available_minutes)

        resource_time = int(
            resource.get("estimated_minutes", effective_target)
        )

        if resource_time <= effective_target:
            time_score = 1.0
        elif resource_time <= available_minutes:
            time_score = 0.65
        else:
            time_score = 0.10

        score += 0.35 * time_score

        return score


    def recommend(self, student_profile, mood, top_n=5, student_id=None):
        mood = str(mood).strip().lower()

        if mood not in MOOD_STRATEGIES:
            supported = ", ".join(sorted(MOOD_STRATEGIES))
            raise ValueError(
                f"Unsupported mood: {mood}. Supported moods: {supported}"
            )

        strategy = MOOD_STRATEGIES[mood]
        # Get student's available study time
        available_minutes = int(
            student_profile.get(
                "available_minutes",
                strategy["target_minutes"]
            )
        )

        available_minutes = max(1, available_minutes)

        # Get recommendations from the existing learning engine.
        resources = self.engine.recommend(
            student_profile,
            top_n=100,
            student_id=student_id
        )

        results = []

        for resource in resources:
            item = dict(resource)

            # Existing recommendation score.
            base_score = float(item.get("recommendation_score", 0))

            # Mood suitability score.
            mood_score = self.calculate_mood_score(
                item,
                strategy,
                available_minutes
            )

            # Combine the learning score and mood score.
            final_score = (
                0.70 * (base_score / 100)
                + 0.30 * mood_score
            ) * 100

            item["original_score"] = round(base_score, 2)
            item["mood_score"] = round(mood_score * 100, 2)
            item["recommendation_score"] = round(final_score, 2)
            item["detected_mood"] = mood.title()

            item["mood_reasons"] = [
                f"Adapted for {mood} mood",
                f"Preferred learning stages: {', '.join(strategy['stages'])}",
                f"Mood-based target: {strategy['target_minutes']} minutes",
                f"Student's available time: {available_minutes} minutes",
                f"Recommended target: {min(strategy['target_minutes'], available_minutes)} minutes"
            ]

            
            results.append(item)

        # Get quiz scores and selected topic
        quiz_scores = student_profile.get("quiz_scores", {})
        selected_topic = student_profile.get("selected_topic", "") or ""

        preferred_stages = strategy["stages"]
        preferred_formats = [
            item.lower() for item in strategy["formats"]
        ]

        # Give priority to the stage suggested by quiz performance
        def quiz_stage_priority(item):
            topic = item.get("topic", "")
            actual_stage = self.get_stage(item)

            matching_score = None

            for quiz_topic, score in quiz_scores.items():
                if quiz_topic.strip().lower() == topic.strip().lower():
                    matching_score = score
                    break

            # If no quiz score exists, let mood guide the stage
            if matching_score is None:
                return 1

            recommended_stage = self.engine.get_recommended_stage(
                topic, quiz_scores
            )

            return 0 if actual_stage == recommended_stage else 1

        # Give secondary priority to mood-preferred stages
        def mood_stage_priority(item):
            actual_stage = self.get_stage(item)

            if actual_stage in preferred_stages:
                return preferred_stages.index(actual_stage)

            return 99

        # Give priority to mood-preferred formats
        def format_priority(item):
            resource_format = item.get("format", "").lower()

            if resource_format in preferred_formats:
                return preferred_formats.index(resource_format)

            return 99

        # Sort using both quiz performance and mood
        results.sort(
            key=lambda item: (
                0 if item.get("topic", "").lower() == selected_topic.lower() else 1,
                quiz_stage_priority(item),
                mood_stage_priority(item),
                format_priority(item),
                -item["recommendation_score"]
            )
        )

        return results[:max(1, int(top_n))]
    
        results.append(item)

        # Get quiz scores and selected topic
        quiz_scores = student_profile.get("quiz_scores", {})
        selected_topic = student_profile.get("selected_topic", "") or ""

        preferred_stages = strategy["stages"]
        preferred_formats = [
            item.lower() for item in strategy["formats"]
        ]

        # Give priority to the stage suggested by quiz performance
        def quiz_stage_priority(item):
            topic = item.get("topic", "")
            actual_stage = self.get_stage(item)

            matching_score = None

            for quiz_topic, score in quiz_scores.items():
                if quiz_topic.strip().lower() == topic.strip().lower():
                    matching_score = score
                    break

            # If no quiz score exists, let mood guide the stage
            if matching_score is None:
                return 1

            recommended_stage = self.engine.get_recommended_stage(
                topic, quiz_scores
            )

            return 0 if actual_stage == recommended_stage else 1

        # Give secondary priority to mood-preferred stages
        def mood_stage_priority(item):
            actual_stage = self.get_stage(item)

            if actual_stage in preferred_stages:
                return preferred_stages.index(actual_stage)

            return 99

        # Give priority to mood-preferred formats
        def format_priority(item):
            resource_format = item.get("format", "").lower()

            if resource_format in preferred_formats:
                return preferred_formats.index(resource_format)

            return 99

        # Sort using both quiz performance and mood
        results.sort(
            key=lambda item: (
                0 if item.get("topic", "").lower() == selected_topic.lower() else 1,
                quiz_stage_priority(item),
                mood_stage_priority(item),
                format_priority(item),
                -item["recommendation_score"]
            )
        )

        return results[:max(1, int(top_n))]


if __name__ == "__main__":
    # Initialize the mood-aware recommendation engine.
    engine = MoodAwareRecommender()

    # Sample student profile.
    student_profile = {
        "subject": "Python",
        "current_level": "Beginner",
        "recommendation_mode": "hybrid",
        "selected_topic": "Loops",
        "learning_goal": "I want to understand loops",
        "available_minutes": 40,
        "quiz_scores": {
            "Loops": 90,
            "Variables and Data Types": 90,
            "Conditional Statements": 45
        },
        "preferred_formats": ["Video", "Practice"]
    }

    # Simulate the output from the teammate's mood-detection AI.
    detected_mood = "Confused"

    # Generate recommendations.
    recommendations = engine.recommend(
        student_profile,
        detected_mood,

        top_n=5
    )

    print("\nAURA NIYOMENT - MOOD AWARE AI")
    print("=" * 45)
    print("\nDetected Mood:", detected_mood)
    print("\nPersonalized Recommendations:")

    for number, item in enumerate(recommendations, start=1):
        print(f"\n{number}. {item['title']}")
        print("Subject:", item["subject"])
        print("Level:", item["level"])
        print("Format:", item["format"])
        print("Duration:", item["estimated_minutes"], "minutes")
        print("Original Score:", item["original_score"], "%")
        print("Mood Score:", item["mood_score"], "%")
        print(
            "Final Recommendation Score:",
            item["recommendation_score"],
            "%"
        )
        print("Mood Explanation:")

        for reason in item["mood_reasons"]:
            print("-", reason)
