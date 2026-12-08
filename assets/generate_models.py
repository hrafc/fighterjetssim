"""Original, detailed procedural aircraft meshes for SKY DOMINANCE. No third-party model assets."""
import math, json, struct, pathlib
import numpy as np
ROOT=pathlib.Path(__file__).parent
# length, span, body radius, engines, tail count, wing shape (normalized z), color
specs={
'hawk':(11.9,9.4,.74,1,1,(-.10,.10,.27,.25),[.25,.31,.34,1]),
'su27':(21.9,14.7,.95,2,2,(-.12,.13,.36,.33),[.35,.47,.56,1]),
'gripen':(14.1,8.4,.80,1,1,(-.17,.23,.36,.36),[.45,.49,.48,1]),
'f14':(19.1,19.5,1.05,2,2,(-.10,.01,.17,.22),[.48,.51,.51,1]),
'su37':(22.2,14.7,.95,2,2,(-.13,.14,.36,.33),[.52,.38,.26,1]),
'f22':(18.9,13.6,1.05,2,2,(-.13,.10,.28,.31),[.39,.43,.45,1]),
'su57':(20.1,14.1,1.02,2,2,(-.18,.09,.30,.34),[.33,.43,.48,1])}

def make(key,sp):
 L,S,R,E,T,W,C=sp; parts=[]
 def add(name,v,f,mat=0): parts.append((name,np.array(v,dtype='<f4'),np.array(f,dtype='<u2').flatten(),mat))
 def loft(name,rings,mat=0,N=64,cap=True,square=1):
  v=[]; f=[]
  for z,x,y,rx,ry in rings:
   for i in range(N):
    a=2*math.pi*i/N; c=math.cos(a); ss=math.sin(a); v.append((x+rx*math.copysign(abs(c)**square,c),y+ry*math.copysign(abs(ss)**square,ss),z))
  for j in range(len(rings)-1):
   for i in range(N):
    a=j*N+i;b=j*N+(i+1)%N;c=b+N;d=a+N;f.extend([(a,b,c),(a,c,d)])
  if cap:
   f.extend([(0,i+1,i) for i in range(1,N-1)]);k=(len(rings)-1)*N;f.extend([(k,k+i,k+i+1) for i in range(1,N-1)])
  add(name,v,f,mat)
 def slab(name,poly,thick,mat=0,vertical=False):
  # polygon in x,z or y,z, with thickness across the other axis; center ridge for an airfoil
  v=[]; n=len(poly)
  for d in [-1,1]:
   for x,y,z in poly: v.append((x+d*thick if vertical else x,y if vertical else y+d*thick,z))
  for d in [-1,1]:
   a=np.mean(poly,axis=0);v.append((a[0]+d*thick*2 if vertical else a[0],a[1] if vertical else a[1]+d*thick*2,a[2]))
  f=[]
  for i in range(n):
   j=(i+1)%n;f.extend([(2*n,j,i),(2*n+1,i+n,j+n),(i,j,j+n),(i,j+n,i+n)])
  add(name,v,f,mat)
 def line(name,a,b,r,mat=2):
  a=np.array(a); b=np.array(b);d=b-a;d=d/np.linalg.norm(d);u=np.cross(d,[0,0,1] if abs(d[2])<.9 else [0,1,0]);u=u/np.linalg.norm(u);w=np.cross(d,u);v=[];f=[]
  for p in (a,b):
   for i in range(12):v.append(p+r*(math.cos(i*math.tau/12)*u+math.sin(i*math.tau/12)*w))
  for i in range(12):j=(i+1)%12;f.extend([(i,j,j+12),(i,j+12,i+12)])
  add(name,v,f,mat)
 # Each aircraft has its own area-ruled silhouette, canopy placement and aft section.
 body={
 'hawk':[(0,.02,.02),(.02,.30,.32),(.03,.72,.72),(.02,.94,.96),(0,1.08,1.03),(0,1.03,.96),(-.03,.85,.82),(-.07,.62,.65),(-.1,.42,.45)],
 'gripen':[(0,.02,.02),(0,.22,.23),(.02,.60,.59),(.02,.82,.83),(0,.99,.92),(0,1.02,.91),(-.05,.86,.75),(-.09,.59,.63),(-.09,.42,.42)],
 'su27':[(0,.02,.02),(0,.24,.25),(.05,.57,.53),(.09,.79,.69),(.08,.98,.79),(0,1.18,.69),(-.07,.96,.53),(-.08,.55,.39),(-.06,.22,.20)],
 'su37':[(0,.02,.02),(0,.24,.25),(.05,.57,.53),(.09,.79,.69),(.08,.98,.79),(0,1.18,.69),(-.07,.96,.53),(-.08,.55,.39),(-.06,.22,.20)],
 'f14':[(0,.02,.02),(0,.25,.25),(.06,.68,.67),(.06,.85,.85),(0,1.08,.92),(0,1.36,.71),(-.04,1.18,.49),(-.08,.64,.34),(-.05,.30,.25)],
 'f22':[(0,.02,.02),(0,.36,.19),(.03,.78,.46),(.04,1.06,.69),(0,1.43,.74),(0,1.55,.65),(-.04,1.35,.49),(-.04,1.02,.38),(-.04,.61,.29)],
 'su57':[(0,.02,.02),(0,.33,.17),(.04,.77,.44),(.05,1.13,.64),(.01,1.55,.64),(0,1.65,.53),(-.04,1.30,.42),(-.05,.85,.28),(-.04,.31,.19)]}[key]
 zs=[-.5,-.445,-.36,-.25,-.12,.08,.25,.39,.46]
 loft('fuselage',[(L*z,0,y*R,R*rx,R*ry) for z,(y,rx,ry) in zip(zs,body)],square=.66 if key in ['f22','su57'] else 1)
 # A radome seam instead of a second intersecting nose shell.
 z=-.361;y,rx,ry=body[2];loft('radome_seam',[(L*(z+d),0,y*R,R*rx*k,R*ry*k) for d,k in [(-.002,.997),(0,1.009),(.002,1.001)]],1,cap=False,square=.66 if key in ['f22','su57'] else 1)
 base=R*(.66 if key in ['f22','su57'] else .79);long=key in ['hawk','f14'];canopy_z=[-.36,-.32,-.28,-.22,-.16,-.11] if long else [-.33,-.29,-.25,-.20,-.16,-.13]
 loft('canopy',[(L*z,0,base+R*y,R*rx,R*ry) for z,(y,rx,ry) in zip(canopy_z,[(0,.15,.035),(.14,.41,.19),(.22,.51,.34),(.21,.53,.36),(.12,.40,.22),(0,.17,.035)])],3)
 for i,k in enumerate([1,3] if long else [1]):
  z=canopy_z[k];y=base+R*(.14 if k==1 else .21);rx=R*(.41 if k==1 else .53);ry=R*(.19 if k==1 else .36)
  loft('canopy_frame'+str(i),[(L*(z+d),0,y,rx*1.04,ry*1.04) for d in [-.0016,.0016]],2,cap=False)
 for s in [-1,1]:
  tag='L' if s<0 else 'R';root=R*.65;tip=S*.5; a,b,c,d=W
  wing=[(s*root,0,L*a),(s*tip,.05,L*b),(s*tip*.97,.06,L*c),(s*root,0,L*d)]
  if key=='hawk':wing=[(s*root,-.12,-L*.04),(s*tip,.15,L*.10),(s*tip*.96,.15,L*.23),(s*root,-.12,L*.28)]
  if key=='gripen':wing=[(s*root,0,-L*.19),(s*tip,.02,L*.245),(s*tip*.99,.02,L*.33),(s*root,0,L*.35)]
  if key=='f22':wing=[(s*R*1.22,0,-L*.09),(s*tip,.02,L*.10),(s*tip*.95,.02,L*.19),(s*R*1.13,0,L*.31)]
  if key=='su57':wing=[(s*R*1.45,0,-L*.16),(s*tip,.02,L*.07),(s*tip*.97,.02,L*.19),(s*R*1.20,0,L*.32)]
  if key=='f14':wing=[(s*R*1.1,0,-L*.08),(s*tip,0,L*.035),(s*tip*.98,0,L*.15),(s*R*1.1,0,L*.20)]
  if key in ['su27','su37','su57','f22','f14']:
   slab('wing_root_'+tag,[(s*R*.5,0,-L*.24),(s*tip*.48,0,-L*.035),(s*tip*.35,0,L*.22),(s*R*.6,0,L*.29)],.12)
  slab('wing_'+tag,wing,.095)
  # Leading edge strip follows the airfoil, not a floating rectangular overlay.
  p,q=wing[0],wing[1];line('leading_edge_'+tag,p,q,.027,1)
  # control surface slightly offset to prevent z-fighting
  x0=tip*.45;x1=tip*.88;z0=L*(c-.075);z1=L*(c-.012)
  if key=='f14':z0=L*.095;z1=L*.15
  if key in ['f22','su57']:z0=L*.175;z1=L*.215
  if key=='hawk':z0=L*.213;z1=L*.255
  slab('flap_'+tag,[(s*x0,.035,z0),(s*x1,.035,z0),(s*x1,.035,z1),(s*x0,.035,z1)],.035,1)
  slab('tailplane_'+tag,[(s*R*.60,.04,L*.22),(s*S*.28,.14,L*.36),(s*S*.25,.14,L*.48),(s*R*.65,.04,L*.43)],.065)
  if key in ['gripen','su37']:
   slab('canard_'+tag,[(s*R*.65,.10,-L*.27),(s*S*.24,.12,-L*.17),(s*S*.19,.12,-L*.10),(s*R*.72,.10,-L*.13)],.045)
  # position paired nacelles along rear, dark oval intake mouths
  if E==2 or s==1:
   x=s*R*1.03 if E==2 else 0; y=-R*.30
   rr=R*(.69 if E==2 else .81);sq=.32 if key=='f22' else (.57 if key=='su57' else 1)
   start=-.19 if key in ['f22','f14'] else -.17
   loft('nacelle_'+tag,[(L*z,x,y,rr*rx,rr*ry) for z,rx,ry in [(start,.83,.68),(-.10,1,1),(.05,1.03,1),(.26,.97,.94),(.40,.82,.80),(.47,.67,.67)]],0,square=sq)
   loft('intake_'+tag,[(L*(start-.009),x,y,rr*.83,rr*.68),(L*(start-.016),x,y,rr*.66,rr*.52),(L*(start+.028),x,y,rr*.58,rr*.48)],2,cap=False,square=sq)
   loft('intake_shadow_'+tag,[(L*(start+.029),x,y,rr*.58,rr*.48),(L*(start+.03),x,y,rr*.58,rr*.48)],2,square=sq)
   # Open nozzle with inner wall, recessed turbine and variable-area metal petals.
   loft('nozzle_'+tag,[(L*z,x,y,rr*rx,rr*ry) for z,rx,ry in [(.402,.84,.83),(.436,.83,.83),(.465,.72,.72),(.483,.64,.64),(.483,.54,.54),(.45,.57,.57),(.425,.62,.62)]],7,cap=False,square=sq)
   loft('exhaust_'+tag,[(L*.426,x,y,rr*.61,rr*.61),(L*.427,x,y,rr*.61,rr*.61)],4,square=sq)
   for j in range(16 if key!='f22' else 8):
    ang=j*math.tau/(16 if key!='f22' else 8);c=math.copysign(abs(math.cos(ang))**sq,math.cos(ang));ss=math.copysign(abs(math.sin(ang))**sq,math.sin(ang));line('nozzle_detail_'+tag+'_'+str(j),(x+c*rr*.84,y+ss*rr*.84,L*.437),(x+c*rr*.65,y+ss*rr*.65,L*.482),.025,2)
  if key in ['hawk','gripen']:
   loft('side_intake_'+tag,[(L*z,s*R*1.03,-R*.10,R*rx,R*ry) for z,rx,ry in [(-.22,.33,.32),(-.18,.52,.52),(-.03,.47,.45),(.07,.18,.20)]],2)
  if T==2 or s==1:
   x=s*R*1.19 if T==2 else 0;out=s*R*(1.12 if key=='f22' else .94 if key=='su57' else .14) if T==2 else 0
   finH=R*(2.25 if key=='su57' else 2.7);finZ=.20 if key=='hawk' else .15
   slab('fin_'+tag,[(x,R*.34,L*finZ),(x+out,finH,L*.30),(x+out,finH*.97,L*.40),(x,R*.32,L*.45)],.075,0,True)
   slab('rudder_'+tag,[(x,R*.45,L*.38),(x+out,finH*.94,L*.375),(x+out,finH*.94,L*.42),(x,R*.45,L*.45)],.04,1,True)
  # navigation and subtle panels
  line('winglight_'+tag,(s*tip*.98,.09,L*b),(s*tip*.98,.09,L*b+.30),.065,5 if s<0 else 6)
  line('panel_'+tag,(s*R*.95,R*.32,-L*.07),(s*R*.95,R*.30,L*.22),.022,1)
  # wheels with dark tires and silver struts; all in gear group later
  gx=s*R*1.15;gz=L*.12;gy=-R*1.50
  line('gear_strut_'+tag,(gx,-R*.35,gz),(gx,gy,gz),.07,7)
  # tire axis x via ring rotation from cylinder line
  line('gear_wheel_'+tag,(gx-.18,gy,gz),(gx+.18,gy,gz),.30,2)
  line('gear_hub_'+tag,(gx-.19,gy,gz),(gx+.19,gy,gz),.16,7)
  line('gear_brace_'+tag,(gx,-R*.55,gz-.50),(gx,gy+.15,gz),.045,7)
 line('gear_nose_strut',(0,-R*.4,-L*.27),(0,-R*1.60,-L*.27),.065,7)
 line('gear_nose_wheel',(-.12,-R*1.60,-L*.27),(.12,-R*1.60,-L*.27),.23,2)
 # GLB binary, one mesh per named part; material double sided to accommodate thin geometry
 mats=[]
 for name,col,metal,rough in [('Livery',C,.32,.49),('Panels',[c*.67 for c in C[:3]]+[1],.5,.55),('Engine and tires',[.045,.055,.06,1],.65,.45),('Canopy',[.055,.115,.15,1],.35,.12),('Exhaust',[.17,.12,.08,1],.75,.4),('Port light',[.9,.05,.025,1],.1,.3),('Starboard light',[.03,.85,.25,1],.1,.3),('Gear metal',[.65,.69,.72,1],.8,.35)]:
  m={'name':name,'doubleSided':True,'pbrMetallicRoughness':{'baseColorFactor':col,'metallicFactor':metal,'roughnessFactor':rough}}
  if name.endswith('light'):m['emissiveFactor']=col[:3]
  mats.append(m)
 binary=bytearray();views=[];access=[];meshes=[];nodes=[]
 def buffer(data,target):
  while len(binary)%4:binary.append(0)
  off=len(binary);binary.extend(data);views.append({'buffer':0,'byteOffset':off,'byteLength':len(data),'target':target});return len(views)-1
 for name,v,f,mat in parts:
  a=buffer(v.tobytes(),34962);b=buffer(f.tobytes(),34963);i=len(access);access.extend([{'bufferView':a,'componentType':5126,'count':len(v),'type':'VEC3','min':v.min(0).tolist(),'max':v.max(0).tolist()},{'bufferView':b,'componentType':5123,'count':len(f),'type':'SCALAR'}]);meshes.append({'name':name,'primitives':[{'attributes':{'POSITION':i},'indices':i+1,'material':mat}]});nodes.append({'name':name,'mesh':len(meshes)-1})
 doc={'asset':{'version':'2.0','generator':'SKY DOMINANCE original aircraft workshop'},'scene':0,'scenes':[{'nodes':list(range(len(nodes)))}],'nodes':nodes,'meshes':meshes,'materials':mats,'accessors':access,'bufferViews':views,'buffers':[{'byteLength':len(binary)}]}
 j=json.dumps(doc,separators=(',',':')).encode();j+=b' '*(-len(j)%4);binary+=b'\0'*(-len(binary)%4);total=12+8+len(j)+8+len(binary)
 (ROOT/(key+'.glb')).write_bytes(struct.pack('<III',0x46546c67,2,total)+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(binary),0x004e4942)+binary)
for k,v in specs.items():make(k,v)
