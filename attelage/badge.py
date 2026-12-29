"""The counter shown above the companion when several agents are busy at once: one tag per state, "symbol number".

It is a list of rectangles in the pixels of the drawing, so that every system only has to fill them.
"""
GLYPHS = {
    "0": "01110 10001 10011 10101 11001 10001 01110", "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00110 01000 10000 11111", "3": "11110 00001 00001 01110 00001 00001 11110",
    "4": "00010 00110 01010 10010 11111 00010 00010", "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "01110 10000 10000 11110 10001 10001 01110", "7": "11111 00001 00010 00100 01000 01000 01000",
    "8": "01110 10001 10001 01110 10001 10001 01110", "9": "01110 10001 10001 01111 00001 00001 01110",
    "waiting": "01110 10001 00001 00110 00100 00000 00100", "error": "00100 00100 00100 00100 00100 00000 00100",
    "done": "00000 00001 00010 10100 01000 00000 00000", "working": "01000 01100 01110 01111 01110 01100 01000",
}
COLORS = {"waiting": "#ffd166", "error": "#ff8080", "done": "#8ce99a", "working": "#8cc8ff"}
INK = "#1b1430"


def rectangles(counts):
    """[(x, y, width, height, color)] for Tracker.counts(). Empty below two agents: the animation says it all."""
    if sum(n for _state, n in counts) < 2:
        return []
    out, x = [], 1
    for state, n in counts:
        marks = [state] + list(str(min(n, 99)))
        width = 6 * len(marks) + 3
        out += [(x, 1, width + 2, 13, INK), (x + 1, 2, width, 11, COLORS[state])]
        for i, mark in enumerate(marks):
            for y, line in enumerate(GLYPHS[mark].split()):
                start = None
                for column, bit in enumerate(line + "0"):
                    if bit == "1" and start is None:
                        start = column
                    elif bit == "0" and start is not None:
                        out.append((x + 3 + 6 * i + start, 4 + y, column - start, 1, INK))
                        start = None
        x += width + 4
    return out
