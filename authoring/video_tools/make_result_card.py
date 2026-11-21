#!/usr/bin/env python3
"""Render a short result card from a genuine recorded result.json."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import imageio.v2 as imageio
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def font(size: int, bold: bool = False):
    name = 'arialbd.ttf' if bold else 'arial.ttf'
    path = Path('C:/Windows/Fonts') / name
    return ImageFont.truetype(path, size=size)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('result', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--duration', type=float, default=12.0)
    parser.add_argument('--fps', type=int, default=6)
    args = parser.parse_args()
    result = json.loads(args.result.read_text(encoding='utf-8'))
    image = Image.new('RGB', (1280, 720), (17, 23, 31))
    draw = ImageDraw.Draw(image)
    draw.text((70, 54), 'REAL GAZEBO / NAV2 RUN COMPLETED',
              fill=(105, 225, 151), font=font(34, True))
    draw.text((70, 110), result['case_id'],
              fill=(228, 235, 242), font=font(27, True))

    left = [
        ('Fault type', result['fault_type']),
        ('Fault window', f"{result['fault_start_sec']:.2f} - {result['fault_end_sec']:.2f} s"),
        ('Detected', f"{result['detection_time_sec']:.2f} s"),
        ('Recovered', f"{result['recovery_end_sec']:.2f} s"),
        ('Recovery latency', f"{result['recovery_latency_sec']:.2f} s"),
    ]
    right = [
        ('Navigation success', str(result['navigation_success']).lower()),
        ('Localization recovered', str(result['localization_recovered']).lower()),
        ('Collision free', str(result['collision_free']).lower()),
        ('Final goal distance', f"{result['final_goal_distance_m']:.3f} m"),
        ('Final localization error', f"{result['final_localization_error_m']:.3f} m"),
        ('Contact samples', str(result['contact_samples'])),
    ]

    def column(x: int, rows):
        y = 190
        for key, value in rows:
            draw.text((x, y), key, fill=(138, 158, 178), font=font(19))
            draw.text((x, y + 27), value, fill=(237, 242, 247), font=font(25, True))
            y += 77

    column(75, left)
    column(680, right)

    x0, x1, y = 75, 1205, 625
    total = max(float(result['wall_duration_sec']), 1.0)
    draw.rounded_rectangle((x0, y, x1, y + 24), radius=12, fill=(45, 55, 67))
    fault_x0 = x0 + (x1 - x0) * float(result['fault_start_sec']) / total
    fault_x1 = x0 + (x1 - x0) * float(result['fault_end_sec']) / total
    recovery_x = x0 + (x1 - x0) * float(result['recovery_end_sec']) / total
    draw.rounded_rectangle((fault_x0, y, fault_x1, y + 24), radius=10,
                           fill=(238, 172, 71))
    draw.line((recovery_x, y - 7, recovery_x, y + 31),
              fill=(105, 225, 151), width=4)
    draw.text((75, 664),
              'Orange: LiDAR blackout    Green marker: recovery complete    '
              f"Terminal status: {result['terminal_status']} (SUCCEEDED)",
              fill=(174, 190, 205), font=font(17))

    args.output.parent.mkdir(parents=True, exist_ok=True)
    writer = imageio.get_writer(
        args.output, fps=args.fps, codec='libx264', quality=8,
        macro_block_size=2, ffmpeg_log_level='warning')
    try:
        frame = np.asarray(image)
        for _ in range(round(args.duration * args.fps)):
            writer.append_data(frame)
    finally:
        writer.close()
    print(args.output)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
