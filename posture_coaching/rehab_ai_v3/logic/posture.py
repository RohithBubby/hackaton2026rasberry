import math


def angle(a, b, c):

    try:

        ba = (
            a[0] - b[0],
            a[1] - b[1]
        )

        bc = (
            c[0] - b[0],
            c[1] - b[1]
        )

        dot = ba[0] * bc[0] + ba[1] * bc[1]

        mag1 = math.hypot(
            ba[0],
            ba[1]
        )

        mag2 = math.hypot(
            bc[0],
            bc[1]
        )

        if mag1 == 0 or mag2 == 0:
            return 0

        cosang = dot / (mag1 * mag2)

        cosang = max(
            -1.0,
            min(1.0, cosang)
        )

        return math.degrees(
            math.acos(cosang)
        )

    except Exception:
        return 0
