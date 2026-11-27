import ctypes
import hashlib
import json
import os
import subprocess
import tempfile
import threading
import time
import tkinter as tk
from tkinter import colorchooser, messagebox, ttk
import urllib.error
import urllib.parse
import urllib.request
import winreg
from PIL import Image, ImageTk
from tkinterdnd2 import DND_FILES, TkinterDnD

CONFIG_FILE = "wallpaper_settings.json"
CACHE_DIR = os.path.join(tempfile.gettempdir(), "bw_wallpaper_cache")

MODES_LIST = [
    "Заполнение (Fill)",
    "Вписать (Fit)",
    "Растянуть (Stretch)",
]

SOURCES_LIST = ["auto", "wallhaven", "wikimedia"]

PRESET_THEMES = {
    "dark_bw": {
        "bg": "#000000",
        "fg": "#FFFFFF",
        "panel": "#141414",
        "card": "#1E1E1E",
        "border": "#777777",
        "muted": "#AAAAAA",
        "btn_bg": "#FFFFFF",
        "btn_fg": "#000000",
        "btn_active": "#CCCCCC",
        "select_bg": "#FFFFFF",
        "select_fg": "#000000",
        "error": "#FF6666",
        "glass": False,
    },
    "light_bw": {
        "bg": "#FFFFFF",
        "fg": "#000000",
        "panel": "#F2F2F2",
        "card": "#E6E6E6",
        "border": "#555555",
        "muted": "#555555",
        "btn_bg": "#000000",
        "btn_fg": "#FFFFFF",
        "btn_active": "#333333",
        "select_bg": "#000000",
        "select_fg": "#FFFFFF",
        "error": "#CC0000",
        "glass": False,
    },
    "graphite": {
        "bg": "#181818",
        "fg": "#F5F5F5",
        "panel": "#242424",
        "card": "#2E2E2E",
        "border": "#888888",
        "muted": "#B8B8B8",
        "btn_bg": "#F5F5F5",
        "btn_fg": "#181818",
        "btn_active": "#D0D0D0",
        "select_bg": "#F5F5F5",
        "select_fg": "#181818",
        "error": "#FF7777",
        "glass": False,
    },
    "noir_contrast": {
        "bg": "#090909",
        "fg": "#FAFAFA",
        "panel": "#111111",
        "card": "#191919",
        "border": "#FFFFFF",
        "muted": "#9E9E9E",
        "btn_bg": "#FAFAFA",
        "btn_fg": "#090909",
        "btn_active": "#DCDCDC",
        "select_bg": "#FAFAFA",
        "select_fg": "#090909",
        "error": "#FF5555",
        "glass": False,
    },
    "warm_paper": {
        "bg": "#F4F1EA",
        "fg": "#1C1B18",
        "panel": "#E8E3D8",
        "card": "#DFD9CC",
        "border": "#6E6A61",
        "muted": "#5C5850",
        "btn_bg": "#1C1B18",
        "btn_fg": "#F4F1EA",
        "btn_active": "#3A3832",
        "select_bg": "#1C1B18",
        "select_fg": "#F4F1EA",
        "error": "#B81D13",
        "glass": False,
    },
    "liquid_glass": {
        "bg": "#10141C",
        "fg": "#F4F8FF",
        "panel": "#1B2332",
        "card": "#232E42",
        "border": "#8AB4F8",
        "muted": "#B6C4DC",
        "btn_bg": "#E8F0FE",
        "btn_fg": "#0D131F",
        "btn_active": "#C6DAFC",
        "select_bg": "#8AB4F8",
        "select_fg": "#0D131F",
        "error": "#FF7B7B",
        "glass": True,
    },
}

CARD_SIZES = {
    "small": (92, 54),
    "medium": (116, 68),
    "large": (146, 86),
}

DEFAULT_CUSTOM_COLORS = {
    "bg": "#0D1117",
    "fg": "#E6EDF3",
    "panel": "#161B22",
    "card": "#1F242C",
    "border": "#58A6FF",
    "muted": "#8B949E",
    "btn_bg": "#58A6FF",
    "btn_fg": "#0D1117",
}

TRANSLATIONS = {
    "ru": {
        "title": "B&W Wallpaper Drop",
        "header": "WALLPAPER DROP",
        "search_placeholder": "Найти",
        "history_placeholder": "История…",
        "count_label": "Кол-во:",
        "source_label": "Источник:",
        "src_auto": "Авто",
        "src_wallhaven": "Wallhaven",
        "src_wikimedia": "Wikimedia",
        "drop_text": "ПЕРЕТАЩИ ФАЙЛ ИЛИ КАРТИНКУ СЮДА",
        "drop_active_text": "ОТПУСТИ, ЧТОБЫ ПОСТАВИТЬ ОБОИ",
        "mode_label": "Режим:",
        "clear_cache_btn": "Очистить кэш",
        "open_cache_btn": "Папка кэша",
        "settings_btn": "⚙",
        "status_ready": "Выбери кол-во (10–20), введи запрос или перетащи файл...",
        "status_searching": "Ищу и качаю ({limit} шт.): {query}...",
        "status_loaded": "Загружено: {found}/{limit} ({source}). Перетащи в рамку или кликни 2 раза",
        "status_applied": "Установлено: {name}",
        "status_cache_cleared": "Кэш очищен ({count} файл.)",
        "status_history_cleared": "История поиска очищена",
        "status_reset": "Настройки сброшены по умолчанию",
        "err_empty_query": "Введи запрос для поиска",
        "err_rate_limit": "Сервер ограничил запросы (429). Подожди немного или смени источник",
        "err_search": "Ошибка поиска: {err}",
        "err_file_missing": "Файл не найден",
        "err_format": "Нужен .jpg, .png, .bmp или .webp",
        "err_wallpaper": "Ошибка смены обоев",
        "no_results": "Ничего не загрузилось. Попробуй другой запрос или источник.",
        "wallpaper_default": "Обои {idx}",
        "settings_win_title": "Настройки",
        "sec_appearance": "Оформление и язык",
        "theme_label": "Тема:",
        "theme_dark_bw": "Чёрно-белая (тёмная)",
        "theme_light_bw": "Чёрно-белая (светлая)",
        "theme_graphite": "Графит",
        "theme_noir_contrast": "Контрастный нуар",
        "theme_warm_paper": "Тёплая бумага",
        "theme_liquid_glass": "Liquid Glass",
        "theme_custom": "Своя тема (Custom)",
        "lang_label": "Язык:",
        "sec_custom_colors": "Цвета своей темы",
        "col_bg": "Фон окна:",
        "col_panel": "Панели:",
        "col_card": "Карточки:",
        "col_fg": "Текст:",
        "col_muted": "Втор. текст:",
        "col_border": "Рамки:",
        "col_btn_bg": "Кнопки:",
        "col_btn_fg": "Текст кнопок:",
        "sec_behavior": "Сетка, история и поведение",
        "cols_label": "Колонок в сетке:",
        "card_size_label": "Размер превью:",
        "size_small": "Малый",
        "size_medium": "Средний",
        "size_large": "Крупный",
        "wide_only_label": "Предпочитать широкие картинки (для монитора)",
        "always_on_top_label": "Окно поверх всех окон",
        "auto_clear_label": "Очищать кэш перед новым поиском",
        "confirm_apply_label": "Спрашивать подтверждение перед сменой обоев",
        "history_info": "Запросов в истории: {count}",
        "clear_history_btn": "Очистить историю",
        "cache_info": "В кэше: {count} файл. ({size_mb:.1f} МБ)",
        "reset_btn": "Сбросить",
        "save_close_btn": "Сохранить и закрыть",
        "confirm_title": "Подтверждение",
        "confirm_msg": "Поставить «{name}» на рабочий стол?",
        "warn_format_title": "Неверный формат",
        "warn_format_msg": "Перетащи изображение в формате .jpg, .jpeg, .png, .bmp или .webp.",
        "err_apply_title": "Ошибка",
        "err_apply_msg": "Не удалось установить обои:\n{err}",
    },
    "en": {
        "title": "B&W Wallpaper Drop",
        "header": "WALLPAPER DROP",
        "search_placeholder": "Search",
        "history_placeholder": "History…",
        "count_label": "Count:",
        "source_label": "Source:",
        "src_auto": "Auto",
        "src_wallhaven": "Wallhaven",
        "src_wikimedia": "Wikimedia",
        "drop_text": "DROP FILE OR IMAGE CARD HERE",
        "drop_active_text": "RELEASE TO SET WALLPAPER",
        "mode_label": "Mode:",
        "clear_cache_btn": "Clear Cache",
        "open_cache_btn": "Cache Folder",
        "settings_btn": "⚙",
        "status_ready": "Pick count (10–20), enter a query, or drop a file...",
        "status_searching": "Searching & downloading ({limit}): {query}...",
        "status_loaded": "Loaded: {found}/{limit} ({source}). Drag to box or double-click",
        "status_applied": "Applied: {name}",
        "status_cache_cleared": "Cache cleared ({count} files)",
        "status_history_cleared": "Search history cleared",
        "status_reset": "Settings reset to defaults",
        "err_empty_query": "Enter a search query first",
        "err_rate_limit": "Rate limited (429). Wait a bit or switch source",
        "err_search": "Search error: {err}",
        "err_file_missing": "File not found",
        "err_format": "Requires .jpg, .png, .bmp, or .webp",
        "err_wallpaper": "Failed to set wallpaper",
        "no_results": "Nothing loaded. Try another query or source.",
        "wallpaper_default": "Wallpaper {idx}",
        "settings_win_title": "Settings",
        "sec_appearance": "Appearance & Language",
        "theme_label": "Theme:",
        "theme_dark_bw": "B&W Dark",
        "theme_light_bw": "B&W Light",
        "theme_graphite": "Graphite",
        "theme_noir_contrast": "High-Contrast Noir",
        "theme_warm_paper": "Warm Paper",
        "theme_liquid_glass": "Liquid Glass",
        "theme_custom": "Custom Theme",
        "lang_label": "Language:",
        "sec_custom_colors": "Custom Theme Colors",
        "col_bg": "Background:",
        "col_panel": "Panels:",
        "col_card": "Cards:",
        "col_fg": "Text:",
        "col_muted": "Muted text:",
        "col_border": "Borders:",
        "col_btn_bg": "Buttons:",
        "col_btn_fg": "Button text:",
        "sec_behavior": "Grid, History & Behavior",
        "cols_label": "Grid columns:",
        "card_size_label": "Preview size:",
        "size_small": "Small",
        "size_medium": "Medium",
        "size_large": "Large",
        "wide_only_label": "Prefer wide/landscape images for desktop",
        "always_on_top_label": "Keep window always on top",
        "auto_clear_label": "Clear cache before each new search",
        "confirm_apply_label": "Ask confirmation before setting wallpaper",
        "history_info": "History entries: {count}",
        "clear_history_btn": "Clear History",
        "cache_info": "Cache: {count} files ({size_mb:.1f} MB)",
        "reset_btn": "Reset",
        "save_close_btn": "Save & Close",
        "confirm_title": "Confirm",
        "confirm_msg": "Set \"{name}\" as desktop wallpaper?",
        "warn_format_title": "Invalid Format",
        "warn_format_msg": "Drop an image file (.jpg, .jpeg, .png, .bmp, or .webp).",
        "err_apply_title": "Error",
        "err_apply_msg": "Could not set wallpaper:\n{err}",
    },
}

