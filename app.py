from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from emotion_model import detect_emotion

app = Flask(__name__, template_folder="templates", static_folder="static")
CORS(app)

# ================= STORY =================
story_data = {
    "start": {
        "text": "You stand at the edge of the Blighted Realm... What is your purpose?",
        "if_positive": "troll_bridge",
        "if_negative": "troll_bridge",
        "if_neutral": "troll_bridge"
    },

    "troll_bridge": {
        "text": "A giant troll blocks your path. What do you do?",
        "if_positive": "mirror_intro_pos",
        "if_negative": "mirror_intro_neg",
        "if_neutral": "mirror_intro_neu"
    },

    "mirror_intro_pos": {
        "text": "You calm the troll and reach a magical mirror. How do you react?",
        "if_positive": "king_intro_pos",
        "if_negative": "game_over",
        "if_neutral": "king_intro_neu"
    },

    "mirror_intro_neg": {
        "text": "You anger the troll but survive. A mirror appears. What now?",
        "if_positive": "king_intro_pos",
        "if_negative": "game_over",
        "if_neutral": "king_intro_neu"
    },

    "mirror_intro_neu": {
        "text": "You pass cautiously. A mirror blocks your way. What now?",
        "if_positive": "king_intro_pos",
        "if_negative": "game_over",
        "if_neutral": "king_intro_neu"
    },

    "game_over": {
        "text": "You fall into darkness. GAME OVER. Type 'restart'.",
        "if_positive": "start",
        "if_negative": "start",
        "if_neutral": "start"
    },

    "king_intro_pos": {
        "text": "You face the king. What is your judgment?",
        "if_positive": "ending_good",
        "if_negative": "ending_bad",
        "if_neutral": "ending_neutral"
    },

    "king_intro_neu": {
        "text": "You feel uncertain before the king. Decide.",
        "if_positive": "ending_good",
        "if_negative": "ending_bad",
        "if_neutral": "ending_neutral"
    },

    "ending_good": {
        "text": "You save the realm. YOU WIN! Type 'restart'.",
        "if_positive": "start",
        "if_negative": "start",
        "if_neutral": "start"
    },

    "ending_bad": {
        "text": "You become the tyrant. DARK ENDING. Type 'restart'.",
        "if_positive": "start",
        "if_negative": "start",
        "if_neutral": "start"
    },

    "ending_neutral": {
        "text": "You walk away free. NEUTRAL ENDING. Type 'restart'.",
        "if_positive": "start",
        "if_negative": "start",
        "if_neutral": "start"
    }
}

current_scene = "start"

# ================= EMOTION MAPPING =================
def map_emotion(emotion):
    if emotion in ["joy", "love", "surprise"]:
        return "positive"
    elif emotion in ["anger", "sadness", "fear", "disgust"]:
        return "negative"
    return "neutral"

# ================= ROUTES =================
@app.route('/')
def home():
    return render_template("index.html")

@app.route('/play_turn', methods=['POST'])
def play_turn():
    global current_scene

    data = request.get_json()
    user_text = data.get("action", "").strip().lower()

    if user_text == "restart":
        current_scene = "start"
        return jsonify({
            "new_story_text": story_data[current_scene]["text"],
            "emotion": "none",
            "scene": current_scene
        })

    emotion = detect_emotion(user_text)
    sentiment = map_emotion(emotion)

    scene_info = story_data[current_scene]

    if sentiment == "positive":
        next_scene = scene_info["if_positive"]
    elif sentiment == "negative":
        next_scene = scene_info["if_negative"]
    else:
        next_scene = scene_info["if_neutral"]

    current_scene = next_scene

    return jsonify({
        "new_story_text": story_data[current_scene]["text"],
        "emotion": emotion,
        "scene": current_scene   # 🔥 IMPORTANT
    })

import os

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)