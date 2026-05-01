import tkinter as tk
from tkinter import ttk, messagebox
import json
from datetime import datetime

class ExpenseTracker:
    def __init__(self, root):
        self.root=root
        self.root.title("Expense Tracker")
        self.expenses = []
        self.load_data()

        # Интерфейс
        tk.Label(root, text="Сумма:").grid(row=0, column=0, padx=5, pady=5)
        self.amount_entry =tk.Entry(root)
        self.amount_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(root, text="Категория:").grid(row=1, column=0, padx=5, pady=5)
        self.category_var =tk.StringVar()
        self.category_combo =ttk.Combobox(root, textvariable=self.category_var,
                                           values=["Еда", "Транспорт", "Развлечения", "Жильё", "Прочее"])
        self.category_combo.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(root, text="Дата (ГГГГ-ММ-ДД):").grid(row=2, column=0, padx=5, pady=5)
        self.date_entry =tk.Entry(root)
        self.date_entry.grid(row=2, column=1, padx=5, pady=5)

        tk.Button(root, text="Добавить расход", command=self.add_expense).grid(row=3, column=0, columnspan=2, pady=10)

        # Таблица
        self.tree =ttk.Treeview(root, columns=("Сумма", "Категория", "Дата"), show="headings")
        self.tree.heading("Сумма", text="Сумма")
        self.tree.heading("Категория", text="Категория")
        self.tree.heading("Дата", text="Дата")
        self.tree.grid(row=4, column=0, columnspan=2, padx=5, pady=5)

        # Фильтрация и подсчёт
        tk.Label(root, text="Фильтр по категории:").grid(row=5, column=0, padx=5, pady=5)
        self.filter_var =tk.StringVar()
        self.filter_combo =ttk.Combobox(root, textvariable=self.filter_var,
                              values=["Все", "Еда", "Транспорт", "Развлечения", "Жильё", "Прочее"])
        self.filter_combo.set("Все")
        self.filter_combo.grid(row=5, column=1, padx=5, pady=5)

        tk.Label(root, text="Период с (ГГГГ-ММ-ДД):").grid(row=6, column=0, padx=5, pady=5)
        self.start_date_entry =tk.Entry(root)
        self.start_date_entry.grid(row=6, column=1, padx=5, pady=5)

        tk.Label(root, text="по (ГГГГ-ММ-ДД):").grid(row=7, column=0, padx=5, pady=5)
        self.end_date_entry =tk.Entry(root)
        self.end_date_entry.grid(row=7, column=1, padx=5, pady=5)

        tk.Button(root, text="Применить фильтр", command=self.apply_filter).grid(row=8, column=0, pady=10)
        tk.Button(root, text="Подсчитать сумму", command=self.calculate_sum).grid(row=8, column=1, pady=10)

        self.sum_label =tk.Label(root, text="Общая сумма: 0")
        self.sum_label.grid(row=9, column=0, columnspan=2, pady=5)

        self.refresh_table()

    def validate_input(self):
        try:
            amount =float(self.amount_entry.get())
            if amount <=0:
                messagebox.showerror("Ошибка", "Сумма должна быть положительным числом")
                return False
        except ValueError:
            messagebox.showerror("Ошибка", "Некорректный формат суммы")
            return False

        try:
            date=datetime.strptime(self.date_entry.get(), "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Ошибка", "Некорректный формат даты (используйте ГГГГ-ММ-ДД)")
            return False

        if not self.category_var.get():
            messagebox.showerror("Ошибка", "Выберите категорию")
            return False

        return True

    def add_expense(self):
        if not self.validate_input():
            return

        expense = {
            "amount": float(self.amount_entry.get()),
            "category": self.category_var.get(),
            "date": self.date_entry.get()
        }
        self.expenses.append(expense)
        self.save_data()
        self.refresh_table()
        self.clear_entries()

    def clear_entries(self):
        self.amount_entry.delete(0, tk.END)
        self.date_entry.delete(0, tk.END)
        self.category_var.set("")

    def refresh_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for expense in self.expenses:
            self.tree.insert("", "end", values=(expense["amount"], expense["category"], expense["date"]))

    def apply_filter(self):
        filtered=self.expenses
        category=self.filter_var.get()
        if category != "Все":
            filtered =[e for e in filtered if e["category"] == category]

        start_date=self.start_date_entry.get()
        end_date=self.end_date_entry.get()

        if start_date:
            try:
                start =datetime.strptime(start_date, "%Y-%m-%d")
                filtered =[e for e in filtered if datetime.strptime(e["date"], "%Y-%m-%d") >= start]
            except ValueError:
                messagebox.showerror("Ошибка", "Некорректный формат начальной даты")
                return

        if end_date:
            try:
                end=datetime.strptime(end_date, "%Y-%m-%d")
                filtered= [e for e in filtered if datetime.strptime(e["date"], "%Y-%m-%d") <= end]
            except ValueError:
                messagebox.showerror("Ошибка", "Некорректный формат конечной даты")
                return

        for item in self.tree.get_children():
            self.tree.delete(item)
        for expense in filtered:
            self.tree.insert("", "end", values=(expense["amount"], expense["category"], expense["date"]))

    def calculate_sum(self):
        total = sum(e["amount"] for e in self.expenses)
        self.sum_label.config(text=f"Общая сумма: {total}")

    def save_data(self):
        with open("expenses.json", "w", encoding="utf-8") as f:
            json.dump(self.expenses, f, ensure_ascii=False, indent=4)

    def load_data(self):
        try:
            with open("expenses.json", "r", encoding="utf-8") as f:
                self.expenses = json.load(f)
        except FileNotFoundError:
            self.expenses = []

if __name__ == "__main__":
    root=tk.Tk()
    app=ExpenseTracker(root)
    root.mainloop()
