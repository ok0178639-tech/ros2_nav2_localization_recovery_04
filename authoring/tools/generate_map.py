#!/usr/bin/env python3
"""Generate the occupancy map from the independently authored world geometry."""

from pathlib import Path
import math


RESOLUTION = 0.05
ORIGIN_X = -10.0
ORIGIN_Y = -8.0
WIDTH = 400
HEIGHT = 320


def world_to_pixel(x: float, y: float) -> tuple[int, int]:
    column = int((x - ORIGIN_X) / RESOLUTION)
    row_from_bottom = int((y - ORIGIN_Y) / RESOLUTION)
    return column, HEIGHT - 1 - row_from_bottom


def fill_rectangle(image, center_x, center_y, size_x, size_y, value=0):
    min_column, max_row = world_to_pixel(center_x - size_x / 2, center_y - size_y / 2)
    max_column, min_row = world_to_pixel(center_x + size_x / 2, center_y + size_y / 2)
    for row in range(max(0, min_row), min(HEIGHT, max_row + 1)):
        for column in range(max(0, min_column), min(WIDTH, max_column + 1)):
            image[row][column] = value


def fill_circle(image, center_x, center_y, radius, value=0):
    center_column, center_row = world_to_pixel(center_x, center_y)
    radius_pixels = int(math.ceil(radius / RESOLUTION))
    for row in range(max(0, center_row - radius_pixels), min(HEIGHT, center_row + radius_pixels + 1)):
        for column in range(max(0, center_column - radius_pixels), min(WIDTH, center_column + radius_pixels + 1)):
            dx = (column - center_column) * RESOLUTION
            dy = (row - center_row) * RESOLUTION
            if dx * dx + dy * dy <= radius * radius:
                image[row][column] = value


def main() -> None:
    output_dir = Path(__file__).resolve().parents[1] / 'reference_ws' / 'src' / 'trace_localization_recovery' / 'maps'
    output_dir.mkdir(parents=True, exist_ok=True)
    image = [[254 for _ in range(WIDTH)] for _ in range(HEIGHT)]

    fill_rectangle(image, 0.0, 7.9, 20.0, 0.2)
    fill_rectangle(image, 0.0, -7.9, 20.0, 0.2)
    fill_rectangle(image, 9.9, 0.0, 0.2, 16.0)
    fill_rectangle(image, -9.9, 0.0, 0.2, 16.0)
    fill_rectangle(image, -3.0, 1.0, 0.30, 9.0)
    fill_rectangle(image, 3.3, -1.5, 0.30, 8.0)
    fill_rectangle(image, 0.0, 3.2, 6.2, 0.30)
    fill_rectangle(image, -6.4, 3.7, 1.95, 2.30)
    fill_circle(image, 6.3, -4.0, 0.65)
    fill_rectangle(image, 6.5, 4.8, 2.55, 1.80)

    pgm_path = output_dir / 'localization_lab.pgm'
    with pgm_path.open('wb') as stream:
        stream.write(f'P5\n{WIDTH} {HEIGHT}\n255\n'.encode('ascii'))
        stream.write(bytes(value for row in image for value in row))

    yaml_path = output_dir / 'localization_lab.yaml'
    yaml_path.write_text(
        'image: localization_lab.pgm\n'
        f'resolution: {RESOLUTION}\n'
        f'origin: [{ORIGIN_X}, {ORIGIN_Y}, 0.0]\n'
        'negate: 0\n'
        'occupied_thresh: 0.65\n'
        'free_thresh: 0.25\n'
        'mode: trinary\n',
        encoding='utf-8',
    )
    print(pgm_path)
    print(yaml_path)


if __name__ == '__main__':
    main()

