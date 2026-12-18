import sys
sys.path.insert(0, "globalPlugins/customBrailleInterface")
import keys as k
# no dots pattern used twice
seen = {}
for _, d, key, _ in k.CHORDS:
    assert d not in seen, d
    seen[d] = key
assert k.decide((4, 6), True, False, "") == "tab"
assert k.decide((1, 3), True, False, "") == "shift+tab"
assert k.decide((1,), True, True, "") == "upArrow"
assert k.decide((1, 4, 5, 6), True, False, "") == k.HELP
assert k.decide((8,), False, False, "") == "enter"
assert k.decide((8,), False, True, "") is None
assert k.decide((7,), False, True, "menu") == "escape"
assert k.decide((1, 4, 8), False, True, "") == "control+c"
assert k.decide((1, 4, 7), False, True, "") is None
assert k.decide((8,), True, False, "") is None
assert k.modifier_start((2, 4, 8), True) == ["alt", "function"]
assert k.modifier_start((3, 7, 8), True) == ["control", "shift"]
assert k.modifier_start((8,), True) is None
assert k.modifier_start((3, 8), False) is None
assert k.finish(["alt"], (1, 4, 5), False) == "alt+d"
assert k.finish(["alt", "function"], (1, 5), False) == "alt+f5"
assert k.finish(["function"], (1, 2, 3), False) == "f12"
assert k.finish(["function"], (1, 3, 4), False) is None
assert k.finish(["control", "shift"], (6,), True) == "control+shift+rightArrow"
assert k.finish(["shift"], (1, 2, 3), True) == "shift+control+home"
assert k.finish(["control"], (), True) == "control+space"
assert k.finish(["windows"], (1, 4, 5), False) == "windows+d"
assert k.finish(["NVDA"], (2, 3, 4, 5), False) == "NVDA+t"
assert k.finish(["control"], (8,), False) == "control+enter"
assert k.finish(["control"], (1, 4, 5, 6), True) is None
assert k.say_key("control+shift+rightArrow") == "Control+Shift+Right arrow"
assert k.say_key("alt+f4") == "Alt+F4"
assert k.say_key("NVDA+t") == "NVDA+T"
h = k.help_html()
assert "Space with dots 4 6: Tab" in h and "Outer left" in h
print("all keys tests passed")
assert k.decide((1, 5, 7), True, False, "") == k.DEFAULT_BUTTON
assert k.finish(["control"], (1, 5, 7), True) is None
print("default button tests passed")
assert k.decide((1, 2, 3, 5), True, False, "") == k.REFRESH
assert k.finish(["alt"], (1, 2, 3, 5), True) is None
print("refresh tests passed")
assert k.thumb_script("dpadLeft") == "braille_previousLine"
assert k.thumb_script("panRight+panLeft") == "braille_toFocus"
assert k.thumb_script("down") == "braille_nextLine"
assert k.thumb_script("routing") is None
print("thumb tests passed")
assert k.icon_step("dpadRight") == 1 and k.icon_step("panRight") == -1 and k.icon_step("panLeft") is None
assert "Outer right: next icon" in k.help_html() and "next heading" in k.help_html()
print("icon tests passed")
assert k.icon_step("dpadRight", True) == -1 and k.icon_step("panRight", True) == 1
assert k.thumb_script("dpadLeft", True) == "braille_nextLine" and k.thumb_script("panLeft", True) == "braille_scrollForward"
assert k.thumb_script("panLeft+panRight", True) == "braille_toFocus"
print("reverse tests passed")
assert k.decide((1, 2, 4), True, False, "") == k.FOCUS_MODE
assert k.finish(["control"], (1, 2, 4), True) is None
print("focus mode tests passed")
assert k.decide((7, 8), False, True, "") == k.STOP_SPEECH
assert k.decide((7, 8), False, False, "") == k.STOP_SPEECH
assert k.decide((1, 2, 3, 4, 5, 6, 7), True, True, "") == "control+backspace"
print("word backspace tests passed")
import compose as cm
c = cm.Composer()
for m in (1, 3, 0, 5):  # a b space e
    c.type_cell(m)
assert c.cells == [1, 3, 0, 5] and c.pos == 4
assert c.delete_word() and c.cells == [1, 3, 0] and c.pos == 3
assert c.delete_word() and c.cells == [] and c.pos == 0
c.type_cell(1); c.new_line(); c.type_cell(2); c.type_cell(3)
c.home(); assert c.pos == 2
c.end(); assert c.pos == 4
c.left(); c.backspace(); assert c.cells == [1, cm.NEW_LINE, 3] and c.pos == 2
assert c.display_cells() == [1, cm.NEW_LINE_CELL, 3, 0]
c.move_to(99); assert c.pos == 3
assert k.decide((2, 4, 5, 6), True, False, "") == k.COMPOSE
assert "composing box" in k.help_html()
print("composing box tests passed")
assert k.decide((2, 4, 5, 6, 7), True, False, "") is None
print("always compose tests passed")
assert k.decide((2, 3, 4), True, False, "") == k.AUTO_SEND
seen = set()
for _, d, _, _ in k.CHORDS:
    assert d not in seen, d
    seen.add(d)
print("send on dot 8 tests passed")
c = cm.Composer()
# "ab cd" newline "efg"
for m in (1, 3, 0, 9, 25):
    c.type_cell(m)
c.new_line()
for m in (17, 11, 27):
    c.type_cell(m)
assert c.pos == 9
c.up(); assert c.pos == 3, c.pos            # column 3 on the first line
c.down(); assert c.pos == 9, c.pos
c.text_start(); assert c.pos == 0
c.word_right(); assert c.pos == 3, c.pos     # start of "cd"
c.word_right(); assert c.pos == 6, c.pos     # start of "efg"
c.word_left(); assert c.pos == 3, c.pos
c.delete(); assert c.cells[3] == 25
c.text_end(); assert c.pos == len(c.cells)
assert not c.delete()
print("composing movement tests passed")
assert k.decide((1, 4, 5, 7), True, False, "") == "windows+d"
assert k.decide((1, 4, 5), True, False, "") == "delete"
print("desktop tests passed")

assert k.modifier_start((2, 8), True) == ["alt"]
assert k.modifier_start((1, 8), True) == ["windows"]
print("modifier tests passed")

assert k.decide((2, 3, 4, 5, 7), True, False, "") == k.TIME_DATE
assert k.decide((2, 3, 4, 5), True, False, "") == "alt+tab"
assert k.TIME_DATE in k.SPECIAL and "T with dot 7" in k.help_html()
print("time tests passed")

assert k.decide((2, 7), True, True, "") == "control+backspace"
assert k.decide((2, 7), True, False, "") == "control+backspace"
assert k.STOP_SPEECH in k.SPECIAL and "stop speech" in k.help_html()
print("stop speech tests passed")

assert k.finish(["NVDA"], (2,), False) == "NVDA+1"
assert k.finish(["control"], (3, 5, 6), False) == "control+0"
assert k.finish(["alt"], (2, 3, 6), False) == "alt+8"
assert k.finish(["function"], (2,), False) is None
assert all(1 in c or 4 in c for c in k.LETTERS.values())
print("number tests passed")

assert k.decide((2, 3, 4, 7), True, True, "") == "NVDA+s"
assert k.decide((2, 3, 4), True, True, "") == k.AUTO_SEND
print("speech mode tests passed")

assert k.decide((2, 5, 6, 7), True, False, "") == "alt+f4"
assert k.decide((2, 5, 6), True, False, "") == "control+f4"
print("alt f4 tests passed")
