import sys, time; sys.path.insert(0, "/home/claude/b3d")
import bpy, math
import blocky3d as B
sc = B.reset(540, 960, 24)
B.world_sky(); B.school()
leo = B.Char("leo", dict(skin=(245, 205, 160), hair=(70, 50, 35), shirt=(150, 150, 140), pants=(90, 80, 70), shoe=(120, 90, 60)), (0.9, 2.0, 0), math.radians(-25))
jake = B.Char("jake", dict(skin=(250, 210, 170), hair=(240, 200, 60), shirt=(220, 40, 50), pants=(40, 60, 140), shoe=(250, 250, 250), cap=(30, 30, 30), hood=True), (-1.1, 1.6, 0), math.radians(30))
leo.set_face("sad"); jake.set_face("smug"); jake.pose(armR=-2.0, armL=0.1); leo.pose(armL=0.15, armR=-0.15)
B.camera((0, -5.5, 2.4), (0, 2, 1.9), 30)
t = time.time(); sc.render.filepath = "/home/claude/b3d/test.jpg"; bpy.ops.render.render(write_still=True); print("render", round(time.time() - t, 1))
