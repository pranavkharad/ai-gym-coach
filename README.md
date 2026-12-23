# AI Gym Coach by Pranav Kharad

[![Live App](https://img.shields.io/badge/Live%20App-Streamlit%20Cloud-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](https://ai-gym-coach-pranavkharad.streamlit.app/)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![MediaPipe](https://img.shields.io/badge/MediaPipe-Pose%20Landmarker-0097A7?style=flat-square)](https://ai.google.dev/edge/mediapipe/solutions/guide)
[![OpenCV](https://img.shields.io/badge/OpenCV-Computer%20Vision-5C3EE8?style=flat-square&logo=opencv&logoColor=white)](https://opencv.org/)
[![Groq](https://img.shields.io/badge/Groq-openai%2Fgpt--oss--20b-F55036?style=flat-square)](https://console.groq.com/)

A real-time AI-powered gym trainer built with **Streamlit**, **MediaPipe Pose**, **OpenCV**, **Groq LLM**, and **gTTS**. It watches your workout live through your webcam, counts reps, analyzes posture angles, delivers proactive voice coaching cues, and tracks your progress with an interactive dark-theme analytics dashboard.

**Live App:** [ai-gym-coach-pranavkharad.streamlit.app](https://ai-gym-coach-pranavkharad.streamlit.app/)

---

## Key Features

- **Real-Time Pose Detection & Rep Counting** powered by MediaPipe Pose Landmarker and `streamlit-webrtc`.
- **Proactive AI Voice Coaching** via Groq (`openai/gpt-oss-20b` with low reasoning effort for fast cues and automatic fallback to `openai/gpt-oss-120b`) plus `gTTS` audio playback.
- **Resilient Coaching Pipeline** with non-fatal error handling and single-play audio state so cues never loop during live tracking.
- **Live Session Goal Tracking** with a real-time progress bar toward target sets and reps.
- **Progress Analytics Dashboard** featuring KPI cards (Total Reps, Total Sets, Estimated Calories, Active Streak), Reps-by-Exercise bar chart, Daily Reps trend chart, exercise filter, and CSV export.
- **Multi-User SQLite Persistence** with same-day exercise aggregation and one-click user switching.
- **Dark-Theme UI** configured via [`.streamlit/config.toml`](./.streamlit/config.toml) with custom high-contrast styling.
- **Showcase Landing Page** included under [`LandingPage/`](./LandingPage/).

---

## Supported Exercises & Form Metrics

| Exercise | Tracked Metrics |
| --- | --- |
| **Squats** | Knee Angle, Back Angle, Depth Status |
| **Push-ups** | Elbow Angle, Body Alignment, Hip Position |
| **Biceps Curls (Dumbbell)** | Elbow Angle, Shoulder Stability, Swing Detection |
| **Shoulder Press** | Elbow Angle, Arm Extension, Back Arch |
| **Lunges** | Front Knee Angle, Torso Angle, Balance Status |

---

## Tech Stack

| Layer | Technologies |
| --- | --- |
| **Frontend & Hosting** | Streamlit `1.54.0`, `streamlit-webrtc`, Streamlit Community Cloud |
| **Computer Vision** | MediaPipe Pose Landmarker (`>=0.10.15,<0.10.22`), OpenCV (`headless`), NumPy (`<2`) |
| **AI Voice Coaching** | Groq SDK (`openai/gpt-oss-20b`, fallback `openai/gpt-oss-120b`), gTTS |
| **Data & Persistence** | SQLite, pandas, PyArrow (`<26.0.0`) |
| **Landing Page** | HTML5, CSS3 |

---

## Project Structure

```text
ai-gym-coach/
├── .python-version              # Pinned Python 3.11 for Streamlit Cloud
├── .streamlit/
│   └── config.toml              # Dark theme configuration
├── packages.txt                 # System packages (OpenCV / GLib)
├── requirements.txt             # Python dependencies
├── LandingPage/                 # Static HTML/CSS showcase landing page
└── Main App/
    ├── main.py                  # Streamlit application entrypoint
    ├── core/                    # Base exercise interface
    ├── detectors/               # Exercise-specific pose detectors
    ├── ml_models/               # MediaPipe model directory (auto-downloaded)
    ├── services/
    │   ├── auth/                # Username login wall
    │   ├── coaching/            # Groq LLM, gTTS & voice pipeline
    │   ├── config/              # Exercise config & AI coach prompt
    │   ├── persistence/         # SQLite workout repository
    │   ├── state/               # Streamlit session defaults
    │   ├── tracking/            # Live metric sync & workout analytics
    │   ├── ui/                  # CSS & WebRTC style loader
    │   └── vision/              # WebRTC video processor
    └── static/                  # Custom dark theme styles & font
```

---

## Run Locally

```bash
cd "Main App"
python3 -m venv .venv
source .venv/bin/activate
pip install -r ../requirements.txt
export GROQ_API_KEY="your_groq_api_key"
streamlit run main.py
```

### Optional Environment Variables

| Variable | Description | Default |
| --- | --- | --- |
| `GROQ_API_KEY` | Enables live AI voice coaching cues (obtain free at [console.groq.com/keys](https://console.groq.com/keys)) | Disabled if unset |
| `GROQ_MODEL` | Override primary Groq model ID | `openai/gpt-oss-20b` |

---

## Deploy on Streamlit Community Cloud

1. Open [share.streamlit.io](https://share.streamlit.io/) and sign in with GitHub.
2. Click **Create app** and select repository **`pranavkharad/ai-gym-coach`**, branch **`main`**.
3. Set **Main file path** to `Main App/main.py` and select **Python 3.11** under **Advanced settings**.
4. Under **Secrets**, add:
   ```toml
   GROQ_API_KEY = "your_groq_api_key"
   ```
5. Click **Deploy**.

> **Notes:**
> - `requirements.txt`, `packages.txt`, and `.python-version` live at the repository root so Streamlit Community Cloud parses dependencies cleanly alongside `Main App/main.py`.
> - The MediaPipe `pose_landmarker_full.task` model is automatically downloaded from Google Storage on first run if not already present locally.

---

## Author

**Pranav Kharad**
- GitHub: [github.com/pranavkharad](https://github.com/pranavkharad)
- Email: [kharadpranav@gmail.com](mailto:kharadpranav@gmail.com)
