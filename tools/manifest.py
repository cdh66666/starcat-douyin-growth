"""Inventory review and submission status without publication or network access."""

import hashlib
import json
from pathlib import Path

from shorts.batch import files

comic = "S01E01_最后一颗鱼丸"
reach = "EXP01_百米机械臂"
grip = "EXP02_四吸盘送餐车"
lift = "EXP03_下楼发电"
# Stop a re-render from silently inheriting the review status of the previous edit.
reviewed_digest = "371f7fa4cb0211841c28e5d1206303b1787995f188905a88674b0b101060c42b"
folders = {
    lift: "v1",
    grip: "v1",
    reach: "v1",
    comic: "v1",
    "20261230_01_第四颗": "v2",
    **{name: "v2" for name in files.values()},
}
out = []
for name, version in folders.items():
    root = Path("review") / name
    submitted = name == reach
    state = "已获批准、已提交、平台审核中" if submitted else "待审核"
    assert (root / "status.txt").read_text().strip() == state
    item = {
        "version": version,
        "id": name,
        "state": state,
        "published": None if submitted else False,
        "approved": submitted,
        "submitted": submitted,
        "type": "AI 生成三维虚构工程实验"
        if name in (reach, grip, lift)
        else "AI 原创动态漫画"
        if name == comic
        else "AI 辅助原创 3D 概念演示",
        "artifacts": [],
    }
    for file in (
        ("final.mp4", "cover.jpg", "caption.md", "provenance.md", "qa.md", "status.txt")
        + (("storyboard.jpg",) if name in (reach, grip, lift) else ())
        + (("light.mp4", "cover-3x4.jpg", "cover-4x3.jpg") if name in (grip, lift) else ())
    ):
        path = root / file
        item["artifacts"].append(
            {
                "path": path.as_posix(),
                "bytes": path.stat().st_size,
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            }
        )
    assert item["artifacts"][0]["sha256"] in (root / "qa.md").read_text(), (
        "Review this render before updating the manifest"
    )
    if submitted:
        assert item["artifacts"][0]["sha256"] == reviewed_digest, "New cut requires a separate review"
    if name in (grip, lift):
        assert item["artifacts"][-3]["sha256"] in (root / "qa.md").read_text()
    out.append(item)
Path("manifest.json").write_text(json.dumps({"episodes": out}, ensure_ascii=False, indent=2) + "\n")
