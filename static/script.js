const chatBox = document.getElementById("chat-box");

// ================= MESSAGE UI =================
function addMessage(text, type, emotion = null) {
    const msg = document.createElement("div");
    msg.classList.add("message", type);

    const content = document.createElement("div");
    content.textContent = text;
    msg.appendChild(content);

    if (emotion) {
        const emo = document.createElement("div");
        emo.classList.add("emotion", emotionClass(emotion));
        emo.textContent = "Emotion: " + emotion;
        msg.appendChild(emo);
    }

    chatBox.appendChild(msg);
    chatBox.scrollTop = chatBox.scrollHeight;
}

// ================= EMOTION COLOR =================
function emotionClass(emotion) {
    if (["joy", "love", "surprise"].includes(emotion)) return "positive";
    if (["anger", "sadness", "fear", "disgust"].includes(emotion)) return "negative";
    return "neutral";
}

// ================= TYPING EFFECT =================
function typeMessage(text, callback) {
    let i = 0;
    const speed = 25;

    const msg = document.createElement("div");
    msg.classList.add("message", "bot");

    const content = document.createElement("div");
    content.style.whiteSpace = "pre-wrap"; // ✅ fix spacing
    msg.appendChild(content);

    chatBox.appendChild(msg);

    function typing() {
        if (i < text.length) {
            content.textContent += text[i]; // ✅ preserves spaces
            i++;
            chatBox.scrollTop = chatBox.scrollHeight;
            setTimeout(typing, speed);
        } else {
            if (callback) callback(msg);
        }
    }

    typing();
}

// ================= BACKGROUND SYSTEM =================
function changeBackground(scene) {
    const body = document.body;

    let sceneMap = {
        "start": "start.jpg",
        "troll_bridge": "troll_bridge.jpg",

        "mirror_intro_pos": "mirror.jpg",
        "mirror_intro_neg": "mirror.jpg",
        "mirror_intro_neu": "mirror.jpg",

        "king_intro_pos": "king.jpg",
        "king_intro_neu": "king.jpg",

        "game_over": "game_over.jpg",

        "ending_good": "ending_good.jpg",
        "ending_bad": "ending_bad.jpg",
        "ending_neutral": "ending_neutral.jpg"
    };

    const img = sceneMap[scene] || "start.jpg";

    // Smooth transition
    body.style.transition = "background 1s ease-in-out";
    body.style.background = `url('/static/scenes/${img}') no-repeat center center/cover`;
}

// ================= SEND ACTION =================
async function sendAction() {
    const input = document.getElementById("user-input");
    const text = input.value.trim();

    if (!text) return;

    addMessage(text, "user");

    input.value = "";

    try {
        const response = await fetch("/play_turn", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ action: text })
        });

        const data = await response.json();

        // 🔥 Change background based on scene
        if (data.scene) {
            changeBackground(data.scene);
        }

        // 🔥 Show story with typing effect
        typeMessage(data.new_story_text, (msg) => {
            const emo = document.createElement("div");
            emo.classList.add("emotion", emotionClass(data.emotion));
            emo.textContent = "Emotion: " + data.emotion;
            msg.appendChild(emo);
        });

    } catch (error) {
        console.error("Error:", error);
    }
}

// ================= RESTART =================
function restartGame() {
    fetch("/play_turn", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ action: "restart" })
    })
    .then(res => res.json())
    .then(data => {
        chatBox.innerHTML = "";

        changeBackground("start"); // reset background

        typeMessage(data.new_story_text);
    });
}

// ================= ENTER KEY =================
document.getElementById("user-input").addEventListener("keypress", function (e) {
    if (e.key === "Enter") {
        sendAction();
    }
});

// ================= INITIAL LOAD =================
window.onload = () => {
    changeBackground("start");

    typeMessage("You stand at the edge of the Blighted Realm... What is your purpose?");
};