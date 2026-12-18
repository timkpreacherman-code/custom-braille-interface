# -*- coding: UTF-8 -*-
"""Custom Braille Interface: which key each braille gesture presses.

Pure Python with no NVDA imports, so it can be tested on its own and used to write the help page.
The chords follow the JAWS layout for the HumanWare family of displays (APH Chameleon 20, NLS eReader,
Brailliant BI X), with a few additions where they do not clash."""

LETTERS = {
    "a": (1,), "b": (1, 2), "c": (1, 4), "d": (1, 4, 5), "e": (1, 5), "f": (1, 2, 4), "g": (1, 2, 4, 5), "h": (1, 2, 5), "i": (2, 4),
    "j": (2, 4, 5), "k": (1, 3), "l": (1, 2, 3), "m": (1, 3, 4), "n": (1, 3, 4, 5), "o": (1, 3, 5), "p": (1, 2, 3, 4), "q": (1, 2, 3, 4, 5),
    "r": (1, 2, 3, 5), "s": (2, 3, 4), "t": (2, 3, 4, 5), "u": (1, 3, 6), "v": (1, 2, 3, 6), "w": (2, 4, 5, 6), "x": (1, 3, 4, 6),
    "y": (1, 3, 4, 5, 6), "z": (1, 3, 5, 6),
}
LETTER_OF = {v: k for k, v in LETTERS.items()}
# Numbers in the lower part of the cell, to finish a modifier sequence (NVDA+1 is space with dots 5 8, then dot 2).
# No letter uses these shapes, since every letter has dot 1 or dot 4.
LOWER_DIGITS = {(2,): "1", (2, 3): "2", (2, 5): "3", (2, 5, 6): "4", (2, 6): "5",
                (2, 3, 5): "6", (2, 3, 5, 6): "7", (2, 3, 6): "8", (3, 5): "9", (3, 5, 6): "0"}

HELP = "help"
DEFAULT_BUTTON = "defaultButton"
REFRESH = "refreshDisplay"
FOCUS_MODE = "focusMode"
TIME_DATE = "timeDate"
STOP_SPEECH = "stopSpeech"
COMPOSE = "compose"
AUTO_SEND = "autoSend"
SPECIAL = (HELP, DEFAULT_BUTTON, REFRESH, FOCUS_MODE, COMPOSE, AUTO_SEND, TIME_DATE, STOP_SPEECH)

