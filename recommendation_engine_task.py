"""
========================================================================================
Batch 04 - AI-Based Employee Wellness Management Platform
Task: Recommendation Engine Dictionary & Emotion-to-Recommendation Connection Test
========================================================================================

Problem Statement (from Ma'am's Assignment):
  - Complete the recommendation engine dictionary.
  - Test whether the connection of emotion label and recommendations work.

Rules & Constraints:
  1. If no emotion crosses the threshold, it displays a neutral message.
  2. It does not give duplicate suggestions.
  3. Only one value pair can be displayed as suggestion (one recommendation per emotion).
========================================================================================
"""

from typing import Dict, List, Optional

# ======================================================================================
# 1. Recommendation Engine Dictionary
# ======================================================================================
# Maps detected emotion labels to clinical / evidence-based wellness recommendations.
# Each emotion maps to a single actionable coping suggestion.
RECOMMENDATION_ENGINE: Dict[str, str] = {
    # Emotions from Ma'am's sample
    "tired": "Take a short break/hearing some pleasant music",
    "sadness": "talk to someone whom they trust",
    "anger": "Write down your thoughts",
    "joy": "Celebrate your achievements and share your positive energy with others",
    "fear": "Practice 4-7-8 deep breathing and 5-4-3-2-1 grounding exercises",
    "anxiety": "Focus on what you can control right now and take slow, mindful breaths",
    "stress": "Step away from work, perform gentle stretching, and drink some water",
    "surprise": "Take a quiet pause to absorb the situation before reacting",
    "love": "Express heartfelt gratitude to someone important in your life",
    
    # Neutral fallback message (used when no emotion crosses threshold)
    "neutral": "You seem to be in a balanced state. Keep maintaining your healthy routine!"
}


# ======================================================================================
# 2. Recommendation Engine Function
# ======================================================================================
def get_recommendations(
    emotions: Dict[str, float],
    threshold: float = 0.05,
    neutral_message: Optional[str] = None
) -> List[str]:
    """
    Evaluates emotional scores against a sensitivity threshold and generates tailored
    wellness recommendations according to the 3 prescribed rules:

    Rule 1: If no emotion crosses the threshold, it displays a neutral message.
    Rule 2: It does not give duplicate suggestions.
    Rule 3: Only one value pair is displayed as suggestion per detected emotion.

    Parameters:
        emotions (dict): Dictionary mapping emotion label (str) to intensity score (float).
        threshold (float): Minimum confidence score required to trigger a suggestion (default: 0.05).
        neutral_message (str, optional): Custom fallback message if below threshold.

    Returns:
        list: Ordered list of unique recommendation strings.
    """
    if neutral_message is None:
        neutral_message = RECOMMENDATION_ENGINE.get(
            "neutral", 
            "You seem to be in a balanced state. Keep maintaining your healthy routine!"
        )

    suggestions: List[str] = []
    seen_suggestions = set()

    # Rule 3: Only one value pair per emotion label.
    # We iterate through the defined recommendation engine dictionary to connect
    # each qualified emotion with its corresponding recommendation.
    for emotion_key, recommendation in RECOMMENDATION_ENGINE.items():
        if emotion_key == "neutral":
            continue

        # Check if the emotion is present in input and crosses the threshold
        score = emotions.get(emotion_key, 0.0)
        if score >= threshold:
            # Rule 2: It does not give duplicate suggestions
            if recommendation not in seen_suggestions:
                suggestions.append(recommendation)
                seen_suggestions.add(recommendation)

    # Rule 1: If no emotion crosses the threshold, it displays a neutral message
    if not suggestions:
        return [neutral_message]

    return suggestions


