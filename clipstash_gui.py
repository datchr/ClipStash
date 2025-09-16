# ClipStash — Copy. Collect. Paste all.
# GUI MVP with dark/light theme, RU/EN language, rounded UI, system tray, and global hotkeys.
# Requires: customtkinter, pyperclip, keyboard, pystray, pillow
# Tip: run as Administrator for reliable global hotkeys (keyboard library).

import sys
import time
import threading
import pyperclip
import keyboard
import customtkinter as ctk
from PIL import Image, ImageDraw
import pystray

# --------------------- Config ---------------------
POLL_INTERVAL = 0.25   # how often to poll clipboard, seconds
JOINER = "\n"         # how to join accumulated items

HOTKEY_TOGGLE = 'ctrl+alt+q'   # toggle collect mode
HOTKEY_PASTE  = 'ctrl+alt+e'   # paste joined (keep in clipboard)
HOTKEY_CLEAR  = 'ctrl+alt+w'   # clear items & restore original clipboard
HOTKEY_PASTE_AND_CLEAR = 'ctrl+alt+r'  # paste joined & clear
HOTKEY_QUIT   = 'ctrl+alt+esc' # quit app

# --------------------- App ---------------------
class ClipStashApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Basic window setup
        self.title("ClipStash — Copy. Collect. Paste all.")
        self.geometry("780x560")
        # Windows 11 already gives rounded window corners. customtkinter widgets are rounded too.

        # State
        self.collect_mode: bool = True
        self.items: list[str] = []
        self._last_seen: str | None = None
        self._pre_clipboard_before_paste: str | None = None
        self.lang: str = 'ru'  # 'ru' or 'en'

        # Build UI
        ctk.set_appearance_mode("system")
        ctk.set_default_color_theme("blue")
        self._build_ui()
        self._update_texts()
        self._refresh_view()

        # Threads & hooks
        self._start_watcher()
        self._register_hotkeys()

        # Tray
        self._tray_icon: pystray.Icon | None = None
        self._tray_thread: threading.Thread | None = None
        self.protocol("WM_DELETE_WINDOW", self._on_close_to_tray)
        self._create_tray()  # start tray icon right away

    # --------------------- UI ---------------------
    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # Top bar: theme, language, toggle, paste
        self.top_bar = ctk.CTkFrame(self, corner_radius=16)
        self.top_bar.grid(row=0, column=0, sticky="ew", padx=12, pady=(12,6))
        self.top_bar.grid_columnconfigure((0,1,2,3,4), weight=1)

        self.appearance_selector = ctk.CTkSegmentedButton(
            self.top_bar,
            values=["Light", "Dark", "System"],
            command=self._on_theme_change,
            corner_radius=12,
        )
        self.appearance_selector.set("System")
        self.appearance_selector.grid(row=0, column=0, padx=6, pady=8)

        self.lang_selector = ctk.CTkSegmentedButton(
            self.top_bar,
            values=["EN", "RU"],
            command=self._on_lang_change,
            corner_radius=12,
        )
        self.lang_selector.set("RU")
        self.lang_selector.grid(row=0, column=1, padx=6, pady=8)

        self.toggle_btn = ctk.CTkButton(self.top_bar, command=self.toggle_collect, height=36, corner_radius=16)
        self.toggle_btn.grid(row=0, column=2, padx=6, pady=8)

        self.paste_btn = ctk.CTkButton(self.top_bar, command=self.paste_joined, height=36, corner_radius=16)
        self.paste_btn.grid(row=0, column=3, padx=6, pady=8)

        self.paste_clear_btn = ctk.CTkButton(self.top_bar, command=lambda: self.paste_joined(clear_after=True), height=36, corner_radius=16)
        self.paste_clear_btn.grid(row=0, column=4, padx=6, pady=8)

        # Status panel
        self.status_frame = ctk.CTkFrame(self, corner_radius=16)
        self.status_frame.grid(row=1, column=0, sticky="ew", padx=12, pady=6)
        self.status_frame.grid_columnconfigure((0,1,2), weight=1)

        self.status_label = ctk.CTkLabel(self.status_frame, text="", anchor="w")
        self.status_label.grid(row=0, column=0, sticky="w", padx=12, pady=10)

        self.count_label = ctk.CTkLabel(self.status_frame, text="", anchor="center")
        self.count_label.grid(row=0, column=1, padx=12, pady=10)

        self.clipboard_preview_label = ctk.CTkLabel(self.status_frame, text="", anchor="e")
        self.clipboard_preview_label.grid(row=0, column=2, sticky="e", padx=12, pady=10)

        # Items textbox
        self.center = ctk.CTkFrame(self, corner_radius=16)
        self.center.grid(row=2, column=0, sticky="nsew", padx=12, pady=6)
        self.center.grid_rowconfigure(0, weight=1)
        self.center.grid_columnconfigure(0, weight=1)

        self.items_box = ctk.CTkTextbox(self.center, wrap="word")
        self.items_box.grid(row=0, column=0, sticky="nsew", padx=12, pady=12)
        self.items_box.configure(state="disabled")

        # Bottom: hotkeys, clear, quit
        self.bottom = ctk.CTkFrame(self, corner_radius=16)
        self.bottom.grid(row=3, column=0, sticky="ew", padx=12, pady=(6,12))
        self.bottom.grid_columnconfigure(0, weight=1)

        self.hotkeys_label = ctk.CTkLabel(self.bottom, text="", justify="left")
        self.hotkeys_label.grid(row=0, column=0, sticky="w", padx=12, pady=10)

        self.clear_btn = ctk.CTkButton(self.bottom, command=self.clear_all, height=36, corner_radius=16)
        self.clear_btn.grid(row=0, column=1, padx=6, pady=8)

        self.quit_btn = ctk.CTkButton(self.bottom, command=self.quit_app, height=36, corner_radius=16)
        self.quit_btn.grid(row=0, column=2, padx=6, pady=8)

    # --------------------- Texts & i18n ---------------------
    def _t(self, key: str) -> str:
        T = {
            'en': {
                'toggle_on': 'Disable Collect',
                'toggle_off': 'Enable Collect',
                'paste': 'Paste joined',
                'paste_clear': 'Paste & clear',
                'clear': 'Clear & restore',
                'quit': 'Quit',
                'status_on': 'Collect: ON',
                'status_off': 'Collect: OFF',
                'items': 'Items',
                'hotkeys_title': 'Hotkeys:',
                'hk_toggle': f"{HOTKEY_TOGGLE:<15} — toggle collect mode",
                'hk_paste': f"{HOTKEY_PASTE:<15} — paste joined (keep in clipboard)",
                'hk_clear': f"{HOTKEY_CLEAR:<15} — clear items & restore clipboard",
                'hk_paste_clear': f"{HOTKEY_PASTE_AND_CLEAR:<15} — paste joined & clear",
                'hk_quit': f"{HOTKEY_QUIT:<15} — quit",
                'preview': 'Clipboard now',
                'tray_show': 'Show window',
                'tray_toggle': 'Enable/Disable collect',
                'tray_quit': 'Quit',
                'title': 'ClipStash — Copy. Collect. Paste all.',
            },
            'ru': {
                'toggle_on': 'Выключить сбор',
                'toggle_off': 'Включить сбор',
                'paste': 'Вставить склейку',
                'paste_clear': 'Вставить и очистить',
                'clear': 'Очистить и восстановить',
                'quit': 'Выход',
                'status_on': 'Сбор: ВКЛ',
                'status_off': 'Сбор: ВЫКЛ',
                'items': 'Элементов',
                'hotkeys_title': 'Горячие клавиши:',
                'hk_toggle': f"{HOTKEY_TOGGLE:<15} — вкл/выкл режим сбора",
                'hk_paste': f"{HOTKEY_PASTE:<15} — вставить склейку (оставить в буфере)",
                'hk_clear': f"{HOTKEY_CLEAR:<15} — очистить элементы и восстановить исходный буфер",
                'hk_paste_clear': f"{HOTKEY_PASTE_AND_CLEAR:<15} — вставить и сразу очистить",
                'hk_quit': f"{HOTKEY_QUIT:<15} — выход",
                'preview': 'В буфере сейчас',
                'tray_show': 'Раскрыть приложение',
                'tray_toggle': 'Вкл/выкл сбор',
                'tray_quit': 'Закрыть приложение',
                'title': 'ClipStash — Copy. Collect. Paste all.',
            }
        }
        return T[self.lang][key]

    def _update_texts(self):
        self.title(self._t('title'))
        self.toggle_btn.configure(text=self._t('toggle_on' if self.collect_mode else 'toggle_off'))
        self.paste_btn.configure(text=self._t('paste'))
        self.paste_clear_btn.configure(text=self._t('paste_clear'))
        self.clear_btn.configure(text=self._t('clear'))
        self.quit_btn.configure(text=self._t('quit'))

        hotkeys_text = (
            f"{self._t('hotkeys_title')}\n"
            f"  {self._t('hk_toggle')}\n"
            f"  {self._t('hk_paste')}\n"
            f"  {self._t('hk_clear')}\n"
            f"  {self._t('hk_paste_clear')}\n"
            f"  {self._t('hk_quit')}\n"
        )
        self.hotkeys_label.configure(text=hotkeys_text)
        self._update_status_labels()

    def _update_status_labels(self):
        self.status_label.configure(text=self._t('status_on') if self.collect_mode else self._t('status_off'))
        self.count_label.configure(text=f"{self._t('items')}: {len(self.items)}")
        # preview current clipboard (trim)
        try:
            cur = pyperclip.paste()
        except Exception:
            cur = ''
        preview = (cur[:40] + '…') if cur and len(cur) > 40 else cur
        self.clipboard_preview_label.configure(text=f"{self._t('preview')}: {preview}")

    # --------------------- Behavior ---------------------
    def toggle_collect(self):
        self.collect_mode = not self.collect_mode
        self._update_texts()

    def clear_all(self):
        self.items = []
        if self._pre_clipboard_before_paste is not None:
            try:
                pyperclip.copy(self._pre_clipboard_before_paste)
            except Exception:
                pass
        self._pre_clipboard_before_paste = None
        self._refresh_view()
        self._update_status_labels()

    def paste_joined(self, clear_after: bool = False):
        if not self.items:
            # flash status
            self.status_label.configure(text=(self._t('status_on') if self.collect_mode else self._t('status_off')) + "  —  (empty)")
            self.after(1200, self._update_status_labels)
            return
        joined = JOINER.join(self.items)
        if self._pre_clipboard_before_paste is None:
            try:
                self._pre_clipboard_before_paste = pyperclip.paste()
            except Exception:
                self._pre_clipboard_before_paste = ""
        try:
            pyperclip.copy(joined)
            keyboard.send('ctrl+v')
        except Exception:
            pass
        if clear_after:
            self.clear_all()
        else:
            self._update_status_labels()

    def quit_app(self):
        try:
            keyboard.unhook_all_hotkeys()
        except Exception:
            pass
        if self._tray_icon is not None:
            try:
                self._tray_icon.stop()
            except Exception:
                pass
        self.destroy()
        sys.exit(0)

    # --------------------- Watcher & Hotkeys ---------------------
    def _start_watcher(self):
        def run():
            while True:
                try:
                    cur = pyperclip.paste()
                except Exception:
                    cur = ""
                if cur != self._last_seen:
                    self._last_seen = cur
                    if self.collect_mode:
                        t = (cur or "").strip()
                        if t and (not self.items or self.items[-1] != t):
                            self.items.append(t)
                            self.after(0, self._refresh_view)
                            self.after(0, self._update_status_labels)
                time.sleep(POLL_INTERVAL)
        threading.Thread(target=run, daemon=True).start()

    def _register_hotkeys(self):
        # Ensure UI-safe callbacks using self.after
        keyboard.add_hotkey(HOTKEY_TOGGLE, lambda: self.after(0, self.toggle_collect))
        keyboard.add_hotkey(HOTKEY_PASTE, lambda: self.after(0, self.paste_joined))
        keyboard.add_hotkey(HOTKEY_CLEAR, lambda: self.after(0, self.clear_all))
        keyboard.add_hotkey(HOTKEY_PASTE_AND_CLEAR, lambda: self.after(0, lambda: self.paste_joined(clear_after=True)))
        keyboard.add_hotkey(HOTKEY_QUIT, lambda: self.after(0, self.quit_app))

    def _refresh_view(self):
        self.items_box.configure(state="normal")
        self.items_box.delete("1.0", "end")
        if self.items:
            for i, t in enumerate(self.items, start=1):
                self.items_box.insert("end", f"{i}. {t}\n\n")
        self.items_box.configure(state="disabled")

    # --------------------- Theme & Language ---------------------
    def _on_theme_change(self, value: str):
        ctk.set_appearance_mode(value.lower())

    def _on_lang_change(self, value: str):
        self.lang = 'ru' if value.upper() == 'RU' else 'en'
        self._update_texts()

    # --------------------- Tray ---------------------
    def _generate_tray_image(self, dark=False):
        # simple rounded square with CS text
        size = 128
        bg = (33, 150, 243, 255) if not dark else (20, 110, 190, 255)
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        # rounded rectangle
        r = 24
        d.rounded_rectangle((8, 8, size-8, size-8), r, fill=bg)
        # letters
        # Centered "CS" using vector-like approximation
        d.text((size//2, size//2 - 8), "CS", anchor="mm", fill=(255,255,255,255))
        return img

    def _create_tray(self):
        image = self._generate_tray_image()

        def on_show(icon, item):
            self.after(0, self._show_window)

        def on_toggle(icon, item):
            self.after(0, self.toggle_collect)

        def on_quit(icon, item):
            self.after(0, self.quit_app)

        menu = pystray.Menu(
            pystray.MenuItem(self._t('tray_show'), on_show),
            pystray.MenuItem(self._t('tray_toggle'), on_toggle),
            pystray.MenuItem(self._t('tray_quit'), on_quit),
        )
        self._tray_icon = pystray.Icon("ClipStash", image, "ClipStash", menu)
        self._tray_thread = threading.Thread(target=self._tray_icon.run, daemon=True)
        self._tray_thread.start()

    def _on_close_to_tray(self):
        # Hide to tray instead of closing
        self.withdraw()

    def _show_window(self):
        try:
            self.deiconify()
            self.lift()
            self.focus_force()
        except Exception:
            pass


if __name__ == "__main__":
    try:
        app = ClipStashApp()
        app.mainloop()
    except KeyboardInterrupt:
        pass
