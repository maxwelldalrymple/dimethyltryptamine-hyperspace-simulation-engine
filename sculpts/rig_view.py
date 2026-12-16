# Pictures of the faces while the rig is being made
import bpy, math, numpy as np
from mathutils import Vector
import scan as S
flip = lambda P: np.stack([P[:,0],-P[:,2],P[:,1]],1)
def put(name, V, F, col=None, smooth=True, levels=0):
    me = bpy.data.meshes.new(name); me.from_pydata(flip(np.asarray(V)).tolist(),[],[list(map(int,f)) for f in F]); o = bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = smooth
    c = me.color_attributes.new('c','FLOAT_COLOR','POINT'); col = np.ones((len(V),3))*.62 if col is None else np.broadcast_to(np.asarray(col,float),(len(V),3)); c.data.foreach_set('color',np.c_[col,np.ones(len(V))].astype(np.float32).ravel()); me.color_attributes.active_color = c
    if levels: s = o.modifiers.new('s','SUBSURF'); s.levels = s.render_levels = levels
    return o
def ball(e, r, gaze=(0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=flip(np.asarray(e)[None])[0],segments=48,ring_count=24); bpy.ops.object.shade_smooth(); o = bpy.context.object; me = o.data; P = np.array([v.co for v in me.vertices]); d = P/np.linalg.norm(P,axis=1)[:,None]; a = np.degrees(np.arccos(np.clip(-d[:,1],-1,1))); col = np.where((a<12)[:,None],[.02,.02,.02],np.where((a<26)[:,None],[.35,.2,.6],[.9,.9,.9])); c = me.color_attributes.new('c','FLOAT_COLOR','POINT'); c.data.foreach_set('color',np.c_[col,np.ones(len(P))].astype(np.float32).ravel()); me.color_attributes.active_color = c
def shot(path, at=(0,-.2,0), span=2.4, turn=0, lift=0, w=420, h=500, flat=False):
    sc = bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'FLAT' if flat else 'STUDIO'; sh.color_type='VERTEX'; sh.show_cavity = not flat; sh.cavity_type='BOTH'; sh.show_shadows = False; sc.render.resolution_x=w; sc.render.resolution_y=h; sc.view_settings.view_transform='Standard'
    cam = bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); bpy.context.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 85; c = Vector(flip(np.array([at],float))[0]); t,u = math.radians(turn),math.radians(lift); dist = span*85/36*max(1,w/h)*1.0; cam.location = c+Vector((math.sin(t)*math.cos(u),-math.cos(t)*math.cos(u),math.sin(u)))*dist; cam.rotation_euler = (c-cam.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath = path; bpy.ops.render.render(write_still=True); bpy.data.objects.remove(cam)
