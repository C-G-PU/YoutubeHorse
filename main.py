import sys
import os
import socket
import time
import json
import urllib.request

try:
    import customtkinter as ctk
except Exception:
    sys.exit(1)

from auth_browser import start_youtube_auth, get_cookies_path

try:
    import pywinstyles
except ImportError:
    pywinstyles = None

from tkinter import filedialog, messagebox
import tkinter as tk
from PIL import Image, ImageTk
import yt_dlp
import threading
import re
import math


# ══════════════════════════════════════════
# ЛОКАЛИЗАЦИЯ
# ══════════════════════════════════════════
LANG = {"code": "ru"}

STR = {
    "ru": {
        "title": "🐴 YouTube FastHorse",
        "subtitle": "Скачивай видео и плейлисты",
        "theme_label": "Тема:", "lang_label": "Язык:", "fmt_label": "Формат:",
        "dns_label": "DNS:", "proxy_label": "Прокси:", "url_label": "Ссылка:",
        "url_ph": "Вставьте ссылку или перетащите сюда",
        "paste_btn": "📋 Вставить", "folder_label": "Папка:", "folder_btn": "📁 Выбрать",
        "qual_label": "Качество:", "dl_btn": "⬇  Скачать", "cancel_btn": "✕ Отмена",
        "log_label": "Лог:", "waiting": "Ожидание...", "done": "Завершено!",
        "error_label": "Ошибка!", "prepare": "Подготовка...",
        "get_info": "Получение информации...",
        "playlist": "Плейлист:", "total": "Всего:", "video": "Видео:",
        "start_dl": "Начало скачивания...", "dl_process": "Скачивание...",
        "finished": "Готово!", "err": "Ошибка: ",
        "no_url": "Вставьте ссылку на видео или плейлист!",
        "no_folder": "Выбранная папка не существует!",
        "dl_not_done": "Видео всё ещё скачивается. Закрыть?",
        "sure_close": "Загрузка не завершена", "dl_done_msg": "Скачивание завершено!",
        "cancel_msg": "Отменить скачивание?", "cancel_title": "Отмена",
        "warn_title": "Предупреждение", "err_title": "Ошибка", "info_title": "Готово",
        "copy_btn": "📋 Скопировать",
        "gpu_label": "Ускорение:",
        "gpu_options": ["Нет (CPU)", "NVIDIA (NVENC)", "AMD (AMF)", "Intel (QSV)"],
        "gpu_keys": ["cpu", "nvenc", "amf", "qsv"],
        "cookies_label": "Куки:",
        "cookies_options": ["Свой аккаунт", "Файл...", "Нет", "chrome", "firefox", "edge", "opera", "operagx", "yandex", "vivaldi", "brave", "librewolf", "safari", "samsung"],
        "method_label": "Метод:",
        "method_options": ["Стандартный", "Альт 1 (MP4/M4A)", "Альт 2 (Универсал)", "Макс. совместимость"],
        "size_info": "📦 {size}", "total_size": "📦 Общий: {size}",
        "queue_title": "📋 Очередь ({count})",
        "status_waiting": "⏳ Ожидание",
        "status_downloading": "⬇️ Загрузка...",
        "status_done": "✅ Готово",
        "status_error": "❌ Ошибка",
        "checking": "🔄 Проверка соединения...",
        "dns_ok": "✅ DNS: {domain} → {ip} ({server})",
        "dns_fail": "❌ DNS не определил {domain}",
        "tcp_ok": "✅ TCP-соединение: OK",
        "tcp_fail": "❌ TCP-соединение блокируется",
        "zapret_hint": "💡 Запустите Zapret от Администратора",
        "auth_hint": "💡 YouTube блокирует загрузку. Установите в браузере расширение 'Get cookies.txt LOCALLY', скачайте файл на странице с видео и выберите его в пункте 'Файл...'.",
    },
    "en": {
        "title": "🐴 YouTube FastHorse", "subtitle": "Download videos and playlists",
        "theme_label": "Theme:", "lang_label": "Language:", "fmt_label": "Format:",
        "dns_label": "DNS:", "proxy_label": "Proxy:", "url_label": "URL:",
        "url_ph": "Paste URL or drop a text file here",
        "paste_btn": "📋 Paste", "folder_label": "Folder:", "folder_btn": "📁 Browse",
        "qual_label": "Quality:", "dl_btn": "⬇  Download", "cancel_btn": "✕ Cancel",
        "log_label": "Log:", "waiting": "Waiting...", "done": "Done!",
        "error_label": "Error!", "prepare": "Preparing...",
        "get_info": "Getting info...",
        "playlist": "Playlist:", "total": "Total:", "video": "Video:",
        "start_dl": "Starting download...", "dl_process": "Downloading...",
        "finished": "Finished!", "err": "Error: ",
        "no_url": "Paste a video or playlist URL!",
        "no_folder": "Selected folder does not exist!",
        "dl_not_done": "Download in progress. Close?",
        "sure_close": "Download in progress", "dl_done_msg": "Download completed!",
        "cancel_msg": "Cancel download?", "cancel_title": "Cancel",
        "warn_title": "Warning", "err_title": "Error", "info_title": "Done",
        "copy_btn": "📋 Copy",
        "gpu_label": "Acceleration:",
        "gpu_options": ["None (CPU)", "NVIDIA (NVENC)", "AMD (AMF)", "Intel (QSV)"],
        "gpu_keys": ["cpu", "nvenc", "amf", "qsv"],
        "cookies_label": "Cookies:",
        "cookies_options": ["My account", "File...", "None", "chrome", "firefox", "edge", "opera", "operagx", "yandex", "vivaldi", "brave", "librewolf", "safari", "samsung"],
        "method_label": "Method:",
        "method_options": ["Standard", "Alt 1 (MP4/M4A)", "Alt 2 (Universal)", "Max Compatibility"],
        "size_info": "📦 {size}", "total_size": "📦 Total: {size}",
        "queue_title": "📋 Queue ({count})",
        "status_waiting": "⏳ Waiting",
        "status_downloading": "⬇️ Downloading...",
        "status_done": "✅ Done",
        "status_error": "❌ Error",
        "checking": "🔄 Checking connection...",
        "dns_ok": "✅ DNS: {domain} → {ip} ({server})",
        "dns_fail": "❌ DNS failed to resolve {domain}",
        "tcp_ok": "✅ TCP connection: OK",
        "tcp_fail": "❌ TCP connection blocked",
        "zapret_hint": "💡 Run Zapret as Administrator",
        "auth_hint": "💡 YouTube is blocking the download. Install 'Get cookies.txt LOCALLY' browser extension, download the cookies file on the video page, and select it via 'File...'.",
    },
}


def S(key):
    return STR.get(LANG["code"], STR["ru"]).get(key, key)


QUALITY_OPTIONS = {
    "ru": ["Best (max resolution)", "2160p (4K)", "1440p", "1080p", "720p", "480p", "360p", "Audio only (mp3)"],
    "en": ["Best (max resolution)", "2160p (4K)", "1440p", "1080p", "720p", "480p", "360p", "Audio only (mp3)"],
}


# ══════════════════════════════════════════
# ТЕМЫ (С эффектом стекла)
# ══════════════════════════════════════════
THEMES = {
    "Тёмная": {"bg": "#111318", "bg_frame": "#1a1d24", "bg_card": "#21252d", "bg_input": "#14171c",
               "accent": "#3b8ed0", "accent_hov": "#4ca3e0", "green": "#2ea64f", "green_hov": "#3fb95a",
               "text": "#ffffff", "text_dim": "#a0aab5", "border": "#2d323c",
               "circle_bg": "#21252d", "circle_fill": "#3b8ed0", "bar_bg": "#21252d", "bar_fg": "#3b8ed0",
               "q_bg_wait": "#21252d", "q_bg_dl": "#3b8ed0", "q_bg_done": "#2ea64f", "q_bg_err": "#dc2626"},
    "Светлая": {"bg": "#e6eaf0", "bg_frame": "#ffffff", "bg_card": "#f0f3f7", "bg_input": "#ffffff",
                "accent": "#3b8ed0", "accent_hov": "#2e7dbd", "green": "#2ea64f", "green_hov": "#289444",
                "text": "#111827", "text_dim": "#6b7280", "border": "#d1d5db",
                "circle_bg": "#e5e7eb", "circle_fill": "#3b8ed0", "bar_bg": "#e5e7eb", "bar_fg": "#3b8ed0",
                "q_bg_wait": "#f0f3f7", "q_bg_dl": "#3b8ed0", "q_bg_done": "#2ea64f", "q_bg_err": "#dc2626"},
    "Cyberpunk": {"bg": "#09090b", "bg_frame": "#18181b", "bg_card": "#1f1f2e", "bg_input": "#111116",
                   "accent": "#facc15", "accent_hov": "#eab308", "green": "#22c55e", "green_hov": "#16a34a",
                   "text": "#ffffff", "text_dim": "#a1a1aa", "border": "#3f3f46",
                   "circle_bg": "#1f1f2e", "circle_fill": "#facc15", "bar_bg": "#1f1f2e", "bar_fg": "#facc15",
                   "q_bg_wait": "#1f1f2e", "q_bg_dl": "#facc15", "q_bg_done": "#22c55e", "q_bg_err": "#ef4444"},
    "Neon": {"bg": "#0f0518", "bg_frame": "#1a0b2e", "bg_card": "#2d1b4e", "bg_input": "#140727",
                "accent": "#06b6d4", "accent_hov": "#0891b2", "green": "#d946ef", "green_hov": "#c026d3",
                "text": "#ffffff", "text_dim": "#c4b5fd", "border": "#4c1d95",
                "circle_bg": "#2d1b4e", "circle_fill": "#06b6d4", "bar_bg": "#2d1b4e", "bar_fg": "#06b6d4",
                "q_bg_wait": "#2d1b4e", "q_bg_dl": "#06b6d4", "q_bg_done": "#d946ef", "q_bg_err": "#f43f5e"},
    "Ocean": {"bg": "#081c15", "bg_frame": "#0f2e24", "bg_card": "#1b4332", "bg_input": "#0b241c",
                "accent": "#2dd4bf", "accent_hov": "#14b8a6", "green": "#4ade80", "green_hov": "#22c55e",
                "text": "#ffffff", "text_dim": "#99f6e4", "border": "#2d6a4f",
                "circle_bg": "#1b4332", "circle_fill": "#2dd4bf", "bar_bg": "#1b4332", "bar_fg": "#2dd4bf",
                "q_bg_wait": "#1b4332", "q_bg_dl": "#2dd4bf", "q_bg_done": "#4ade80", "q_bg_err": "#ef4444"},
    "Dracula": {"bg": "#282a36", "bg_frame": "#313444", "bg_card": "#44475a", "bg_input": "#21222c",
                "accent": "#bd93f9", "accent_hov": "#ff79c6", "green": "#50fa7b", "green_hov": "#5af78e",
                "text": "#f8f8f2", "text_dim": "#6272a4", "border": "#6272a4",
                "circle_bg": "#44475a", "circle_fill": "#bd93f9", "bar_bg": "#44475a", "bar_fg": "#bd93f9",
                "q_bg_wait": "#44475a", "q_bg_dl": "#bd93f9", "q_bg_done": "#50fa7b", "q_bg_err": "#ff5555"},
}


