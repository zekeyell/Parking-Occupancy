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
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

FIG = Path("reports/figures")
# Palette: night-navy with parking-sign amber and a teal accent.
NAVY, NAVY2 = RGBColor(0x0B, 0x1F, 0x3A), RGBColor(0x16, 0x32, 0x5C)
TEAL, AMBER = RGBColor(0x14, 0xB8, 0xA6), RGBColor(0xF5, 0xA5, 0x24)
BG, CARD, LINE = RGBColor(0xF4, 0xF7, 0xFB), RGBColor(0xFF, 0xFF, 0xFF), RGBColor(0xD9, 0xE2, 0xEC)
INK, MUTED, WHITE = RGBColor(0x1E, 0x29, 0x3B), RGBColor(0x64, 0x74, 0x8B), RGBColor(0xFF, 0xFF, 0xFF)
SOFT_TEAL = RGBColor(0xD5, 0xF5, 0xF1)
FONT = "Segoe UI"
EZ, JO = "Ezekiel", "Jose"
PRESENTER_COLOR = {EZ: TEAL, JO: AMBER, "Both": NAVY2}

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
    dict(kind="section", title="The data", sub="From 42.7 million sensor records to hourly occupancy", who=EZ,
         notes="Section 1: data understanding and preparation."),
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
    dict(kind="section", title="Modeling", sub="Features, time-based split, three models", who=EZ,
         notes="Section 2: how the models were built and tuned."),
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
    dict(kind="section", title="Results", sub="Scored once on 16–31 May 2019, never seen before", who=JO,
         notes="Section 3: test-set results (T9)."),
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
    dict(title="Demo", who=JO, bullets=["Pick a zone, day and hour → predicted occupancy", "Uses the saved models"],
         notes="Jose shows the T12 Streamlit demo here (CRISP-DM deployment). If it is not ready, skip this slide."),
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


W, H = Inches(13.333), Inches(7.5)


def _box(slide, shape, x, y, w, h, fill, line=None, radius=None):
    s = slide.shapes.add_shape(shape, x, y, w, h)
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb, s.line.width = line, Pt(1)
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


def _parking_badge(slide, x, y, d):
    """Round amber 'P' sign: the deck's logo."""
    c = _box(slide, MSO_SHAPE.OVAL, x, y, d, d, AMBER)
    _write(c, ["P"], int(d / Inches(1) * 40), NAVY, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)


def _footer(slide, n, total, who, dark=False):
    color = PRESENTER_COLOR.get(who, TEAL)
    chip = _box(slide, MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(6.92), Inches(2.1), Inches(0.36), color,
                radius=0.5)
    _write(chip, [f"Presenter: {who}"], 11, WHITE if color != AMBER else NAVY, True, PP_ALIGN.CENTER,
           MSO_ANCHOR.MIDDLE)
    _text(slide, Inches(9.2), Inches(6.9), Inches(3.5), Inches(0.4), [f"{n} / {total}"], 11,
          WHITE if dark else MUTED, False, PP_ALIGN.RIGHT)


def _title_bar(slide, title):
    _box(slide, MSO_SHAPE.RECTANGLE, 0, 0, Inches(0.22), H, TEAL)
    _text(slide, Inches(0.6), Inches(0.35), Inches(11.2), Inches(0.9), [title], 30, NAVY, True)
    _box(slide, MSO_SHAPE.RECTANGLE, Inches(0.7), Inches(1.18), Inches(1.0), Inches(0.07), AMBER)
    _parking_badge(slide, Inches(12.35), Inches(0.4), Inches(0.6))


def _cover(slide, s):
    _background(slide, NAVY)
    _box(slide, MSO_SHAPE.RECTANGLE, 0, Inches(6.6), W, Inches(0.9), NAVY2)
    for k in range(6):  # stylised parking-bay lines on the right
        _box(slide, MSO_SHAPE.RECTANGLE, Inches(9.4 + 0.62 * k), Inches(0.9), Inches(0.07), Inches(1.6), AMBER)
    _parking_badge(slide, Inches(0.8), Inches(0.9), Inches(1.1))
    _text(slide, Inches(0.8), Inches(2.45), Inches(11.5), Inches(2.1), [s["title"]], 42, WHITE, True,
          anchor=MSO_ANCHOR.BOTTOM)
    _box(slide, MSO_SHAPE.RECTANGLE, Inches(0.9), Inches(4.7), Inches(1.6), Inches(0.08), TEAL)
    _text(slide, Inches(0.8), Inches(4.95), Inches(11.5), Inches(1.6), s["sub"].split("\n"), 20,
          RGBColor(0xC7, 0xD2, 0xE0))


