from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.modalview import ModalView
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget
from kivy.utils import get_color_from_hex as hx

BG, CARD, LINE, TEXT, MUTED = "#0D1626", "#17253B", "#243755", "#F3F6FB", "#93A6C4"
ACCENT, UP, DOWN, BLUE = "#FFC43D", "#22C08B", "#FF5A5F", "#3B82F6"

def peso(cents):
    return f"{'-' if cents < 0 else ''}₱{abs(cents) / 100:,.0f}"

def paint(w, color, radius=16):
    with w.canvas.before:
        Color(*hx(color))
        r = RoundedRectangle(radius=[dp(radius)])
    w.bind(pos=lambda *a: setattr(r, "pos", w.pos), size=lambda *a: setattr(r, "size", w.size))
    return w

def label(text, size=14, color=TEXT, bold=False, align="left", h=None):
    l = Label(text=text, font_size=sp(size), color=hx(color), bold=bold, halign=align, valign="middle",
              size_hint_y=None, height=dp(h or size * 1.8))
    l.bind(width=lambda *a: setattr(l, "text_size", (l.width, None)))
    if h is None:
        l.bind(texture_size=lambda *a: setattr(l, "height", max(dp(size * 1.8), l.texture_size[1])))
    return l

def button(text, fn, color=LINE, fg=TEXT, h=42):
    b = Button(text=text, font_size=sp(13), bold=True, color=hx(fg), background_normal="",
               background_down="", background_color=(0, 0, 0, 0), size_hint_y=None, height=dp(h), halign="center")
    paint(b, color, 12)
    b.bind(on_release=lambda *a: fn())
    return b

def box(*kids, vertical=True, color=None, pad=0, gap=8):
    b = BoxLayout(orientation="vertical" if vertical else "horizontal", padding=dp(pad), spacing=dp(gap), size_hint_y=None)
    if vertical:
        b.bind(minimum_height=b.setter("height"))
    else:
        b.height = max([k.height for k in kids] or [dp(40)])
    for k in kids:
        b.add_widget(k)
    return paint(b, color) if color else b

def card(*kids):
    return box(*kids, color=CARD, pad=14)

def row(*kids):
    return box(*kids, vertical=False)

def bar(frac, color=ACCENT):
    w = Widget(size_hint_y=None, height=dp(8))
    def draw(*a):
        w.canvas.clear()
        with w.canvas:
            Color(*hx(LINE)); RoundedRectangle(pos=w.pos, size=w.size, radius=[dp(4)])
            Color(*hx(color)); RoundedRectangle(pos=w.pos, size=(w.width * max(0, min(1, frac)), w.height), radius=[dp(4)])
    w.bind(pos=draw, size=draw)
    return w

def page(*kids):
    s = ScrollView(do_scroll_x=False, bar_width=0)
    s.add_widget(box(*kids, pad=14, gap=12))
    return s

def field(hint, numeric=False):
    return TextInput(hint_text=hint, multiline=False, input_filter="float" if numeric else None, size_hint_y=None,
                     height=dp(42), background_normal="", background_active="", background_color=hx(LINE),
                     foreground_color=hx(TEXT), cursor_color=hx(ACCENT), padding=[dp(10), dp(11)])

def number(widget):
    try:
        return float(widget.text)
    except ValueError:
        return 0.0

def chips(options, chosen, on_pick=None, per_row=3):
    state, buttons, lines = {"value": chosen}, {}, []
    def pick(o):
        state["value"] = o
        for k, b in buttons.items():
            b.opacity = 1 if k == o else 0.5
        if on_pick:
            on_pick(o)
    for o in options:
        buttons[o] = button(o, lambda o=o: pick(o), h=34)
        buttons[o].opacity = 1 if o == chosen else 0.5
    for i in range(0, len(options), per_row):
        lines.append(row(*[buttons[o] for o in options[i:i + per_row]]))
    return box(*lines, gap=6), state

def sheet(title, *kids):
    m = ModalView(size_hint=(0.96, 0.8), pos_hint={"center_x": 0.5, "y": 0.01}, background_color=(0, 0, 0, 0.6), background="")
    m.add_widget(paint(page(label(title, 20, bold=True), *kids, button("Close", lambda: m.dismiss())), CARD, 20))
    m.open()
    return m
