from datetime import date
from core import ui
from data import db
from tabs.budget.model import recommend

REASONS = ["Food", "Snacks", "Rent", "Transport", "Bills", "Other"]

def total(app):
    return sum(w["balance"] for w in db.rows(app["db"], "wallets"))

def money_sheet(app, kind, wallet=None):
    names = [w["name"] for w in db.rows(app["db"], "wallets")]
    if not names:
        return
    if kind == "debt":
        names = [w["name"] for w in db.rows(app["db"], "wallets") if w["type"] == "debt"] or names
    picker, chosen = ui.chips(names, wallet or names[0], per_row=2)
    amount, note = ui.field("Amount in pesos", True), ui.field("Note (optional)")
    reasons, reason = ui.chips(REASONS, "Food")
    def save():
        cents = int(ui.number(amount) * 100)
        if cents <= 0:
            return
        w = next(x for x in db.rows(app["db"], "wallets") if x["name"] == chosen["value"])
        db.set_balance(app["db"], w, w["balance"] + (cents if kind == "deposit" else -cents))
        row = dict(day=date.today(), wallet=w["name"], kind=kind, cents=cents,
                   reason=reason["value"] if kind == "withdraw" else kind.title(), note=note.text)
        db.add(app["db"], "transactions", **row)
        if kind != "deposit":
            db.append_csv(row)
        m.dismiss(); app["refresh"]()
    extra = [reasons] if kind == "withdraw" else []
    m = ui.sheet(kind.title(), picker, amount, *extra, note, ui.button("Save " + kind, save, ui.ACCENT, ui.BG))

def wallet_sheet(app):
    name, target = ui.field("Wallet name"), ui.field("Goal target or debt owed (pesos)", True)
    types, kind = ui.chips(["goal", "debt", "cash", "stocks"], "goal", per_row=4)
    colors, color = ui.chips(["Blue", "Teal", "Coral", "Mango"], "Blue", per_row=4)
    def save():
        if not name.text:
            return
        value = int(ui.number(target) * 100)
        db.add(app["db"], "wallets", name=name.text, type=kind["value"], target=value,
               balance=-value if kind["value"] == "debt" else 0,
               color={"Blue": ui.BLUE, "Teal": ui.UP, "Coral": ui.DOWN, "Mango": ui.ACCENT}[color["value"]])
        m.dismiss(); app["refresh"]()
    m = ui.sheet("New wallet", name, types, colors, target, ui.button("Create wallet", save, ui.ACCENT, ui.BG))

def auto_sheet(app):
    income = ui.field("Monthly income (pesos)", True)
    result = ui.box()
    def run():
        result.clear_widgets()
        plan = recommend(db.rows(app["db"], "transactions"), int(ui.number(income) * 100))
        for reason, cents, action in plan:
            result.add_widget(ui.label(f"{reason}: {ui.peso(cents)} next month. {action}."))
        left = int(ui.number(income) * 100) - sum(p[1] for p in plan)
        result.add_widget(ui.label(f"Left for savings goals: {ui.peso(left)}", color=ui.ACCENT))
        result.add_widget(ui.button("Create these wallets", lambda: create(plan), ui.UP))
    def create(plan):
        have = {w["name"] for w in db.rows(app["db"], "wallets")}
        for reason, cents, _ in plan:
            if reason + " budget" not in have:
                db.add(app["db"], "wallets", name=reason + " budget", type="goal", color=ui.BLUE, balance=0, target=cents)
        m.dismiss(); app["refresh"]()
    m = ui.sheet("Auto-budget", income, ui.button("Forecast my spending", run, ui.ACCENT, ui.BG), result)

def view(app):
    wallets = db.rows(app["db"], "wallets")
    actions = ui.row(ui.button("Deposit", lambda: money_sheet(app, "deposit"), ui.UP),
                     ui.button("Withdraw", lambda: money_sheet(app, "withdraw"), ui.BLUE),
                     ui.button("Debt", lambda: money_sheet(app, "debt"), ui.DOWN))
    for button in actions.children:
        button.disabled = not wallets
    head = ui.card(ui.label("Total net balance", 13, ui.MUTED), ui.label(ui.peso(total(app)), 34, bold=True), actions)
    cards = []
    for w in wallets:
        kids = [ui.row(ui.label(w["name"], 15, bold=True), ui.label(ui.peso(w["balance"]), 17, w["color"], True, "right")),
                ui.label(w["type"].title(), 12, ui.MUTED)]
        if w["type"] == "goal" and w["target"]:
            kids.append(ui.bar(w["balance"] / w["target"], w["color"]))
        kids.append(ui.row(ui.button("Add money", lambda n=w["name"]: money_sheet(app, "deposit", n), h=34),
                           ui.button("Take out", lambda n=w["name"]: money_sheet(app, "withdraw", n), h=34)))
        cards.append(ui.card(*kids))
    return ui.page(head, ui.row(ui.button("Auto-budget", lambda: auto_sheet(app), ui.ACCENT, ui.BG), ui.button("New wallet", lambda: wallet_sheet(app))),
                   ui.label("Wallets", 17, bold=True),
                   *(cards or [ui.label("No wallets yet. Create one to start tracking your finances.", color=ui.MUTED)]))
