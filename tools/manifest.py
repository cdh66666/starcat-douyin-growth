"""Inventory pending media without publication or network access."""
import json, hashlib
from pathlib import Path
from shorts.batch import files
comic='S01E01_最后一颗鱼丸'
folders={comic:'v1','20261230_01_第四颗':'v2',**{name:'v2' for name in files.values()}}
out=[]
for name,version in folders.items():
    root=Path('review')/name
    assert (root/'status.txt').read_text().strip()=='待审核'
    item={'version':version,'id':name,'state':'待审核','published':False,
          'type':'AI 原创动态漫画' if name==comic else 'AI 辅助原创 3D 概念演示','artifacts':[]}
    for file in ('final.mp4','cover.jpg','caption.md','provenance.md','qa.md','status.txt'):
        path=root/file
        item['artifacts'].append({'path':path.as_posix(),'bytes':path.stat().st_size,
                                  'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
    assert item['artifacts'][0]['sha256'] in (root/'qa.md').read_text(), 'Review this render before updating the manifest'
    out.append(item)
Path('manifest.json').write_text(json.dumps({'episodes':out},ensure_ascii=False,indent=2)+'\n')
