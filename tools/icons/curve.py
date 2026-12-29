"""Catmull-Rom curves for the sculpts (scene.py, inside Blender) and the flat signs (draw_icons.py)."""


def spline(points, n):
    """n + 1 points along a curve through the given ones; every number of a point is carried along (position, then radius)."""
    p = [points[0]] + list(points) + [points[-1]]
    out = []
    for i in range(n + 1):
        t = i / n * (len(points) - 1)
        k = min(int(t), len(points) - 2)
        t -= k
        a, b, c, d = p[k:k + 4]
        out.append([0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3)
                    for j in range(len(b))])
    return out
