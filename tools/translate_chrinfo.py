import json

CHRINFO_001 = {
    0: "A character characterized by charged attacks for both normal and special moves.\nMake full use of charged attacks to aim for massive damage.\nBalanced 'Mighty', speed-type 'Dragon',\nranged 'Pegasus', and power-type 'Titan'.\nEach form has strengths and weaknesses, so switch between them\ndepending on the situation. Furthermore, dealing a certain amount of damage\nwith charged attacks allows any form to enter the Rising state.\nWhile in Rising state, the character's techniques\nreceive a dramatic boost in performance.\n'Ultimate Form' can wipe out mobs of enemies\ninstantly using 'Pyrokinesis'!",

    1: "A well-rounded character equipped with a versatile arsenal of accessible moves.\nCapable of changing between three forms:\n'Ground', 'Storm', and 'Flame'.\n'Ground Form' features exhilarating charged attacks and great balance.\n'Storm Form' excels in dashing power and high mobility.\n'Flame Form' boasts superior attack power and wide reach.\nSwitch between them to fit the battle situation.\nIn 'Shining Form', unleash lightning-fast consecutive attacks\nusing 'Shining Calibur Twin Mode'!",

    2: "While his standard attacks are modest, 'Dragreder's attacks\nare extraordinarily powerful! Summon and master Dragreder,\nfighting side-by-side to annihilate the enemy.\nIn addition to Dragreder, adapt to the battlefield\nusing a wide variety of Advent Cards like 'Sword Vent' and 'Guard Vent'.\n'Ryuki Survive' can wipe out all surrounding enemies\nwith 'Shoot Vent: Meteor Bullet'!\nFurthermore, 'Shoot Vent' is a formidable move\nthat keeps approaching enemies completely at bay!",

    3: "Possesses unique special moves that deliver immense satisfaction once mastered.\nUnderstand the properties of each attack to wipe out surrounding foes.\nNaturally, can transform into 'Axel Form'\nfor super high-speed movement for a limited time.\nIn Axel Form, his special moves change properties as well!\n'Blaster Form's 'Enhanced Crimson Smash'\nis a devastating ultimate attack that engulfs enemies across a wide area!\nAccess moves like 'Photon Buster' and 'Photon Breaker',\ngreatly strengthening both ground and aerial combat!",

    4: "A close-quarters combat expert equipped with excellent area-of-effect and dash attacks.\nHis signature trait is a diverse skillset powered by 'Rouse Cards'.\nUsing cards requires 'AP', which is accumulated\nby dealing damage to enemies. Each Rouse Card has distinct properties,\nso experiment with various combinations.\nIn 'Jack Form', take flight with elegant aerial combos and air dashes\nto overwhelm masses of enemies from above.\n'King Form' boasts incredibly high-powered finishers\nsuch as 'Straight Flush' and 'Four of a Kind'!",

    5: "Although his reach is short and special moves take practice,\nhis attack power and agility are top-tier.\nCan perform gliding actions and jump cancels,\nallowing for nimble hit-and-run tactics.\nHis special ability uses the Ongekiko drum to strike opponents.\nImmediately after attacking with the Ongekiko,\nthe power of special moves increases!\nIn 'Hibiki Kurenai', all moves receive a massive power-up!\nRapidly tap the button to rack up the hit count!\n'Armed Hibiki's 'Kishin Kakusei' reigns supreme in wide range and extreme firepower!\nWhile in Armed Hibiki, the reach of normal attacks expands tremendously!",

    6: "Possesses 'Clock Up', allowing movement so rapid that the surroundings appear in slow motion.\nDuring Clock Up, continuously landing attacks extends the active duration,\nallowing you to deliver a relentless flurry of combos.\nCan also transform into 'Masked Form', which trades mobility for immense attack and defense.\nWhen in danger, switch to Masked Form to weather the storm.\n'Hyper Form's 'Maximum Hyper Cyclone'\ncan vaporize all enemies on the battlefield in an instant!"
}

