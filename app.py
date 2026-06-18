"""
BMI Health Tracker - a full-featured Streamlit app.

No API keys required. Uses synthetic/built-in data plus user-entered values.
History is persisted locally to a CSV file so progress survives reruns.
"""

import os
import datetime as dt

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="BMI Health Tracker",
    page_icon="🏃",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
HISTORY_FILE = os.path.join(DATA_DIR, "bmi_history.csv")

# WHO BMI categories: (low_inclusive, high_exclusive, label, color)
BMI_CATEGORIES = [
    (0.0, 18.5, "Underweight", "#3b82f6"),
    (18.5, 25.0, "Normal weight", "#22c55e"),
    (25.0, 30.0, "Overweight", "#f59e0b"),
    (30.0, 35.0, "Obesity (Class I)", "#ef4444"),
    (35.0, 40.0, "Obesity (Class II)", "#dc2626"),
    (40.0, float("inf"), "Obesity (Class III)", "#991b1b"),
]

# METs (metabolic equivalents) for common activities.
ACTIVITY_METS = dict([
    ("Walking (moderate, 5 km/h)", 3.5),
    ("Brisk walking (6.5 km/h)", 5.0),
    ("Jogging (8 km/h)", 8.0),
    ("Running (12 km/h)", 11.5),
    ("Cycling (leisure)", 6.0),
    ("Cycling (vigorous)", 10.0),
    ("Swimming (moderate)", 6.0),
    ("Yoga", 2.5),
    ("Strength training", 5.0),
    ("Dancing", 5.5),
    ("Hiking", 6.0),
    ("Jump rope", 11.0),
])

ACTIVITY_FACTORS = dict([
    ("Sedentary (little/no exercise)", 1.2),
    ("Lightly active (1-3 days/week)", 1.375),
    ("Moderately active (3-5 days/week)", 1.55),
    ("Very active (6-7 days/week)", 1.725),
    ("Extra active (physical job/2x training)", 1.9),
])


def calc_bmi(weight_kg, height_cm):
    """Body Mass Index = kg / m^2."""
    if height_cm <= 0:
        return 0.0
    height_m = height_cm / 100.0
    return weight_kg / (height_m ** 2)


def bmi_category(bmi):
    """Return (label, color) for a BMI value."""
    for low, high, label, color in BMI_CATEGORIES:
        if low <= bmi < high:
            return label, color
    return "Unknown", "#6b7280"


def healthy_weight_range(height_cm):
    """Weight range (kg) for a normal BMI (18.5-24.9)."""
    height_m = height_cm / 100.0
    return 18.5 * height_m ** 2, 24.9 * height_m ** 2


def bmr_mifflin(weight_kg, height_cm, age, sex):
    """Basal Metabolic Rate via Mifflin-St Jeor (kcal/day)."""
    base = 10 * weight_kg + 6.25 * height_cm - 5 * age
    return base + (5 if sex == "Male" else -161)


def calories_burned(met, weight_kg, minutes):
    """Approximate calories burned: MET * 3.5 * kg / 200 per minute."""
    return met * 3.5 * weight_kg / 200.0 * minutes


def load_history():
    cols = ["date", "weight_kg", "height_cm", "bmi", "category", "note"]
    if os.path.exists(HISTORY_FILE):
        try:
            df = pd.read_csv(HISTORY_FILE)
            df["date"] = pd.to_datetime(df["date"]).dt.date
            return df[cols]
        except Exception:
            pass
    return pd.DataFrame(columns=cols)


def save_history(df):
    os.makedirs(DATA_DIR, exist_ok=True)
    df.to_csv(HISTORY_FILE, index=False)


def seed_demo_data():
    """90 days of plausible synthetic weight data for demoing charts."""
    rng = np.random.default_rng(42)
    height = 172.0
    start = dt.date.today() - dt.timedelta(days=90)
    weight = 84.0
    rows = []
    for i in range(0, 91, 3):
        weight += rng.normal(-0.18, 0.45)
        d = start + dt.timedelta(days=i)
        bmi = calc_bmi(weight, height)
        rows.append(dict(
            date=d,
            weight_kg=round(weight, 1),
            height_cm=height,
            bmi=round(bmi, 1),
            category=bmi_category(bmi)[0],
            note="demo",
        ))
    return pd.DataFrame(rows)


if "history" not in st.session_state:
    st.session_state.history = load_history()


