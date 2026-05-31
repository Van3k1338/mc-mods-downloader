# generate_mod_json.py - ЭТО ОТДЕЛЬНЫЙ ФАЙЛ, НЕ ВСТАВЛЯЙТЕ ЕГО В mods-downloader.py

import re
import json

mod_names_raw = """
AppleSkin
Bobby
C2ME (Chunk Pregenerator)
ClickCrystals
Cloth Config API
Concentration
marlow-crystal-optimizer
ebe
Entity Culling
Fabric API
Carpet Mod
ferrite-core
forcecloseworldloadingscreen
Gamma Utils
HitboxPlus
ImmediatelyFast
Infinite Music
inventoryhudplus
Krypton
Lithium
modelfix
modernfix
Mod Menu
MoreChatHistory
No Recipe Book
Nvidium
Reese's Sodium Options
shield-statuses
ShulkerBoxTooltip
Sodium Extra
Sodium
Status Effect Bars
Thorough Keybindings
time-changer
TotemCounter
Ukulib
ViaFabricPlus 
vmp-fabric
complete-shield-fixes
WI-Zoom 
"""

def generate_slug(name):
    """
    Генерирует "slug" из имени мода.
    """
    name = re.sub(r'\s*\(.*?\)\s*', '', name).strip() # Удаляем текст в скобках
    name = re.sub(r'[^\w\s-]', '', name).strip()    # Удаляем небуквенно-цифровые символы (кроме дефисов)
    name = re.sub(r'[\s-]+', '-', name).lower()     # Заменяем пробелы и дефисы на один дефис, в нижний регистр
    return name

mod_list_processed = []
for line in mod_names_raw.split('\n'):
    clean_name = line.replace('•', '').strip()
    if clean_name:
        mod_list_processed.append({
            "name": clean_name,
            "slug": generate_slug(clean_name)
        })

output_filename = "mods_list.json"
with open(output_filename, 'w', encoding='utf-8') as f:
    json.dump(mod_list_processed, f, indent=4, ensure_ascii=False)

print(f"Список модов успешно сохранен в файл: {output_filename}")