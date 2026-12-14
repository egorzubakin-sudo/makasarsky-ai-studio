import bpy as b, random, os
from math import *
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=5
s.cycles.max_bounces=2
s.cycles.diffuse_bounces=0
s.cycles.use_denoising=True
s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=640,360,100
s.render.fps=24
s.frame_end=120
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
random.seed(31)
R=random.uniform
pick=random.choice
def mat(name,c,emit=0):
 m=b.data.materials.new(name);m.use_nodes=True
 n=m.node_tree.nodes.get('Principled BSDF')
 n.inputs['Base Color'].default_value=(*c,1)
 n.inputs['Roughness'].default_value=.82
 n.inputs['Emission Color'].default_value=(*c,1)
 n.inputs['Emission Strength'].default_value=emit
 return m
def mesh(name,v,f,m):
 d=b.data.meshes.new(name);d.from_pydata(v,[],f);d.update()
 o=b.data.objects.new(name,d);s.collection.objects.link(o);d.materials.append(m)
 return o
def cyl(name,x,y,z,r,h,m,t=None,n=16):
 if t is None:t=r
 v=[(x+q*cos(i*tau/n),y+q*sin(i*tau/n),z+j*h) for j,q in enumerate([r,t]) for i in range(n)]
 return mesh(name,v,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))],m)
def box(name,x,y,z,w,d,h,m,a=0):
 o=mesh(name,[(i*w/2,j*d/2,k*h/2) for k in (-1,1) for j in (-1,1) for i in (-1,1)],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],m)
 o.location=x,y,z;o.rotation_euler.z=a
 return o
stone=[mat('Limestone',(.69*k,.44*k,.28*k),.18) for k in (.72,.86,1,1.14)]
rock=[mat('Basalt',(.13*k,.098*k,.15*k),.14) for k in (.5,.7,1,1.35)]
grass=mat('Moss',(.34,.32,.075),.14)
pine=mat('Spruce',(.021,.115,.098),.16)
wood=mat('Oak',(.105,.033,.021),.12)
gold=mat('Brass',(.95,.39,.05),.35)
lit=mat('Fire',(1,.34,.036),6)
red=mat('Vermilion',(.75,.025,.018),.35)
# Horizon backdrop with a height gradient
sky=mat('Dusk',(1,1,1))
tree=sky.node_tree
def node(t):return tree.nodes.new(t)
def link(a,k,b,j):tree.links.new(a.outputs[k],b.inputs[j])
sep=node('ShaderNodeSeparateXYZ');link(node('ShaderNodeTexCoord'),'Generated',sep,0)
r=node('ShaderNodeValToRGB');link(sep,2,r,0)
e=r.color_ramp.elements;e.remove(e[1])
for p,c in [(0,(3,.72,.24)),(.09,(1.6,.29,.19)),(.22,(.45,.12,.26)),(.4,(.075,.054,.21)),(1,(.02,.02,.08))]:
 (e.new(p) if p else e[0]).color=(*c,1)
em=node('ShaderNodeEmission');link(r,0,em,0);link(em,0,tree.nodes.get('Material Output'),0)
bg=cyl('Twilight',0,0,-1,125,125,sky,n=128)
bg.visible_shadow=False;bg.visible_diffuse=False
sun=mat('Solar disk',(1,.58,.17),12)
b.ops.mesh.primitive_uv_sphere_add(radius=5.8,location=(30,98,6))
disk=b.context.object;disk.data.materials.append(sun);disk.visible_shadow=False;disk.visible_diffuse=False
s.world=b.data.worlds.new('Fill');s.world.color=(.52,.46,.74)
def light(kind,pos,power,color):
 l=b.data.lights.new(kind,kind);l.energy=power;l.color=color
 o=b.data.objects.new(kind,l);s.collection.objects.link(o);o.location=pos;o.rotation_euler=(-Vector(pos)).to_track_quat('-Z','Y').to_euler()
 return l
light('SUN',(3,10,3),5,(1,.42,.14)).angle=.16
light('AREA',(-5,-6,9),630,(1,.62,.44)).size=6
# Triangulated sea
water=mat('Indigo sea',(.025,.107,.18))
bs=water.node_tree.nodes.get('Principled BSDF')
bs.inputs['Roughness'].default_value=.13
bs.inputs['Metallic'].default_value=.56
N=281
v=[];f=[]
for j in range(N):
 for i in range(N):
  x=(i-140)*.54+R(-.15,.15);y=(j-45)*.34+R(-.09,.09)
  v.append((x,y,.043*sin(4*y+x)+.046*sin(1.7*y-.6*x)+R(-.024,.024)))
  k=j*N+i
  if i*j:f.extend([(k-N-1,k-N,k),(k-N-1,k,k-1)])
