
from flask import Flask, request, jsonify
from flask_cors import CORS
from resource_discovery.resource_search import discover_resources
from recommendation_engine import LearningRecommender
from recommendation_engine.history_manager import HistoryManager
from mood_aware_recommender import (
    MoodAwareRecommender,
    MOOD_STRATEGIES
)

app = Flask(__name__)

# Enable frontend communication during development.
CORS(app)

# Initialize the recommendation engines once.
learning_engine = LearningRecommender()
mood_engine = MoodAwareRecommender(learning_engine)

# Use the existing quiz history file.
history_manager = HistoryManager()


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "success",
        "message": "AURA NIYOMENT backend is running"
    })


@app.route("/api/moods", methods=["GET"])
def get_moods():
    moods = []

    for mood, strategy in MOOD_STRATEGIES.items():
        moods.append({
            "name": mood,
            "stages": strategy["stages"],
            "formats": strategy["formats"],
            "target_minutes": strategy["target_minutes"]
        })

    return jsonify({
        "status": "success",
        "moods": moods
    })


@app.route("/api/recommend", methods=["POST"])
def get_recommendations():
    try:
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "status": "error",
                "message": "Send a valid JSON request"
            }), 400

        student_profile = data.get("student_profile")
        selected_mood = data.get("mood")
        student_id = data.get("student_id")
        top_n = data.get("top_n", 5)

        # Validate student profile.
        if not isinstance(student_profile, dict):
            return jsonify({
                "status": "error",
                "message": "Student profile is required"
            }), 400

        if not student_profile.get("subject"):
            return jsonify({
                "status": "error",
                "message": "Subject is required"
            }), 400

        if not student_profile.get("current_level"):
            return jsonify({
                "status": "error",
                "message": "Current learning level is required"
            }), 400

        # Validate selected mood.
        if not isinstance(selected_mood, str):
            return jsonify({
                "status": "error",
                "message": "Please select a mood"
            }), 400

        selected_mood = selected_mood.strip().lower()

        if selected_mood not in MOOD_STRATEGIES:
            return jsonify({
                "status": "error",
                "message": "Unsupported mood",
                "supported_moods": list(MOOD_STRATEGIES.keys())
            }), 400

        # Validate number of recommendations.
        if isinstance(top_n, bool) or not isinstance(top_n, int):
            return jsonify({
                "status": "error",
                "message": "top_n must be an integer"
            }), 400

        if top_n < 1 or top_n > 20:
            return jsonify({
                "status": "error",
                "message": "top_n must be between 1 and 20"
            }), 400

        # Generate combined recommendations.
        recommendations = mood_engine.recommend(
            student_profile=student_profile,
            mood=selected_mood,
            top_n=top_n,
            student_id=student_id
        )

        return jsonify({
            "status": "success",
            "selected_mood": selected_mood,
            "student_id": student_id,
            "total_recommendations": len(recommendations),
            "recommendations": recommendations
        }), 200

    except ValueError as error:
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 400

    except Exception:
        app.logger.exception("Recommendation request failed")

        return jsonify({
            "status": "error",
            "message": "Unable to generate recommendations"
        }), 500


@app.route("/api/quiz-result", methods=["POST"])
def save_quiz_result():
    try:
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "status": "error",
                "message": "Send a valid JSON request"
            }), 400

        student_id = data.get("student_id")
        subject = data.get("subject")
        topic = data.get("topic")
        score = data.get("score")

        if not all([
            isinstance(student_id, str) and student_id.strip(),
            isinstance(subject, str) and subject.strip(),
            isinstance(topic, str) and topic.strip()
        ]):
            return jsonify({
                "status": "error",
                "message": "Student ID, subject and topic are required"
            }), 400

        if isinstance(score, bool) or not isinstance(score, (int, float)):
            return jsonify({
                "status": "error",
                "message": "Score must be a number"
            }), 400

        if not 0 <= score <= 100:
            return jsonify({
                "status": "error",
                "message": "Score must be between 0 and 100"
            }), 400

        history_manager.add_quiz_result(
            student_id=student_id.strip(),
            subject=subject.strip(),
            topic=topic.strip(),
            score=score
        )

        return jsonify({
            "status": "success",
            "message": "Quiz result saved successfully",
            "student_id": student_id,
            "topic": topic,
            "score": score
        }), 201

    except Exception:
        app.logger.exception("Saving quiz result failed")

        return jsonify({
            "status": "error",
            "message": "Unable to save quiz result"
        }), 500

@app.route("/api/resources", methods=["POST"])
def get_learning_resources():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "status": "error",
            "message": "Please provide valid JSON data."
        }), 400

    subject = str(data.get("subject", "")).strip()
    topic = str(data.get("topic", "")).strip()
    mood = str(data.get("mood", "")).strip().lower()
    level = str(data.get("level", "Beginner")).strip()

    if not subject or not topic or not mood:
        return jsonify({
            "status": "error",
            "message": "Subject, topic and mood are required."
        }), 400

    try:
        score = float(data.get("score"))
    except (TypeError, ValueError):
        return jsonify({
            "status": "error",
            "message": "A valid quiz score is required."
        }), 400

    if not 0 <= score <= 100:
        return jsonify({
            "status": "error",
            "message": "Score must be between 0 and 100."
        }), 400

    try:
        result = discover_resources(
            subject=subject,
            topic=topic,
            score=score,
            mood=mood,
            level=level
        )

        return jsonify({
            "status": "success",
            "resources": result
        })

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
