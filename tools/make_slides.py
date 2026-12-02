"""T18b: build the demo-video deck as ``presentation/slides.pptx``.

The deck follows the order of the CS333 "Data Mining Project - Demo Video
Requirements and Assessment Rubric" (12-15 min video, 100 points), so every
rubric section has an explicit home:

 1 Project introduction      -> cover, overview and objectives
 2 Problem background        -> the problem and who uses it
 3 Dataset presentation      -> the dataset, inside one sensor record
 4 Data preprocessing        -> nine cleaning rules, occupancy rate, EDA
 5 Data mining methodology   -> features, split, models and tuning
 6 System overview           -> system architecture and modules
 7 System demonstration      -> demo 1 (launch) and demo 3 (outputs)
 8 Data mining execution     -> demo 2 (pipeline run on the real dataset)
 9 Results and visualization -> headline, table, error by hour/zone, importance
10 Performance evaluation    -> test table, next-day comparison
11 Conclusion               -> conclusion and recommendations

16:9 slides with the project figures and speaker notes that double as the
recording script (who speaks, and the timestamp for each slide). Numbers come
from ``reports/*.md`` as of 2026-10-27; update ``SLIDES`` if the results change.

Run: ``python -m tools.make_slides``
"""
from __future__ import annotations

import argparse
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

FIG = Path("reports/figures")
# Palette: TUP maroon and gold on a warm cream background.
MAROON, MAROON_DK = RGBColor(0x7B, 0x11, 0x13), RGBColor(0x4A, 0x0A, 0x0C)
ROSE, ROSE_DK = RGBColor(0xB5, 0x4A, 0x4F), RGBColor(0x6A, 0x1C, 0x20)
GOLD, GOLD_DK = RGBColor(0xD4, 0xA0, 0x17), RGBColor(0xA8, 0x7C, 0x0A)
GOLD_LT, GOLD_SOFT = RGBColor(0xF8, 0xEB, 0xC4), RGBColor(0xE9, 0xD3, 0x8E)
BG, CARD, LINE = RGBColor(0xFB, 0xF8, 0xF3), RGBColor(0xFF, 0xFF, 0xFF), RGBColor(0xE8, 0xDF, 0xD0)
INK, MUTED, WHITE = RGBColor(0x2B, 0x1B, 0x1C), RGBColor(0x7A, 0x6A, 0x60), RGBColor(0xFF, 0xFF, 0xFF)
CREAM_LT = RGBColor(0xF1, 0xE4, 0xD3)
FONT = "Segoe UI"
EZ, JO = "Ezekiel", "Jose"
PRESENTER_COLOR = {EZ: MAROON, JO: GOLD, "Both": ROSE}