def get_theme(name="Тёмная"):
    return THEMES.get(name, THEMES["Тёмная"])


# ══════════════════════════════════════════
# ВИДЖЕТ ОЧЕРЕДИ (одно видео)
# ══════════════════════════════════════════
class QueueItem(ctk.CTkFrame):
    """Элемент очереди скачивания плейлиста."""
    def __init__(self, master, idx, total, title, theme_name="Тёмная", thumbnail_url="", skip_callback=None, **kwargs):
        t = get_theme(theme_name)
        super().__init__(master, fg_color=t["q_bg_wait"], corner_radius=8, **kwargs)

        self.idx = idx
        self.total = total
        self.theme_name = theme_name
        self.status = "waiting"  # waiting | downloading | done | error | skipped
        self._skip_callback = skip_callback

        # Главный контейнер: превью + инфо + кнопки
        main = ctk.CTkFrame(self, fg_color="transparent")
        main.pack(fill="x", padx=6, pady=4)

        # Превью (168x94)
        self.thumb_canvas = tk.Canvas(main, width=168, height=94, bg=t["q_bg_wait"],
                                       highlightthickness=0, borderwidth=0)
        self.thumb_canvas.pack(side="left", padx=(0, 8))
        self._thumb_url = thumbnail_url

        # Инфо (название + статус)
        info = ctk.CTkFrame(main, fg_color="transparent")
        info.pack(side="left", fill="x", expand=True)

        self.title_label = ctk.CTkLabel(info, text=title[:60],
                                         font=ctk.CTkFont(size=11, weight="bold"),
                                         text_color=t["text"], anchor="w", wraplength=200)
        self.title_label.pack(anchor="w")

        self.status_label = ctk.CTkLabel(info, text=f"[{idx}/{total}]",
                                          font=ctk.CTkFont(size=10),
                                          text_color=t["text_dim"], anchor="w")
        self.status_label.pack(anchor="w", pady=(2, 0))

        # Кнопка пропуска
        self.skip_btn = ctk.CTkButton(main, text="⏭", command=self._do_skip,
                                       width=36, height=36, corner_radius=6,
                                       fg_color=t.get("accent", "#3b8ed0"),
                                       hover_color="#b91c1c",
                                       text_color="#fff", font=ctk.CTkFont(size=16, weight="bold"))
        self.skip_btn.pack(side="right", padx=(0, 4))

    def _do_skip(self):
        if self._skip_callback and self.status in ("waiting", "error", "downloading"):
            self.status = "skipped"
            self.set_status("skipped")
            self._skip_callback(self.idx)

    def set_status(self, status, size_str=""):
        self.status = status
        t = get_theme(self.theme_name)
        if status == "waiting":
            self.color_bar_color = t["q_bg_wait"]
            self.status_label.configure(text=f"[{self.idx}/{self.total}]", text_color=t["text_dim"])
            self.configure(fg_color=t["q_bg_wait"])
            self.thumb_canvas.configure(bg=t["q_bg_wait"])
            self.skip_btn.configure(state="normal", fg_color=t.get("accent", "#3b8ed0"))
        elif status == "downloading":
            self.status_label.configure(text=f"[{self.idx}/{self.total}] ⬇️", text_color=t["q_bg_dl"])
            self.configure(fg_color=t["q_bg_dl"][:7] + "20")
            self.skip_btn.configure(state="normal", fg_color="#eab308", hover_color="#ca8a04")
        elif status == "done":
            txt = f"[{self.idx}/{self.total}] ✅ {size_str}" if size_str else f"[{self.idx}/{self.total}] ✅"
            self.status_label.configure(text=txt, text_color=t["q_bg_done"])
            self.configure(fg_color=t["q_bg_done"][:7] + "15")
            self.skip_btn.configure(state="disabled")
        elif status == "error":
            self.status_label.configure(text=f"[{self.idx}/{self.total}] ❌", text_color=t["q_bg_err"])
            self.configure(fg_color=t["q_bg_err"][:7] + "15")
            self.skip_btn.configure(state="normal", fg_color="#666")
        elif status == "skipped":
            self.status_label.configure(text=f"[{self.idx}/{self.total}] ⏭ Пропущено", text_color=t["text_dim"])
            self.configure(fg_color=t["bg_frame"])
            self.skip_btn.configure(state="disabled")

    @property
    def color_bar_color(self):
        return getattr(self, "_color_bar_color", "#3b8ed0")

    @color_bar_color.setter
    def color_bar_color(self, val):
        self._color_bar_color = val
        # Обновляем полоску если она есть
        pass


# ══════════════════════════════════════════
# КРУГОВОЙ ПРОГРЕСС
# ══════════════════════════════════════════
class CircularProgress(tk.Canvas):
    def __init__(self, master, size=72, width=6, **kwargs):
        super().__init__(master, width=size, height=size,
                         highlightthickness=0, borderwidth=0,
                         bg=get_theme()["circle_bg"], **kwargs)
        self.size = size
        self.width = width
        self._cur = 0
        self._tot = 0

    def set_progress(self, current, total):
        self._cur, self._tot = current, total
        self.delete("all")
        t = get_theme()
        cx = cy = self.size // 2
        r = self.size // 2 - self.width
        self.configure(bg=t["circle_bg"])
        if total <= 0:
            self.create_oval(cx - r, cy - r, cx + r, cy + r,
                             outline=t["circle_bg"], width=self.width)
            self.create_text(cx, cy, text="🐴", font=("Segoe UI Emoji", 20), fill=t["text_dim"])
            return
        pct = current / total
        self.create_oval(cx - r, cy - r, cx + r, cy + r,
                         outline=t["circle_bg"], width=self.width)
        if pct > 0.005:
            angle = pct * 360
            self.create_arc(cx - r, cy - r, cx + r, cy + r,
                            start=-90, extent=angle, style=tk.ARC,
                            outline=t["circle_fill"], width=self.width)
            end_rad = math.radians(-90 + angle)
            dx = cx + r * math.cos(end_rad)
            dy = cy + r * math.sin(end_rad)
            self.create_oval(dx - 4, dy - 4, dx + 4, dy + 4,
                             fill=t["circle_fill"], outline="")
        self.create_text(cx, cy - 4, text=f"{int(pct * 100)}%",
                         font=("Consolas", 12, "bold"), fill=t["circle_fill"])
        self.create_text(cx, cy + 14, text=f"{current}/{total}",
                         font=("Consolas", 9), fill=t["text_dim"])

    def reset(self):
        self._cur = self._tot = 0
        self.delete("all")
        t = get_theme()
        cx = cy = self.size // 2
        r = self.size // 2 - self.width
        self.configure(bg=t["circle_bg"])
        self.create_oval(cx - r, cy - r, cx + r, cy + r,
                         outline=t["circle_bg"], width=self.width)
        self.create_text(cx, cy, text="🐴", font=("Segoe UI Emoji", 20), fill=t["text_dim"])

    def update_theme(self):
        self.set_progress(self._cur, self._tot)


