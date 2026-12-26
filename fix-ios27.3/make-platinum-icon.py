#!/usr/bin/env python3
# Generates the Platinum app icon (1024 px) and its 240 px preview.
# Dark brushed metal plate, silver S ribbon, sparkle. Pure standard library.
import math
import os
import struct
import sys
import zlib


def write_png(path, width, height, rgb):
    raw = bytearray()
    stride = width * 3
    for y in range(height):
        raw.append(0)
        raw.extend(rgb[y * stride:(y + 1) * stride])

    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b"")
    with open(path, "wb") as handle:
        handle.write(png)


def smoothstep(edge0, edge1, value):
    if edge0 == edge1:
        return 0.0 if value < edge0 else 1.0
    t = (value - edge0) / (edge1 - edge0)
    if t < 0.0:
        t = 0.0
    elif t > 1.0:
        t = 1.0
    return t * t * (3.0 - 2.0 * t)


def mix(a, b, t):
    if t <= 0.0:
        return a
    if t >= 1.0:
        return b
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


def lerp_color(stops, t):
    if t <= stops[0][0]:
        return stops[0][1]
    for index in range(1, len(stops)):
        t0, c0 = stops[index - 1]
        t1, c1 = stops[index]
        if t <= t1:
            local = (t - t0) / (t1 - t0) if t1 > t0 else 0.0
            return mix(c0, c1, smoothstep(0.0, 1.0, local))
    return stops[-1][1]


def catmull_rom(points, samples_per_segment=16):
    pts = [points[0]] + list(points) + [points[-1]]
    result = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for step in range(samples_per_segment):
            t = step / float(samples_per_segment)
            t2 = t * t
            t3 = t2 * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            result.append((x, y))
    result.append(pts[-2])
    return result


# Normalized S centerline, coordinates in 0..1, y grows downward.
S_POINTS = [
    (0.735, 0.235),
    (0.640, 0.140),
    (0.420, 0.125),
    (0.290, 0.230),
    (0.305, 0.365),
    (0.440, 0.460),
    (0.610, 0.520),
    (0.715, 0.640),
    (0.680, 0.790),
    (0.520, 0.870),
    (0.345, 0.850),
    (0.245, 0.735),
]


class DistanceField:
    def __init__(self, side, glyph_scale, offset_x=0.0, offset_y=0.0, margin_ratio=0.16):
        self.side = float(side)
        self.offset_x = offset_x
        self.offset_y = offset_y
        self.points = [(x * side * glyph_scale + offset_x, y * side * glyph_scale + offset_y) for x, y in catmull_rom(S_POINTS)]
        self.segments = []
        for index in range(len(self.points) - 1):
            ax, ay = self.points[index]
            bx, by = self.points[index + 1]
            dx = bx - ax
            dy = by - ay
            length_sq = dx * dx + dy * dy
            if length_sq <= 0.0001:
                continue
            self.segments.append((ax, ay, bx, by, dx, dy, length_sq))
        self.grid = 32
        self.margin = side * margin_ratio
        self.cells = {}
        self.cell_size = self.side / float(self.grid)
        for seg_index, (ax, ay, bx, by, dx, dy, length_sq) in enumerate(self.segments):
            min_x = min(ax, bx) - self.margin
            max_x = max(ax, bx) + self.margin
            min_y = min(ay, by) - self.margin
            max_y = max(ay, by) + self.margin
            cx0 = max(0, int(min_x / self.cell_size))
            cx1 = min(self.grid - 1, int(max_x / self.cell_size))
            cy0 = max(0, int(min_y / self.cell_size))
            cy1 = min(self.grid - 1, int(max_y / self.cell_size))
            for cy in range(cy0, cy1 + 1):
                for cx in range(cx0, cx1 + 1):
                    self.cells.setdefault((cx, cy), []).append(seg_index)

    def distance(self, x, y):
        if x < 0 or y < 0 or x >= self.side or y >= self.side:
            return 1e9
        cx = int(x / self.cell_size)
        cy = int(y / self.cell_size)
        segs = self.cells.get((cx, cy))
        if not segs:
            return 1e9
        best = 1e9
        for seg_index in segs:
            ax, ay, bx, by, dx, dy, length_sq = self.segments[seg_index]
            t = ((x - ax) * dx + (y - ay) * dy) / length_sq
            if t < 0.0:
                t = 0.0
            elif t > 1.0:
                t = 1.0
            px = ax + dx * t
            py = ay + dy * t
            dist_x = x - px
            dist_y = y - py
            dist = dist_x * dist_x + dist_y * dist_y
            if dist < best:
                best = dist
        return math.sqrt(best)


def blend_pixel(pixels, side, x, y, color, alpha):
    if alpha <= 0.0 or x < 0 or y < 0 or x >= side or y >= side:
        return
    if alpha > 1.0:
        alpha = 1.0
    index = (y * side + x) * 3
    pixels[index] = int(pixels[index] + (color[0] - pixels[index]) * alpha)
    pixels[index + 1] = int(pixels[index + 1] + (color[1] - pixels[index + 1]) * alpha)
    pixels[index + 2] = int(pixels[index + 2] + (color[2] - pixels[index + 2]) * alpha)


