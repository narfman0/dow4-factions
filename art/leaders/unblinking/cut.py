"""Takes the staff and its splinters off the sorcerer:  python cut.py <dir of onepiece.py>  -> parts.npy, one number a face
0 body  1 staff with its crystal  2 outer splinters  3 inner splinters  -1 gone (the thin threads between the splinters: Tripo's way to hold them in the air)"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from onepiece import load, shells
d = sys.argv[1]; z, P, F, C, col = load(d); x, y, zz = C.T; part = np.zeros(len(F), int)
def line(p, q, X=C): p, q = np.array(p, float), np.array(q, float); t = np.clip((X - p) @ (q - p) / ((q - p) @ (q - p)), 0, 1); return np.linalg.norm(X - p - t[:, None] * (q - p), axis=1)
# the shaft below and above the fist, the head; what the fist holds stays with the body and moves with the hand
shaft = line((-.418, -.212, .02), (-.615, -.208, 1.50)); part[(shaft < .052) & (zz < 1.50) & ((zz < 1.205) | (zz > 1.365))] = 1; part[(shaft < .09) & (zz > 1.45) & (x < -.5) & (y < -.1)] = 1; part[(zz > 1.50) & (x < -.44) & (y < -.10)] = 1
# splinters: (from, to, radius) along each; everything blue that is neither a splinter nor the crystal is thread
OUT = [((-.745, 1.905), (-.728, 1.852), .036), ((-.799, 1.865), (-.805, 1.768), .036), ((-.830, 1.760), (-.797, 1.650), .036), ((-.730, 1.648), (-.731, 1.588), .034), ((-.560, 1.645), (-.549, 1.595), .030), ((-.489, 1.745), (-.512, 1.655), .030), ((-.532, 1.865), (-.500, 1.765), .034), ((-.572, 1.912), (-.574, 1.850), .033)]
INN = [((-.713, 1.795), (-.714, 1.752), .016), ((-.740, 1.742), (-.714, 1.676), .018), ((-.580, 1.805), (-.566, 1.755), .021), ((-.565, 1.744), (-.570, 1.702), .019)]
blue = col[:, 2] > col[:, 0] * 1.25; head = (zz > 1.56) & (part == 1); crystal = (np.abs(x + .648) < .052) & (zz > 1.645) & (zz < 1.86); XZ = C[:, [0, 2]]
for k, L in ((2, OUT), (3, INN)):
    for p, q, r in L: part[head & ~crystal & (line(p, q, XZ) < r) & (blue if k == 2 else True)] = k
part[(part == 1) & head & blue & ~crystal & (np.abs(x + .648) > .06) & (np.hypot(x + .648, zz - 1.75) > .075)] = -1
THREAD = [((-.771, 1.836), (-.745, 1.856), .012), ((-.781, 1.661), (-.754, 1.641), .012), ((-.805, 1.764), (-.805, 1.747), .009), ((-.551, 1.876), (-.535, 1.859), .010), ((-.515, 1.663), (-.543, 1.632), .011), ((-.472, 1.767), (-.476, 1.752), .008), ((-.554, 1.656), (-.556, 1.646), .007)]
for p, q, r in THREAD: part[head & (part > 1) & (line(p, q, XZ) < r)] = -1
# crumbs: every part keeps its large shells only
for k in range(4):
    at = np.nonzero(part == k)[0]; s = shells(F[at], len(P)); n = np.bincount(s); drop = n[s] < (3000 if k < 2 else 250); part[at[drop]] = -1; q = C[part == k]; print("part", k, (part == k).sum(), "faces, crumbs", drop.sum(), "box", q.min(0).round(3), q.max(0).round(3), "shells", n[n >= (3000 if k < 2 else 250)])
np.save(os.path.join(d, "parts.npy"), part)
