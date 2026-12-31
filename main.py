from kivy.config import Config
Config.set("graphics", "width", "400")
Config.set("graphics", "height", "820")
from kivy.base import runTouchApp
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from core import ui
from data import db
from assistant import drawer
from tabs.home import view as home
from tabs.budget import view as budget
from tabs.stocks import view as stocks
from tabs.nutrition import view as nutrition
from tabs.physical import view as physical

TABS = {"Budget": budget, "Stocks": stocks, "Home": home, "Nutrition": nutrition, "Physical": physical}

def show(app, name=None):
    keep = None
    if name is None or name == app["tab"]:
        keep = app["content"].children[0].scroll_y if app["content"].children else None
    app["tab"] = name or app["tab"]
    for e in app["events"]:
        e.cancel()
    app["events"].clear()
    app["content"].clear_widgets()
    screen = TABS[app["tab"]].view(app)
    if keep is not None:
        screen.scroll_y = keep
    app["content"].add_widget(screen)
    app["title"].text = "Optly" if app["tab"] == "Home" else app["tab"]
    for n, b in app["nav"].items():
        b.color = ui.hx(ui.ACCENT if n == app["tab"] else ui.MUTED)

def layout(app, *a):
    wide = Window.width > dp(700)
    shell, nav = app["shell"], app["navbox"]
    shell.clear_widgets()
    shell.orientation = "horizontal" if wide else "vertical"
    nav.orientation = "vertical" if wide else "horizontal"
    nav.size_hint = (None, 1) if wide else (1, None)
    nav.width, nav.height = dp(150), dp(62)
    for b in app["nav"].values():
        b.size_hint_y = None
    for w in ([nav, app["main"]] if wide else [app["main"], nav]):
        shell.add_widget(w)

def build():
    app = {"db": db.connect(), "events": [], "tab": "Home", "goal": "Keep"}
    stocks.init(app)
    Window.clearcolor = ui.hx(ui.BG)
    app.update(root=FloatLayout(), shell=BoxLayout(), main=BoxLayout(orientation="vertical"), content=BoxLayout(),
               navbox=BoxLayout(padding=dp(6), spacing=dp(2)), title=ui.label("Optly", 24, bold=True, h=44))
    top = BoxLayout(size_hint_y=None, height=dp(64), padding=[dp(18), dp(10)])
    ai = ui.button("Ask AI", lambda: drawer.toggle(app), ui.ACCENT, ui.BG, 42)
    ai.size_hint_x, ai.width = None, dp(84)
    top.add_widget(app["title"]); top.add_widget(ai)
    app["main"].add_widget(top); app["main"].add_widget(app["content"])
    app["nav"] = {n: ui.button(n, lambda n=n: show(app, n), ui.CARD, h=50) for n in TABS}
    for b in app["nav"].values():
        b.font_size = "12sp"
        app["navbox"].add_widget(b)
    ui.paint(app["navbox"], ui.CARD, 0)
    app["root"].add_widget(app["shell"])
    app["go"] = lambda name: show(app, name)
    app["refresh"] = lambda: show(app)
    layout(app)
    Window.bind(width=lambda *a: layout(app))
    show(app, "Home")
    return app

if __name__ == "__main__":
    runTouchApp(build()["root"])