# Each slide: title, bullets (or None), optional figure, table, stats, tag,
# presenter, notes (script with the timestamp for the recording).
SLIDES = [
    dict(kind="title", title="Parking Space Occupancy Prediction Using Machine Learning",
         sub="Ezekiel Jairus Solitario  ·  Jose Salvador Rentoria\nBSCS 3A  ·  CS333 Data Analytics  ·  TUP Manila",
         who=EZ, notes="Greet Prof. Lee and the class. Name both members and the course. One sentence on what we "
                       "built: a model that predicts how full on-street parking zones in Melbourne will be in the "
                       "next hour, from real sensor data. Say the video follows the required sections: "
                       "introduction, problem, dataset, preprocessing, methodology, system, demonstration, "
                       "execution, results, evaluation, conclusion."),
    dict(title="Overview and objectives", who=EZ, tag="INTRODUCTION", bullets=[
        "A regression model that predicts a zone's occupancy rate (0–100%) for the next hour, from 42.7 M real sensor records (City of Melbourne, 2019)",
        "Objective 1: turn raw sensor periods into an hourly occupancy rate per zone",
        "Objective 2: train Random Forest, Gradient Boosting and linear regression against simple baselines",
        "Objective 3: evaluate on later, unseen weeks with RMSE and MAE in percentage points",
        "Objective 4: find which features matter and where the predictions fail",
        "Objective 5: deploy the saved models in a simple interface (Streamlit app)"],
         notes="This is the map of the video. Five objectives from Section I of the paper; the conclusion answers "
               "each one. Deliverables: this deck, the live app, the IEEE paper and 82 passing unit tests."),
    dict(title="The problem and who uses it", who=EZ, bullets=[
        "Drivers circling for parking add to congestion and emissions (Shoup: 8–74% of downtown traffic)",
        "Cities cannot anticipate where spaces will be scarce, so pricing and enforcement are set in advance",
        "Melbourne has in-ground sensors in thousands of bays, but the records hold no occupancy figure",
        "Intended users: drivers choosing where to park; planners and enforcers scheduling patrols",
        "Success was fixed before modelling: beat 'same hour last week' on weeks the models never see"],
         notes="Explain why this matters, also for Manila and Makati. Stress that every number in the study comes "
               "from actual parking bays, and that the success criterion was agreed before any model was trained."),
    dict(kind="section", title="The data", sub="From 42.7 million sensor records to hourly occupancy", who=EZ,
         notes="Section 1 of the video: dataset and data preparation."),
    dict(title="The dataset", who=EZ, tag="DATASET", bullets=[
        "City of Melbourne On-street Car Parking Sensor Data 2019: open data, 717 MB zip, one 7.45 GB CSV",
        "42,672,743 rows × 20 columns · 5,013 bays · 6,665 devices · 37 areas · 123 streets",
        "Each row = one bay was occupied or vacant from ArrivalTime to DepartureTime",
        "No occupancy column: we had to build it from those periods",
        "Scope: March–May 2019 = 10,117,066 rows, 4,370 bays, 36 areas"],
         notes="Say the source out loud (City of Melbourne open data) for the acknowledgement requirement. The "
               "whole file was streamed and profiled; March-May is the modelling scope because the study needs "
               "train, validation and test months on a 6 GB laptop."),
    dict(title="Inside one sensor record", who=EZ, tag="SAMPLE DATA",
         table=[["Field", "Example (real row)", "What it tells us"],
                ["DeviceId", "23915", "sensor that reported it (6,665 devices)"],
                ["ArrivalTime", "04/01/2019 07:03:41 AM", "when this state of the bay began"],
                ["DepartureTime", "04/01/2019 07:14:12 AM", "when it changed, 11 minutes later"],
                ["BayId / StreetMarker", "1753 / 2374N", "which bay it is (5,013 bays)"],
                ["AreaName", "Windsor", "the zone we predict for (37 areas)"],
                ["VehiclePresent", "true", "a car was there: true 52.9%, false 47.1%"]],
         table_widths=[3.0, 3.6, 4.1], table_star=False, table_size=15, table_row_h=0.58,
         table_note="One real row from the CSV (Bourke Street, Windsor). "
                    "20 columns in total; 11 are kept after cleaning.",
         notes="Walk one row: a car arrived at 07:03 and left at 07:14, so that bay was occupied for 11 minutes. "
               "There is no occupancy column anywhere in the file - the rate has to be derived. Also note "
               "VehiclePresent is both true and false, so vacant minutes are recorded too."),
    dict(title="Data preparation: nine cleaning rules", who=JO, tag="PREPROCESSING", bullets=[
        "R1–R5: reversed, zero-length, duplicate, conflicting and multi-day periods",
        "R6: 1,440-minute midnight-to-midnight 'days' are unmonitored sensors (1,481 rows)",
        "R7: overlapping periods per bay trimmed, including the repeated DST hour (25,769 rows)",
        "R8–R9: missing AreaName dropped; 'All' kept as its own zone",
        "Result: 10,117,066 → 10,087,808 rows, zero overlaps, 4,370 bays, 36 zones"],
         notes="Jose. Map R1-R9 to the textbook cleaning checklist. The interesting rule is R6: a sensor that "
               "reports one period from midnight to midnight is not a car parked for 24 hours, it is a bay that "
               "was not monitored - 0.7% of occupied minutes, almost all on Sundays."),
    dict(title="From periods to an occupancy rate", who=JO, bullets=[
        "Split every period at the hour boundary and count bay-minutes",
        "Occupancy = occupied minutes ÷ monitored minutes × 100",
        "Occupied = VehiclePresent true; monitored = true + false",
        "Hours with coverage < 0.5 get no value: a dead sensor is not an empty bay",
        "Output: 79,488 rows = 36 zones × 2,208 hours (Mar–May), 95.1% with a rate"],
         notes="This is the transformation that creates the target. Gaps between periods count as unmonitored, "
               "never as vacant, otherwise every outage would look like free parking."),
    dict(title="What the data shows", who=JO, fig="fig_hourly_day_type.png",
         notes="Weekday low 25% at 04:00, peaks 74% at noon and 71% at 20:00. Saturday evenings and Sunday "
               "middays are the busiest. This weekly pattern is why 'same hour last week' is a strong baseline."),
    dict(title="Occupancy by hour and weekday", who=JO, fig="fig_heatmap_hour_weekday.png",
         notes="The evening peak grows from Monday to Saturday. That is why we use the full day of week, not just "
               "a weekend flag (checked: the weekend flag alone is worse)."),
    dict(kind="section", title="Method and system", sub="Features, time-based split, three models, and how they fit together",
         who=EZ, notes="Section 2 of the video: methodology and the system that runs it."),
    dict(title="Features", who=EZ, tag="METHODOLOGY", bullets=[
        "Calendar: hour, day of week, weekend, public holiday",
        "Zone: 34 zones as integer codes",
        "Past occupancy of the same zone: 1 hour, 24 hours and 168 hours (one week) earlier",
        "No future information: every lag is known before the hour being predicted",
        "8 inputs in total; nothing that only exists after the hour"],
         notes="Explain leakage simply: the model only sees what would be known at prediction time. Lags are row "
               "shifts per zone, so the occupancy table has to be a complete grid - it is, and the code raises "
               "an error otherwise."),
    dict(title="Time-based split and baselines", who=EZ, bullets=[
        "Train: 1 Mar – 30 Apr · Validation: 1–15 May · Test: 16–31 May (63/18/19%)",
        "No shuffling: a random split would let the model peek at the future",
        "Baselines: training mean 22.7, zone-hour mean 12.0, same hour last week 9.7 (RMSE)",
        "12,944 test zone-hours, scored once",
        "A model is only useful if it beats 'same hour last week'"],
         notes="Close to the book's 60/20/20. Explain why no k-fold for time series (Bergmeir and Benitez): "
               "shuffling hours lets the model see the future."),
    dict(title="Models and tuning", who=EZ, bullets=[
        "Random Forest: 100 trees, depth and leaf size tuned (pre-pruning)",
        "Gradient Boosting: 600 trees, depth 5, learning rate 0.1, subsample 0.8",
        "Linear regression: hour, day and zone as dummy variables",
        "20+ settings tried; the best on validation RMSE is kept",
        "Validation RMSE: GB 6.44 · RF 6.88 · LR 7.04 vs. last week 10.86"],
         notes="Trees vs. regression is a syllabus outcome. Plain-number linear regression scored 8.11; with "
               "dummy variables 7.04. The Random Forest file was cut from 866 MB to 20 MB for +0.02 RMSE."),
    dict(kind="arch", title="System architecture and modules", who=EZ, tag="SYSTEM",
         notes="Describe the pipeline as the system: one module per stage, every stage runnable on its own, "
               "artifacts written to disk so later stages never re-read the 7 GB file. Point at the deployment "
               "band: the app only reads the saved models and the demo table."),
    dict(kind="section", title="Demonstration", sub="The working system: launch it, run the pipeline, read the results",
         who=JO, notes="Section 3 of the video: the live demonstration and the actual execution."),
    dict(title="Demo 1: launching and navigating the app", who=JO, tag="LIVE DEMO", bullets=[
        "Open parking-occupancy-tup.streamlit.app (offline: streamlit run app/app.py)",
        "Sidebar: forecast horizon, zone, date and hour inside the 16–31 May test period",
        "Banner and four scorecards: actual, Gradient Boosting, linear regression, last week",
        "24-hour chart for the selected zone and day"],
         notes="Jose. Open the link a few minutes early: the app sleeps when unused. Click slowly and narrate. "
               "Start on the default view: city average, Thursday 16 May at 12:00."),
    dict(title="Demo 2: running the pipeline on the real dataset", who=JO, tag="EXECUTION", bullets=[
        "python -m src.load — inspect the 42.7 M-row CSV straight from the zip",
        "python -m src.clean extract / clean — apply R1–R9, write clean.parquet",
        "python -m src.occupancy / src.features — hourly table and the 8 features",
        "python -m src.train — tune and fit RF, GB and LR, save models/*.joblib",
        "python -m src.evaluate — score the test weeks, write reports and figures",
        "python -m tools.demo_predict — reload a saved model and print one prediction"],
         notes="This is the algorithm actually executing on the real dataset, not a description of it. Run the "
               "fast stages live (features, evaluate) and show the printed summaries; for the 12-minute full "
               "extract and the 10-minute tuning, show the real terminal output and say how long they take."),
    dict(title="Demo 3: predictions and exported results", who=JO, tag="LIVE DEMO", bullets=[
        "Chinatown, Sat 18 May, 20:00: actual 81.5% vs. Gradient Boosting 84.8% (+3.3 pp)",
        "Switch the horizon to next day: the 24-hour models load instead",
        "Degraves (8 bays): why small zones are harder",
        "Exports: models/*.joblib, reports/evaluation.md, 300-dpi figures in reports/figures/"],
         notes="Jose. Chinatown shows the model beating last week (91.2%, +9.7 pp off). Degraves shows the "
               "limitation: 8 bays, one car moves the rate 12.5 points. Then open the saved artifacts folder so "
               "the export requirement is visibly met."),
    dict(kind="section", title="Results", sub="Scored once on 16–31 May 2019, never seen before", who=JO,
         notes="Section 4 of the video: results and performance evaluation."),
    dict(kind="stats", title="Headline results", who=JO, stats=[
        ("6.14", "RMSE (pp)", "Gradient Boosting, next hour"),
        ("37%", "lower error", "than 'same hour last week' (9.68)"),
        ("0.927", "R²", "share of variance explained")],
         notes="Three numbers to remember. Typical error about 4 points; within 5 points for 68% of hours."),
    dict(title="Results on the test set", who=JO, table=[
        ["Method", "RMSE", "MAE", "R²"],
        ["Gradient Boosting", "6.14", "4.38", "0.927"],
        ["Random Forest", "6.46", "4.59", "0.919"],
        ["Linear regression", "6.81", "4.98", "0.910"],
        ["Same hour last week", "9.68", "6.85", "0.818"],
        ["Training mean", "22.69", "19.46", "0.00"]],
         notes="Headline: Gradient Boosting is 37% better than last week's value, and all three models beat "
               "every baseline. Read the table row by row, do not just point at the best number."),
    dict(title="Error by hour", who=JO, fig="fig_eval_rmse_by_hour.png",
         notes="Lowest at night, highest at 10:00 and 17:00 when cars arrive and leave. The models beat the "
               "baseline in every hour."),
    dict(title="Error by zone", who=JO, fig="fig_eval_rmse_by_zone.png",
         notes="3.0 in Queensberry (636 bays) to 14.4 in Degraves (8 bays). In an 8-bay zone one car moves the "
               "rate 12.5 points. Rank correlation with zone size -0.96."),
    dict(title="Predicted vs. actual", who=JO, fig="fig_eval_pred_vs_actual.png",
         notes="Best, median and worst zone over the first test week: the model follows the shape of the day in "
               "all three, but flattens the peaks in the small zone."),
    dict(title="What drives the prediction", who=JO, fig="fig_eval_importance.png",
         notes="Occupancy one hour ago dominates, then hour of day and one week ago. The holiday flag adds "
               "nothing because there are no holidays in the test weeks."),
    dict(title="Next-day forecast", who=EZ, bullets=[
        "Without the last hour (forecast 24 h ahead): Gradient Boosting 8.33 RMSE",
        "Still better than the weekly baseline (9.70)",
        "Next hour suits drivers; next day suits planning and enforcement"],
         notes="Shows the models are useful even without real-time data, and answers the 'is the 1-hour lag "
               "cheating' question before it is asked."),
    dict(title="Conclusion and recommendations", who=EZ, tag="CONCLUSION", bullets=[
        "Objective 1: a tested pipeline turns 10 M raw records into hourly occupancy",
        "Objectives 2–3: all three models beat every baseline; Gradient Boosting best (RMSE 6.14, 37% lower error)",
        "Objective 4: occupancy one hour ago dominates; errors peak at 10:00, 17:00 and in tiny zones",
        "Objective 5: the saved models ship as a Streamlit app that replays the test weeks",
        "Limits: 3 months, one city, zones not single bays, no holidays in the test weeks",
        "Next: full year, weather and events, per-street models, reuse the pipeline in Philippine cities"],
         notes="Answer the five objectives in one breath each, then the limitation and the recommendation. "
               "Data preparation mattered as much as the algorithm - that is the course lesson."),
    dict(kind="title", title="Thank you", sub="Questions?\n\ngithub.com/zekeyell/Parking-Occupancy", who="Both",
         notes="Both answer questions. Likely questions: why not deep learning (tree ensembles match it on tabular "
               "parking data, see Section III); why zones not bays; why only 3 months (6 GB laptop, scope)."),
]