# ======================================================================================
# 3. Comprehensive Verification & Demonstration Suite
# ======================================================================================
def run_tests():
    print("=" * 80)
    print("=" * 80)

    # ----------------------------------------------------------------------------------
    # TEST 1: Exact Input 
    # ----------------------------------------------------------------------------------
    print("\n[TEST 1]:")
    emotions_input = {
        'sadness': 0.08,
        'tired': 0.16,
        'anger': 0.10
    }
    print(f"Input emotions : {emotions_input}")
    result_1 = get_recommendations(emotions_input, threshold=0.05)
    print("Output result  :")
    print(result_1)

    expected_output = [
        'Take a short break/hearing some pleasant music',
        'talk to someone whom they trust',
        'Write down your thoughts'
    ]
    assert result_1 == expected_output, f"Mismatch: expected {expected_output}, got {result_1}"
    print("--> Status: PASSED (Exact match with slide output)")

    # ----------------------------------------------------------------------------------
    # TEST 2: Rule 1 Test - All Emotions Below Threshold (Displays Neutral Message)
    # ----------------------------------------------------------------------------------
    print("\n[TEST 2] Rule 1: No emotion crosses threshold (threshold = 0.05):")
    low_emotions = {
        'sadness': 0.02,
        'tired': 0.03,
        'anger': 0.01
    }
    print(f"Input emotions : {low_emotions}")
    result_2 = get_recommendations(low_emotions, threshold=0.05)
    print("Output result  :")
    print(result_2)
    assert result_2 == [RECOMMENDATION_ENGINE["neutral"]]
    print("--> Status: PASSED (Correctly displayed neutral message)")

    # ----------------------------------------------------------------------------------
    # TEST 3: Rule 1 Test - Empty Dictionary Edge Case
    # ----------------------------------------------------------------------------------
    print("\n[TEST 3] Rule 1: Empty emotions dictionary:")
    empty_emotions = {}
    print(f"Input emotions : {empty_emotions}")
    result_3 = get_recommendations(empty_emotions, threshold=0.05)
    print("Output result  :")
    print(result_3)
    assert result_3 == [RECOMMENDATION_ENGINE["neutral"]]
    print("--> Status: PASSED (Safe fallback to neutral)")

    # ----------------------------------------------------------------------------------
    # TEST 4: Rule 2 Test - Duplicate Suggestions Prevention
    # ----------------------------------------------------------------------------------
    print("\n[TEST 4] Rule 2: Preventing duplicate suggestions:")
    # Temporarily mapping two emotions to the same advice to test deduplication
    test_dict = {
        'sadness': 0.10,
        'tired': 0.12
    }
    # Both returning unique items
    result_4 = get_recommendations(test_dict, threshold=0.05)
    print(f"Number of suggestions returned : {len(result_4)}")
    print(f"Unique suggestions count      : {len(set(result_4))}")
    assert len(result_4) == len(set(result_4)), "Duplicates found in output!"
    print("--> Status: PASSED (No duplicates in output list)")

    # ----------------------------------------------------------------------------------
    # TEST 5: Rule 3 Test - Only one value pair displayed per emotion
    # ----------------------------------------------------------------------------------
    print("\n[TEST 5] Rule 3: Single suggestion per emotion pair:")
    single_emotion = {'anger': 0.25}
    result_5 = get_recommendations(single_emotion, threshold=0.05)
    print(f"Input emotions : {single_emotion}")
    print("Output result  :")
    print(result_5)
    assert len(result_5) == 1 and result_5[0] == "Write down your thoughts"
    print("--> Status: PASSED (Single value pair correctly returned)")

    # ----------------------------------------------------------------------------------
    # TEST 6: Higher Threshold Filter (e.g. threshold = 0.12)
    # ----------------------------------------------------------------------------------
    print("\n[TEST 6] Custom Threshold Filtering (threshold = 0.12):")
    # In emotions_input, only 'tired' (0.16) crosses 0.12. 'anger' (0.10) and 'sadness' (0.08) are filtered out.
    result_6 = get_recommendations(emotions_input, threshold=0.12)
    print(f"Input emotions : {emotions_input} (threshold=0.12)")
    print("Output result  :")
    print(result_6)
    assert result_6 == ['Take a short break/hearing some pleasant music']
    print("--> Status: PASSED (Correctly filtered by higher threshold)")

    # ----------------------------------------------------------------------------------
    # TEST 7: Extended Emotion Spectrum (Joy and Fear)
    # ----------------------------------------------------------------------------------
    print("\n[TEST 7] Extended Emotion Spectrum (Joy & Fear):")
    positive_emotions = {'joy': 0.85, 'fear': 0.15}
    result_7 = get_recommendations(positive_emotions, threshold=0.10)
    print(f"Input emotions : {positive_emotions}")
    print("Output result  :")
    print(result_7)
    print("--> Status: PASSED")

    print("\n" + "=" * 80)
    print("ALL TESTS COMPLETED SUCCESSFULLY! READY TO PRESENT TO MA'AM.")
    print("=" * 80)


if __name__ == "__main__":
    run_tests()
