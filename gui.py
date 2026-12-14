import json
import sys
from concurrent.futures import ThreadPoolExecutor
import tkinter as tk
from tkinter import filedialog, ttk, messagebox
from doctrail import scan

def tr(en, ru):
    return ru if "--ru" in sys.argv else en


LABELS = dict(missing=tr("Missing path", "Нет файла или папки"), case=tr("Case mismatch", "Регистр букв"), anchor=tr("Missing heading", "Нет заголовка"),
              read=tr("Read error", "Ошибка чтения"), outside=tr("Outside project", "За пределами проекта"), symlink=tr("Symbolic link", "Символическая ссылка"))


def main():
    root = tk.Tk()
    root.title("DocTrail 1.0   /   " + tr("Markdown checker", "Проверка Markdown"))
    root.geometry("960x560")
    root.minsize(720, 420)
    root.configure(bg="#112a35")
    pool = ThreadPoolExecutor(1)
    result = {}
    folder = tk.StringVar(value=tr("Choose the root folder of your project", "Выбери корневую папку проекта"))
    status = tk.StringVar(value=tr("Links, images and headings  ·  Offline", "Ссылки, картинки и заголовки  ·  Без доступа к сети"))

    def label(text, size, color="white"):
        tk.Label(root, textvariable=text, font=("Segoe UI", size), fg=color, bg="#112a35",
                 anchor="w").pack(fill="x", padx=24, pady=4)

    def save():
        path = filedialog.asksaveasfilename(defaultextension=".json", initialfile="doctrail.json")
        if path:
            try:
                with open(path, "w", encoding="utf8") as f:
                    json.dump(result, f, ensure_ascii=False, indent=2)
            except OSError as exc:
                messagebox.showerror(tr("Save failed", "Ошибка записи"), str(exc))

    def start():
        path = filedialog.askdirectory()
        if path:
            folder.set(path)
            run.config(state="disabled")
            export.config(state="disabled")
            table.delete(*table.get_children())
            status.set(tr("Checking documents…", "Проверяю документы…"))
            job = pool.submit(scan, path)
            root.after(100, finish, job)

    def finish(job):
        if not job.done():
            root.after(100, finish, job)
            return
        run.config(state="normal")
        try:
            result.update(job.result())
        except Exception as exc:
            status.set(tr("Scan interrupted", "Проверка прервана"))
            messagebox.showerror(tr("Error", "Ошибка"), str(exc))
            return
        for row in result["issues"]:
            table.insert("", "end", values=(row["file"], row["line"], LABELS[row["code"]],
                                           row["target"], row["hint"]))
        status.set(tr(f"Documents {result['files']}     /     Local links {result['links']}     /     Findings {len(result['issues'])}", f"Документов {result['files']}     /     Локальных ссылок {result['links']}     /     Замечаний {len(result['issues'])}"))
        export.config(state="normal")

    bar = tk.Frame(root, bg="#112a35")
    bar.pack(fill="x", padx=24, pady=18)
    tk.Label(bar, text="DocTrail", fg="#74ebcd", bg="#112a35", font=("Segoe UI", 23, "bold")).pack(side="left")
    run = ttk.Button(bar, text=tr("Choose folder", "Выбрать папку"), command=start, padding=10)
    run.pack(side="right")
    export = ttk.Button(bar, text=tr("Save JSON", "Сохранить JSON"), command=save, state="disabled", padding=10)
    export.pack(side="right", padx=10)
    label(folder, 10, "#a9c5cf")
    label(status, 14)
    frame = ttk.Frame(root)
    frame.pack(fill="both", expand=True, padx=24, pady=16)
    ttk.Style().configure("Treeview", rowheight=29)
    cols = (tr("Document", "Документ"), tr("Line", "Строка"), tr("Finding", "Проблема"), tr("Target", "Ссылка"), tr("Suggested name", "Возможная замена"))
    table = ttk.Treeview(frame, columns=cols, show="headings")
    for col, width in zip(cols, (180, 70, 180, 240, 180)):
        table.heading(col, text=col, anchor="w")
        table.column(col, width=width, minwidth=width, anchor="w")
    for axis, side, fill in (("x", "bottom", "x"), ("y", "right", "y")):
        scroll = ttk.Scrollbar(frame, orient="horizontal" if axis=="x" else "vertical",
                               command=getattr(table, axis+"view"))
        scroll.pack(side=side, fill=fill)
        table.configure(**{axis+"scrollcommand": scroll.set})
    table.pack(fill="both", expand=True)
    root.mainloop()
    pool.shutdown(wait=False)


if __name__ == "__main__":
    main()