# Recording script timings, one per slide: the video must be 12-15 minutes.
TIMES = ["0:00–0:20", "0:20–0:55", "0:55–1:30", "1:30–1:35", "1:35–2:05", "2:05–2:40",
         "2:40–3:15", "3:15–3:50", "3:50–4:15", "4:15–4:40", "4:40–4:45", "4:45–5:20",
         "5:20–5:55", "5:55–6:30", "6:30–7:05", "7:05–7:10", "7:10–8:10", "8:10–9:25",
         "9:25–10:15", "10:15–10:20", "10:20–10:50", "10:50–11:20", "11:20–11:45",
         "11:45–12:10", "12:10–12:30", "12:30–12:55", "12:55–13:20", "13:20–13:55",
         "13:55–14:20"]
assert len(TIMES) == len(SLIDES), "add a timing for every slide"

# System architecture: 8 pipeline stages (snake order) plus the deployment band.
ARCH = [
    ("Raw data", "src/load.py\n7.45 GB CSV read from the zip"),
    ("Clean", "src/clean.py\nR1–R9, 10.09 M rows kept"),
    ("Occupancy", "src/occupancy.py\n36 zones × 2,208 hours"),
    ("Features", "src/features.py\n8 inputs, 3 lags"),
    ("Time split", "src/split.py\n63 / 18 / 19 %, no shuffle"),
    ("Train and tune", "src/train.py\nRF, GB, LR on validation"),
    ("Evaluate", "src/evaluate.py\nRMSE, MAE, R², importances"),
    ("Artifacts", "models/*.joblib\nreports/, figures/"),
]
ARCH_DEPLOY = ("Deployment — the demo app",
               "app/app.py (Streamlit) reads models/*.joblib and demo.parquet · sidebar: horizon, zone, date, hour "
               "· four scorecards and a 24-hour chart · live at parking-occupancy-tup.streamlit.app\n"
               "82 pytest tests guard every stage of the pipeline")

