from pathlib import Path
import csv,hashlib,zipfile
here=Path(__file__).resolve().parent
assert Path.cwd()==here
files=[Path('../model.py'),Path('../requirements.txt'),*sorted(f for f in Path('.').rglob('*') if f.is_file() and f.suffix!='.zip' and '__pycache__' not in f.parts)]
with zipfile.ZipFile('02I.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in files:z.write(f,f.resolve().relative_to(here.parent))
with zipfile.ZipFile('02I.zip') as z:
 assert z.testzip() is None
 rows=list(csv.DictReader(open('stock/review/geometry/meshes.csv')))
 assert len(rows)==17
 for row in rows:assert hashlib.sha256(z.read('02I/stock/'+row['file'])).hexdigest()==row['sha256']
 print(len(z.namelist()),'files checked;',len(rows),'mesh hashes match')
with zipfile.ZipFile('02I.zip') as z:
 import re
 for file in files:
  key=str(file.resolve().relative_to(here.parent))
  assert z.read(key)==file.read_bytes(),key
  if file.suffix=='.md':
   for target in re.findall(r'\]\(([^)]+)\)',file.read_text()):
    if '://' in target:continue
    path=(file.parent/target.split('#')[0]).resolve()
    assert str(path.relative_to(here.parent)) in z.namelist(),target
 meshes=list(csv.DictReader(open('Meshes.csv')))
 assert len(meshes)==17 and {r['File'] for r in meshes}=={'stock/'+r['file'] for r in rows}
 assert {r['File'] for r in meshes}=={str(p) for p in Path('stock').glob('*.stl')}
 bom=list(csv.DictReader(open('BOM.csv')))
 assert all(None not in r and all(r.values()) and sum(int(r[k]) for k in ('A','B','C','Shared'))>0 for r in bom)
 print(len(bom),'BOM rows checked. Archive contents and local document links verified.')
