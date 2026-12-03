# shared helpers for T06 build (IC data part B)
MANUAL_PAGE = {32: 30, 33: 31, 34: 32, 35: 33, 36: 34, 37: 35, 38: 36, 39: 37}

def rows_from_lines(lines, first_pin, x0, x1, dy=0):
    """lines: y of horizontal rules, lines[0] = rule under the header row. Returns {pin: [x,y,w,h]}"""
    out = {}
    for i in range(len(lines) - 1):
        out[first_pin + i] = [x0, lines[i] + dy, x1 - x0, lines[i + 1] - lines[i]]
    return out

def interp(n, a, b):
    """n evenly spaced values from a to b inclusive"""
    if n == 1:
        return [a]
    return [round(a + (b - a) * i / (n - 1)) for i in range(n)]

def D(text, basis, confidence="medium", **kw):
    d = {"text": text, "kind": "derived", "basis": basis, "confidence": confidence}
    d.update(kw)
    return d