def draw_star(pixels, side, cx, cy, radius):
    x0 = max(0, int(cx - radius))
    x1 = min(side - 1, int(cx + radius))
    y0 = max(0, int(cy - radius))
    y1 = min(side - 1, int(cy + radius))
    for y in range(y0, y1 + 1):
        sy = (y - cy) / radius
        for x in range(x0, x1 + 1):
            sx = (x - cx) / radius
            horizontal = math.exp(-(abs(sx) ** 0.55) * 3.4) * math.exp(-(sy * sy) * 60.0)
            vertical = math.exp(-(abs(sy) ** 0.55) * 3.4) * math.exp(-(sx * sx) * 60.0)
            glow = math.exp(-(sx * sx + sy * sy) * 8.0) * 0.38
            value = horizontal + vertical + glow
            if value > 0.02:
                blend_pixel(pixels, side, x, y, (255, 255, 252), min(0.94, value * 1.08))


def render_icon(side):
    field = DistanceField(side, 0.86)
    stroke_half = side * 0.083
    shadow_field = DistanceField(side, 0.86, offset_x=side * 0.016, offset_y=side * 0.022)
    pixels = bytearray(side * side * 3)

    silver_stops = [
        (0.0, (82, 85, 90)),
        (0.18, (148, 152, 158)),
        (0.36, (226, 229, 233)),
        (0.48, (248, 250, 252)),
        (0.62, (176, 180, 186)),
        (0.80, (118, 122, 128)),
        (1.0, (74, 77, 82)),
    ]

    for y in range(side):
        ny = y / float(side)
        row_offset = y * side * 3
        for x in range(side):
            nx = x / float(side)
            # Dark brushed metal plate.
            base = mix((18, 19, 22), (42, 44, 48), smoothstep(0.0, 1.0, ny * 0.72 + nx * 0.28))
            center_dist = math.hypot(nx - 0.5, ny - 0.46)
            base = mix(base, (58, 60, 65), 0.32 * max(0.0, 1.0 - center_dist / 0.72))
            edge = min(nx, 1.0 - nx, ny, 1.0 - ny)
            base = mix((7, 8, 9), base, smoothstep(0.0, 0.045, edge))
            grain = math.sin(y * 1.9 + math.sin(y * 0.11) * 2.2) * 0.5 + 0.5
            grain = (grain - 0.5) * 5.0
            base = (base[0] + grain, base[1] + grain, base[2] + grain)

            sd = shadow_field.distance(x, y)
            if sd < stroke_half + side * 0.095:
                shadow = 1.0 - smoothstep(stroke_half - side * 0.02, stroke_half + side * 0.095, sd)
                base = mix(base, (5, 6, 7), shadow * 0.55)

            d = field.distance(x, y)
            cover = 1.0 - smoothstep(stroke_half - 1.2, stroke_half + 1.2, d)
            if cover > 0.0:
                glyph_y = min(1.0, max(0.0, (ny - 0.07) / 0.86))
                silver = lerp_color(silver_stops, glyph_y)
                streak = math.sin(y * 2.9 + nx * 2.1) * 0.5 + 0.5
                silver = (silver[0] + (streak - 0.5) * 14.0, silver[1] + (streak - 0.5) * 14.0, silver[2] + (streak - 0.5) * 15.0)
                sheen = math.exp(-((nx + (1.0 - ny) - 1.04) ** 2) / 0.012)
                silver = mix(silver, (255, 255, 255), 0.26 * sheen)
                base = mix(base, silver, cover)
            if stroke_half - side * 0.008 < d < stroke_half + side * 0.006:
                rim = max(0.0, 1.0 - abs(d - stroke_half) / (side * 0.008))
                base = mix(base, (236, 239, 243), rim * 0.55)

            index = row_offset + x * 3
            pixels[index] = int(base[0]) if base[0] < 255 else 255
            pixels[index + 1] = int(base[1]) if base[1] < 255 else 255
            pixels[index + 2] = int(base[2]) if base[2] < 255 else 255

    draw_star(pixels, side, side * 0.775, side * 0.225, side * 0.085)
    return bytes(pixels)


def downsample(side, pixels, target):
    factor = side // target
    out = bytearray(target * target * 3)
    area = factor * factor
    for ty in range(target):
        for tx in range(target):
            r = g = b = 0
            for dy in range(factor):
                base = ((ty * factor + dy) * side + tx * factor) * 3
                for dx in range(factor):
                    i = base + dx * 3
                    r += pixels[i]
                    g += pixels[i + 1]
                    b += pixels[i + 2]
            oi = (ty * target + tx) * 3
            out[oi] = r // area
            out[oi + 1] = g // area
            out[oi + 2] = b // area
    return bytes(out)


def generate(assets):
    side = 1024
    folder, preview = "AppIconPlatinum", "AppIconPreviewPlatinum"
    pixels = render_icon(side)
    icon_dir = os.path.join(assets, folder + ".appiconset")
    os.makedirs(icon_dir, exist_ok=True)
    write_png(os.path.join(icon_dir, "AppIcon.png"), side, side, pixels)
    preview_dir = os.path.join(assets, preview + ".imageset")
    os.makedirs(preview_dir, exist_ok=True)
    write_png(os.path.join(preview_dir, preview + ".png"), 240, 240, downsample(side, pixels, 240))
    print("Generated", folder)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("assets path missing")
    generate(sys.argv[1])
