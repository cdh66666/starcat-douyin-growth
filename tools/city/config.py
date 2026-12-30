"""Compile the persistent registry into coordinates for the city shot."""

import json
from pathlib import Path

data = json.loads(Path("world/city.json").read_text())
assets = data["assets"]
states = data["revisions"]
a, b = states[:2]
assert len(states) == data["revision"] and [x["id"] for x in states] == list(range(1, len(states) + 1))


def pos(k):
    obj = assets[k]
    base = pos(obj["parent"]) if "parent" in obj else (0, 0, 0)
    return [u + v for u, v in zip(obj["xyz"], base)]


def vec(k, v):
    return "const V " + k + " = {" + ", ".join(map(str, v)) + "};"


tower = assets["T01"]
assert pos("BR01") == [0, 0, 0] and assets["BR01"]["end"] == [100, 0, 0]
assert pos("RR01") == [50, 24, -1]
assert abs(pos("W20")[2] - pos("R02")[2] - (tower["floors"] - 1) * tower["pitch"]) < 1e-6
assert b["R02"] == "W20" and not b["order_delivered"] and b["lift"] == "out_of_service"
lines = [vec(k, pos(k)) for k in ("BR01", "T01", "L01", "W20", "R02", "RR01")]
lines += [vec("startRover", a["R01"]), vec("endRover", b["R01"]), vec("tool", assets["C01"]["xyz"])]
lines += [f"const int floors={tower['floors']};", f"const float pitchFloor={tower['pitch']};"]
p = Path("build/city")
p.mkdir(parents=True, exist_ok=True)
(p / "coordinates.h").write_text("\n".join(lines) + "\n")
