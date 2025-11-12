import tkinter as tk
from math import sqrt, pow, log10, pi, e

# Function to handle button clicks
def click(event):
    text = event.widget.cget("text")

    if text == "×":
        text = "*"
    elif text == "÷":
        text = "/"
    elif text == "%":
        expr = screen.get()
        try:
            for op in ["+", "-", "*", "/"]:
                if op in expr:
                    left, right = expr.rsplit(op, 1)
                    left_val = float(left)
                    right_val = float(right)
                    percent_val = left_val * right_val / 100
                    screen.set(f"{left}{op}{percent_val}")
                    return
            value = float(expr)
            screen.set(str(value / 100))
        except Exception:
            screen.set("Error")
        return
    elif text == "±":
        try:
            value = float(screen.get())
            screen.set(str(-value))
            return
        except ValueError:
            screen.set("Error")
            return

    if text == "=":
        try:
            result = eval(str(screen.get()))
            screen.set(result)
        except Exception:
            screen.set("Error")
    elif text == "C":
        screen.set("")
    elif text == "CE":
        current_text = screen.get()
        screen.set(current_text[:-1])
    else:
        screen.set(screen.get() + text)

# Functions for scientific calculations
def square():
    try:
        result = pow(float(screen.get()), 2)
        screen.set(result)
    except ValueError:
        screen.set("Error")

def reciprocal():
    try:
        result = 1 / float(screen.get())
        screen.set(result)
    except ZeroDivisionError:
        screen.set("Error")
    except ValueError:
        screen.set("Error")

def square_root():
    try:
        result = sqrt(float(screen.get()))
        screen.set(result)
    except ValueError:
        screen.set("Error")

def cube():
    try:
        result = pow(float(screen.get()), 3)
        screen.set(result)
    except ValueError:
        screen.set("Error")

def cube_root():
    try:
        result = float(screen.get()) ** (1 / 3)
        screen.set(result)
    except ValueError:
        screen.set("Error")

def log_base_10():
    try:
        result = log10(float(screen.get()))
        screen.set(result)
    except ValueError:
        screen.set("Error")

def add_pi():
    screen.set(screen.get() + str(pi))

def add_e():
    screen.set(screen.get() + str(e))

# Initialize the main Tkinter window
root = tk.Tk()
root.title("Scientific Calculator")
root.geometry("400x550")
root.resizable(False, False)

# Display for the calculator
screen = tk.StringVar()
screen.set("")
entry = tk.Entry(root, textvar=screen, font="Arial 20", justify="right", bd=0, relief="flat", bg="#D6EAF8", fg="black")
entry.pack(fill=tk.BOTH, ipadx=8, pady=10, padx=10)

# Button frame
button_frame = tk.Frame(root, bg="#D6EAF8")
button_frame.pack()

# Button layout
buttons = [
    ["%", "CE", "C", "π"],
    ["1/x", "x²", "√x", "log10"],
    ["x³", "∛x", "e", "÷"],
    ["7", "8", "9", "×"],
    ["4", "5", "6", "-"],
    ["1", "2", "3", "+"],
    ["±", "0", ".", "="]
]

# Colors for buttons
number_color = "#85C1E9"
operator_color = "#5DADE2"
function_color = "#AED6F1"
equals_color = "#3498DB"

# Add buttons to the frame
for row in buttons:
    button_row = tk.Frame(button_frame, bg="#D6EAF8")
    button_row.pack(fill=tk.BOTH)
    for btn_text in row:
        btn = tk.Button(
            button_row,
            text=btn_text,
            font="Arial 16",
            bg=function_color if btn_text not in ["÷", "×", "-", "+", "="] + ["7", "8", "9", "4", "5", "6", "1", "2", "3", "0"] else (operator_color if btn_text in ["÷", "×", "-", "+"] else equals_color),
            fg="white" if btn_text in ["÷", "×", "-", "+", "="] else "black",
            height=2,
            width=5,
            bd=2,  # Set border width
            highlightbackground="white",  # White border background
            highlightcolor="white",  # Highlight border color
            highlightthickness=2  # Thickness of the white border
        )
        btn.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Assign specific functions to buttons
        if btn_text == "x²":
            btn.config(command=square)
        elif btn_text == "1/x":
            btn.config(command=reciprocal)
        elif btn_text == "√x":
            btn.config(command=square_root)
        elif btn_text == "x³":
            btn.config(command=cube)
        elif btn_text == "∛x":
            btn.config(command=cube_root)
        elif btn_text == "log10":
            btn.config(command=log_base_10)
        elif btn_text == "π":
            btn.config(command=add_pi)
        elif btn_text == "e":
            btn.config(command=add_e)
        else:
            btn.bind("<Button-1>", click)

#setting icon for title bar
icon= tk.PhotoImage(file='iconblock.png')
root.iconphoto(True, icon)

root.mainloop()
