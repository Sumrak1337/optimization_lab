from .overview import create_overview
from .placeholder import create_placeholder


PAGES = {
    "/": {
        "title": "Overview",
        "layout": create_overview,
    },
    "/network": {
        "title": "Network Designer",
        "layout": lambda: create_placeholder(
            "Network Designer",
            "Create and configure your economic network.",
        ),
    },
    "/scenarios": {
        "title": "Scenarios",
        "layout": lambda: create_placeholder(
            "Scenarios",
            "Create, compare and manage optimization scenarios.",
        ),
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