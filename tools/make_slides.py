"""T18: build the oral-presentation deck (20-30 min) as ``presentation/slides.pptx``.

16:9 slides with the project figures and speaker notes (who presents, what to say).
Numbers come from ``reports/evaluation.md`` / ``reports/train_summary.md`` as of
2026-10-27; update ``SLIDES`` if the results change.

Run: ``python -m tools.make_slides``
"""
from __future__ import annotations

import argparse
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

FIG = Path("reports/figures")
DARK, ACCENT, GREY = RGBColor(0x1F, 0x2A, 0x44), RGBColor(0x2E, 0x75, 0xB6), RGBColor(0x59, 0x59, 0x59)
EZ, JO = "Ezekiel", "Jose"

# Each slide: title, bullets (or None), optional figure, optional table, presenter, notes (script).
SLIDES = [
    dict(kind="title", title="Parking Space Occupancy Prediction Using Machine Learning",
         sub="Ezekiel Jairus Solitario  ·  Jose Salvador Rentoria\nBSCS 3A  ·  CS333 Data Analytics  ·  TUP Manila",
         who=EZ, notes="Greet the class and Prof. Lee. Introduce both members. One sentence: we predicted how full "
                       "on-street parking zones in Melbourne will be in the next hour, from real sensor data."),
    dict(title="The problem", who=EZ, bullets=[
        "Drivers circling for parking add to congestion and emissions (Shoup: 8–74% of downtown traffic)",
        "Cities cannot easily anticipate where spaces will be scarce",
        "Melbourne has in-ground sensors in thousands of bays: years of records",
        "Goal: predict the occupancy rate (0–100%) of each zone for each hour"],
         notes="Explain why this matters, also for Manila and Makati. Prof. Lee liked that it is applied to real "
               "parking spaces, so stress that every number comes from actual bays."),
    dict(title="Objectives", who=EZ, bullets=[
        "Turn raw sensor records into an hourly occupancy rate per zone",
        "Train Random Forest and Gradient Boosting, compare with linear regression and simple baselines",
        "Evaluate on later, unseen weeks with RMSE and MAE (percentage points)",
        "Find which features matter and where predictions fail"],
         notes="These are the four objectives from Section I; the conclusion answers each of them."),
    dict(title="Method: CRISP-DM", who=EZ, bullets=[
        "Business understanding: who uses the forecast; success = beat 'same hour last week'",
        "Data understanding: 42.7 M records, 5,013 bays, 2019",
        "Data preparation: cleaning, occupancy, features (most of the effort)",
        "Modeling: 3 models, tuned on validation",
        "Evaluation: test set used once",
        "Deployment: demo app (Jose)"],
         notes="CRISP-DM from Maheshwari Ch. 4, the course book. Say the success criterion was fixed before modeling."),
    dict(title="The data", who=EZ, bullets=[
        "City of Melbourne On-street Car Parking Sensor Data 2019 (open data, 717 MB zip, 7.45 GB CSV)",
        "Each row = one bay was occupied or vacant from time A to time B",
        "No occupancy column: we had to build it",
        "Scope: March–May 2019, 10.1 M records, 36 zones",
        "Data issues: reversed and zero-length periods, duplicates, overlaps, '1,440' written with a comma"],
         notes="The comma bug is a good story: durations of 1,000+ minutes were read as missing at first. "
               "Textbook Mistake #2: don't naively believe the data."),
    dict(title="Data preparation", who=JO, bullets=[
        "9 cleaning rules (R1–R9) following the textbook checklist: duplicates, outliers, comparability",
        "Split every period at hour boundaries; count occupied and monitored bay-minutes",
        "Occupancy = occupied minutes / monitored minutes × 100",
        "Hours with coverage < 0.5 get no value (no guessing)",
        "Excluded 2 zones with unreliable data → 34 zones modeled"],
         notes="Jose presents T2/T3. Explain monitored vs. vacant: a silent sensor is not an empty bay."),
    dict(title="What the data shows", who=JO, fig="fig_hourly_day_type.png",
         notes="Weekday low 25% at 04:00, peaks 74% at noon and 71% at 20:00. Saturday evenings and Sunday "
               "middays are the busiest. This weekly pattern is why 'same hour last week' is a strong baseline."),
    dict(title="Occupancy by hour and day", who=JO, fig="fig_heatmap_hour_weekday.png",
         notes="The evening peak grows from Monday to Saturday. That is why we use the full day of week, "
               "not just a weekend flag (checked: weekend flag alone is worse)."),
    dict(title="Features", who=EZ, bullets=[
        "Calendar: hour, day of week, weekend, public holiday",
        "Zone (34 zones as integer codes)",
        "Past occupancy of the same zone: 1 hour, 24 hours, 168 hours (1 week) earlier",
        "No information from the future: each lag is known before the hour being predicted"],
         notes="Explain leakage simply: the model only sees what would be known at prediction time."),
    dict(title="Time-based split and baselines", who=EZ, bullets=[
        "Train: 1 Mar – 30 Apr · Validation: 1–15 May · Test: 16–31 May (63/18/19%)",
        "No shuffling: random splits let the model peek at the future",
        "Baselines: training mean (22.7), zone-hour mean (12.0), same hour last week (9.7 RMSE)",
        "A model is only useful if it beats 'same hour last week'"],
         notes="Close to the book's 60/20/20. Explain why no k-fold for time series (Bergmeir and Benítez)."),
    dict(title="Models and tuning", who=EZ, bullets=[
        "Random Forest: 100 trees, depth/leaf size tuned (pre-pruning)",
        "Gradient Boosting: 600 trees, depth 5, learning rate 0.1",
        "Linear regression: hour, day, zone as dummy variables",
        "20+ settings tried, best chosen on validation RMSE",
        "Random Forest file cut from 866 MB to 20 MB for +0.02 RMSE"],
         notes="Trees vs. regression is a syllabus outcome. Plain-number linear regression scored 8.11; with "
               "dummy variables 7.04 (validation)."),
    dict(title="Results on the test set", who=JO, table=[
        ["Method", "RMSE", "MAE", "R²"],
        ["Gradient Boosting", "6.14", "4.38", "0.927"],
        ["Random Forest", "6.46", "4.59", "0.919"],
        ["Linear regression", "6.81", "4.98", "0.910"],
        ["Same hour last week", "9.68", "6.85", "0.818"],
        ["Training mean", "22.69", "19.46", "0.00"]],
         notes="Headline: Gradient Boosting is 37% better than last week's value. Typical error about 4 points; "
               "within 5 points for 68% of hours."),
    dict(title="Error by hour", who=JO, fig="fig_eval_rmse_by_hour.png",
         notes="Lowest at night, highest at 10:00 and 17:00 when cars arrive and leave. Models beat the baseline "
               "in every hour."),
    dict(title="Error by zone", who=JO, fig="fig_eval_rmse_by_zone.png",
         notes="3.0 in Queensberry (636 bays) to 14.4 in Degraves (8 bays). In an 8-bay zone one car moves the "
               "rate 12.5 points. Rank correlation with zone size -0.96."),
    dict(title="Predicted vs. actual", who=JO, fig="fig_eval_pred_vs_actual.png",
         notes="Best, median and worst zone over the first test week."),
    dict(title="What drives the prediction", who=JO, fig="fig_eval_importance.png",
         notes="Occupancy one hour ago dominates, then hour of day and one week ago. Holiday flag adds nothing: "
               "no holidays in the test weeks."),
    dict(title="Next-day forecast", who=EZ, bullets=[
        "Without the last hour (forecast 24 h ahead): Gradient Boosting 8.33 RMSE",
        "Still better than the weekly baseline (9.70)",
        "Next hour suits drivers; next day suits planning and enforcement"],
         notes="Shows the models are useful even without real-time data."),
    dict(title="Demo", who=JO, bullets=[
        "Live: parking-occupancy-tup.streamlit.app",
        "Pick a zone, date and hour in 16-31 May 2019 (test period, never seen in training)",
        "Actual vs. Gradient Boosting vs. linear regression vs. same hour last week",
        "Next-hour and next-day forecasts; uses the saved models"],
         notes="Jose shows the T12 Streamlit demo (CRISP-DM deployment). Open the link a few minutes early: the app "
               "sleeps when unused and takes about a minute to wake. Suggested walk-through: city average at noon, "
               "then Chinatown Sat 18 May 20:00 (busy evening), then a small zone like Degraves to show why small "
               "zones are harder, then switch to next day."),
    dict(title="Conclusion", who=EZ, bullets=[
        "Built occupancy from 10 M raw sensor records with a tested pipeline",
        "All models beat every baseline; Gradient Boosting best (RMSE 6.14, 37% better)",
        "Data preparation mattered as much as the algorithm",
        "Limits: 3 months, one city, zones not single bays, no holidays in test"],
         notes="Answer the four objectives in one breath each."),
    dict(title="Recommendations", who=EZ, bullets=[
        "Use the full year; add weather and events",
        "Predict per street or bay",
        "Flag sensor outages",
        "Philippine cities: collect bay-level data, reuse this pipeline"],
         notes="Then thank the audience and invite questions."),
    dict(kind="title", title="Thank you", sub="Questions?\n\ngithub.com/zekeyell/Parking-Occupancy", who="Both",
         notes="Both answer questions. Likely questions: why not deep learning (tree ensembles match it on tabular "
               "parking data, see Section III); why zones not bays; why only 3 months (6 GB laptop, scope)."),
]


