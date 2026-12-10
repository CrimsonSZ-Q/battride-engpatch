import json

TRANSLATIONS = {
    0: "Play missions following the story.",
    1: "Play missions with various special conditions.",
    2: "Select your favorite Rider and play any mission.",
    3: "View collected figures and battle records.",
    4: "Configure controls and game settings.",
    5: "Choose the scenario you want to play.",
    6: "Choose the mission you want to play.",
    7: "Prepare for the mission.",
    8: "Equip the cards you want to use.",
    9: "Equip the modules you want to use.",
    10: "Check special attack moves.",
    11: "Equip the skills you want to use.",
    12: "Check skill details.",
    13: "Select a mission to play.",
    14: "Select a character.",
    15: "View collected figures.",
    16: "Purchase items and unlockables at the Shop.",
    17: "Listen to unlocked music and sounds.",
    18: "Display player battle records.",
    19: "Select a figure to view. \ue00f:Select \ue004:Details \ue005:Back \ue006:Reset \ue007:Sort \ue001:Rotate \ue00a:Zoom In \ue008:Zoom Out",
    20: "Select an item to purchase.",
    21: "Select a track to play.",
    22: "View your past battle records.",
    23: "Select a setting item.",
    24: "Select a setting item.",
    25: "Select a setting item.",
    26: "Select a setting item.",
    27: "Select a setting item.",
    28: "Manage save data and auto-save settings.",
    29: "Select a playlist.",
    30: "Play BGM according to in-mission battle situations.",
    31: "Play BGM in order regardless of the battle situation.",
    32: "Select a song to assign.",
    33: "Select from in-game music tracks.",
    34: "Select from music files stored on system storage (HDD).",
    35: "Play single-player missions.",
    36: "Play two-player cooperative missions.",
    37: "Configure game settings.",
    38: "Configure Save / Load settings.",
    39: "Configure Custom Soundtrack settings.",
    40: "Configure controller settings.",
    41: "Configure camera settings.",
    42: "Configure sound settings.",
    43: "Configure camera vertical movement.",
    44: "Configure camera horizontal movement.",
    45: "Configure camera height auto-reset.",
    46: "Adjust BGM volume.",
    47: "Adjust SFX volume.",
    48: "Adjust Voice volume.",
    49: "\ue00f:Select \ue004:Confirm \ue005:Back",
    50: "\ue00f:Select \ue004:Confirm \ue005:Back \ue007:History",
    51: "\ue004:Next \ue00d:Skip",
    52: "\ue00f:Select \ue004:Confirm \ue005:Back \ue007:Random",
    53: "\ue00f:Select \ue004:Details \ue005:Back \ue006:Reset \ue007:Sort \ue001:Rotate \ue00a:Zoom In \ue008:Zoom Out",
    54: "\ue008/\ue00a:Change Ranking \ue005:Back",
    55: "\ue00f:Select \ue005:Back \ue00c:Default",
    56: "\ue00f:Select \ue005:Back",
    57: "\ue00f:Select \ue004:Edit \ue005:Back \ue007:Confirm",
    58: "\ue00f:Select \ue004:Confirm \ue005:Back \ue006:Play/Stop \ue007:ON/OFF",
    59: "\ue00f:Select \ue004:Confirm \ue005:Back \ue006:Play/Stop \ue008/\ue00a:Change Track",
    60: "\ue00f:Select \ue004:Confirm \ue005:Back \ue00d:Random",
    61: "\ue00f:Select \ue004:Confirm \ue005:Back \ue007:Toggle Effects",
    62: "\ue00f:Select \ue004:Confirm \ue005/\ue00d:Back",
    63: "\ue00d:Skip",
    64: "\ue005:Back",
    65: "\ue004:Next",
    66: "Select a figure to view. \ue00f:Select \ue004:Details \ue005:Back \ue006:Reset \ue007:Sort by Name \ue001:Rotate \ue00a:Zoom In \ue008:Zoom Out",
    67: "Select a figure to view. \ue00f:Select \ue004:Details \ue005:Back \ue006:Reset \ue007:Sort by Rank \ue001:Rotate \ue00a:Zoom In \ue008:Zoom Out",
    68: "Select a figure to view. \ue00f:Select \ue004:Details \ue005:Back \ue006:Reset \ue007:Default Order \ue001:Rotate \ue00a:Zoom In \ue008:Zoom Out",
    69: "\ue00f:Select \ue004:Confirm \ue005:Back \ue006:Play/Stop",
    70: "\ue00f:Select \ue004:Play/Stop \ue005:Back"
}

with open('texts_json/common/common_help_ja.json', 'r', encoding='utf-8') as f:
    d = json.load(f)

for e in d['entries']:
    idx = e['id']
    if idx in TRANSLATIONS:
        e['en'] = TRANSLATIONS[idx]

with open('texts_json/common/common_help_ja.json', 'w', encoding='utf-8') as f:
    json.dump(d, f, ensure_ascii=False, indent=2)

print("Updated common_help_ja.json successfully!")
