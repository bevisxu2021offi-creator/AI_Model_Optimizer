"""Recommend (home)."""
from src import frame
from src.ui import recommend

value = frame.enter("Recommend", heading=False)
recommend.page(value["db_path"], value["demo"], value["hosted"])
