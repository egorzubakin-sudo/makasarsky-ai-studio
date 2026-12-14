"""Run in Blender with scene.blend open."""
import bpy
scene=bpy.context.scene
assert scene.camera and (scene.frame_start,scene.frame_end)==(1,120)
assert scene.render.fps/scene.render.fps_base==24
assert (scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage)==(640,360,100)
positions=[]
for i in range(1,121):
    scene.frame_set(i)
    p=scene.camera.matrix_world.translation.copy()
    assert abs(p.xy.length-26)<.001
    if positions:
        assert .19<(p-positions[-1]).length<.21
    positions.append(p)
print("Camera verified",len(positions),positions[0],positions[-1])
