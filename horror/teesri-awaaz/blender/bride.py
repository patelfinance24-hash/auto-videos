from house import *
n,g=Char('nishi'),Char('naina'); 
def mt(c,key): return next(m for o in c.obs for m in (o.data.materials if o.type=='MESH' else []) if m and key in m.name)
for a,b in(('skin','skin'),('eye','eye')):
    A,B=mt(n,'nishi_'+a),mt(g,'naina_'+b)
    for o in n.obs:
        if o.type=='MESH':
            for i,m in enumerate(o.data.materials):
                if m==A: o.data.materials[i]=B
for o in g.obs: o.hide_render=True
n.place(0,0,0); g.place(0,0,0)
hd=V((0,-.03,1.50)); area(hd+V((-.8,-1.2,.5)),hd,16,.7,(1,.9,.8)); area(hd+V((.9,-1,.1)),hd,6,.8,(1,.9,.8)); mesh('bg',[(-2,.8,0),(2,.8,0),(2,.8,3),(-2,.8,3)],[(0,1,2,3)],mat('bg',(.10,.07,.05),.9)); area((0,-.2,2.4),(0,.8,1.5),8,.6,(1,.9,.8))
setup(480,648,12,.9,4)
n.base={k:0 for k in n.base}
h=n.hair.data; P=n.H[:,:3]; F0=n.rig.pose.bones['eye.L'].head; print('eye',F0,n.rig.pose.bones['head'].tail)
bad=[]
off=[c.first_point_index for c in h.curves]+[len(h.points)]
for i in range(len(h.curves)):
    q=P[off[i]:off[i+1]]; w=q[(q[:,1]<F0.y+.05)&(q[:,2]<F0.z+.035)]
    if len(w) and np.abs(w[:,0]).min()<.075: bad.append(i)
print('cut',len(bad),'of',len(h.curves)); keep=np.ones(len(P),bool)
for i in bad: keep[off[i]:off[i+1]]=False
h.remove_curves(indices=bad); n.H=n.H[keep]; n.hw=n.hw[keep]
hd=V((0,F0.y,F0.z-.02)); bpy.ops.mesh.primitive_uv_sphere_add(radius=.0055,location=(0,-1,F0.z+.032)); bi=bpy.context.object; bi.data.materials.append(mat('bi',(.35,.01,.01),.5))
 

for c in(n,): c.reset(); c.x(mouthSmile=.25,browInnerUp=.2); c.blinks=False; c.ap(1.0)

dg=bpy.context.evaluated_depsgraph_get(); ok,l,*_=n.body.evaluated_get(dg).ray_cast(n.body.matrix_world.inverted()@V((0,-1,F0.z+.032)),V((0,1,0))); print(ok,l)
bi.hide_render=True
cam(hd+V((0,-1.25,.0)),hd+V((0,0,-.035)),85); SC.render.filepath=F+'bride_raw.png'; bpy.ops.render.render(write_still=True)
