import os, time
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/..")
exec(open("threads.py").read())
t = time.time()
r = thread_rod(10, 1.5, 15)
print("rod M10 valid", r.isValid(), "solids", len(r.Solids), "vol", round(r.Volume), f"{time.time() - t:.1f}s")
t = time.time()
blk = Part.makeBox(20, 20, 8, V(-10, -10, 0))
nut = blk.cut(thread_tap(10, 1.5, 8))
print("nut M10 valid", nut.isValid(), "solids", len(nut.Solids), "vol", round(nut.Volume), f"{time.time() - t:.1f}s")
inter = r.common(nut).Volume
print("rod x nut interference (should be ~0):", round(inter, 3))
t = time.time()
print("done", f"{time.time() - t:.1f}s")
