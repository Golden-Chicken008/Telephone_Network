import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from client.api_client import APIClient


class TelecomApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Телекоммуникационная ИС")
        self.root.geometry("1000x650")
        self.api = APIClient()
        self.current_user = None
        self._build_login()

    # ==================== LOGIN ====================
    def _build_login(self):
        self.clear_frame()
        self.root.geometry("400x300")
        tk.Label(self.root, text="Авторизация", font=("Arial", 18, "bold")).pack(pady=30)
        tk.Label(self.root, text="Логин:").pack()
        self.user_entry = tk.Entry(self.root, width=30)
        self.user_entry.insert(0, "admin")
        self.user_entry.pack(pady=5)
        tk.Label(self.root, text="Пароль:").pack()
        self.pass_entry = tk.Entry(self.root, show="*", width=30)
        self.pass_entry.insert(0, "admin123")
        self.pass_entry.pack(pady=5)
        tk.Button(self.root, text="Войти", command=self._login, width=15).pack(pady=20)

    def _login(self):
        if self.api.login(self.user_entry.get(), self.pass_entry.get()):
            self.current_user = self.user_entry.get()
            self.root.geometry("1000x650")
            self._build_main()
        else:
            messagebox.showerror("Ошибка", "Неверный логин или пароль")

    # ==================== MAIN WINDOW ====================
    def _build_main(self):
        self.clear_frame()

        # Верхняя панель
        top = tk.Frame(self.root)
        top.pack(fill=tk.X, padx=10, pady=5)
        tk.Label(top, text=f"Пользователь: {self.current_user}", font=("Arial", 11)).pack(side=tk.LEFT)
        tk.Button(top, text="Выход", command=self._logout, bg="#ff6666").pack(side=tk.RIGHT)

        # Notebook (вкладки)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Создаём вкладки
        self._build_addresses_tab()
        self._build_tariffs_tab()
        self._build_tariff_rules_tab()
        self._build_clients_tab()
        self._build_phones_tab()
        self._build_calls_tab()
        self._build_transactions_tab()

    def _logout(self):
        self.api.logout()
        self.current_user = None
        self.root.geometry("400x300")
        self._build_login()

    # ==================== ADDRESSES TAB ====================
    def _build_addresses_tab(self):
        tab = tk.Frame(self.notebook)
        self.notebook.add(tab, text="Адреса")

        # Поиск
        search_frame = tk.Frame(tab)
        search_frame.pack(fill=tk.X, padx=5, pady=5)
        tk.Label(search_frame, text="Страна:").pack(side=tk.LEFT)
        self.addr_country_var = tk.StringVar()
        self.addr_country_var.trace_add("write", lambda *_: self._load_addresses())
        tk.Entry(search_frame, textvariable=self.addr_country_var, width=20).pack(side=tk.LEFT, padx=5)
        tk.Label(search_frame, text="Город:").pack(side=tk.LEFT)
        self.addr_city_var = tk.StringVar()
        self.addr_city_var.trace_add("write", lambda *_: self._load_addresses())
        tk.Entry(search_frame, textvariable=self.addr_city_var, width=20).pack(side=tk.LEFT, padx=5)

        # Список
        self.addr_listbox = tk.Listbox(tab, font=("Courier", 10))
        self.addr_listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Кнопки
        btns = tk.Frame(tab)
        btns.pack(pady=5)
        tk.Button(btns, text="Добавить", command=self._add_address, width=12).pack(side=tk.LEFT, padx=3)
        tk.Button(btns, text="Изменить", command=self._edit_address, width=12).pack(side=tk.LEFT, padx=3)
        tk.Button(btns, text="Удалить", command=self._delete_address, width=12).pack(side=tk.LEFT, padx=3)
        tk.Button(btns, text="Обновить", command=self._load_addresses, width=12).pack(side=tk.LEFT, padx=3)

        self._load_addresses()

    def _load_addresses(self):
        self.addr_listbox.delete(0, tk.END)
        data = self.api.get_addresses(self.addr_country_var.get(), self.addr_city_var.get())
        for a in data:
            self.addr_listbox.insert(tk.END, f"{a['address_id']} | {a['country']} | {a['city']} | {a['street']} | {a['zip_code']}")

    def _add_address(self):
        data = {
            "country": simpledialog.askstring("Страна", "Введите страну:"),
            "city": simpledialog.askstring("Город", "Введите город:"),
            "street": simpledialog.askstring("Улица", "Введите улицу:"),
            "zip_code": simpledialog.askstring("Индекс", "Введите индекс:")
        }
        if all(data.values()) and self.api.add_address(data):
            self._load_addresses()
            messagebox.showinfo("Успех", "Адрес добавлен")
        else:
            messagebox.showerror("Ошибка", "Проверьте данные")

    def _edit_address(self):
        sel = self.addr_listbox.curselection()
        if not sel: return messagebox.showwarning("Внимание", "Выберите адрес")
        aid = int(self.addr_listbox.get(sel[0]).split(" | ")[0])
        data = {
            "country": simpledialog.askstring("Страна", "Новая страна:"),
            "city": simpledialog.askstring("Город", "Новый город:"),
            "street": simpledialog.askstring("Улица", "Новая улица:"),
            "zip_code": simpledialog.askstring("Индекс", "Новый индекс:")
        }
        if self.api.update_address(aid, data):
            self._load_addresses()

    def _delete_address(self):
        sel = self.addr_listbox.curselection()
        if not sel: return
        aid = int(self.addr_listbox.get(sel[0]).split(" | ")[0])
        if messagebox.askyesno("Подтверждение", f"Удалить адрес #{aid}?"):
            if self.api.delete_address(aid):
                self._load_addresses()

    # ==================== TARIFFS TAB ====================
    def _build_tariffs_tab(self):
        tab = tk.Frame(self.notebook)
        self.notebook.add(tab, text="Тарифы")

        search_frame = tk.Frame(tab)
        search_frame.pack(fill=tk.X, padx=5, pady=5)
        tk.Label(search_frame, text="Название:").pack(side=tk.LEFT)
        self.tariff_name_var = tk.StringVar()
        self.tariff_name_var.trace_add("write", lambda *_: self._load_tariffs())
        tk.Entry(search_frame, textvariable=self.tariff_name_var, width=25).pack(side=tk.LEFT, padx=5)

        self.tariff_listbox = tk.Listbox(tab, font=("Courier", 10))
        self.tariff_listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        btns = tk.Frame(tab)
        btns.pack(pady=5)
        tk.Button(btns, text="Добавить", command=self._add_tariff, width=12).pack(side=tk.LEFT, padx=3)
        tk.Button(btns, text="Изменить", command=self._edit_tariff, width=12).pack(side=tk.LEFT, padx=3)
        tk.Button(btns, text="Удалить", command=self._delete_tariff, width=12).pack(side=tk.LEFT, padx=3)
        tk.Button(btns, text="Обновить", command=self._load_tariffs, width=12).pack(side=tk.LEFT, padx=3)

        self._load_tariffs()

    def _load_tariffs(self):
        self.tariff_listbox.delete(0, tk.END)
        data = self.api.get_tariffs(self.tariff_name_var.get())
        for t in data:
            status = "✓" if t.get("is_active") else "✗"
            self.tariff_listbox.insert(
                tk.END,
                f"{t['tariff_id']} | {t['tariff_name']} | {t['monthly_fee']}₽ | "
                f"{t['included_minutes']}мин | {status}"
            )

    def _add_tariff(self):
        name = simpledialog.askstring("Название", "Название тарифа:")
        desc = simpledialog.askstring("Описание", "Описание:")
        fee = simpledialog.askfloat("Абонентская плата", "Ежемесячная плата (₽):")
        mins = simpledialog.askinteger("Минуты", "Включено минут:")
        active = messagebox.askyesno("Статус", "Тариф активен?")
        data = {
            "tariff_name": name, "description": desc,
            "monthly_fee": fee, "included_minutes": mins, "is_active": active
        }
        if all(v is not None for v in [name, desc, fee, mins]) and self.api.add_tariff(data):
            self._load_tariffs()
            messagebox.showinfo("Успех", "Тариф добавлен")

    def _edit_tariff(self):
        sel = self.tariff_listbox.curselection()
        if not sel: return messagebox.showwarning("Внимание", "Выберите тариф")
        tid = int(self.tariff_listbox.get(sel[0]).split(" | ")[0])
        name = simpledialog.askstring("Название", "Новое название:")
        desc = simpledialog.askstring("Описание", "Новое описание:")
        fee = simpledialog.askfloat("Абонентская плата", "Новая плата (₽):")
        mins = simpledialog.askinteger("Минуты", "Новое кол-во минут:")
        active = messagebox.askyesno("Статус", "Тариф активен?")
        data = {
            "tariff_name": name, "description": desc,
            "monthly_fee": fee, "included_minutes": mins, "is_active": active
        }
        if self.api.update_tariff(tid, data):
            self._load_tariffs()

    def _delete_tariff(self):
        sel = self.tariff_listbox.curselection()
        if not sel: return
        tid = int(self.tariff_listbox.get(sel[0]).split(" | ")[0])
        if messagebox.askyesno("Подтверждение", f"Удалить тариф #{tid}?"):
            if self.api.delete_tariff(tid):
                self._load_tariffs()

    # ==================== TARIFF RULES TAB ====================
    def _build_tariff_rules_tab(self):
        tab = tk.Frame(self.notebook)
        self.notebook.add(tab, text="Правила тарифов")

        self.rule_listbox = tk.Listbox(tab, font=("Courier", 10))
        self.rule_listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        btns = tk.Frame(tab)
        btns.pack(pady=5)
        tk.Button(btns, text="Добавить", command=self._add_tariff_rule, width=12).pack(side=tk.LEFT, padx=3)
        tk.Button(btns, text="Изменить", command=self._edit_tariff_rule, width=12).pack(side=tk.LEFT, padx=3)
        tk.Button(btns, text="Удалить", command=self._delete_tariff_rule, width=12).pack(side=tk.LEFT, padx=3)
        tk.Button(btns, text="Обновить", command=self._load_tariff_rules, width=12).pack(side=tk.LEFT, padx=3)

        self._load_tariff_rules()

    def _load_tariff_rules(self):
        self.rule_listbox.delete(0, tk.END)
        data = self.api.get_tariff_rules()
        for r in data:
            self.rule_listbox.insert(
                tk.END,
                f"{r['tariff_rule_id']} | Тариф#{r['tariff_id']} | "
                f"{r['cost_per_min']}{r['currency']}/мин | {r['rule_type']}"
            )

    def _add_tariff_rule(self):
        tariff_id = simpledialog.askinteger("ID тарифа", "ID тарифа:")
        cost = simpledialog.askfloat("Стоимость", "Стоимость за минуту:")
        currency = simpledialog.askstring("Валюта", "Валюта (RUB/USD):")
        rule_type = simpledialog.askstring("Тип", "Тип правила:")
        data = {
            "tariff_id": tariff_id, "cost_per_min": cost,
            "currency": currency, "rule_type": rule_type
        }
        if all(v is not None for v in [tariff_id, cost, currency, rule_type]) and self.api.add_tariff_rule(data):
            self._load_tariff_rules()
            messagebox.showinfo("Успех", "Правило добавлено")

    def _edit_tariff_rule(self):
        sel = self.rule_listbox.curselection()
        if not sel: return messagebox.showwarning("Внимание", "Выберите правило")
        rid = int(self.rule_listbox.get(sel[0]).split(" | ")[0])
        tariff_id = simpledialog.askinteger("ID тарифа", "Новый ID тарифа:")
        cost = simpledialog.askfloat("Стоимость", "Новая стоимость:")
        currency = simpledialog.askstring("Валюта", "Новая валюта:")
        rule_type = simpledialog.askstring("Тип", "Новый тип:")
        data = {
            "tariff_id": tariff_id, "cost_per_min": cost,
            "currency": currency, "rule_type": rule_type
        }
        if self.api.update_tariff_rule(rid, data):
            self._load_tariff_rules()

    def _delete_tariff_rule(self):
        sel = self.rule_listbox.curselection()
        if not sel: return
        rid = int(self.rule_listbox.get(sel[0]).split(" | ")[0])
        if messagebox.askyesno("Подтверждение", f"Удалить правило #{rid}?"):
            if self.api.delete_tariff_rule(rid):
                self._load_tariff_rules()

    # ==================== CLIENTS TAB ====================
    def _build_clients_tab(self):
        tab = tk.Frame(self.notebook)
        self.notebook.add(tab, text="Клиенты")

        search_frame = tk.Frame(tab)
        search_frame.pack(fill=tk.X, padx=5, pady=5)
        tk.Label(search_frame, text="ФИО:").pack(side=tk.LEFT)
        self.client_name_var = tk.StringVar()
        self.client_name_var.trace_add("write", lambda *_: self._load_clients())
        tk.Entry(search_frame, textvariable=self.client_name_var, width=25).pack(side=tk.LEFT, padx=5)

        self.client_listbox = tk.Listbox(tab, font=("Courier", 10))
        self.client_listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        btns = tk.Frame(tab)
        btns.pack(pady=5)
        tk.Button(btns, text="Добавить", command=self._add_client, width=12).pack(side=tk.LEFT, padx=3)
        tk.Button(btns, text="Изменить", command=self._edit_client, width=12).pack(side=tk.LEFT, padx=3)
        tk.Button(btns, text="Удалить", command=self._delete_client, width=12).pack(side=tk.LEFT, padx=3)
        tk.Button(btns, text="Обновить", command=self._load_clients, width=12).pack(side=tk.LEFT, padx=3)
        tk.Button(btns, text="Номера клиента", command=self._show_client_phones, width=15).pack(side=tk.LEFT, padx=3)

        self._load_clients()

    def _load_clients(self):
        self.client_listbox.delete(0, tk.END)
        data = self.api.get_clients(full_name=self.client_name_var.get())
        for c in data:
            status = "✓" if c.get("is_active") else "✗"
            self.client_listbox.insert(
                tk.END,
                f"{c['client_id']} | {c['full_name']} | {c['email']} | "
                f"Адрес#{c.get('address', '-')} | {status}"
            )

    def _add_client(self):
        name = simpledialog.askstring("ФИО", "ФИО клиента:")
        email = simpledialog.askstring("Email", "Email:")
        contact = simpledialog.askstring("Доп. контакт", "Доп. контакт (необязательно):") or ""
        addr_id = simpledialog.askinteger("ID адреса", "ID адреса:")
        data = {
            "full_name": name, "email": email,
            "other_contact": contact, "address": addr_id
        }
        if all(v is not None for v in [name, email, addr_id]) and self.api.add_client(data):
            self._load_clients()
            messagebox.showinfo("Успех", "Клиент добавлен")

    def _edit_client(self):
        sel = self.client_listbox.curselection()
        if not sel: return messagebox.showwarning("Внимание", "Выберите клиента")
        cid = int(self.client_listbox.get(sel[0]).split(" | ")[0])
        name = simpledialog.askstring("ФИО", "Новое ФИО:")
        email = simpledialog.askstring("Email", "Новый email:")
        contact = simpledialog.askstring("Доп. контакт", "Новый доп. контакт:") or ""
        addr_id = simpledialog.askinteger("ID адреса", "Новый ID адреса:")
        data = {
            "full_name": name, "email": email,
            "other_contact": contact, "address": addr_id
        }
        if self.api.update_client(cid, data):
            self._load_clients()

    def _delete_client(self):
        sel = self.client_listbox.curselection()
        if not sel: return
        cid = int(self.client_listbox.get(sel[0]).split(" | ")[0])
        if messagebox.askyesno("Подтверждение", f"Удалить клиента #{cid}?"):
            if self.api.delete_client(cid):
                self._load_clients()

    def _show_client_phones(self):
        sel = self.client_listbox.curselection()
        if not sel: return messagebox.showwarning("Внимание", "Выберите клиента")
        cid = int(self.client_listbox.get(sel[0]).split(" | ")[0])
        phones = self.api.get_phones_by_client(cid)
        if not phones:
            messagebox.showinfo("Информация", "У клиента нет номеров")
            return
        msg = "\n".join([f"{p['number_id']} | {p['phone_number']} | {p['status']}" for p in phones])
        messagebox.showinfo(f"Номера клиента #{cid}", msg)

    # ==================== PHONES TAB ====================
    def _build_phones_tab(self):
        tab = tk.Frame(self.notebook)
        self.notebook.add(tab, text="Телефоны")

        self.phone_listbox = tk.Listbox(tab, font=("Courier", 10))
        self.phone_listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        btns = tk.Frame(tab)
        btns.pack(pady=5)
        tk.Button(btns, text="Добавить", command=self._add_phone, width=12).pack(side=tk.LEFT, padx=3)
        tk.Button(btns, text="Изменить", command=self._edit_phone, width=12).pack(side=tk.LEFT, padx=3)
        tk.Button(btns, text="Удалить", command=self._delete_phone, width=12).pack(side=tk.LEFT, padx=3)
        tk.Button(btns, text="Обновить", command=self._load_phones, width=12).pack(side=tk.LEFT, padx=3)

        self._load_phones()

    def _load_phones(self):
        self.phone_listbox.delete(0, tk.END)
        data = self.api.get_phone_numbers()
        for p in data:
            self.phone_listbox.insert(
                tk.END,
                f"{p['number_id']} | {p['phone_number']} | Клиент#{p['client_id']} | "
                f"Правило#{p['tariff_rule_id']} | {p['status']}"
            )

    def _add_phone(self):
        client_id = simpledialog.askinteger("Клиент", "ID клиента:")
        rule_id = simpledialog.askinteger("Правило", "ID правила тарифа:")
        number = simpledialog.askstring("Номер", "Номер телефона:")
        status_val = simpledialog.askstring("Статус", "Статус (active/blocked):")
        data = {
            "client_id": client_id, "tariff_rule_id": rule_id,
            "phone_number": number, "status": status_val
        }
        if all(v is not None for v in [client_id, rule_id, number, status_val]) and self.api.add_phone_number(data):
            self._load_phones()
            messagebox.showinfo("Успех", "Номер добавлен")

    def _edit_phone(self):
        sel = self.phone_listbox.curselection()
        if not sel: return messagebox.showwarning("Внимание", "Выберите номер")
        nid = int(self.phone_listbox.get(sel[0]).split(" | ")[0])
        client_id = simpledialog.askinteger("Клиент", "Новый ID клиента:")
        rule_id = simpledialog.askinteger("Правило", "Новый ID правила:")
        number = simpledialog.askstring("Номер", "Новый номер:")
        status_val = simpledialog.askstring("Статус", "Новый статус:")
        data = {
            "client_id": client_id, "tariff_rule_id": rule_id,
            "phone_number": number, "status": status_val
        }
        if self.api.update_phone_number(nid, data):
            self._load_phones()

    def _delete_phone(self):
        sel = self.phone_listbox.curselection()
        if not sel: return
        nid = int(self.phone_listbox.get(sel[0]).split(" | ")[0])
        if messagebox.askyesno("Подтверждение", f"Удалить номер #{nid}?"):
            if self.api.delete_phone_number(nid):
                self._load_phones()

    # ==================== CALLS TAB ====================
    def _build_calls_tab(self):
        tab = tk.Frame(self.notebook)
        self.notebook.add(tab, text="Звонки")

        self.call_listbox = tk.Listbox(tab, font=("Courier", 9))
        self.call_listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        btns = tk.Frame(tab)
        btns.pack(pady=5)
        tk.Button(btns, text="Добавить", command=self._add_call, width=12).pack(side=tk.LEFT, padx=3)
        tk.Button(btns, text="Изменить", command=self._edit_call, width=12).pack(side=tk.LEFT, padx=3)
        tk.Button(btns, text="Удалить", command=self._delete_call, width=12).pack(side=tk.LEFT, padx=3)
        tk.Button(btns, text="Обновить", command=self._load_calls, width=12).pack(side=tk.LEFT, padx=3)

        self._load_calls()

    def _load_calls(self):
        self.call_listbox.delete(0, tk.END)
        data = self.api.get_calls()
        for c in data:
            self.call_listbox.insert(
                tk.END,
                f"{c['call_id']} | {c['caller_external_number']} -> {c['callee_external_number']} | "
                f"{c['start_time']} | {c['call_status']}"
            )

    def _add_call(self):
        caller_id = simpledialog.askinteger("ID звонящего", "ID номера звонящего:")
        callee_id = simpledialog.askinteger("ID вызываемого", "ID номера вызываемого:")
        caller_num = simpledialog.askstring("Номер звонящего", "Внешний номер звонящего:")
        callee_num = simpledialog.askstring("Номер вызываемого", "Внешний номер вызываемого:")
        start = simpledialog.askstring("Начало", "Начало (ГГГГ-ММ-ДД ЧЧ:ММ:СС):")
        end = simpledialog.askstring("Конец", "Конец (ГГГГ-ММ-ДД ЧЧ:ММ:СС):")
        status_val = simpledialog.askstring("Статус", "Статус (completed/missed):")
        data = {
            "caller_number_id": caller_id, "callee_number_id": callee_id,
            "caller_external_number": caller_num, "callee_external_number": callee_num,
            "start_time": start, "end_time": end, "call_status": status_val
        }
        if all(v is not None for v in data.values()) and self.api.add_call(data):
            self._load_calls()
            messagebox.showinfo("Успех", "Звонок добавлен")

    def _edit_call(self):
        sel = self.call_listbox.curselection()
        if not sel: return messagebox.showwarning("Внимание", "Выберите звонок")
        cid = int(self.call_listbox.get(sel[0]).split(" | ")[0])
        status_val = simpledialog.askstring("Статус", "Новый статус:")
        if status_val and self.api.update_call(cid, {"call_status": status_val}):
            self._load_calls()

    def _delete_call(self):
        sel = self.call_listbox.curselection()
        if not sel: return
        cid = int(self.call_listbox.get(sel[0]).split(" | ")[0])
        if messagebox.askyesno("Подтверждение", f"Удалить звонок #{cid}?"):
            if self.api.delete_call(cid):
                self._load_calls()

    # ==================== TRANSACTIONS TAB ====================
    def _build_transactions_tab(self):
        tab = tk.Frame(self.notebook)
        self.notebook.add(tab, text="Транзакции")

        self.trans_listbox = tk.Listbox(tab, font=("Courier", 10))
        self.trans_listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        btns = tk.Frame(tab)
        btns.pack(pady=5)
        tk.Button(btns, text="Добавить", command=self._add_transaction, width=12).pack(side=tk.LEFT, padx=3)
        tk.Button(btns, text="Удалить", command=self._delete_transaction, width=12).pack(side=tk.LEFT, padx=3)
        tk.Button(btns, text="Обновить", command=self._load_transactions, width=12).pack(side=tk.LEFT, padx=3)

        self._load_transactions()

    def _load_transactions(self):
        self.trans_listbox.delete(0, tk.END)
        data = self.api.get_transactions()
        for t in data:
            self.trans_listbox.insert(
                tk.END,
                f"{t['transaction_id']} | Тел#{t['phone_number_id']} | "
                f"{t['amount']} | {t['transaction_type']} | {t['created_at']}"
            )

    def _add_transaction(self):
        phone_id = simpledialog.askinteger("Номер", "ID номера телефона:")
        amount = simpledialog.askfloat("Сумма", "Сумма:")
        t_type = simpledialog.askstring("Тип", "Тип (charge/payment/refund):")
        desc = simpledialog.askstring("Описание", "Описание:") or ""
        data = {
            "phone_number_id": phone_id, "amount": amount,
            "transaction_type": t_type, "description": desc
        }
        if all(v is not None for v in [phone_id, amount, t_type]) and self.api.add_transaction(data):
            self._load_transactions()
            messagebox.showinfo("Успех", "Транзакция добавлена")

    def _delete_transaction(self):
        sel = self.trans_listbox.curselection()
        if not sel: return
        tid = int(self.trans_listbox.get(sel[0]).split(" | ")[0])
        if messagebox.askyesno("Подтверждение", f"Удалить транзакцию #{tid}?"):
            if self.api.delete_transaction(tid):
                self._load_transactions()

    # ==================== UTILS ====================
    def clear_frame(self):
        for widget in self.root.winfo_children():
            widget.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = TelecomApp(root)
    root.mainloop()
