from .overview import create_overview
from .placeholder import create_placeholder
from dashboard.pages.network_designer import create_network_designer
from .scenarios import create_scenarios
from dashboard.pages.data import create_data_page
from dashboard.pages.interactive_interface import create_interface_page

PAGES = {
    "/": {
        "title": "Overview",
        "layout": create_overview,
    },
    "/network": {
        "title": "Network Designer",
        "layout": create_network_designer,
    },
    "/data": {
        "title": "Data",
        "layout": create_data_page,
    },
    "/interface": {
        "title": "Interactive Interface",
        "layout": create_interface_page,
    },
    "/scenarios": {
        "title": "Scenarios",
        "layout": create_scenarios,
    },
    "/optimization": {
        "title": "Optimization Lab",
        "layout": lambda: create_placeholder(
            "Optimization Lab",
            "Run optimization models and inspect algorithm behavior.",
        ),
    },
    "/analytics": {
        "title": "Analytics",
        "layout": lambda: create_placeholder(
            "Analytics",
            "Explore network performance and optimization results.",
        ),
    },
    "/settings": {
        "title": "Settings",
        "layout": lambda: create_placeholder(
            "Settings",
            "Configure your workspace.",
        ),
    },
}