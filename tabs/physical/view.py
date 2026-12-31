import time
from datetime import date, timedelta
from kivy.clock import Clock
from kivy.graphics import Color, RoundedRectangle, Ellipse
from kivy.metrics import dp
from kivy.uix.widget import Widget
from core import ui
from data import db
from tabs.physical import model

LIBRARY = {"Gym": ["Bench press", "Squat", "Deadlift", "Lat pulldown"], "Calisthenics": ["Push-up", "Pull-up", "Dip", "Pistol squat"],
           "Plyometrics": ["Box jump", "Burpee", "Jump lunge"], "Qigong": ["Eight Brocades", "Standing post"],
           "Yoga": ["Sun salutation", "Warrior II", "Bridge"], "Pilates": ["Hundred", "Roll-up", "Leg circle"],
           "Aerobics": ["Zumba", "Jumping jacks", "Step aerobics"], "Daily chores": ["Washing dishes", "Cleaning", "Laundry", "Carrying water"]}
BY_MUSCLE = {"Shoulders": ["Overhead press", "Lateral raise"], "Chest": ["Bench press", "Push-up"], "Back": ["Pull-up", "Row"],
             "Biceps": ["Curl", "Chin-up"], "Triceps": ["Dip", "Pushdown"], "Abs": ["Plank", "Hundred"], "Glutes": ["Hip thrust", "Bridge"],
             "Quads": ["Squat", "Lunge"], "Hamstrings": ["Romanian deadlift", "Leg curl"], "Calves": ["Calf raise", "Jump rope"]}
# muscle: (view, [(x, y, width, height) on a 100-wide, 200-tall figure]); view 0 front, 1 back
SHAPES = {"Shoulders": (0, [(20, 148, 17, 17), (63, 148, 17, 17)]), "Chest": (0, [(35, 135, 14, 24), (51, 135, 14, 24)]),
          "Biceps": (0, [(18, 115, 13, 30), (69, 115, 13, 30)]), "Abs": (0, [(38, 95, 24, 37)]), "Quads": (0, [(34, 45, 14, 46), (52, 45, 14, 46)]),
          "Back": (1, [(34, 112, 32, 52)]), "Triceps": (1, [(19, 115, 13, 40), (68, 115, 13, 40)]), "Glutes": (1, [(34, 88, 15, 21), (51, 88, 15, 21)]),
          "Hamstrings": (1, [(34, 46, 14, 39), (52, 46, 14, 39)]), "Calves": (1, [(35, 5, 12, 37), (53, 5, 12, 37)])}

