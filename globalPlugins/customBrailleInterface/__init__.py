# -*- coding: UTF-8 -*-
"""Custom Braille Interface: braille keyboard commands for every program NVDA reads.

The chords follow the JAWS layout for the APH Chameleon 20 and NLS eReader family. Also: a composing box (buffer mode)
for typing and fixing text before it goes to the program, contracted braille in web and app text boxes, word echo for
braille typing where programs do not report typed characters, and help in braille. The key table is in keys.py, the
composing box's editing in compose.py. Everything can be switched in NVDA's Input gestures (category Custom Braille
Interface)."""
import json
import os

import globalPluginHandler
import scriptHandler
import keyboardHandler
from logHandler import log

from . import keys
from . import compose

CATEGORY = "Custom Braille Interface"

# The braille cursor choices, whether the commands work everywhere, and whether the thumb keys use the JAWS layout
PREFS = {"reading": False, "editing": True, "everywhere": True, "jawsThumbs": False, "keepFresh": True, "iconThumbs": False, "reverseThumbs": False, "alwaysCompose": True, "autoSend": False, "composeIntroHeard": False}
REFRESH_MS = 3000
_loaded = [False]


def _path():
    try:
        import globalVars
        return os.path.join(globalVars.appArgs.configPath, "customBrailleInterface.json")
    except Exception:
        return ""


def load_prefs(force=False):
    if _loaded[0] and not force:
        return
    _loaded[0] = True
    try:
        with open(_path(), "r", encoding="utf-8") as f:
            data = json.load(f)
        for k in PREFS:
            if isinstance(data.get(k), bool):
                PREFS[k] = data[k]
    except Exception:
        pass


def on_secure_screen():
    """True on the Windows sign-in screen and other secure screens (such as User Account Control)."""
    try:
        import globalVars
        return bool(globalVars.appArgs.secure)
    except Exception:
        return False