DEFAULT_CONFIG = {
    "wallpaper_mode": MODES_LIST[0],
    "results_limit": 12,
    "source": "auto",
    "theme": "dark_bw",
    "lang": "ru",
    "auto_clear_cache": False,
    "confirm_before_apply": False,
    "always_on_top": False,
    "prefer_landscape": False,
    "grid_cols": 4,
    "card_size": "medium",
    "custom_colors": dict(DEFAULT_CUSTOM_COLORS),
    "search_history": [],
}

MIN_LIMIT = 10
MAX_LIMIT = 20
MAX_HISTORY = 25
QUICK_QUERIES = ["cyberpunk", "minimalist dark", "forest mist", "space", "cars"]

os.makedirs(CACHE_DIR, exist_ok=True)
config = dict(DEFAULT_CONFIG)
config["custom_colors"] = dict(DEFAULT_CUSTOM_COLORS)
config["search_history"] = []
last_items = []
thumb_references = []
dragged_local_path = None
drag_ghost = None
settings_win = None
settings_cache_label = None
settings_history_label = None
SEARCH_CACHE = {}
last_request_ts = 0.0
cooldown_until = {"wikimedia": 0.0, "wallhaven": 0.0}


def tr(key, **kwargs):
  lang = config.get("lang", "ru")
  table = TRANSLATIONS.get(lang, TRANSLATIONS["ru"])
  text = table.get(key, TRANSLATIONS["ru"].get(key, key))
  return text.format(**kwargs) if kwargs else text


def _is_dark_hex(hex_color):
  try:
    h = hex_color.lstrip("#")
    if len(h) != 6:
      return True
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    luminance = 0.299 * r + 0.587 * g + 0.114 * b
    return luminance < 128
  except Exception:
    return True


def build_custom_palette(custom_map):
  c = dict(DEFAULT_CUSTOM_COLORS)
  if isinstance(custom_map, dict):
    for k, v in custom_map.items():
      if isinstance(v, str) and v.startswith("#") and len(v) in (4, 7):
        c[k] = v
  dark_bg = _is_dark_hex(c["bg"])
  return {
      "bg": c["bg"],
      "fg": c["fg"],
      "panel": c["panel"],
      "card": c["card"],
      "border": c["border"],
      "muted": c["muted"],
      "btn_bg": c["btn_bg"],
      "btn_fg": c["btn_fg"],
      "btn_active": "#CCCCCC" if _is_dark_hex(c["btn_bg"]) else "#333333",
      "select_bg": c["btn_bg"],
      "select_fg": c["btn_fg"],
      "error": "#FF6666" if dark_bg else "#CC0000",
      "glass": False,
  }


def palette():
  t = config.get("theme", "dark_bw")
  if t == "custom":
    return build_custom_palette(config.get("custom_colors"))
  return PRESET_THEMES.get(t, PRESET_THEMES["dark_bw"])


def apply_windows_glass_effect(target_win, enable):
  """Пытается включить акриловое/стеклянное размытие окна Windows (DWM)."""
  if os.name != "nt":
    return
  try:
    target_win.update_idletasks()
    hwnd = target_win.winfo_id()
    root_hwnd = ctypes.windll.user32.GetAncestor(hwnd, 2) or hwnd

    backdrop_type = ctypes.c_int(3 if enable else 1)
    ctypes.windll.dwmapi.DwmSetWindowAttribute(
        root_hwnd,
        38,
        ctypes.byref(backdrop_type),
        ctypes.sizeof(backdrop_type),
    )

    class ACCENT_POLICY(ctypes.Structure):
      _fields_ = [
          ("AccentState", ctypes.c_int),
          ("AccentFlags", ctypes.c_int),
          ("GradientColor", ctypes.c_uint),
          ("AnimationId", ctypes.c_int),
      ]

    class WINDOWCOMPOSITIONATTRIBDATA(ctypes.Structure):
      _fields_ = [
          ("Attribute", ctypes.c_int),
          ("Data", ctypes.c_void_p),
          ("SizeOfData", ctypes.c_size_t),
      ]

    accent = ACCENT_POLICY()
    accent.AccentState = 3 if enable else 0
    accent.AccentFlags = 2 if enable else 0
    accent.GradientColor = 0x99121824 if enable else 0
    accent.AnimationId = 0

    data = WINDOWCOMPOSITIONATTRIBDATA()
    data.Attribute = 19
    data.Data = ctypes.cast(ctypes.pointer(accent), ctypes.c_void_p)
    data.SizeOfData = ctypes.sizeof(accent)

    ctypes.windll.user32.SetWindowCompositionAttribute(
        root_hwnd, ctypes.byref(data)
    )
  except Exception:
    pass


