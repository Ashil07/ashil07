"""The cat on my profile.

She falls down the page through three separate pictures: the name banner, the "now building"
strip and the contribution graph. Each picture only draws its own part of the trip, and all of
them loop on the same clock (LOOP seconds), so she seems to move from one to the next.
"""

LOOP = 38
COLORS = {"O": "#f0883e", "S": "#bd561d", "W": "#fff4e6", "E": "#1f1300", "P": "#f778ba",
          "U": "#f778ba", "V": "#ffc2df", "H": "#8b949e"}
BODY = """
..........O...O.
O.........OO.OO.
O.........OOOOO.
O.........OEOEO.
.O........OOPOO.
.OOOSOOSOOOWWW..
..OOSOOSOOOOO...
..OOOOOOOOOOO...
..OWWWWWWOOOO...
"""
LEGS_A = "..O..O...O..O...\n..W..W...W..W..."
LEGS_B = "...OO.....OO....\n...WW.....WW...."
SITTING = """
...O.....O......
...OO...OO......
...OOOOOOO......
...OEOOOEO......
...OOOPOOO......
....OWWWO.......
...OOWWWOO..O...
...OOWWWOO...O..
...OOWWWOO...O..
...OOOOOOOOOO...
...WW...WW......
"""
FALLING = """
...O.....O....O.
...OO...OO...O..
...OOOOOOO...O..
...OEOOOEO..O...
.WOOOOPOOOOW....
...OOWEWOO......
...OOWWWOO......
...OOWWWOO......
...OOOOOOO......
..OO.....OO.....
..W.......W.....
"""
HEART = "PP.PP\nPPPPP\n.PPP.\n..P.."
UMBRELLA = """
.....UUU.....
...UUUVUUU...
..UUVVVVVUU..
.UUUVUUUVUUU.
UUUUVUUUVUUUU
U..U..H..U..U
......H......
......H......
"""


class Trip:
    """Her route through one picture: points in time, and which pose she is in."""

    def __init__(self, pixel):
        self.pixel, self.points, self.poses = pixel, [], []

    def at(self, t, x, y, ease="linear"):
        """Be at (x, y) at t seconds. `ease` shapes the way to the next point."""
        self.points.append((t, x, y, ease))
        return self

    def hop(self, t0, t1, x, y, lift=12):
        """Jump from the last point to (x, y)."""
        _, x0, y0, _ = self.points[-1]
        self.at(t0, x0, y0, "ease-out")
        self.at((t0 + t1) / 2, (x0 + x) / 2, min(y0, y) - lift, "ease-in")
        return self.at(t1, x, y)

    def pose(self, kind, t0, t1, left=False):
        self.poses.append((kind, t0, t1, left))
        return self

    def _pixels(self, art, cols, rows):
        """Pixel art placed `cols` and `rows` pixels away from her paws."""
        p = self.pixel
        return "".join(
            f'<rect x="{(cols + x) * p}" y="{(rows + y) * p}" width="{p}" height="{p}" fill="{COLORS[ch]}"/>'
            for y, row in enumerate(art.strip("\n").split("\n")) for x, ch in enumerate(row) if ch != "."
        )

    def _art(self, kind):
        if kind == "walk":
            return (self._pixels(BODY, -8, -11) + f'<g class="leg-a">{self._pixels(LEGS_A, -8, -2)}</g>'
                    f'<g class="leg-b">{self._pixels(LEGS_B, -8, -2)}</g>')
        if kind == "sit":
            return self._pixels(SITTING, -7, -11) + f'<g class="heart">{self._pixels(HEART, -3, -16)}</g>'
        if kind == "fall":
            return f'<g class="tumble">{self._pixels(FALLING, -7, -11)}</g>'
        return f'<g class="sway">{self._pixels(UMBRELLA, -7, -18)}{self._pixels(SITTING, -7, -11)}</g>'

    def draw(self, rest=False):
        """Returns (css, svg). With `rest`, she stands still for people who turned motion off."""
        at = lambda t: f"{t / LOOP * 100:.2f}%"
        points = sorted(self.points, key=lambda p: p[0])
        first, last = points[0], points[-1]
        points = [(0, *first[1:3], "linear"), *points, (LOOP, *last[1:3], "linear")]
        move = "".join(
            f"{at(t)}{{transform:translate({x:.1f}px,{y:.1f}px)"
            + (f";animation-timing-function:{ease}" if ease != "linear" else "") + "}"
            for t, x, y, ease in points
        )
        css = [
            f"@keyframes cat{{{move}}}.cat{{animation:cat {LOOP}s linear infinite}}"
            f".pose{{opacity:0;animation:none {LOOP}s step-end infinite}}"
            "@keyframes legs{0%{opacity:1}50%{opacity:0}}.leg-a,.leg-b{animation:legs .32s step-end infinite}"
            ".leg-b{opacity:0;animation-delay:-.16s}"
            "@keyframes sway{0%,100%{transform:rotate(-7deg)}50%{transform:rotate(7deg)}}.sway{animation:sway 1.8s ease-in-out infinite}"
            "@keyframes tumble{0%,100%{transform:rotate(-9deg)}50%{transform:rotate(9deg)}}.tumble{animation:tumble .3s ease-in-out infinite}"
            "@keyframes beat{50%{transform:translateY(-4px)}}.heart{animation:beat .8s ease-in-out infinite}"
        ]
        art = []
        for i, (kind, t0, t1, left) in enumerate(self.poses):
            css.append(f"@keyframes pose{i}{{0%,{at(t0 - .01)}{{opacity:0}}{at(t0)}{{opacity:1}}{at(t1)},100%{{opacity:0}}}}.pose{i}{{animation-name:pose{i}}}")
            still = ' style="opacity:1"' if rest and kind == "walk" and not any("opacity:1" in a for a in art) else ""
            flip = ' transform="scale(-1 1)"' if left else ""
            art.append(f'<g class="pose pose{i}"{still}><g{flip}>{self._art(kind)}</g></g>')
        still_at = next((p for p in points if rest and p[0] >= self.poses[0][2]), points[0])
        style = f"transform:translate({still_at[1]:.1f}px,{still_at[2]:.1f}px)"
        return "".join(css), f'<g class="cat" style="{style}" shape-rendering="crispEdges">{"".join(art)}</g>'