# Space with these dots presses one key. (group, dots, key, words for the help list)
CHORDS = [
    ("Moving around", (1,), "upArrow", "Up arrow"),
    ("Moving around", (4,), "downArrow", "Down arrow"),
    ("Moving around", (3,), "leftArrow", "Left arrow"),
    ("Moving around", (6,), "rightArrow", "Right arrow"),
    ("Moving around", (2, 3), "home", "Home"),
    ("Moving around", (5, 6), "end", "End"),
    ("Moving around", (1, 2), "pageUp", "Page Up"),
    ("Moving around", (4, 5), "pageDown", "Page Down"),
    ("Moving around", (1, 2, 3), "control+home", "Top of the document (L)"),
    ("Moving around", (4, 5, 6), "control+end", "Bottom of the document"),
    ("Moving around", (4, 6), "tab", "Tab"),
    ("Moving around", (1, 3), "shift+tab", "Shift+Tab (K)"),
    ("Windows and programs", (3, 4), "windows", "Start menu"),
    ("Windows and programs", (1, 4, 5, 7), "windows+d", "Show the desktop, Windows+D; again to bring the windows back (D with dot 7)"),
    ("Windows and programs", (1, 3, 4), "f10", "Menu bar (M)"),
    ("Windows and programs", (1, 3, 4, 7), "applications", "Context menu, the Applications key (M with dot 7)"),
    ("Windows and programs", (1, 5), "escape", "Escape (E)"),
    ("Windows and programs", (1, 3, 5, 6), "escape", "Escape (Z)"),
    ("Windows and programs", (2, 3, 4, 5), "alt+tab", "Alt+Tab, switch program (T)"),
    ("Windows and programs", (2, 3, 4, 7), "NVDA+s", "Change the speech mode: talk, beeps, on demand or off, like NVDA+S (S with dot 7)"),
    ("Windows and programs", (2, 3, 4, 5, 7), TIME_DATE, "Say the time, like NVDA+F12; press two or three times quickly for what NVDA+F12 says then (T with dot 7)"),
    ("Windows and programs", (1, 3, 4, 5), "control+tab", "Next tab or document, Control+Tab (N)"),
    ("Windows and programs", (1, 2, 3, 4), "control+shift+tab", "Previous tab or document, Control+Shift+Tab (P)"),
    ("Windows and programs", (2, 5, 6), "control+f4", "Close the tab or document, Control+F4"),
    ("Windows and programs", (2, 5, 6, 7), "alt+f4", "Close the window, Alt+F4 (dots 2 5 6 with dot 7)"),
    ("Windows and programs", (1, 2, 5), "f1", "Help, F1 (H)"),
    ("Windows and programs", (1, 2, 4), FOCUS_MODE, "Switch between browse mode and focus mode, like NVDA+Space, on web pages and forms (F)"),
    ("Windows and programs", (1, 3, 5), "alt+downArrow", "Open a list or combo box (O)"),
    ("Windows and programs", (2, 4, 6), "alt+upArrow", "Close a list or combo box"),
    ("Windows and programs", (7,), "capsLock", "Caps Lock on or off"),
    ("Windows and programs", (1, 5, 7), DEFAULT_BUTTON, "Press the default button of the dialog, such as OK, wherever you are in it (E with dot 7)"),
    ("Editing", (1, 4, 5), "delete", "Delete (D)"),
    ("Editing", (2, 7), "control+backspace", "Delete the word before the cursor, Control+Backspace (dot 2, the previous word, with dot 7)"),
    ("Editing", (1, 2, 3, 4, 5, 6, 7), "control+backspace", "Delete the word before the cursor, Control+Backspace (all seven dots, as in JAWS)"),
    ("Editing", (1, 3, 4, 6), "control+x", "Cut (X)"),
    ("Editing", (1, 4), "control+c", "Copy (C)"),
    ("Editing", (1, 2, 3, 6), "control+v", "Paste (V)"),
    ("Writing", (2, 4, 5, 6), COMPOSE, "Buffer mode on or off: when on, typing in a text box opens the composing box; when off, typing goes straight into the program (W)"),
    ("Writing", (2, 3, 4), AUTO_SEND, "Send on dot 8 on or off: dot 8 in the composing box also presses Enter, so a message goes in one step (S)"),
    ("Help", (1, 2, 3, 5), REFRESH, "Send the computer's text to the display again, if it is stuck after you lock and unlock it (R)"),
    ("Help", (1, 4, 5, 6), HELP, "This list of commands (question mark)"),
]
CHORD_KEY = {dots: key for _, dots, key, _ in CHORDS}

# Space with dot 8 and these dots starts a key with modifiers; the next key you press finishes it.
MODIFIERS = [(3, "control", "Control"), (7, "shift", "Shift"), (2, "alt", "Alt"), (1, "windows", "Windows key"),
             (6, "insert", "Insert"), (5, "NVDA", "NVDA key"), (4, "function", "Function key")]
FUNCTION_LETTERS = "abcdefghijkl"

DOT_KEYS = {7: "backspace", 8: "enter"}
STOP_DOTS = (7, 8)  # dots 7 and 8 together, without space: stop speech

# The JAWS layout for the four thumb keys, used only when it is switched on. Off by default, so the thumb keys keep
# whatever NVDA and your own Input gestures give them now. Key names, left to right: the Standard HID braille driver
# (NLS eReader) says dpadLeft, panLeft, panRight, dpadRight; HumanWare's brailliantB driver says up, left, right, down.
# (key names, NVDA script, words)
THUMBS = [
    (("dpadleft", "up"), "braille_previousLine", "Outer left: previous line"),
    (("panleft", "left"), "braille_scrollBack", "Inner left: pan back"),
    (("panright", "right"), "braille_scrollForward", "Inner right: pan forward"),
    (("dpadright", "down"), "braille_nextLine", "Outer right: next line"),
    (("panleft+panright", "left+right"), "braille_toFocus", "Both inner keys together: braille goes back to the focus"),
]
THUMB_SCRIPT = {name: script for names, script, _ in THUMBS for name in names}


