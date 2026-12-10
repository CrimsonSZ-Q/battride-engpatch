import json

HINTS = {
    0: "If you get stuck in Chronicle Mode,\ntry tackling Rider Road!\nClearing it will boost your stats\nand reward you with rare Figures!",
    1: "Rumor has it there is an ultra-difficult Rider Road!\nThe tougher it is, the more luxurious\nthe figure rewards may be!?",
    2: "Clearing Rider Road with a high rank\nis said to trigger a treasure-filled Bonus Mission!?",
    3: "Chaining a 50+ Combo makes defeated enemies\ndrop Shop Points!",
    4: "The higher your Combo chain,\nthe more Shop Points you will earn!\nKeep chaining your combos as long as you can!",
    5: "Save up Shop Points and buy Figures!\nFigures are equipped with useful skills to help your battles!",
    6: "Holding an attack button unleashes powerful\n'Charge Attacks' and 'Special Attacks'.\nCheck the Special Moves list in the Pause Menu!",
    7: "Golden glowing 'Bike Circles' can only be collected on a bike.\nThey yield massive amounts of Shop Points!\nMaster your driving skills to collect them!",
    8: "Powerful enemy helicopters can be destroyed in one hit\nby ramming them with your bike!",
    9: "The Shop occasionally holds special sales!\nBe sure to buy plenty of items during sales!",
    10: "Ranged attacking enemies are very dangerous!\nTake them down first as soon as you encounter them!",
    11: "With Custom Soundtrack enabled,\nyou can play the game to your favorite tracks!",
    12: "When facing multiple bosses,\nfocus on taking them down one at a time!",
    13: "Press the R3 button to lock-on to a boss.\nFlick the Right Stick up or down\nto switch lock-on targets!",
    14: "When trapped in an enemy combo attack,\nuse Rider Glide to escape!",
    15: "Auto-Guard suffers Guard Crush much easier\nthan manual Guard, so be careful!",
    16: "When your health is critically low,\nthe Climax Gauge will gradually charge on its own!\nCharge up and aim for a dramatic comeback!",
    17: "When your attacks collide with an enemy's, a 'Clash' occurs!\nRapidly tap the □ button to win the clash\nand gain the advantage in battle!",
    18: "Braking while turning on a bike executes a 'Drift'.\nDrifting allows you to navigate sharp turns easily!",
    19: "To make a quick 180° turn on a bike,\npress the △ button to perform a 'Slide Turn'!",
    20: "You can view your past battle records in Data App mode!",
    21: "There are two types of Memory Pods: Destruction targets and Defense targets.\nDestruction target Memory Pods may release shockwaves\nto attack your character!",
    22: "Certain moves can easily shatter Memory Pods!\nTry out different moves while changing forms!"
}

with open('texts_json/common/common_gamehint_ja.json', 'r', encoding='utf-8') as f:
    d = json.load(f)

for e in d['entries']:
    idx = e['id']
    if idx in HINTS:
        e['en'] = HINTS[idx]

with open('texts_json/common/common_gamehint_ja.json', 'w', encoding='utf-8') as f:
    json.dump(d, f, ensure_ascii=False, indent=2)

print("Updated common_gamehint_ja.json successfully!")
