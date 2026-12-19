import re
import tkinter as tk
from tkinter import ttk, messagebox

OPERATORS = "+-*/^"
MAX_LENGTH = 20          


class Calculator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Калькулятор")
        self.geometry("290x385")
        self.resizable(False, False)
        self.expression = ""          
        self.just_calculated = False  
        self.setup_styles()
        self.create_widgets()

    def setup_styles(self):
        self.style = style = ttk.Style(self)
        style.theme_use("clam")
        bg, fg = "#F4EFFA", "#342D40"
        accent, hover, number = "#8B6CCB", "#D8CBEA", "#E8DFF4"
        self.configure(bg=bg)

        style.configure(".", font=("Consolas", 10), background=bg, foreground=fg)
        style.configure("Display.TEntry", font=("Consolas", 38, "bold"),
                        fieldbackground="#FFFCFF", foreground=fg, padding=8)
        style.configure("Number.TButton", font=("Consolas", 16, "bold"),
                        background=number, foreground=fg, padding=4, relief="flat")
        style.map("Number.TButton", background=[("active", hover)])
        style.configure("Action.TButton", font=("Consolas", 15, "bold"),
                        background=accent, foreground="#FFFFFF", padding=4, relief="flat")
        style.map("Action.TButton", background=[("active", "#7252B3")])

    def create_widgets(self):
        self.display_var = tk.StringVar()
        display = ttk.Entry(self, textvariable=self.display_var, justify="right",
                            state="readonly", style="Display.TEntry")
        display.place(x=15, y=10, width=260, height=65)

        buttons = [
            ("CE", self.clear_entry, "Action.TButton"),
            ("AC", self.clear_all, "Action.TButton"),
            ("%", self.percent, "Action.TButton"),
            ("/", lambda: self.add_operator("/"), "Action.TButton"),
            ("7", lambda: self.add_digit("7"), "Number.TButton"),
            ("8", lambda: self.add_digit("8"), "Number.TButton"),
            ("9", lambda: self.add_digit("9"), "Number.TButton"),
            ("*", lambda: self.add_operator("*"), "Action.TButton"),
            ("4", lambda: self.add_digit("4"), "Number.TButton"),
            ("5", lambda: self.add_digit("5"), "Number.TButton"),
            ("6", lambda: self.add_digit("6"), "Number.TButton"),
            ("-", lambda: self.add_operator("-"), "Action.TButton"),
            ("1", lambda: self.add_digit("1"), "Number.TButton"),
            ("2", lambda: self.add_digit("2"), "Number.TButton"),
            ("3", lambda: self.add_digit("3"), "Number.TButton"),
            ("+", lambda: self.add_operator("+"), "Action.TButton"),
            ("+/-", self.change_sign, "Action.TButton"),
            ("0", lambda: self.add_digit("0"), "Number.TButton"),
            (",", self.add_comma, "Action.TButton"),
            ("=", self.calculate, "Action.TButton"),
        ]
        for index, (label, command, style) in enumerate(buttons):
            row, col = divmod(index, 4)
            button = ttk.Button(self, text=label, command=command, style=style)
            button.place(x=15 + col * 70, y=80 + row * 50, width=60, height=45)

        ttk.Button(self, text="^", style="Action.TButton",
                   command=lambda: self.add_operator("^")).place(x=15, y=330, width=130, height=45)
        ttk.Button(self, text="x²", style="Action.TButton",
                   command=self.square).place(x=145, y=330, width=130, height=45)

    def show(self, value):
        self.expression = value
        self.display_var.set(value)
        self.update_font()

    def update_font(self):
        length = len(self.expression)
        if length <= 9:
            size = 34
        elif length <= 13:
            size = 24
        elif length <= 17:
            size = 18
        else:
            size = 14
        self.style.configure("Display.TEntry", font=("Consolas", size, "bold"))

    def last_number_start(self):
        match = re.search(r"\d+(?:,\d*)?$", self.expression)
        return match.start() if match else None

    def has_unary_minus(self, start):
        e = self.expression
        return start > 0 and e[start - 1] == "-" and (start == 1 or e[start - 2] in OPERATORS)

    @staticmethod
    def evaluate(expression):
        text = expression.rstrip(OPERATORS).replace(",", ".")
        if not re.fullmatch(r"[\d.+\-*/^]+", text) or "**" in text or "//" in text:
            raise ValueError("Неверное выражение")
        text = re.sub(r"\d+(?:\.\d*)?", lambda m: m.group() if "." in m.group() else m.group() + ".0", text)
        text = text.replace("^", "**")      
        return eval(text)   

    @staticmethod
    def format_number(value):
        if abs(value) >= 1e15:
            raise OverflowError
        if value == 0:
            value = 0                     
        text = f"{value:.10f}".rstrip("0").rstrip(".")
        return text.replace(".", ",")

    def add_digit(self, digit):
        if self.just_calculated:           
            self.just_calculated = False
            self.show(digit)
            return
        start = self.last_number_start()
        if start is not None and self.expression[start:] == "0":
            self.show(self.expression[:start] + digit)   
        elif len(self.expression) < MAX_LENGTH:
            self.show(self.expression + digit)

    def add_operator(self, op):
        self.just_calculated = False
        expr = self.expression
        if not expr:
            if op == "-":                  
                self.show("-")
            return
        if expr[-1] in OPERATORS:
            if op == "-" and expr[-1] in "*/^":      
                self.show(expr + op)
            elif expr.rstrip(OPERATORS):             
                self.show(expr.rstrip(OPERATORS) + op)
        elif len(expr) < MAX_LENGTH:
            self.show(expr.rstrip(",") + op)

    def add_comma(self):
        if self.just_calculated:
            self.just_calculated = False
            self.show("0,")
            return
        if len(self.expression) >= MAX_LENGTH:
            return
        if not self.expression or self.expression[-1] in OPERATORS:
            self.show(self.expression + "0,")
            return
        current = re.split(r"[+*/^-]", self.expression)[-1]
        if "," not in current:             
            self.show(self.expression + ",")

    def square(self):
        if not self.expression or self.expression[-1] in OPERATORS:
            return
        if len(self.expression) + 2 > MAX_LENGTH:
            return
        self.add_operator("^")
        self.add_digit("2")

    def clear_entry(self):
        self.just_calculated = False
        start = self.last_number_start()
        if start is None:
            self.show(self.expression[:-1])
            return
        if self.has_unary_minus(start):
            start -= 1
        self.show(self.expression[:start])

    def clear_all(self):
        self.just_calculated = False
        self.show("")

    def change_sign(self):
        self.just_calculated = False
        start = self.last_number_start()
        if start is None:
            return
        e = self.expression
        if self.has_unary_minus(start):
            self.show(e[:start - 1] + e[start:])     
        else:
            self.show(e[:start] + "-" + e[start:])   

    def percent(self):
        self.just_calculated = False
        start = self.last_number_start()
        if start is None:
            messagebox.showerror("Ошибка", "Невозможно вычислить процент")
            return
        if self.has_unary_minus(start):
            start -= 1
        left, number = self.expression[:start], self.expression[start:]
        try:
            value = float(number.replace(",", "."))
            if left and left[-1] in "+-":
                # 200 + 10%  ->  10% считается от 200, то есть 200 + 20
                value = self.evaluate(left[:-1] or "0") * value / 100
            else:
                value = value / 100
            self.show(left + self.format_number(value))
        except (ValueError, ZeroDivisionError, OverflowError):
            messagebox.showerror("Ошибка", "Невозможно вычислить процент")

    def calculate(self):
        if not self.expression:
            return
        try:
            result = self.format_number(self.evaluate(self.expression))
            self.show(result)
            self.just_calculated = True
        except ZeroDivisionError:
            messagebox.showerror("Ошибка", "Деление на ноль!")
            self.clear_all()
        except OverflowError:
            messagebox.showerror("Ошибка", "Слишком большое число")
            self.clear_all()
        except (ValueError, SyntaxError):
            messagebox.showerror("Ошибка", "Неверное выражение")
            self.clear_all()


if __name__ == "__main__":
    Calculator().mainloop()