mesh('Swell',v,f,water)
cyl('Sea',0,0,-.25,130,.12,water,n=64)
foam=mat('Spindrift',(.72,.76,.82),.25)
for i in range(175):
 a=R(0,tau);q=R(4.3,6.1)
 cyl('Foam',q*cos(a),q*sin(a),.045,R(.08,.51),.014,foam,n=7)
for i in range(80):
 a=R(0,tau);q=R(2.6,4.7);h=1.5-(q-2.6)*.58+R(-.36,.35)
 cyl('Crag',q*cos(a),q*sin(a),-.6,R(.52,1.2),h+.6,pick(rock),R(.25,.68),6)
cyl('Island',0,0,-.4,4.25,1.89,rock[2],3.64,24)
cyl('Meadow',0,0,1.48,3.7,.18,grass,3.42,24)
for x,y,h in [(-2.6,.4,2.8),(-2.8,-.6,1.9),(-2,-1.5,1.3),(2.4,.8,2.3),(2.9,0,1.38),(2,-1.7,1.05),(-1.7,1.9,2)]:
 cyl('Trunk',x,y,1.6,.09,h*.6,wood)
 for i in range(3):cyl('Fir',x,y,1.65+h*(.12+i*.21),h*(.23-.04*i),h*.46,pine,.001,8)
# Keep and ashlar
cyl('Keep',0,0,1.6,1.54,5.08,stone[1],1.26,32)
for z,r1,r2,h in [(1.61,1.82,1.62,.65),(2.26,1.7,1.68,.14),(4.29,1.49,1.49,.14),(6.12,1.35,1.67,.42),(6.54,1.71,1.71,.19),(6.73,1.61,1.61,.38),(7.11,1.68,1.68,.12)]:
 cyl('Cornice',0,0,z,r1,h,stone[3],r2,32)
def radial(name,a,q,z,w,d,h,m):
 return box(name,q*cos(a),q*sin(a),z,w,d,h,m,a)
for i in range(14):
 a=tau*i/14
 radial('Merlon',a,1.45,7.53,.39,.41,.62,pick(stone))
 radial('Cap',a,1.45,7.86,.46,.47,.09,stone[3])
 radial('Corbel',a,1.36,6.17,.23,.25,.58,stone[0])
for i in range(145):
 a=R(0,tau);z=2.55+.21*random.randrange(17)
 if abs(cos(a))>.35:radial('Brick',a,1.527-.055*(z-1.6),z,.035,R(.2,.41),.17,pick(stone))
for z,count,offset in [(3.38,6,pi/6),(5.27,8,0)]:
 for i in range(count):
  a=tau*i/count-pi/2+offset;q=1.54-.055*(z-1.6)
  radial('Reveal',a,q,z,.1,.4,.94,wood)
  radial('Lantern',a,q+.06,z,.045,.22,.73,lit)
  radial('Sill',a,q+.09,z-.49,.24,.56,.11,stone[3])
  radial('Bar',a,q+.095,z+.1,.04,.26,.038,wood)
box('Gate',0,-1.64,2.49,1,.25,1.68,wood)
for i in range(20):
 x=(i-9.5)*.05;box("Oak",x,-1.69,3.23,.052,.13,2*sqrt(.52**2-x*x),wood)
for i in range(11):
 a=i*pi/10
 o=box('Arch',.59*cos(a),-1.68,3.25+.59*sin(a),.23,.29,.18,stone[3]);o.rotation_euler.y=-a
for x in [-.58,.58]:box('Jamb',x,-1.69,2.46,.17,.3,1.63,stone[3])
for i in range(10):box('Steps',0,-1.96-.3*i,1.54-max(0,i-4)*.26,1.15,.32,.32,stone[1])
cyl('Mast',0,0,6.7,.06,3.32,wood)
cyl('Finial',0,0,10,.12,.26,gold,.001)
v=[]
for i in range(19):
 u=i/18
 for j in [-1,1]:v.append((-2.12*u,.19*sin(9*u),9.46+.33*j*(1-u)+.11*sin(8*u)))
mesh('Pennant',v,[(i,i+1,i+3,i+2) for i in range(0,36,2)],red)
cam=b.data.objects.new('Orbit',b.data.cameras.new('35mm'));s.collection.objects.link(cam);s.camera=cam
cam.data.lens=36;cam.data.clip_end=220
for frame in range(1,121):
 u=(frame-1)/119;a=radians(-26+52*u)
 cam.location=(26*sin(a),-26*cos(a),8.6-3.6*u)
 cam.rotation_euler=(Vector((0,0,4.32))-cam.location).to_track_quat('-Z','Y').to_euler()
 for prop in ['location','rotation_euler']:cam.keyframe_insert(data_path=prop,frame=frame)
s.frame_set(60)
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('scene.blend'),compress=True)