W, H = Inches(13.333), Inches(7.5)


def _box(slide, shape, x, y, w, h, fill, line=None, radius=None, line_w=1.0):
    s = slide.shapes.add_shape(shape, x, y, w, h)
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb, s.line.width = line, Pt(line_w)
    s.shadow.inherit = False
    if radius is not None and shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = radius
    return s


def _write(shape_or_frame, lines, size, color=INK, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
           spacing=0):
    tf = shape_or_frame.text_frame if hasattr(shape_or_frame, "text_frame") else shape_or_frame
    tf.clear()
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.1)
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(spacing)
        r = p.add_run()
        r.text = line
        r.font.size, r.font.bold, r.font.color.rgb, r.font.name = Pt(size), bold, color, FONT
    return tf


def _text(slide, x, y, w, h, lines, size, color=INK, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    return _write(slide.shapes.add_textbox(x, y, w, h), lines, size, color, bold, align, anchor)


def _background(slide, color):
    bg = slide.background.fill
    bg.solid()
    bg.fore_color.rgb = color


def _fade(slide):
    """Soft fade transition between slides."""
    sld = slide._element
    for old in sld.findall(qn("p:transition")):
        sld.remove(old)
    tr = etree.SubElement(sld, qn("p:transition"), spd="med")
    etree.SubElement(tr, qn("p:fade"))


# ---------- decorative elements ----------

def _parking_badge(slide, x, y, d, ring=True):
    """Round gold 'P' sign with a thin outer ring: the deck's logo."""
    if ring:
        pad = int(d * 0.12)
        _box(slide, MSO_SHAPE.OVAL, x - pad, y - pad, d + 2 * pad, d + 2 * pad, None, GOLD, line_w=1.25)
    c = _box(slide, MSO_SHAPE.OVAL, x, y, d, d, GOLD)
    _write(c, ["P"], int(d / Inches(1) * 40), MAROON_DK, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)


def _rings(slide, cx, cy, radii, color, width=1.5):
    """Concentric outline circles centred on (cx, cy), partly off-slide for a soft background motif."""
    for r in radii:
        _box(slide, MSO_SHAPE.OVAL, cx - r, cy - r, 2 * r, 2 * r, None, color, line_w=width)


def _dots(slide, x, y, cols, rows, step, d, color):
    for i in range(cols):
        for j in range(rows):
            _box(slide, MSO_SHAPE.OVAL, x + i * step, y + j * step, d, d, color)


def _road(slide, y, color, dash=Inches(0.45), gap=Inches(0.3), h=Inches(0.06)):
    """Dashed road-marking line across the slide."""
    x = Inches(0.0)
    while x < W:
        _box(slide, MSO_SHAPE.RECTANGLE, int(x), y, int(min(dash, W - x)), h, color)
        x += dash + gap


def _progress(slide, n, total, dark=False):
    track = ROSE_DK if dark else LINE
    _box(slide, MSO_SHAPE.RECTANGLE, 0, H - Inches(0.08), W, Inches(0.08), track)
    _box(slide, MSO_SHAPE.RECTANGLE, 0, H - Inches(0.08), int(W * n / total), Inches(0.08), GOLD)


def _footer(slide, n, total, who, dark=False):
    color = PRESENTER_COLOR.get(who, MAROON)
    chip = _box(slide, MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(6.82), Inches(2.2), Inches(0.38), color,
                radius=0.5)
    _write(chip, [f"●  {who}"], 12, WHITE if color != GOLD else MAROON_DK, True, PP_ALIGN.CENTER,
           MSO_ANCHOR.MIDDLE)
    _text(slide, Inches(8.7), Inches(6.82), Inches(4.0), Inches(0.38), [f"CS333 Data Analytics   |   {n:02d} / {total}"],
          11, CREAM_LT if dark else MUTED, False, PP_ALIGN.RIGHT, MSO_ANCHOR.MIDDLE)
    _progress(slide, n, total, dark)


def _title_bar(slide, title, tag=None):
    _box(slide, MSO_SHAPE.RECTANGLE, 0, 0, Inches(0.24), H, MAROON)
    _box(slide, MSO_SHAPE.RECTANGLE, Inches(0.24), 0, Inches(0.05), H, GOLD)
    _text(slide, Inches(0.65), Inches(0.32), Inches(10.6), Inches(0.9), [title], 30, MAROON, True)
    _box(slide, MSO_SHAPE.RECTANGLE, Inches(0.75), Inches(1.16), Inches(0.9), Inches(0.07), GOLD)
    _box(slide, MSO_SHAPE.OVAL, Inches(1.73), Inches(1.14), Inches(0.11), Inches(0.11), MAROON)
    if tag:
        chip = _box(slide, MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.95), Inches(0.98), Inches(0.30) + Inches(0.115) * len(tag),
                    Inches(0.34), MAROON, radius=0.5)
        _write(chip, [tag], 10, WHITE, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    _dots(slide, Inches(11.0), Inches(0.5), 4, 2, Inches(0.22), Inches(0.07), GOLD_SOFT)
    _parking_badge(slide, Inches(12.3), Inches(0.38), Inches(0.62))


def _cover(slide, s):
    _background(slide, MAROON_DK)
    _rings(slide, Inches(12.4), Inches(6.6), [Inches(r) for r in (1.6, 2.4, 3.2, 4.0)], ROSE_DK, 2.0)
    for k in range(6):  # parking-bay lines
        _box(slide, MSO_SHAPE.RECTANGLE, Inches(9.2 + 0.62 * k), Inches(0.85), Inches(0.08), Inches(1.7), GOLD)
    _box(slide, MSO_SHAPE.RECTANGLE, Inches(9.2), Inches(2.55), Inches(3.18), Inches(0.08), GOLD)
    _dots(slide, Inches(0.85), Inches(6.35), 10, 1, Inches(0.28), Inches(0.08), GOLD_SOFT)
    _parking_badge(slide, Inches(0.85), Inches(0.85), Inches(1.05))
    _text(slide, Inches(2.15), Inches(1.05), Inches(6), Inches(0.7), ["CS333 DATA ANALYTICS  ·  FINAL PROJECT"], 16, GOLD, True,
          anchor=MSO_ANCHOR.MIDDLE)
    _text(slide, Inches(0.8), Inches(2.45), Inches(11.4), Inches(2.1), [s["title"]], 42, WHITE, True,
          anchor=MSO_ANCHOR.BOTTOM)
    _box(slide, MSO_SHAPE.RECTANGLE, Inches(0.9), Inches(4.7), Inches(1.6), Inches(0.08), GOLD)
    _text(slide, Inches(0.8), Inches(4.95), Inches(11.4), Inches(1.4), s["sub"].split("\n"), 20, CREAM_LT)
    _road(slide, H - Inches(0.35), GOLD)


def _section(slide, s, idx, n_sections):
    _background(slide, MAROON_DK)
    _rings(slide, Inches(11.3), Inches(3.75), [Inches(r) for r in (1.2, 1.9, 2.6, 3.3)], ROSE_DK, 2.0)
    _text(slide, Inches(0.9), Inches(2.0), Inches(3), Inches(1.4), [f"0{idx}"], 72, GOLD, True)
    _text(slide, Inches(0.9), Inches(3.3), Inches(8), Inches(1.2), [s["title"]], 48, WHITE, True)
    _box(slide, MSO_SHAPE.RECTANGLE, Inches(1.0), Inches(4.5), Inches(1.4), Inches(0.08), GOLD)
    _text(slide, Inches(0.9), Inches(4.75), Inches(7.5), Inches(1), [s["sub"]], 22, CREAM_LT)
    for k in range(n_sections):  # section progress dots
        d = Inches(0.2)
        _box(slide, MSO_SHAPE.OVAL, Inches(1.0) + k * Inches(0.36), Inches(5.75), d, d,
             GOLD if k < idx else None, GOLD, line_w=1.25)
    _parking_badge(slide, Inches(12.0), Inches(0.55), Inches(0.75))


def _bullets(slide, items):
    """Each bullet as a white card with a gold edge and a numbered circle; 2 columns when there are many."""
    cols = 2 if len(items) > 4 else 1
    rows = -(-len(items) // cols)
    x0, y0, gap = Inches(0.75), Inches(1.55), Inches(0.22)
    cw = (Inches(11.95) - gap * (cols - 1)) / cols
    ch = min(Inches(1.12), (Inches(5.05) - gap * (rows - 1)) / rows)
    for k, item in enumerate(items):
        c, r = divmod(k, rows)
        x, y = int(x0 + c * (cw + gap)), int(y0 + r * (ch + gap))
        _box(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, int(cw), int(ch), CARD, LINE, radius=0.12)
        _box(slide, MSO_SHAPE.RECTANGLE, x, y + int(ch * 0.2), Inches(0.07), int(ch * 0.6), GOLD)
        d = Inches(0.5)
        fill = MAROON if k % 2 == 0 else GOLD
        num = _box(slide, MSO_SHAPE.OVAL, x + Inches(0.25), y + int((ch - d) / 2), d, d, fill)
        _write(num, [str(k + 1)], 16, WHITE if fill == MAROON else MAROON_DK, True, PP_ALIGN.CENTER,
               MSO_ANCHOR.MIDDLE)
        _text(slide, x + Inches(0.88), y, int(cw - Inches(1.05)), int(ch), [item], 18 if cols == 1 else 16, INK,
              anchor=MSO_ANCHOR.MIDDLE)


def _figure(slide, img):
    frame = _box(slide, MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.75), Inches(1.5), Inches(11.85), Inches(5.15), CARD,
                 LINE, radius=0.04)
    tab = _box(slide, MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.95), Inches(1.33), Inches(1.15), Inches(0.34), GOLD,
               radius=0.5)
    _write(tab, ["FIGURE"], 10, MAROON_DK, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    pic = slide.shapes.add_picture(str(img), 0, 0, height=Inches(4.8))
    if pic.width > Inches(11.5):
        ratio = Inches(11.5) / pic.width
        pic.width, pic.height = Inches(11.5), int(pic.height * ratio)
    pic.left = int(frame.left + (frame.width - pic.width) / 2)
    pic.top = int(frame.top + Inches(0.12) + (frame.height - Inches(0.12) - pic.height) / 2)


def _table(slide, rows, star=True, note=None, size=20, row_h=0.66, widths=None):
    shape = slide.shapes.add_table(len(rows), len(rows[0]), Inches(1.3), Inches(1.7), Inches(10.7),
                                   Inches(row_h * len(rows)))
    t = shape.table
    if widths:
        for ci, w in enumerate(widths):
            t.columns[ci].width = Inches(w)
    for ri, row in enumerate(rows):
        for ci, v in enumerate(row):
            c = t.cell(ri, ci)
            c.fill.solid()
            c.fill.fore_color.rgb = MAROON if ri == 0 else (GOLD_LT if (ri == 1 and star) else (CARD if ri % 2 else BG))
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            label = ("★  " + v) if (ri == 1 and ci == 0 and star) else v
            _write(c, [label], size, WHITE if ri == 0 else INK, ri <= 1,
                   PP_ALIGN.LEFT if ci == 0 else PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    caption = note or "Errors in occupancy percentage points; lower is better.  ★ best model"
    _text(slide, Inches(1.3), Inches(1.7 + row_h * len(rows) + 0.15), Inches(10.7), Inches(0.5), [caption], 13, MUTED)


def _stats(slide, stats):
    w, gap = Inches(3.7), Inches(0.38)
    icons = ["↓", "%", "★"]
    accents = [MAROON, GOLD, ROSE]
    for k, (big, label, sub) in enumerate(stats):
        x = int(Inches(0.78) + k * (w + gap))
        _box(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(1.95), w, Inches(4.15), CARD, LINE, radius=0.08)
        _box(slide, MSO_SHAPE.RECTANGLE, x + Inches(0.3), Inches(1.95), w - Inches(0.6), Inches(0.1), accents[k % 3])
        d = Inches(0.7)
        ic = _box(slide, MSO_SHAPE.OVAL, x + int((w - d) / 2), Inches(1.6), d, d, accents[k % 3])
        _write(ic, [icons[k % 3]], 20, WHITE if accents[k % 3] != GOLD else MAROON_DK, True, PP_ALIGN.CENTER,
               MSO_ANCHOR.MIDDLE)
        _text(slide, x, Inches(2.55), w, Inches(1.5), [big], 64, MAROON, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
        _text(slide, x, Inches(4.05), w, Inches(0.6), [label], 22, GOLD_DK, True, PP_ALIGN.CENTER)
        _text(slide, x + Inches(0.25), Inches(4.7), w - Inches(0.5), Inches(1.0), [sub], 16, MUTED, False,
              PP_ALIGN.CENTER)


def _arch_stage(slide, x, y, w, h, num, title, sub, last=False):
    _box(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, CARD, LINE, radius=0.08)
    _box(slide, MSO_SHAPE.RECTANGLE, x + Inches(0.3), y, w - Inches(0.6), Inches(0.08), GOLD)
    d = Inches(0.36)
    fill = MAROON if num % 2 else GOLD
    chip = _box(slide, MSO_SHAPE.OVAL, x + Inches(0.14), y + Inches(0.16), d, d, fill)
    _write(chip, [str(num)], 12, WHITE if fill == MAROON else MAROON_DK, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    _text(slide, x + Inches(0.56), y + Inches(0.13), w - Inches(0.66), Inches(0.42), [title], 14, MAROON, True,
          anchor=MSO_ANCHOR.MIDDLE)
    _text(slide, x + Inches(0.16), y + Inches(0.6), w - Inches(0.3), h - Inches(0.66), sub.split("\n"), 11, MUTED)


def _arch(slide):
    x0, w, gap, h = Inches(0.75), Inches(2.62), Inches(0.42), Inches(1.3)
    y1, y2 = Inches(1.62), Inches(3.45)
    arrow_w, arrow_h = Inches(0.26), Inches(0.2)
    for k, (title, sub) in enumerate(ARCH[:4]):  # row 1: left to right
        x = int(x0 + k * (w + gap))
        _arch_stage(slide, x, y1, int(w), int(h), k + 1, title, sub)
        if k < 3:
            _box(slide, MSO_SHAPE.RIGHT_ARROW, int(x + w + Inches(0.08)), int(y1 + (h - arrow_h) / 2),
                 arrow_w, arrow_h, GOLD)
    for k, (title, sub) in enumerate(ARCH[4:]):  # row 2 snakes back: right to left
        x = int(x0 + (3 - k) * (w + gap))
        _arch_stage(slide, x, y2, int(w), int(h), k + 5, title, sub)
        if k < 3:
            _box(slide, MSO_SHAPE.LEFT_ARROW, int(x - Inches(0.34)), int(y2 + (h - arrow_h) / 2),
                 arrow_w, arrow_h, GOLD)
    # connector from stage 4 down to stage 5
    _box(slide, MSO_SHAPE.DOWN_ARROW, int(x0 + 3 * (w + gap) + (w - arrow_h) / 2), int(y1 + h + Inches(0.1)),
         arrow_h, Inches(0.42), GOLD)
    # deployment band
    dy = Inches(5.05)
    _box(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x0, dy, Inches(11.74), Inches(1.5), MAROON_DK, radius=0.06)
    _text(slide, x0 + Inches(0.35), dy + Inches(0.16), Inches(11.0), Inches(0.4), [ARCH_DEPLOY[0]], 15, GOLD, True)
    _text(slide, x0 + Inches(0.35), dy + Inches(0.58), Inches(11.0), Inches(0.9), ARCH_DEPLOY[1].split("\n"), 12,
          CREAM_LT)


def build(out: Path) -> Path:
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H
    blank = prs.slide_layouts[6]
    total, section_no = len(SLIDES), 0
    n_sections = sum(1 for s in SLIDES if s.get("kind") == "section")
    for n, s in enumerate(SLIDES, 1):
        sl = prs.slides.add_slide(blank)
        kind = s.get("kind", "content")
        if kind == "title":
            _cover(sl, s)
        elif kind == "section":
            section_no += 1
            _section(sl, s, section_no, n_sections)
        else:
            _background(sl, BG)
            _title_bar(sl, s["title"], s.get("tag"))
            if s.get("bullets"):
                _bullets(sl, s["bullets"])
            if s.get("fig"):
                _figure(sl, FIG / s["fig"])
            if s.get("table"):
                _table(sl, s["table"], star=s.get("table_star", True), note=s.get("table_note"),
                       size=s.get("table_size", 20), row_h=s.get("table_row_h", 0.66),
                       widths=s.get("table_widths"))
            if s.get("stats"):
                _stats(sl, s["stats"])
            if kind == "arch":
                _arch(sl)
        if kind != "title":
            _footer(sl, n, total, s["who"], dark=kind == "section")
        _fade(sl)
        sl.notes_slide.notes_text_frame.text = f"[{s['who']} · {TIMES[n - 1]}] {s['notes']}"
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
