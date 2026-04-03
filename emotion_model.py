from transformers import pipeline

# Load model ONCE (important)
emotion_pipeline = pipeline(
    "text-classification",
    model="bhadresh-savani/distilbert-base-uncased-emotion"
)

def detect_emotion(text):
    result = emotion_pipeline(text)[0]
    return result["label"]