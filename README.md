# 🏃 BMI Health Tracker

A full-featured [Streamlit](https://streamlit.io) app for calculating, tracking, and
planning around your Body Mass Index (BMI). **No API keys or accounts required** — all
data is synthetic or entered by you, and history is stored locally on your machine.

## Features

The app is organized into four sections:

### 📊 Calculator
- Instant BMI calculation with metric **or** imperial units.
- Color-coded WHO category with a visual gauge chart.
- Healthy weight range for your height.
- **BMR** (Mifflin-St Jeor) and **TDEE** maintenance-calorie estimates.
- Calorie-burn estimator for 12 common activities using MET values.

### 📈 Tracker
- Log weight entries with dates and notes (one tap per day).
- Persistent history saved to a local CSV (data/bmi_history.csv).
- Weight trend chart with a shaded healthy band and a 5-point rolling average.
- BMI-over-time chart with category reference lines.
- One-click **demo data**, **clear history**, and **CSV export**.

### 🎯 Goal Planner
- Set a target weight and timeline; get a realistic daily calorie target.
- Projected weight trajectory chart vs. your healthy range.
- Built-in safety guidance flagging aggressive rates or unsafe intakes.

### 🔬 Explore BMI
- WHO category reference table.
- Interactive BMI heat map across heights/weights with your position marked.
- Synthetic population distribution showing where your BMI sits.

## Quick start

```
pip install -r requirements.txt
streamlit run app.py
```

Then open the URL Streamlit prints (usually http://localhost:8501).

## Project structure

```
bmi-health-tracker/
  app.py            # the Streamlit app
  requirements.txt  # Python dependencies
  README.md         # this file
  data/             # auto-created; stores your local bmi_history.csv
```

## How the numbers work

- **BMI** = weight(kg) / height(m) squared
- **BMR** (Mifflin-St Jeor): 10*kg + 6.25*cm − 5*age + (5 male / −161 female)
- **TDEE** = BMR × activity factor (1.2 sedentary → 1.9 extra active)
- **Calorie burn** ≈ MET · 3.5 · kg / 200 per minute
- **Goal planning** assumes ~7,700 kcal per kg of body weight

## Disclaimer

BMI is a population-level screening tool, not a diagnosis. It does not account for
muscle mass, bone density, body composition, age, or ethnicity. All calorie figures are
estimates. Consult a qualified healthcare professional before making health decisions.
