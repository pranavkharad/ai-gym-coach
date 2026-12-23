# AI Gym Coach by Pranav Kharad

A real-time AI-powered gym trainer built with **Streamlit**, **MediaPipe Pose**, **OpenCV**, **Groq LLM**, and **gTTS**. It watches your workout through your webcam, counts reps, analyzes posture angles, delivers proactive voice coaching cues, and tracks your progress with interactive analytics.

## Features

- **Real-Time Pose Detection & Rep Counting** for 5 exercises:
  - Squats (knee angle, back angle, depth status)
  - Push-ups (elbow angle, body alignment, hip position)
  - Biceps Curls (Dumbbell) (elbow angle, shoulder stability, swing detection)
  - Shoulder Press (elbow angle, arm extension, back arch)
  - Lunges (front knee angle, torso angle, balance status)
- **Proactive AI Voice Coaching** powered by Groq (`openai/gpt-oss-20b` with fallback to `openai/gpt-oss-120b`) and text-to-speech (`gTTS`).
- **Live Session Goal Tracking** with a real-time progress bar toward target sets and reps.
- **Progress Analytics Dashboard** featuring KPI cards (total reps, total sets, estimated calories burned, active streak), reps-by-exercise bar chart, daily reps trend chart, exercise filter, and CSV export.
- **Multi-User SQLite Persistence** with quick user switching.
- **Showcase Landing Page** included under [`LandingPage/`](./LandingPage/).

## Project Structure

```text
ai-gym-coach/
├── .python-version              # Pinned Python 3.11 for Streamlit Cloud
├── packages.txt                 # System packages (OpenCV / GLib)
├── requirements.txt             # Python dependencies
├── LandingPage/                 # Static HTML/CSS showcase landing page
└── Main App/
    ├── main.py                  # Streamlit application entrypoint
    ├── core/                    # Base exercise interface
    ├── detectors/               # Exercise-specific pose detectors
    ├── ml_models/               # MediaPipe pose landmarker model
    ├── services/
    │   ├── auth/                # Username login wall
    │   ├── coaching/            # Groq LLM, gTTS & voice pipeline
    │   ├── config/              # Exercise config & AI coach prompt
    │   ├── persistence/         # SQLite workout repository
    │   ├── state/               # Streamlit session defaults
    │   ├── tracking/            # Live metric sync & workout analytics
    │   ├── ui/                  # CSS & WebRTC style loader
    │   └── vision/              # WebRTC video processor
    └── static/                  # Custom styles & font
```

## Run Locally

```bash
cd "Main App"
python3 -m venv .venv
source .venv/bin/activate
pip install -r ../requirements.txt
export GROQ_API_KEY="your_groq_api_key"
streamlit run main.py
```

## Deploy on Streamlit Community Cloud

1. Open [share.streamlit.io](https://share.streamlit.io/) and sign in with GitHub.
2. Click **Create app** and select repository **`pranavkharad/ai-gym-coach`**, branch **`main`**.
3. Set **Main file path** to:
   ```text
   Main App/main.py
   ```
4. Under **Advanced settings → Secrets**, add:
   ```toml
   GROQ_API_KEY = "your_groq_api_key"
   ```
5. Click **Deploy**.

> The app works without `GROQ_API_KEY` too (pose detection, rep counting, and analytics all run), and enables live AI voice coaching once the key is added. The MediaPipe `pose_landmarker_full.task` model is automatically downloaded from Google Storage on first run if not already present locally.

## Author

**Pranav Kharad**
- GitHub: [github.com/pranavkharad](https://github.com/pranavkharad)
- Email: [kharadpranav@gmail.com](mailto:kharadpranav@gmail.com)
