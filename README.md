# Custom Braille Interface

An NVDA add-on that gives your braille display a full set of keyboard commands in every program, laid out like JAWS on the APH Chameleon 20, the NLS eReader and HumanWare Brailliant displays. It also adds a composing box for typing and fixing text before it goes to the program.

It works with any braille display that has a braille keyboard.

## Installing

Install it from NVDA's Add-on Store, or open the `.nvda-addon` file from this project's Releases page, answer Yes, and restart NVDA.

Space with dots 1 4 5 6 (the question mark) shows every command in a window you can read. NVDA's input help (NVDA+1) also says what each braille key does.

## Main commands

Chords are pressed with the space bar.

- Arrows: space with dot 1 (up), dot 4 (down), dot 3 (left), dot 6 (right).
- Home and End: space with dots 2 3 and dots 5 6. Page Up and Page Down: space with dots 1 2 and dots 4 5.
- Top and bottom of the document: space with L, and space with dots 4 5 6.
- Tab: space with dots 4 6. Shift+Tab: space with K.
- Escape: space with E or Z. Menu bar: space with M. Context menu: space with M and dot 7.
- Alt+Tab: space with T. Start menu: space with dots 3 4. Show the desktop: space with D and dot 7. Change the speech mode, like NVDA+S: space with S and dot 7. Say the time: space with T and dot 7. It works like NVDA+F12, including pressing it two or three times quickly.
- Next and previous tab: space with N and P. Close the tab: space with dots 2 5 6. Close the window (Alt+F4): space with dots 2 5 6 and dot 7.
- Copy, cut, paste: space with C, X, V. Delete: space with D.
- Switch between browse mode and focus mode: space with F.
- Press a dialog's default button: space with E and dot 7.
- Enter: dot 8. Backspace: dot 7. Delete the word before the cursor: space with dots 2 and 7. Stop speech: dots 7 and 8.
- A letter with dot 8 is Control and that letter; with dot 7, Shift and that letter.
- Any key with modifiers: space with dot 8 and the modifier dots (dot 3 Control, dot 7 Shift, dot 2 Alt, dot 1 Windows, dot 6 Insert, dot 5 NVDA, dot 4 function keys), let go, then press the key. Numbers are written in the lower part of the cell: dot 2 for 1, dots 2 3 for 2, through dots 3 5 6 for 0. For example, NVDA+1 is space with dots 5 and 8, then dot 2.
- Refresh a display that is stuck after being locked or asleep: space with R. The add-on also refreshes it every few seconds by itself.

## Buffer mode and the composing box

Buffer mode is on at first. Space with W switches it on and off.

With buffer mode on, typing braille in a text box opens a composing box on your display. Nothing goes to the program until you send it, so you can type at any speed and fix your text first. While you type in the box, NVDA does not speak what you type; it is shown in braille only.

- Dot 8 or Enter puts the text into the program, through NVDA's own braille translation. With "send on dot 8" on (space with S), Enter is pressed too, so a message is sent in one step.
- Move with the arrow keys, or space with dots 3 and 6 (letters), 2 and 5 (words), 1 and 4 (lines). Routing keys work too.
- Dot 7 or Backspace deletes; space with D deletes the letter under the cursor; space with dots 2 and 7 deletes a word; dots 7 and 8 stop speech; space with dot 8 starts a new line.
- Space with all six dots, or space with C, clears the box. Escape cancels and keeps your text for next time.

With buffer mode off, typing goes straight into the program, with contracted braille and word echo, including in web and app text boxes where NVDA normally has trouble.

## Settings

All the switches are in NVDA's menu, Preferences, Input gestures, category Custom Braille Interface: turning the commands on or off, the braille cursor in reading and editing boxes, the JAWS layout for the thumb keys, reversing the thumb keys, extra uses for the right thumb keys, the automatic display refresh, buffer mode and send on dot 8.

## Requirements

NVDA 2026.1 or later. Tested with NVDA 2026.3.

## Licence

GNU General Public License, version 2 or later.
