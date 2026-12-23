# finds a natural folded-arms pose for a rig: prints rotations for eng.hug
import bpy,sys,numpy as np
from mathutils import Matrix,Euler,Vector as V
from math import radians as rad
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
for o in list(bpy.data.objects):
    if o!=rig: bpy.data.objects.remove(o)
P=rig.pose.bones; P0={b.name:b.matrix_basis.to_quaternion() for b in P}
def app(q):
    for n,r in q.items():
        b=P[n]; b.rotation_mode='QUATERNION'; M=b.bone.matrix_local.to_3x3(); b.rotation_quaternion=(M.inverted()@Euler([rad(a) for a in r]).to_matrix()@M).to_quaternion()@P0[n]
    bpy.context.view_layer.update()
app({}); g=lambda n:P[n].head.copy()
for n in('upperarm01.L','lowerarm01.L','wrist.L','finger3-1.L','finger2-1.L','finger5-1.L','spine01','spine03','head','breast.L'):
    if n in P: print(n,[round(x,3) for x in g(n)])
sh=g('upperarm01.L'); el=g('lowerarm01.L'); L1=(sh-el).length; L2=(g('wrist.L')-el).length; print(L1,L2)
rng=np.random.default_rng(1)
for s,x,dz,dy in(('R',-1,.0,-.03),('L',1,-.045,0)):
    E=V((x*(abs(sh.x)+.045),sh.y-.05,sh.z-L1*.93)); Wt=V((-x*.075,sh.y-.205+dy,E.z+.045+dz))
    d=(Wt-E); W=E+d.normalized()*L2
    def cost(q):
        app({'upperarm01.'+s:q[:3],'lowerarm01.'+s:q[3:6],'lowerarm02.'+s:(0,q[6],0),'wrist.'+s:q[7:10]})
        w=g('wrist.'+s); f=g('finger3-1.'+s); pn=(g('finger2-1.'+s)-w).cross(g('finger5-1.'+s)-w).normalized()*x
        hd=(f-w).normalized(); want=V((-x*.80,.50,.28)).normalized()
        return ((g('lowerarm01.'+s)-E).length*8)**2+((w-W).length*14)**2+(1-hd.dot(want))*1.5+(1-abs(pn.y*.8)-abs(pn.x)*.4)*.35+1e-5*sum(a*a for a in q)*.3
    best=None
    for r in range(3):
        q=np.array([-10,10*x,-20*x,-50,20*x,-50*x,0,0,0,0])+rng.normal(0,15,10); c=cost(q); sg=25.
        for i in range(2500):
            n=q+rng.normal(0,sg,10)*(rng.random(10)<.4); k=cost(n)
            if k<c: q,c=n,k; sg=min(30,sg*1.15)
            else: sg=max(.3,sg*.985)
        if best is None or c<best[0]: best=(c,q)
    cost(best[1]); print(s,round(best[0],3),[round(float(a),1) for a in best[1]],'elbow',[round(a,3) for a in g('lowerarm01.'+s)],'wrist',[round(a,3) for a in g('wrist.'+s)],'tgt',[round(a,3) for a in W])
