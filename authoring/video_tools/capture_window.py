#!/usr/bin/env python3
"""Record a visible Windows application window to a privacy-cropped MP4."""

from __future__ import annotations

import argparse
import ctypes
from ctypes import wintypes
from datetime import datetime
import time
from pathlib import Path

import imageio.v2 as imageio
import numpy as np
from PIL import Image, ImageDraw, ImageGrab, ImageFont


user32 = ctypes.windll.user32


def find_window(title_fragment: str) -> tuple[int, str]:
    matches: list[tuple[int, str]] = []
    callback_type = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)

    @callback_type
    def callback(hwnd, _lparam):
        if not user32.IsWindowVisible(hwnd):
            return True
        length = user32.GetWindowTextLengthW(hwnd)
        if length <= 0:
            return True
        buffer = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buffer, length + 1)
        title = buffer.value
        if title_fragment.casefold() in title.casefold():
            matches.append((int(hwnd), title))
        return True

    user32.EnumWindows(callback, 0)
    if len(matches) != 1:
        raise RuntimeError(
            f'expected exactly one visible window containing {title_fragment!r}; '
            f'found {matches!r}')
    return matches[0]


def window_rect(hwnd: int) -> tuple[int, int, int, int]:
    rect = wintypes.RECT()
    if not user32.GetWindowRect(hwnd, ctypes.byref(rect)):
        raise ctypes.WinError()
    if rect.right <= rect.left or rect.bottom <= rect.top:
        raise RuntimeError('target window has an empty rectangle')
    return rect.left, rect.top, rect.right, rect.bottom


def redact_notifications(frame: Image.Image) -> None:
    """Mask persistent desktop notifications without obscuring core evidence."""
    draw = ImageDraw.Draw(frame)
    width, height = frame.size
    masks = [
        (int(width * 0.69), int(height * 0.15), width, int(height * 0.39)),
        (int(width * 0.66), int(height * 0.74), width, height),
    ]
    for left, top, right, bottom in masks:
        draw.rounded_rectangle(
            (left, top, right, bottom), radius=12,
            fill=(28, 33, 40), outline=(78, 91, 105), width=2)
        draw.text(
            (left + 16, top + 14), 'Desktop notification redacted',
            fill=(188, 201, 214), font=ImageFont.load_default(size=15))


def compose(
        frame: Image.Image, title: str, elapsed: float,
        mask_notifications: bool) -> np.ndarray:
    if mask_notifications:
        redact_notifications(frame)
    canvas = Image.new('RGB', (1280, 720), (18, 22, 28))
    available = (1200, 620)
    scale = min(available[0] / frame.width, available[1] / frame.height)
    resized = frame.resize(
        (max(2, int(frame.width * scale)), max(2, int(frame.height * scale))),
        Image.Resampling.LANCZOS,
    )
    x = (canvas.width - resized.width) // 2
    y = 58 + (available[1] - resized.height) // 2
    canvas.paste(resized, (x, y))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default(size=20)
    small = ImageFont.load_default(size=16)
    draw.text((24, 18), title, fill=(235, 241, 247), font=font)
    draw.text(
        (24, 690),
        f'Live ROS 2 / Gazebo / Nav2 evidence    elapsed {elapsed:06.1f} s',
        fill=(166, 187, 205),
        font=small,
    )
    return np.asarray(canvas)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('--title', required=True, help='unique window-title substring')
    parser.add_argument('--label', required=True, help='label rendered in the recording')
    parser.add_argument('--duration', type=float, required=True)
    parser.add_argument('--fps', type=float, default=8.0)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--mask-notifications', action='store_true')
    args = parser.parse_args()
    if args.duration <= 0 or args.fps <= 0:
        parser.error('duration and fps must be positive')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    hwnd, actual_title = find_window(args.title)
    print(f'capturing: {actual_title}', flush=True)
    writer = imageio.get_writer(
        args.output,
        fps=args.fps,
        codec='libx264',
        quality=8,
        macro_block_size=2,
        ffmpeg_log_level='warning',
    )
    started = time.monotonic()
    next_frame = started
    try:
        while True:
            now = time.monotonic()
            elapsed = now - started
            if elapsed >= args.duration:
                break
            # Capture only the target window's current screen rectangle. WSLg's
            # RDP surface does not support PrintWindow/HWND capture reliably.
            rect = window_rect(hwnd)
            frame = ImageGrab.grab(bbox=rect, all_screens=True).convert('RGB')
            writer.append_data(compose(
                frame, args.label, elapsed, args.mask_notifications))
            next_frame += 1.0 / args.fps
            time.sleep(max(0.0, next_frame - time.monotonic()))
    finally:
        writer.close()
    print(
        f'completed: {args.output} at {datetime.now().isoformat(timespec="seconds")}',
        flush=True,
    )
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
