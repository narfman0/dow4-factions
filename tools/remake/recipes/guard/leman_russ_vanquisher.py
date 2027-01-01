"""Leman Russ Vanquisher: the Leman Russ with its long three-piece barrel (each piece on its own bone, as the old one)."""
from leman_russ import *


def vanquisher(K, n=14):
    K.mat("tube", (100, 99, 100), low=(84, 81, 79), high=(190, 188, 184), rough=.42, metal=.25, scale=2, wear=1.3, extra=shade())
    axis = aim((-.015, -1.30, 2.640), (-.015, -6, 2.640))
    with part(K, "vanquisher_1_barrel"), K.at(axis), tally(K, "barrel 1"):        # thick root sleeve
        K.revolve([(.16, 0), (.16, .12), (.200, .15), (.200, .50), (.212, .515), (.212, .60), (.198, .615), (.198, .63), (.16, .632)], "green", n)
        clamp_bolts(K, .212, .557)
    with part(K, "vanquisher_1_barrel_2"), K.at(axis), tally(K, "barrel 2"):      # green tube
        K.revolve([(.14, .30), (.166, .32), (.166, 1.77), (.176, 1.785), (.176, 1.86), (.166, 1.875), (.166, 1.905), (.13, 1.91)], "green", n)
    with part(K, "vanquisher_1_barrel_3"), K.at(axis), tally(K, "barrel 3"):      # bare steel tube with white rings, brake
        K.revolve([(.12, 1.40), (.146, 1.42), (.146, 3.20), (.12, 3.22)], "tube", n)
        for z in (2.14, 2.232, 2.324):
            K.revolve([(.140, z), (.154, z + .006), (.154, z + .070), (.140, z + .076)], "white", n, caps=False)
        K.revolve([(.14, 3.17), (.183, 3.185), (.183, 3.275), (.14, 3.30)], "tan", n)
        with K.at(scale(1, 1, 1.42), T(0, 0, 3.295 / 1.42 - 3.295)):
            brake(K, 3.295, n)


if __name__ == "__main__":
    build("leman_russ_vanquisher", vanquisher)
