from dashboard.pages.overview import create_overview
from dashboard.pages.network_designer import create_network_designer
from dashboard.pages.data import create_data_page
from dashboard.pages.interactive_interface import create_interface_page
from dashboard.pages.scenarios import create_scenarios

PAGES = {
    "/": ("Overview", create_overview),
    "/network": ("Network Designer", create_network_designer),
    "/data": ("Data", create_data_page),
    "/interface": ("Interactive Interface", create_interface_page),
    "/scenarios": ("Scenarios", create_scenarios),
}