with st.sidebar:
    st.title("🏃 BMI Health Tracker")
    st.caption("Track your BMI, log progress, and plan healthy goals.")

    st.subheader("Your details")
    units = st.radio("Units", ["Metric (kg/cm)", "Imperial (lb/in)"], horizontal=True)

    if units.startswith("Metric"):
        weight = st.number_input("Weight (kg)", 20.0, 400.0, 75.0, 0.1)
        height = st.number_input("Height (cm)", 50.0, 250.0, 172.0, 0.5)
    else:
        weight_lb = st.number_input("Weight (lb)", 44.0, 880.0, 165.0, 0.5)
        height_in = st.number_input("Height (in)", 20.0, 100.0, 68.0, 0.5)
        weight = weight_lb * 0.45359237
        height = height_in * 2.54

    age = st.number_input("Age", 10, 120, 30, 1)
    sex = st.radio("Sex", ["Male", "Female"], horizontal=True)

    st.divider()
    st.caption(
        "ℹ️ BMI is a screening tool, not a diagnosis. It does not account for "
        "muscle mass, bone density, or body composition. Consult a healthcare "
        "professional for personal advice."
    )


bmi = calc_bmi(weight, height)
label, color = bmi_category(bmi)
low_w, high_w = healthy_weight_range(height)


tab_calc, tab_track, tab_plan, tab_explore = st.tabs(
    ["📊 Calculator", "📈 Tracker", "🎯 Goal Planner", "🔬 Explore BMI"]
)


with tab_calc:
    st.header("BMI Calculator")

    c1, c2, c3 = st.columns(3)
    c1.metric("Your BMI", "%.1f" % bmi)
    c2.metric("Category", label)
    c3.metric("Healthy weight range", "%.1f-%.1f kg" % (low_w, high_w))

    st.markdown(
        "<div style='padding:0.75rem 1rem;border-radius:8px;background:%s22;border-left:6px solid %s;font-size:1.05rem;'>Your BMI of <b>%.1f</b> falls in the <b>%s</b> range.</div>"
        % (color, color, bmi, label),
        unsafe_allow_html=True,
    )

    gauge = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=round(bmi, 1),
            number=dict(suffix=" BMI"),
            gauge=dict(
                axis=dict(range=[10, 45]),
                bar=dict(color=color),
                steps=[
                    dict(range=[10, 18.5], color="#3b82f6"),
                    dict(range=[18.5, 25], color="#22c55e"),
                    dict(range=[25, 30], color="#f59e0b"),
                    dict(range=[30, 35], color="#ef4444"),
                    dict(range=[35, 45], color="#991b1b"),
                ],
            ),
        )
    )
    gauge.update_layout(height=300, margin=dict(l=20, r=20, t=30, b=10))
    st.plotly_chart(gauge, use_container_width=True)

    if bmi >= 25:
        delta = weight - high_w
        msg = "Losing about **%.1f kg** would bring you into the normal range." % delta
    elif bmi < 18.5:
        delta = low_w - weight
        msg = "Gaining about **%.1f kg** would bring you into the normal range." % delta
    else:
        msg = "You're within the healthy weight range - nice work! 🎉"
    st.info(msg)

    st.divider()
    st.subheader("Metabolism and energy estimates")
    bmr = bmr_mifflin(weight, height, age, sex)
    act = st.selectbox("Daily activity level", list(ACTIVITY_FACTORS.keys()), index=2)
    tdee = bmr * ACTIVITY_FACTORS[act]
    m1, m2 = st.columns(2)
    m1.metric("BMR (resting kcal/day)", format(bmr, ",.0f"))
    m2.metric("TDEE (maintenance kcal/day)", format(tdee, ",.0f"))
    st.caption(
        "BMR uses the Mifflin-St Jeor equation. TDEE = BMR x activity factor - "
        "roughly the calories needed to maintain your current weight."
    )

    st.subheader("Calorie burn estimator")
    a1, a2 = st.columns(2)
    activity = a1.selectbox("Activity", list(ACTIVITY_METS.keys()))
    minutes = a2.slider("Duration (minutes)", 5, 180, 30, 5)
    burned = calories_burned(ACTIVITY_METS[activity], weight, minutes)
    st.success("≈ **%s kcal** burned doing %d min of %s." % (format(burned, ",.0f"), minutes, activity.lower()))