def _section(slide, s, idx):
    _background(slide, NAVY)
    _text(slide, Inches(0.9), Inches(2.0), Inches(3), Inches(1.4), [f"0{idx}"], 80, AMBER, True)
    _text(slide, Inches(0.9), Inches(3.35), Inches(11), Inches(1.2), [s["title"]], 48, WHITE, True)
    _box(slide, MSO_SHAPE.RECTANGLE, Inches(1.0), Inches(4.55), Inches(1.4), Inches(0.08), TEAL)
    _text(slide, Inches(0.9), Inches(4.8), Inches(11), Inches(1), [s["sub"]], 22, RGBColor(0xC7, 0xD2, 0xE0))
    _parking_badge(slide, Inches(11.6), Inches(0.7), Inches(0.9))


def _bullets(slide, items):
    """Each bullet as a white card with a numbered teal circle; 2 columns when there are many."""
    cols = 2 if len(items) > 4 else 1
    rows = -(-len(items) // cols)
    x0, y0, gap = Inches(0.7), Inches(1.55), Inches(0.22)
    cw = (Inches(12.0) - gap * (cols - 1)) / cols
    ch = min(Inches(1.15), (Inches(5.15) - gap * (rows - 1)) / rows)
    for k, item in enumerate(items):
        c, r = divmod(k, rows)
        x, y = int(x0 + c * (cw + gap)), int(y0 + r * (ch + gap))
        _box(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, int(cw), int(ch), CARD, LINE, radius=0.12)
        d = Inches(0.5)
        num = _box(slide, MSO_SHAPE.OVAL, x + Inches(0.22), y + int((ch - d) / 2), d, d, TEAL)
        _write(num, [str(k + 1)], 16, WHITE, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
        _text(slide, x + Inches(0.85), y, int(cw - Inches(1.0)), int(ch), [item], 18 if cols == 1 else 16, INK,
              anchor=MSO_ANCHOR.MIDDLE)


def _figure(slide, img):
    frame = _box(slide, MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.7), Inches(1.5), Inches(11.95), Inches(5.25), CARD,
                 LINE, radius=0.04)
    pic = slide.shapes.add_picture(str(img), 0, 0, height=Inches(4.95))
    if pic.width > Inches(11.6):
        ratio = Inches(11.6) / pic.width
        pic.width, pic.height = Inches(11.6), int(pic.height * ratio)
    pic.left = int(frame.left + (frame.width - pic.width) / 2)
    pic.top = int(frame.top + (frame.height - pic.height) / 2)


def _table(slide, rows):
    shape = slide.shapes.add_table(len(rows), len(rows[0]), Inches(1.3), Inches(1.7), Inches(10.7),
                                   Inches(0.68 * len(rows)))
    t = shape.table
    for ri, row in enumerate(rows):
        for ci, v in enumerate(row):
            c = t.cell(ri, ci)
            c.fill.solid()
            c.fill.fore_color.rgb = NAVY if ri == 0 else (SOFT_TEAL if ri == 1 else (CARD if ri % 2 else BG))
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            _write(c, [v], 20, WHITE if ri == 0 else INK, ri <= 1, PP_ALIGN.LEFT if ci == 0 else PP_ALIGN.CENTER,
                   MSO_ANCHOR.MIDDLE)
    _text(slide, Inches(1.3), Inches(1.7 + 0.68 * len(rows) + 0.15), Inches(10.7), Inches(0.5),
          ["Errors in occupancy percentage points; lower is better. Best model highlighted."], 13, MUTED)


def _stats(slide, stats):
    w, gap = Inches(3.75), Inches(0.35)
    for k, (big, label, sub) in enumerate(stats):
        x = int(Inches(0.75) + k * (w + gap))
        card = _box(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(1.9), w, Inches(3.9), CARD, LINE, radius=0.08)
        _box(slide, MSO_SHAPE.RECTANGLE, x, Inches(1.9), w, Inches(0.14), [TEAL, AMBER, NAVY2][k % 3])
        _text(slide, x, Inches(2.4), w, Inches(1.5), [big], 66, NAVY, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
        _text(slide, x, Inches(3.95), w, Inches(0.6), [label], 22, TEAL, True, PP_ALIGN.CENTER)
        _text(slide, x + Inches(0.25), Inches(4.6), w - Inches(0.5), Inches(1.0), [sub], 16, MUTED, False,
              PP_ALIGN.CENTER)
        del card


def build(out: Path) -> Path:
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H
    blank = prs.slide_layouts[6]
    total, section_no = len(SLIDES), 0
    for n, s in enumerate(SLIDES, 1):
        sl = prs.slides.add_slide(blank)
        kind = s.get("kind", "content")
        if kind == "title":
            _cover(sl, s)
        elif kind == "section":
            section_no += 1
            _section(sl, s, section_no)
        else:
            _background(sl, BG)
            _title_bar(sl, s["title"])
            if s.get("bullets"):
                _bullets(sl, s["bullets"])
            if s.get("fig"):
                _figure(sl, FIG / s["fig"])
            if s.get("table"):
                _table(sl, s["table"])
            if s.get("stats"):
                _stats(sl, s["stats"])
        if kind != "title":
            _footer(sl, n, total, s["who"], dark=kind == "section")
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
