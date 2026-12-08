"""Recommend (home)."""
from src import frame
from src.product_ui import onboarding_done, recommend_page

value = frame.enter("Recommend", heading=False)
recommend_page(value["db_path"], value["demo"], value["hosted"],
               show_onboarding=not value["demo"] and not onboarding_done(value["db_path"]))
