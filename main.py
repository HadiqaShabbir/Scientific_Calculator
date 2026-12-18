"""Scientific Calculator - Python + Tkinter.

Features: trig / inverse trig / hyperbolic, logs, powers and roots, factorial,
combinations, permutations, memory keys, history panel, DEG/RAD mode,
dark theme, live preview, copy result and full keyboard support.
"""

import ast
import math
import operator
import re
import tkinter as tk
from pathlib import Path

# -- Settings --
APP_DIR = Path(__file__).resolve().parent
FONT = "Segoe UI"

# -- Colour themes (bg, hover, text colour for every key role) --
THEMES = {
    "light": {
        "bg": "#D6EAF8", "display": "#FFFFFF", "text": "#1B2631",
        "muted": "#5D6D7E", "error": "#C0392B",
        "num": ("#FFFFFF", "#EAF2F8", "#1B2631"),
        "func": ("#AED6F1", "#85C1E9", "#1B2631"),
        "op": ("#5DADE2", "#3498DB", "#FFFFFF"),
        "eq": ("#2874A6", "#1F618D", "#FFFFFF"),
        "clear": ("#F1948A", "#EC7063", "#FFFFFF"),
        "mem": ("#D6EAF8", "#BFDDF2", "#1B2631"),
    },
    "dark": {
        "bg": "#1B2631", "display": "#17202A", "text": "#F4F6F7",
        "muted": "#99A3AE", "error": "#F1948A",
        "num": ("#34495E", "#415B76", "#F4F6F7"),
        "func": ("#2C3E50", "#3A5169", "#D6EAF8"),
        "op": ("#2E86C1", "#3498DB", "#FFFFFF"),
        "eq": ("#28B463", "#2ECC71", "#FFFFFF"),
        "clear": ("#CB4335", "#E74C3C", "#FFFFFF"),
        "mem": ("#1B2631", "#2C3E50", "#AED6F1"),
    },
}


# -- Calculation engine (no UI code, so it is easy to test) --
class Engine:
    """Turns text like '2sin(30)+3^2' into a number, safely (no eval)."""

    BINARY = {
        ast.Add: operator.add, ast.Sub: operator.sub,
        ast.Mult: operator.mul, ast.Div: operator.truediv,
    }

    def __init__(self):
        self.degrees = True
        self.ans = 0.0

    def functions(self):
        """Functions allowed in an expression. Trig respects DEG / RAD."""
        deg = self.degrees
        to_rad = math.radians if deg else (lambda x: x)
        from_rad = math.degrees if deg else (lambda x: x)

        def tan(x):
            # -- tan is undefined at 90, 270... degrees --
            if abs(math.cos(to_rad(x))) < 1e-12:
                raise ValueError("tan undefined")
            return math.tan(to_rad(x))

        def whole(x):
            if x != int(x) or x < 0:
                raise ValueError("needs a whole number")
            return int(x)

        def factorial(x):
            if whole(x) > 170:
                raise OverflowError
            return math.factorial(whole(x))

        return {
            "sin": lambda x: math.sin(to_rad(x)),
            "cos": lambda x: math.cos(to_rad(x)),
            "tan": tan,
            "asin": lambda x: from_rad(math.asin(x)),
            "acos": lambda x: from_rad(math.acos(x)),
            "atan": lambda x: from_rad(math.atan(x)),
            "sinh": math.sinh, "cosh": math.cosh, "tanh": math.tanh,
            "ln": math.log, "log": math.log10, "exp": math.exp,
            "sqrt": math.sqrt,
            "cbrt": lambda x: math.copysign(abs(x) ** (1 / 3), x),
            "abs": abs, "fact": factorial,
            "comb": lambda n, k: math.comb(whole(n), whole(k)),
            "perm": lambda n, k: math.perm(whole(n), whole(k)),
        }

    @staticmethod
    def prepare(expr):
        """Convert display symbols into valid Python and add hidden multiplies."""
        text = (expr.replace("×", "*").replace("÷", "/").replace("−", "-")
                .replace("^", "**").replace("π", "pi").replace("√", "sqrt")
                .replace("∛", "cbrt").replace("%", "/100"))
        # -- 2pi, 3sin(30), 2(3+4) and (1+2)(3+4) mean multiplication --
        text = re.sub(r"(?<=[\d)])(?=[A-Za-z(])", "*", text)
        text = re.sub(r"(?<=\))(?=\d)", "*", text)
        text = re.sub(r"(?<=pi)(?=[\dA-Za-z(])", "*", text)
        return text

    def evaluate(self, expr):
        tree = ast.parse(self.prepare(expr), mode="eval")
        result = self._walk(tree.body, self.functions())
        if isinstance(result, complex):
            raise ValueError("complex result")
        return float(result)

    def _walk(self, node, funcs):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.Name):
            consts = {"pi": math.pi, "e": math.e, "ans": self.ans}
            if node.id in consts:
                return consts[node.id]
            raise SyntaxError("unknown name")
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
            value = self._walk(node.operand, funcs)
            return -value if isinstance(node.op, ast.USub) else value
        if isinstance(node, ast.BinOp):
            left = self._walk(node.left, funcs)
            right = self._walk(node.right, funcs)
            if isinstance(node.op, ast.Pow):
                if abs(right) > 10000:  # -- stop huge powers freezing the app --
                    raise OverflowError
                result = left ** right
                if isinstance(result, complex):
                    raise ValueError("complex result")
                return result
            if type(node.op) in self.BINARY:
                return self.BINARY[type(node.op)](left, right)
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id in funcs and not node.keywords):
            return funcs[node.func.id](*[self._walk(a, funcs) for a in node.args])
        raise SyntaxError("not allowed")


