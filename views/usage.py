"""Usage (spec 4.3)."""
from types import SimpleNamespace

from src import frame
from src.ui import usage

value = frame.enter("My Usage", heading=False)
usage.page(SimpleNamespace(db_path=value["db_path"], demo=value["demo"], hosted=value["hosted"], state=value["state"]))
