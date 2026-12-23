"""Make a stable metre-scale UV set before the FBX is written. Blender only."""
import json
import numpy as np
exec(Path(__file__).with_name('catalog.py').read_text())
flight_uv=None
def unwrap(name,m):
    global flight_uv
    kind,scale,*_=by_mesh[name]
    def field(items,key,n=1,dtype=np.float32):
        a=np.empty(len(items)*n,dtype=dtype)
        items.foreach_get(key,a)
        return a.reshape(-1,n) if n>1 else a
    coords=field(m.vertices,'co',3)
    assert np.isfinite(coords).all() and len(m.polygons),name
    norms=field(m.polygons,'normal',3)
    indices=field(m.loops,'vertex_index',1,np.int32)
    xyz=coords[indices].astype(np.float64)
    counts=field(m.polygons,'loop_total',1,np.int32)
    axis=np.repeat(np.abs(norms).argmax(axis=1),counts)
    x,y,z=xyz.T
    h=np.where(axis==0,y,x)
    v=np.where(axis==2,y,z)
    if kind in ('Riverbank','Square','SaltMarsh','StubbleField'):
        # Oblique projection keeps furrows off the world grid.
        h=.869*x+.495*y
        v=-.495*x+.869*y+.38*z
        h+=.135*np.sin(y*.82)+.22*np.cos(x*.39+y*.14)
        v+=.14*np.sin(x*.53)+.19*np.cos(y*.46)
    elif kind in ('Shipwright','CypressWood','Carpentry'):
        if name in ('Sweep','Paddle','Wharf'):pass
        else:h,v=v,h
        h*=1.33
    elif kind=='Bark':
        v*=.75
    elif kind=='Plumage':
        h,v=x+.29*z,y+.32*z
    layer=m.uv_layers.new(name='SurfaceUV')
    uv=np.stack((h/scale,v/scale),axis=1).astype(np.float32)
    if kind=='Plumage':
        if flight_uv is None:flight_uv=uv.copy()
        assert flight_uv.shape==uv.shape
        uv=flight_uv
    layer.data.foreach_set('uv',uv.ravel())
    # Keep sharp corners on hard surfaces, preserve the smooth shade of skin.
    if kind in ('Carpentry','Limewash','Shipwright','CypressWood','Forged','Bark','Leather'):
        m.set_sharp_from_angle(angle=math.radians(48))
    m.update()
    summary={'model':name,'profile':kind,'vertices':len(coords),'triangles':int(sum(counts)-2*len(counts)),'size_m':np.round(np.ptp(coords,axis=0).astype(float),3).tolist(),'uv_corners':len(layer.data)}
    assert len(layer.data)==len(m.loops)
    (folder/(name+'.json')).write_text(json.dumps(summary))
