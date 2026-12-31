from core import ui
from data import db
from tabs.physical.view import calendar
from tabs.budget.view import total
from tabs.nutrition.view import meal_sheet
from tabs.nutrition.model import advise

def view(app):
    store = app["db"]
    workouts = db.rows(store, "workouts")
    eaten, target, verdict = advise(db.rows(store, "meals"), app["goal"])
    wallets = db.rows(store, "wallets")
    debt = -sum(w["balance"] for w in wallets if w["balance"] < 0)
    goals = sum(w["balance"] for w in wallets if w["type"] == "goal")
    budget_status = ("Create a wallet to start tracking goals and debt." if not wallets
                     else "Goals cover your debt." if goals >= debt
                     else "Debt is bigger than your goals.")
    return ui.page(
        ui.card(ui.label("Workout consistency", 15, bold=True),
                calendar(workouts) if workouts else ui.label("No workouts logged yet.", color=ui.MUTED)),
        ui.card(ui.label("Market data", 13, ui.MUTED), ui.label("Not connected", 24, ui.MUTED, True),
                ui.button("View market data status", lambda: app["go"]("Stocks"), ui.BLUE)),
        ui.card(ui.label("Today's food", 13, ui.MUTED), ui.label(f"{eaten:,} of {target:,} kcal", 24, bold=True), ui.bar(eaten / target, ui.UP),
                ui.label(verdict, 13, ui.MUTED), ui.button("Quick add or photo", lambda: meal_sheet(app))),
        ui.card(ui.label("Budget health", 13, ui.MUTED), ui.label(ui.peso(total(app)), 28, bold=True),
                ui.label(f"Goals {ui.peso(goals)}. Debt {ui.peso(debt)}.", 13),
                ui.label(budget_status, 13, ui.MUTED if not wallets else ui.UP if goals >= debt else ui.DOWN),
                ui.button("Open budget", lambda: app["go"]("Budget"))))