# ══════════════════════════════════════════
# ГЛАВНОЕ ПРИЛОЖЕНИЕ
# ══════════════════════════════════════════
class YouTubeDownloaderApp(ctk.CTk):

    def __init__(self):
        super().__init__()
        self._theme_name = "Тёмная"
        self._cancel_download = False
        self._last_error = ""
        self._queue_items = []  # Список QueueItem виджетов
        self._configure_window()
        self._create_variables()
        self._load_settings()
        self._create_ui()
        self._setup_hotkeys()
        self._trace_variables()

    def _trace_variables(self):
        def _save(*args):
            self._save_settings()
        self.theme_var.trace_add('write', _save)
        self.lang_var.trace_add('write', _save)
        self.format_var.trace_add('write', _save)
        self.folder_var.trace_add('write', _save)
        self.quality_var.trace_add('write', _save)
        self.method_var.trace_add('write', _save)
        self.gpu_var.trace_add('write', _save)
        self.cookies_var.trace_add('write', _save)
        self.proxy_var.trace_add('write', _save)

    def _get_settings_path(self):
        import os
        return os.path.join(os.path.expanduser("~"), ".yt_fasthorse_config.json")

    def _save_settings(self):
        try:
            settings = {
                "theme": self.theme_var.get(),
                "lang": self.lang_var.get(),
                "format": self.format_var.get(),
                "folder": self.folder_var.get(),
                "quality": self.quality_var.get(),
                "method": self.method_var.get(),
                "gpu": self.gpu_var.get(),
                "cookies": self.cookies_var.get(),
                "proxy": self.proxy_var.get()
            }
            with open(self._get_settings_path(), "w", encoding="utf-8") as f:
                json.dump(settings, f, ensure_ascii=False, indent=4)
        except Exception as e:
            print(f"Error saving settings: {e}")

    def _load_settings(self):
        try:
            path = self._get_settings_path()
            import os
            import json
            if os.path.exists(path):
                with open(path, "r", encoding="utf-8") as f:
                    settings = json.load(f)

                if "theme" in settings:
                    self._theme_name = settings["theme"]

                if "lang" in settings:
                    LANG["code"] = "en" if settings["lang"] == "English" else "ru"
                    self.lang_var = ctk.StringVar(value=settings["lang"])
                else:
                    self.lang_var = ctk.StringVar(value="Русский" if LANG["code"] == "ru" else "English")

                self.theme_var = ctk.StringVar(value=self._theme_name)

                if "format" in settings: self.format_var.set(settings["format"])
                if "folder" in settings and os.path.isdir(settings["folder"]): self.folder_var.set(settings["folder"])
                if "quality" in settings: self.quality_var.set(settings["quality"])
                if "method" in settings: self.method_var.set(settings["method"])
                if "gpu" in settings: self.gpu_var.set(settings["gpu"])
                if "cookies" in settings: self.cookies_var.set(settings["cookies"])
                if "proxy" in settings: self.proxy_var.set(settings["proxy"])
            else:
                self.theme_var = ctk.StringVar(value=self._theme_name)
                self.lang_var = ctk.StringVar(value="Русский" if LANG["code"] == "ru" else "English")
        except Exception as e:
            print(f"Error loading settings: {e}")
            self.theme_var = ctk.StringVar(value=self._theme_name)
            self.lang_var = ctk.StringVar(value="Русский" if LANG["code"] == "ru" else "English")

    def _configure_window(self):
        self.title(S("title"))
        self.geometry("1200x780")
        self.minsize(950, 650)
        self.resizable(True, True)
        self.overrideredirect(False)

        icon_path = self._resource_path("horse_icon.ico")
        if os.path.isfile(icon_path):
            try:
                self.iconbitmap(icon_path)
            except Exception:
                pass
        w, h = 1100, 760
        x = (self.winfo_screenwidth() - w) // 2
        y = (self.winfo_screenheight() - h) // 2
        self.geometry(f"{w}x{h}+{x}+{y}")

        if pywinstyles and os.name == 'nt':
            try:
                t = get_theme(self._theme_name)
                is_dark = "bg" in t and (t["bg"].startswith("#1") or t["bg"].startswith("#2") or t["bg"].startswith("#0"))
                style_name = "mica" if is_dark else "aero"
                pywinstyles.apply_style(self, style_name)

                # Применяем цвет заголовка и прозрачность
                pywinstyles.change_header_color(self, color=t["bg"])
                try:
                    pywinstyles.change_color(self, self.cget("bg"))
                except Exception:
                    pass
            except Exception:
                pass

        base = self._resource_path("")
        ff = os.path.join(base, "ffmpeg.exe")
        if os.path.isfile(ff):
            os.environ["PATH"] = base + os.pathsep + os.environ.get("PATH", "")
            os.environ["YTDL_FFMPEG_LOCATION"] = ff

    @staticmethod
    def _resource_path(name):
        if getattr(sys, 'frozen', False):
            base = sys._MEIPASS if hasattr(sys, '_MEIPASS') else os.path.dirname(sys.executable)
        else:
            base = os.path.dirname(os.path.abspath(__file__))
        return os.path.join(base, name)

    def _create_variables(self):
        self.url_var = ctk.StringVar()
        self.folder_var = ctk.StringVar(value=os.path.join(os.path.expanduser("~"), "Downloads"))
        self.quality_var = ctk.StringVar(value="Best (max resolution)")
        self.method_var = ctk.StringVar(value="Стандартный")
        self.format_var = ctk.StringVar(value="mp4")
        self.gpu_var = ctk.StringVar(value="Нет (CPU)")
        self.cookies_var = ctk.StringVar(value="Нет")
        self.proxy_var = ctk.StringVar(value="")
        self.is_downloading = False
        self._is_paused = False
        self._total_bytes = 0

    def _setup_hotkeys(self):
        self.bind_all("<Control-v>", self._global_paste)
        self.bind_all("<Control-V>", self._global_paste)
        self.bind_all("<Control-c>", self._global_copy)
        self.bind_all("<Control-C>", self._global_copy)
        self.bind_all("<Control-a>", self._global_select_all)
        self.bind_all("<Control-A>", self._global_select_all)

    def _get_focused_entry(self):
        f = self.focus_get()
        w = f
        while w is not None:
            if isinstance(w, ctk.CTkEntry):
                return w
            try:
                w = w.master
            except Exception:
                break
        if isinstance(f, tk.Entry):
            return f
        return None

    def _global_paste(self, event=None):
        entry = self._get_focused_entry()
        if not entry:
            return
        try:
            text = self.clipboard_get()
            if text:
                if isinstance(entry, ctk.CTkEntry):
                    entry.delete(0, "end")
                    entry.insert(0, text)
                else:
                    try:
                        entry.delete("sel.first", "sel.last")
                    except tk.TclError:
                        pass
                    entry.insert("insert", text)
        except Exception:
            pass
        return "break"

    def _global_copy(self, event=None):
        entry = self._get_focused_entry()
        if not entry:
            return
        try:
            if isinstance(entry, ctk.CTkEntry):
                sel = entry.select_range()
                if sel and sel[0] != sel[1]:
                    text = entry.get()[sel[0]:sel[1]]
                    self.clipboard_clear()
                    self.clipboard_append(text)
            else:
                text = entry.selection_get()
                self.clipboard_clear()
                self.clipboard_append(text)
        except Exception:
            pass

    def _global_select_all(self, event=None):
        entry = self._get_focused_entry()
        if not entry:
            return
        try:
            if isinstance(entry, ctk.CTkEntry):
                entry.select_range(0, "end")
            else:
                entry.tag_add("sel", "1.0", "end")
        except Exception:
            pass

    def try_close(self):
        if self.is_downloading:
            if messagebox.askyesno(S("sure_close"), S("dl_not_done"), icon="warning"):
                self.destroy()
        else:
            self.destroy()

    def _on_closing(self):
        self.try_close()

    # ─── UI ───
    def _create_ui(self):
        t = get_theme(self._theme_name)

        # ── ЛЕВАЯ ЧАСТЬ (настройки) ──
        left_panel = ctk.CTkFrame(self, fg_color=t["bg"], corner_radius=0)
        left_panel.pack(side="left", fill="both", expand=True, padx=(16, 8), pady=12)

        # Верхняя панель настроек (скроллируемая)
        settings_scroll = ctk.CTkScrollableFrame(left_panel, fg_color=t["bg"], corner_radius=0)
        settings_scroll.pack(fill="both", expand=True)

        ctk.CTkLabel(settings_scroll, text=S("title"),
                     font=ctk.CTkFont(size=22, weight="bold"),
                     text_color=t["text"]).pack(pady=(8, 2))
        ctk.CTkLabel(settings_scroll, text=S("subtitle"),
                     font=ctk.CTkFont(size=12),
                     text_color=t["text_dim"]).pack(pady=(0, 6))

        # ── Панель: тема · язык · формат ──
        top_bar = ctk.CTkFrame(settings_scroll, fg_color=t["bg_card"], corner_radius=8)
        top_bar.pack(fill="x", pady=(0, 8))

        row1 = ctk.CTkFrame(top_bar, fg_color="transparent")
        row1.pack(fill="x", pady=(4, 2))

        ctk.CTkLabel(row1, text=S("theme_label"), font=ctk.CTkFont(size=12),
                     text_color=t["text_dim"]).pack(side="left", padx=(10, 4))
        self.theme_cb = self._styled_cb(row1, values=["Тёмная", "Светлая", "Cyberpunk", "Neon", "Ocean", "Dracula"],
                                        variable=self.theme_var, state="readonly", width=115, height=28,
                                        font=ctk.CTkFont(size=11), command=self._on_theme_change)
        self.theme_cb.pack(side="left", padx=(0, 6))

        ctk.CTkLabel(row1, text="│", font=ctk.CTkFont(size=14), text_color=t["text_dim"]).pack(side="left", padx=2)
        ctk.CTkLabel(row1, text=S("lang_label"), font=ctk.CTkFont(size=12),
                     text_color=t["text_dim"]).pack(side="left", padx=(6, 4))
        self.lang_cb = self._styled_cb(row1, values=["English", "Русский"],
                                       variable=self.lang_var, state="readonly", width=85, height=28,
                                       font=ctk.CTkFont(size=11), command=self._on_lang_change)
        self.lang_cb.pack(side="left", padx=(0, 6))

        ctk.CTkLabel(row1, text="│", font=ctk.CTkFont(size=14), text_color=t["text_dim"]).pack(side="left", padx=2)
        ctk.CTkLabel(row1, text=S("fmt_label"), font=ctk.CTkFont(size=12),
                     text_color=t["text_dim"]).pack(side="left", padx=(6, 4))
        self.format_cb = self._styled_cb(row1, values=["mp4", "mkv", "avi"],
                                         variable=self.format_var, state="readonly", width=75, height=28,
                                         font=ctk.CTkFont(size=11))
        self.format_cb.pack(side="left", padx=(0, 8))

        # Ряд 2: GPU · Cookies · Прокси
        row2 = ctk.CTkFrame(top_bar, fg_color="transparent")
        row2.pack(fill="x", pady=(2, 4))

        ctk.CTkLabel(row2, text=S("gpu_label"), font=ctk.CTkFont(size=11),
                     text_color=t["text_dim"]).pack(side="left", padx=(10, 3))
        self.gpu_cb = self._styled_cb(row2, values=S("gpu_options"),
                                       variable=self.gpu_var, state="readonly", width=105, height=28,
                                       font=ctk.CTkFont(size=10))
        self.gpu_cb.pack(side="left", padx=(0, 4))

        ctk.CTkLabel(row2, text=S("cookies_label"), font=ctk.CTkFont(size=11),
                     text_color=t["text_dim"]).pack(side="left", padx=(4, 3))
        cookies_values = S("cookies_options").copy()
        current_cookies = self.cookies_var.get()
        if current_cookies.startswith("Файл: ") or current_cookies.startswith("File: "):
            if current_cookies not in cookies_values:
                cookies_values.insert(1, current_cookies)

        self.cookies_cb = self._styled_cb(row2, values=cookies_values,
                                       variable=self.cookies_var, state="readonly", width=120, height=28,
                                       font=ctk.CTkFont(size=10), command=self._on_cookies_change)
        self.cookies_cb.pack(side="left", padx=(0, 4))

        self.auth_btn = ctk.CTkButton(row2, text="Войти" if LANG["code"] == "ru" else "Log in",
                                       command=self._start_browser_auth,
                                       width=60, height=28, font=ctk.CTkFont(size=10, weight="bold"),
                                       fg_color="#dc2626", hover_color="#b91c1c",
                                       text_color="#fff", corner_radius=6)
        self.auth_btn.pack(side="left", padx=(0, 4))

        ctk.CTkLabel(row2, text=S("method_label"), font=ctk.CTkFont(size=11),
                     text_color=t["text_dim"]).pack(side="left", padx=(4, 3))
        self.method_cb = self._styled_cb(row2, values=S("method_options"),
                                       variable=self.method_var, state="readonly", width=125, height=28,
                                       font=ctk.CTkFont(size=10))
        self.method_cb.pack(side="left", padx=(0, 4))

        ctk.CTkLabel(row2, text=S("proxy_label"), font=ctk.CTkFont(size=11),
                     text_color=t["text_dim"]).pack(side="left", padx=(0, 3))
        self.proxy_entry = ctk.CTkEntry(row2, textvariable=self.proxy_var,
                                         placeholder_text="127.0.0.1:8080",
                                         width=115, height=28, font=ctk.CTkFont(size=10),
                                         fg_color=t["bg_input"], border_color=t["border"],
                                         border_width=1, corner_radius=6)
        self.proxy_entry.pack(side="left", padx=(0, 8))

        # URL
        url_box = ctk.CTkFrame(settings_scroll, fg_color=t["bg_card"], corner_radius=8)
        url_box.pack(fill="x", pady=(0, 8))
        ctk.CTkLabel(url_box, text=S("url_label"), font=ctk.CTkFont(size=12, weight="bold"),
                     text_color=t["text"]).pack(anchor="w", padx=12, pady=(8, 0))
        url_inner = ctk.CTkFrame(url_box, fg_color="transparent")
        url_inner.pack(fill="x", padx=12, pady=4)
        self.url_entry = ctk.CTkEntry(url_inner, textvariable=self.url_var,
                                       placeholder_text=S("url_ph"), height=36,
                                       font=ctk.CTkFont(size=12), fg_color=t["bg_input"],
                                       border_color=t["border"], border_width=1, corner_radius=6)
        self.url_entry.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self._std_btn(url_inner, S("paste_btn"), self._do_paste, w=85).pack(side="right")

        # Папка
        folder_box = ctk.CTkFrame(settings_scroll, fg_color=t["bg_card"], corner_radius=8)
        folder_box.pack(fill="x", pady=(0, 8))
        ctk.CTkLabel(folder_box, text=S("folder_label"), font=ctk.CTkFont(size=12, weight="bold"),
                     text_color=t["text"]).pack(anchor="w", padx=12, pady=(8, 0))
        folder_inner = ctk.CTkFrame(folder_box, fg_color="transparent")
        folder_inner.pack(fill="x", padx=12, pady=4)
        ctk.CTkLabel(folder_inner, textvariable=self.folder_var, font=ctk.CTkFont(size=10),
                     text_color=t["text_dim"], anchor="w").pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.folder_button = self._std_btn(folder_inner, S("folder_btn"), self._select_folder, w=100,
                                           fg=t.get("accent", "#3b8ed0"),
                                           hov=t.get("accent_hov", "#4ca3e0"))
        self.folder_button.pack(side="right")

        # Качество
        qual_box = ctk.CTkFrame(settings_scroll, fg_color=t["bg_card"], corner_radius=8)
        qual_box.pack(fill="x", pady=(0, 8))
        ctk.CTkLabel(qual_box, text=S("qual_label"), font=ctk.CTkFont(size=12, weight="bold"),
                     text_color=t["text"]).pack(anchor="w", padx=12, pady=(8, 0))
        self.qual_cb = self._styled_cb(qual_box, values=QUALITY_OPTIONS.get(LANG["code"], QUALITY_OPTIONS["ru"]),
                                        variable=self.quality_var, state="readonly", height=32,
                                        font=ctk.CTkFont(size=12))
        self.qual_cb.pack(fill="x", padx=12, pady=4)

        # Кнопки
        btns_frame = ctk.CTkFrame(settings_scroll, fg_color="transparent")
        btns_frame.pack(fill="x", pady=(0, 8))

        self.download_button = ctk.CTkButton(btns_frame, text=S("dl_btn"), command=self._start_download,
                                              height=42, font=ctk.CTkFont(size=14, weight="bold"),
                                              fg_color=t.get("green", "#2ea64f"),
                                              hover_color=t.get("green_hov", "#3fb95a"),
                                              text_color="#fff", corner_radius=8)
        self.download_button.pack(side="left", fill="x", expand=True, padx=(0, 4))

        # Пробное подключение
        self.test_btn = ctk.CTkButton(btns_frame, text="🔄 Принудительно",
                                       command=self._test_connection,
                                       height=42, font=ctk.CTkFont(size=13, weight="bold"),
                                       fg_color="#2563eb", hover_color="#1d4ed8",
                                       text_color="#fff", corner_radius=8)
        self.test_btn.pack(side="left", fill="x", expand=True, padx=(0, 4))

        # Отмена — компактная
        self.cancel_button = ctk.CTkButton(btns_frame, text=S("cancel_btn"), command=self._cancel_dl,
                                            height=42, font=ctk.CTkFont(size=12, weight="bold"),
                                            fg_color="#dc2626", hover_color="#b91c1c",
                                            text_color="#fff", corner_radius=8, state="disabled",
                                            width=90)
        self.cancel_button.pack(side="right", padx=(4, 0))

        # Прогресс
        prog_box = ctk.CTkFrame(settings_scroll, fg_color=t["bg_card"], corner_radius=8)
        prog_box.pack(fill="x", pady=(0, 8))
        prog_inner = ctk.CTkFrame(prog_box, fg_color="transparent")
        prog_inner.pack(fill="x", padx=10, pady=6)
        self.circular_progress = CircularProgress(prog_inner, size=60, width=6)
        self.circular_progress.pack(side="left", padx=(0, 10))
        right_prog = ctk.CTkFrame(prog_inner, fg_color="transparent")
        right_prog.pack(side="left", fill="x", expand=True)
        self.progress_bar = ctk.CTkProgressBar(right_prog, height=10,
                                                fg_color=t.get("bar_bg", "#2a2d34"),
                                                progress_color=t.get("bar_fg", "#3b8ed0"))
        self.progress_bar.pack(fill="x", pady=(2, 4))
        self.progress_bar.set(0)
        self.progress_label = ctk.CTkLabel(right_prog, text=S("waiting"),
                                            font=ctk.CTkFont(size=11), text_color=t["text_dim"])
        self.progress_label.pack(anchor="w")

        # Лог
        log_box = ctk.CTkFrame(settings_scroll, fg_color=t["bg_card"], corner_radius=8)
        log_box.pack(fill="both", expand=True)
        log_header = ctk.CTkFrame(log_box, fg_color="transparent")
        log_header.pack(fill="x", padx=12, pady=(6, 0))
        ctk.CTkLabel(log_header, text=S("log_label"), font=ctk.CTkFont(size=12, weight="bold"),
                     text_color=t["text"]).pack(side="left")
        self.copy_log_btn = ctk.CTkButton(log_header, text=S("copy_btn"), command=self._copy_log,
                                           width=110, height=24, font=ctk.CTkFont(size=10),
                                           fg_color=t.get("accent", "#3b8ed0"),
                                           hover_color=t.get("accent_hov", "#4ca3e0"),
                                           text_color="#fff", corner_radius=4)
        self.copy_log_btn.pack(side="right")
        self.log_text = ctk.CTkTextbox(log_box, font=ctk.CTkFont(size=10, family="Consolas"),
                                        state="disabled", fg_color=t["bg_input"],
                                        border_color=t["border"], border_width=1, corner_radius=6)
        self.log_text.pack(fill="both", expand=True, padx=10, pady=4)

        # ── ПРАВАЯ ЧАСТЬ (очередь) ──
        right_panel = ctk.CTkFrame(self, fg_color=t["bg_card"], corner_radius=10, width=340)
        right_panel.pack(side="right", fill="y", padx=(8, 16), pady=12)
        right_panel.pack_propagate(False)

        ctk.CTkLabel(right_panel, text=S("queue_title").format(count=0),
                     font=ctk.CTkFont(size=16, weight="bold"),
                     text_color=t["text"]).pack(pady=(12, 6))

        self.queue_scroll = ctk.CTkScrollableFrame(right_panel, fg_color="transparent", corner_radius=0)
        self.queue_scroll.pack(fill="both", expand=True, padx=8, pady=(0, 12))

        self.queue_label = ctk.CTkLabel(right_panel, text="Ожидание ссылки...",
                                         font=ctk.CTkFont(size=12),
                                         text_color=t["text_dim"])
        self.queue_label.pack(pady=20)

        self.protocol("WM_DELETE_WINDOW", self._on_closing)

    def _fmt_size(self, b):
        if b > 1_073_741_824:
            return f"{b / 1_073_741_824:.2f} GB"
        elif b > 1_048_576:
            return f"{b / 1_048_576:.1f} MB"
        elif b > 1024:
            return f"{b / 1024:.0f} KB"
        return f"{b} B"

    @staticmethod
    def _std_btn(parent, text, command, w=None, h=32, fg=None, hov=None):
        t = get_theme()
        return ctk.CTkButton(parent, text=text, command=command,
                              width=w or 100, height=h, font=ctk.CTkFont(size=12),
                              fg_color=fg or t.get("accent", "#3b8ed0"),
                              hover_color=hov or t.get("accent_hov", "#4ca3e0"),
                              text_color="#fff", corner_radius=6)

    def _styled_cb(self, parent, **kwargs):
        t = get_theme(self._theme_name)
        kwargs.setdefault("fg_color", t["bg_input"])
        kwargs.setdefault("button_color", t["bg_input"])
        kwargs.setdefault("border_color", t["border"])
        kwargs.setdefault("border_width", 1)
        kwargs.setdefault("corner_radius", 6)
        return ctk.CTkComboBox(parent, **kwargs)

    def _on_cookies_change(self, value):
        if value in ("Файл...", "File..."):
            filetypes = (("Text files", "*.txt"), ("All files", "*.*"))
            file_path = filedialog.askopenfilename(title="Select cookies.txt", filetypes=filetypes)
            if file_path:
                prefix = "Файл: " if LANG["code"] == "ru" else "File: "
                new_val = f"{prefix}{file_path}"

                # Update options to include the file
                current_values = list(self.cookies_cb.cget("values"))
                # Remove any existing file entry
                current_values = [v for v in current_values if not (v.startswith("Файл: ") or v.startswith("File: "))]
                current_values.insert(1, new_val)
                self.cookies_cb.configure(values=current_values)
                self.cookies_var.set(new_val)
            else:
                self.cookies_var.set("Нет" if LANG["code"] == "ru" else "None")

    def _start_browser_auth(self):
        """Запускает Playwright для авторизации в отдельном потоке"""
        self.auth_btn.configure(state="disabled", text="⏳...")
        self._log("Запуск браузера для входа в YouTube. Пожалуйста, авторизуйтесь (и пройдите капчу при необходимости)...")
        self._log("Окно закроется автоматически через 10 сек после успешного входа.")

        def _auth_worker():
            try:
                success = start_youtube_auth()
                if success:
                    self.after(0, lambda: self._log("✅ Авторизация успешно выполнена!"))
                    self.after(0, lambda: self._set_account_cookies())
                else:
                    self.after(0, lambda: self._log("⚠️ Браузер закрыт. Вход не выполнен."))
            except Exception as e:
                self.after(0, lambda e=e: self._log(f"❌ Ошибка авторизации: {e}"))
            finally:
                self.after(0, lambda: self.auth_btn.configure(state="normal", text="Войти" if LANG["code"] == "ru" else "Log in"))

        threading.Thread(target=_auth_worker, daemon=True).start()

    def _set_account_cookies(self):
        acc_val = "Свой аккаунт" if LANG["code"] == "ru" else "My account"
        self.cookies_var.set(acc_val)
        if hasattr(self, 'cookies_cb'):
            self.cookies_cb.set(acc_val)
        self._save_settings()

    def _copy_log(self):
        self.log_text.configure(state="normal")
        text = self.log_text.get("1.0", "end").strip()
        self.log_text.configure(state="disabled")
        if text:
            self.clipboard_clear()
            self.clipboard_append(text)
            self._log("--- Лог скопирован в буфер обмена ---")

    def _cancel_dl(self):
        if messagebox.askyesno(S("cancel_title"), S("cancel_msg"), icon="warning"):
            self._cancel_download = True
            self._is_paused = False

    def _on_theme_change(self, value):
        self._switch_theme(value)

    def _on_lang_change(self, value):
        LANG["code"] = "en" if value == "English" else "ru"
        self.title(S("title"))
        for w in self.winfo_children():
            w.destroy()
        self._create_ui()
        self._setup_hotkeys()
        if hasattr(self, 'theme_cb'):
            self.theme_cb.set(self._theme_name)
        if hasattr(self, 'lang_cb'):
            self.lang_cb.set("English" if LANG["code"] == "en" else "Русский")
        if hasattr(self, 'format_cb'):
            self.format_cb.set(self.format_var.get())
        if hasattr(self, 'dns_cb'):
            self.dns_cb.set(self.dns_var.get())
        if hasattr(self, 'gpu_cb'):
            self.gpu_cb.set(self.gpu_var.get())
        if hasattr(self, 'cookies_cb'):
            self.cookies_cb.set(self.cookies_var.get())
        if hasattr(self, 'qual_cb'):
            self.qual_cb.set(self.quality_var.get())
        if hasattr(self, 'method_cb'):
            self.method_cb.set(self.method_var.get())

    def _switch_theme(self, name):
        self._theme_name = name
        t = get_theme(name)
        self.configure(fg_color=t["bg"])
        for child in self._all_widgets():
            if isinstance(child, CircularProgress):
                child.update_theme()
        for w in self.winfo_children():
            w.destroy()
        self._create_ui()
        self._setup_hotkeys()
        if hasattr(self, 'theme_cb'):
            self.theme_cb.set(name)
        if hasattr(self, 'lang_cb'):
            self.lang_cb.set("English" if LANG["code"] == "en" else "Русский")
        if hasattr(self, 'format_cb'):
            self.format_cb.set(self.format_var.get())
        if hasattr(self, 'dns_cb'):
            self.dns_cb.set(self.dns_var.get())
        if hasattr(self, 'gpu_cb'):
            self.gpu_cb.set(self.gpu_var.get())
        if hasattr(self, 'cookies_cb'):
            self.cookies_cb.set(self.cookies_var.get())
        if hasattr(self, 'qual_cb'):
            self.qual_cb.set(self.quality_var.get())
        if hasattr(self, 'method_cb'):
            self.method_cb.set(self.method_var.get())

    def _do_paste(self):
        try:
            text = self.clipboard_get()
            if text:
                self.url_entry.delete(0, "end")
                self.url_entry.insert(0, text)
        except Exception:
            pass

    def _select_folder(self):
        folder = filedialog.askdirectory(initialdir=self.folder_var.get())
        if folder:
            self.folder_var.set(folder)

    def _log(self, msg):
        self.log_text.configure(state="normal")
        self.log_text.insert("end", msg + "\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def _update_progress(self, value, text=""):
        self.progress_bar.set(value)
        self.progress_bar.update_idletasks()
        if text:
            self.progress_label.configure(text=text)

    def _set_dl_state(self, downloading):
        self.is_downloading = downloading
        self._cancel_download = False
        self._is_paused = False
        if downloading:
            self.download_button.configure(state="disabled")
            self.cancel_button.configure(state="normal")
        else:
            self.download_button.configure(state="normal")
            self.cancel_button.configure(state="disabled")
        if hasattr(self, 'folder_button'):
            self.folder_button.configure(state="disabled" if downloading else "normal")
        self.url_entry.configure(state="disabled" if downloading else "normal")
        if hasattr(self, 'proxy_entry'):
            self.proxy_entry.configure(state="disabled" if downloading else "normal")

    def _all_widgets(self):
        result = []
        def _collect(w):
            result.append(w)
            for c in w.winfo_children():
                _collect(c)
        _collect(self)
        return result

    # ─── Проверка сети ───
    def _check_connection(self, timeout=10, interval=2):
        """Быстрая проверка: запрос каждые `interval` сек в течение `timeout` сек."""
        deadline = time.time() + timeout
        attempt = 0
        while time.time() < deadline:
            attempt += 1
            try:
                socket.create_connection(("youtube.com", 80), timeout=interval)
                self.after(0, lambda: self._log("✅ TCP-соединение: OK"))
                return True
            except Exception:
                remaining = max(0, int(deadline - time.time()))
                self.after(0, lambda r=remaining, a=attempt: self._log(
                    f"  ⏳ Попытка {a}... ({r}с)"))
                time.sleep(interval)
        self.after(0, lambda: self._log("⚠️ TCP не удалось соединиться"))
        return False

    # ─── Принудительный перебор (бесконечно до Стоп) ───
    def _test_connection(self):
        """Переключатель: первый клик — запускает бесконечный перебор, второй — останавливает."""
        if self.is_downloading:
            self._cancel_download = True
            self._is_paused = True
            self._force_running = False
            self.test_btn.configure(state="disabled", text="⏳ Остановка...")
            self._log("⏹ Загрузка останавливается (пауза)...")
            return

        if getattr(self, '_force_running', False):
            self._force_running = False
            self.test_btn.configure(state="disabled", text="⏳ Остановка...")
            self._log("⏹ Принудительный перебор остановлен")
            return

        self._force_running = True
        self.test_btn.configure(text="⏸ Пауза")
        self._start_download(skip_check=True)

    def _force_connect_worker(self):
        pass

    # ─── Очередь ───
    def _build_queue_ui(self, entries, is_playlist):
        """Создаёт виджеты очереди."""
        for w in self.queue_scroll.winfo_children():
            w.destroy()
        self._queue_items = []
        self._skip_flags = {}  # Флаги пропуска: {idx: True}

        if not is_playlist:
            self.queue_label.configure(text="Одиночное видео")
            return

        total = len(entries)
        self.queue_label.pack_forget()

        t = get_theme(self._theme_name)
        for idx, entry in enumerate(entries, 1):
            title = entry.get('title', f"Видео {idx}")
            thumb_url = entry.get('thumbnail', '')
            if not thumb_url and entry.get('thumbnails'):
                thumb_url = entry['thumbnails'][-1].get('url', '')

            qi = QueueItem(self.queue_scroll, idx, total, title, self._theme_name, thumb_url,
                          skip_callback=self._on_video_skip)
            qi.pack(fill="x", padx=4, pady=2)
            self._queue_items.append(qi)
            self._skip_flags[idx] = False  # Инициализируем флаг

            # Загружаем миниатюру в фоне
            if thumb_url:
                def _load_thumb(qi_w=qi, url=thumb_url):
                    try:
                        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
                        with urllib.request.urlopen(req, timeout=5) as resp:
                            img_data = resp.read()
                        img = Image.open(__import__('io').BytesIO(img_data))
                        img = img.resize((160, 90), Image.LANCZOS)
                        photo = ImageTk.PhotoImage(img)
                        self.after(0, lambda q=qi_w, p=photo: self._set_thumb(q, p))
                    except Exception:
                        pass
                threading.Thread(target=_load_thumb, daemon=True).start()

    def _on_video_skip(self, idx):
        """Обработчик пропуска видео."""
        self._skip_flags[idx] = True
        self.after(0, lambda i=idx: self._log(f"  ⏭ Видео {i} пропущено пользователем"))

    def _set_thumb(self, qi_widget, photo):
        """Устанавливает миниатюру в элемент очереди."""
        try:
            qi_widget.thumb_canvas.delete("all")
            qi_widget.thumb_canvas.create_image(84, 47, image=photo, anchor="center")
            qi_widget._thumb_photo = photo  # сохраняем ссылку
        except Exception:
            pass

    def _set_queue_status(self, idx, status, size_str=""):
        """Обновляет статус элемента очереди."""
        if 0 <= idx < len(self._queue_items):
            self.after(0, lambda i=idx, s=status, z=size_str: self._queue_items[i].set_status(s, z))

    # ─── Запуск скачивания ───
    def _start_download(self, skip_check=False):
        url = self.url_var.get().strip()
        if not url:
            messagebox.showwarning(S("warn_title"), S("no_url"))
            return
        sf = self.folder_var.get()
        if not os.path.isdir(sf):
            messagebox.showerror(S("err_title"), S("no_folder"))
            return

        proxy = self.proxy_var.get().strip()

        # Проверка соединения (пропускается при принудительном запуске)
        if not skip_check:
            self._log(S("checking"))
            tcp_ok = self._check_connection(timeout=10, interval=2)
            if not tcp_ok:
                self._log("⚠️ TCP не удалось соединиться")
                self._log(S("zapret_hint"))
                if not messagebox.askyesno(S("warn_title"),
                    "Соединение не установлено.\nПродолжить попытку скачивания?"):
                    return

        self._log("=" * 50)
        self.progress_bar.set(0)
        self.progress_label.configure(text=S("prepare"))
        self.circular_progress.reset()
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end")
        self.log_text.configure(state="disabled")
        self._last_error = ""
        self._set_dl_state(True)
        self._log(f"URL: {url}")
        self._log(f"{S('folder_label')} {sf}")
        self._log(S("start_dl"))

        threading.Thread(target=self._download, args=(url, sf), daemon=True).start()

    def _download(self, url, save_folder):
        self._cancel_download = False
        self._is_paused = False
        max_retries = 10
        retry_count = 0
        
        while retry_count <= max_retries:
            try:
                quality = self.quality_var.get()
                if retry_count > 0:
                    self.after(0, lambda c=retry_count: self._log(f"🔄 Попытка {c}/{max_retries}..."))
                    time.sleep(2)
                
                self.after(0, lambda: self._log(S("get_info")))

                proxy = self.proxy_var.get().strip()
                info_opts = {
                    'quiet': True, 'no_warnings': True, 'extract_flat': 'in_playlist',
                    'skip_download': True, 'forceipv4': True, 'socket_timeout': 30,
                    'retries': 10, 'fragment_retries': 10, 'geo_bypass': True,
                    'windowsfilenames': True,
                    'http_headers': {
                        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
                    },
                    'compat_opts': ['no-youtube-js'],
                }
                if proxy:
                    info_opts['proxy'] = proxy
                cookies_val = self.cookies_var.get()
                if cookies_val.startswith("Файл: ") or cookies_val.startswith("File: "):
                    info_opts['cookiefile'] = cookies_val.split(":", 1)[1].strip()
                elif cookies_val in ("Свой аккаунт", "My account"):
                    info_opts['cookiefile'] = get_cookies_path()
                elif cookies_val.lower() not in ("none", "нет", "file...", "файл..."):
                    info_opts['cookiesfrombrowser'] = (cookies_val.lower(), )

                with yt_dlp.YoutubeDL(info_opts) as iydl:
                    info = iydl.extract_info(url, download=False)

                is_pl = info.get('_type') == 'playlist'
                entries = info.get('entries', []) if is_pl else []
                valid_entries = [e for e in entries if e is not None]
                total = len(valid_entries) if is_pl else 1

                # Строим очередь
                display_entries = valid_entries if is_pl else [info]
                self.after(0, lambda: self._build_queue_ui(display_entries, is_pl))

                if is_pl:
                    self.after(0, lambda: self._log(
                        f"{S('playlist')} {info.get('title', '')}"))
                    self.after(0, lambda: self._log(f"{S('total')} {total}"))

                    # Считаем файлы ДО
                    exts_pl = ('.mp4', '.mkv', '.avi', '.mov', '.webm', '.mp3', '.flv')
                    files_before = set()
                    try:
                        for f in os.listdir(save_folder):
                            if f.lower().endswith(exts_pl):
                                files_before.add(f)
                    except Exception:
                        pass

                    self._total_bytes = 0

                    # Скачиваем ПО ОДНОМУ с ЖЁСТКОЙ проверкой
                    for idx, entry in enumerate(valid_entries, 1):
                        if self._cancel_download:
                            break

                        # Проверяем, было ли пропущено видео
                        if self._skip_flags.get(idx, False):
                            continue

                        vid_url = entry.get('url') or entry.get('webpage_url') or f"https://www.youtube.com/watch?v={entry.get('id', '')}"
                        title = entry.get('title', vid_url)

                        self._set_queue_status(idx - 1, "downloading")
                        self.after(0, lambda n=idx, t=total, tn=title: self._log(
                            f"▶️ [{n}/{t}] {tn}"))

                        # Скачиваем с 29 попытками:
                        # - 1-25: заданное качество с идеальными параметрами аудиокодека (без fallback)
                        # - 26: с fallback
                        # - 27: best формат
                        # - 28: заданное качество с fallback
                        # - 29: минимальные требования (любой формат)
                        downloaded = False
                        max_retries_with_quality = 25
                        
                        # Строим список попыток: 25 с заданным качеством + 4 дополнительных
                        attempts = []
                        
                        sel_method = self.method_var.get()
                        method_order = [sel_method]
                        for m in S("method_options"):
                            if m != sel_method:
                                method_order.append(m)

                        # Попытки 1-25: заданное качество без fallback, основной метод
                        for i in range(max_retries_with_quality):
                            attempts.append(lambda q=quality, sf=save_folder, m=sel_method: self._try_download_one(q, sf, proxy, False, m))
                        
                        # Попытка 26: с fallback, основной метод
                        attempts.append(lambda q=quality, sf=save_folder, m=sel_method: self._try_download_one(q, sf, proxy, True, m))

                        # Затем перебираем остальные методы (по 1 разу)
                        for m in method_order[1:]:
                            attempts.append(lambda q=quality, sf=save_folder, meth=m: self._try_download_one(q, sf, proxy, False, meth))
                            attempts.append(lambda q=quality, sf=save_folder, meth=m: self._try_download_one(q, sf, proxy, True, meth))
                        
                        # Попытка 27: best формат
                        attempts.append(lambda sf=save_folder: self._try_download_best(sf, proxy))
                        
                        # Попытка 29: минимальные требования
                        attempts.append(lambda sf=save_folder: self._try_download_simple(sf, proxy))

                        # Создаем Event для отслеживания завершения загрузки
                        download_complete_event = threading.Event()

                        if getattr(self, '_force_running', False):
                            def infinite_attempts():
                                for fn in attempts:
                                    yield fn
                                while True:
                                    time.sleep(1)
                                    yield attempts[-1]
                            attempt_iter = enumerate(infinite_attempts())
                        else:
                            attempt_iter = enumerate(attempts)

                        for attempt_idx, attempt_fn in attempt_iter:
                            if self._cancel_download:
                                break
                            if downloaded:
                                break
                            
                            # Проверяем пропуск перед каждой попыткой
                            if self._skip_flags.get(idx, False):
                                downloaded = True  # Считаем как "завершенное"
                                self._set_queue_status(idx - 1, "skipped")
                                download_complete_event.set()
                                break

                            if attempt_idx > 0:
                                self.after(0, lambda: self._log(f"  🔄 Попытка {attempt_idx + 1}..."))
                                time.sleep(1)

                            ydl_opts = attempt_fn()
                            if ydl_opts is None:
                                continue

                            ydl_opts['progress_hooks'] = [self._make_phook_with_check(idx, total, download_complete_event)]

                            self.after(0, lambda n=idx, t=total: self._log(f"  ⬇️ {n}/{t}..."))
                            try:
                                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                                    result = ydl.download([vid_url])
                                    # Отмечаем событие после завершения
                                    download_complete_event.set()
                                    if result == 0:
                                        time.sleep(1)
                                        new_file = self._find_new_file(save_folder, files_before, exts_pl)
                                        if new_file:
                                            downloaded = True
                                            fname, fpath, fsz = new_file
                                            fsize_str = self._fmt_size(fsz)
                                            self._total_bytes += fsz
                                            total_str = self._fmt_size(self._total_bytes)
                                            self._set_queue_status(idx - 1, "done", fsize_str)
                                            self.after(0, lambda fn=fname, fs=fsize_str, ts=total_str: self._log(
                                                f"  ✅ {fn} — 📦 {fs} (всего: {ts})"))
                                            files_before.add(fname)
                                        else:
                                            self.after(0, lambda: self._log("  ⚠️ Файл не появился, пробуем другой формат..."))
                                    else:
                                        self.after(0, lambda: self._log("  ⚠️ yt-dlp вернул ошибку"))
                            except Exception as e:
                                download_complete_event.set()  # Отмечаем завершение даже при ошибке
                                err_msg = str(e)[:150]
                                if "Cancelled by user" in err_msg:
                                    raise e
                                elif "Skipped by user" in err_msg:
                                    downloaded = True
                                    self._set_queue_status(idx - 1, "skipped")
                                    break

                                if attempt_idx < len(attempts) - 1 or getattr(self, '_force_running', False):
                                    self.after(0, lambda e=err_msg: self._log(f"  ⚠️ {e}"))
                                else:
                                    self.after(0, lambda e=err_msg: self._log(f"  ❌ {e}"))
                                    err_str_lower = str(e).lower()
                                    if "sign in" in err_str_lower or "403" in err_str_lower or "requested format is not available" in err_str_lower:
                                        self.after(0, lambda: self._log(S("auth_hint")))

                        # Ждем завершения текущей загрузки перед переходом к следующему
                        download_complete_event.wait()

                        if not downloaded:
                            # Проверяем, не было ли это пропуск
                            if self._skip_flags.get(idx, False):
                                self.after(0, lambda n=idx: self._log(f"  ⏭ Пропущено {n}"))
                            else:
                                self._set_queue_status(idx - 1, "error")
                                self.after(0, lambda n=idx: self._log(f"  ❌ [{n}/{total}] Не удалось скачать ни одной попыткой"))
                        else:
                            # Проверяем, было ли видео пропущено
                            if not self._skip_flags.get(idx, False):
                                self.after(0, lambda n=idx: self._log(f"  ✅ Завершено {n}"))

                    # Итог
                    if getattr(self, '_force_running', False):
                        self.after(0, lambda: self.test_btn.configure(state="normal", text="🔄 Принудительно"))
                        self._force_running = False

                    if not self._cancel_download:
                        total_sz = self._fmt_size(self._total_bytes)
                        self.after(0, lambda: self._log("=" * 50))
                        self.after(0, lambda: self._log(S("total_size").format(size=total_sz)))
                        self.after(0, lambda: self._log(S("finished")))
                        self.after(0, lambda: self._update_progress(1.0, S("done")))
                        self.after(0, lambda: self.circular_progress.set_progress(total, total))
                        self.after(0, lambda: messagebox.showinfo(S("info_title"), S("dl_done_msg")))
                    else:
                        if self._is_paused:
                            self.after(0, lambda: self._log("Пауза (сохраняем частичные файлы)"))
                        else:
                            self.after(0, lambda: self._log("Отменено"))
                            if 'save_folder' in locals() and 'files_before' in locals() and 'exts_pl' in locals():
                                self._cleanup_incomplete_files(save_folder, files_before, exts_pl)
                    self.after(0, lambda: self._set_dl_state(False))
                    return  # Успешно завершили

                # ── Одиночное видео ──
                self.after(0, lambda: self._log(f"{S('video')}: {info.get('title', '')}"))
                self._total_bytes = 0

                exts_pl = ('.mp4', '.mkv', '.avi', '.mov', '.webm', '.mp3', '.flv')
                files_before = set()
                try:
                    for f in os.listdir(save_folder):
                        if f.lower().endswith(exts_pl):
                            files_before.add(f)
                except Exception:
                    pass

                sel_method = self.method_var.get()
                method_order = [sel_method]
                methods_all = S("method_options")
                for m in methods_all:
                    if m != sel_method:
                        method_order.append(m)

                self.after(0, lambda: self._log("=" * 50))
                self.after(0, lambda: self._log(S("dl_process")))

                if getattr(self, '_force_running', False):
                    ydl_opts = self._build_opts_single(quality, save_folder, fallback=False, method=sel_method)
                    ydl_opts['progress_hooks'] = [self._make_phook_single(1, 1)]
                    while not self._cancel_download:
                        try:
                            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                                ydl.download([url])
                            break
                        except Exception as e:
                            if "Cancelled by user" in str(e):
                                raise e
                            self.after(0, lambda e=e: self._log(f"  ⚠️ {str(e)[:150]}"))
                            time.sleep(1)
                else:
                    downloaded_single = False
                    # Loop over all available methods, starting with the selected one
                    for attempt_method in method_order:
                        if self._cancel_download or downloaded_single:
                            break
                        self.after(0, lambda m=attempt_method: self._log(f"  🔄 Метод: {m}"))

                        try:
                            ydl_opts = self._build_opts_single(quality, save_folder, fallback=False, method=attempt_method)
                            ydl_opts['progress_hooks'] = [self._make_phook_single(1, 1)]
                            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                                result = ydl.download([url])
                                if result == 0:
                                    downloaded_single = True
                                    break
                        except Exception as e:
                            if "Cancelled by user" in str(e):
                                raise e
                            self.after(0, lambda err=str(e)[:100]: self._log(f"  ⚠️ Ошибка: {err}"))

                            # Standard method has an extra internal fallback we try before moving to next method
                            if attempt_method in ("Стандартный", "Standard"):
                                self.after(0, lambda: self._log("  🔄 Пробуем резервный совместимый формат (Стандартный)..."))
                                try:
                                    ydl_opts = self._build_opts_single(quality, save_folder, fallback=True, method=attempt_method)
                                    ydl_opts['progress_hooks'] = [self._make_phook_single(1, 1)]
                                    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                                        if ydl.download([url]) == 0:
                                            downloaded_single = True
                                            break
                                except Exception as e2:
                                    if "Cancelled by user" in str(e2):
                                        raise e2
                                    self.after(0, lambda err2=str(e2)[:100]: self._log(f"  ⚠️ Ошибка (резервный): {err2}"))

                    if not downloaded_single and not self._cancel_download:
                        self.after(0, lambda: self._log("  ⚠️ Все методы исчерпаны. Пробуем абсолютный универсальный вариант..."))
                        try:
                            ydl_opts = self._try_download_simple(save_folder, self.proxy_var.get().strip())
                            ydl_opts['progress_hooks'] = [self._make_phook_single(1, 1)]
                            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                                ydl.download([url])
                        except Exception as e_final:
                            if "Cancelled by user" in str(e_final):
                                raise e_final
                            err_str_lower = str(e_final).lower()
                            if "sign in" in err_str_lower or "403" in err_str_lower or "requested format is not available" in err_str_lower:
                                self.after(0, lambda: self._log(S("auth_hint")))

                time.sleep(1)
                new_file = self._find_new_file(save_folder, files_before, exts_pl)
                if new_file:
                    fname, fpath, fsz = new_file
                    fsize_str = self._fmt_size(fsz)
                    self._total_bytes = fsz
                    self.after(0, lambda: self._log(f"✅ {fname} — 📦 {fsize_str}"))
                    self.after(0, lambda: self._update_progress(1.0, S("done")))
                    self.after(0, lambda: self.circular_progress.set_progress(1, 1))
                    self.after(0, lambda: messagebox.showinfo(S("info_title"), S("dl_done_msg")))
                else:
                    self.after(0, lambda: self._log("❌ Файл не найден после скачивания"))
                    self.after(0, lambda: self._update_progress(0, S("error_label")))

                if getattr(self, '_force_running', False):
                    self.after(0, lambda: self.test_btn.configure(state="normal", text="🔄 Принудительно"))
                    self._force_running = False
                self.after(0, lambda: self._set_dl_state(False))
                return  # Успешно завершили

            except Exception as e:
                if getattr(self, '_force_running', False):
                    self.after(0, lambda: self.test_btn.configure(state="normal", text="🔄 Принудительно"))
                    self._force_running = False
                err_str = str(e)
                # Проверяем это ошибка getaddrinfo (сетевая)
                if 'getaddrinfo' in err_str or '11001' in err_str:
                    retry_count += 1
                    if retry_count <= max_retries:
                        self.after(0, lambda c=retry_count, m=max_retries: self._log(
                            f"⚠️ Ошибка сети ({c}/{m}): DNS не отвечает. Пробуем снова..."))
                    else:
                        self.after(0, lambda: self._log("❌ Не удалось подключиться после 10 попыток"))
                        self.after(0, lambda: self._log("💡 Причина: нестабильное соединение или блокировка DNS"))
                        self.after(0, lambda: self._log("🔧 Решение: используйте VPN или прокси"))
                        self.after(0, lambda: self._update_progress(0, S("error_label")))
                        self.after(0, lambda em=err_str[:200]: messagebox.showerror(S("err_title"), 
                            f"Ошибка сети после 10 попыток.\n\n"
                            f"Возможные причины:\n"
                            f"• Нестабильное интернет-соединение\n"
                            f"• DNS блокируется провайдером\n"
                            f"• YouTube заблокирован в вашем регионе\n\n"
                            f"Рекомендуется использовать VPN или прокси."))
                        self.after(0, lambda: self._set_dl_state(False))
                else:
                    # Другая ошибка - не повторяем
                    self._last_error = err_str
                    if "Cancelled by user" in err_str:
                        if getattr(self, '_is_paused', False):
                            self.after(0, lambda: self._log("Пауза (сохраняем частичные файлы)"))
                        else:
                            self.after(0, lambda: self._log("Отменено"))
                            if 'save_folder' in locals() and 'files_before' in locals() and 'exts_pl' in locals():
                                self._cleanup_incomplete_files(save_folder, files_before, exts_pl)
                        self.after(0, lambda: self._update_progress(0, S("cancel_title")))
                    else:
                        em = S("err") + err_str
                        self.after(0, lambda: self._log(em))
                        self.after(0, lambda: self._update_progress(0, S("error_label")))
                        self.after(0, lambda em=em: messagebox.showerror(S("err_title"), em))
                    self.after(0, lambda: self._set_dl_state(False))
                    return

    def _find_new_file(self, save_folder, files_before, exts):
        """Находит НОВЫЙ файл которого не было в files_before."""
        try:
            for f in os.listdir(save_folder):
                if f.lower().endswith(exts) and f not in files_before:
                    fp = os.path.join(save_folder, f)
                    sz = os.path.getsize(fp)
                    if sz > 1024:
                        return (f, fp, sz)
        except Exception:
            pass
        return None

    def _cleanup_incomplete_files(self, save_folder, files_before, exts):
        try:
            for f in os.listdir(save_folder):
                f_lower = f.lower()
                if f not in files_before and (f_lower.endswith(exts) or f_lower.endswith('.part') or f_lower.endswith('.ytdl')):
                    fp = os.path.join(save_folder, f)
                    try:
                        os.remove(fp)
                        self.after(0, lambda fn=f: self._log(f"🗑️ Удален недокачанный файл: {fn}"))
                    except Exception:
                        pass
        except Exception:
            pass

    def _try_download_one(self, quality, save_folder, proxy, fallback, method="Standard"):
        """Создаёт опции для одной попытки скачивания."""
        opts = self._build_opts_single(quality, save_folder, fallback, method=method)
        if proxy:
            opts['proxy'] = proxy
        cookies_val = self.cookies_var.get()
        if cookies_val.startswith("Файл: ") or cookies_val.startswith("File: "):
            opts['cookiefile'] = cookies_val.split(":", 1)[1].strip()
        elif cookies_val in ("Свой аккаунт", "My account"):
            opts['cookiefile'] = get_cookies_path()
        elif cookies_val.lower() not in ("none", "нет", "file...", "файл..."):
            opts['cookiesfrombrowser'] = (cookies_val.lower(), )
        return opts

    def _try_download_best(self, save_folder, proxy):
        opts = {
            'outtmpl': os.path.join(save_folder, '%(title)s.%(ext)s'),
            'ignoreerrors': False, 'no_warnings': False, 'quiet': False,
            'noplaylist': True, 'extract_flat': False,
            'format': 'best', 'merge_output_format': 'mp4',
            'retries': 10, 'fragment_retries': 10, 'socket_timeout': 30,
            'windowsfilenames': True,
            'http_headers': {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
            },
            'compat_opts': ['no-youtube-js'],
        }
        if proxy:
            opts['proxy'] = proxy
        cookies_val = self.cookies_var.get()
        if cookies_val.startswith("Файл: ") or cookies_val.startswith("File: "):
            opts['cookiefile'] = cookies_val.split(":", 1)[1].strip()
        elif cookies_val in ("Свой аккаунт", "My account"):
            opts['cookiefile'] = get_cookies_path()
        elif cookies_val.lower() not in ("none", "нет", "file...", "файл..."):
            opts['cookiesfrombrowser'] = (cookies_val.lower(), )
        return opts

    def _try_download_simple(self, save_folder, proxy):
        """Самая простая попытка - минимум ограничений."""
        opts = {
            'outtmpl': os.path.join(save_folder, '%(title)s.%(ext)s'),
            'ignoreerrors': True, 'no_warnings': True, 'quiet': True,
            'noplaylist': True, 'extract_flat': False,
            'format': 'best',
            'retries': 10, 'fragment_retries': 10, 'socket_timeout': 30,
            'windowsfilenames': True,
            'http_headers': {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
            },
            'compat_opts': ['no-youtube-js'],
        }
        if proxy:
            opts['proxy'] = proxy
        cookies_val = self.cookies_var.get()
        if cookies_val.startswith("Файл: ") or cookies_val.startswith("File: "):
            opts['cookiefile'] = cookies_val.split(":", 1)[1].strip()
        elif cookies_val in ("Свой аккаунт", "My account"):
            opts['cookiefile'] = get_cookies_path()
        elif cookies_val.lower() not in ("none", "нет", "file...", "файл..."):
            opts['cookiesfrombrowser'] = (cookies_val.lower(), )
        return opts

    def _build_opts_single(self, quality, save_folder, fallback=False, method="Standard"):
        """Опции для скачивания одного видео."""
        ff = self.format_var.get().lower()
        gpu = self.gpu_var.get()
        opts = {
            'outtmpl': os.path.join(save_folder, '%(title)s.%(ext)s'),
            'ignoreerrors': True,  # Игнорируем ошибки отдельных форматов
            'no_warnings': False,
            'quiet': False,
            'noplaylist': True,
            'extract_flat': False,
            'retries': 10,
            'fragment_retries': 10,
            'socket_timeout': 30,
            'windowsfilenames': True,
            'http_headers': {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
            },
            'compat_opts': ['no-youtube-js'],
        }


        cookies_val = self.cookies_var.get()
        if cookies_val.startswith("Файл: ") or cookies_val.startswith("File: "):
            opts['cookiefile'] = cookies_val.split(":", 1)[1].strip()
        elif cookies_val in ("Свой аккаунт", "My account"):
            opts['cookiefile'] = get_cookies_path()
        elif cookies_val.lower() not in ("none", "нет", "file...", "файл..."):
            opts['cookiesfrombrowser'] = (cookies_val.lower(), )

        gpu_args = {
            "nvenc": ["-c:v", "h264_nvenc", "-preset", "p4", "-tune", "hq"],
            "amf": ["-c:v", "h264_amf", "-quality", "quality"],
            "qsv": ["-c:v", "h264_qsv", "-preset", "slow"],
        }
        gpu_arg_list = gpu_args.get(gpu) if gpu and gpu != "Нет (CPU)" else None

        if method in ("Альт 1 (MP4/M4A)", "Alt 1 (MP4/M4A)"):
            opts['format'] = 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best'
            opts['merge_output_format'] = ff
            return opts
        elif method in ("Альт 2 (Универсал)", "Alt 2 (Universal)"):
            opts['format'] = 'b/best'
            opts['merge_output_format'] = ff
            return opts
        elif method in ("Макс. совместимость", "Max Compatibility"):
            opts['format'] = 'best'
            opts['ignoreerrors'] = True
            opts['merge_output_format'] = ff
            return opts

        if quality == "Audio only (mp3)":
            opts['format'] = 'bestaudio/best'
            opts['postprocessors'] = [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3', 'preferredquality': '192',
            }]
        elif quality == "Best (max resolution)":
            if fallback:
                # Fallback: максимально простой формат
                opts['format'] = 'best'
                opts['merge_output_format'] = ff
            else:
                # Пробуем без opus, затем с любым аудио, затем самый лучший
                opts['format'] = (
                    'bestvideo*+bestaudio[acodec!=opus]/'
                    'bestvideo*+bestaudio/'
                    'bestvideo+bestaudio/'
                    'best'
                )
                opts['merge_output_format'] = ff
                if gpu_arg_list:
                    opts.setdefault('postprocessors', []).append({
                        'key': 'FFmpegVideoConvertor',
                        'preferedformat': ff, 'postprocessor_args': gpu_arg_list,
                    })
        else:
            res_match = re.search(r'(\d+)', quality)
            if res_match:
                res = res_match.group(1)
                if fallback:
                    # Fallback: любой формат с нужным разрешением
                    opts['format'] = (
                        f'bestvideo[height<={res}]+bestaudio/'
                        f'best[height<={res}]/'
                        f'best'
                    )
                else:
                    # Пробуем без opus, затем с любым аудио
                    opts['format'] = (
                        f'bestvideo[height<={res}]+bestaudio[acodec!=opus]'
                        f'/bestvideo[height<={res}]+bestaudio'
                        f'/bestvideo[height<={res}]+bestaudio/best'
                        f'/best[height<={res}]/best'
                    )
            else:
                if fallback:
                    opts['format'] = 'best'
                else:
                    opts['format'] = 'bestvideo*+bestaudio/best'
            opts['merge_output_format'] = ff
            if gpu_arg_list and not fallback:
                opts.setdefault('postprocessors', []).append({
                    'key': 'FFmpegVideoConvertor',
                    'preferedformat': ff, 'postprocessor_args': gpu_arg_list,
                })
        return opts

    def _make_phook(self, idx, total):
        def phook(d):
            if self._cancel_download:
                raise Exception("Cancelled by user")
            if hasattr(self, '_skip_flags') and self._skip_flags.get(idx, False):
                raise Exception("Skipped by user")
            if d['status'] == 'downloading':
                dl = d.get('downloaded_bytes', 0)
                tb = d.get('total_bytes') or d.get('total_bytes_estimate', 0)
                if tb > 0:
                    pct = dl / tb
                    spd = d.get('speed', 0)
                    ss = f"{spd / 1_048_576:.1f} MB/s" if spd > 1_048_576 else f"{spd / 1024:.1f} KB/s" if spd else ""
                    prev = idx - 1
                    gp = (prev + pct) / total if total else 0
                    self.after(0, self._update_progress, gp, f"{pct * 100:.1f}% [{idx}/{total}] — {ss}")
                    self.after(0, self.circular_progress.set_progress, idx, total)
        return phook

    def _make_phook_with_check(self, idx, total, complete_event):
        """Progress hook с отслеживанием завершения для последовательной загрузки."""
        def phook(d):
            if self._cancel_download:
                raise Exception("Cancelled by user")
            if hasattr(self, '_skip_flags') and self._skip_flags.get(idx, False):
                raise Exception("Skipped by user")
            if d['status'] == 'downloading':
                dl = d.get('downloaded_bytes', 0)
                tb = d.get('total_bytes') or d.get('total_bytes_estimate', 0)
                if tb > 0:
                    pct = dl / tb
                    spd = d.get('speed', 0)
                    ss = f"{spd / 1_048_576:.1f} MB/s" if spd > 1_048_576 else f"{spd / 1024:.1f} KB/s" if spd else ""
                    prev = idx - 1
                    gp = (prev + pct) / total if total else 0
                    self.after(0, self._update_progress, gp, f"{pct * 100:.1f}% [{idx}/{total}] — {ss}")
                    self.after(0, self.circular_progress.set_progress, idx, total)
            elif d['status'] == 'finished':
                # Загрузка завершена
                complete_event.set()
        return phook

    def _make_phook_single(self, idx, total):
        """Progress hook для одиночного видео."""
        def phook(d):
            if self._cancel_download:
                raise Exception("Cancelled by user")
            if hasattr(self, '_skip_flags') and self._skip_flags.get(idx, False):
                raise Exception("Skipped by user")
            if d['status'] == 'downloading':
                dl = d.get('downloaded_bytes', 0)
                tb = d.get('total_bytes') or d.get('total_bytes_estimate', 0)
                if tb > 0:
                    pct = dl / tb
                    spd = d.get('speed')
                    if spd and spd > 1_048_576:
                        ss = f"{spd / 1_048_576:.1f} MB/s"
                    elif spd and spd > 0:
                        ss = f"{spd / 1024:.1f} KB/s"
                    else:
                        ss = ""
                    self.after(0, self._update_progress, pct, f"{pct * 100:.1f}% — {ss}")
                    self.after(0, self.circular_progress.set_progress, 1, 1)
        return phook



def main():
    app = YouTubeDownloaderApp()
    app.mainloop()


if __name__ == "__main__":
    main()
