"""
HydroBuddy Reminder - single-file Python app (Tkinter)
"""

import json
import os
from datetime import datetime, date
from collections import deque
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

# --------------------------- * ---------------------------#
class Module1_Variables:
    """Sederhana: contoh variabel, tipe data dan array."""
    def __init__(self):
        self.name = "Guest"
        self.age = 0
        self.weight = 0.0
        self.reminders = [30, 60, 90]

    def add_reminder(self, minutes):
        self.reminders.append(minutes)

# --------------------------- * * ---------------------------#
class Module2_Conditionals:
    @staticmethod
    def check_goal(current_ml, goal_ml):
        if current_ml >= goal_ml:
            return "Goal tercapai"
        elif current_ml >= goal_ml * 0.75:
            return "Hampir tercapai"
        else:
            return "Masih kurang"

# --------------------------- * * * ---------------------------#
class Module3_Loops:
    @staticmethod
    def generate_intervals(minutes=30, hours=16):
        intervals = []
        total = hours * 60
        t = 0
        while t < total:
            intervals.append(t)
            t += minutes
        return intervals

    @staticmethod
    def total_from_list(lst):
        s = 0
        for v in lst:
            s += v
        return s

# ---------------------------4: F & M---------------------------
def ml_to_liters(ml):
    return ml / 1000.0

# --------------------------- Module 5: OOP1 - User classes ---------------------------
class User:
    def __init__(self, username, name, weight=0.0, height=0.0, daily_goal_ml=3000):
        self.username = username
        self._name = name
        self._weight = weight
        self._height = height
        self._daily_goal_ml = daily_goal_ml
        self.history = {}

    def to_dict(self):
        return {
            'username': self.username,
            'name': self._name,
            'weight': self._weight,
            'height': self._height,
            'daily_goal_ml': self._daily_goal_ml,
            'history': self.history
        }

    @classmethod
    def from_dict(cls, d):
        u = cls(
            d['username'],
            d.get('name', ''),
            d.get('weight', 0.0),
            d.get('height', 0.0),
            d.get('daily_goal_ml', 3000)
        )
        u.history = d.get('history', {})
        return u

class AthleteUser(User):
    def __init__(self, username, name, weight, height, daily_goal_ml=3500, sport='General'):
        super().__init__(username, name, weight, height, daily_goal_ml)
        self.sport = sport

# --------------------------- Module 6: OOP2 - Notifications & Encapsulation ---------------------------
class NotificationBase:
    def send(self, message):
        raise NotImplementedError

class PopupNotification(NotificationBase):
    def __init__(self, root):
        self.root = root

    def send(self, message):
        messagebox.showinfo('HydroBuddy Reminder', message)

class ConsoleNotification(NotificationBase):
    def send(self, message):
        print(f'[Notification] {message}')

class ProfileSettings:
    def __init__(self, name, weight, height, daily_goal_ml=3000):
        self._name = name
        self._weight = weight
        self._height = height
        self._daily_goal_ml = daily_goal_ml

    def set_weight(self, w):
        if w <= 0:
            raise ValueError('Weight harus positif')
        self._weight = w

    def get_weight(self):
        return self._weight

    def set_daily_goal(self, ml):
        if ml < 500:
            raise ValueError('Daily goal terlalu kecil')
        self._daily_goal_ml = ml

    def get_daily_goal(self):
        return self._daily_goal_ml

# --------------------------- Module 7: Stack and Queue ---------------------------
class SimpleStack:
    def __init__(self):
        self._data = []

    def push(self, item):
        self._data.append(item)

    def pop(self):
        if not self._data:
            return None
        return self._data.pop()

    def to_list(self):
        return list(self._data)

class SimpleQueue:
    def __init__(self):
        self._data = deque()

    def enqueue(self, item):
        self._data.append(item)

    def dequeue(self):
        if not self._data:
            return None
        return self._data.popleft()

    def to_list(self):
        return list(self._data)

# --------------------------- Module 8: GUI Application ---------------------------
DATA_FILE = 'users.json'

