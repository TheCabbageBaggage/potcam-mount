import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
__file__ = os.path.join(os.getcwd(), "mount.py")
RUN_BUILD = False
exec(open("mount.py").read())
st = stem()
print("stem valid", st.isValid(), "solids", len(st.Solids))
build()