# The two right thumb keys (optional, off at first). What they do depends on where the focus is (see __init__.py):
# icons and list items, headings in browse mode, paragraphs in text, otherwise current line and window title.
# (key names, direction, words)
ICON_THUMBS = [
    (("panright",), -1, "Inner right: previous icon or item in a list; on a web page, previous heading; in a document, previous paragraph; anywhere else, say the current line"),
    (("dpadright",), 1, "Outer right: next icon or item in a list; on a web page, next heading; in a document, next paragraph; anywhere else, say the window title"),
]
ICON_STEP = {name: step for names, step, _ in ICON_THUMBS for name in names}


def icon_step(key_id, reverse=False):
    """-1 or 1 for the right thumb keys, from the driver's key name such as 'dpadRight', or None. reverse swaps the two."""
    step = ICON_STEP.get(str(key_id).lower())
    return -step if (step is not None and reverse) else step


REVERSED = {"braille_previousLine": "braille_nextLine", "braille_nextLine": "braille_previousLine",
            "braille_scrollBack": "braille_scrollForward", "braille_scrollForward": "braille_scrollBack"}


def thumb_script(key_id, reverse=False):
    """The NVDA script for a thumb key in the JAWS layout, from the driver's key name such as 'panLeft', or None.
    reverse swaps back and forward, for people who prefer the keys the other way round."""
    name = THUMB_SCRIPT.get("+".join(sorted(str(key_id).lower().split("+"))))
    return REVERSED.get(name, name) if reverse else name

KEY_WORDS = {"upArrow": "Up arrow", "downArrow": "Down arrow", "leftArrow": "Left arrow", "rightArrow": "Right arrow",
             "pageUp": "Page Up", "pageDown": "Page Down", "capsLock": "Caps Lock", "applications": "Applications key",
             "windows": "Windows", "NVDA": "NVDA", "space": "Space"}


def say_key(name):
    """'control+shift+tab' -> 'Control+Shift+Tab', for speech and braille."""
    parts = []
    for p in name.split("+"):
        parts.append(KEY_WORDS.get(p, p.upper() if len(p) == 1 or (p[0] == "f" and p[1:].isdigit()) else p.capitalize()))
    return "+".join(parts)


def dots_words(dots):
    return "dot " + str(dots[0]) if len(dots) == 1 else "dots " + " ".join(str(d) for d in dots)


def modified_letter(dots):
    """A letter held with dot 7 (Shift) and/or dot 8 (Control), such as 'control+g', or None."""
    mods = []
    if 8 in dots:
        mods.append("control")
    if 7 in dots:
        mods.append("shift")
    if not mods:
        return None
    letter = LETTER_OF.get(tuple(d for d in dots if d <= 6))
    return "+".join(mods + [letter]) if letter else None


def modifier_start(dots, space):
    """For space with dot 8 and at least one more dot: the modifier names, in the order they are written. Otherwise None."""
    if not space or 8 not in dots or len(dots) < 2:
        return None
    mods = [name for dot, name, _ in MODIFIERS if dot in dots]
    return mods or None


def combine(mods, key):
    """Put modifiers in front of a key name, without repeating one: ['shift'], 'control+home' -> 'shift+control+home'."""
    out = []
    for p in list(mods) + key.split("+"):
        if p not in out:
            out.append(p)
    return "+".join(out)


def finish(mods, dots, space):
    """The key that finishes a modifier sequence, or None if this gesture cannot finish it (the sequence is cancelled)."""
    mods = list(mods)
    function = "function" in mods
    if function:
        mods.remove("function")
    if space:
        if not dots:
            return None if function else combine(mods, "space")
        key = CHORD_KEY.get(dots)
        if function or not key or key in SPECIAL:
            return None
        return combine(mods, key)
    if not function and len(dots) == 1 and dots[0] in DOT_KEYS:
        return combine(mods, DOT_KEYS[dots[0]])
    if 8 in dots:
        mods.append("control")
    if 7 in dots:
        mods.append("shift")
    cell = tuple(d for d in dots if d <= 6)
    if not function and cell in LOWER_DIGITS:
        return combine(mods, LOWER_DIGITS[cell])
    letter = LETTER_OF.get(cell)
    if not letter:
        return None
    if function:
        i = FUNCTION_LETTERS.find(letter)
        return combine(mods, "f%d" % (i + 1)) if i >= 0 else None
    return combine(mods, letter)