class HydroBuddyApp:
    REMINDER_MINUTES = 30

    def __init__(self, root):
        self.root = root
        self.root.title('HydroBuddy Reminder')
        self.root.geometry('720x480')

        style = ttk.Style(self.root)
        try:
            style.theme_use('clam')
        except:
            pass

        self.stack = SimpleStack()
        self.queue = SimpleQueue()

        self.users = self.load_users()
        self.current_user = None
        self.current_date = date.today().isoformat()

        self.notifier = PopupNotification(self.root)

        self.build_login_screen()
        self.root.after(60 * 1000, self.check_date_rollover)

    # ---------- Persistence ----------
    def load_users(self):
        if not os.path.exists(DATA_FILE):
            return {}
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                raw = json.load(f)
            return {k: User.from_dict(v) for k, v in raw.items()}
        except:
            return {}

    def save_users(self):
        serial = {k: v.to_dict() for k, v in self.users.items()}
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(serial, f, indent=2, ensure_ascii=False)

    # ---------- Login Screen ----------
    def build_login_screen(self):
        for w in self.root.winfo_children():
            w.destroy()

        frame = ttk.Frame(self.root, padding=20)
        frame.pack(expand=True, fill='both')

        ttk.Label(frame, text='HydroBuddy Reminder', font=('Helvetica', 18, 'bold')).pack(pady=10)

        ttk.Label(frame, text='Pilih akun atau buat baru:').pack(anchor='w')
        accounts_frame = ttk.Frame(frame)
        accounts_frame.pack(fill='x', pady=6)

        self.accounts_var = tk.StringVar()
        accounts = list(self.users.keys())
        self.accounts_combo = ttk.Combobox(accounts_frame, values=accounts, textvariable=self.accounts_var, state='readonly')
        self.accounts_combo.pack(side='left', fill='x', expand=True)

        ttk.Button(accounts_frame, text='Login', command=self.login_selected).pack(side='left', padx=6)
        ttk.Button(accounts_frame, text='Buat Akun', command=self.create_account_dialog).pack(side='left')

    def login_selected(self):
        username = self.accounts_var.get()
        if not username:
            messagebox.showwarning('Peringatan', 'Pilih akun dulu atau buat baru')
            return
        self.current_user = self.users.get(username)
        self.current_date = date.today().isoformat()
        self.build_main_screen()
        self.schedule_reminder(immediate=True)

    # ---------- Create Account ----------
    def create_account_dialog(self):
        dlg = tk.Toplevel(self.root)
        dlg.title('Buat Akun Baru')
        dlg.geometry('400x320')

        ttk.Label(dlg, text='Username (unik)').pack(pady=4)
        user_entry = ttk.Entry(dlg)
        user_entry.pack(fill='x', padx=12)

        ttk.Label(dlg, text='Nama lengkap').pack(pady=4)
        name_entry = ttk.Entry(dlg)
        name_entry.pack(fill='x', padx=12)

        ttk.Label(dlg, text='Berat (kg)').pack(pady=4)
        weight_entry = ttk.Entry(dlg)
        weight_entry.pack(fill='x', padx=12)

        ttk.Label(dlg, text='Tinggi (cm)').pack(pady=4)
        height_entry = ttk.Entry(dlg)
        height_entry.pack(fill='x', padx=12)

        def create():
            username = user_entry.get().strip()
            if not username:
                messagebox.showerror('Error', 'Username wajib diisi')
                return
            if username in self.users:
                messagebox.showerror('Error', 'Username sudah ada')
                return

            name = name_entry.get().strip() or username

            try:
                weight = float(weight_entry.get() or 0)
            except:
                weight = 0.0
            try:
                height = float(height_entry.get() or 0)
            except:
                height = 0.0

            suggested = max(3000, int(weight * 35)) if weight > 0 else 3000

            u = User(username, name, weight, height, suggested)
            self.users[username] = u
            self.save_users()
            dlg.destroy()
            messagebox.showinfo('Sukses', f'Akun {username} dibuat. Target harian {suggested} ml')
            self.build_login_screen()

        ttk.Button(dlg, text='Buat', command=create).pack(pady=12)

    # ---------- Main Screen ----------
    def build_main_screen(self):
        for w in self.root.winfo_children():
            w.destroy()

        main = ttk.Frame(self.root, padding=12)
        main.pack(expand=True, fill='both')

        top = ttk.Frame(main)
        top.pack(fill='x')
        ttk.Label(top, text=f'Hi, {self.current_user._name}', font=('Helvetica', 14, 'bold')).pack(side='left')
        ttk.Button(top, text='Logout', command=self.logout).pack(side='right')

        # Profile section
        profile = ttk.Frame(main, padding=8, relief='ridge')
        profile.pack(fill='x', pady=8)
        ttk.Label(profile, text=f'Nama: {self.current_user._name}').grid(row=0, column=0, sticky='w')
        ttk.Label(profile, text=f'Berat: {self.current_user._weight} kg').grid(row=0, column=1, sticky='w', padx=10)
        ttk.Label(profile, text=f'Tinggi: {self.current_user._height} cm').grid(row=0, column=2, sticky='w', padx=10)
        ttk.Label(profile, text=f'Target harian: {ml_to_liters(self.current_user._daily_goal_ml):.2f} L ({self.current_user._daily_goal_ml} ml)').grid(row=1, column=0, sticky='w')

        # Progress section
        progress_frame = ttk.Frame(main, padding=8)
        progress_frame.pack(fill='x', pady=8)
        ttk.Label(progress_frame, text='Progress hari ini:').pack(anchor='w')
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(progress_frame, maximum=100, variable=self.progress_var)
        self.progress_bar.pack(fill='x')
        self.progress_lbl = ttk.Label(progress_frame, text='0 / 0 ml')
        self.progress_lbl.pack(anchor='w')

        # Buttons
        controls = ttk.Frame(main, padding=8)
        controls.pack(fill='x', pady=8)
        ttk.Button(controls, text='Sudah Minum (250 ml)', command=lambda: self.log_drink(250)).pack(side='left', padx=6)
        ttk.Button(controls, text='Sudah Minum (500 ml)', command=lambda: self.log_drink(500)).pack(side='left', padx=6)
        ttk.Button(controls, text='Tambah manual', command=self.manual_log_dialog).pack(side='left', padx=6)
        ttk.Button(controls, text='Riwayat Hari Ini', command=self.show_today_history).pack(side='left', padx=6)
        ttk.Button(controls, text='Atur Profil', command=self.profile_dialog).pack(side='left', padx=6)
        ttk.Button(controls, text='Restart', command=self.reset_today_progress).pack(side='left', padx=6) 
        # Stack section
        struct_frame = ttk.Frame(main, padding=8)
        struct_frame.pack(fill='both', expand=True)

        left = ttk.Frame(struct_frame)
        left.pack(side='left', fill='both', expand=True)
        ttk.Label(left, text='(Riwayat terakhir):').pack(anchor='w')
        self.stack_list = tk.Listbox(left, height=6)
        self.stack_list.pack(fill='both', expand=True)
        ttk.Button(left, text='Undo (pop)', command=self.undo_last).pack(pady=4)

        footer = ttk.Frame(main)
        footer.pack(fill='x', pady=6)
        ttk.Label(footer, text='HydroBuddy — Ingat minum air!').pack()

        self.update_progress_ui()

    # ---------- Dialogs ----------
    def profile_dialog(self):
        dlg = tk.Toplevel(self.root)
        dlg.title('Profil')
        dlg.geometry('360x260')

        ttk.Label(dlg, text='Nama:').pack(anchor='w', padx=8, pady=4)
        name_e = ttk.Entry(dlg)
        name_e.insert(0, self.current_user._name)
        name_e.pack(fill='x', padx=8)

        ttk.Label(dlg, text='Berat (kg):').pack(anchor='w', padx=8, pady=4)
        weight_e = ttk.Entry(dlg)
        weight_e.insert(0, str(self.current_user._weight))
        weight_e.pack(fill='x', padx=8)

        ttk.Label(dlg, text='Tinggi (cm):').pack(anchor='w', padx=8, pady=4)
        height_e = ttk.Entry(dlg)
        height_e.insert(0, str(self.current_user._height))
        height_e.pack(fill='x', padx=8)

        ttk.Label(dlg, text='Target harian (ml):').pack(anchor='w', padx=8, pady=4)
        goal_e = ttk.Entry(dlg)
        goal_e.insert(0, str(self.current_user._daily_goal_ml))
        goal_e.pack(fill='x', padx=8)

        def save():
            self.current_user._name = name_e.get().strip() or self.current_user._name
            try:
                self.current_user._weight = float(weight_e.get() or 0)
                self.current_user._height = float(height_e.get() or 0)
                self.current_user._daily_goal_ml = int(goal_e.get() or 3000)
            except ValueError:
                messagebox.showerror('Error', 'Input angka tidak valid')
                return

            self.save_users()
            dlg.destroy()
            self.build_main_screen()

        ttk.Button(dlg, text='Simpan', command=save).pack(pady=8)

    def manual_log_dialog(self):
        val = simpledialog.askinteger('Manual Log', 'Masukkan jumlah (ml):', parent=self.root, minvalue=1)
        if val:
            self.log_drink(val)

    # ---------- Logging Drink ----------
    def log_drink(self, ml):
        today = date.today().isoformat()
        if today not in self.current_user.history:
            self.current_user.history[today] = []

        entry = {'ts': datetime.now().isoformat(), 'amount': ml}
        self.current_user.history[today].append(entry)

        self.stack.push(entry)
        self.queue.enqueue(entry)

        self.save_users()
        self.update_progress_ui()
        self.notifier.send(f'Tercatat {ml} ml')

    def update_progress_ui(self):
        today = date.today().isoformat()
        total = sum(e['amount'] for e in self.current_user.history.get(today, []))
        goal = self.current_user._daily_goal_ml

        percent = min(100, (total / goal) * 100 if goal else 0)
        self.progress_var.set(percent)
        self.progress_lbl.config(text=f'{total} / {goal} ml ({ml_to_liters(total):.2f} L)')

        # update listboxes
        self.stack_list.delete(0, tk.END)
        for e in reversed(self.stack.to_list()):
            ts = e['ts'].split('T')[-1][:8]
            self.stack_list.insert(tk.END, f"{ts} - {e['amount']} ml")

        self.queue_list.delete(0, tk.END)
        for e in self.queue.to_list():
            ts = e['ts'].split('T')[-1][:8]
            self.queue_list.insert(tk.END, f"{ts} - {e['amount']} ml")

    def show_today_history(self):
        today = date.today().isoformat()
        hist = self.current_user.history.get(today, [])
        if not hist:
            messagebox.showinfo('Riwayat', 'Belum ada catatan hari ini')
            return

        dlg = tk.Toplevel(self.root)
        dlg.title('Riwayat Hari Ini')
        dlg.geometry('360x300')

        lb = tk.Listbox(dlg)
        lb.pack(fill='both', expand=True)

        for e in hist:
            ts = e['ts'].replace('T', ' ')[:19]
            lb.insert(tk.END, f"{ts} - {e['amount']} ml")
    #-------------------Restart-----------------------------
    def reset_today_progress(self):
        """Meriset semua catatan air minum untuk hari ini."""
        today = date.today().isoformat()
        
        if not messagebox.askyesno(
            'Konfirmasi Restart', 
            f'Apakah Anda yakin ingin menghapus semua catatan minum air hari ini ({today})? Tindakan ini tidak dapat dibatalkan.'
        ):
            return  
        
        if today in self.current_user.history:
            del self.current_user.history[today]
        
        self.stack = SimpleStack()
        self.queue = SimpleQueue()
        self.save_users()
        self.update_progress_ui()
        
        messagebox.showinfo('Restart Sukses', 'Semua catatan minum air hari ini telah dihapus dan direset.')
    # ---------- Undo ----------
    def undo_last(self):
        last = self.stack.pop()
        if not last:
            messagebox.showinfo('Hapus', 'Tidak ada item untuk di Hapus')
            return

        today = date.today().isoformat()
        if today in self.current_user.history:
            for i, e in enumerate(self.current_user.history[today]):
                if e['ts'] == last['ts']:
                    self.current_user.history[today].pop(i)
                    break

        qlist = self.queue.to_list()
        for e in qlist:
            if e['ts'] == last['ts']:
                qlist.remove(e)
                break

        self.queue = SimpleQueue()
        for e in qlist:
            self.queue.enqueue(e)

        self.save_users()
        self.update_progress_ui()
        messagebox.showinfo('Undo', f'Menghapus catatan {last["amount"]} ml')

    # ---------- Logout ----------
    def logout(self):
        self.current_user = None
        self.stack = SimpleStack()
        self.queue = SimpleQueue()
        self.build_login_screen()

    # ---------- Reminder ----------
    def schedule_reminder(self, immediate=False):
        if not self.current_user:
            return

        if immediate:
            self.notify_reminder()

        ms = HydroBuddyApp.REMINDER_MINUTES * 60 * 1000
        self.root.after(ms, self.schedule_reminder)

    def notify_reminder(self):
        if self.current_user:
            self.notifier.send(
                f"Waktunya minum! Setidaknya {HydroBuddyApp.REMINDER_MINUTES} menit telah berlalu."
            )

    # ---------- Date Rollover ----------
    def check_date_rollover(self):
        today = date.today().isoformat()
        if today != self.current_date:
            self.current_date = today
            self.stack = SimpleStack()
            self.queue = SimpleQueue()

            if self.current_user:
                self.update_progress_ui()

        self.root.after(60 * 1000, self.check_date_rollover)
# --------------------------- MAIN ---------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = HydroBuddyApp(root)
    root.mainloop()
