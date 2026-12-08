"""Check that the TypeSafe key works: one tiny Jev request.

  .venv/bin/python jev_check.py

The key is read from TYPESAFE_API_KEY, or from ~/.config/typesafe/api_key (one line, the key only).
"""
import os, sys
from pathlib import Path
from typesafe_sdk import Noul, TypeSafeClient

KEY_FILE = Path.home() / ".config/typesafe/api_key"
if "TYPESAFE_API_KEY" not in os.environ:
    if not KEY_FILE.exists():
        sys.exit("No key: set TYPESAFE_API_KEY or put the key in %s" % KEY_FILE)
    os.environ["TYPESAFE_API_KEY"] = KEY_FILE.read_text().strip()

with TypeSafeClient(model="jev-latest") as client:
    r = client.system_one(
        state={"observation": "The stent's outer diameter grew from 1.11 mm to 3.30 mm while its length fell from 10.9 mm to 9.5 mm."},
        questions={"shortened": Noul(instructions="Did the stent get shorter as it expanded?")},
    )
print("model:", r.model, "| P(yes) =", r.nouls["shortened"].noul, "| input tokens:", r.usage.input_tokens)
