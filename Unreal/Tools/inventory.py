"""Create a printable audit trail for every generated mesh and its surface."""
from pathlib import Path
import csv,json,os
exec(Path(__file__).with_name('catalog.py').read_text())
root=Path(__file__).resolve().parents[1]
folder=Path(os.environ['BAYOU_FBX'])
rows=[]
for mesh in sorted(by_mesh):
    s=json.loads((folder/(mesh+'.json')).read_text())
    assert s['model']==mesh and s['triangles']>0 and s['uv_corners']>=s['triangles']
    kind,_,source,*_=by_mesh[mesh]
    assert s['profile']==kind
    rows.append([mesh,kind,s['vertices'],s['triangles'],*s['size_m'],s['uv_corners'],'https://polyhaven.com/a/'+source])
with (root/'Model inventory.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['Mesh','Surface','Vertices','Triangles','X (m)','Y (m)','Z (m)','UV corners','Source scan'])
    w.writerows(rows)
print(len(rows),'meshes',sum(row[3] for row in rows),'authoring triangles')
