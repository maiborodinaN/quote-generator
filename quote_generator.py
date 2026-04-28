import json
import random
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, ttk


APP_DIR = Path(__file__).resolve().parent
STORAGE_FILE = APP_DIR / "quote_data.json"


@dataclass(frozen=True)
class Quote:
    text: str
    author: str
    theme: str


class QuoteStorage:
    def __init__(self, path: Path) -> None:
        self.path = path

    def load(self) -> tuple[list[Quote], list[dict]]:
        if not self.path.exists():
            return [], []

        try:
            payload = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return [], []

        custom_quotes = [Quote(**item) for item in payload.get("custom_quotes", [])]
        history = payload.get("history", [])
        return custom_quotes, history

    def save(self, custom_quotes: list[Quote], history: list[dict]) -> None:
        payload = {
            "custom_quotes": [asdict(quote) for quote in custom_quotes],
            "history": history,
        }
        self.path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )


class QuoteGeneratorApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Random Quote Generator")
        self.root.geometry("920x620")
        self.root.minsize(860, 560)

        self.storage = QuoteStorage(STORAGE_FILE)
        self.predefined_quotes = self.build_predefined_quotes()
        self.custom_quotes, self.history = self.storage.load()
        self.quotes = self.predefined_quotes + self.custom_quotes

        self.current_quote = tk.StringVar(value="Нажмите кнопку, чтобы сгенерировать цитату.")
        self.status_text = tk.StringVar(value="Готово.")
        self.author_filter = tk.StringVar(value="Все")
        self.theme_filter = tk.StringVar(value="Все")

        self.setup_styles()
        self.build_ui()
        self.refresh_filter_values()
        self.refresh_history()

    @staticmethod
    def build_predefined_quotes() -> list[Quote]:
        return [
            Quote("Stay hungry, stay foolish.", "Steve Jobs", "Motivation"),
            Quote("The best way to predict the future is to invent it.", "Alan Kay", "Innovation"),
            Quote("Simplicity is the soul of efficiency.", "Austin Freeman", "Productivity"),
            Quote("Code is like humor. When you have to explain it, it’s bad.", "Cory House", "Programming"),
            Quote("Well done is better than well said.", "Benjamin Franklin", "Wisdom"),
            Quote("Success is the sum of small efforts repeated day in and day out.", "Robert Collier", "Motivation"),
            Quote("Learning never exhausts the mind.", "Leonardo da Vinci", "Learning"),
            Quote("First, solve the problem. Then, write the code.", "John Johnson", "Programming"),
        ]

    def setup_styles(self) -> None:
        self.root.configure(bg="#f4efe8")

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background="#f4efe8")
        style.configure("Card.TFrame", background="#fffaf3", relief="flat")
        style.configure("TLabel", background="#f4efe8", foreground="#2d2a26", font=("Segoe UI", 10))
        style.configure("Header.TLabel", font=("Segoe UI", 20, "bold"), background="#f4efe8")
        style.configure("Subheader.TLabel", font=("Segoe UI", 10), background="#f4efe8", foreground="#6b6258")
        style.configure("CardTitle.TLabel", font=("Segoe UI", 12, "bold"), background="#fffaf3")
        style.configure("Quote.TLabel", font=("Georgia", 14, "italic"), background="#fffaf3", wraplength=700, justify="center")
        style.configure("Meta.TLabel", font=("Segoe UI", 10), background="#fffaf3", foreground="#6b6258")
        style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=8)
        style.configure("Accent.TButton", background="#2f6f6d", foreground="white")
        style.map("Accent.TButton", background=[("active", "#245957")])
        style.configure("TEntry", padding=6)
        style.configure("TCombobox", padding=6)

    def build_ui(self) -> None:
        outer = ttk.Frame(self.root, padding=18)
        outer.pack(fill="both", expand=True)

        header = ttk.Frame(outer)
        header.pack(fill="x", pady=(0, 14))
        ttk.Label(header, text="Random Quote Generator", style="Header.TLabel").pack(anchor="w")
        ttk.Label(
            header,
            text="Генератор случайных цитат с историей, фильтрами и сохранением в JSON",
            style="Subheader.TLabel",
        ).pack(anchor="w", pady=(4, 0))

        top = ttk.Frame(outer)
        top.pack(fill="both", expand=False)

        quote_card = ttk.Frame(top, style="Card.TFrame", padding=18)
        quote_card.pack(side="left", fill="both", expand=True, padx=(0, 12))

        ttk.Label(quote_card, text="Текущая цитата", style="CardTitle.TLabel").pack(anchor="center")
        ttk.Label(quote_card, textvariable=self.current_quote, style="Quote.TLabel").pack(fill="both", expand=True, pady=24)
        ttk.Label(quote_card, textvariable=self.status_text, style="Meta.TLabel").pack(anchor="center", pady=(0, 8))

        controls = ttk.Frame(top, style="Card.TFrame", padding=18)
        controls.pack(side="right", fill="y", padx=(12, 0))

        ttk.Label(controls, text="Фильтры", style="CardTitle.TLabel").pack(anchor="w")
        ttk.Label(controls, text="Автор").pack(anchor="w", pady=(14, 4))
        self.author_combo = ttk.Combobox(controls, textvariable=self.author_filter, state="readonly", width=28)
        self.author_combo.pack(fill="x")

        ttk.Label(controls, text="Тема").pack(anchor="w", pady=(12, 4))
        self.theme_combo = ttk.Combobox(controls, textvariable=self.theme_filter, state="readonly", width=28)
        self.theme_combo.pack(fill="x")

        ttk.Button(controls, text="Применить фильтры", command=self.refresh_history).pack(fill="x", pady=(16, 8))
        ttk.Button(controls, text="Сбросить фильтры", command=self.reset_filters).pack(fill="x")
        ttk.Button(controls, text="Сгенерировать цитату", style="Accent.TButton", command=self.generate_quote).pack(fill="x", pady=(18, 0))

        bottom = ttk.Frame(outer)
        bottom.pack(fill="both", expand=True, pady=(14, 0))

        add_card = ttk.Frame(bottom, style="Card.TFrame", padding=18)
        add_card.pack(side="left", fill="both", expand=False, padx=(0, 12))

        ttk.Label(add_card, text="Добавить новую цитату", style="CardTitle.TLabel").pack(anchor="w")

        ttk.Label(add_card, text="Текст").pack(anchor="w", pady=(12, 4))
        self.text_entry = tk.Text(add_card, height=4, width=36, wrap="word", font=("Segoe UI", 10))
        self.text_entry.pack(fill="x")

        ttk.Label(add_card, text="Автор").pack(anchor="w", pady=(10, 4))
        self.new_author_entry = ttk.Entry(add_card)
        self.new_author_entry.pack(fill="x")

        ttk.Label(add_card, text="Тема").pack(anchor="w", pady=(10, 4))
        self.new_theme_entry = ttk.Entry(add_card)
        self.new_theme_entry.pack(fill="x")

        ttk.Button(add_card, text="Добавить цитату", command=self.add_quote).pack(fill="x", pady=(16, 0))

        history_card = ttk.Frame(bottom, style="Card.TFrame", padding=18)
        history_card.pack(side="right", fill="both", expand=True, padx=(12, 0))

        ttk.Label(history_card, text="История", style="CardTitle.TLabel").pack(anchor="w")
        self.history_list = tk.Listbox(
            history_card,
            height=12,
            font=("Segoe UI", 10),
            activestyle="none",
            relief="flat",
            highlightthickness=0,
            selectbackground="#d7e7e6",
        )
        self.history_list.pack(fill="both", expand=True, pady=(12, 0))

        scrollbar = ttk.Scrollbar(history_card, orient="vertical", command=self.history_list.yview)
        scrollbar.place(relx=1.0, rely=0.12, relheight=0.82, anchor="ne")
        self.history_list.configure(yscrollcommand=scrollbar.set)

    def refresh_filter_values(self) -> None:
        current_author = self.author_filter.get()
        current_theme = self.theme_filter.get()
        authors = sorted({quote.author for quote in self.quotes})
        themes = sorted({quote.theme for quote in self.quotes})
        self.author_combo["values"] = ["Все"] + authors
        self.theme_combo["values"] = ["Все"] + themes
        self.author_filter.set(current_author if current_author in self.author_combo["values"] else "Все")
        self.theme_filter.set(current_theme if current_theme in self.theme_combo["values"] else "Все")

    def reset_filters(self) -> None:
        self.author_filter.set("Все")
        self.theme_filter.set("Все")
        self.refresh_history()

    def quote_matches_filters(self, quote: Quote) -> bool:
        author = self.author_filter.get()
        theme = self.theme_filter.get()
        if author != "Все" and quote.author != author:
            return False
        if theme != "Все" and quote.theme != theme:
            return False
        return True

    def available_quotes(self) -> list[Quote]:
        return [quote for quote in self.quotes if self.quote_matches_filters(quote)]

    def generate_quote(self) -> None:
        pool = self.available_quotes()
        if not pool:
            messagebox.showinfo("Нет цитат", "Для выбранных фильтров нет подходящих цитат.")
            return

        quote = random.choice(pool)
        generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.current_quote.set(f"\"{quote.text}\"\n\n— {quote.author} | {quote.theme}")
        self.status_text.set(f"Сгенерировано: {generated_at}")

        self.history.append(
            {
                "text": quote.text,
                "author": quote.author,
                "theme": quote.theme,
                "generated_at": generated_at,
            }
        )
        self.save_data()
        self.refresh_history()

    def add_quote(self) -> None:
        text = self.text_entry.get("1.0", "end").strip()
        author = self.new_author_entry.get().strip()
        theme = self.new_theme_entry.get().strip()

        if not text or not author or not theme:
            messagebox.showwarning("Некорректный ввод", "Все поля должны быть заполнены. Пустые строки недопустимы.")
            return

        new_quote = Quote(text=text, author=author, theme=theme)
        self.custom_quotes.append(new_quote)
        self.quotes.append(new_quote)
        self.refresh_filter_values()
        self.save_data()

        self.text_entry.delete("1.0", "end")
        self.new_author_entry.delete(0, "end")
        self.new_theme_entry.delete(0, "end")
        self.status_text.set("Новая цитата добавлена.")
        messagebox.showinfo("Готово", "Цитата добавлена в список.")

    def refresh_history(self) -> None:
        self.history_list.delete(0, "end")
        author = self.author_filter.get()
        theme = self.theme_filter.get()

        for entry in reversed(self.history):
            if author != "Все" and entry["author"] != author:
                continue
            if theme != "Все" and entry["theme"] != theme:
                continue
            line = f"{entry['generated_at']} | {entry['author']} | {entry['theme']} | {entry['text']}"
            self.history_list.insert("end", line)

        if self.history_list.size() == 0:
            self.history_list.insert("end", "История пуста.")

    def save_data(self) -> None:
        try:
            self.storage.save(self.custom_quotes, self.history)
        except OSError as exc:
            messagebox.showerror("Ошибка сохранения", f"Не удалось сохранить данные: {exc}")


def main() -> None:
    root = tk.Tk()
    QuoteGeneratorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
