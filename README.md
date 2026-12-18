# Scientific Calculator

A scientific calculator desktop app built with Python and Tkinter.
I first made it in my first year of university and later added more features,
a cleaner design and a safer calculation engine.

## Screenshots
| Dark theme | Light theme with history |
|---|---|
| ![Dark theme](screenshot_dark.png) | ![Light theme with history](screenshot_light.png) |

## Features
- Trigonometry: sin, cos, tan, their inverses, and sinh, cosh, tanh
- Logarithms and powers: ln, log, eˣ, 10ˣ, x², x³, xʸ
- Roots and more: √x, ∛x, 1/x, |x|, n!, nCr, nPr
- Constants: π, e and `Ans` (your last answer)
- DEG / RAD angle mode
- Brackets and implied multiplication (`2π`, `3sin(30)`, `(1+2)(3+4)`)
- Memory keys: MC, MR, M+, M-
- Live answer preview while typing
- History panel: click an old calculation to reuse it
- Light and dark themes
- Copy result to the clipboard
- Clear error messages (for example "Cannot divide by zero")
- Full keyboard support

## Run
    python main.py

Python 3.8+ is required. Tkinter comes with Python on Windows and macOS.
On Linux you may need `sudo apt install python3-tk`.

## Keyboard
| Key | Action |
|---|---|
| 0-9 . + - * / ^ % ( ) | Type into the display |
| Enter or = | Calculate |
| Backspace | Delete (removes a whole name like `sin(` at once) |
| Esc | Clear |

## How it works
Expressions are not run with `eval()`. They are parsed with Python's `ast`
module, and only numbers, basic operators and a fixed list of maths functions
are allowed, so typed text can never run arbitrary code.
The calculation engine (`Engine`) is separate from the interface, which makes
it easy to test.

## Notes
- `%` divides by 100, so `50%` gives `0.5`.
- Results show up to 12 significant digits.