def save_config():
  try:
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
      json.dump(config, f, ensure_ascii=False, indent=2)
  except Exception as e:
    print(f"Ошибка сохранения конфига: {e}")


def load_config():
  merged = dict(DEFAULT_CONFIG)
  merged["custom_colors"] = dict(DEFAULT_CUSTOM_COLORS)
  merged["search_history"] = []
  if os.path.exists(CONFIG_FILE):
    try:
      with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
      if isinstance(data, dict):
        if data.get("wallpaper_mode") in MODES_LIST:
          merged["wallpaper_mode"] = data["wallpaper_mode"]
        lim = data.get("results_limit")
        if isinstance(lim, int) and MIN_LIMIT <= lim <= MAX_LIMIT:
          merged["results_limit"] = lim
        if data.get("source") in SOURCES_LIST:
          merged["source"] = data["source"]
        valid_themes = set(PRESET_THEMES.keys()) | {"custom"}
        if data.get("theme") in valid_themes:
          merged["theme"] = data["theme"]
        if data.get("lang") in TRANSLATIONS:
          merged["lang"] = data["lang"]
        for bkey in (
            "auto_clear_cache",
            "confirm_before_apply",
            "always_on_top",
            "prefer_landscape",
        ):
          if isinstance(data.get(bkey), bool):
            merged[bkey] = data[bkey]
        cols = data.get("grid_cols")
        if isinstance(cols, int) and cols in (3, 4, 5):
          merged["grid_cols"] = cols
        if data.get("card_size") in CARD_SIZES:
          merged["card_size"] = data["card_size"]
        if isinstance(data.get("custom_colors"), dict):
          for ck in DEFAULT_CUSTOM_COLORS:
            val = data["custom_colors"].get(ck)
            if isinstance(val, str) and val.startswith("#") and len(val) in (4, 7):
              merged["custom_colors"][ck] = val
        if isinstance(data.get("search_history"), list):
          cleaned = []
          for q in data["search_history"]:
            if isinstance(q, str):
              s = q.strip()
              if s and s not in cleaned:
                cleaned.append(s)
          merged["search_history"] = cleaned[:MAX_HISTORY]
    except Exception as e:
      print(f"Ошибка загрузки конфига: {e}")
  return merged


def add_to_history(query):
  q = query.strip()
  if not q:
    return
  hist = list(config.get("search_history") or [])
  hist = [item for item in hist if item.lower() != q.lower()]
  hist.insert(0, q)
  config["search_history"] = hist[:MAX_HISTORY]
  refresh_history_combobox()
  refresh_settings_history_label()


def clear_search_history():
  config["search_history"] = []
  save_config()
  refresh_history_combobox()
  refresh_settings_history_label()
  status_label.config(text=tr("status_history_cleared"), fg=palette()["fg"])


def refresh_history_combobox():
  hist = list(config.get("search_history") or [])
  placeholder = tr("history_placeholder")
  values = [placeholder] + hist if hist else [placeholder]
  history_combobox.config(values=values)
  history_var.set(placeholder)


def on_history_select(_event=None):
  chosen = history_var.get()
  if not chosen or chosen == tr("history_placeholder"):
    return
  search_entry.delete(0, tk.END)
  search_entry.insert(0, chosen)
  refresh_history_combobox()
  run_search()


def get_current_limit():
  try:
    val = int(limit_var.get())
    return max(MIN_LIMIT, min(MAX_LIMIT, val))
  except Exception:
    return DEFAULT_CONFIG["results_limit"]


def get_selected_source():
  label_to_key = {
      tr("src_auto"): "auto",
      tr("src_wallhaven"): "wallhaven",
      tr("src_wikimedia"): "wikimedia",
  }
  val = source_var.get()
  return label_to_key.get(val, val if val in SOURCES_LIST else "auto")


def sync_source_combobox_labels():
  key_to_label = {
      "auto": tr("src_auto"),
      "wallhaven": tr("src_wallhaven"),
      "wikimedia": tr("src_wikimedia"),
  }
  cur_key = config.get("source", "auto")
  source_combobox.config(values=list(key_to_label.values()))
  source_var.set(key_to_label.get(cur_key, tr("src_auto")))


def get_cache_stats():
  count = 0
  total_bytes = 0
  if os.path.isdir(CACHE_DIR):
    for name in os.listdir(CACHE_DIR):
      p = os.path.join(CACHE_DIR, name)
      if os.path.isfile(p):
        count += 1
        try:
          total_bytes += os.path.getsize(p)
        except OSError:
          pass
  return count, total_bytes / (1024 * 1024)


def clear_cache_files():
  SEARCH_CACHE.clear()
  removed = 0
  if os.path.isdir(CACHE_DIR):
    for name in os.listdir(CACHE_DIR):
      p = os.path.join(CACHE_DIR, name)
      if os.path.isfile(p):
        try:
          os.remove(p)
          removed += 1
        except OSError:
          pass
  return removed


def on_clear_cache_click():
  removed = clear_cache_files()
  status_label.config(
      text=tr("status_cache_cleared", count=removed),
      fg=palette()["fg"],
  )
  refresh_settings_cache_label()


def on_open_cache_click():
  os.makedirs(CACHE_DIR, exist_ok=True)
  try:
    os.startfile(CACHE_DIR)
  except Exception:
    subprocess.Popen(["explorer", CACHE_DIR], shell=False)


def set_wallpaper_with_mode(image_path, mode):
  abs_path = os.path.abspath(image_path)
  if not os.path.isfile(abs_path):
    return False, tr("err_file_missing")

  try:
    key = winreg.OpenKey(
        winreg.HKEY_CURRENT_USER,
        r"Control Panel\Desktop",
        0,
        winreg.KEY_SET_VALUE,
    )

    if mode == "Заполнение (Fill)":
      winreg.SetValueEx(key, "WallpaperStyle", 0, winreg.REG_SZ, "10")
      winreg.SetValueEx(key, "TileWallpaper", 0, winreg.REG_SZ, "0")
    elif mode == "Вписать (Fit)":
      winreg.SetValueEx(key, "WallpaperStyle", 0, winreg.REG_SZ, "6")
      winreg.SetValueEx(key, "TileWallpaper", 0, winreg.REG_SZ, "0")
    elif mode == "Растянуть (Stretch)":
      winreg.SetValueEx(key, "WallpaperStyle", 0, winreg.REG_SZ, "2")
      winreg.SetValueEx(key, "TileWallpaper", 0, winreg.REG_SZ, "0")

    winreg.CloseKey(key)

    result = ctypes.windll.user32.SystemParametersInfoW(20, 0, abs_path, 3)
    if not result:
      return False, tr("err_wallpaper")
    return True, ""
  except Exception as e:
    return False, str(e)


def parse_dropped_file(raw_data):
  raw = raw_data.strip()
  if not raw:
    return ""
  if raw.startswith("{"):
    end_idx = raw.find("}")
    if end_idx != -1:
      return raw[1:end_idx]
  return raw.split()[0]


def apply_wallpaper_file(file_path):
  p = palette()
  if not file_path or not os.path.isfile(file_path):
    status_label.config(text=tr("err_file_missing"), fg=p["error"])
    return

  if not file_path.lower().endswith((".jpg", ".jpeg", ".png", ".bmp", ".webp")):
    status_label.config(text=tr("err_format"), fg=p["error"])
    messagebox.showwarning(tr("warn_format_title"), tr("warn_format_msg"))
    return

  file_name = os.path.basename(file_path)
  if config.get("confirm_before_apply"):
    ok = messagebox.askyesno(
        tr("confirm_title"), tr("confirm_msg", name=file_name)
    )
    if not ok:
      return

  current_mode = mode_combobox.get()
  success, error_msg = set_wallpaper_with_mode(file_path, current_mode)

  if success:
    config["wallpaper_mode"] = current_mode
    config["results_limit"] = get_current_limit()
    config["source"] = get_selected_source()
    save_config()
    status_label.config(text=tr("status_applied", name=file_name), fg=p["fg"])
  else:
    status_label.config(text=tr("err_wallpaper"), fg=p["error"])
    messagebox.showerror(
        tr("err_apply_title"), tr("err_apply_msg", err=error_msg)
    )


