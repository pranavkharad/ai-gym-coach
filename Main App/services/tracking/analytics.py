from datetime import date, timedelta
import pandas as pd

CALORIES_PER_REP = {
    "Squats": 0.32,
    "Push-ups": 0.29,
    "Biceps Curls (Dumbbell)": 0.14,
    "Shoulder Press": 0.22,
    "Lunges": 0.30,
}

DEFAULT_CALORIES_PER_REP = 0.20


def estimate_calories(exercise_name: str, reps: int) -> float:
    per_rep = CALORIES_PER_REP.get(exercise_name, DEFAULT_CALORIES_PER_REP)
    return round(max(0, reps) * per_rep, 1)


def compute_streak(dates) -> int:
    unique_days = sorted({d for d in dates if isinstance(d, date)}, reverse=True)
    if not unique_days:
        return 0

    today = date.today()
    if unique_days[0] < today - timedelta(days=1):
        return 0

    streak = 1
    for i in range(1, len(unique_days)):
        if unique_days[i - 1] - unique_days[i] == timedelta(days=1):
            streak += 1
        else:
            break
    return streak


def build_workout_summary(df: pd.DataFrame) -> dict:
    if df.empty:
        return {
            "total_reps": 0,
            "total_sets": 0,
            "total_time_sec": 0,
            "estimated_calories": 0.0,
            "active_days": 0,
            "streak_days": 0,
        }

    total_reps = int(df["Reps"].sum())
    total_sets = int(df["Sets"].sum())
    total_time_sec = int(round(df["Time (sec)"].sum()))
    estimated_calories = round(float(df["Est. Calories"].sum()), 1)
    active_days = int(df["Date"].nunique())
    streak_days = compute_streak(df["Date"].tolist())

    return {
        "total_reps": total_reps,
        "total_sets": total_sets,
        "total_time_sec": total_time_sec,
        "estimated_calories": estimated_calories,
        "active_days": active_days,
        "streak_days": streak_days,
    }


def build_exercise_breakdown(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=["Reps"]).set_index(pd.Index([], name="Exercise"))
    return df.groupby("Exercise")[["Reps"]].sum().sort_values("Reps", ascending=False)


def build_daily_trend(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=["Reps"]).set_index(pd.Index([], name="Date"))
    daily = df.groupby("Date")[["Reps"]].sum().sort_index()
    return daily
