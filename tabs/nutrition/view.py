import time
from datetime import date
from kivy.clock import Clock
from kivy.uix.filechooser import FileChooserListView
from kivy.metrics import dp
from core import ui
from data import db
from tabs.nutrition.model import advise, guess_photo

FOODS = {"Chicken adobo, 1 cup": (380, 30), "Pork sinigang, 1 bowl": (340, 24), "Tinola, 1 bowl": (250, 27), "Kare-kare, 1 cup": (480, 25),
         "White rice, 1 cup": (205, 4), "Pancit canton, 1 plate": (420, 14), "Lumpiang shanghai, 4 pcs": (320, 13), "Tapsilog, 1 plate": (680, 32),
         "Pinakbet, 1 cup": (160, 6), "Boiled egg, 1": (78, 6), "Banana saba, 1": (110, 1), "Pandesal, 2 pcs": (240, 8)}

def add_meal(app, name, kcal, protein=0, photo=""):
    if name and kcal > 0:
        db.add(app["db"], "meals", day=date.today(), name=name, kcal=int(kcal), protein=int(protein), photo=photo)
        app["refresh"]()

def meal_sheet(app):
    name, kcal, picked = ui.field("Meal name"), ui.field("Calories", True), ui.label("No photo chosen", 12, ui.MUTED)
    chooser = FileChooserListView(filters=["*.jpg", "*.jpeg", "*.png"], size_hint_y=None, height=dp(180))
    photo = {"path": ""}
    def choose(_, selection):
        if selection:
            photo["path"] = selection[0]
            guess = guess_photo(selection[0], db.rows(app["db"], "meals"))
            picked.text = f"Looks like {guess[0]}" if guess else "Photo added. Label 3 different meals to start guessing."
            if guess:
                name.text, kcal.text = guess[0], str(guess[1])
    chooser.bind(selection=choose)
    def save():
        add_meal(app, name.text, ui.number(kcal), photo=photo["path"]); m.dismiss()
    m = ui.sheet("Log a meal", name, kcal, ui.label("Photo of the meal", 13), chooser, picked, ui.button("Save meal", save, ui.ACCENT, ui.BG))

def library_sheet(app):
    search, results = ui.field("Search Filipino dishes"), ui.box(gap=6)
    def show(*a):
        results.clear_widgets()
        for n, (k, p) in FOODS.items():
            if search.text.lower() in n.lower():
                results.add_widget(ui.button(f"{n}  ({k} kcal)", lambda n=n, k=k, p=p: (add_meal(app, n, k, p), m.dismiss())))
    search.bind(text=show)
    show()
    m = ui.sheet("Food library", ui.label("Values are rough estimates.", 12, ui.MUTED), search, results)

def run_card(app):
    clock, km = ui.label("00:00", 34, bold=True, align="center"), ui.field("Distance in km (enter when done)", True)
    def update(*a):
        s = int(time.time() - app["run_start"]) if app.get("run_start") else 0
        clock.text = f"{s // 60:02}:{s % 60:02}"
    def toggle():
        if app.get("run_start"):
            db.add(app["db"], "runs", day=date.today(), seconds=int(time.time() - app.pop("run_start")), km=ui.number(km))
        else:
            app["run_start"] = time.time()
        app["refresh"]()
    update()
    app["events"].append(Clock.schedule_interval(update, 1))
    runs = db.rows(app["db"], "runs")
    last = f"Last run: {runs[-1]['km']:.2f} km in {runs[-1]['seconds'] // 60} min" if runs else "No runs yet"
    on = bool(app.get("run_start"))
    return ui.card(ui.label("Quick run", 17, bold=True), clock, km,
                   ui.button("Finish run" if on else "Start run", toggle, ui.DOWN if on else ui.UP, h=52), ui.label(last, 12, ui.MUTED))

def view(app):
    meals = db.rows(app["db"], "meals")
    eaten, target, verdict = advise(meals, app["goal"])
    today = [m for m in meals if m["day"] == date.today()]
    goals = ui.chips(["Lose", "Keep", "Gain"], app["goal"], lambda g: (app.update(goal=g), app["refresh"]()))[0]
    return ui.page(ui.card(ui.label(f"{eaten:,} of {target:,} kcal", 28, bold=True), ui.bar(eaten / target, ui.UP),
                           ui.label(f"Protein {sum(m['protein'] for m in today)} g. {verdict}.", 13, ui.MUTED), goals),
                   ui.row(ui.button("Log meal or photo", lambda: meal_sheet(app), ui.ACCENT, ui.BG), ui.button("Food library", lambda: library_sheet(app))),
                   ui.card(*[ui.row(ui.label(m["name"]), ui.label(f"{m['kcal']} kcal", align="right")) for m in today] or [ui.label("Log your first meal today.")]),
                   run_card(app))
