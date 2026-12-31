from core import ui


def init(app):
    app.update(prices={}, symbol=None, open=[], message="", ticks=0)


def view(app):
    return ui.page(
        ui.card(
            ui.label("Market data unavailable", 18, bold=True),
            ui.label(
                "No market data provider is configured. Quotes, charts, signals, "
                "and trading are disabled rather than showing fabricated prices.",
                color=ui.MUTED,
            ),
        )
    )