with tab_track:
    st.header("Progress Tracker")

    with st.form("log_form"):
        f1, f2, f3 = st.columns([1, 1, 2])
        log_date = f1.date_input("Date", dt.date.today())
        log_weight = f2.number_input("Weight (kg)", 20.0, 400.0, float(round(weight, 1)), 0.1)
        note = f3.text_input("Note (optional)", placeholder="e.g. after morning run")
        submitted = st.form_submit_button("➕ Add entry", use_container_width=True)

    if submitted:
        b = calc_bmi(log_weight, height)
        new_row = dict(
            date=log_date,
            weight_kg=round(log_weight, 1),
            height_cm=round(height, 1),
            bmi=round(b, 1),
            category=bmi_category(b)[0],
            note=note,
        )
        df = st.session_state.history
        df = df[df["date"] != log_date]
        df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
        df = df.sort_values("date").reset_index(drop=True)
        st.session_state.history = df
        save_history(df)
        st.success("Logged %.1f kg on %s (BMI %.1f)." % (log_weight, log_date, b))

    cc1, cc2, cc3 = st.columns(3)
    if cc1.button("🌱 Load demo data", use_container_width=True):
        st.session_state.history = seed_demo_data()
        save_history(st.session_state.history)
        st.rerun()
    if cc2.button("🧹 Clear history", use_container_width=True):
        st.session_state.history = load_history().iloc[0:0]
        save_history(st.session_state.history)
        st.rerun()

    df = st.session_state.history.copy()

    if df.empty:
        st.info("No entries yet. Add one above, or load demo data to explore the charts.")
    else:
        df = df.sort_values("date")
        latest = df.iloc[-1]
        first = df.iloc[0]
        delta_weight = latest["weight_kg"] - first["weight_kg"]
        delta_bmi = latest["bmi"] - first["bmi"]

        cc3.download_button(
            "⬇️ Export CSV",
            df.to_csv(index=False).encode(),
            "bmi_history.csv",
            "text/csv",
            use_container_width=True,
        )

        s1, s2, s3, s4 = st.columns(4)
        s1.metric("Latest weight", "%.1f kg" % latest["weight_kg"], "%+.1f kg" % delta_weight)
        s2.metric("Latest BMI", "%.1f" % latest["bmi"], "%+.1f" % delta_bmi)
        s3.metric("Entries", len(df))
        s4.metric("Tracking since", str(first["date"]))

        fig = go.Figure()
        fig.add_hrect(
            y0=low_w, y1=high_w, fillcolor="#22c55e", opacity=0.12,
            line_width=0, annotation_text="Healthy range", annotation_position="top left",
        )
        fig.add_trace(go.Scatter(
            x=df["date"], y=df["weight_kg"], mode="lines+markers",
            name="Weight (kg)", line=dict(color="#2563eb", width=2),
        ))
        if len(df) >= 5:
            df["roll"] = df["weight_kg"].rolling(5, min_periods=1).mean()
            fig.add_trace(go.Scatter(
                x=df["date"], y=df["roll"], mode="lines", name="5-pt average",
                line=dict(color="#f59e0b", width=2, dash="dash"),
            ))
        fig.update_layout(
            height=380, margin=dict(l=20, r=20, t=30, b=20),
            yaxis_title="Weight (kg)", legend=dict(orientation="h", y=1.1),
        )
        st.plotly_chart(fig, use_container_width=True)

        bmi_fig = px.line(df, x="date", y="bmi", markers=True, title="BMI over time")
        bmi_fig.update_traces(line=dict(color="#7c3aed", width=2))
        for low, high, lbl, col in BMI_CATEGORIES[:5]:
            bmi_fig.add_hline(y=high, line_dash="dot", line_color=col, opacity=0.4)
        bmi_fig.update_layout(height=320, margin=dict(l=20, r=20, t=40, b=20))
        st.plotly_chart(bmi_fig, use_container_width=True)

        with st.expander("📋 View raw data"):
            st.dataframe(df.drop(columns=["roll"], errors="ignore"), use_container_width=True)


