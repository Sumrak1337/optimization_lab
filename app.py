from dash import Dash

from dashboard.layout import create_layout
from callbacks.navigation import register_navigation_callbacks

app = Dash(
    __name__,
    title="Optimization Lab",
    update_title="Calculating...",
    suppress_callback_exceptions=True,
)

server = app.server
app.layout = create_layout

register_navigation_callbacks(app)


if __name__ == '__main__':
    app.run(debug=True, host="127.0.0.1", port=8050)