def set_drop_highlight(active):
  p = palette()
  if active:
    drop_canvas.itemconfig(drop_rect_id, outline=p["btn_bg"], width=3)
    drop_canvas.itemconfig(drop_text_id, text=tr("drop_active_text"), fill=p["fg"])
  else:
    drop_canvas.itemconfig(drop_rect_id, outline=p["border"], width=2)
    drop_canvas.itemconfig(drop_text_id, text=tr("drop_text"), fill=p["fg"])


def drop_event(event):
  set_drop_highlight(False)
  if dragged_local_path and os.path.isfile(dragged_local_path):
    path_to_use = dragged_local_path
    clear_internal_drag()
    apply_wallpaper_file(path_to_use)
    return

  file_path = parse_dropped_file(event.data)
  apply_wallpaper_file(file_path)


def on_main_controls_change(_event=None):
  config["wallpaper_mode"] = mode_combobox.get()
  config["results_limit"] = get_current_limit()
  config["source"] = get_selected_source()
  save_config()


def select_quick_query(q):
  search_entry.delete(0, tk.END)
  search_entry.insert(0, q)
  run_search()


def clear_search_query():
  search_entry.delete(0, tk.END)
  search_entry.focus_set()


# --- Поиск и загрузка с защитой от 429 и дисковым кэшем ---
def _pace_request(min_interval=0.45):
  global last_request_ts
  now = time.monotonic()
  diff = now - last_request_ts
  if diff < min_interval:
    time.sleep(min_interval - diff)
  last_request_ts = time.monotonic()


def _parse_retry_after(exc):
  try:
    hdr = exc.headers.get("Retry-After") if getattr(exc, "headers", None) else None
    if hdr:
      return max(3.0, min(30.0, float(hdr)))
  except Exception:
    pass
  return 10.0


def _disk_cache_path(cache_key):
  digest = hashlib.sha256(cache_key.encode("utf-8")).hexdigest()[:16]
  return os.path.join(CACHE_DIR, f"search_{digest}.json")


def _load_disk_search_cache(cache_key):
  p = _disk_cache_path(cache_key)
  if os.path.isfile(p):
    try:
      with open(p, "r", encoding="utf-8") as f:
        payload = json.load(f)
      if isinstance(payload, dict) and isinstance(payload.get("items"), list):
        return payload.get("source", "Cache"), payload["items"]
    except Exception:
      pass
  return None


def _save_disk_search_cache(cache_key, source_name, items):
  p = _disk_cache_path(cache_key)
  try:
    with open(p, "w", encoding="utf-8") as f:
      json.dump({"source": source_name, "items": items}, f, ensure_ascii=False)
  except Exception:
    pass


def search_wikimedia(query, fetch_count=20):
  if time.monotonic() < cooldown_until["wikimedia"]:
    raise urllib.error.HTTPError(
        "https://commons.wikimedia.org", 429, "Too Many Requests", {}, None
    )

  _pace_request(0.5)
  params = urllib.parse.urlencode({
      "action": "query",
      "format": "json",
      "generator": "search",
      "gsrnamespace": "6",
      "gsrsearch": query,
      "gsrlimit": min(max(fetch_count, 10), 25),
      "prop": "imageinfo",
      "iiprop": "url|mime",
      "iiurlwidth": "960",
      "origin": "*",
  })
  url = f"https://commons.wikimedia.org/w/api.php?{params}"
  req = urllib.request.Request(
      url,
      headers={
          "User-Agent": (
              "BWWallpaperDrop/1.6 (vibe-coded desktop utility; Python)"
          )
      },
  )

  try:
    with urllib.request.urlopen(req, timeout=10) as resp:
      data = json.loads(resp.read().decode("utf-8"))
  except urllib.error.HTTPError as e:
    if e.code == 429:
      cooldown_until["wikimedia"] = time.monotonic() + _parse_retry_after(e)
    raise

  pages = data.get("query", {}).get("pages", {})
  results = []
  for page in pages.values():
    infos = page.get("imageinfo") or []
    if not infos:
      continue
    info = infos[0]
    mime = (info.get("mime") or "").lower()
    if mime not in ("image/jpeg", "image/png", "image/webp", "image/bmp"):
      continue
    full_url = info.get("url")
    thumb_url = info.get("thumburl") or full_url
    title = (page.get("title") or "").removeprefix("File:").strip()
    if full_url or thumb_url:
      results.append({
          "title": title,
          "url": full_url,
          "thumbnail": thumb_url,
      })
  return results


def search_wallhaven(query, fetch_count=24):
  if time.monotonic() < cooldown_until["wallhaven"]:
    raise urllib.error.HTTPError(
        "https://wallhaven.cc", 429, "Too Many Requests", {}, None
    )

  _pace_request(1.4)
  params = {
      "q": query,
      "purity": "100",
      "sorting": "relevance",
  }
  if config.get("prefer_landscape"):
    params["ratios"] = "16x9,16x10,21x9"

  url = f"https://wallhaven.cc/api/v1/search?{urllib.parse.urlencode(params)}"
  req = urllib.request.Request(
      url,
      headers={
          "User-Agent": (
              "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
          )
      },
  )

  try:
    with urllib.request.urlopen(req, timeout=10) as resp:
      data = json.loads(resp.read().decode("utf-8"))
  except urllib.error.HTTPError as e:
    if e.code == 429:
      cooldown_until["wallhaven"] = time.monotonic() + _parse_retry_after(e)
    raise

  raw_list = data.get("data") or []
  results = []
  for item in raw_list[: max(fetch_count, 20)]:
    thumbs = item.get("thumbs") or {}
    thumb_url = thumbs.get("large") or thumbs.get("small")
    full_url = item.get("path") or thumb_url
    wid = item.get("id") or ""
    res_str = item.get("resolution") or ""
    title = f"WH {wid} {res_str}".strip()
    if full_url or thumb_url:
      results.append({
          "title": title,
          "url": full_url,
          "thumbnail": thumb_url,
      })
  return results


def search_images_api(query, fetch_count=20):
  wide_flag = "1" if config.get("prefer_landscape") else "0"
  src_mode = get_selected_source()
  cache_key = f"{src_mode}|{query.strip().lower()}|w={wide_flag}"

  if cache_key in SEARCH_CACHE:
    return SEARCH_CACHE[cache_key]

  disk_hit = _load_disk_search_cache(cache_key)
  if disk_hit:
    SEARCH_CACHE[cache_key] = disk_hit
    return disk_hit

  order = (
      ["wallhaven", "wikimedia"]
      if src_mode == "auto"
      else [src_mode]
  )

  last_error = None
  for src in order:
    try:
      if src == "wallhaven":
        items = search_wallhaven(query, fetch_count=fetch_count + 6)
        if items:
          out = ("Wallhaven", items)
          SEARCH_CACHE[cache_key] = out
          _save_disk_search_cache(cache_key, "Wallhaven", items)
          return out
      elif src == "wikimedia":
        items = search_wikimedia(query, fetch_count=fetch_count)
        if items:
          out = ("Wikimedia", items)
          SEARCH_CACHE[cache_key] = out
          _save_disk_search_cache(cache_key, "Wikimedia", items)
          return out
    except Exception as e:
      last_error = e
      continue

  if last_error is not None:
    raise last_error
  return (order[0].capitalize(), [])


def _try_download_single_url(url, target_base, timeout_s=12, delay_s=0.25):
  if not url:
    return None

  _pace_request(delay_s)
  req = urllib.request.Request(
      url,
      headers={
          "User-Agent": (
              "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
          ),
          "Accept": "image/*,*/*;q=0.8",
      },
  )
  with urllib.request.urlopen(req, timeout=timeout_s) as resp:
    content = resp.read()

  if len(content) < 512:
    return None

  tmp_path = target_base + ".bin"
  with open(tmp_path, "wb") as f:
    f.write(content)

  try:
    with Image.open(tmp_path) as img:
      img.verify()
    with Image.open(tmp_path) as img:
      w, h = img.size
      if config.get("prefer_landscape") and w < h:
        os.remove(tmp_path)
        return None
      fmt = (img.format or "JPEG").lower()
      ext = ".jpg" if fmt == "jpeg" else f".{fmt}"
      final_path = target_base + ext

    if os.path.exists(final_path):
      os.remove(final_path)
    os.replace(tmp_path, final_path)
    return final_path
  except Exception:
    if os.path.exists(tmp_path):
      os.remove(tmp_path)
    return None