def calendar(workouts, weeks=17):
    w = Widget(size_hint_y=None, height=dp(110))
    start = date.today() - timedelta(date.today().weekday() + 7 * (weeks - 1))
    totals = {}
    for k in workouts:
        totals[k["day"]] = totals.get(k["day"], 0) + k["sets"]
    def draw(*a):
        w.canvas.clear()
        cell = min(w.width / weeks, w.height / 7)
        with w.canvas:
            for i in range(weeks * 7):
                day = start + timedelta(i)
                if day > date.today():
                    break
                s = totals.get(day, 0)
                Color(*ui.hx(ui.LINE if not s else "#14694F" if s < 3 else ui.UP if s < 5 else "#7CF0C4"))
                RoundedRectangle(pos=(w.x + i // 7 * cell, w.y + w.height - (i % 7 + 1) * cell), size=(cell - dp(3), cell - dp(3)), radius=[dp(3)])
    w.bind(pos=draw, size=draw)
    return w

def log_sheet(app, exercise, muscle):
    sets, reps, load = ui.field("Sets (or rounds)", True), ui.field("Reps (or minutes)", True), ui.field("Load in kg", True)
    def save():
        if ui.number(sets) > 0:
            db.add(app["db"], "workouts", day=date.today(), exercise=exercise, muscle=muscle,
                   sets=int(ui.number(sets)), reps=int(ui.number(reps)), load=ui.number(load))
            m.dismiss(); app["refresh"]()
    m = ui.sheet(exercise, sets, reps, load, ui.button("Save workout", save, ui.ACCENT, ui.BG))

def pick_sheet(app, title, names, muscle):
    ui.sheet(title, *[ui.button(n, lambda n=n: log_sheet(app, n, muscle)) for n in names])

def body(app, workouts):
    w, fill = Widget(size_hint_y=None, height=dp(330)), model.colors(workouts)
    hits = []
    def draw(*a):
        w.canvas.clear(); hits.clear()
        unit = min(w.height / 200, w.width / 200)
        with w.canvas:
            for side in (0, 1):
                left = w.x + w.width / 2 + (side - 1) * 100 * unit
                Color(*ui.hx(ui.LINE))
                Ellipse(pos=(left + 40 * unit, w.y + 170 * unit), size=(20 * unit, 24 * unit))
                for muscle, (s, parts) in SHAPES.items():
                    if s == side:
                        for x, y, wd, ht in parts:
                            pos, size = (left + x * unit, w.y + y * unit), (wd * unit, ht * unit)
                            Color(*ui.hx(fill[muscle]))
                            RoundedRectangle(pos=pos, size=size, radius=[5 * unit])
                            hits.append((muscle, pos, size))
    def tap(_, touch):
        for muscle, (x, y), (wd, ht) in hits:
            if x <= touch.x <= x + wd and y <= touch.y <= y + ht:
                touch.ud["muscle"] = muscle
    def release(_, touch):
        muscle = touch.ud.pop("muscle", None)
        if muscle and abs(touch.y - touch.oy) < dp(10):
            pick_sheet(app, muscle, BY_MUSCLE[muscle], muscle)
    w.bind(pos=draw, size=draw, on_touch_down=tap, on_touch_up=release)
    return w

def timer_card(app):
    presets = {"Strength 180s": 180, "Hypertrophy 90s": 90, "Endurance 45s": 45}
    show, seconds = ui.label("Ready", 28, bold=True, align="center"), ui.field("Custom seconds", True)
    def start(s):
        app["timer_end"] = time.time() + s
    def update(*a):
        if app.get("timer_end"):
            left = int(app["timer_end"] - time.time() + 0.99)
            show.text = f"{left}s" if left > 0 else "Time. Next set."
    update()
    app["events"].append(Clock.schedule_interval(update, 0.25))
    return ui.card(ui.label("Workout timer", 17, bold=True), show, ui.row(*[ui.button(n, lambda s=s: start(s), h=36) for n, s in presets.items()]),
                   ui.row(seconds, ui.button("Start custom", lambda: start(ui.number(seconds)), ui.BLUE)))

def view(app):
    workouts = db.rows(app["db"], "workouts")
    library = [ui.button(c, lambda c=c, n=n: pick_sheet(app, c, n, "Daily" if c == "Daily chores" else "General")) for c, n in LIBRARY.items()]
    height, weight, bmi = ui.field("Height (cm)", True), ui.field("Weight (kg)", True), ui.label("Enter both, then calculate.")
    def calc():
        h, k = ui.number(height) / 100, ui.number(weight)
        if h and k:
            v = k / h / h
            bmi.text = f"BMI {v:.1f}: " + ("underweight" if v < 18.5 else "healthy range" if v < 23 else "overweight" if v < 27.5 else "obese") + " (Asian cut-offs)"
    scale = ui.row(*[ui.box(ui.label(" ", 4), color=c) for c in model.RAINBOW])
    return ui.page(ui.card(ui.label("Workout consistency", 15, bold=True), calendar(workouts)),
                   ui.card(ui.label("Muscle map: tap a muscle", 15, bold=True), ui.row(ui.label("Front", align="center"), ui.label("Back", align="center")),
                           body(app, workouts), scale, ui.row(ui.label("Most trained", 11, ui.MUTED), ui.label("Least", 11, ui.MUTED, align="right")),
                           ui.label(model.plan(workouts), color=ui.ACCENT)),
                   timer_card(app), ui.label("Activity library", 17, bold=True),
                   *[ui.row(*library[i:i + 2]) for i in range(0, len(library), 2)],
                   ui.card(ui.label("BMI calculator", 17, bold=True), height, weight, ui.button("Calculate BMI", calc, ui.BLUE), bmi))
