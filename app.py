from dash import Dash
from dashboard.layout import create_layout
from callbacks.app_callbacks import (register_navigation, register_overview,
                                     register_network_designer, register_data,
                                     register_interface, register_scenarios)

app = Dash(__name__, title="Optimization Lab", update_title="Calculating...",
           suppress_callback_exceptions=True)
server = app.server
app.layout = create_layout

register_navigation(app)
register_overview(app)
register_network_designer(app)
register_data(app)
register_interface(app)
register_scenarios(app)

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=8050)