CHRINFO_002 = {
    0: "Fights using four distinct forms: balance-type 'Sword',\ntechnical-type 'Rod', power-type 'Ax',\nand ranged-type 'Gun'.\nAdvance through battles while adeptly switching forms.\nAs you progress, 'Liner Form' will also become available!\nHis special ability allows canceling moves into a taunt.\nAttacking during a taunt steadily charges the Climax Gauge!\nIn 'Climax Form', unleash special attacks unique to each form!\nFurthermore, using a Climax Finisher while in Liner Form\nactivates the mighty 'Densha Giri' (Train Slash)!",

    1: "Masters four combat forms: standard 'Kiva', speedy 'Garulu',\nranged 'Basshaa', and power-type 'Dogga'.\nHis greatest trait is the ability to jump-cancel out of attacks in every form.\nIn 'Kiva' Form, gliding is also possible.\nCombine moves with jump cancels to create your own original combos!\nEach form's special moves cover a wide area,\nso unleash them to clear out dense crowds of enemies.\n'Emperor Form's 'Emperor Moon Break'\nengulfs surrounding enemies while charging through the battlefield!",

    2: "A well-balanced character equipped with easy-to-use normal and special moves.\nHis unique ability is 'Kamen Ride',\nallowing him to transform into various Kamen Riders.\nUpon transforming, he can utilize that Rider's special attacks.\nUse Kamen Ride flexibly depending on enemy traits and mission objectives.\nHis ultimate form, 'Complete Form',\nactivates 'Final Attack Ride', granting unlimited use\nof the selected Rider's Climax Finishers.\nAn overwhelmingly overpowered ability!",

    3: "'CycloneJoker' excels in close combat with jump-cancel capability.\n'HeatMetal' features long reach and outstanding wide-area attacks.\n'LunaTrigger' commands projectiles and excels at long range.\nTransform using the Gaia Memory corresponding to each special move.\nMaster form changes by understanding each form's distinct advantages!\n'CycloneJokerXtreme's 'Double Xtreme'\ndelivers a devastating finishing blow while pulling in surrounding foes!\nIn this form, access a versatile arsenal utilizing the 'Bicker Shield' and 'Prism Sword'!",

    4: "A superbly balanced character featuring accessible normal and special moves.\nCapable of adapting to battles by transforming into up to 6 different Combo forms:\ncloning-specialist 'Gatakiriba', high-speed attacker 'Latorartar',\nshockwave-slamming 'Sagohzo', mid-range controller 'ShaUtar',\naerial-combat master 'Tajadol', and balanced 'Tatoba'.\nMaster each combo to match the flow of battle.\n'Putotyra's 'Strain Doom' can wipe out all surrounding foes in one strike!",

    5: "A dynamic character defined by rapid-fire switching of various Astroswitches.\nIn 'Base States', switch attacks mid-combo to branch into different module strikes.\nAdapt and fight by flexibly toggling switches!\n'Elek States' commands close-range electricity,\n'Fire States' provides long-range firepower,\nand 'Magnet States' crushes foes with overwhelming heavy artillery.\n'Cosmic States's 'Rider Super Galaxy Finish'\nis a colossal strike boasting vast range and astronomical firepower!"
}

CHRINFO_003 = {
    0: "His standard combos weave together both close and long-range strikes, making him exceptionally easy to handle.\nUses Wizard Rings to transform into 4 elemental styles,\neach granting unique special moves and dragon-enhanced abilities.\nThese moves possess special effects, such as wide-range blasts or freezing foes.\nAdapt your style dynamically to the situation at hand.\nHis ultimate 'All Dragon' form unleashes a devastating rush\ncapable of annihilating enemies with astronomical firepower!\nIn 'All Dragon', command the dragon abilities of all styles simultaneously,\nboasting dominance so overwhelming that not even bosses can approach.",

    1: "A well-rounded character blessed with high mobility and dependable moves.\nPossesses a unique ability where revving the throttle on his belt\naccumulates the 'Tension Gauge'.\nCharging the Tension Gauge powers up the performance of his techniques.\nContinuously charge it in the middle of combos!\nTransforming into 'Accel Booster' dramatically enhances aerial combat.\n'Accel Trial's 'Machine Gun Spike' is a lightning-fast flurry\nthat racks up an immense hit count, plowing through enemy lines with pure exhilaration!",

    2: "An in-fighter character known for swift strikes and exceptional melee pressure.\nEnjoy the dual nature of straightforward normal attacks paired with uniquely tactical special moves.\nBy dealing damage to enemies, collect 'Cell Medals'\nto deploy special combat techniques.\nEvery Medal-consuming move is formidable—advance while bulldozing enemies with 'Caterpillar Leg',\nor pull foes in with 'Crane Arm'!\n'Birth Day's 'Breast Cannon' rains heavy destruction across countless enemies on the field!",

    3: "A furious in-fighter combining outstanding melee attacks with jump-cancel agility.\nCan cancel normal attacks directly into charged strikes,\ngranting complete freedom of movement tailored to the flow of battle.\nFeatures an extensive repertoire including the high-powered 'Jupiter Hammer',\nthe boomerang-like 'Saturn Sorcery', and the crowd-clearing 'Mars Breaker'.\n'Meteor Storm's 'Meteor Storm Punisher' unleashes a staggering hit count!\nShifting from bare-knuckle brawling to wielding the 'Meteor Storm Shaft',\nhe commands the battlefield with thunderous, sweeping martial arts!",

    4: "An agile, accessible combatant centered around swift swordsmanship with the 'Dice Saber'.\nCommands a unique lineup of Mantle beasts:\nimmobilize enemies with 'Chameleo', sweep wide areas with 'Dolphi',\ncharge through foes with 'Buffa', or glide across the battlefield with 'Falco'.\nHis Climax Finisher charges forward at high speed,\nunleashing a relentless barrage of flying slashes.",

    5: "A remarkably agile character capable of fighting at both close and long range,\nequipped with jump-cancels for supreme accessibility.\nCan activate 'Fang Memory' mode, during which his attack speed\nand offensive power skyrocket dramatically.\nPlay technically using jump cancels or go on an all-out offensive rampage in Fang Memory mode—\na character offering immense variety in playstyles.\nHis Climax Finisher, 'Fang Strizer',\nis a devastating hurricane kick that blows away surrounding enemies!"
}

for path, data_map in [
    ('texts_json/common/common_chrinfo_001_ja.json', CHRINFO_001),
    ('texts_json/common/common_chrinfo_002_ja.json', CHRINFO_002),
    ('texts_json/common/common_chrinfo_003_ja.json', CHRINFO_003),
]:
    with open(path, 'r', encoding='utf-8') as f:
        d = json.load(f)
    for e in d['entries']:
        if e['id'] in data_map:
            e['en'] = data_map[e['id']]
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
    print(f"Updated {path} successfully!")
