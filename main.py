import tkinter as tk
from tkinter import ttk, messagebox
import random
import string
import json
import os

class PasswordGeneratorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Random Password Generator")
        self.root.geometry("600x500")
        
        # История паролей
        self.history = []
        self.load_history()
        
        self.setup_ui()
    
    def setup_ui(self):
        # Основная рамка
        main_frame = ttk.Frame(self.root, padding=20)
        main_frame.pack(fill="both", expand=True)
        
        # Заголовок
        ttk.Label(main_frame, text="Генератор случайных паролей",
                   font=("Helvetica", 16, "bold")).pack(pady=(0, 20))
        
        # Рамка настроек
        settings_frame = ttk.LabelFrame(main_frame, text="Настройки пароля", padding=10)
        settings_frame.pack(fill="x", pady=10)
        
        # Ползунок длины пароля
        ttk.Label(settings_frame, text="Длина пароля:").grid(row=0, column=0, sticky="w", pady=5)
        self.length_var = tk.IntVar(value=12)
        length_slider = ttk.Scale(settings_frame, from_=4, to=64,
                                   variable=self.length_var, orient="horizontal")
        length_slider.grid(row=0, column=1, sticky="ew", padx=(10, 0), pady=5)
        self.length_label = ttk.Label(settings_frame, text="12")
        self.length_label.grid(row=0, column=2, padx=(10, 0))
        length_slider.config(command=self.update_length_label)
        
        # Чекбоксы типов символов
        self.use_letters = tk.BooleanVar(value=True)
        self.use_digits = tk.BooleanVar(value=True)
        self.use_special = tk.BooleanVar(value=False)
        
        ttk.Checkbutton(settings_frame, text="Буквы (a-z, A-Z)",
                        variable=self.use_letters).grid(row=1, column=0,
                        sticky="w", padx=10, pady=5)
        ttk.Checkbutton(settings_frame, text="Цифры (0-9)",
                        variable=self.use_digits).grid(row=2, column=0,
                        sticky="w", padx=10, pady=5)
        ttk.Checkbutton(settings_frame, text="Спецсимволы (!@#$%)",
                        variable=self.use_special).grid(row=3, column=0,
                        sticky="w", padx=10, pady=5)
        
        # Кнопка генерации
        generate_btn = ttk.Button(main_frame, text="Сгенерировать пароль",
                               command=self.generate_password)
        generate_btn.pack(pady=10)
        
        # Поле отображения пароля
        self.password_var = tk.StringVar()
        password_entry = ttk.Entry(main_frame, textvariable=self.password_var,
                           font=("Courier", 12), state="readonly")
        password_entry.pack(fill="x", pady=5)
        
        # Рамка истории
        history_frame = ttk.LabelFrame(main_frame, text="История паролей", padding=10)
        history_frame.pack(fill="both", expand=True, pady=10)
        
        # Таблица истории
        columns = ("№", "Пароль", "Длина", "Типы символов")
        self.history_tree = ttk.Treeview(history_frame, columns=columns, show="headings", height=8)
        
        for col in columns:
            self.history_tree.heading(col, text=col)
            self.history_tree.column(col, width=100)
        
        scrollbar = ttk.Scrollbar(history_frame, orient="vertical",
                             command=self.history_tree.yview)
        self.history_tree.configure(yscrollcommand=scrollbar.set)
        
        self.history_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Обновление истории
        self.update_history_table()
    
    def update_length_label(self, value):
        self.length_label.config(text=str(int(float(value))))
    
    def generate_password(self):
        length = self.length_var.get()
        use_letters = self.use_letters.get()
        use_digits = self.use_digits.get()
        use_special = self.use_special.get()
        
        # Проверка корректности ввода
        if length < 4:
            messagebox.showerror("Ошибка", "Минимальная длина пароля — 4 символа")
            return
        if length > 64:
            messagebox.showerror("Ошибка", "Максимальная длина пароля — 64 символа")
            return
        if not (use_letters or use_digits or use_special):
            messagebox.showerror("Ошибка", "Выберите хотя бы один тип символов")
            return
        
        # Формирование набора символов
        chars = ""
        if use_letters:
            chars += string.ascii_letters
        if use_digits:
            chars += string.digits
        if use_special:
            chars += string.punctuation
        
        # Генерация пароля
        password = ''.join(random.choice(chars) for _ in range(length))
        self.password_var.set(password)
        
        # Добавление в историю
        char_types = []
        if use_letters: char_types.append("Буквы")
        if use_digits: char_types.append("Цифры")
        if use_special: char_types.append("Спецсимволы")
        
        self.history.append({
            "password": password,
            "length": length,
            "char_types": ", ".join(char_types)
        })
        self.save_history()
        self.update_history_table()
    
    def update_history_table(self):
        # Очистка таблицы
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)
        
        # Заполнение таблицы
        for i, entry in enumerate(self.history, 1):
            self.history_tree.insert("", "end", values=(
                i, entry["password"], entry["length"], entry["char_types"]
            ))
    
    def save_history(self):
        with open("password_history.json", "w", encoding="utf-8") as f:
            json.dump(self.history, f, ensure_ascii=False, indent=2)
    
    def load_history(self):
        try:
            if os.path.exists("password_history.json"):
                with open("password_history.json", "r", encoding="utf-8") as f:
                    self.history = json.load(f)
        except Exception as e:
            messagebox.showwarning("Предупреждение", f"Не удалось загрузить историю: {e}")
            self.history = []

if __name__ == "__main__":
    root = tk.Tk()
    app = PasswordGeneratorApp(root)
    root.mainloop()