def _text(frame, lines, size, color=DARK, bold=False):
    frame.clear()
    frame.word_wrap = True
    for i, line in enumerate(lines):
        p = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        p.text = line
        for r in p.runs:
            r.font.size, r.font.bold, r.font.color.rgb = Pt(size), bold, color


def build(out: Path) -> Path:
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    blank = prs.slide_layouts[6]
    total = len(SLIDES)
    for n, s in enumerate(SLIDES, 1):
        sl = prs.slides.add_slide(blank)
        if s.get("kind") == "title":
            _text(sl.shapes.add_textbox(Inches(0.8), Inches(2.2), Inches(11.7), Inches(1.6)).text_frame,
                  [s["title"]], 40, DARK, True)
            _text(sl.shapes.add_textbox(Inches(0.8), Inches(4.0), Inches(11.7), Inches(2)).text_frame,
                  s["sub"].split("\n"), 22, GREY)
        else:
            bar = sl.shapes.add_shape(1, 0, 0, prs.slide_width, Inches(0.15))
            bar.fill.solid()
            bar.fill.fore_color.rgb = ACCENT
            bar.line.fill.background()
            _text(sl.shapes.add_textbox(Inches(0.6), Inches(0.35), Inches(12), Inches(0.9)).text_frame,
                  [s["title"]], 32, DARK, True)
            if s.get("bullets"):
                tf = sl.shapes.add_textbox(Inches(0.8), Inches(1.5), Inches(11.8), Inches(5.3)).text_frame
                _text(tf, ["•  " + b for b in s["bullets"]], 22)
                for p in tf.paragraphs:
                    p.space_after = Pt(12)
            if s.get("fig"):
                img = FIG / s["fig"]
                pic = sl.shapes.add_picture(str(img), Inches(0.6), Inches(1.35), height=Inches(5.6))
                if pic.width > Inches(12.1):  # wide charts: fit the width instead
                    ratio = Inches(12.1) / pic.width
                    pic.width, pic.height = Inches(12.1), int(pic.height * ratio)
                pic.left = int((prs.slide_width - pic.width) / 2)
            if s.get("table"):
                rows = s["table"]
                t = sl.shapes.add_table(len(rows), len(rows[0]), Inches(1.5), Inches(1.6), Inches(10.3),
                                        Inches(0.6 * len(rows))).table
                for ri, row in enumerate(rows):
                    for ci, v in enumerate(row):
                        c = t.cell(ri, ci)
                        c.text = v
                        for p in c.text_frame.paragraphs:
                            for r in p.runs:
                                r.font.size, r.font.bold = Pt(22), ri == 0 or ri == 1
        foot = sl.shapes.add_textbox(Inches(0.6), Inches(7.0), Inches(12.1), Inches(0.4)).text_frame
        _text(foot, [f"{n}/{total}   ·   Presenter: {s['who']}"], 11, GREY)
        sl.notes_slide.notes_text_frame.text = f"[{s['who']}] {s['notes']}"
    out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(out)
    print(f"Saved {out} ({total} slides)")
    return out


def main(argv: list[str] | None = None) -> Path:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--output", default="presentation/slides.pptx")
    return build(Path(ap.parse_args(argv).output))


if __name__ == "__main__":
    main()
