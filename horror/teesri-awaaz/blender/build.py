import sys; src=open('cast.py').read(); i=src.index('h=globals()[who]()'); who=sys.argv[1]; sys.argv=[sys.argv[0],who,'10','10','1']
exec(src[:i]); h=globals()[who]()
from mathutils.kdtree import KDTree
bpy.context.view_layer.update()
if who=='nishi': pose(h,'head'); 
def bind(o,drop,smooth=14):
    """give a simulated cloth sheet skin weights copied from the nearest body skin, and un-pose it"""
    b=h.b; v,_=ev_nomask(b); N=13380; kd=KDTree(N); [kd.insert(v[i],i) for i in range(N)]; kd.balance(); bones=[x.name for x in h.rig.data.bones]; ix={n:i for i,n in enumerate(bones)}; me=o.data; n=len(me.vertices); W=np.zeros((n,len(bones)))
    for q in me.vertices:
        for g in b.data.vertices[kd.find(q.co)[1]].groups:
            nm=b.vertex_groups[g.group].name
            if nm in ix:
                while any(d in nm for d in drop) and h.rig.data.bones[nm].parent: nm=h.rig.data.bones[nm].parent.name
                W[q.index,ix[nm]]+=g.weight
    W/=W.sum(1,keepdims=True)+1e-9; E=np.array([e.vertices[:] for e in me.edges])
    for _ in range(smooth):
        A=W.copy(); c=np.ones(n); np.add.at(A,E[:,0],W[E[:,1]]); np.add.at(A,E[:,1],W[E[:,0]]); np.add.at(c,E.ravel(),1); W=A/c[:,None]
    keep=np.argsort(-W,1)[:,:6]; Z=np.zeros_like(W); np.put_along_axis(Z,keep,np.take_along_axis(W,keep,1),1); W=Z/Z.sum(1,keepdims=True)
    B=np.array([np.array(h.rig.pose.bones[x].matrix@h.rig.data.bones[x].matrix_local.inverted()) for x in bones]); M=np.einsum('vb,bij->vij',W,B); co=np.array([[*q.co,1] for q in me.vertices]); r=np.einsum('vij,vj->vi',np.linalg.inv(M),co)[:,:3]
    for j,x in enumerate(bones):
        q=[i for i in range(n) if W[i,j]>1e-4]
        if q:
            g=o.vertex_groups.new(name=x); [g.add([i],float(W[i,j]),'REPLACE') for i in q]
    me.vertices.foreach_set('co',r.ravel().astype(np.float32)); me.update(); a=o.modifiers.new('arm','ARMATURE'); a.object=h.rig; o.modifiers.move(len(o.modifiers)-1,0); o.parent=h.rig
if 'pallu' in h.parts: bind(h.parts['pallu'],('lowerarm','wrist','finger','metacarpal','upperarm') if who!='amma' else ('lowerarm','wrist','finger','metacarpal'))
for m in bpy.data.materials: m.name=who+'.'+m.name
for o in SC.objects: o.name=who+'.'+o.name if not o.name.startswith(who) else o.name
h.b['role']='body'; h.rig['role']='rig'; SC['who']=who
bpy.ops.wm.save_as_mainfile(filepath=S+f'film2/{who}.blend',compress=False); print(who,'saved',[o.name for o in SC.objects if o.type in('ARMATURE','CURVES') or 'pallu' in o.name],round(time.time()-t0))