def download_candidate(item, idx):
  primary_url = item.get("url")
  thumb_url = item.get("thumbnail")
  title = (item.get("title") or "").strip()

  # Сначала пробуем скачать полноразмерную картинку, при неудаче — превью
  if primary_url:
    full_base = os.path.join(CACHE_DIR, f"full_{idx}")
    local_path = _try_download_single_url(
        primary_url, full_base, timeout_s=12, delay_s=0.25
    )
    if local_path:
      return (title, local_path)

  if thumb_url and thumb_url != primary_url:
    thumb_base = os.path.join(CACHE_DIR, f"thumb_{idx}")
    local_path = _try_download_single_url(
        thumb_url, thumb_base, timeout_s=8, delay_s=0.1
    )
    if local_path:
      return (title, local_path)

  return None


def start_internal_drag(event, local_path):
  global dragged_local_path, drag_ghost
  dragged_local_path = local_path
  p = palette()

  if drag_ghost is not None:
    drag_ghost.destroy()

  drag_ghost = tk.Toplevel(window)
  drag_ghost.overrideredirect(True)
  drag_ghost.attributes("-topmost", True)
  drag_ghost.attributes("-alpha", 0.9)
  tk.Label(
      drag_ghost,
      text=f"  {os.path.basename(local_path)}  ",
      bg=p["btn_bg"],
      fg=p["btn_fg"],
      font=("Segoe UI", 9, "bold"),
      padx=6,
      pady=3,
  ).pack()
  drag_ghost.geometry(f"+{event.x_root + 12}+{event.y_root + 12}")


def move_internal_drag(event):
  if drag_ghost is not None:
    drag_ghost.geometry(f"+{event.x_root + 12}+{event.y_root + 12}")

  x1 = drop_canvas.winfo_rootx()
  y1 = drop_canvas.winfo_rooty()
  x2 = x1 + drop_canvas.winfo_width()
  y2 = y1 + drop_canvas.winfo_height()
  over = x1 <= event.x_root <= x2 and y1 <= event.y_root <= y2
  set_drop_highlight(over)


def release_internal_drag(event):
  global dragged_local_path
  set_drop_highlight(False)
  if not dragged_local_path:
    return

  path_to_apply = dragged_local_path
  clear_internal_drag()

  x1 = drop_canvas.winfo_rootx()
  y1 = drop_canvas.winfo_rooty()
  x2 = x1 + drop_canvas.winfo_width()
  y2 = y1 + drop_canvas.winfo_height()

  if x1 <= event.x_root <= x2 and y1 <= event.y_root <= y2:
    apply_wallpaper_file(path_to_apply)


def clear_internal_drag():
  global dragged_local_path, drag_ghost
  dragged_local_path = None
  if drag_ghost is not None:
    drag_ghost.destroy()
    drag_ghost = None


def clear_results_widgets():
  thumb_references.clear()
  for widget in results_grid.winfo_children():
    widget.destroy()
  results_canvas.yview_moveto(0)


def _on_mousewheel(event):
  results_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")


def bind_mousewheel_recursive(widget):
  widget.bind("<MouseWheel>", _on_mousewheel, add="+")
  for child in widget.winfo_children():
    bind_mousewheel_recursive(child)


