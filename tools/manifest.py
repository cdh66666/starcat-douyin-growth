"""Inventory pending media without publication or network access."""
import json, hashlib
from pathlib import Path
from shorts.batch import files
comic='S01E01_最后一颗鱼丸'
reach='EXP01_百米机械臂'
folders={reach:'v1',comic:'v1','20261230_01_第四颗':'v2',**{name:'v2' for name in files.values()}}
out=[]
for name,version in folders.items():
    root=Path('review')/name
    submitted=name==reach
    state='已获批准、已提交、平台审核中' if submitted else '待审核'
    assert (root/'status.txt').read_text().strip()==state
    item={'version':version,'id':name,'state':state,'published':None if submitted else False,
          'approved':submitted,'submitted':submitted,
          'type':'AI 生成三维虚构工程实验' if name==reach else 'AI 原创动态漫画' if name==comic else 'AI 辅助原创 3D 概念演示','artifacts':[]}
    for file in ('final.mp4','cover.jpg','caption.md','provenance.md','qa.md','status.txt') + (('storyboard.jpg',) if name==reach else ()):
        path=root/file
        item['artifacts'].append({'path':path.as_posix(),'bytes':path.stat().st_size,
                                  'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
    assert item['artifacts'][0]['sha256'] in (root/'qa.md').read_text(), 'Review this render before updating the manifest'
    out.append(item)
Path('manifest.json').write_text(json.dumps({'episodes':out},ensure_ascii=False,indent=2)+'\n')
