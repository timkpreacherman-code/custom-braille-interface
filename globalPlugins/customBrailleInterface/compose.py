# -*- coding: UTF-8 -*-
"""The composing box: type braille into the add-on, fix it on the display, then send it all to the program at once.

Like the Orbit Reader's buffer mode. The editing here is pure Python with no NVDA imports, so it can be tested on its
own; showing it on the display and sending it are in __init__.py."""

NEW_LINE = -1      # a new line in the text being composed
SPACE = 0          # a space: a cell with no dots
NEW_LINE_CELL = 0xC0  # how a new line is shown on the display: dots 7 and 8


class Composer(object):
    """The cells being composed and the cursor. Cells are dot masks (dot 1 = 1, dot 2 = 2, ... dot 6 = 32)."""

    def __init__(self):
        self.cells = []
        self.pos = 0  # the cursor: the cell it is on, or len(cells) at the end

    def clear(self):
        self.cells = []
        self.pos = 0

    def is_empty(self):
        return not self.cells

    def type_cell(self, mask):
        self.cells.insert(self.pos, mask)
        self.pos += 1

    def space(self):
        self.type_cell(SPACE)

    def new_line(self):
        self.type_cell(NEW_LINE)

    def backspace(self):
        """Delete the cell before the cursor. False if there is nothing to delete."""
        if self.pos == 0:
            return False
        self.pos -= 1
        del self.cells[self.pos]
        return True

    def delete_word(self):
        """Delete the word before the cursor, with the spaces after it, like Control+Backspace."""
        if self.pos == 0:
            return False
        start = self.pos
        while start > 0 and self.cells[start - 1] in (SPACE, NEW_LINE):
            start -= 1
        while start > 0 and self.cells[start - 1] not in (SPACE, NEW_LINE):
            start -= 1
        del self.cells[start:self.pos]
        self.pos = start
        return True

    def left(self):
        if self.pos > 0:
            self.pos -= 1
            return True
        return False

    def right(self):
        if self.pos < len(self.cells):
            self.pos += 1
            return True
        return False

    def home(self):
        """To the start of the line the cursor is on."""
        while self.pos > 0 and self.cells[self.pos - 1] != NEW_LINE:
            self.pos -= 1

    def end(self):
        """To the end of the line the cursor is on."""
        while self.pos < len(self.cells) and self.cells[self.pos] != NEW_LINE:
            self.pos += 1

    def delete(self):
        """Delete the cell under the cursor. False if the cursor is at the end."""
        if self.pos >= len(self.cells):
            return False
        del self.cells[self.pos]
        return True

    def _is_gap(self, i):
        return self.cells[i] in (SPACE, NEW_LINE)

    def word_left(self):
        """To the start of this word, or of the one before."""
        if self.pos == 0:
            return False
        p = self.pos
        while p > 0 and self._is_gap(p - 1):
            p -= 1
        while p > 0 and not self._is_gap(p - 1):
            p -= 1
        self.pos = p
        return True

    def word_right(self):
        """To the start of the next word."""
        n = len(self.cells)
        if self.pos >= n:
            return False
        p = self.pos
        while p < n and not self._is_gap(p):
            p += 1
        while p < n and self._is_gap(p):
            p += 1
        self.pos = p
        return True

    def text_start(self):
        self.pos = 0

    def text_end(self):
        self.pos = len(self.cells)

    def _line_start(self, p):
        while p > 0 and self.cells[p - 1] != NEW_LINE:
            p -= 1
        return p

    def _line_end(self, p):
        while p < len(self.cells) and self.cells[p] != NEW_LINE:
            p += 1
        return p

    def up(self):
        """To the line above, as near the same place in it as it allows."""
        start = self._line_start(self.pos)
        if start == 0:
            return False
        column = self.pos - start
        above = self._line_start(start - 1)
        self.pos = min(above + column, start - 1)
        return True

    def down(self):
        """To the line below, as near the same place in it as it allows."""
        end = self._line_end(self.pos)
        if end >= len(self.cells):
            return False
        column = self.pos - self._line_start(self.pos)
        below = end + 1
        self.pos = min(below + column, self._line_end(below))
        return True

    def move_to(self, index):
        """A routing key: put the cursor on that cell."""
        self.pos = max(0, min(index, len(self.cells)))

    def display_cells(self):
        """The cells to show, with one empty cell at the end for the cursor to sit on."""
        return [NEW_LINE_CELL if c == NEW_LINE else c for c in self.cells] + [SPACE]

    def words(self):
        return sum(1 for i, c in enumerate(self.cells) if c not in (SPACE, NEW_LINE) and (i == 0 or self.cells[i - 1] in (SPACE, NEW_LINE)))
