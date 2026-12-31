from kivy.metrics import dp
from core import ui
from assistant.model import answer

def toggle(app):
    if app.get("drawer"):
        app["root"].remove_widget(app.pop("drawer"))
        return
    question, reply = ui.field("Ask about your day"), ui.label("Hi. Ask: How am I doing?")
    ask = lambda *a: setattr(reply, "text", answer(app, question.text or "how am i doing"))
    question.bind(on_text_validate=ask)
    panel = ui.page(ui.row(ui.label("Optly assistant", 17, bold=True), ui.button("Hide", lambda: toggle(app), h=32)),
                    question, ui.button("How am I doing?", ask, ui.ACCENT, ui.BG), reply)
    ui.paint(panel, "#223A5E", 20)
    panel.size_hint, panel.pos_hint = (0.94, None), {"center_x": 0.5, "top": 0.91}
    panel.height = dp(330)
    app["drawer"] = panel
    app["root"].add_widget(panel)  # not modal: the page below stays clickable
