import bpy, time, math
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(0,0,1)); o=bpy.context.object; bpy.ops.object.shade_smooth()
m=bpy.data.materials.new("m"); m.use_nodes=True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(0.9,0.1,0.1,1); o.data.materials.append(m)
bpy.ops.mesh.primitive_plane_add(size=20)
bpy.ops.object.light_add(type='SUN', location=(3,-3,6)); bpy.context.object.data.energy=4
bpy.ops.object.camera_add(location=(0,-6,2), rotation=(math.radians(85),0,0)); sc.camera=bpy.context.object
sc.render.resolution_x=1080; sc.render.resolution_y=1920
for eng in ['BLENDER_EEVEE','CYCLES']:
    try:
        sc.render.engine=eng
        if eng=='CYCLES': sc.cycles.samples=16; sc.cycles.use_denoising=True; sc.cycles.device='CPU'
        sc.render.filepath=f'/home/claude/b3d/{eng}.png'; t=time.time(); bpy.ops.render.render(write_still=True); print(eng, 'OK', round(time.time()-t,1),'s')
    except Exception as e: print(eng,'FAIL',e)
