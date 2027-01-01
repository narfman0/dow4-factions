"""run.py: one recipe in a chosen look; build.sh calls it. RECIPE (path), LOOK=mini|both|grime, SCHEME, OUTROOT, LIMIT from the environment.
mini = display-miniature paint; both = the same with a light coat of grime.py over it; grime = the recipe's own colours with the full grime."""
import os, runpy
import kit
LOOK, REC = os.environ.get("LOOK", "mini"), os.environ["RECIPE"]
if LOOK != "grime":
    import minipaint, grime as G
    minipaint.put_on(kit.Kit, os.environ.get("SCHEME", "black"))
    real = G.grime

    def light(K, k=1., **a):
        K.grimed = True
        real(K, .55 * k, **dict(a, lift=1.1))
    G.grime = light if LOOK == "both" else (lambda *a, **k: None)
made, done = kit.Kit.__init__, kit.Kit.finish


def init(self, *a, **k):
    made(self, *a, **k)
    self.out = os.path.join(os.environ["OUTROOT"], "build"); os.makedirs(self.out, exist_ok=True)


def finish(self, tris=(3000, 45000), **k):
    if LOOK == "both" and not getattr(self, "grimed", False):   # a recipe without a grime line of its own gets grime A
        G.grime(self, 1.25, rusty=.75)
    print("NEW look", LOOK, "grime", "on" if getattr(self, "grimed", False) else "off")
    done(self, tris=(tris[0], int(os.environ.get("LIMIT", 34000))), **k)


kit.Kit.__init__, kit.Kit.finish = init, finish
runpy.run_path(REC, run_name="__main__")
