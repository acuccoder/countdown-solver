import math
import io
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import matplotlib.pyplot as plt

plt.rcParams.update({
    "text.usetex": False,
    "mathtext.fontset": "cm",
    "font.family": "serif"
})

MAX_VALUE = 10**6
MAX_DEPTH = 6
MAX_FACTORIAL = 8
MAX_EXPONENT = 6
MAX_ROOT = 6


def safe_factorial(n):
    if 0 <= n <= MAX_FACTORIAL:
        return math.factorial(n)
    return None


def safe_power(a, b):
    if 0 <= b <= MAX_EXPONENT:
        try:
            result = a ** b
            if abs(result) <= MAX_VALUE:
                return result
        except:
            pass
    return None


def safe_root(a, k):
    if k < 2 or k > MAX_ROOT:
        return None
    if a < 0:
        return None
    r = round(a ** (1 / k))
    if r ** k == a:
        return r
    return None


def canonical(values):
    return tuple(sorted(values))


def solve(numbers, target, allow_factorial=True, allow_exponents=True, allow_roots=True, excluded=None):

    if excluded is None:
        excluded = set()

    initial_state = tuple((n, str(n)) for n in numbers)
    visited = set()

    def dfs(state, depth):
        values = [v for v, _ in state]

        if target in values:
            for v, expr in state:
                if v == target:
                    return expr

        if depth >= MAX_DEPTH:
            return None

        key = (canonical(values), depth)
        if key in visited:
            return None
        visited.add(key)

        n = len(state)

        # ---------- Unary ----------
        for i in range(n):
            val, expr = state[i]

            f = safe_factorial(val)
            if (
                allow_factorial
                and f is not None
                and f != val
                and abs(f) <= MAX_VALUE
                and f"{val}!" not in excluded
            ):
                new_state = list(state)
                new_state[i] = (f, f"{expr}!")
                result = dfs(tuple(new_state), depth + 1)
                if result:
                    return result

            if allow_roots:
                for k in range(2, MAX_ROOT + 1):
                    r = safe_root(val, k)
                    if r is not None and r != val:
                        excl_key = f"sqrt({val})" if k == 2 else f"sqrt[{k}]({val})"
                        if excl_key in excluded:
                            continue
                        new_state = list(state)
                        new_state[i] = (r, f"\\sqrt[{k}]{{{expr}}}")
                        result = dfs(tuple(new_state), depth + 1)
                        if result:
                            return result

        # ---------- Binary ----------
        for i in range(n):
            for j in range(i + 1, n):

                a, expr_a = state[i]
                b, expr_b = state[j]

                rest = [state[k] for k in range(n) if k != i and k != j]

                candidates = []

                if "+" not in excluded:
                    candidates.append((a + b, f"({expr_a} + {expr_b})"))

                if "-" not in excluded:
                    candidates.append((a - b, f"({expr_a} - {expr_b})"))
                    candidates.append((b - a, f"({expr_b} - {expr_a})"))

                if "*" not in excluded:
                    candidates.append((a * b, f"{expr_a} \\cdot {expr_b}"))

                if "/" not in excluded:
                    if b != 0 and a % b == 0:
                        candidates.append((a // b, f"\\frac{{{expr_a}}}{{{expr_b}}}"))

                    if a != 0 and b % a == 0:
                        candidates.append((b // a, f"\\frac{{{expr_b}}}{{{expr_a}}}"))

                if allow_exponents:
                    p = safe_power(a, b)
                    if p is not None and f"{a}^{b}" not in excluded:
                        candidates.append((p, f"{expr_a}^{{{expr_b}}}"))

                    p = safe_power(b, a)
                    if p is not None and f"{b}^{a}" not in excluded:
                        candidates.append((p, f"{expr_b}^{{{expr_a}}}"))

                for val_new, expr_new in candidates:

                    if abs(val_new) > MAX_VALUE:
                        continue

                    new_state = rest + [(val_new, expr_new)]

                    result = dfs(tuple(new_state), depth + 1)

                    if result:
                        return result

        return None

    return dfs(initial_state, 0)


def render_latex(latex_str):

    fig = plt.figure()
    fig.patch.set_alpha(0)

    text = fig.text(
        0.5,
        0.5,
        f"${latex_str}$",
        fontsize=22,
        ha="center",
        va="center"
    )

    fig.canvas.draw()

    bbox = text.get_window_extent()
    width, height = bbox.size

    fig.set_size_inches(width / fig.dpi, height / fig.dpi)

    buffer = io.BytesIO()

    plt.axis("off")

    plt.savefig(
        buffer,
        format="png",
        transparent=True,
        bbox_inches="tight",
        pad_inches=0
    )

    plt.close(fig)

    buffer.seek(0)

    image = Image.open(buffer)

    return ImageTk.PhotoImage(image)


def run_solver():

    try:
        numbers = list(map(int, numbers_entry.get().split(",")))
        target = int(target_entry.get())

    except ValueError:
        messagebox.showerror("Input Error", "Enter valid integers.")
        return

    for widget in result_frame.winfo_children():
        widget.destroy()

    allow_fact = factorial_var.get()
    allow_exp = exponent_var.get()
    allow_roots = roots_var.get()

    excluded_text = exclude_entry.get().strip()

    excluded = set()

    if excluded_text:
        excluded = {x.strip() for x in excluded_text.split(",")}

    result = solve(numbers, target, allow_fact, allow_exp, allow_roots, excluded)

    if result:

        img = render_latex(result)

        label = ttk.Label(result_frame, image=img)
        label.image = img
        label.pack()

    else:
        ttk.Label(result_frame, text="No solution found within limits.").pack()


root = tk.Tk()
root.title("Extended Countdown Solver")

frame = ttk.Frame(root, padding=10)
frame.pack(fill="both", expand=True)

ttk.Label(frame, text="Numbers (comma separated):").pack(anchor="w")
numbers_entry = ttk.Entry(frame)
numbers_entry.pack(fill="x")

ttk.Label(frame, text="Target:").pack(anchor="w")
target_entry = ttk.Entry(frame)
target_entry.pack(fill="x")

factorial_var = tk.BooleanVar(value=True)
exponent_var = tk.BooleanVar(value=True)
roots_var = tk.BooleanVar(value=True)

checks_frame = ttk.Frame(frame)
checks_frame.pack(anchor="w")

ttk.Checkbutton(checks_frame, text="Allow factorial", variable=factorial_var).grid(row=0, column=0, sticky="w")
ttk.Checkbutton(checks_frame, text="Allow exponents", variable=exponent_var).grid(row=0, column=1, sticky="w", padx=(10, 0))
ttk.Checkbutton(checks_frame, text="Allow roots",     variable=roots_var).grid(row=0, column=2, sticky="w", padx=(10, 0))

ttk.Label(
    frame,
    text="Exclude operations (comma separated, e.g. 6!,2^3,sqrt(4),sqrt[3](8),+,-,*,/)"
).pack(anchor="w")

exclude_entry = ttk.Entry(frame)
exclude_entry.pack(fill="x")

ttk.Button(frame, text="Solve", command=run_solver).pack(pady=6)

result_frame = ttk.Frame(frame)
result_frame.pack(fill="both", expand=True)

root.mainloop()
