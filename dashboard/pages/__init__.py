from .overview import create_overview
from .placeholder import create_placeholder
from dashboard.pages.network_designer import create_network_designer
from .scenarios import create_scenarios

PAGES = {
    "/": {
        "title": "Overview",
        "layout": create_overview,
    },
    "/network": {
        "title": "Network Designer",
        "layout": create_network_designer,
    },
    "/scenarios": {
        "title": "Scenarios",
        "layout": create_scenarios,
        # "layout": lambda: create_placeholder(
        #     "Scenarios",
        #     "Create, compare and manage optimization scenarios.",
        # ),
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