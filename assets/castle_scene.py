# Рендер 6 замков (по цвету владельца) в PNG с прозрачным фоном.
# Запуск: blender.exe --background --gpu-backend opengl --python castle_scene.py -- <папка_вывода>
import bpy, sys, math, os
out = sys.argv[sys.argv.index("--")+1] if "--" in sys.argv else "."
COLORS = {"neutral":"8a8070","me":"e8c872","sforza":"6a8fd0","venice":"5db08a","pope":"e8e8e8","aragon":"d86a6a"}
def hexc(h): return tuple(int(h[i:i+2],16)/255 for i in (0,2,4))+(1,)
def mat(name,c):
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=hexc(c) if isinstance(c,str) else c
    b.inputs["Roughness"].default_value=0.7; return m
def add(op,mt,loc,**kw):
    op(location=loc,**kw); o=bpy.context.active_object; o.data.materials.append(mt)
    bpy.ops.object.shade_smooth(); return o
def build(roof_hex):
    for o in [o for o in bpy.data.objects if o.type=="MESH"]: bpy.data.objects.remove(o,do_unlink=True)
    stone=mat("stone","b5a583"); dark=mat("dark","5a4630"); roof=mat("roof",roof_hex); flag=mat("flag",roof_hex)
    add(bpy.ops.mesh.primitive_cube_add,stone,(0,0,0.5),size=1).scale=(3.4,3.4,1.0)
    for sx in (-1,1):
        for sy in (-1,1):
            x,y=sx*1.6,sy*1.6
            add(bpy.ops.mesh.primitive_cylinder_add,stone,(x,y,1.1),radius=0.45,depth=2.2)
            add(bpy.ops.mesh.primitive_cone_add,roof,(x,y,2.75),radius1=0.62,depth=1.1)
    add(bpy.ops.mesh.primitive_cube_add,stone,(0,0,1.9),size=1).scale=(1.6,1.6,1.8)
    add(bpy.ops.mesh.primitive_cone_add,roof,(0,0,3.45),radius1=1.25,depth=1.3)
    add(bpy.ops.mesh.primitive_cylinder_add,dark,(0,0,4.3),radius=0.04,depth=1.0)
    add(bpy.ops.mesh.primitive_cube_add,flag,(0.3,0,4.55),size=1).scale=(0.6,0.05,0.35)
    add(bpy.ops.mesh.primitive_cube_add,dark,(0,-1.72,0.55),size=1).scale=(0.7,0.12,1.1)
def setup():
    sc=bpy.context.scene
    sc.render.engine="BLENDER_EEVEE"; sc.render.film_transparent=True
    sc.render.resolution_x=sc.render.resolution_y=256
    sc.render.image_settings.file_format="PNG"; sc.render.image_settings.color_mode="RGBA"
    try: sc.eevee.taa_render_samples=16
    except Exception: pass
    bpy.ops.object.empty_add(location=(0,0,1.9)); tgt=bpy.context.active_object
    bpy.ops.object.camera_add(location=(8,-8,9)); cam=bpy.context.active_object
    c=cam.constraints.new("TRACK_TO"); c.target=tgt; c.track_axis="TRACK_NEGATIVE_Z"; c.up_axis="UP_Y"
    cam.data.type="ORTHO"; cam.data.ortho_scale=9.5
    sc.camera=cam; sc.view_settings.view_transform="Standard"
    bpy.ops.object.light_add(type="SUN",location=(4,-6,10)); L=bpy.context.active_object
    L.data.energy=1.8; L.rotation_euler=(math.radians(50),math.radians(15),math.radians(30))
    w=bpy.data.worlds.new("w"); w.use_nodes=True
    w.node_tree.nodes["Background"].inputs[0].default_value=(0.8,0.85,0.95,1); w.node_tree.nodes["Background"].inputs[1].default_value=0.45
    sc.world=w; return cam,L
bpy.ops.wm.read_factory_settings(use_empty=True)
cam,L=None,None
for name,h in COLORS.items():
    build(h)
    if bpy.context.scene.camera is None: cam,L=setup()
    else:
        # камера и свет удалены build(), создаём заново
        pass
    bpy.context.scene.render.filepath=os.path.join(out,f"castle_{name}.png")
    bpy.ops.render.render(write_still=True)
