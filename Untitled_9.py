import json
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, ttk
class TodoApp:
  def __init__(self, root: tk.Tk):
    self.root = root
    self.root.title("Quản Lý Công Việc (Tkinter OOP)")
    self.root.geometry("540x460")
    self.root.minsize(460, 380)
    self.data_file = Path("todos.json")
    self.tasks: list[dict] = []

    self._setup_style()
    self._build_ui()
    self._load_tasks()
    self._refresh_list()

  def _setup_style(self):
    style = ttk.Style(self.root)
    for theme in ("clam", "vista", "alt"):
      if theme in style.theme_names():
        style.theme_use(theme)
        break
    style.configure("Title.TLabel", font=("Segoe UI", 16, "bold"))
    style.configure("Status.TLabel", font=("Segoe UI", 9))

  def _build_ui(self):
    main_frame = ttk.Frame(self.root, padding=16)
    main_frame.grid(row=0, column=0, sticky="nsew")

    self.root.columnconfigure(0, weight=1)
    self.root.rowconfigure(0, weight=1)
    main_frame.columnconfigure(0, weight=1)
    main_frame.rowconfigure(2, weight=1)
    ttk.Label(
        main_frame, text="Danh Sách Công Việc", style="Title.TLabel"
    ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))
    input_frame = ttk.Frame(main_frame)
    input_frame.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 10))
    input_frame.columnconfigure(0, weight=1)

    self.task_var = tk.StringVar()
    self.entry_task = ttk.Entry(
        input_frame, textvariable=self.task_var, font=("Segoe UI", 11)
    )
    self.entry_task.grid(row=0, column=0, sticky="ew", padx=(0, 8))
    self.entry_task.focus()
    self.entry_task.bind("<Return>", lambda event: self.add_task())

    ttk.Button(input_frame, text="Thêm", command=self.add_task).grid(
        row=0, column=1
    )
    list_frame = ttk.Frame(main_frame)
    list_frame.grid(row=2, column=0, columnspan=2, sticky="nsew")
    list_frame.columnconfigure(0, weight=1)
    list_frame.rowconfigure(0, weight=1)

    self.listbox = tk.Listbox(
        list_frame,
        font=("Segoe UI", 11),
        selectmode=tk.SINGLE,
        activestyle="none",
        relief="flat",
        borderwidth=1,
        highlightthickness=1,
    )
    self.listbox.grid(row=0, column=0, sticky="nsew")
    self.listbox.bind("<Double-Button-1>", lambda event: self.toggle_done())

    scrollbar = ttk.Scrollbar(
        list_frame, orient="vertical", command=self.listbox.yview
    )
    scrollbar.grid(row=0, column=1, sticky="ns")
    self.listbox.config(yscrollcommand=scrollbar.set)
    action_frame = ttk.Frame(main_frame)
    action_frame.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(12, 6))

    ttk.Button(
        action_frame, text="Đánh dấu xong / Chưa", command=self.toggle_done
    ).grid(row=0, column=0, padx=(0, 8))
    ttk.Button(
        action_frame, text="Xóa mục chọn", command=self.delete_task
    ).grid(row=0, column=1, padx=(0, 8))
    ttk.Button(action_frame, text="Lưu JSON", command=self.save_tasks).grid(
        row=0, column=2
    )
    self.status_var = tk.StringVar(value="0 công việc")
    ttk.Label(
        main_frame, textvariable=self.status_var, style="Status.TLabel"
    ).grid(row=4, column=0, columnspan=2, sticky="w")

  def add_task(self):
    title = self.task_var.get().strip()
    if not title:
      messagebox.showwarning(
          "Thiếu nội dung", "Bạn hãy nhập tên công việc trước nhé!"
      )
      return

    self.tasks.append({"title": title, "done": False})
    self.task_var.set("")
    self._refresh_list()
    self.save_tasks(silent=True)

  def _selected_index(self) -> int | None:
    selection = self.listbox.curselection()
    if not selection:
      messagebox.showinfo(
          "Chưa chọn mục", "Hãy chọn một công việc trong danh sách trước."
      )
      return None
    return selection[0]

  def toggle_done(self):
    idx = self._selected_index()
    if idx is None:
      return
    self.tasks[idx]["done"] = not self.tasks[idx]["done"]
    self._refresh_list()
    self.listbox.selection_set(idx)
    self.save_tasks(silent=True)

  def delete_task(self):
    idx = self._selected_index()
    if idx is None:
      return
    task_title = self.tasks[idx]["title"]
    confirm = messagebox.askyesno(
        "Xác nhận xóa", f"Xóa công việc: '{task_title}'?"
    )
    if confirm:
      del self.tasks[idx]
      self._refresh_list()
      self.save_tasks(silent=True)

  def _refresh_list(self):
    self.listbox.delete(0, tk.END)
    done_count = 0

    for item in self.tasks:
      if item["done"]:
        done_count += 1
        display_text = f"✔  {item['title']}"
        self.listbox.insert(tk.END, display_text)
        # Làm mờ chữ các mục đã hoàn thành
        self.listbox.itemconfig(tk.END, fg="#7a7a7a")
      else:
        display_text = f"☐  {item['title']}"
        self.listbox.insert(tk.END, display_text)
        self.listbox.itemconfig(tk.END, fg="#111111")

    total = len(self.tasks)
    self.status_var.set(f"Tổng: {total} | Đã xong: {done_count}")

  def save_tasks(self, silent: bool = False):
    try:
      self.data_file.write_text(
          json.dumps(self.tasks, ensure_ascii=False, indent=2),
          encoding="utf-8",
      )
      if not silent:
        messagebox.showinfo("Đã lưu", f"Đã lưu dữ liệu vào {self.data_file}")
    except OSError as exc:
      messagebox.showerror("Lỗi lưu file", f"Không thể lưu dữ liệu:\n{exc}")

  def _load_tasks(self):
    if not self.data_file.exists():
      return
    try:
      raw = json.loads(self.data_file.read_text(encoding="utf-8"))
      if isinstance(raw, list):
        self.tasks = [
            {
                "title": str(item.get("title", "")).strip(),
                "done": bool(item.get("done", False)),
            }
            for item in raw
            if isinstance(item, dict) and str(item.get("title", "")).strip()
        ]
    except (OSError, json.JSONDecodeError):
      messagebox.showwarning(
          "File dữ liệu lỗi",
          "Không đọc được todos.json, sẽ bắt đầu với danh sách trống.",
      )


if __name__ == "__main__":
  root = tk.Tk()
  app = TodoApp(root)
  root.mainloop()