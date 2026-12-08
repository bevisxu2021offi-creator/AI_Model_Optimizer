"""Usage (V3.2 "My Usage")."""
from src import frame
from src.product_ui import usage_page

value = frame.enter("My Usage")
usage_page(value["state"].usage, hosted=value["hosted"])
