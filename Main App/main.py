import streamlit as st
import os
import time
import pandas as pd
from services.auth.login_wall import render_login_wall
from services.state.session_defaults import initial_session_defaults
from services.config.workout_config import EXERCISE_OPTIONS
from services.ui.style_loader import load_css, inject_local_font, inject_webrtc_styles
from services.persistence.exercise_repository import init_db
from streamlit_webrtc import webrtc_streamer, WebRtcMode
from services.vision.exercise_video_processor import VideoProcessorClass
from services.tracking.metrics import sync_metrics_update
from services.tracking.analytics import (
    estimate_calories,
    build_workout_summary,
    build_exercise_breakdown,
    build_daily_trend,
)
from services.persistence.exercise_repository import get_users_exercises
from groq import Groq
from services.coaching.llm import LLMCoach
from services.coaching.tts import TextToSpeech
from services.coaching.voice_pipeline import VoicePipeline, autoplay_audio

_APP_DIR = os.path.dirname(os.path.abspath(__file__))

  
def main():
    st.set_page_config(
        page_icon="🏋️‍♀️",
        page_title="AI Gym Coach by Pranav Kharad",
        initial_sidebar_state="expanded",
        layout="centered"
    )

    load_css(os.path.join(_APP_DIR, "static", "style.css"))
    inject_local_font(os.path.join(_APP_DIR, "static", "AdobeClean.otf"), "AdobeClean")

    init_db()

    if not render_login_wall():
        return 

    initial_session_defaults()

    if "voice_pipeline" not in st.session_state:
        api_key = os.environ.get("GROQ_API_KEY", "")

        if not api_key:
            try:
                if "GROQ_API_KEY" in st.secrets:
                    api_key = st.secrets["GROQ_API_KEY"]
            except Exception:
                api_key = ""

        if api_key:
            try:
                groq_client = Groq(api_key=api_key)
                llm_coach = LLMCoach(groq_client)
                tts = TextToSpeech()
                st.session_state.voice_pipeline = VoicePipeline(llm_coach, tts)
            except Exception:
                st.session_state.voice_pipeline = None
        else:
            st.session_state.voice_pipeline = None

    workout_started = st.session_state.get("workout_started", False)
    
    with st.sidebar:
        st.title("🏋️‍♂️ AI Gym Coach by Pranav Kharad")

        if st.session_state.username:
            st.caption(f"👤 Logged in as **{st.session_state.username}**")
            if st.button("Switch User", key="switch_user_button", width="stretch"):
                for k in ("user_id", "username", "workout_started", "audio_to_play", "coach_feedback"):
                    st.session_state.pop(k, None)
                st.rerun()

        if st.session_state.get("voice_pipeline") is None:
            st.caption("ℹ️ Add `GROQ_API_KEY` to enable AI voice coaching.")

        st.divider()

        st.subheader("Workout Plan")

        if not workout_started:
            plan_exercise = st.selectbox("Exercise", options=EXERCISE_OPTIONS, key="plan_exercise")

            plan_sets = st.number_input("Sets", min_value=0, max_value=50, key="plan_sets", step=1)

            plan_reps = st.number_input("Reps per Set", min_value=0, max_value=50, key="plan_reps", step=1)

            st.markdown("")

            start_session_button = st.button("Start Workout", width="stretch", key="start_session_button")

            if start_session_button:
                st.session_state.exercise_type = plan_exercise
                st.session_state.target_sets = int(plan_sets)
                st.session_state.reps_per_set = int(plan_reps)
                st.session_state.reps = 0
                st.session_state.workout_started = True
                st.session_state.set_cycle_started_at = time.time()
                st.session_state.last_saved_sets_completed = 0

                if st.session_state.voice_pipeline:
                    result = st.session_state.voice_pipeline.process_event(
                        event="workout_started",
                        exercise=plan_exercise,
                        metrics={}
                    )
                    
                    if result:
                        st.session_state.audio_to_play, st.session_state.coach_feedback = result

                st.session_state.last_notified_sets_completed = 0
                st.session_state.last_notified_workout_complete = False
                st.session_state.workout_completed = False
                st.rerun()
        else:
            exercise = st.session_state.get("exercise_type")
            sets = st.session_state.get("target_sets")
            reps = st.session_state.get("reps_per_set")

            st.info(f"**{exercise}** -- {sets} Sets / {reps} Reps")

            end_session_button = st.button("End Workout", key="end_session_button", width="stretch")

            if end_session_button:
                st.session_state.workout_started = False
                
                if st.session_state.voice_pipeline:
                    result = st.session_state.voice_pipeline.process_event(
                        event="workout_completed",
                        exercise=exercise,
                        metrics={}
                    )
                    if result:
                        st.session_state.audio_to_play, st.session_state.coach_feedback = result

                st.rerun()

        if workout_started:
            st.divider()

            exercise = st.session_state.get("exercise_type")
            total_reps = st.session_state.get("reps")
            current_set_reps = st.session_state.get("current_set_reps")
            reps_per_set = st.session_state.get("reps_per_set")
            sets_completed = st.session_state.get("sets_completed")
            target_sets = st.session_state.get("target_sets")

            st.subheader("Progress")

            total_target_reps = target_sets * reps_per_set if target_sets and reps_per_set else 0
            if total_target_reps > 0:
                progress_ratio = min(1.0, (total_reps or 0) / total_target_reps)
                st.progress(progress_ratio, text=f"Session Goal: {total_reps} / {total_target_reps} reps")

            st.metric("Total Reps", f"{total_reps}")
            st.metric("Current Set Reps", f"{current_set_reps} / {reps_per_set}")
            st.metric("Sets Completed", f"{sets_completed} / {target_sets}")

            st.divider()

            if exercise == "Squats":
                st.subheader("Squat Metrics")
                st.metric("Knee Angle", f"{st.session_state.knee_angle}°")
                st.metric("Back Angle", f"{st.session_state.back_angle}°")
                st.metric("Depth Status", st.session_state.depth_status)

            elif exercise == "Push-ups":
                st.subheader("Push-up Metrics")
                st.metric("Elbow Angle", f"{st.session_state.elbow_angle}°")
                st.metric("Body Alignment", st.session_state.body_alignment)
                st.metric("Hip Position", st.session_state.hip_status)

            elif exercise == "Biceps Curls (Dumbbell)":
                st.subheader("Curl Metrics")
                st.metric("Elbow Angle", f"{st.session_state.elbow_angle}°")
                st.metric("Shoulder Stability", st.session_state.shoulder_status)
                st.metric("Swing Detection", st.session_state.swing_status)

            elif exercise == "Shoulder Press":
                st.subheader("Shoulder Press Metrics")
                st.metric("Elbow Angle", f"{st.session_state.elbow_angle}°")
                st.metric("Arm Extension", st.session_state.extension_status)
                st.metric("Back Arch", st.session_state.back_arch_status)

            elif exercise == "Lunges":
                st.subheader("Lunge Metrics")
                st.metric("Front Knee Angle", f"{st.session_state.front_knee_angle}°")
                st.metric("Torso Angle", f"{st.session_state.torso_angle}°")
                st.metric("Balance Status", st.session_state.balance_status)

    st.title("AI Gym Coach by Pranav Kharad")
    st.markdown("#### Real-time pose detection with proactive AI voice coaching")
 
    audio_bytes = st.session_state.pop("audio_to_play", None)
    if audio_bytes:
        autoplay_audio(audio_bytes)

    if st.session_state.get("coach_feedback"):
        st.markdown("")
        st.success(f"🤖 **Coach:** {st.session_state.coach_feedback}")

    if not workout_started:
        st.markdown(
            """
            <div style="
                border: 10px dashed #444;
                border-radius: 0px;
                padding: 48px 32px;
                text-align: center;
                color: #888;
                margin-top: 32px;
                margin-bottom: 32px;
            ">
                <h2 style="color:#ccc; margin-bottom:8px;">👈 Set your workout plan</h2>
                <p style="font-size:1.05rem;">
                    Choose your exercise, sets and reps in the sidebar,<br>
                    then click <strong>Start Workout</strong> to activate the camera and AI coach.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        context = webrtc_streamer(
            key="exercise-analysis",
            mode=WebRtcMode.SENDRECV,
            video_processor_factory=VideoProcessorClass,
            rtc_configuration={"iceServers": [{"urls": ["stun:stun.l.google.com:19302"]}]},
            media_stream_constraints={
                "video": True,
                "audio": False
            },
            async_processing=True
        )

        sync_metrics_update(context)

        if context.state.playing:
            time.sleep(0.25)
            st.rerun()

        inject_webrtc_styles()

    st.divider()

    st.markdown("#### Progress Analytics & Workout History")

    user_id = st.session_state.get("user_id", 0)

    if isinstance(user_id, int):
        history_rows = get_users_exercises(user_id)

        arr = [
            {
                "Exercise": row["exercise_name"],
                "Reps": row["reps"],
                "Sets": row["sets"],
                "Time (sec)": row["time"],
                "Est. Calories": estimate_calories(row["exercise_name"], row["reps"]),
                "Date": row["created_at"],
            }
            for row in history_rows
        ]

        df = pd.DataFrame(arr)

        if not df.empty:
            df["Date"] = pd.to_datetime(df["Date"]).dt.date
            agg_df = (
                df.groupby(["Exercise", "Date"], as_index=False)
                .agg(
                    {
                        "Reps": "sum",
                        "Sets": "sum",
                        "Time (sec)": "sum",
                        "Est. Calories": "sum",
                    }
                )
                .sort_values("Date", ascending=False)
            )
            agg_df["Est. Calories"] = agg_df["Est. Calories"].round(1)

            summary = build_workout_summary(agg_df)

            k1, k2, k3, k4 = st.columns(4)
            k1.metric("Total Reps", f"{summary['total_reps']}")
            k2.metric("Total Sets", f"{summary['total_sets']}")
            k3.metric("Est. Calories", f"{summary['estimated_calories']} kcal")
            k4.metric("Active Streak", f"{summary['streak_days']} day(s)")

            tab_overview, tab_log = st.tabs(["Overview & Charts", "History Log"])

            with tab_overview:
                c_left, c_right = st.columns(2)
                with c_left:
                    st.markdown("**Reps by Exercise**")
                    st.bar_chart(build_exercise_breakdown(agg_df))
                with c_right:
                    st.markdown("**Daily Reps Trend**")
                    st.line_chart(build_daily_trend(agg_df))

            with tab_log:
                filter_options = ["All Exercises"] + sorted(agg_df["Exercise"].unique().tolist())
                selected_filter = st.selectbox("Filter by Exercise", options=filter_options, key="history_filter")

                filtered_df = (
                    agg_df if selected_filter == "All Exercises"
                    else agg_df[agg_df["Exercise"] == selected_filter]
                ).reset_index(drop=True)
                filtered_df.index += 1

                st.table(filtered_df, border="horizontal")

                csv_data = filtered_df.to_csv(index=False).encode("utf-8")
                st.download_button(
                    label="Export History as CSV",
                    data=csv_data,
                    file_name="workout_history.csv",
                    mime="text/csv",
                    key="export_csv_button",
                )
        else:
            st.info("No workout history found yet. Complete a set to unlock your analytics and streak!")


if __name__ == "__main__":
    main()
    