def decide(dots, space, typing, place):
    """What a braille gesture should press, as a key name, HELP, or None to leave it to NVDA.
    typing: the cursor is in a box where text is typed. place: "bar" on the menu bar, "menu" in a menu, otherwise ""."""
    if not space:
        if dots == STOP_DOTS:
            return STOP_SPEECH
        if place and dots == (7,):
            return "escape"
        if len(dots) == 1 and dots[0] in DOT_KEYS:
            # in a box where text is typed NVDA must finish the word first, then press Enter itself
            return None if typing else DOT_KEYS[dots[0]]
        if any(d in (7, 8) for d in dots):
            combo = modified_letter(dots)
            if combo and (not typing or (8 in dots and 7 not in dots)):
                return combo
        return None
    return CHORD_KEY.get(dots)


def help_html():
    """The list of commands as a web page, for the help window and the add-on's help file."""
    rows = []
    group = None
    for g, dots, _, words in CHORDS:
        if g != group:
            if group is not None:
                rows.append("</ul>")
            rows.append("<h2>%s (space with the dots)</h2>\n<ul>" % g)
            group = g
        rows.append("<li>Space with %s: %s</li>" % (dots_words(dots), words))
    rows.append("</ul>")
    mods = "\n".join("<li>Dot %d: %s</li>" % (d, w) for d, _, w in MODIFIERS)
    return """<h1>Custom Braille Interface commands</h1>
<p>These work in every program. Most of them follow the JAWS layout for the APH Chameleon 20, NLS eReader and Brailliant displays. Press Escape to close this list.</p>
<h2>Without space</h2>
<ul>
<li>Dot 8 alone: Enter. Dot 7 alone: Backspace. In a box where you type, NVDA does these itself so your last word is not lost.</li>
<li>Dot 7 alone in a menu: Escape, to back out.</li>
<li>Dots 7 and 8 together: stop speech.</li>
<li>A letter with dot 8: Control and that letter, such as dots 1 4 8 for Control+C.</li>
<li>A letter with dot 7: Shift and that letter, outside text boxes. A letter with dots 7 and 8: Control+Shift and that letter.</li>
</ul>
%s
<h2>Keys with Control, Alt, Shift, Windows or a function key</h2>
<p>Press space with dot 8 and the dots of the modifiers you want, all together. You hear the modifiers. Let go, then press the key itself: a letter, a number in the lower part of the cell (dot 2 for 1, dots 2 3 for 2, and so on to dots 3 5 6 for 0), dot 8 for Enter, dot 7 for Backspace, space alone, or any chord above, such as space with dot 6 for the right arrow.</p>
<ul>
%s
</ul>
<p>Examples: Alt+F4 is space with dots 2 4 8, then D. Control+Shift+Right arrow is space with dots 3 7 8, then space with dot 6. F5 is space with dots 4 8, then E. For a function key, A is F1 and so on to L for F12.</p>
<p>Any other key cancels the sequence.</p>
<h2>When the display gets stuck</h2>
<p>After you lock and unlock the display, or it wakes from sleep, it can keep showing its own words instead of the computer's. Every few seconds this add-on sends the computer's text to the display again, so it catches up by itself. Space with R does it at once. The automatic refresh can be turned off in Input gestures.</p>
<h2>Buffer mode and the composing box</h2>
<p>With buffer mode on (space with W switches it on and off), typing braille in a text box opens a composing box on your display, with the letter you typed in it. Nothing goes to the program yet, so you can type at any speed and fix your text first. With buffer mode off, typing goes straight into the program. If you switch it off while the box holds text, the text is kept and comes back the next time the box opens.</p>
<p>Which to use is your choice. Typing straight into the program works well in ordinary programs such as Notepad and Word. In some web pages and apps, NVDA has trouble taking contracted braille in their text boxes; buffer mode works the same everywhere, so it is the dependable choice there, and it is on unless you switch it off.</p>
<p><strong>Speech:</strong> while you type in the box, NVDA does not speak what you type, because nothing has reached the program yet. Your text is on the braille display only. NVDA speaks again when you send it (dot 8), and it tells you "Text entered" or "Sent". If you rely on speech while typing, switch buffer mode off with space and W.</p>
<p>In the box, the braille keys and the computer keys move and edit as usual:</p>
<ul>
<li>Dot 8, or Enter: put all the text into the program, through NVDA's own braille translation, and close the box. With "send on dot 8" on (space with S switches it), Enter is pressed as well, so a message is sent in one step, and NVDA says "Sent". With it off, NVDA says "Text entered".</li>
<li>Space with dot 3 and dot 6, or the left and right arrows: a cell left or right.</li>
<li>Space with dot 2 and dot 5, or Control with the left and right arrows: a word left or right.</li>
<li>Space with dot 1 and dot 4, or the up and down arrows: the line above or below.</li>
<li>Space with dots 2 3 and dots 5 6, or Home and End: the start or end of the line. Space with L and space with dots 4 5 6, or Control+Home and Control+End: the start or end of all the text.</li>
<li>Routing keys put the cursor on a cell, and the thumb keys pan as usual.</li>
<li>Dot 7, or Backspace: delete the cell before the cursor. Space with D, or Delete: delete the cell under the cursor. Space with dots 2 and 7, space with all seven dots, or Control+Backspace: delete the word before the cursor. Dots 7 and 8: stop speech.</li>
<li>Space with dot 8: a new line, sent as Shift+Enter so a chat program does not send your message early.</li>
<li>Space with E or Z, or Escape: cancel. Nothing is sent, and your text is kept for next time.</li>
<li>Space with C, or space with all six dots: clear all the text in the box, to start a new message fresh. The box stays open.</li>
<li>Space with dots 1 4 5 6 says these keys.</li>
</ul>
<p>Fix capitals in the box before you send: move back and add dot 6 in front of the letter.</p>
<h2>Learning the keys</h2>
<ul>
<li>Space with dots 1 4 5 6 (question mark) opens this list.</li>
<li>NVDA's input help, NVDA+1, also works: press any braille key or chord and NVDA says what it does without doing it. Press NVDA+1 again to stop.</li>
</ul>
<h2>Thumb keys</h2>
<p>The thumb keys are left as NVDA has them. If you switch on "right thumb keys" in Input gestures, the two right thumb keys change with where you are:</p>
<ul>
%s
</ul>
<p>On the desktop and in file lists they go through the icons in order, and at the ends you hear First item or Last item. A web page in focus mode, such as when you are typing in a form, counts as a document. </p>
<p>Another command in Input gestures reverses the thumb keys this add-on sets, so back and forward swap: on the right, the outer key goes back and the inner key forward, and in the JAWS layout below, previous and next line swap and so do pan back and pan forward. Thumb keys you set yourself in Input gestures are not changed.</p>
<p>The other thumb keys are left as NVDA has them, including any you changed yourself. If you would rather have the JAWS layout, turn it on with the command "Use the JAWS layout for the thumb keys" in Input gestures. Run it again to go back. The JAWS layout is:</p>
<ul>
%s
</ul>
<h2>Turning it on and off</h2>
<p>In NVDA's menu, open Preferences, then Input gestures, and find the category Custom Braille Interface. There you can turn all of these commands on or off, show or hide the braille cursor in the kind of box you are in, switch the thumb keys between your own and the JAWS layout, and open this list. You can give each a key of your own.</p>
<p>Chords not listed here are left to NVDA, and so are the cursor routing keys.</p>""" % ("\n".join(rows), mods, "\n".join("<li>%s</li>" % w for _, _, w in ICON_THUMBS),
   "\n".join("<li>%s</li>" % w for _, _, w in THUMBS))
