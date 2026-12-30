"""Inventory this single pending cut. No publication or network side effects."""
import json, hashlib
from pathlib import Path
root=Path('review/20261230_01_第四颗')
assert (root/'status.txt').read_text().strip()=='待审核'
out={'version':'v2','id':root.name,'state':'待审核','published':False,'type':'AI 辅助原创 3D 概念演示','artifacts':[]}
for name in ('final.mp4','cover.jpg','caption.md','provenance.md','qa.md','status.txt'):
    path=root/name
    out['artifacts'].append({'path':path.as_posix(),'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
Path('manifest.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
