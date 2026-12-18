from dash import Dash

from dashboard.layout import create_layout
from callbacks.navigation import register_navigation_callbacks
from callbacks.network import register_network_callbacks, register_node_callbacks, register_edge_callbacks, register_edge_options_callback, register_graph_callbacks, register_node_selection_callback, register_node_edit_callback, register_edge_selection_callback,register_edge_edit_callback, register_node_position_callback, register_saved_networks_callback, register_open_network_callback, register_node_delete_callback, register_edge_delete_callback, register_product_callbacks, register_period_callbacks, register_activity_options_callback
from callbacks.activities import register_activity_callbacks

app = Dash(
    __name__,
    title="Optimization Lab",
    update_title="Calculating...",
    suppress_callback_exceptions=True,
)

server = app.server
app.layout = create_layout

register_navigation_callbacks(app)
register_network_callbacks(app)
register_node_callbacks(app)
register_edge_callbacks(app)
register_edge_options_callback(app)
register_graph_callbacks(app)
register_node_selection_callback(app)
register_node_edit_callback(app)
register_edge_selection_callback(app)
register_edge_edit_callback(app)
register_node_position_callback(app)
register_saved_networks_callback(app)
register_open_network_callback(app)
register_node_delete_callback(app)
register_edge_delete_callback(app)
register_product_callbacks(app)
register_period_callbacks(app)
register_activity_options_callback(app)

register_activity_callbacks(app)


if __name__ == '__main__':
    app.run(debug=True, host="127.0.0.1", port=8050)