def render_results(items):
  global last_items
  last_items = list(items)
  clear_results_widgets()
  p = palette()

  if not items:
    tk.Label(
        results_grid,
        text=tr("no_results"),
        font=("Segoe UI", 9),
        bg=p["bg"],
        fg=p["muted"],
    ).grid(row=0, column=0, columnspan=4, pady=20)
    return

  cols_count = config.get("grid_cols", 4)
  thumb_w, thumb_h = CARD_SIZES.get(config.get("card_size", "medium"), (116, 68))

  for c in range(6):
    results_grid.columnconfigure(c, weight=0)
  for c in range(cols_count):
    results_grid.columnconfigure(c, weight=1)

  for idx, (title, local_path) in enumerate(items):
    row = idx // cols_count
    col = idx % cols_count

    card = tk.Frame(
        results_grid,
        bg=p["card"],
        highlightbackground=p["border"],
        highlightthickness=1,
        padx=4,
        pady=4,
    )
    card.grid(row=row, column=col, padx=4, pady=4, sticky="nsew")

    try:
      with Image.open(local_path) as img:
        img.thumbnail((thumb_w, thumb_h))
        photo = ImageTk.PhotoImage(img.convert("RGB"))
      thumb_references.append(photo)

      img_label = tk.Label(card, image=photo, bg=p["card"], cursor="hand2")
      img_label.pack()

      fallback_name = tr("wallpaper_default", idx=idx + 1)
      max_chars = max(10, thumb_w // 8)
      short_title = (
          (title[: max_chars - 1] + "…") if len(title) > max_chars else title
      )
      cap_label = tk.Label(
          card,
          text=short_title or fallback_name,
          font=("Segoe UI", 8),
          bg=p["card"],
          fg=p["fg"],
          cursor="hand2",
      )
      cap_label.pack(pady=(2, 0))

      for w in (card, img_label, cap_label):
        w.bind(
            "<ButtonPress-1>",
            lambda e, path=local_path: start_internal_drag(e, path),
        )
        w.bind("<B1-Motion>", move_internal_drag)
        w.bind("<ButtonRelease-1>", release_internal_drag)
        w.bind(
            "<Double-Button-1>",
            lambda _e, path=local_path: apply_wallpaper_file(path),
        )
    except Exception:
      continue

  results_grid.update_idletasks()
  results_canvas.configure(scrollregion=results_canvas.bbox("all"))
  bind_mousewheel_recursive(results_grid)
  refresh_settings_cache_label()


def run_search(_event=None):
  p = palette()
  query = search_entry.get().strip()
  if not query:
    status_label.config(text=tr("err_empty_query"), fg=p["error"])
    return

  add_to_history(query)

  if config.get("auto_clear_cache"):
    clear_cache_files()

  limit = get_current_limit()
  config["wallpaper_mode"] = mode_combobox.get()
  config["results_limit"] = limit
  config["source"] = get_selected_source()
  save_config()

  search_btn.config(state="disabled")
  status_label.config(
      text=tr("status_searching", limit=limit, query=query), fg=p["muted"]
  )
  clear_results_widgets()

  def worker():
    downloaded = []
    source_name = get_selected_source().capitalize()
    try:
      source_name, candidates = search_images_api(
          query, fetch_count=limit + 8
      )
      for i, item in enumerate(candidates):
        res = download_candidate(item, i)
        if res:
          downloaded.append(res)
        if len(downloaded) >= limit:
          break
    except urllib.error.HTTPError as e:
      cur_p = palette()
      msg = (
          tr("err_rate_limit")
          if e.code == 429
          else tr("err_search", err=str(e)[:45])
      )
      window.after(
          0,
          lambda m=msg, col=cur_p["error"]: (
              search_btn.config(state="normal"),
              status_label.config(text=m, fg=col),
          ),
      )
      return
    except Exception as e:
      cur_p = palette()
      window.after(
          0,
          lambda err=str(e), col=cur_p["error"]: (
              search_btn.config(state="normal"),
              status_label.config(
                  text=tr("err_search", err=err[:45]), fg=col
              ),
          ),
      )
      return

    cur_p = palette()
    window.after(
        0,
        lambda items=downloaded, src=source_name, col=cur_p["fg"]: (
            search_btn.config(state="normal"),
            render_results(items),
            status_label.config(
                text=tr(
                    "status_loaded", found=len(items), limit=limit, source=src
                ),
                fg=col,
            ),
        ),
    )

  threading.Thread(target=worker, daemon=True).start()


# --- Окно настроек (шестерёнка) ---
def refresh_settings_cache_label():
  if settings_cache_label is not None and settings_cache_label.winfo_exists():
    cnt, mb = get_cache_stats()
    settings_cache_label.config(text=tr("cache_info", count=cnt, size_mb=mb))


def refresh_settings_history_label():
  if (
      settings_history_label is not None
      and settings_history_label.winfo_exists()
  ):
    cnt = len(config.get("search_history") or [])
    settings_history_label.config(text=tr("history_info", count=cnt))


def open_settings_window():
  global settings_win, settings_cache_label, settings_history_label
  if settings_win is not None and settings_win.winfo_exists():
    settings_win.lift()
    settings_win.focus_force()
    return

  p = palette()
  win = tk.Toplevel(window)
  settings_win = win
  win.title(tr("settings_win_title"))
  win.geometry("440x580")
  win.minsize(400, 480)
  win.configure(bg=p["bg"])
  if config.get("always_on_top"):
    win.attributes("-topmost", True)
  apply_windows_glass_effect(win, bool(p.get("glass")))

  outer = tk.Frame(win, bg=p["bg"])
  outer.pack(fill="both", expand=True)

  s_canvas = tk.Canvas(outer, bg=p["bg"], highlightthickness=0)
  s_scroll = ttk.Scrollbar(outer, orient="vertical", command=s_canvas.yview)
  s_canvas.configure(yscrollcommand=s_scroll.set)
  s_scroll.pack(side="right", fill="y")
  s_canvas.pack(side="left", fill="both", expand=True)

  content = tk.Frame(s_canvas, bg=p["bg"])
  c_win = s_canvas.create_window((0, 0), window=content, anchor="nw")

  content.bind(
      "<Configure>",
      lambda _e: s_canvas.configure(scrollregion=s_canvas.bbox("all")),
  )
  s_canvas.bind(
      "<Configure>", lambda e: s_canvas.itemconfig(c_win, width=e.width)
  )
  s_canvas.bind(
      "<MouseWheel>",
      lambda e: s_canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"),
  )

  theme_choices = {
      tr("theme_dark_bw"): "dark_bw",
      tr("theme_light_bw"): "light_bw",
      tr("theme_graphite"): "graphite",
      tr("theme_noir_contrast"): "noir_contrast",
      tr("theme_warm_paper"): "warm_paper",
      tr("theme_liquid_glass"): "liquid_glass",
      tr("theme_custom"): "custom",
  }
  rev_theme_choices = {v: k for k, v in theme_choices.items()}

  lang_choices = {
      "Русский": "ru",
      "English": "en",
  }
  rev_lang_choices = {v: k for k, v in lang_choices.items()}

  size_choices = {
      tr("size_small"): "small",
      tr("size_medium"): "medium",
      tr("size_large"): "large",
  }
  rev_size_choices = {v: k for k, v in size_choices.items()}

  draft_custom = dict(config.get("custom_colors") or DEFAULT_CUSTOM_COLORS)

  tk.Label(
      content,
      text=tr("sec_appearance"),
      font=("Segoe UI", 10, "bold"),
      bg=p["bg"],
      fg=p["fg"],
  ).pack(anchor="w", padx=18, pady=(12, 6))

  row_theme = tk.Frame(content, bg=p["bg"])
  row_theme.pack(fill="x", padx=18, pady=3)
  tk.Label(
      row_theme,
      text=tr("theme_label"),
      font=("Segoe UI", 9),
      bg=p["bg"],
      fg=p["fg"],
      width=12,
      anchor="w",
  ).pack(side="left")
  theme_combo = ttk.Combobox(
      row_theme,
      values=list(theme_choices.keys()),
      style="BW.TCombobox",
      state="readonly",
      width=26,
  )
  theme_combo.pack(side="left")
  theme_combo.set(rev_theme_choices.get(config["theme"], tr("theme_dark_bw")))

  row_lang = tk.Frame(content, bg=p["bg"])
  row_lang.pack(fill="x", padx=18, pady=3)
  tk.Label(
      row_lang,
      text=tr("lang_label"),
      font=("Segoe UI", 9),
      bg=p["bg"],
      fg=p["fg"],
      width=12,
      anchor="w",
  ).pack(side="left")
  lang_combo = ttk.Combobox(
      row_lang,
      values=list(lang_choices.keys()),
      style="BW.TCombobox",
      state="readonly",
      width=26,
  )
  lang_combo.pack(side="left")
  lang_combo.set(rev_lang_choices.get(config["lang"], "Русский"))

  tk.Label(
      content,
      text=tr("sec_custom_colors"),
      font=("Segoe UI", 10, "bold"),
      bg=p["bg"],
      fg=p["fg"],
  ).pack(anchor="w", padx=18, pady=(12, 4))

  custom_box = tk.Frame(
      content,
      bg=p["panel"],
      highlightbackground=p["border"],
      highlightthickness=1,
      padx=10,
      pady=8,
  )
  custom_box.pack(fill="x", padx=18, pady=2)

  color_rows = [
      ("bg", tr("col_bg")),
      ("panel", tr("col_panel")),
      ("card", tr("col_card")),
      ("fg", tr("col_fg")),
      ("muted", tr("col_muted")),
      ("border", tr("col_border")),
      ("btn_bg", tr("col_btn_bg")),
      ("btn_fg", tr("col_btn_fg")),
  ]

  def pick_color(key, swatch_btn, hex_lbl):
    cur_hex = draft_custom.get(key, DEFAULT_CUSTOM_COLORS[key])
    picked = colorchooser.askcolor(color=cur_hex, title=tr("sec_custom_colors"))
    if picked and picked[1]:
      new_hex = picked[1].upper()
      draft_custom[key] = new_hex
      swatch_btn.config(bg=new_hex)
      hex_lbl.config(text=new_hex)
      theme_combo.set(tr("theme_custom"))

  for idx_c, (ckey, clabel) in enumerate(color_rows):
    r_idx = idx_c // 2
    c_idx = idx_c % 2
    cell = tk.Frame(custom_box, bg=p["panel"])
    cell.grid(row=r_idx, column=c_idx, sticky="w", padx=(0, 14), pady=2)

    tk.Label(
        cell,
        text=clabel,
        font=("Segoe UI", 8),
        bg=p["panel"],
        fg=p["fg"],
        width=11,
        anchor="w",
    ).pack(side="left")

    cur_c = draft_custom.get(ckey, DEFAULT_CUSTOM_COLORS[ckey])
    hex_lbl = tk.Label(
        cell,
        text=cur_c,
        font=("Consolas", 8),
        bg=p["panel"],
        fg=p["muted"],
        width=8,
        anchor="w",
    )
    swatch = tk.Button(
        cell,
        width=2,
        height=1,
        bg=cur_c,
        activebackground=cur_c,
        relief="solid",
        bd=1,
        cursor="hand2",
    )
    swatch.config(
        command=lambda k=ckey, sb=swatch, hl=hex_lbl: pick_color(k, sb, hl)
    )
    swatch.pack(side="left", padx=(0, 4))
    hex_lbl.pack(side="left")

  tk.Label(
      content,
      text=tr("sec_behavior"),
      font=("Segoe UI", 10, "bold"),
      bg=p["bg"],
      fg=p["fg"],
  ).pack(anchor="w", padx=18, pady=(12, 4))

  row_cols = tk.Frame(content, bg=p["bg"])
  row_cols.pack(fill="x", padx=18, pady=3)
  tk.Label(
      row_cols,
      text=tr("cols_label"),
      font=("Segoe UI", 9),
      bg=p["bg"],
      fg=p["fg"],
      width=16,
      anchor="w",
  ).pack(side="left")
  cols_combo = ttk.Combobox(
      row_cols,
      values=["3", "4", "5"],
      style="BW.TCombobox",
      state="readonly",
      width=6,
  )
  cols_combo.pack(side="left")
  cols_combo.set(str(config.get("grid_cols", 4)))

  row_size = tk.Frame(content, bg=p["bg"])
  row_size.pack(fill="x", padx=18, pady=3)
  tk.Label(
      row_size,
      text=tr("card_size_label"),
      font=("Segoe UI", 9),
      bg=p["bg"],
      fg=p["fg"],
      width=16,
      anchor="w",
  ).pack(side="left")
  size_combo = ttk.Combobox(
      row_size,
      values=list(size_choices.keys()),
      style="BW.TCombobox",
      state="readonly",
      width=14,
  )
  size_combo.pack(side="left")
  size_combo.set(
      rev_size_choices.get(config.get("card_size", "medium"), tr("size_medium"))
  )

  wide_var = tk.BooleanVar(value=config.get("prefer_landscape", False))
  tk.Checkbutton(
      content,
      text=tr("wide_only_label"),
      variable=wide_var,
      bg=p["bg"],
      fg=p["fg"],
      selectcolor=p["panel"],
      activebackground=p["bg"],
      activeforeground=p["fg"],
      font=("Segoe UI", 9),
  ).pack(anchor="w", padx=18, pady=(6, 2))

  topmost_var = tk.BooleanVar(value=config.get("always_on_top", False))
  tk.Checkbutton(
      content,
      text=tr("always_on_top_label"),
      variable=topmost_var,
      bg=p["bg"],
      fg=p["fg"],
      selectcolor=p["panel"],
      activebackground=p["bg"],
      activeforeground=p["fg"],
      font=("Segoe UI", 9),
  ).pack(anchor="w", padx=18, pady=2)

  auto_clear_var = tk.BooleanVar(value=config.get("auto_clear_cache", False))
  tk.Checkbutton(
      content,
      text=tr("auto_clear_label"),
      variable=auto_clear_var,
      bg=p["bg"],
      fg=p["fg"],
      selectcolor=p["panel"],
      activebackground=p["bg"],
      activeforeground=p["fg"],
      font=("Segoe UI", 9),
  ).pack(anchor="w", padx=18, pady=2)

  confirm_var = tk.BooleanVar(
      value=config.get("confirm_before_apply", False)
  )
  tk.Checkbutton(
      content,
      text=tr("confirm_apply_label"),
      variable=confirm_var,
      bg=p["bg"],
      fg=p["fg"],
      selectcolor=p["panel"],
      activebackground=p["bg"],
      activeforeground=p["fg"],
      font=("Segoe UI", 9),
  ).pack(anchor="w", padx=18, pady=2)

  row_hist = tk.Frame(content, bg=p["bg"])
  row_hist.pack(fill="x", padx=18, pady=(8, 2))
  settings_history_label = tk.Label(
      row_hist,
      text="",
      font=("Segoe UI", 9),
      bg=p["bg"],
      fg=p["muted"],
  )
  settings_history_label.pack(side="left")
  tk.Button(
      row_hist,
      text=tr("clear_history_btn"),
      font=("Segoe UI", 8),
      bg=p["panel"],
      fg=p["fg"],
      activebackground=p["card"],
      activeforeground=p["fg"],
      highlightbackground=p["border"],
      highlightthickness=1,
      relief="flat",
      padx=8,
      pady=2,
      cursor="hand2",
      command=clear_search_history,
  ).pack(side="right")
  refresh_settings_history_label()

  settings_cache_label = tk.Label(
      content,
      text="",
      font=("Segoe UI", 9),
      bg=p["bg"],
      fg=p["muted"],
  )
  settings_cache_label.pack(anchor="w", padx=18, pady=(6, 4))
  refresh_settings_cache_label()

  def reset_all_settings():
    global config, settings_win
    kept_history = list(config.get("search_history") or [])
    config = dict(DEFAULT_CONFIG)
    config["custom_colors"] = dict(DEFAULT_CUSTOM_COLORS)
    config["search_history"] = kept_history
    mode_combobox.set(config["wallpaper_mode"])
    limit_var.set(str(config["results_limit"]))
    save_config()
    apply_theme_and_language()
    status_label.config(text=tr("status_reset"), fg=palette()["fg"])
    if last_items:
      render_results(last_items)
    if win.winfo_exists():
      win.destroy()
    settings_win = None

  def apply_and_close():
    global settings_win
    selected_theme_key = theme_choices.get(theme_combo.get(), "dark_bw")
    selected_lang_key = lang_choices.get(lang_combo.get(), "ru")
    selected_size_key = size_choices.get(size_combo.get(), "medium")
    try:
      selected_cols = int(cols_combo.get())
    except Exception:
      selected_cols = 4

    config["theme"] = selected_theme_key
    config["lang"] = selected_lang_key
    config["grid_cols"] = selected_cols
    config["card_size"] = selected_size_key
    config["custom_colors"] = dict(draft_custom)
    config["prefer_landscape"] = bool(wide_var.get())
    config["always_on_top"] = bool(topmost_var.get())
    config["auto_clear_cache"] = bool(auto_clear_var.get())
    config["confirm_before_apply"] = bool(confirm_var.get())
    save_config()

    apply_theme_and_language()
    if last_items:
      render_results(last_items)

    if win.winfo_exists():
      win.destroy()
    settings_win = None

  btn_row = tk.Frame(content, bg=p["bg"])
  btn_row.pack(pady=(10, 14))

  tk.Button(
      btn_row,
      text=tr("reset_btn"),
      font=("Segoe UI", 9),
      bg=p["panel"],
      fg=p["fg"],
      activebackground=p["card"],
      activeforeground=p["fg"],
      highlightbackground=p["border"],
      highlightthickness=1,
      relief="flat",
      padx=12,
      pady=5,
      cursor="hand2",
      command=reset_all_settings,
  ).pack(side="left", padx=(0, 8))

  tk.Button(
      btn_row,
      text=tr("save_close_btn"),
      font=("Segoe UI", 9, "bold"),
      bg=p["btn_bg"],
      fg=p["btn_fg"],
      activebackground=p["btn_active"],
      activeforeground=p["btn_fg"],
      relief="flat",
      padx=14,
      pady=5,
      cursor="hand2",
      command=apply_and_close,
  ).pack(side="left")


def apply_theme_and_language():
  p = palette()
  is_glass = bool(p.get("glass"))
  window.title(tr("title"))
  window.configure(bg=p["bg"])
  window.attributes("-topmost", bool(config.get("always_on_top", False)))
  window.attributes("-alpha", 0.94 if is_glass else 1.0)
  apply_windows_glass_effect(window, is_glass)

  style.configure(
      "BW.TCombobox",
      fieldbackground=p["panel"],
      background=p["panel"],
      foreground=p["fg"],
      arrowcolor=p["fg"],
      bordercolor=p["border"],
      lightcolor=p["bg"],
      darkcolor=p["bg"],
  )
  window.option_add("*TCombobox*Listbox.background", p["panel"])
  window.option_add("*TCombobox*Listbox.foreground", p["fg"])
  window.option_add("*TCombobox*Listbox.selectBackground", p["select_bg"])
  window.option_add("*TCombobox*Listbox.selectForeground", p["select_fg"])

  top_bar.config(bg=p["bg"])
  header_label.config(text=tr("header"), bg=p["bg"], fg=p["fg"])
  search_frame.config(bg=p["bg"])
  search_entry.config(
      bg=p["panel"],
      fg=p["fg"],
      insertbackground=p["fg"],
      highlightbackground=p["border"],
      highlightcolor=p["fg"],
  )
  refresh_history_combobox()
  clear_q_btn.config(
      bg=p["panel"],
      fg=p["muted"],
      activebackground=p["card"],
      activeforeground=p["fg"],
      highlightbackground=p["border"],
  )
  quick_frame.config(bg=p["bg"])
  for q_btn in quick_buttons:
    q_btn.config(
        bg=p["panel"],
        fg=p["muted"],
        activebackground=p["card"],
        activeforeground=p["fg"],
        highlightbackground=p["border"],
    )

  count_label.config(text=tr("count_label"), bg=p["bg"], fg=p["fg"])
  source_label.config(text=tr("source_label"), bg=p["bg"], fg=p["fg"])
  sync_source_combobox_labels()

  search_btn.config(
      text=tr("search_placeholder"),
      bg=p["btn_bg"],
      fg=p["btn_fg"],
      activebackground=p["btn_active"],
      activeforeground=p["btn_fg"],
  )
  settings_btn.config(
      text=tr("settings_btn"),
      bg=p["panel"],
      fg=p["fg"],
      activebackground=p["card"],
      activeforeground=p["fg"],
      highlightbackground=p["border"],
  )

  results_outer.config(bg=p["bg"], highlightbackground=p["border"])
  results_canvas.config(bg=p["bg"])
  results_grid.config(bg=p["bg"])

  drop_canvas.config(bg=p["panel"])
  drop_canvas.itemconfig(drop_rect_id, outline=p["border"], width=2)
  drop_canvas.itemconfig(drop_text_id, text=tr("drop_text"), fill=p["fg"])

  settings_frame.config(bg=p["bg"])
  mode_label.config(text=tr("mode_label"), bg=p["bg"], fg=p["fg"])
  open_cache_btn.config(
      text=tr("open_cache_btn"),
      bg=p["panel"],
      fg=p["fg"],
      activebackground=p["card"],
      activeforeground=p["fg"],
      highlightbackground=p["border"],
  )
  clear_cache_btn.config(
      text=tr("clear_cache_btn"),
      bg=p["panel"],
      fg=p["fg"],
      activebackground=p["card"],
      activeforeground=p["fg"],
      highlightbackground=p["border"],
  )
  status_label.config(bg=p["bg"], fg=p["muted"])


# --- Инициализация главного окна ---
config = load_config()

window = TkinterDnD.Tk()
window.geometry("690x660")
window.minsize(600, 540)

style = ttk.Style()
style.theme_use("alt")

top_bar = tk.Frame(window)
top_bar.pack(fill="x", padx=20, pady=(12, 6))

header_label = tk.Label(top_bar, font=("Segoe UI", 14, "bold"))
header_label.pack(side="left", expand=True)

settings_btn = tk.Button(
    top_bar,
    font=("Segoe UI", 11, "bold"),
    relief="flat",
    highlightthickness=1,
    padx=8,
    pady=2,
    cursor="hand2",
    command=open_settings_window,
)
settings_btn.pack(side="right")

search_frame = tk.Frame(window)
search_frame.pack(padx=20, fill="x")

search_entry = tk.Entry(
    search_frame,
    font=("Segoe UI", 10),
    relief="flat",
    highlightthickness=1,
)
search_entry.pack(side="left", fill="x", expand=True, ipady=4, padx=(0, 4))
search_entry.bind("<Return>", run_search)

history_var = tk.StringVar()
history_combobox = ttk.Combobox(
    search_frame,
    textvariable=history_var,
    style="BW.TCombobox",
    state="readonly",
    width=12,
)
history_combobox.pack(side="left", padx=(0, 4))
history_combobox.bind("<<ComboboxSelected>>", on_history_select)

clear_q_btn = tk.Button(
    search_frame,
    text="✕",
    font=("Segoe UI", 9),
    relief="flat",
    highlightthickness=1,
    padx=6,
    pady=3,
    cursor="hand2",
    command=clear_search_query,
)
clear_q_btn.pack(side="left", padx=(0, 8))

count_label = tk.Label(search_frame, font=("Segoe UI", 9))
count_label.pack(side="left", padx=(0, 4))

limit_var = tk.StringVar(value=str(config["results_limit"]))
limit_values = [str(n) for n in range(MIN_LIMIT, MAX_LIMIT + 1)]
limit_combobox = ttk.Combobox(
    search_frame,
    textvariable=limit_var,
    values=limit_values,
    style="BW.TCombobox",
    state="readonly",
    width=4,
)
limit_combobox.pack(side="left", padx=(0, 8))
limit_combobox.bind("<<ComboboxSelected>>", on_main_controls_change)

source_label = tk.Label(search_frame, font=("Segoe UI", 9))
source_label.pack(side="left", padx=(0, 4))

source_var = tk.StringVar(value=config.get("source", "auto"))
source_combobox = ttk.Combobox(
    search_frame,
    textvariable=source_var,
    style="BW.TCombobox",
    state="readonly",
    width=10,
)
source_combobox.pack(side="left", padx=(0, 8))
source_combobox.bind("<<ComboboxSelected>>", on_main_controls_change)

search_btn = tk.Button(
    search_frame,
    font=("Segoe UI", 9, "bold"),
    relief="flat",
    padx=12,
    pady=4,
    cursor="hand2",
    command=run_search,
)
search_btn.pack(side="right")

quick_frame = tk.Frame(window)
quick_frame.pack(padx=20, pady=(6, 0), fill="x")
quick_buttons = []
for q_word in QUICK_QUERIES:
  qb = tk.Button(
      quick_frame,
      text=q_word,
      font=("Segoe UI", 8),
      relief="flat",
      highlightthickness=1,
      padx=7,
      pady=1,
      cursor="hand2",
      command=lambda w=q_word: select_quick_query(w),
  )
  qb.pack(side="left", padx=(0, 6))
  quick_buttons.append(qb)

results_outer = tk.Frame(window, highlightthickness=1)
results_outer.pack(pady=(8, 6), padx=20, fill="both", expand=True)

results_canvas = tk.Canvas(results_outer, highlightthickness=0, height=250)
results_scrollbar = ttk.Scrollbar(
    results_outer, orient="vertical", command=results_canvas.yview
)
results_canvas.configure(yscrollcommand=results_scrollbar.set)

results_scrollbar.pack(side="right", fill="y")
results_canvas.pack(side="left", fill="both", expand=True)

results_grid = tk.Frame(results_canvas)
results_window_id = results_canvas.create_window(
    (0, 0), window=results_grid, anchor="nw"
)


def _on_grid_configure(_event):
  results_canvas.configure(scrollregion=results_canvas.bbox("all"))


def _on_canvas_configure(event):
  results_canvas.itemconfig(results_window_id, width=event.width)


results_grid.bind("<Configure>", _on_grid_configure)
results_canvas.bind("<Configure>", _on_canvas_configure)
results_canvas.bind("<MouseWheel>", _on_mousewheel)

drop_canvas = tk.Canvas(window, width=460, height=80, highlightthickness=0)
drop_canvas.pack(pady=6)

drop_rect_id = drop_canvas.create_rectangle(
    4, 4, 456, 76, width=2, dash=(6, 4)
)
drop_text_id = drop_canvas.create_text(
    230, 40, text="", font=("Segoe UI", 10, "bold")
)

settings_frame = tk.Frame(window)
settings_frame.pack(pady=(4, 2))

mode_label = tk.Label(settings_frame, font=("Segoe UI", 10))
mode_label.pack(side="left", padx=(0, 8))

mode_combobox = ttk.Combobox(
    settings_frame,
    values=MODES_LIST,
    style="BW.TCombobox",
    state="readonly",
    width=20,
)
mode_combobox.pack(side="left", padx=(0, 8))
mode_combobox.set(config["wallpaper_mode"])
mode_combobox.bind("<<ComboboxSelected>>", on_main_controls_change)

open_cache_btn = tk.Button(
    settings_frame,
    font=("Segoe UI", 9),
    relief="flat",
    highlightthickness=1,
    padx=8,
    pady=3,
    cursor="hand2",
    command=on_open_cache_click,
)
open_cache_btn.pack(side="left", padx=(0, 6))

clear_cache_btn = tk.Button(
    settings_frame,
    font=("Segoe UI", 9),
    relief="flat",
    highlightthickness=1,
    padx=8,
    pady=3,
    cursor="hand2",
    command=on_clear_cache_click,
)
clear_cache_btn.pack(side="left")

status_label = tk.Label(window, font=("Segoe UI", 9))
status_label.pack(pady=(6, 10))

apply_theme_and_language()
status_label.config(text=tr("status_ready"))

drop_canvas.drop_target_register(DND_FILES)
drop_canvas.dnd_bind("<<Drop>>", drop_event)
drop_canvas.dnd_bind("<<DragEnter>>", lambda _e: set_drop_highlight(True))
drop_canvas.dnd_bind("<<DragLeave>>", lambda _e: set_drop_highlight(False))

window.mainloop()