with tab_plan:
    st.header("Goal Planner")
    st.write("Set a target weight and timeline to get a realistic daily calorie plan.")

    g1, g2 = st.columns(2)
    target_weight = g1.number_input(
        "Target weight (kg)", 30.0, 300.0,
        float(round(max(low_w, min(weight, high_w)), 1)), 0.5,
    )
    weeks = g2.slider("Timeline (weeks)", 1, 52, 12)

    diff = target_weight - weight
    total_kcal = diff * 7700
    daily_kcal = total_kcal / (weeks * 7)

    bmr = bmr_mifflin(weight, height, age, sex)
    act = st.selectbox("Activity level", list(ACTIVITY_FACTORS.keys()), index=2, key="plan_act")
    tdee = bmr * ACTIVITY_FACTORS[act]
    target_intake = tdee + daily_kcal

    target_bmi = calc_bmi(target_weight, height)
    tlabel, tcolor = bmi_category(target_bmi)
    weekly_rate = diff / weeks

    p1, p2, p3 = st.columns(3)
    p1.metric("Weight change", "%+.1f kg" % diff)
    p2.metric("Target BMI", "%.1f" % target_bmi, tlabel)
    p3.metric("Weekly rate", "%+.2f kg/wk" % weekly_rate)

    st.markdown(
        "<div style='padding:0.75rem 1rem;border-radius:8px;background:%s22;border-left:6px solid %s;'>At your target weight of <b>%.1f kg</b>, your BMI would be <b>%.1f</b> (<b>%s</b>).</div>"
        % (tcolor, tcolor, target_weight, target_bmi, tlabel),
        unsafe_allow_html=True,
    )

    st.subheader("Suggested daily calorie target")
    st.metric(
        "Daily intake",
        "%s kcal" % format(target_intake, ",.0f"),
        "%s vs maintenance" % format(daily_kcal, "+,.0f"),
    )

    if abs(weekly_rate) > 1.0:
        st.warning(
            "A rate of %.2f kg/week is aggressive. Guidelines generally recommend 0.25-1.0 kg/week. Consider extending your timeline."
            % abs(weekly_rate)
        )
    elif abs(weekly_rate) < 0.05:
        st.info("This is essentially a maintenance plan - your target is close to current weight.")
    else:
        st.success("This is a sustainable, healthy rate of change. 👍")

    if target_intake < (1500 if sex == "Male" else 1200):
        st.error(
            "⚠️ The suggested intake is below commonly recommended minimums (%s kcal/day). Slow your timeline and consult a professional before restricting this much."
            % ("1500" if sex == "Male" else "1200")
        )

    proj_dates = [dt.date.today() + dt.timedelta(weeks=w) for w in range(weeks + 1)]
    proj_weights = [weight + weekly_rate * w for w in range(weeks + 1)]
    proj_df = pd.DataFrame(dict(date=proj_dates, projected_weight=proj_weights))
    proj_fig = px.line(proj_df, x="date", y="projected_weight", markers=True, title="Projected weight trajectory")
    proj_fig.add_hrect(y0=low_w, y1=high_w, fillcolor="#22c55e", opacity=0.12, line_width=0)
    proj_fig.add_hline(y=target_weight, line_dash="dash", line_color="#ef4444", annotation_text="Target")
    proj_fig.update_traces(line=dict(color="#2563eb", width=2))
    proj_fig.update_layout(height=340, margin=dict(l=20, r=20, t=40, b=20))
    st.plotly_chart(proj_fig, use_container_width=True)


with tab_explore:
    st.header("Explore BMI")
    st.write(
        "Understand how BMI is calculated and how the categories map across "
        "the full range of heights and weights."
    )

    st.subheader("BMI categories (WHO)")
    cat_rows = []
    for low, high, lbl, _c in BMI_CATEGORIES:
        rng_txt = "%s - %s" % (low, ("inf" if high == float("inf") else high))
        cat_rows.append(dict([("Category", lbl), ("BMI range", rng_txt)]))
    st.table(pd.DataFrame(cat_rows))

    st.subheader("BMI heat map")
    st.caption("How BMI varies across heights and weights. Your position is marked.")
    heights = np.arange(140, 201, 2)
    weights = np.arange(40, 161, 2)
    grid = np.array([[calc_bmi(w, h) for h in heights] for w in weights])
    heat = px.imshow(
        grid,
        x=heights, y=weights,
        labels=dict(x="Height (cm)", y="Weight (kg)", color="BMI"),
        origin="lower", aspect="auto", color_continuous_scale="RdYlGn_r",
        zmin=15, zmax=40,
    )
    heat.add_scatter(
        x=[height], y=[weight], mode="markers+text",
        marker=dict(symbol="cross", size=16, color="black"),
        text=["You"], textposition="top center", name="You",
    )
    heat.update_layout(height=460, margin=dict(l=20, r=20, t=20, b=20))
    st.plotly_chart(heat, use_container_width=True)

    st.subheader("Distribution context")
    st.caption(
        "Synthetic population sample (10,000 adults) for illustration - "
        "your BMI is marked in red."
    )
    rng = np.random.default_rng(7)
    pop = rng.normal(26.5, 5.0, 10000).clip(14, 50)
    hist = px.histogram(pop, nbins=50, labels=dict(value="BMI"))
    hist.add_vline(x=bmi, line_color="#ef4444", line_width=3, annotation_text="You", annotation_position="top")
    hist.update_layout(height=340, showlegend=False, margin=dict(l=20, r=20, t=20, b=20))
    st.plotly_chart(hist, use_container_width=True)

    pct = float((pop < bmi).mean() * 100)
    st.info("In this synthetic sample, your BMI is higher than about **%.0f%%** of adults." % pct)


st.divider()
st.caption(
    "Built with Streamlit · BMI is a general screening metric and not medical advice. "
    "Data is stored locally on your machine only."
)
