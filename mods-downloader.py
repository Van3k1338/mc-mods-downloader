import os
import logging
import requests
import customtkinter as ctk
from tkinter import filedialog, messagebox
from threading import Thread
import json
import locale

# Настройка логирования
logging.basicConfig(
    filename="mod_downloader_errors.log",
    level=logging.ERROR,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8"
)

HEADERS = {
    'User-Agent': 'MinecraftModDownloader/3.0 (private_user_script)',
    'Accept': 'application/json'
}
API_URL = "https://api.modrinth.com/v2"

# --- СЛОВАРЬ ЛОКАЛИЗАЦИИ ---
LOCALIZATION = {
    "ru": {
        "title": "🌸 Загрузчик Модов Modrinth 🌸",
        "version_label": "Введите версию игры (напр. 1.20.1):",
        "folder_label": "Папка для сохранения модов:",
        "browse_btn": "Обзор...",
        "mods_count_empty": "Модов в списке: 0 (Загрузите JSON)",
        "mods_count_loaded": "Модов в списке: {count} (Пользовательский JSON)",
        "load_json_btn": "Загрузить свой список модов (JSON)",
        "start_btn": "Начать загрузку",
        "ready_status": "Система готова к работе. Загрузите JSON-файл.",
        "lang_label": "Язык / Language:",
        "theme_label": "Тема / Theme:",
        "theme_light": "Светлая",
        "theme_dark": "Тёмная",
        "success_title": "Успех",
        "error_title": "Ошибка",
        "done_title": "Готово!",
        "file_not_found": "❌ Ошибка: Файл не найден.",
        "invalid_json": "❌ Ошибка: Неверный формат JSON файла.",
        "empty_list": "Список модов в JSON файле пуст.",
        "json_success": "✅ Загружен список модов из {file} ({count} шт.).",
        "fill_fields_err": "Пожалуйста, укажите версию и папку для сохранения!",
        "folder_not_exist": "Указанная папка не существует!",
        "empty_list_err": "Список модов пуст! Сначала загрузите JSON файл.",
        "download_start": "--- Начало загрузки для версии {version} ---",
        "searching": "Ищу {name} ({slug})...",
        "download_success": "✅ Успешно скачан: {filename}",
        "summary": "\\n--- Сводка ---",
        "summary_success": "Успешно скачано: {success}",
        "summary_failed": "Не удалось скачать: {failed} (подробности в логе)"
    },
    "en": {
        "title": "🌸 Modrinth Mod Downloader 🌸",
        "version_label": "Enter game version (e.g. 1.20.1):",
        "folder_label": "Folder to save mods:",
        "browse_btn": "Browse...",
        "mods_count_empty": "Mods in list: 0 (Load JSON)",
        "mods_count_loaded": "Mods in list: {count} (Custom JSON)",
        "load_json_btn": "Load custom mod list (JSON)",
        "start_btn": "Start Download",
        "ready_status": "System ready. Please load a JSON file.",
        "lang_label": "Language / Язык:",
        "theme_label": "Theme / Тема:",
        "theme_light": "Light",
        "theme_dark": "Dark",
        "success_title": "Success",
        "error_title": "Error",
        "done_title": "Done!",
        "file_not_found": "❌ Error: File not found.",
        "invalid_json": "❌ Error: Invalid JSON format.",
        "empty_list": "Mod list in JSON file is empty.",
        "json_success": "✅ Loaded mod list from {file} ({count} mods).",
        "fill_fields_err": "Please specify both version and save folder!",
        "folder_not_exist": "The specified folder does not exist!",
        "empty_list_err": "Mod list is empty! Load a JSON file first.",
        "download_start": "--- Start downloading for version {version} ---",
        "searching": "Searching for {name} ({slug})...",
        "download_success": "✅ Successfully downloaded: {filename}",
        "summary": "\\n--- Summary ---",
        "summary_success": "Successfully downloaded: {success}",
        "summary_failed": "Failed to download: {failed} (details in log)"
    }
}

class ModDownloaderApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # --- Определение системного языка ---
        try:
            sys_lang = locale.getdefaultlocale()[0]
            self.lang = "ru" if sys_lang and sys_lang.startswith("ru") else "en"
        except Exception:
            self.lang = "en"

        # Настройка окна
        self.title("Modrinth Downloader Pro")
        self.geometry("560x640")
        self.resizable(False, False)
        
        # Переменные
        self.folder_path = ctk.StringVar()
        self.current_mod_list = [] # Изначально дефолтного списка НЕТ
        self.num_mods_loaded = ctk.IntVar(value=0)

        # Конфигурация начальной темы (Светлая по умолчанию)
        ctk.set_appearance_mode("light")

        # --- Интерфейс ---
        # Заголовок
        self.label_title = ctk.CTkLabel(self, text="", font=("Arial", 20, "bold"), text_color=("#D15B8F", "#FF69B4"))
        self.label_title.pack(pady=15)

        # Блок настроек языка и темы (вверху)
        self.frame_settings = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_settings.pack(pady=5, fill="x", padx=40)

        self.label_lang = ctk.CTkLabel(self.frame_settings, text="", font=("Arial", 11))
        self.label_lang.grid(row=0, column=0, padx=5, sticky="w")
        self.combo_lang = ctk.CTkOptionMenu(self.frame_settings, values=["Русский", "English"], command=self.change_language)
        self.combo_lang.grid(row=0, column=1, padx=5, sticky="w")
        self.combo_lang.set("Русский" if self.lang == "ru" else "English")

        self.label_theme = ctk.CTkLabel(self.frame_settings, text="", font=("Arial", 11))
        self.label_theme.grid(row=0, column=2, padx=5, sticky="e")
        self.combo_theme = ctk.CTkOptionMenu(self.frame_settings, values=["Light", "Dark"], command=self.change_theme)
        self.combo_theme.grid(row=0, column=3, padx=5, sticky="e")
        self.combo_theme.set("Light")
        
        self.frame_settings.grid_columnconfigure((0,1,2,3), weight=1)

        # Поле ввода версии
        self.label_version = ctk.CTkLabel(self, text="", font=("Arial", 12))
        self.label_version.pack(pady=(15, 2))
        self.entry_version = ctk.CTkEntry(self, width=220, placeholder_text="1.20.1")
        self.entry_version.pack(pady=5)

        # Выбор папки
        self.label_folder = ctk.CTkLabel(self, text="", font=("Arial", 12))
        self.label_folder.pack(pady=(10, 2))
        
        self.frame_folder = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_folder.pack(pady=5)
        
        self.entry_folder = ctk.CTkEntry(self.frame_folder, textvariable=self.folder_path, width=320)
        self.entry_folder.pack(side="left", padx=5)
        
        self.btn_browse = ctk.CTkButton(self.frame_folder, text="", command=self.browse_folder)
        self.btn_browse.pack(side="left")

        # Информация о количестве загруженных модов
        self.label_mods_count = ctk.CTkLabel(self, font=("Arial", 12, "bold"))
        self.label_mods_count.pack(pady=10)
        
        # Кнопка Загрузить свой список модов
        self.btn_load_custom_list = ctk.CTkButton(self, text="", command=self.load_custom_mod_list, fg_color=("#FFB6C1", "#D15B8F"), hover_color=("#FF69B4", "#B04A76"), text_color=("#000000", "#FFFFFF"))
        self.btn_load_custom_list.pack(pady=5)

        # Кнопка СКАЧАТЬ
        self.btn_start = ctk.CTkButton(self, text="", font=("Arial", 14, "bold"), command=self.start_download_thread, fg_color="#E91E63", hover_color="#C2185B", text_color="#FFFFFF", height=40)
        self.btn_start.pack(pady=15)

        # Окно вывода логов
        self.textbox_log = ctk.CTkTextbox(self, width=480, height=150)
        self.textbox_log.pack(pady=10)
        
        # Инициализация текстов интерфейса на нужном языке
        self.update_ui_texts()

    def update_ui_texts(self):
        """Обновляет все тексты в интерфейсе в зависимости от выбранного self.lang"""
        t = LOCALIZATION[self.lang]
        
        self.label_title.configure(text=t["title"])
        self.label_lang.configure(text=t["lang_label"])
        self.label_theme.configure(text=t["theme_label"])
        self.label_version.configure(text=t["version_label"])
        self.label_folder.configure(text=t["folder_label"])
        self.btn_browse.configure(text=t["browse_btn"])
        self.btn_load_custom_list.configure(text=t["load_json_btn"])
        self.btn_start.configure(text=t["start_btn"])
        
        # Перевод Combo-боксов на основе выбранного языка
        self.combo_theme.configure(values=[t["theme_light"], t["theme_dark"]])
        if ctk.get_appearance_mode() == "Light":
            self.combo_theme.set(t["theme_light"])
        else:
            self.combo_theme.set(t["theme_dark"])

        # Обновление счетчика модов
        self._update_mods_count_label()
        
        # Мягкое обновление приветственного лога, если там ничего еще не происходило
        self.textbox_log.configure(state="normal")
        self.textbox_log.delete("1.0", "end")
        self.textbox_log.insert("0.0", t["ready_status"] + "\n")
        self.textbox_log.configure(state="disabled")

    def _update_mods_count_label(self):
        t = LOCALIZATION[self.lang]
        count = self.num_mods_loaded.get()
        if count == 0:
            self.label_mods_count.configure(text=t["mods_count_empty"], text_color=("#7F8C8D", "#BDC3C7"))
        else:
            self.label_mods_count.configure(text=t["mods_count_loaded"].format(count=count), text_color=("#2ECC71", "#2ECC71"))

    def change_language(self, selected_lang):
        self.lang = "ru" if selected_lang == "Русский" else "en"
        self.update_ui_texts()

    def change_theme(self, selected_theme):
        t = LOCALIZATION[self.lang]
        if selected_theme in ["Light", "Светлая"]:
            ctk.set_appearance_mode("light")
        else:
            ctk.set_appearance_mode("dark")

    def browse_folder(self):
        selected_dir = filedialog.askdirectory()
        if selected_dir:
            self.folder_path.set(selected_dir)

    def log(self, message):
        self.textbox_log.configure(state="normal")
        self.textbox_log.insert("end", message + "\n")
        self.textbox_log.see("end")
        self.textbox_log.configure(state="disabled")

    def load_custom_mod_list(self):
        t = LOCALIZATION[self.lang]
        file_path = filedialog.askopenfilename(
            title="Select JSON File" if self.lang == "en" else "Выберите JSON файл",
            filetypes=[("JSON files", "*.json")]
        )
        if not file_path:
            return

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                raw_mod_data = json.load(f)
            
            new_mod_list = []
            if isinstance(raw_mod_data, list):
                for item in raw_mod_data:
                    if isinstance(item, str):
                        new_mod_list.append({"name": item, "slug": item})
                    elif isinstance(item, dict) and "slug" in item:
                        name = item.get("name", item["slug"])
                        new_mod_list.append({"name": name, "slug": item["slug"]})
                    else:
                        raise ValueError("Invalid item format in JSON.")
            else:
                raise ValueError("JSON must be an array.")

            if not new_mod_list:
                raise ValueError(t["empty_list"])

            self.current_mod_list = new_mod_list
            self.num_mods_loaded.set(len(self.current_mod_list))
            self._update_mods_count_label()
            
            success_msg = t["json_success"].format(file=os.path.basename(file_path), count=len(self.current_mod_list))
            self.log(success_msg)
            messagebox.showinfo(t["success_title"], success_msg)

        except (json.JSONDecodeError, ValueError, FileNotFoundError) as e:
            err_text = t["invalid_json"] if isinstance(e, json.JSONDecodeError) else str(e)
            self.log(err_text)
            messagebox.showerror(t["error_title"], err_text)
            logging.error(f"Error loading JSON ({file_path}): {str(e)}")

    def start_download_thread(self):
        t = LOCALIZATION[self.lang]
        version = self.entry_version.get().strip()
        folder = self.folder_path.get().strip()

        if not version or not folder:
            messagebox.showerror(t["error_title"], t["fill_fields_err"])
            return

        if not os.path.exists(folder):
            messagebox.showerror(t["error_title"], t["folder_not_exist"])
            return

        if not self.current_mod_list:
            messagebox.showerror(t["error_title"], t["empty_list_err"])
            return

        self.btn_start.configure(state="disabled")
        Thread(target=self.download_mods, args=(version, folder), daemon=True).start()

    def download_mods(self, game_version, target_folder):
        t = LOCALIZATION[self.lang]
        self.log(t["download_start"].format(version=game_version))
        failed_count = 0
        success_count = 0

        for mod in self.current_mod_list:
            name = mod["name"]
            slug = mod["slug"]
            self.log(t["searching"].format(name=name, slug=slug))

            try:
                url = f"{API_URL}/project/{slug}/version"
                params = {"loaders": json.dumps(["fabric"]), "game_versions": json.dumps([game_version])}
                response = requests.get(url, headers=HEADERS, params=params, timeout=10)

                if response.status_code != 200:
                    raise Exception(f"API Error {response.status_code}")

                versions_data = response.json()
                if not versions_data:
                    raise Exception(f"No files for {game_version} (Fabric)")

                target_version = versions_data[0]
                file_info = next((f for f in target_version["files"] if f.get("primary")), target_version["files"][0])
                
                download_url = file_info["url"]
                filename = file_info["filename"]

                file_path = os.path.join(target_folder, filename)
                file_response = requests.get(download_url, headers=HEADERS, timeout=15)
                
                if file_response.status_code == 200:
                    with open(file_path, "wb") as f:
                        f.write(file_response.content)
                    self.log(t["download_success"].format(filename=filename))
                    success_count += 1
                else:
                    raise Exception(f"File download error: status {file_response.status_code}")

            except Exception as e:
                err_msg = f"❌ Error {name} ({slug}): {str(e)}"
                self.log(err_msg)
                logging.error(err_msg)
                failed_count += 1

        self.log(t["summary"])
        self.log(t["summary_success"].format(success=success_count))
        self.log(t["summary_failed"].format(failed=failed_count))
        
        self.btn_start.configure(state="normal")
        messagebox.showinfo(t["done_title"], f"{t['summary_success'].format(success=success_count)}\n{t['summary_failed'].format(failed=failed_count)}")

if __name__ == "__main__":
    app = ModDownloaderApp()
    app.mainloop()