import csv
import os
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk


class SportsApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Учет показателей спортивного участия — Вариант 22")
        self.root.geometry("900x600")

        self.input_filename = "student_sports.csv"
        self.result_filename = "sports_results.csv"

        self.fieldnames = [
            "ID",
            "CountryName",
            "FemaleSportsmenPct",
            "MaleSportsmenPct",
        ]

        self._create_menu()
        self._create_widgets()

    # интерфейс и меню

    def _create_menu(self):
        """Создание главного меню программы"""
        menubar = tk.Menu(self.root)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(
            label="1. Создать исходный CSV", command=self.create_initial_file
        )
        file_menu.add_command(
            label="2. Показать исходный файл", command=self.print_initial_file
        )
        file_menu.add_separator()
        file_menu.add_command(
            label="3. Добавить запись", command=self.add_record
        )
        file_menu.add_command(
            label="4. Корректировать запись", command=self.edit_record
        )
        file_menu.add_command(
            label="5. Удалить выбранные записи", command=self.delete_records
        )
        file_menu.add_separator()
        file_menu.add_command(
            label="6. Упорядочить записи (по Стране)", command=self.sort_records
        )
        file_menu.add_command(
            label="7.1. Итоги и запросы 1-2",
            command=self.calculate_and_show_summary,
        )
        file_menu.add_command(
            label="7.2. Запрос 3: Порог X% (Девушки)",
            command=self.query_female_by_x,
        )
        file_menu.add_command(
            label="8. Печать результирующего файла",
            command=self.print_result_file,
        )
        file_menu.add_separator()
        file_menu.add_command(label="Выход", command=self.root.quit)

        menubar.add_cascade(label="Режимы работы", menu=file_menu)
        self.root.config(menu=menubar)

    def _create_widgets(self):
        """Панель кнопок быстрых действий"""
        btn_frame = tk.Frame(self.root, bd=2, relief=tk.RAISED)
        btn_frame.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)

        tk.Button(
            btn_frame, text="Создать CSV", command=self.create_initial_file
        ).pack(side=tk.LEFT, padx=2)
        tk.Button(
            btn_frame, text="Исходный файл", command=self.print_initial_file
        ).pack(side=tk.LEFT, padx=2)
        tk.Button(
            btn_frame, text="+ Добавить", command=self.add_record
        ).pack(side=tk.LEFT, padx=2)
        tk.Button(
            btn_frame, text="Удалить", command=self.delete_records
        ).pack(side=tk.LEFT, padx=2)
        tk.Button(
            btn_frame, text="Сортировка", command=self.sort_records
        ).pack(side=tk.LEFT, padx=2)

        # Исправлено: привязывает к новому методу calculate_and_show_summary
        tk.Button(
            btn_frame,
            text="Итоги",
            command=self.calculate_and_show_summary,
            bg="#e8f5e9",
        ).pack(side=tk.LEFT, padx=2)

        tk.Button(
            btn_frame,
            text="Запрос (Фильтр X)",
            command=self.query_female_by_x,
            bg="#e1f5fe",
        ).pack(side=tk.LEFT, padx=2)

        tk.Button(
            btn_frame, text="Результат CSV", command=self.print_result_file
        ).pack(side=tk.LEFT, padx=2)

        self.status_label = tk.Label(
            self.root,
            text="Выберите режим работы из меню",
            font=("Arial", 11, "bold"),
        )
        self.status_label.pack(anchor="w", padx=10, pady=5)

        self.tree = ttk.Treeview(self.root, show="headings")
        self.tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        scrollbar = ttk.Scrollbar(
            self.tree, orient="vertical", command=self.tree.yview
        )
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    # проверки

    def _validate_inputs(self, country, female_str, male_str):
        """Проверка корректности введенных данных"""
        country = country.strip()
        female_str = female_str.strip().replace(",", ".")
        male_str = male_str.strip().replace(",", ".")

        if not country:
            messagebox.showerror(
                "Ошибка ввода", "Поле 'Страна' не может быть пустым!"
            )
            return None

        clean_country = country.replace(" ", "").replace("-", "")
        if not clean_country.isalpha():
            messagebox.showerror(
                "Ошибка ввода", "Поле 'Страна' должно содержать только буквы!"
            )
            return None

        try:
            f_val = float(female_str)
            m_val = float(male_str)
        except ValueError:
            messagebox.showerror(
                "Ошибка ввода", "В полях процентов должны быть только числа!"
            )
            return None

        if f_val > 1:
            f_val = f_val / 100.0
        if m_val > 1:
            m_val = m_val / 100.0

        if not (0 <= f_val <= 1) or not (0 <= m_val <= 1):
            messagebox.showerror(
                "Ошибка ввода",
                "Проценты должны быть в диапазоне от 0 до 100% (или от 0.0 до 1.0)!",
            )
            return None

        return country, f_val, m_val

    # режимы

    def create_initial_file(self):
        default_data = [
            {
                "ID": "1",
                "CountryName": "Италия",
                "FemaleSportsmenPct": "0.37",
                "MaleSportsmenPct": "0.36",
            },
            {
                "ID": "2",
                "CountryName": "Россия",
                "FemaleSportsmenPct": "0.25",
                "MaleSportsmenPct": "0.30",
            },
            {
                "ID": "3",
                "CountryName": "Дания",
                "FemaleSportsmenPct": "0.32",
                "MaleSportsmenPct": "0.24",
            },
            {
                "ID": "4",
                "CountryName": "Украина",
                "FemaleSportsmenPct": "0.18",
                "MaleSportsmenPct": "0.21",
            },
            {
                "ID": "5",
                "CountryName": "Польша",
                "FemaleSportsmenPct": "0.23",
                "MaleSportsmenPct": "0.34",
            },
        ]
        with open(
            self.input_filename, mode="w", newline="", encoding="utf-8"
        ) as file:
            writer = csv.DictWriter(file, fieldnames=self.fieldnames)
            writer.writeheader()
            writer.writerows(default_data)
        messagebox.showinfo("Успех", f"Файл '{self.input_filename}' создан!")
        self.print_initial_file()

    def print_initial_file(self):
        if not os.path.exists(self.input_filename):
            messagebox.showerror("Ошибка", "Исходный файл не найден!")
            return
        self._load_csv_to_grid(
            self.input_filename,
            self.fieldnames,
            "Исходный файл (student_sports.csv)",
        )

    def add_record(self):
        if not os.path.exists(self.input_filename):
            messagebox.showwarning("Внимание", "Создайте исходный файл!")
            return

        dialog = tk.Toplevel(self.root)
        dialog.title("Добавление записи")
        dialog.geometry("320x220")

        tk.Label(dialog, text="Страна (только буквы):").grid(
            row=0, column=0, padx=5, pady=5, sticky="w"
        )
        entry_country = tk.Entry(dialog)
        entry_country.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(dialog, text="% Девушек (число):").grid(
            row=1, column=0, padx=5, pady=5, sticky="w"
        )
        entry_female = tk.Entry(dialog)
        entry_female.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(dialog, text="% Юношей (число):").grid(
            row=2, column=0, padx=5, pady=5, sticky="w"
        )
        entry_male = tk.Entry(dialog)
        entry_male.grid(row=2, column=1, padx=5, pady=5)

        def save():
            validated = self._validate_inputs(
                entry_country.get(), entry_female.get(), entry_male.get()
            )
            if validated is None:
                return

            country, f_val, m_val = validated
            rows = self._read_csv(self.input_filename)
            new_id = str(max([int(r["ID"]) for r in rows], default=0) + 1)

            new_row = {
                "ID": new_id,
                "CountryName": country,
                "FemaleSportsmenPct": f"{f_val:.2f}",
                "MaleSportsmenPct": f"{m_val:.2f}",
            }

            with open(
                self.input_filename, mode="a", newline="", encoding="utf-8"
            ) as f:
                writer = csv.DictWriter(f, fieldnames=self.fieldnames)
                writer.writerow(new_row)

            dialog.destroy()
            self.print_initial_file()

        tk.Button(dialog, text="Сохранить", command=save).grid(
            row=3, column=0, columnspan=2, pady=15
        )

    def edit_record(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning(
                "Ошибка", "Выберите запись для редактирования!"
            )
            return

        item_values = self.tree.item(selected[0])["values"]
        rec_id = str(item_values[0])

        dialog = tk.Toplevel(self.root)
        dialog.title(f"Редактирование ID: {rec_id}")
        dialog.geometry("320x220")

        tk.Label(dialog, text="Страна (только буквы):").grid(
            row=0, column=0, padx=5, pady=5, sticky="w"
        )
        entry_country = tk.Entry(dialog)
        entry_country.insert(0, item_values[1])
        entry_country.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(dialog, text="% Девушек (число):").grid(
            row=1, column=0, padx=5, pady=5, sticky="w"
        )
        entry_female = tk.Entry(dialog)
        entry_female.insert(0, str(item_values[2]).replace("%", ""))
        entry_female.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(dialog, text="% Юношей (число):").grid(
            row=2, column=0, padx=5, pady=5, sticky="w"
        )
        entry_male = tk.Entry(dialog)
        entry_male.insert(0, str(item_values[3]).replace("%", ""))
        entry_male.grid(row=2, column=1, padx=5, pady=5)

        def save_changes():
            validated = self._validate_inputs(
                entry_country.get(), entry_female.get(), entry_male.get()
            )
            if validated is None:
                return

            country, f_val, m_val = validated
            rows = self._read_csv(self.input_filename)

            for r in rows:
                if r["ID"] == rec_id:
                    r["CountryName"] = country
                    r["FemaleSportsmenPct"] = f"{f_val:.2f}"
                    r["MaleSportsmenPct"] = f"{m_val:.2f}"

            self._write_csv(self.input_filename, self.fieldnames, rows)
            dialog.destroy()
            self.print_initial_file()

        tk.Button(dialog, text="Обновить", command=save_changes).grid(
            row=3, column=0, columnspan=2, pady=15
        )

    def delete_records(self):
        selected_items = self.tree.selection()
        if not selected_items:
            messagebox.showwarning("Внимание", "Выделите строки!")
            return
        ids_to_delete = [
            str(self.tree.item(item)["values"][0]) for item in selected_items
        ]
        if messagebox.askyesno(
            "Подтверждение", f"Удалить выбранные записи ({len(ids_to_delete)})?"
        ):
            rows = self._read_csv(self.input_filename)
            filtered_rows = [r for r in rows if r["ID"] not in ids_to_delete]
            self._write_csv(self.input_filename, self.fieldnames, filtered_rows)
            self.print_initial_file()

    def sort_records(self):
        rows = self._read_csv(self.input_filename)
        if not rows:
            return
        rows.sort(key=lambda x: x["CountryName"].lower())
        self._write_csv(self.input_filename, self.fieldnames, rows)
        messagebox.showinfo("Успех", "Записи упорядочены по стране!")
        self.print_initial_file()

    def query_female_by_x(self):
        """Режим 7.2: Фильтрация стран, где % девушек <= X"""
        rows = self._read_csv(self.input_filename)
        if not rows:
            messagebox.showwarning("Ошибка", "Сначала создайте исходный файл!")
            return

        x_val = simpledialog.askfloat(
            "Параметрический запрос (Задание 3)",
            "Введите пороговое значение X в % (например, 25):",
            minvalue=0.0,
            maxvalue=100.0,
        )

        if x_val is None:
            return

        threshold = x_val / 100.0 if x_val > 1 else x_val

        filtered_rows = []
        for r in rows:
            f_pct = float(r["FemaleSportsmenPct"])
            if f_pct <= threshold:
                filtered_rows.append(
                    {
                        "ID": r["ID"],
                        "CountryName": r["CountryName"],
                        "FemaleSportsmenPct": f"{f_pct:.0%}",
                    }
                )

        headers = ["ID", "CountryName", "FemaleSportsmenPct"]
        self.status_label.config(
            text=f"Результаты запроса: Страны с % девушек <= {x_val:.1f}% (Найдено: {len(filtered_rows)})"
        )
        self.tree.delete(*self.tree.get_children())
        self.tree["columns"] = headers

        for h in headers:
            self.tree.heading(h, text=h)
            self.tree.column(h, width=150, anchor="center")

        for r in filtered_rows:
            self.tree.insert(
                "", tk.END, values=[r["ID"], r["CountryName"], r["FemaleSportsmenPct"]]
            )

    def calculate_and_show_summary(self):
        """Режим 7.1: Расчет показателей + вычисление Итогов и Запросов 1 и 2"""
        rows = self._read_csv(self.input_filename)
        if not rows:
            messagebox.showwarning(
                "Ошибка", "Исходный файл пуст или не существует!"
            )
            return

        result_rows = []
        total_female = 0.0
        total_male = 0.0

        for r in rows:
            f_pct = float(r["FemaleSportsmenPct"])
            m_pct = float(r["MaleSportsmenPct"])
            avg_country = round((f_pct + m_pct) / 2, 4)

            total_female += f_pct
            total_male += m_pct

            result_rows.append(
                {
                    "ID": r["ID"],
                    "CountryName": r["CountryName"],
                    "FemaleSportsmenPct": f"{f_pct:.2%}",
                    "MaleSportsmenPct": f"{m_pct:.2%}",
                    "AvgSportsmenPct": f"{avg_country:.2%}",
                }
            )

        res_fieldnames = [
            "ID",
            "CountryName",
            "FemaleSportsmenPct",
            "MaleSportsmenPct",
            "AvgSportsmenPct",
        ]
        self._write_csv(self.result_filename, res_fieldnames, result_rows)

        count = len(rows)
        avg_f_all = total_female / count if count > 0 else 0
        avg_m_all = total_male / count if count > 0 else 0

        max_f_row = max(rows, key=lambda x: float(x["FemaleSportsmenPct"]))
        max_m_row = max(rows, key=lambda x: float(x["MaleSportsmenPct"]))

        summary_text = (
            f"📊 ИТОГИ И РЕЗУЛЬТАТЫ ЗАПРОСОВ\n"
            f"-----------------------------------------\n"
            f"• Всего стран в базе: {count}\n\n"
            f"• Результаты Запроса 1:\n"
            f"  Макс. % девушек: {max_f_row['CountryName']} ({float(max_f_row['FemaleSportsmenPct']):.1%})\n\n"
            f"• Результаты Запроса 2:\n"
            f"  Макс. % юношей: {max_m_row['CountryName']} ({float(max_m_row['MaleSportsmenPct']):.1%})\n\n"
            f"• Средние показатели по всем странам:\n"
            f"  - Девушки-спортсменки: {avg_f_all:.2%}\n"
            f"  - Юноши-спортсмены: {avg_m_all:.2%}\n"
            f"-----------------------------------------\n"
            f"Данные успешно сохранены в {self.result_filename}"
        )

        messagebox.showinfo("Сводные итоги", summary_text)

    def print_result_file(self):
        """Режим 8: Печать результирующего файла"""
        if not os.path.exists(self.result_filename):
            messagebox.showerror(
                "Ошибка", "Сначала выполните расчеты (Режим 7.1)."
            )
            return
        res_fieldnames = [
            "ID",
            "CountryName",
            "FemaleSportsmenPct",
            "MaleSportsmenPct",
            "AvgSportsmenPct",
        ]
        self._load_csv_to_grid(
            self.result_filename,
            res_fieldnames,
            "Результирующий файл (sports_results.csv)",
        )

    # вспомогательные функции

    def _read_csv(self, filename):
        if not os.path.exists(filename):
            return []
        with open(filename, mode="r", encoding="utf-8") as f:
            return list(csv.DictReader(f))

    def _write_csv(self, filename, fieldnames, data):
        with open(filename, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(data)

    def _load_csv_to_grid(self, filename, headers, status_text):
        self.status_label.config(text=status_text)
        self.tree.delete(*self.tree.get_children())
        self.tree["columns"] = headers
        for h in headers:
            self.tree.heading(h, text=h)
            self.tree.column(h, width=150, anchor="center")
        rows = self._read_csv(filename)
        for r in rows:
            values = [r.get(h, "") for h in headers]
            self.tree.insert("", tk.END, values=values)


if __name__ == "__main__":
    root = tk.Tk()
    app = SportsApp(root)
    root.mainloop()