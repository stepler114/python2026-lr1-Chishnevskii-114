"""Задача 2. Полное условие находится в README.md."""

import copy


def make_grid(rows, columns, template):
    grid = []
    for _ in range(rows):
        row = []
        for _ in range(columns):
            row.append(copy.deepcopy(template))
        grid.append(row)
    return grid


def update_cell(grid, row, column, field, value):
    grid[row][column][field] = value
    return grid


def replace_cell(grid, row, column, new_cell):
    old_cell = grid[row][column]
    grid[row][column] = new_cell
    return old_cell