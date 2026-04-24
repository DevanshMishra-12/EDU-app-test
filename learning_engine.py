# learning_engine.py

from collections import defaultdict
import time


# -----------------------------
# CORE ANSWER EVALUATION
# -----------------------------

def normalize(text: str) -> str:
    """Normalize text for comparison"""
    if not text:
        return ""
    return text.strip().lower()


def evaluate_answer(correct_answer: str, user_answer: str) -> bool:
    if not user_answer:
        return False

    # Extract option letter from user answer
    user_letter = user_answer.strip()[0].upper()
    correct_letter = correct_answer.strip()[0].upper()

    return user_letter == correct_letter


# -----------------------------
# PROGRESS TRACKING SYSTEM
# -----------------------------

def init_progress():
    """
    Initializes user progress storage
    """
    return {
        "chapters": defaultdict(lambda: {
            "correct": 0,
            "wrong": 0,
            "attempts": 0,
            "last_updated": None
        }),
        "total_correct": 0,
        "total_wrong": 0
    }


def update_progress(progress: dict, chapter: str, is_correct: bool):
    """
    Updates progress after each MCQ attempt
    """
    if chapter not in progress["chapters"]:
        progress["chapters"][chapter] = {
            "correct": 0,
            "wrong": 0,
            "attempts": 0,
            "last_updated": None
        }

    chapter_data = progress["chapters"][chapter]

    chapter_data["attempts"] += 1
    chapter_data["last_updated"] = time.time()

    if is_correct:
        chapter_data["correct"] += 1
        progress["total_correct"] += 1
    else:
        chapter_data["wrong"] += 1
        progress["total_wrong"] += 1

    return progress


# -----------------------------
# DIFFICULTY ENGINE
# -----------------------------

def get_difficulty(progress: dict, chapter: str) -> str:
    """
    Returns difficulty level based on performance
    """
    if chapter not in progress["chapters"]:
        return "easy"

    data = progress["chapters"][chapter]

    attempts = data["attempts"]
    correct = data["correct"]
    wrong = data["wrong"]

    if attempts < 3:
        return "easy"

    accuracy = correct / attempts if attempts > 0 else 0

    if accuracy >= 0.8:
        return "hard"
    elif accuracy >= 0.5:
        return "medium"
    else:
        return "easy"


# -----------------------------
# WEAK TOPIC DETECTION
# -----------------------------

def get_weak_topics(progress: dict, threshold: float = 0.5):
    """
    Returns chapters where user is weak
    """
    weak = []

    for chapter, data in progress["chapters"].items():
        attempts = data["attempts"]

        if attempts == 0:
            continue

        accuracy = data["correct"] / attempts

        if accuracy < threshold:
            weak.append({
                "chapter": chapter,
                "accuracy": round(accuracy, 2),
                "wrong": data["wrong"]
            })

    return weak


# -----------------------------
# ANALYTICS DASHBOARD DATA
# -----------------------------

def get_summary(progress: dict):
    """
    Returns overall learning stats
    """
    total_attempts = progress["total_correct"] + progress["total_wrong"]

    accuracy = (
        progress["total_correct"] / total_attempts
        if total_attempts > 0 else 0
    )

    return {
        "total_attempts": total_attempts,
        "total_correct": progress["total_correct"],
        "total_wrong": progress["total_wrong"],
        "accuracy": round(accuracy, 2)
    }


# -----------------------------
# NEXT QUESTION STRATEGY
# -----------------------------

def should_review_weak_topics(progress: dict):
    """
    Decide if system should push revision mode
    """
    weak = get_weak_topics(progress)

    return len(weak) > 0


def next_learning_mode(progress: dict):
    """
    Returns next learning mode:
    - normal
    - revision
    """
    if should_review_weak_topics(progress):
        return "revision"
    return "normal"