def save_prefs():
    if on_secure_screen():
        return  # NVDA's settings on secure screens are read-only; changes last until the screen closes
    try:
        data = {}
        try:
            with open(_path(), "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            data = {}
        data.update(PREFS)
        with open(_path(), "w", encoding="utf-8") as f:
            json.dump(data, f)
    except Exception:
        log.error("Custom Braille Interface: could not save the braille choices", exc_info=True)


# Characters apps keep in their text that have no braille and are not meant to be seen, such as the object
# replacement character U+FFFC that web and app editors use. Without this, the display shows their code (\xfffc).
HIDDEN_CHARACTERS = frozenset("\ufffc\u200b\ufeff")
_original_translate = [None]


def _blank_hidden(text):
    """Fallback: each hidden character becomes a space, so the text keeps its length."""
    return "".join(" " if ch in HIDDEN_CHARACTERS else ch for ch in text)


def translate_without_hidden(original, args, kwargs):
    """Translate the text with the hidden characters left out, then rebuild NVDA's map between letters and braille
    cells so it still counts every original letter, and routing keys land where they should.
    NVDA's translation returns (cells, cell to letter, letter to cell, braille cursor)."""
    args = list(args)
    text = kwargs["inbuf"] if "inbuf" in kwargs else args[1]
    keep = [i for i, ch in enumerate(text) if ch not in HIDDEN_CHARACTERS]
    shown = "".join(text[i] for i in keep)
    new_index = []  # for each original letter: where it is, or would be, in the shown text
    count = 0
    for ch in text:
        new_index.append(count)
        if ch not in HIDDEN_CHARACTERS:
            count += 1

    def put(position, name, value):
        if name in kwargs:
            kwargs[name] = value
        elif len(args) > position:
            args[position] = value

    def get(position, name):
        if name in kwargs:
            return kwargs[name]
        return args[position] if len(args) > position else None
    put(1, "inbuf", shown)
    typeform = get(2, "typeform")
    if typeform is not None and len(typeform) == len(text):
        put(2, "typeform", [typeform[i] for i in keep])
    cursor = get(3, "cursorPos")
    if isinstance(cursor, int) and 0 <= cursor < len(text):
        put(3, "cursorPos", new_index[cursor])
    elif isinstance(cursor, int) and cursor == len(text):
        put(3, "cursorPos", len(shown))
    result = original(*args, **kwargs)
    cells, to_letter, to_cell = result[0], result[1], result[2]
    if not (isinstance(to_letter, list) and isinstance(to_cell, list) and len(to_letter) == len(cells)
            and len(to_cell) == len(shown)):
        raise ValueError("unexpected braille translation result")
    to_letter = [keep[v] if 0 <= v < len(keep) else len(text) for v in to_letter]
    to_cell = [to_cell[n] if n < len(to_cell) else len(cells) for n in new_index]
    return (cells, to_letter, to_cell) + tuple(result[3:])


def hide_placeholders():
    """Leave hidden placeholder characters off the display altogether."""
    if _original_translate[0] is not None:
        return
    try:
        import louisHelper
        original = louisHelper.translate
    except (ImportError, AttributeError):
        log.debugWarning("Custom Braille Interface: braille translation not found, placeholders stay as they are")
        return

    def translate(*args, **kwargs):
        text = kwargs.get("inbuf", args[1] if len(args) > 1 else None)
        if not isinstance(text, str) or not any(ch in HIDDEN_CHARACTERS for ch in text):
            return original(*args, **kwargs)
        try:
            return translate_without_hidden(original, args, dict(kwargs))
        except Exception:
            log.debugWarning("Custom Braille Interface: could not leave out placeholders, showing them as blanks", exc_info=True)
            if "inbuf" in kwargs:
                kwargs["inbuf"] = _blank_hidden(text)
            else:
                args = (args[0], _blank_hidden(text)) + tuple(args[2:])
            return original(*args, **kwargs)
    _original_translate[0] = original
    louisHelper.translate = translate


def show_placeholders_again():
    if _original_translate[0] is None:
        return
    try:
        import louisHelper
        louisHelper.translate = _original_translate[0]
    except ImportError:
        pass
    _original_translate[0] = None


def dots_of(gesture):
    mask = getattr(gesture, "dots", None)
    if not isinstance(mask, int) or isinstance(mask, bool):
        return None
    return tuple(d for d in range(1, 9) if mask & (1 << (d - 1))), bool(getattr(gesture, "space", False))


PAN_BACK = ("script_braille_scrollBack", "script_braille_previousLine")
PAN_FORWARD = ("script_braille_scrollForward", "script_braille_nextLine")


def free_display(gesture):
    """A message on the display (such as an announcement from the program) takes the panning keys, so with messages set to
    stay until a key is pressed, panning looks stuck. When a panning key is pressed and the message cannot go any further that
    way, the message is dismissed so the panning key moves through the text instead."""
    try:
        import braille
        h = braille.handler
        if h is None or h.buffer is not getattr(h, "messageBuffer", object()):
            return
        import globalCommands
        script = globalCommands.commands.getScript(gesture)
        name = getattr(script, "__name__", "")
        if name not in PAN_BACK and name not in PAN_FORWARD:
            return
        buf = h.buffer
        more_forward = buf.windowEndPos < len(buf.brailleCells)
        more_back = buf.windowStartPos > 0
        if (name in PAN_FORWARD and not more_forward) or (name in PAN_BACK and not more_back):
            h._dismissMessage()
            log.debug("Custom Braille Interface: a message was taking the panning key, so it was dismissed")
    except Exception:
        log.debugWarning("Custom Braille Interface: free_display failed", exc_info=True)


def _input_handler():
    try:
        from braille.input import handler  # NVDA 2026 and later
    except ImportError:
        from brailleInput import handler
    return handler


def finish_typed_word():
    """With contracted braille input, the word being typed is held back until it is finished. Finish it (type it, with
    no space after) before pressing another key, so it is not lost. NVDA's translate() does this; flushBuffer() would
    throw the word away."""
    try:
        finish = getattr(_input_handler(), "translate", None)
        if finish:
            finish()
    except Exception:
        log.debugWarning("Custom Braille Interface: could not finish the typed word", exc_info=True)


def do_gesture(gesture):
    """Do what NVDA does when this key is really pressed: run NVDA's own command for it if there is one (in browse
    mode the arrows, Home and End are NVDA's commands, as are keys with the NVDA key), otherwise pass the key to the
    program."""
    import inputCore
    emulate = getattr(inputCore.manager, "emulateGesture", None)
    if emulate:
        emulate(gesture)
        return
    found = scriptHandler.findScript(gesture)
    if found:
        found(gesture)
    elif isinstance(gesture, keyboardHandler.KeyboardInputGesture):
        gesture.send()


def press(name):
    """Press a key such as 'control+shift+tab' as if it were pressed on the computer keyboard."""
    try:
        try:
            g = keyboardHandler.KeyboardInputGesture.fromName(name)
        except Exception:
            if "NVDA" not in name.split("+"):
                raise
            g = keyboardHandler.KeyboardInputGesture.fromName(name.replace("NVDA", "insert"))
        do_gesture(g)
    except Exception:
        log.error("Custom Braille Interface: could not press " + name, exc_info=True)


def show_help():
    import ui
    try:
        ui.browseableMessage(keys.help_html(), "Custom Braille Interface commands", isHtml=True)
    except Exception:
        log.error("Custom Braille Interface: could not show the list of commands", exc_info=True)
        ui.message("The list of commands could not be shown")


def refresh_display(announce=False):
    """Send the current braille line to the display again. After the display is locked and unlocked, or wakes from
    sleep, it can keep showing its own text, and NVDA does not know to send its line again until something changes."""
    try:
        import braille
        h = braille.handler
        if h is None or not getattr(h, "enabled", True):
            return
        d = h.display
        if d is None or getattr(d, "name", "") == "noBraille" or not getattr(d, "numCells", 0):
            return
        h.update()
        if announce:
            import ui
            ui.message("Braille display refreshed")
    except Exception:
        log.debugWarning("Custom Braille Interface: could not refresh the braille display", exc_info=True)


def press_default_button():
    """Find the default button of the dialog in front (the one Enter would press, such as OK) and press it."""
    import api
    import ui
    _, S = _roles()
    try:
        top = api.getForegroundObject()
        found = None
        for n, obj in enumerate(top.recursiveDescendants):
            if n > 2000:
                break
            if S.DEFAULT in obj.states and S.UNAVAILABLE not in obj.states:
                found = obj
                break
        if found is None:
            ui.message("No default button here")
            return
        ui.message(found.name or "Default button")
        found.doAction()
    except Exception:
        log.error("Custom Braille Interface: could not press the default button", exc_info=True)
        ui.message("The default button could not be pressed")


def _select(obj):
    """Move the focus to a list item and select it, as an arrow key would."""
    try:
        acc = getattr(obj, "IAccessibleObject", None)
        if acc is not None:
            acc.accSelect(3, obj.IAccessibleChildID)  # take focus and take selection
            return True
    except Exception:
        pass
    try:
        pattern = getattr(obj, "UIASelectionItemPattern", None)
        if pattern is not None:
            pattern.Select()
        obj.setFocus()
        return True
    except Exception:
        log.debugWarning("Custom Braille Interface: could not select the item", exc_info=True)
    return False


def move_icon(step):
    """Go to the next (step 1) or previous (step -1) item in the list the focus is in, such as desktop icons."""
    import api
    import ui
    R, _ = _roles()
    obj = api.getFocusObject()
    target = obj
    for _ in range(500):
        target = target.next if step > 0 else target.previous
        if target is None or target.role == R.LISTITEM:
            break
    if target is None or target.role != R.LISTITEM:
        ui.message("Last item" if step > 0 else "First item")
        return
    if not _select(target):
        ui.message("Could not move to %s" % (target.name or "the item"))


def toggle_focus_mode(gesture):
    """Switch between browse mode and focus mode, as NVDA+Space does."""
    try:
        import globalCommands
        found = getattr(globalCommands.commands, "script_toggleVirtualBufferPassThrough", None)
        if found:
            found(gesture)
            return
        press("NVDA+space")
    except Exception:
        log.error("Custom Braille Interface: could not switch focus mode", exc_info=True)


_time_presses = [0.0, 0]  # when the time chord was last pressed, and how many quick presses in a row before this one


def say_time_or_date(gesture):
    """Like NVDA+F12: the time, and on quick second and third presses whatever NVDA+F12 does then. The add-on makes a new command for each chord, so
    NVDA cannot count the presses itself; the add-on counts them, with NVDA's own multiple-press time, and gives NVDA's
    command that count."""
    import time
    import config
    import globalCommands
    now = time.time()
    try:
        timeout = config.conf["keyboard"]["multiPressTimeout"] / 1000.0
    except Exception:
        timeout = 0.5
    count = _time_presses[1] + 1 if now - _time_presses[0] <= timeout else 0
    _time_presses[0], _time_presses[1] = now, count
    script = None
    try:
        # Whatever NVDA+F12 runs now: NVDA's own command, or an add-on's if one has taken the key (for example a third press).
        script = scriptHandler.findScript(keyboardHandler.KeyboardInputGesture.fromName("NVDA+f12"))
    except Exception:
        log.debugWarning("could not look up NVDA+F12", exc_info=True)
    if script is None:
        script = getattr(globalCommands.commands, "script_dateTime", None)
    if script is None or not hasattr(scriptHandler, "_lastScriptCount"):
        press("NVDA+f12")
        return
    saved = scriptHandler._lastScriptCount
    scriptHandler._lastScriptCount = count
    try:
        run_script(script, gesture)
    finally:
        scriptHandler._lastScriptCount = saved


def stop_speech():
    """Stop speech at once, as the Control key does."""
    import speech
    speech.cancelSpeech()


def run_script(script, gesture):
    """Run one of NVDA's own commands, from inside the script NVDA is already running for this key."""
    try:
        script(gesture)
    except Exception:
        log.error("Custom Braille Interface: could not run an NVDA command", exc_info=True)


_original_text_check = [None]


_last_focus = [None, ""]  # the last object that really got the focus (a focus event), and what kind of box it is
_piece_answer = [None, False]  # the last piece looked at, and whether it is inside an editable box


def editable_piece_in_focus_mode(obj):
    """A piece of a web or app text box (such as the paragraph you are typing in, which may not be marked editable
    itself), inside an editable box, in focus mode. NVDA cannot read text from such a piece, but typing into it is
    ordinary typing into the box."""
    try:
        ti = getattr(obj, "treeInterceptor", None)
        if ti is not None and not ti.passThrough:
            return False
        if _piece_answer[0] is obj:
            return _piece_answer[1]
        R, S = _roles()
        if inside_last_text_box(obj):
            _piece_answer[0], _piece_answer[1] = obj, True
            return True
        answer = False
        seen = []
        piece = obj
        for _ in range(25):
            if piece is None:
                break
            states = piece.states
            seen.append("%s%s%s" % (getattr(piece.role, "name", piece.role), "+editable" if S.EDITABLE in states else "",
                                    "+readonly" if S.READONLY in states else ""))
            # Chrome-based apps mark plain pieces of text read-only even inside a box you type in, so read-only
            # only counts against the box itself
            if piece.role == R.EDITABLETEXT or S.EDITABLE in states:
                answer = S.READONLY not in states
                break
            if piece.role == R.DOCUMENT:
                break  # a page, not a text box
            piece = getattr(piece, "parent", None)
        _piece_answer[0], _piece_answer[1] = obj, answer
        if not answer:
            log.debug("Custom Braille Interface: not inside a text box; from the focus up: %s" % ", ".join(seen))
        return answer
    except Exception:
        return False


def inside_last_text_box(obj):
    """The focus can slip from a text box onto a piece of text inside it with no focus event, so the last real focus
    tells which box the piece belongs to: if that was a text box in the same program, this piece is part of it. (Such
    pieces may not even appear to be inside the box, or in the same window, to NVDA, so only the program is checked.)"""
    box, kind = _last_focus
    if box is None or kind != "editing" or box is obj:
        return False
    try:
        return box.appModule is obj.appModule
    except Exception:
        return False


def _wrap_handler_property(cls, name, extra):
    """Replace one of NVDA's input handler properties with: NVDA's own answer, or extra(handler). Returns what to
    restore, or None if the property was not found."""
    owner = next((c for c in cls.__mro__ if name in c.__dict__), None)
    original = owner.__dict__[name] if owner is not None else None
    if original is None or not hasattr(original, "__get__"):
        return None

    def get(self):
        return bool(original.__get__(self, type(self))) or extra(self)
    saved = (name, cls.__dict__.get(name))
    setattr(cls, name, property(get))
    return saved


def _piece_is_text(handler):
    if _sending[0]:
        return True
    import api
    return editable_piece_in_focus_mode(api.getFocusObject())


def _contracted_in_piece(handler):
    table = getattr(handler, "_table", None)
    return bool(getattr(table, "contracted", False)) and not getattr(handler, "currentModifiers", None) \
        and _piece_is_text(handler)


def allow_contracted_in_web_boxes():
    """NVDA only accepts contracted braille when its focus is a text object it can read. Web and app editors often put
    NVDA's focus on an editable piece inside the box instead, and then every letter goes in uncontracted. Extend NVDA's
    check, and its final decision, so that an editable piece in focus mode counts too."""
    if _original_text_check[0] is not None:
        return
    try:
        cls = type(_input_handler())
        saved = []
        for name, extra in (("currentFocusIsTextObj", _piece_is_text), ("useContractedForCurrentFocus", _contracted_in_piece)):
            done = _wrap_handler_property(cls, name, extra)
            if done is not None:
                saved.append(done)
        _original_text_check[0] = (cls, saved)
        log.debug("Custom Braille Interface: contracted braille allowed in editable pieces of web and app text boxes (%s)" % (
            ", ".join(n for n, _ in saved) or "nothing found to extend"))
    except Exception:
        log.error("Custom Braille Interface: could not extend NVDA's text check", exc_info=True)


ECHO_CHECK_MS = 200  # after a word is sent, how long to wait for the program to report its characters back
_echo = {"heard": 0, "saved": None}  # characters NVDA has been told about, and what to put back


def _count_typed(original):
    def speakTypedCharacters(ch, *args, **kwargs):
        _echo["heard"] += 1
        return original(ch, *args, **kwargs)
    return speakTypedCharacters


def echo_typed_braille():
    """Word echo for braille typing in programs that do not report typed characters back to NVDA.

    NVDA types a translated word by sending its characters to the program, and its echo (speak typed characters or
    words) comes from the program reporting those characters back. Notepad does; Chrome-based apps such as Claude often
    do not, so NVDA says nothing. After each word is sent, wait a moment: if no characters were reported, hand them to
    NVDA's echo ourselves. The user's echo settings then decide what is spoken, and nothing is spoken twice."""
    if _echo["saved"] is not None:
        return
    try:
        import speech
        cls = type(_input_handler())
        owner = next((c for c in cls.__mro__ if "sendChars" in c.__dict__), None)
        original_send = owner.__dict__["sendChars"] if owner is not None else None
        original_speak = getattr(speech, "speakTypedCharacters", None)
        if original_send is None or original_speak is None:
            log.debug("Custom Braille Interface: NVDA's typing or echo not found, word echo left as NVDA has it")
            return

        def sendChars(self, chars, *args, **kwargs):
            before = _echo["heard"]
            result = original_send(self, chars, *args, **kwargs)
            if chars and not _sending[0]:  # the composing box sends quietly; it says "Sent" or "Text entered"
                import core
                core.callLater(ECHO_CHECK_MS, lambda: _echo_if_unheard(chars, before))
            return result
        _echo["saved"] = (cls, cls.__dict__.get("sendChars"), speech, original_speak)
        speech.speakTypedCharacters = _count_typed(original_speak)
        cls.sendChars = sendChars
        log.debug("Custom Braille Interface: word echo for braille typing in programs that do not report typed characters")
    except Exception:
        log.error("Custom Braille Interface: could not set up word echo", exc_info=True)


def _echo_if_unheard(chars, before):
    if _echo["heard"] != before:
        return  # the program reported the characters, and NVDA echoed them as usual
    saved = _echo["saved"]
    if saved is None:
        return
    speak = saved[3]
    log.debug("Custom Braille Interface: the program did not report typed characters; echoing %d" % len(chars))
    try:
        for ch in chars:
            speak(ch)
    except Exception:
        log.debugWarning("Custom Braille Interface: echo failed", exc_info=True)


def stop_echo_typed_braille():
    saved, _echo["saved"] = _echo["saved"], None
    if saved is None:
        return
    cls, original_send, speech, original_speak = saved
    try:
        speech.speakTypedCharacters = original_speak
        if original_send is None:
            del cls.sendChars  # NVDA's version lives on a parent class: removing ours uncovers it
        else:
            cls.sendChars = original_send
    except Exception:
        pass


def restore_text_check():
    if _original_text_check[0] is None:
        return
    cls, saved = _original_text_check[0]
    for name, original in saved:
        try:
            if original is None:
                delattr(cls, name)  # NVDA's version lives on a parent class: removing ours uncovers it
            else:
                setattr(cls, name, original)
        except Exception:
            pass
    _original_text_check[0] = None


def type_in_focus_mode(gesture):
    """Typing a braille letter on a web text box that is still in browse mode: switch to focus mode, so NVDA accepts
    contracted braille there, then type the letter."""
    try:
        import api
        import browseMode
        ti = api.getFocusObject().treeInterceptor
        if ti is not None and not ti.passThrough:
            ti.passThrough = True
            browseMode.reportPassThrough(ti)
        h = _input_handler()
        h.input(gesture.dots)
    except Exception:
        log.error("Custom Braille Interface: could not type in focus mode", exc_info=True)


COMPOSE_INTRO = ("Composing box. What you type shows on the braille display only and is not spoken until you send it. "
                 "Dot 8 sends.")
COMPOSE_HELP = ("Composing. Dot 8 or Enter puts the text in, and sends it if send on dot 8 is on. Arrow keys, or space "
                "with dots 3 and 6, 2 and 5, 1 and 4, move by cell, word and line. Dot 7 deletes, space with dots 2 and 7 deletes a word, dots 7 and 8 stop speech. "
                "Space with dot 8 is a new line. Space with C, or with all six dots, clears all the text. Escape or space with E cancels, keeping "
                "the text. Space with W turns buffer mode off. Space with S and dot 7 changes the speech mode.")


def quiet_speech():
    """Turn speech off for a moment, so only the add-on's own message is heard. Gives back a function that turns
    speech back to what it was."""
    try:
        import speech
        from speech.speech import SpeechMode
        before = speech.getState().speechMode
        speech.setSpeechMode(SpeechMode.off)
    except Exception:
        log.debugWarning("could not quiet speech", exc_info=True)
        return lambda: None

    def restore():
        try:
            speech.setSpeechMode(before)
        except Exception:
            log.error("could not turn speech back on", exc_info=True)
    return restore


def say(text):
    """Speak only: a braille message would push the composing box off the display."""
    try:
        import speech
        speech.speakMessage(text)
    except Exception:
        pass


class ComposeView(object):
    """Shows the composing box on the display, in its own braille buffer, in place of the program's text."""

    def __init__(self, composer):
        import braille
        try:
            from braille.regions.base import Region as region_class  # NVDA 2026 and later
        except ImportError:
            region_class = braille.Region
        try:
            from braille.buffers import BrailleBuffer as buffer_class
        except ImportError:
            buffer_class = braille.BrailleBuffer
        view = self

        class ComposeRegion(region_class):
            def update(self):
                cells = composer.display_cells()
                self.rawText = " " * len(cells)
                self.brailleCells = cells
                self.rawToBraillePos = list(range(len(cells)))
                self.brailleToRawPos = list(range(len(cells)))
                self.cursorPos = composer.pos
                self.brailleCursorPos = composer.pos

            def routeTo(self, braillePos):
                composer.move_to(braillePos)
                view.show()

        self.composer = composer
        self.region = ComposeRegion()
        self.buffer = buffer_class(braille.handler)
        self._saved_cursor = None  # the braille cursor setting to put back when the box closes

    def show(self):
        import braille
        import config
        h = braille.handler
        if self._saved_cursor is None:
            self._saved_cursor = bool(config.conf["braille"]["showCursor"])
        config.conf["braille"]["showCursor"] = True  # the box always shows where you are
        self.region.update()
        self.buffer.regions = [self.region]
        self.buffer.update()
        self.buffer.scrollTo(self.region, self.region.brailleCursorPos)
        h.buffer = self.buffer
        h.update()

    def hide(self):
        import braille
        import config
        h = braille.handler
        if self._saved_cursor is not None:
            config.conf["braille"]["showCursor"] = self._saved_cursor
            self._saved_cursor = None
        if h.buffer is self.buffer:
            h.buffer = h.mainBuffer
            h.update()

    def routing_cell(self, gesture):
        index = getattr(gesture, "routingIndex", None)
        if index is None:
            return None
        return self.buffer.windowStartPos + index


SENT_MESSAGE_DELAY_MS = 600  # how long speech stays quiet after the text goes in, before saying it was entered
SEND_ENTER_DELAY_MS = 300  # web and app text boxes need a moment to take in the typed text, or they ignore the Enter
_sending = [False]  # while the composing box sends, NVDA's braille typing always uses contracted braille


def send_composed(cells):
    """Give the composed cells to NVDA's own braille typing, one by one, as if typed now, then finish the last word.
    The text box is put in focus mode first, and NVDA is told to translate in contracted braille throughout, so the
    text goes in as grade 2 even where NVDA would not normally allow it. A new line is sent as Shift+Enter, so chat
    programs do not send the message early."""
    import api
    import browseMode
    ti = getattr(api.getFocusObject(), "treeInterceptor", None)
    if ti is not None and not ti.passThrough:
        ti.passThrough = True
        browseMode.reportPassThrough(ti)
    h = _input_handler()
    _sending[0] = True
    try:
        for cell in cells:
            if cell == compose.NEW_LINE:
                finish_typed_word()
                press("shift+enter")
            else:
                h.input(cell)
        finish_typed_word()
    finally:
        _sending[0] = False


def route_with_arrows(gesture):
    """When NVDA's routing fails in a text box: work out how far the routed cell is from the cursor on that line of
    the display, and move the cursor there with the left and right arrows."""
    try:
        import braille
        buf = braille.handler.buffer
        index = getattr(gesture, "routingIndex", None)
        if index is None:
            return
        region, pos = buf.bufferPosToRegionPos(buf.windowStartPos + index)
        to_letter = getattr(region, "brailleToRawPos", None)
        cursor = getattr(region, "cursorPos", None)
        if not to_letter or cursor is None or pos >= len(to_letter):
            return
        steps = to_letter[pos] - cursor
        for _ in range(abs(steps)):
            keyboardHandler.KeyboardInputGesture.fromName("rightArrow" if steps > 0 else "leftArrow").send()
        log.debug("Custom Braille Interface: NVDA's routing failed; moved %d places with arrow keys instead" % steps)
    except Exception:
        log.error("Custom Braille Interface: could not move the cursor with arrow keys", exc_info=True)


def _roles():
    import controlTypes
    return getattr(controlTypes, "Role", controlTypes), getattr(controlTypes, "State", controlTypes)


def api_focus():
    import api
    return api.getFocusObject()


def is_password_box(obj):
    """A box whose text is hidden, such as a password or PIN box. Its letters are never shown in a composing box."""
    try:
        _, S = _roles()
        return S.PROTECTED in obj.states
    except Exception:
        return False


def _input_help_on():
    try:
        import inputCore
        return bool(inputCore.manager.isInputHelpActive)
    except Exception:
        return False


class GlobalPlugin(globalPluginHandler.GlobalPlugin):
    scriptCategory = CATEGORY

    def __init__(self):
        super(GlobalPlugin, self).__init__()
        self._saved_cursor = None
        self._mods = None  # modifiers waiting for the key that finishes them
        self._kind_for = (None, "")  # (focus object, kind of box): worked out once per focus, as apps can be slow to ask
        self._composer = compose.Composer()  # the composing box's text, kept until it is sent
        self._view = None  # the composing box on the display, while it is open
        self._timer = None
        self._tick()
        hide_placeholders()
        allow_contracted_in_web_boxes()
        echo_typed_braille()

    def _tick(self):
        """Every few seconds, send the braille line again so a display that was locked or asleep catches up."""
        try:
            load_prefs()
            if PREFS["keepFresh"]:
                refresh_display()
            import core
            self._timer = core.callLater(REFRESH_MS, self._tick)
        except Exception:
            log.debugWarning("Custom Braille Interface: refresh timer failed", exc_info=True)

    def terminate(self, *args, **kwargs):
        if self._view is not None:
            self._close_compose("")
        show_placeholders_again()
        restore_text_check()
        stop_echo_typed_braille()
        if self._timer is not None:
            try:
                self._timer.Stop()
            except Exception:
                pass
            self._timer = None
        self.give_back_cursor()
        super(GlobalPlugin, self).terminate(*args, **kwargs)

    # ---- where we are
    def menu_place(self):
        try:
            import api
            R, _ = _roles()
            obj = api.getFocusObject()
            parent = getattr(obj, "parent", None)
            prole = parent.role if parent is not None else None
            if obj.role == R.MENUBAR or (obj.role == R.MENUITEM and prole == R.MENUBAR):
                return "bar"
            if obj.role in (R.MENUITEM, R.POPUPMENU) or prole in (R.POPUPMENU, R.MENUBAR):
                return "menu"
        except Exception:
            pass
        return ""

    def box_kind(self, obj=None):
        """"editing" for a box where text is typed, "reading" for read-only text, "" for anything else."""
        try:
            import api
            obj = obj or api.getFocusObject()
            R, S = _roles()
            editable = obj.role == R.EDITABLETEXT or S.EDITABLE in obj.states  # web text boxes too
            # Windows 11 Notepad and some word processors call their text a document; outside browse mode it is typed in
            if obj.role == R.DOCUMENT and getattr(obj, "treeInterceptor", None) is None:
                editable = True
            if editable:
                return "reading" if S.READONLY in obj.states else "editing"
            if editable_piece_in_focus_mode(obj):
                return "editing"  # a piece of a web or app text box, such as the paragraph being typed in
        except Exception:
            pass
        return ""

    # ---- the braille cursor
    def set_show_cursor(self, on):
        try:
            import braille
            import config
            if self._saved_cursor is None:
                self._saved_cursor = bool(config.conf["braille"]["showCursor"])
            if bool(config.conf["braille"]["showCursor"]) != bool(on):
                config.conf["braille"]["showCursor"] = bool(on)
                try:
                    braille.handler.update()
                except Exception:
                    pass
        except Exception:
            log.error("Custom Braille Interface: could not change the braille cursor", exc_info=True)

    def give_back_cursor(self):
        if self._saved_cursor is None:
            return
        try:
            import config
            config.conf["braille"]["showCursor"] = bool(self._saved_cursor)
        except Exception:
            pass
        self._saved_cursor = None

    def event_gainFocus(self, obj, nextHandler):
        try:
            load_prefs()
            if PREFS["everywhere"]:
                kind = self.box_kind(obj)
                self._kind_for = (obj, kind)
                _last_focus[0], _last_focus[1] = obj, kind
                if kind:
                    self.set_show_cursor(PREFS[kind])
                else:
                    self.give_back_cursor()
            elif self._saved_cursor is not None and not PREFS["everywhere"]:
                self.give_back_cursor()
        except Exception:
            log.error("Custom Braille Interface: braille cursor choice failed", exc_info=True)
        nextHandler()
        if self._view is not None:
            import core
            core.callLater(50, lambda: self._view is not None and self._view.show())

    # ---- the commands
    def _run(self, doc, action):
        """A script NVDA can run, whose description NVDA's input help (NVDA+1) speaks. action gets the gesture."""
        def script_customBraillePress(gesture):
            action(gesture)
        script_customBraillePress.__doc__ = doc
        return script_customBraillePress

    def _press_script(self, key):
        if key == keys.HELP:
            return self._run("Custom braille: show the list of braille commands", lambda g: show_help())
        if key == keys.AUTO_SEND:
            return self._run("Custom braille: send on dot 8 on or off", lambda g: self._toggle_auto_send())
        if key == keys.COMPOSE:
            return self._run("Custom braille: buffer mode on or off", lambda g: self._toggle_always_compose())
        if key == keys.FOCUS_MODE:
            return self._run("Custom braille: switch between browse mode and focus mode", toggle_focus_mode)
        if key == keys.STOP_SPEECH:
            return self._run("Custom braille: stop speech", lambda g: stop_speech())
        if key == keys.TIME_DATE:
            return self._run("Custom braille: say the time, or the date when pressed twice", say_time_or_date)
        if key == keys.REFRESH:
            return self._run("Custom braille: send the computer's text to the braille display again", lambda g: refresh_display(True))
        if key == keys.DEFAULT_BUTTON:
            return self._run("Custom braille: press the default button of the dialog", lambda g: press_default_button())

        def act(gesture):
            finish_typed_word()
            press(key)
        return self._run("Custom braille: " + keys.say_key(key), act)

    def _thumb_script(self, gesture):
        """With the JAWS thumb layout on, the NVDA command for a thumb key, or None."""
        if not PREFS["jawsThumbs"] or getattr(gesture, "source", "") not in ("hidBrailleStandard", "brailliantB"):
            return None
        name = keys.thumb_script(getattr(gesture, "id", ""), PREFS["reverseThumbs"])
        if not name:
            return None
        import globalCommands
        return getattr(globalCommands.commands, "script_" + name, None)

    def _icon_script(self, gesture):
        """The two right thumb keys. On a web page in browse mode: previous and next heading. On an icon or in a list:
        previous and next item. In a document or text box: previous and next paragraph. Anywhere else: the inner
        one says the current line and the outer one says the window title."""
        if not PREFS["iconThumbs"] or getattr(gesture, "source", "") != "hidBrailleStandard":
            return None
        step = keys.icon_step(getattr(gesture, "id", ""), PREFS["reverseThumbs"])
        if step is None:
            return None
        nxt = step > 0
        try:
            import api
            import globalCommands
            R, _ = _roles()
            obj = api.getFocusObject()
            ti = getattr(obj, "treeInterceptor", None)
            if ti is not None and not getattr(ti, "passThrough", True):
                found = getattr(ti, "script_nextHeading" if nxt else "script_previousHeading", None)
                if found:
                    return self._run("Custom braille: %s heading" % ("next" if nxt else "previous"), lambda g: run_script(found, g))
            if obj.role == R.LISTITEM:
                return self._run("Custom braille: %s icon or item in the list" % ("next" if nxt else "previous"), lambda g: move_icon(step))
            if self.box_kind(obj) or obj.role == R.DOCUMENT:
                key = "control+downArrow" if nxt else "control+upArrow"
                return self._run("Custom braille: %s paragraph" % ("next" if nxt else "previous"), lambda g: press(key))
            found = getattr(globalCommands.commands, "script_title" if nxt else "script_reportCurrentLine", None)
            if found:
                return self._run("Custom braille: %s" % ("say the window title" if nxt else "say the current line"), lambda g: run_script(found, g))
        except Exception:
            log.debugWarning("Custom Braille Interface: right thumb key failed", exc_info=True)
        return None

    # ---- the composing box
    def _open_compose(self, first=None):
        """Open the composing box. first: the letter that opened it by itself (always compose), typed into it."""
        if is_password_box(api_focus()):
            say("Password box: type straight in, the composing box is not used here")
            return
        try:
            finish_typed_word()
            had_text = not self._composer.is_empty()
            self._view = ComposeView(self._composer)
            if first is not None:
                self._composer.type_cell(first)
            self._view.show()
            load_prefs()
            if not PREFS["composeIntroHeard"]:
                # the first time ever: say that typing here is not spoken, so silence is not taken for a fault
                PREFS["composeIntroHeard"] = True
                save_prefs()
                say(COMPOSE_INTRO)
            elif had_text:
                say("Composing, with your unsent text")
            elif first is None:
                say("Composing. Dot 8 sends, space with E cancels.")
        except Exception:
            log.error("Custom Braille Interface: could not open the composing box", exc_info=True)
            self._view = None
            say("The composing box could not be opened")

    def _toggle_always_compose(self):
        """Buffer mode on or off. Switching it off while the box is open puts the box away; its text is kept."""
        load_prefs(True)
        PREFS["alwaysCompose"] = not PREFS["alwaysCompose"]
        save_prefs()
        if not PREFS["alwaysCompose"] and self._view is not None:
            self._close_compose("")
        kept = "" if self._composer.is_empty() else ". Your unsent text is kept"
        if PREFS["alwaysCompose"]:
            say("Buffer mode on. Typing is shown in braille only, not spoken, until you send%s" % kept)
        else:
            say("Buffer mode off%s" % kept)

    def _toggle_auto_send(self):
        load_prefs(True)
        PREFS["autoSend"] = not PREFS["autoSend"]
        save_prefs()
        say("Send on dot 8 %s" % ("on" if PREFS["autoSend"] else "off"))

    def _close_compose(self, message):
        view, self._view = self._view, None
        if view is not None:
            view.hide()
        if message:
            say(message)

    def _compose_send(self):
        cells = list(self._composer.cells)
        if not cells:
            self._close_compose("Nothing to send")
            return
        focus = api_focus()
        if not self.box_kind(focus) == "editing":
            say("You are not in a text box. Space with W puts the box away with your text kept; go to the text box "
                "and open it again.")
            return
        self._close_compose("")
        # Speech stays quiet while the text goes in and Enter is pressed (no echo of the words, nothing the program
        # says), then only "Sent" or "Text entered" is spoken.
        restore = quiet_speech()

        def report(words):
            restore()
            say(words)
        try:
            send_composed(cells)
            self._composer.clear()
            load_prefs()
            import core
            if PREFS["autoSend"]:
                core.callLater(SEND_ENTER_DELAY_MS, lambda: press("enter"))
                core.callLater(SEND_ENTER_DELAY_MS + SENT_MESSAGE_DELAY_MS, lambda: report("Sent"))
            else:
                core.callLater(SENT_MESSAGE_DELAY_MS, lambda: report("Text entered"))
        except Exception:
            restore()
            log.error("Custom Braille Interface: could not send the composed text", exc_info=True)
            say("Could not send. Your text is kept: space with W brings it back.")

    def _compose_script(self, gesture):
        """While the composing box is open, the braille keys edit it. Keys it does not use (thumb keys, the
        computer keyboard) work as usual."""
        c = self._composer
        view = self._view
        if "routerkey" in str(getattr(gesture, "id", "")).lower():
            def route(g):
                cell = view.routing_cell(g)
                if cell is not None:
                    c.move_to(cell)
                    view.show()
            return self._run("Composing: move the cursor here", route)
        def edit(action, doc):
            def act(g):
                action()
                if self._view is not None:
                    self._view.show()
            return self._run("Composing: " + doc, act)
        keyboard = self._compose_keyboard(gesture, edit)
        if keyboard is not False:
            return keyboard
        got = dots_of(gesture)
        if got is None:
            return None
        dots, space = got
        if not space:
            if dots == (8,):
                return self._run("Composing: send the text", lambda g: self._compose_send())
            if dots == (7,):
                return edit(c.backspace, "delete the cell before the cursor")
            if dots == keys.STOP_DOTS:
                return self._run("Composing: stop speech", lambda g: stop_speech())
            mask = sum(1 << (d - 1) for d in dots if d <= 6)
            if mask:
                return edit(lambda: c.type_cell(mask), "type")
            return None
        moves = {(): (c.space, "space"), (8,): (c.new_line, "new line"), (3,): (c.left, "cursor left"),
                 (6,): (c.right, "cursor right"), (2,): (c.word_left, "word left"), (5,): (c.word_right, "word right"),
                 (1,): (c.up, "line up"), (4,): (c.down, "line down"), (2, 3): (c.home, "start of the line"),
                 (5, 6): (c.end, "end of the line"), (1, 2, 3): (c.text_start, "start of the text"),
                 (4, 5, 6): (c.text_end, "end of the text"), (1, 4, 5): (c.delete, "delete the cell under the cursor"),
                 (2, 7): (c.delete_word, "delete the word before the cursor"),
                 (1, 2, 3, 4, 5, 6, 7): (c.delete_word, "delete the word before the cursor")}
        if dots in moves:
            action, doc = moves[dots]
            return edit(action, doc)
        if dots in ((1, 5), (1, 3, 5, 6)):
            return self._run("Composing: cancel, nothing is sent",
                             lambda g: self._close_compose("Cancelled. Nothing sent. Your text is kept for next time."))
        if dots in ((1, 4), (1, 2, 3, 4, 5, 6)):
            def clear(g):
                c.clear()
                if self._view is not None:
                    self._view.show()
                say("Cleared")
            return self._run("Composing: clear all the text, to start again", clear)
        if dots == (2, 4, 5, 6):
            return self._run("Composing: buffer mode off, keeping the text", lambda g: self._toggle_always_compose())
        if dots == (2, 3, 4, 7):
            return self._run("Composing: change the speech mode, like NVDA+S", lambda g: press("NVDA+s"))
        if dots == (2, 3, 4):
            return self._run("Custom braille: send on dot 8 on or off", lambda g: self._toggle_auto_send())
        if dots == (1, 4, 5, 6):
            return self._run("Composing: say the keys", lambda g: say(COMPOSE_HELP))
        return self._run("Composing: not used here", lambda g: say("Not used while composing"))

    def _compose_keyboard(self, gesture, edit):
        """Computer keyboard keys in the composing box: the usual movement and editing keys work on the box. Returns
        a script, None for a key the box leaves to the program, or False when it is not a keyboard key."""
        if not isinstance(gesture, keyboardHandler.KeyboardInputGesture):
            return False
        c = self._composer
        name = str(getattr(gesture, "mainKeyName", "")).lower()
        mods = sorted(str(m).lower() for m in (getattr(gesture, "modifierNames", None) or []))
        table = {
            ((), "leftarrow"): (c.left, "cursor left"), ((), "rightarrow"): (c.right, "cursor right"),
            ((), "uparrow"): (c.up, "line up"), ((), "downarrow"): (c.down, "line down"),
            ((), "home"): (c.home, "start of the line"), ((), "end"): (c.end, "end of the line"),
            (("control",), "leftarrow"): (c.word_left, "word left"), (("control",), "rightarrow"): (c.word_right, "word right"),
            (("control",), "home"): (c.text_start, "start of the text"), (("control",), "end"): (c.text_end, "end of the text"),
            ((), "backspace"): (c.backspace, "delete the cell before the cursor"),
            (("control",), "backspace"): (c.delete_word, "delete the word before the cursor"),
            ((), "delete"): (c.delete, "delete the cell under the cursor"),
        }
        found = table.get((tuple(mods), name))
        if found:
            return edit(*found)
        if not mods and name == "enter":
            return self._run("Composing: send the text", lambda g: self._compose_send())
        if not mods and name == "escape":
            return self._run("Composing: cancel, nothing is sent",
                             lambda g: self._close_compose("Cancelled. Nothing sent. Your text is kept for next time."))
        return None

    def _routing_script(self, gesture):
        """Routing keys in a text box. If a word is half typed in contracted braille, finish it first: NVDA cannot tell
        where the key points while the unfinished cells are on the display. Then route; and if NVDA's routing fails, as
        it can in Chrome-based apps, move the cursor there with arrow keys instead."""
        if "routerkey" not in str(getattr(gesture, "id", "")).lower():
            return None
        try:
            import globalCommands
            route = getattr(globalCommands.commands, "script_braille_routeTo", None)
            focus = api_focus()
            if self._kind_for[0] is not focus:
                self._kind_for = (focus, self.box_kind(focus))
            typing = self._kind_for[1] == "editing"
            half_typed = bool(getattr(_input_handler(), "bufferBraille", None))
        except Exception:
            return None
        if route is None or not (typing or half_typed):
            return None

        def go(g):
            try:
                route(g)
            except Exception:
                log.debugWarning("Custom Braille Interface: NVDA's routing failed, moving with arrow keys", exc_info=True)
                route_with_arrows(g)

        def act(g):
            if half_typed:
                finish_typed_word()
                import core
                core.callLater(80, lambda: go(g))
            else:
                go(g)
        return self._run("Custom braille: move the cursor here", act)

    def _modifier_script(self, dots, space, helping):
        """The two-step sequence: space with dot 8 and modifier dots, then the key. None if this gesture is not part of one."""
        start = keys.modifier_start(dots, space)
        if start:
            words = " ".join(w for _, n, w in keys.MODIFIERS if n in start)
            if helping:
                return self._run("Custom braille: start a key with " + words + ", then press the key", lambda g: None)

            def begin(gesture):
                import ui
                self._mods = start
                ui.message(words)
            return self._run("Custom braille: " + words, begin)
        if self._mods is None or helping:
            return None
        # NVDA may look a script up more than once, so the waiting modifiers are only cleared when the script runs.
        key = keys.finish(self._mods, dots, space)
        if not key:
            def cancel(gesture):
                import ui
                self._mods = None
                ui.message("Cancelled")
            return self._run("Custom braille: cancel", cancel)
        pressing = self._press_script(key)

        def done(gesture):
            self._mods = None
            pressing(gesture)
        return self._run(pressing.__doc__, done)

    def getScript(self, gesture):
        found = super(GlobalPlugin, self).getScript(gesture)
        if found is not None:
            return found
        try:
            load_prefs()
            if not PREFS["everywhere"]:
                return None
            if self._view is not None:
                return self._compose_script(gesture)
            free_display(gesture)
            thumb = self._thumb_script(gesture) or self._icon_script(gesture)
            if thumb:
                return thumb
            routing = self._routing_script(gesture)
            if routing:
                return routing
            got = dots_of(gesture)
            if got is None:
                return None
            dots, space = got
            focus = api_focus()
            if self._kind_for[0] is not focus:
                self._kind_for = (focus, self.box_kind(focus))
                if self._kind_for[1]:
                    self.set_show_cursor(PREFS[self._kind_for[1]])
            typing = self._kind_for[1] == "editing"
            ti = getattr(focus, "treeInterceptor", None)
            browse = ti is not None and not ti.passThrough
            plain = not space and dots and not any(d in (7, 8) for d in dots)
            if (plain and typing and PREFS["alwaysCompose"] and self._mods is None and not _input_help_on()
                    and not is_password_box(focus)):
                mask = sum(1 << (d - 1) for d in dots)
                return self._run("Custom braille: start composing with this letter", lambda g: self._open_compose(first=mask))
            if plain and typing and not browse and dots != (6,) and self._mods is None:
                return None  # an ordinary letter while typing: straight to NVDA, nothing to work out
            helping = _input_help_on()
            seq = self._modifier_script(dots, space, helping)
            if seq:
                return seq
            if plain and typing and browse and not helping:
                return self._run("Custom braille: switch to focus mode and type", type_in_focus_mode)
            place = self.menu_place() if (not space and dots == (7,)) else ""
            key = keys.decide(dots, space, typing, place)
            if key:
                return self._press_script(key)
        except Exception:
            log.debugWarning("Custom Braille Interface: braille check failed", exc_info=True)
        return None

    @scriptHandler.script(description="Turn the Custom Braille Interface commands on or off", category=CATEGORY)
    def script_cbi_toggleEverywhere(self, gesture):
        import ui
        load_prefs(True)
        PREFS["everywhere"] = not PREFS["everywhere"]
        save_prefs()
        if not PREFS["everywhere"]:
            self.give_back_cursor()
            self._mods = None
        ui.message("Custom Braille Interface %s" % ("on" if PREFS["everywhere"] else "off"))

    @scriptHandler.script(description="Show or hide the braille cursor in the kind of box you are in (reading or editing), in every program", category=CATEGORY)
    def script_cbi_toggleCursorEverywhere(self, gesture):
        import ui
        load_prefs(True)
        kind = self.box_kind()
        if not kind:
            ui.message("Go into a text box first")
            return
        PREFS[kind] = not PREFS[kind]
        save_prefs()
        self.set_show_cursor(PREFS[kind])
        ui.message("Braille cursor %s in %s boxes" % ("shown" if PREFS[kind] else "hidden", kind))

    @scriptHandler.script(description="Use the JAWS layout for the thumb keys, or go back to your own", category=CATEGORY)
    def script_cbi_toggleJawsThumbs(self, gesture):
        import ui
        load_prefs(True)
        PREFS["jawsThumbs"] = not PREFS["jawsThumbs"]
        save_prefs()
        ui.message("Thumb keys: %s" % ("JAWS layout" if PREFS["jawsThumbs"] else "your own layout"))

    @scriptHandler.script(description="Turn on or off sending the braille line to the display again every few seconds, for a display that gets stuck after it is locked or asleep", category=CATEGORY)
    def script_cbi_toggleKeepFresh(self, gesture):
        import ui
        load_prefs(True)
        PREFS["keepFresh"] = not PREFS["keepFresh"]
        save_prefs()
        ui.message("Automatic braille refresh %s" % ("on" if PREFS["keepFresh"] else "off"))

    @scriptHandler.script(description="Turn on or off the two right thumb keys: icons, headings, paragraphs, current line and window title", category=CATEGORY)
    def script_cbi_toggleIconThumbs(self, gesture):
        import ui
        load_prefs(True)
        PREFS["iconThumbs"] = not PREFS["iconThumbs"]
        save_prefs()
        ui.message("Right thumb keys %s" % ("on" if PREFS["iconThumbs"] else "off"))

    @scriptHandler.script(description="Reverse the thumb keys this add-on sets, so back and forward swap", category=CATEGORY)
    def script_cbi_toggleReverseThumbs(self, gesture):
        import ui
        load_prefs(True)
        PREFS["reverseThumbs"] = not PREFS["reverseThumbs"]
        save_prefs()
        ui.message("Thumb keys %s" % ("reversed" if PREFS["reverseThumbs"] else "the usual way round"))

    @scriptHandler.script(description="Buffer mode on or off: typing braille in a text box opens the composing box", category=CATEGORY)
    def script_cbi_toggleAlwaysCompose(self, gesture):
        self._toggle_always_compose()

    @scriptHandler.script(description="Send on dot 8 on or off: dot 8 in the composing box also presses Enter", category=CATEGORY)
    def script_cbi_toggleAutoSend(self, gesture):
        self._toggle_auto_send()

    @scriptHandler.script(description="Show the list of Custom Braille Interface commands", category=CATEGORY)
    def script_cbi_showHelp(self, gesture):
        show_help()
