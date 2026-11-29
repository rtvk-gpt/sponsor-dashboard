"""Entry point. Local: `python app.py`. Production: `gunicorn app:server`."""

import os

from dash import Dash

import callbacks
from data import event
import layout
import llm_proxy
import theme  # noqa: F401  (registers the Plotly template)

app = Dash(__name__, title=f"Sponsor Dashboard · {event().event_name}")
server = app.server
app.layout = layout.build
callbacks.register(app)
llm_proxy.register(
    server
)  # /hub (dark single-file dashboard) + /api/llm/* (keys from env secrets)

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", 8050)),
        debug=os.getenv("DEBUG") == "1",
    )
