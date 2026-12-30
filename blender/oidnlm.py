import numpy as np,pyoidn
def dilate(a,mask,n):
    """boş pikselləri qonşu dolu piksellərin ortası ilə doldur"""
    a=a.copy(); m=mask.copy()
    for _ in range(n):
        s=np.zeros_like(a); c=np.zeros(m.shape,np.float32)
        for dy,dx in((0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)):
            mm=np.roll(m,(dy,dx),(0,1)); s+=np.roll(a,(dy,dx),(0,1))*mm[...,None]; c+=mm
        f=(~m)&(c>0); a[f]=s[f]/c[f][:,None]; m|=f
    return a
def oidn(a):
    a=np.ascontiguousarray(a,np.float32); out=np.zeros_like(a)
    with pyoidn.Device() as d:
        d.commit()
        with pyoidn.Filter(d,pyoidn.OIDN_FILTER_TYPE_RT_LIGHTMAP) as f:
            f.set_image('color',a,pyoidn.OIDN_FORMAT_FLOAT3); f.set_image('output',out,pyoidn.OIDN_FORMAT_FLOAT3); f.commit(); f.execute()
        e=d.get_error()
        if e: print('OIDN',e)
    return np.maximum(out,0)