def format_number(value):
    """12 significant digits, no trailing zeros, tiny float noise becomes 0."""
    if abs(value) < 1e-12:
        return "0"
    if value.is_integer() and abs(value) < 1e15:
        return str(int(value))
    return f"{value:.12g}"


def error_message(error):
    if isinstance(error, ZeroDivisionError):
        return "Cannot divide by zero"
    if isinstance(error, OverflowError):
        return "Result too large"
    if isinstance(error, ValueError):
        return "Invalid input"
    return "Incomplete expression"


# -- Flat coloured key (tk.Button ignores colours on macOS) --
class Key(tk.Label):
    def __init__(self, parent, text, command, role, size=13):
        super().__init__(parent, text=text, width=5, pady=11, cursor="hand2",
                         font=(FONT, size, "bold"), takefocus=0)
        self.command, self.role = command, role
        self.normal = self.hover = None
        self.bind("<Enter>", lambda e: self.config(bg=self.hover))
        self.bind("<Leave>", lambda e: self.config(bg=self.normal))
        self.bind("<Button-1>", lambda e: self.command())

    def paint(self, theme):
        self.normal, self.hover, fg = theme[self.role]
        self.config(bg=self.normal, fg=fg)


# -- Main application --
class CalculatorApp:
    def __init__(self, root):
        self.root = root
        self.engine = Engine()
        self.memory = 0.0
        self.history = []
        self.fresh = False   # -- True right after "=", so typing starts a new sum --
        self.dark = False
        self.history_open = False
        self.keys = []

        root.title("Scientific Calculator")
        root.resizable(False, False)

        self.main = tk.Frame(root, padx=10, pady=10)
        self.main.pack(side="left")
        self.build_display()
        self.build_keypad()
        self.build_history_panel()
        self.apply_theme()

        self.entry.bind("<Key>", self.on_key)
        self.entry.bind("<KeyRelease>", lambda e: self.refresh())
        self.entry.bind("<Return>", lambda e: self.equals() or "break")
        self.entry.bind("<Escape>", lambda e: self.clear() or "break")
        self.entry.focus_set()

    # -- Display --
    def build_display(self):
        self.display = tk.Frame(self.main, padx=12, pady=8)
        self.display.pack(fill="x", pady=(0, 8))

        top = tk.Frame(self.display)
        top.pack(fill="x")
        self.mode_label = tk.Label(top, text="DEG", font=(FONT, 9, "bold"))
        self.mode_label.pack(side="left")
        self.memory_label = tk.Label(top, text="", font=(FONT, 9, "bold"))
        self.memory_label.pack(side="left", padx=8)

        self.entry = tk.Entry(self.display, font=(FONT, 26), justify="right",
                              bd=0, relief="flat", highlightthickness=0)
        self.entry.pack(fill="x", pady=(4, 0))
        self.preview = tk.Label(self.display, text="", font=(FONT, 14), anchor="e")
        self.preview.pack(fill="x")

    # -- Keypad --
    def build_keypad(self):
        self.keypad = tk.Frame(self.main)
        self.keypad.pack()

        def put(text, kind="value"):
            return lambda: self.put(text, kind)

        # -- Top row: mode, memory and tools --
        self.mode_key = self.add_key("DEG", self.toggle_mode, "mem", 0, 0, 10)
        top_keys = [("MC", self.memory_clear), ("MR", self.memory_recall),
                    ("M+", lambda: self.memory_add(1)),
                    ("M-", lambda: self.memory_add(-1)),
                    ("Copy", self.copy_result), ("History", self.toggle_history)]
        for col, (text, command) in enumerate(top_keys, start=1):
            self.add_key(text, command, "mem", 0, col, 10)
        self.theme_key = self.add_key("Dark", self.toggle_theme, "mem", 0, 7, 10)

        # -- Function keys (left four columns) and number keys (right four) --
        rows = [
            [("sin", put("sin(")), ("cos", put("cos(")), ("tan", put("tan(")), ("|x|", put("abs(")),
             ("C", self.clear, "clear"), ("⌫", self.backspace, "clear"), ("(", put("(")), (")", put(")"))],
            [("sin⁻¹", put("asin(")), ("cos⁻¹", put("acos(")), ("tan⁻¹", put("atan(")), ("1/x", put("1/(")),
             ("π", put("π"), "num"), ("e", put("e"), "num"), ("%", put("%", "op"), "op"), ("÷", put("÷", "op"), "op")],
            [("sinh", put("sinh(")), ("cosh", put("cosh(")), ("tanh", put("tanh(")), ("n!", put("fact(")),
             ("7", put("7"), "num"), ("8", put("8"), "num"), ("9", put("9"), "num"), ("×", put("×", "op"), "op")],
            [("ln", put("ln(")), ("log", put("log(")), ("eˣ", put("exp(")), ("nCr", put("comb(")),
             ("4", put("4"), "num"), ("5", put("5"), "num"), ("6", put("6"), "num"), ("−", put("-", "op"), "op")],
            [("x²", put("^2", "op")), ("x³", put("^3", "op")), ("xʸ", put("^", "op")), ("nPr", put("perm(")),
             ("1", put("1"), "num"), ("2", put("2"), "num"), ("3", put("3"), "num"), ("+", put("+", "op"), "op")],
            [("√x", put("√(")), ("∛x", put("∛(")), ("10ˣ", put("10^(")), ("Ans", put("ans")),
             ("±", self.negate, "func"), ("0", put("0"), "num"), (".", put("."), "num"), ("=", self.equals, "eq")],
        ]
        for r, row in enumerate(rows, start=1):
            for c, item in enumerate(row):
                text, command = item[0], item[1]
                role = item[2] if len(item) > 2 else "func"
                self.add_key(text, command, role, r, c, 13 if role != "func" else 11)

        for c in range(8):
            self.keypad.columnconfigure(c, weight=1, uniform="keys")

    def add_key(self, text, command, role, row, col, size):
        key = Key(self.keypad, text, command, role, size)
        key.grid(row=row, column=col, padx=2, pady=2, sticky="nsew")
        self.keys.append(key)
        return key

    # -- History panel --
    def build_history_panel(self):
        self.side = tk.Frame(self.root, padx=10, pady=10)
        self.side_title = tk.Label(self.side, text="History", font=(FONT, 14, "bold"))
        self.side_title.pack(anchor="w")
        self.side_hint = tk.Label(self.side, text="Click an item to reuse it",
                                  font=(FONT, 9))
        self.side_hint.pack(anchor="w", pady=(0, 6))
        self.listbox = tk.Listbox(self.side, width=34, font=(FONT, 11), bd=0,
                                  highlightthickness=0, activestyle="none")
        self.listbox.pack(fill="both", expand=True)
        self.listbox.bind("<<ListboxSelect>>", self.reuse_history)
        self.clear_history_key = Key(self.side, "Clear history", self.clear_history, "clear", 10)
        self.clear_history_key.pack(fill="x", pady=(8, 0))
        self.keys.append(self.clear_history_key)

    # -- Theme --
    def apply_theme(self):
        t = THEMES["dark" if self.dark else "light"]
        for frame in (self.root, self.main, self.keypad, self.side):
            frame.config(bg=t["bg"])
        for widget in (self.display, self.mode_label, self.memory_label, self.preview):
            widget.config(bg=t["display"])
        self.display.winfo_children()[0].config(bg=t["display"])  # -- top info bar --
        self.entry.config(bg=t["display"], fg=t["text"], insertbackground=t["text"])
        self.mode_label.config(fg=t["muted"])
        self.memory_label.config(fg=t["muted"])
        self.preview.config(fg=t["muted"])
        self.side_title.config(bg=t["bg"], fg=t["text"])
        self.side_hint.config(bg=t["bg"], fg=t["muted"])
        self.listbox.config(bg=t["display"], fg=t["text"],
                            selectbackground=t["op"][0], selectforeground="white")
        for key in self.keys:
            key.paint(t)
        self.theme = t

    def toggle_theme(self):
        self.dark = not self.dark
        self.theme_key.config(text="Light" if self.dark else "Dark")
        self.apply_theme()
        self.entry.focus_set()

    # -- Typing into the display --
    def put(self, text, kind="value"):
        """Insert text at the cursor. After '=', a number starts a new sum
        but an operator carries on from the result."""
        if self.fresh:
            if kind != "op":
                self.entry.delete(0, tk.END)
            self.fresh = False
        self.entry.insert(tk.INSERT, text)
        self.entry.focus_set()
        self.refresh()

    def on_key(self, event):
        char = event.char
        keyboard_ops = {"+": "+", "-": "-", "*": "×", "/": "÷", "^": "^", "%": "%"}
        if char and char in "0123456789.()":
            self.put(char)
            return "break"
        if char in keyboard_ops:
            self.put(keyboard_ops[char], "op")
            return "break"
        if char == "=":
            self.equals()
            return "break"
        if char and (char.isalpha() or char == ",") or event.keysym in ("BackSpace", "Delete"):
            if self.fresh:  # -- typing a function name after a result --
                if char:
                    self.entry.delete(0, tk.END)
                self.fresh = False

    def backspace(self):
        if self.fresh:
            self.fresh = False
        index = self.entry.index(tk.INSERT)
        before = self.entry.get()[:index]
        # -- delete a whole name like "sin(" in one go --
        match = re.search(r"(?:[a-z]+|[√∛])\($", before)
        count = len(match.group(0)) if match else 1
        if index > 0:
            self.entry.delete(index - count, index)
        self.refresh()

    def clear(self):
        self.entry.delete(0, tk.END)
        self.fresh = False
        self.refresh()

    def negate(self):
        text = self.entry.get()
        if not text:
            return
        if text.startswith("-(") and text.endswith(")"):
            text = text[2:-1]
        else:
            text = f"-({text})"
        self.entry.delete(0, tk.END)
        self.entry.insert(0, text)
        self.refresh()

    # -- Calculating --
    def current_value(self):
        try:
            return self.engine.evaluate(self.entry.get())
        except Exception:
            return None

    def refresh(self):
        """Live preview of the answer while typing (errors stay quiet)."""
        self.preview.config(fg=self.theme["muted"])
        value = None if self.fresh or not self.entry.get() else self.current_value()
        self.preview.config(text="" if value is None else "= " + format_number(value))

    def equals(self):
        expr = self.entry.get().strip()
        if not expr:
            return
        try:
            value = self.engine.evaluate(expr)
        except Exception as error:
            self.preview.config(text=error_message(error), fg=self.theme["error"])
            self.root.bell()
            return
        result = format_number(value)
        self.engine.ans = value
        self.history.append((expr, result))
        self.listbox.insert(0, f"{expr} = {result}")
        self.entry.delete(0, tk.END)
        self.entry.insert(0, result)
        self.entry.icursor(tk.END)
        self.preview.config(text="", fg=self.theme["muted"])
        self.fresh = True

    # -- Mode, memory and tools --
    def toggle_mode(self):
        self.engine.degrees = not self.engine.degrees
        label = "DEG" if self.engine.degrees else "RAD"
        self.mode_key.config(text=label)
        self.mode_label.config(text=label)
        self.refresh()
        self.entry.focus_set()

    def memory_clear(self):
        self.memory = 0.0
        self.memory_label.config(text="")

    def memory_recall(self):
        text = format_number(self.memory)
        self.put(f"({text})" if self.memory < 0 else text)

    def memory_add(self, sign):
        value = self.current_value()
        if value is None:
            self.root.bell()
            return
        self.memory += sign * value
        self.memory_label.config(text="M = " + format_number(self.memory))

    def copy_result(self):
        value = self.current_value()
        if value is None:
            self.root.bell()
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(format_number(value))
        self.preview.config(text="Copied!", fg=self.theme["muted"])

    # -- History --
    def toggle_history(self):
        self.history_open = not self.history_open
        if self.history_open:
            self.side.pack(side="right", fill="y")
        else:
            self.side.pack_forget()

    def reuse_history(self, event):
        selection = self.listbox.curselection()
        if selection:
            expr, _ = self.history[len(self.history) - 1 - selection[0]]
            self.entry.delete(0, tk.END)
            self.entry.insert(0, expr)
            self.fresh = False
            self.refresh()
            self.entry.focus_set()

    def clear_history(self):
        self.history.clear()
        self.listbox.delete(0, tk.END)


def main():
    root = tk.Tk()
    # -- Window icon (skipped quietly if the file is missing) --
    try:
        root.iconphoto(True, tk.PhotoImage(file=APP_DIR / "iconblock.png"))
    except tk.TclError:
        pass
    CalculatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()