def on_banner(cell, bottom):
    """Hops along the top of ASHIL, drops to the foot of the L and falls off."""
    x = lambda col: cell(col, 0)[0] + 9
    top, foot = cell(0, 2)[1], cell(0, 8)[1]
    trip = Trip(4).at(2.4, x(4), -5, "ease-in").at(2.9, x(4), top).at(3.3, x(5), top)
    trip.hop(3.3, 3.8, x(9.5), top).at(4.4, x(12), top).hop(4.4, 4.8, x(14), top)
    trip.hop(5.0, 5.5, x(18), top).hop(5.6, 6.0, x(20.5), top).at(6.8, x(24), top)
    trip.hop(6.8, 7.2, x(26), top).hop(7.5, 8.1, x(28), foot, 8).at(8.6, x(30), foot)
    trip.at(8.6, x(30), foot, "ease-out").at(8.8, x(30.8), foot - 20, "ease-in").at(9.4, x(31.5), bottom + 60)
    return trip.pose("fall", 2.4, 2.9).pose("walk", 2.9, 8.7).pose("fall", 8.7, 9.5).draw()


def on_strip(x_in, x_out, ground, bottom):
    """Lands on the strip, walks back along it and jumps off the other end."""
    trip = Trip(3).at(9.9, x_in, -5, "ease-in").at(10.25, x_in, ground).at(10.6, x_in, ground)
    trip.at(15.4, x_out, ground, "ease-out").at(15.6, x_out - 4, ground - 8, "ease-in").at(16.1, x_out - 6, bottom + 45)
    return trip.pose("fall", 9.9, 10.25).pose("walk", 10.25, 15.45, True).pose("fall", 15.45, 16.2).draw()


def on_graph(ground_at, start, end, bottom):
    """Climbs the graph, sits at the top, floats back down and falls off the page."""
    begin, top, leave, land = 17.3, 28.3, 30.8, 35.8
    when = lambda x: begin + (x - start) / (end - start) * (top - begin)
    trip = Trip(4).at(16.6, start, -5, "ease-in").at(17.1, start, ground_at(start)).at(begin, start, ground_at(start))
    ground = ground_at(start)
    for x in range(start + 1, end + 1):
        if ground_at(x) != ground:
            before = max(x - 15, start)
            trip.at(when(before), before, ground)
            ground = ground_at(x)
            trip.at(when(x - 4), x - 4, ground - 12).at(when(x + 4), x + 4, ground)
    trip.at(top, end, ground).at(leave, end, ground, "ease-in-out").at(land, start, ground_at(start))
    trip.at(36.3, start, ground_at(start), "ease-out").at(36.5, start, ground_at(start) - 16, "ease-in").at(37, start, bottom + 60)
    trip.pose("fall", 16.6, 17.1).pose("walk", 17.1, top).pose("sit", top, leave)
    return trip.pose("umbrella", leave, land).pose("walk", land, 36.35).pose("fall", 36.35, 37.1).draw(rest=True)
