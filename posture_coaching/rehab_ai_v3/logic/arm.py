import math

def angle(a, b, c):
    """Calculate angle between 3 points"""
    try:
        ba = (a[0]-b[0], a[1]-b[1])
        bc = (c[0]-b[0], c[1]-b[1])
        dot = ba[0]*bc[0] + ba[1]*bc[1]
        mag1 = math.hypot(ba[0], ba[1])
        mag2 = math.hypot(bc[0], bc[1])
        if mag1 * mag2 == 0:
            return 0
        cosang = max(-1.0, min(1.0, dot / (mag1 * mag2)))
        return math.degrees(math.acos(cosang))
    except:
        return 0
