#!/usr/bin/env python3
"""
League Rosters - Maps players to fantasy teams.
Updates from FPL API.
"""

import json
import random
from pathlib import Path
from typing import Optional, Dict, List, Tuple

ROSTER_FILE = Path(__file__).parent / "rosters.json"

# Roast targets
def get_roast_target():
    """90% Kevin/Bevin, 10% random other person"""
    if random.random() < 0.90:
        # Kevin/Bevin (50/50)
        return random.choice(["Kevin", "Bevin"])
    else:
        # Random other person
        return random.choice([
            "Greg", "Luke", "Alex", "Matthew", "Matt", "Andrew", 
            "Dylan", "Chris", "John", "Zach", "Mack", "Divya", "Chance"
        ])

ROAST_TEMPLATES = [
    # General roasts (not match-specific)
    lambda n: f"{n} could never do that lets be honest",
    lambda n: f"lmaooo {n} wishes he was this good at anything",
    lambda n: f"somewhere {n} is crying into his pillow rn",
    lambda n: f"{n} punching air rn for no reason",
    lambda n: f"this remind me how trash {n} is at everything",
    lambda n: f"yo {n} still owes me money btw",
    lambda n: f"{n} watching this on his broken ass phone 💀",
    lambda n: f"someone tell {n} to shower today please",
    lambda n: f"{n} definitely smell bad rn i just know it",
    lambda n: f"not {n} thinking he know ball АХАХАХА",
    lambda n: f"{n} down bad as always",
    lambda n: f"imagine being {n} rn couldnt be me",
    lambda n: f"{n} probably asleep like the lazy shit he is",
    lambda n: f"yo {n} wake up u bum",
    lambda n: f"{n} really think he smart too 😭😭",
    lambda n: f"meanwhile {n} still living with his mama",
    lambda n: f"{n} typing something stupid in chat rn guaranteed",
    lambda n: f"this what {n} THINK he look like 💀",
    lambda n: f"{n} the type to clap when plane land",
    lambda n: f"bro {n} still use internet explorer",
    lambda n: f"{n} definitely got no bitches",
    lambda n: f"someone check on {n} he been real quiet",
    lambda n: f"{n} is the reason shampoo got instructions",
    lambda n: f"even {n}'s mama dont believe in him",
    lambda n: f"{n} the type to say \"i did my own research\"",
    lambda n: f"nah cuz {n} really thought he was him 💀",
    lambda n: f"{n} google \"how to be cool\" weekly",
    lambda n: f"yo {n} still owe me that $20 сука",
    lambda n: f"{n} built like a question mark",
    lambda n: f"imagine having {n}'s genetics couldnt be me",
]

def get_random_roast():
    """Generate a roast for random target"""
    target = get_roast_target()
    template = random.choice(ROAST_TEMPLATES)
    return template(target)


def get_drunk_russian_message(scorer: str, match_info: str, fantasy_info: dict = None) -> str:
    """
    Generate drunk Russian commentary - chaotic energy but readable English.
    
    fantasy_info: {
        'team_name': str,      # Fantasy team name
        'owner': str,          # Owner's name (e.g., 'Kevin McDonald')
        'owner_first': str,    # First name (e.g., 'Kevin')
        'is_yours': bool,      # Is this YOUR player?
        'league': str,         # 'league_a' or 'league_b'
    }
    """
    
    # === COMPONENT POOLS ===
    # Philosophy: Keep the drunk chaotic energy but mostly English
    # Only use Russian words that are phonetically obvious (davai, suka, blyat)
    
    # Goal screams (pick 1-2) - mostly readable
    screams = [
        "GOOOOL", "GOLAZOOO", "YOOOOO", "BROOOOO", "WHAT", "HOWWWW",
        "DAVAI", "OH MY GOD", "AYYYYYYY", "INJECT IT", "GET INNNN",
        "YESSSS", "HOLY SHIT", "MAMA MIA", "SUKAAAA", "BLYAAAAT",
        "NO WAYYYY", "ACTUALLY INSANE", "HE DID THAT", "BANG BANG",
        "LFG", "LESSGOOO", "WAKE UP", "CALL THE COPS", "DISGUSTING",
    ]
    
    # Openers about the scorer - broken english vibes
    scorer_reacts = [
        f"{scorer} HE PUT IT IN THE NET",
        f"{scorer.upper()} IS HIM",
        f"BRO {scorer} just did that",
        f"yo {scorer} what are you doing brother",
        f"BROOO {scorer.upper()} AGAIN",
        f"wait {scorer} no way bro",
        f"my guy {scorer} is different",
        f"this {scorer} is different breed i swear",
        f"brother {scorer} i love you",
        f"comrade {scorer} spasibo",
        f"{scorer} he never miss bro",
        f"ITS {scorer.upper()} WHO ELSE",
        f"OH {scorer} what you doing my friend",
        f"look at {scorer} this man",
        f"man like {scorer} built different",
        f"{scorer} bro come here let me kiss you",
        f"king {scorer} my tsar",
        f"our boy {scorer} my son",
        f"{scorer} IS MAGIC",
        f"YOOO {scorer} WHAT THE",
        f"this {scorer} guy is crazy bro",
        f"someone stop {scorer} pls",
    ]
    
    # Main reactions (the meat) - drunk broken english
    reactions = [
        "just did THAT blyat", "what the actual fuck", "im shaking rn bro", 
        "HOLY MAMA", "you beautiful suka", "i cant believe my eyes", 
        "this man different breed", "keeper had family bro",
        "thats disgusting beautiful", "im crying real tears",
        "that was dirty", "oh my god", "actually insane", "how he do that HOW",
        "world class", "too easy for him", "he make it look easy",
        "clinical like doctor", "absolute banger BANGER", "what was that idk",
        "i spill my vodka everywhere", "i scare my cat he run away",
        "my neighbors gonna kill me", "i fall off chair", "im screaming bro",
        "beautiful blyat beautiful", "top bins top corner", "pick that out TRY IT",
        "nothing keeper could do", "goalkeeper is finished", "sent keeper wrong way",
        "keeper still looking for ball", "RIP keeper rest in peace", "that man has kids bro",
        "career ended", "call ambulance for keeper", "someone check on keeper",
        "keeper need therapy after that", "im in shock i am shock", "no words bro",
        "how is that even possible", "goosebumps on my skin", "i have tears",
    ]
    
    # Drunk tangents/asides - chaotic but readable
    tangents = [
        "wait i need more vodka for this", "where is my vodka blyat", 
        "im too sober for this", "actually maybe im too drunk haha",
        "hold on let me breathe", "my heart cant take this",
        "my heart cant take this anymore", "i need cigarette after that",
        "pause one minute", "wait actually hold on", "no but seriously",
        "im not even joking i swear", "deadass", "on god",
        "i swear on my mama", "literally no words", "not gonna lie",
        "cant make this up", "this sport gonna kill me", "why do i watch this",
        "football is life", "i love this game", "this is why we watch",
        "my babushka just called asking what happen", "neighbors banging wall again",
        "i wake up whole building", "worth it tho", "no regrets davai",
        "my mama gonna kill me", "third bottle already", "i cant feel my legs",
    ]
    
    # Endings - hype but readable
    endings = [
        "🔥", "🔥🔥", "💀", "😭", "😭😭", "GOAL GOAL", "suka blyat",
        "lets go davai", "GET IN", "DAVAI DAVAI", "yessss",
        "lfg", "massive", "huge", "beautiful my friend",
        "thats my guy", "too good", "different gravy",
        "built different", "he is HIM", "the one", "goat shit",
        "elite", "world class", "inject this in my veins",
        "i live for this", "peak football", "thank you king",
    ]
    
    # === BUILD THE MESSAGE ===
    
    # 1. Scream opener (1-3 screams)
    num_screams = random.randint(1, 3)
    scream = " ".join(random.sample(screams, num_screams))
    
    # 2. Scorer reaction
    scorer_part = random.choice(scorer_reacts)
    
    # 3. Main reaction (1-2)
    num_reactions = random.randint(1, 2)
    reaction_parts = random.sample(reactions, num_reactions)
    reaction = "!! ".join(reaction_parts)
    
    # 4. Maybe add tangent (40% chance)
    tangent = ""
    if random.random() < 0.4:
        tangent = f" {random.choice(tangents)}"
    
    # 5. Ending
    ending = random.choice(endings)
    
    # 6. Fantasy context (if player is on someone's team)
    fantasy_line = ""
    if fantasy_info:
        owner = fantasy_info.get('owner_first', '')
        
        if owner:
            # Opponent's player scored - DRUNK RUSSIAN CHAOS ENGINE
            # Template combinations = 1000s of unique variations
            
            # === OPENERS (40+ angry/drunk intros) ===
            openers = [
                "BLYAT", "SUKA", "CYKA BLYAT", "nahhhh", "brooo", "yo", "wait", 
                "hold up", "ayo", "nah nah nah", "oh hell nah", "fucking hell",
                "are you kidding me", "unbelievable", "im sick", "im actually sick",
                "i cant", "i literally cant", "pain", "pure pain", "agony",
                "this is bullshit", "what the fuck", "oh my god", "jesus christ",
                "давай блять", "пиздец", "ну нахуй", "блять", "ёпта",
                "suka blyat", "yooo", "deadass", "no fucking way", "get out",
                "im done", "im so done", "thats it", "im losing it", "im tweaking",
                "oh for fucks sake", "are you shitting me", "gtfo", "hell nah",
                "god damn it", "son of a bitch", "motherfucker", "fuck me",
                "you gotta be kidding", "this cant be real", "no shot", "cap",
            ]
            
            # === CORES (30+ what happened statements) ===
            cores = [
                f"{owner} has {scorer}", f"{owner} owns {scorer}", f"{owner} got {scorer}",
                f"thats {owner}'s player", f"thats {owner}'s fucking player",
                f"{scorer} is on {owner}'s team", f"{owner} drafted {scorer}",
                f"{owner} somehow has {scorer}", f"this mf {owner} has {scorer}",
                f"this bitch {owner} owns {scorer}", f"{owner}'s dumbass has {scorer}",
                f"fuckin {owner} got {scorer}", f"of course {owner} has {scorer}",
                f"guess who has {scorer}... fucking {owner}", f"{owner}. {scorer}. kill me",
                f"{owner} with {scorer}", f"its {owner}'s guy {scorer}",
                f"{scorer} belongs to {owner}", f"{owner} claimed {scorer}",
                f"wouldnt you know it {owner} has {scorer}", f"{owner} owns this mf",
            ]
            
            # === EMOTIONS (50+ feelings/reactions) ===
            emotions = [
                "im gonna throw up", "i wanna die", "kill me now", "end my suffering",
                "i need vodka", "wheres my vodka", "pour me a drink", "im drinking heavy tonight",
                "im crying", "actual tears", "im shaking with rage", "im malding",
                "i hate it here", "i hate this game", "i hate fantasy", "i hate everything",
                "this hurts", "this physically hurts", "my chest hurts", "pain bro",
                "im in shambles", "im deceased", "im finished", "im cooked", "im done for",
                "cant believe this shit", "unfuckingbelievable", "this is ridiculous",
                "makes me sick", "disgusting", "revolting", "i feel nauseous",
                "где моя водка", "налей мне блять", "я умираю", "убей меня",
                "i need to lie down", "i need therapy", "calling my therapist",
                "fml", "fuck my life", "why me", "why always me", "im cursed fr",
                "somebody shoot me", "just end it", "take me out back", "put me down",
                "im actually gonna be sick", "i might cry", "tears in my eyes rn",
                "my soul left my body", "im having a stroke", "cardiac arrest",
                "i need a cigarette", "im stress smoking", "lighting up rn",
            ]
            
            # === OPPONENT ACTIONS (40+ what theyre doing) ===
            opponent_actions = [
                f"{owner} eating good rn", f"{owner} feasting", f"{owner} getting fed",
                f"{owner} stacking points", f"{owner} cashing in", f"{owner} winning",
                f"{owner} benefiting from my pain", f"{owner} celebrating for sure",
                f"{owner} probably screaming", f"{owner} definitely hype af",
                f"{owner} texting the gc", f"{owner} about to be annoying",
                f"{owner} gonna brag all week", f"{owner} thinks hes a genius now",
                f"{owner} acting like he knew", f"{owner} pretending he scouted him",
                f"{owner} jerking off to his points", f"{owner} nutting rn probably",
                f"{owner} having the time of his life", f"{owner} thriving off my misery",
                f"{owner} collecting free points", f"{owner} robbing me blind",
                f"{owner} getting lucky as fuck", f"{owner} falling ass backwards into points",
                f"{owner} stumbling into success", f"{owner} failing upward",
                f"{owner} winning without trying", f"{owner} coasting to victory",
                f"{owner} laughing at me rn", f"{owner} mocking my existence",
                f"{owner} disrespecting me", f"{owner} shitting on my dreams",
                f"{owner} pissing on my grave", f"{owner} dancing on my corpse",
            ]
            
            # === CLOSERS (60+ final thoughts) ===
            closers = [
                "smh", "ffs", "blyat", "suka", "hate to see it", "pain", "agony",
                "cant make this up", "only me", "why always me", "rigged", "scripted",
                "universe hates me", "god hates me", "im cursed", "bad luck brian",
                "i give up", "im done", "deleting the app", "uninstalling", "retiring",
                "fuck this", "fuck that", "fuck everything", "fuck fantasy", "fuck football",
                "whatever", "cool cool cool", "love that for me", "great", "fantastic",
                "wonderful", "amazing", "brilliant", "perfect", "just perfect",
                "typical", "classic", "of course", "obviously", "naturally",
                "блять", "сука", "пиздец", "нахуй", "ебать", "ёпта",
                "💀", "😭", "🤮", "😤", "🔫", "⚰️", "🪦", "💔",
                "kill me", "end me", "bury me", "im deceased", "rip me",
                "this game is ass", "fantasy is pain", "why do i do this",
                "never again", "last season i swear", "im out after this",
                "fade me", "delete my account", "ban me from fantasy",
            ]
            
            # === DRUNK RUSSIAN EXTRAS ===
            russian_phrases = [
                "ёб твою мать", "иди нахуй", "пошёл нахуй", "сука блять",
                "что за хуйня", "какого хуя", "ни хуя себе", "охуеть",
                "заебись", "пиздец нахуй", "блять сука", "ебать копать",
            ]
            
            # === BUILD THE LINE (10 different styles) ===
            style = random.randint(1, 12)
            
            if style == 1:
                # Ultra short: "pain. {core}."
                line = f"pain. {random.choice(cores)}."
            elif style == 2:
                # Short anger: "BLYAT... {core}... suka"
                line = f"{random.choice(openers)}... {random.choice(cores)}... {random.choice(closers)}"
            elif style == 3:
                # Medium drama: "yo {core}?? {emotion} {closer}"
                line = f"{random.choice(openers)} {random.choice(cores)}?? {random.choice(emotions)} {random.choice(closers)}"
            elif style == 4:
                # Action focus: "nahhhh {action}... {emotion}"
                line = f"{random.choice(openers)} {random.choice(opponent_actions)}... {random.choice(emotions)}"
            elif style == 5:
                # Full drama: "{opener} {core}?? {action} while i {emotion} {closer}"
                line = f"{random.choice(openers)} {random.choice(cores)}?? {random.choice(opponent_actions)} {random.choice(closers)}"
            elif style == 6:
                # Pure rage: "{opener}!! {core}!! {emotion}!!"
                line = f"{random.choice(openers)}!! {random.choice(cores)}!! {random.choice(emotions)}!!"
            elif style == 7:
                # Defeated: "{core}... {emotion}... {closer}"
                line = f"{random.choice(cores)}... {random.choice(emotions)}... {random.choice(closers)}"
            elif style == 8:
                # Sarcastic: "oh cool {core}. {action}. love that for me"
                line = f"oh cool {random.choice(cores)}. {random.choice(opponent_actions)}. love that for me"
            elif style == 9:
                # Double opener: "{opener} {opener} {core} {closer}"
                line = f"{random.choice(openers)} {random.choice(openers).lower()} {random.choice(cores)} {random.choice(closers)}"
            elif style == 10:
                # Heavy Russian: "{ru_phrase}... {core}... {ru_phrase}"
                line = f"{random.choice(russian_phrases)}... {random.choice(cores)}... {random.choice(russian_phrases)}"
            elif style == 11:
                # Questioning existence: "why does {core}?? what did i do to deserve this?? {closer}"
                line = f"why does {random.choice(cores)}?? what did i do to deserve this?? {random.choice(closers)}"
            else:
                # Spiral: "{opener} {core}. {emotion}. {action}. {closer}. {closer}."
                line = f"{random.choice(openers)} {random.choice(cores)}. {random.choice(emotions)}. {random.choice(closers)}. {random.choice(closers)}."
            
            fantasy_line = f"\n\n{line}"
    
    # 7. Roast someone (25% chance - 90% Kevin/Bevin, 10% others)
    # Skip random roast if we already have fantasy commentary about an opponent
    roast = ""
    if not fantasy_line and random.random() < 0.25:
        roast = f"\n\n{get_random_roast()}"
    
    # === ASSEMBLE ===
    
    # Combine fantasy + roast (fantasy takes priority)
    extra = fantasy_line if fantasy_line else roast
    
    # Random emoji clusters for variety
    emoji_clusters = ["🔥🔥", "💀💀", "😭😭", "🥴🥴", "🍺🍺", "😤😤", "🫡🫡", "🤯🤯", "😈😈"]
    emojis = random.choice(emoji_clusters) if random.random() < 0.3 else ending
    
    # Randomly vary the structure - MORE VARIETY
    structures = [
        f"⚽ {scream}!!\n{match_info}\n\n{scorer_part}!! {reaction}!!{tangent} {emojis}{extra}",
        f"⚽ {scream}!!\n{match_info}\n\n{reaction}!! {scorer_part}!!{tangent} {emojis}{extra}",
        f"⚽ {scream} {scream}!!\n{match_info}\n\n{scorer_part}... {reaction}{tangent} {emojis}{extra}",
        f"⚽ {scream}!!\n{match_info}\n\nyo {reaction}!! {scorer_part}!!{tangent} {emojis}{extra}",
        f"⚽ {scream}!!\n{match_info}\n\nbro... {scorer_part}!! {reaction}!!{tangent} {emojis}{extra}",
        f"⚽ {scream}!!\n{match_info}\n\n*spills vodka everywhere* {scorer_part}!! {reaction}!!{tangent} {emojis}{extra}",
        f"⚽ {scream}!!\n{match_info}\n\nBLYAT!! {scorer_part}!! {reaction}!! suka blyat{tangent} {emojis}{extra}",
        f"⚽ {scream}!!\n{match_info}\n\n*falls off chair* {scorer_part}!! {reaction}!!{tangent} {emojis}{extra}",
        f"⚽ {scream}!!\n{match_info}\n\nNAHHH WAIT HOLD ON... {scorer_part}!! {reaction}!! im actually shaking rn{tangent} {emojis}{extra}",
        f"⚽ {scream}!!\n{match_info}\n\nDAVAI DAVAI!! {scorer_part}!! {reaction}!! lets gooo{tangent} {emojis}{extra}",
        f"⚽ {scream}!!\n{match_info}\n\n*wakes up entire building* {scorer_part}!! {reaction}!!{tangent} {emojis}{extra}",
        f"⚽ {scream}!!\n{match_info}\n\nbrother... BROTHER... {scorer_part}!! {reaction}!! i cannot{tangent} {emojis}{extra}",
    ]
    
    return random.choice(structures)


def get_hillbilly_message(scorer: str, match_info: str, fantasy_info: dict = None) -> str:
    """
    Generate Alabama hillbilly redneck commentary - beer, trucks, family chaos, 'MURICA energy
    Netflix-quality character moments
    """
    
    screams = [
        "HOT DAMN", "YEEEHAWWW", "WOOOOOO", "HELL YEAH BROTHER", "GOT DANGGG",
        "LORDY LORDY", "SWEET BABY JESUS", "HOLY SMOKES", "DADGUMMIT", "SHOOT FIRE",
        "WELL I'LL BE", "SON OF A BISCUIT", "GOOD GOOGLY MOOGLY", "HOT DIGGITY",
        "DANG OL DANG", "GAWWWWD DANG", "SHOOOOT", "LAWD HAVE MERCY", "JIMINY CRICKET",
        "WHAT IN TARNATION", "OHHH WEEE", "ALRIGHT ALRIGHT ALRIGHT", "WELLLL SHOOT",
        "GOOD NIGHT IRENE", "SHUT THE FRONT DOOR", "KISS MY GRITS",
    ]
    
    scorer_reacts = [
        f"{scorer} PUT THAT BALL IN THERE LIKE A POSSUM IN A MAILBOX",
        f"THAT BOY {scorer.upper()} CAN FLAT OUT PLAY I TELL YOU WHAT",
        f"{scorer} hotter than a jalapeño's armpit on a summer day",
        f"boy howdy that {scorer} just went and done it",
        f"tell you what that {scorer} is gooder than grits and gravy",
        f"that there {scorer} is somethin else entirely I tell ya hwat",
        f"{scorer} reminds me of my cousin Earl when he won the pig race at the county fair",
        f"aint {scorer} just sweeter than mama's sweet tea on the porch",
        f"that {scorer} fella got more moves than a squirrel tryin to cross the highway",
        f"LOOORD {scorer} is cookin like meemaw's cast iron skillet on Sunday",
        f"that boy {scorer} is fired UP like the grill on the 4th of July",
        f"{scorer} hittin different like moonshine on a tuesday afternoon",
        f"that boy {scorer} runs faster than my ex-wife's lawyer",
        f"{scorer} just did that cleaner than a whistle yall",
        f"my boy {scorer} out here workin harder than a one-legged cat in a sandbox",
    ]
    
    reactions = [
        "that was purtier than a brand new F-150", "smoother than butter on a bald monkey",
        "i tell ya hwat that was somethin", "that boy aint right in the head he too good",
        "im fixin to lose my ever-lovin mind", "well butter my butt and call me a biscuit",
        "slicker than owl poop on a doorknob", "hotter than a billy goat in a pepper patch",
        "im happier than a tornado in a trailer park", "that was slicker than deer guts on a doorknob",
        "that goal went in faster than me at the Golden Corral buffet", "sweeter than a Georgia peach",
        "that boy got more wheels than my uncle's junkyard", "im about to crack open another cold one",
        "BUD LIGHT ME brother i need it", "someone pass me another beer i cant handle this",
        "hold my beer and watch this replay", "im gonna need the whole cooler for this game",
        "kicked that ball harder than a mule kicks a fence post", "yeehaw thats what im talkin bout",
        "that was more beautiful than my truck after a fresh wash", "dadgum that was impressive",
        "smoother than a fresh jar of Skippy", "that keeper got beat worse than a rented mule",
    ]
    
    tangents = [
        "my truck dont even go that fast and its got a V8",
        "this better than the Daytona 500 i swear to the lord",
        "this calls for a cookout someone get the charcoal",
        "meemaw just fell outta her recliner she so excited",
        "my dog just knocked over the TV stand barkin at this",
        "pawpaw woulda loved this he used to play in the backyard",
        "this more excitin than when cousin Bobby got outta jail",
        "fixin to tell the whole trailer park about this one",
        "even my cousin Earl impressed and he dont like soccer",
        "this what jesus himself woulda wanted on a Saturday",
        "better than my third wedding day and thats sayin somethin",
        "my buddy Cleetus just texted me 47 times about this",
        "mama gonna make her famous casserole to celebrate",
        "bout to pour one out for everyone who aint see this",
        "uncle Randy cryin in his deer stand right now i know it",
        "this the most excited ive been since they brought back the McRib",
        "gonna name my next huntin dog after this fella",
        "my sister-wife is screamin from the other room",
    ]
    
    endings = [
        "🍺", "🍺🍺", "🛻", "🇺🇸", "yeehaw", "god bless america", "roll tide",
        "go dawgs", "beer thirty", "grill time", "murica baby", "hell yeah brother",
        "aint that somethin special", "tell your mama i said hey", "hot dang",
        "praise the lord", "sweet home alabama", "git r done", "thats all she wrote",
    ]
    
    # Build message
    num_screams = random.randint(1, 2)
    scream = " ".join(random.sample(screams, num_screams))
    scorer_part = random.choice(scorer_reacts)
    reaction = random.choice(reactions)
    tangent = f" {random.choice(tangents)}" if random.random() < 0.5 else ""
    ending = random.choice(endings)
    
    # Random emoji clusters for variety
    emoji_clusters = ["🍺🍺🍺", "🛻🦌", "🇺🇸🦅", "🤠🤠", "🐄🐖", "🏈🏈", "🎣🦌", "🍖🔥", "🏕️⛺"]
    emojis = random.choice(emoji_clusters) if random.random() < 0.3 else ending
    
    structures = [
        f"⚽ {scream}!!\n{match_info}\n\n{scorer_part}!! {reaction}!!{tangent} {emojis}",
        f"⚽ {scream}!!\n{match_info}\n\nWELLL {reaction}!! {scorer_part}!!{tangent} {emojis}",
        f"⚽ {scream}!!\n{match_info}\n\nI tell ya hwat... {scorer_part}!! {reaction}!!{tangent} {emojis}",
        f"⚽ {scream}!!\n{match_info}\n\nNow listen here... {scorer_part}!! {reaction}!!{tangent} {emojis}",
        f"⚽ {scream}!!\n{match_info}\n\nBoy I tell you what... {reaction}!! {scorer_part}!!{tangent} {emojis}",
        f"⚽ {scream}!!\n{match_info}\n\n*spits tobacco* {scorer_part}!! {reaction}!! *cracks open cold one*{tangent} {emojis}",
        f"⚽ {scream}!!\n{match_info}\n\n*slaps knee* WOOOO BUDDY!! {scorer_part}!! {reaction}!!{tangent} {emojis}",
        f"⚽ {scream}!!\n{match_info}\n\n*truck horn* {scorer_part}!! YEEEEHAWWW!! {reaction}!!{tangent} {emojis}",
        f"⚽ {scream}!!\n{match_info}\n\nWell dip me in honey and throw me to the lesbians!! {scorer_part}!! {reaction}!! {emojis}",
        f"⚽ {scream}!!\n{match_info}\n\nDANG OL DANG I tell you what man... {scorer_part}!! {reaction}!! talkin bout goal man {emojis}",
        f"⚽ {scream}!!\n{match_info}\n\nMEEMAW COME QUICK!! {scorer_part}!! {reaction}!!{tangent} {emojis}",
        f"⚽ {scream}!!\n{match_info}\n\n*fires shotgun in air* {scorer_part}!! WOOOOO!! {reaction}!!{tangent} {emojis}",
    ]
    
    return random.choice(structures)


def get_chicago_gangster_message(scorer: str, match_info: str, fantasy_info: dict = None) -> str:
    """
    Generate Chicago gangster commentary - smooth, funny, street smart energy
    Real character moments, natural flow
    """
    
    screams = [
        "AYOOO", "YOOO", "BROOO", "ON FOLKS", "ON GOD", "GANG GANG", "SHEEESH",
        "NAH NAH NAH", "HOLD UP", "WAIT A MINUTE", "LETS GOOO", "WE UP",
        "TALK TO EM", "SAY LESS", "ON STEVE", "ON BD", "THATS CRAZYYY",
        "MANNN", "BOYYY", "CMON NOW", "WHAT WE DOIN", "ITS UP", "WE IN THERE",
        "OH HE COOKIN", "TALK YO SHIT", "AIGHT BET", "WORD", "YO CHILL",
    ]
    
    scorer_reacts = [
        f"{scorer} REALLY LIKE THAT and i aint even cappin",
        f"my boy {scorer} different you cant tell me otherwise on god",
        f"aye {scorer} got it out the MUD fr that boy earned this",
        f"thats that real deal {scorer} right there no debate",
        f"{scorer} STURDY as hell bro aint nobody movin him",
        f"nah {scorer} wylin rn somebody come get this man",
        f"look at {scorer} man... so inspirational im tearing up a lil",
        f"{scorer} built different and everybody in the crib know it",
        f"bro {scorer} dont miss thats actually crazy to witness",
        f"put some respect on {scorer} name i been sayin this for months",
        f"aint NOBODY fw {scorer} rn and thats just facts",
        f"{scorer} cookin these boys no seasoning no marinade nothin",
        f"that boy {scorer} DANGEROUS they shoulda double teamed him",
        f"FREE {scorer} wait nah he already free and he scorin on everybody",
        f"{scorer} woke up and chose violence today i respect it",
        f"this what {scorer} DO yall shoulda known better",
        f"imagine thinking you could guard {scorer} lmaooo",
        f"{scorer} got the whole defense lookin stupid rn be fr",
    ]
    
    reactions = [
        "thats REAL talk", "thats tuff i cant even lie", "respectfully that was nasty",
        "he really did that infront of everybody momma", "thats how you supposed to move in this life",
        "thats that dawg mentality right there", "he got the dawg in em you can see it",
        "certified menace behavior and i love it", "he locked in like a mf",
        "aint no way bro just did that so casual", "that was lowkey disrespectful",
        "cooked em then served em with a side of fries", "packed em up shipped em out",
        "they wasnt ready and it showed", "caught em lackin on a Saturday",
        "you love to see it when it aint your team", "thats the wave we on rn",
        "keeper punching air rn i know it", "whole defense gotta reevaluate they career",
        "that man got kids bro why you do him like that", "should be illegal what he just did",
        "somebody call the police cuz that was robbery", "man turned the defender into a statue",
    ]
    
    tangents = [
        "chi town always in this thang yall know how we rock",
        "different breed out here on the south side",
        "told yall months ago but nobody wanted to listen",
        "they thought we was playin we dont play no games",
        "this what we do every single day nothin new",
        "iykyk and if you dont know now you know",
        "keep that same energy when we win the whole thing",
        "my homie Dre just broke his TV he so hype",
        "bout to go to Portillos to celebrate this one",
        "the group chat goin crazy rn i cant keep up",
        "my ops SICK rn they had money on the other team",
        "this why i stay up watchin these games bro",
        "my girl mad i woke the baby up screamin but worth it",
        "landlord bout to complain again oh well",
    ]
    
    endings = [
        "💯", "💯💯", "🔥", "🗣️", "✍️", "real talk", "on god", "on folks",
        "no cap", "fr fr", "thats it thats all", "period", "respectfully",
        "we up heavy", "say less", "enough said", "point blank period", "gang shit",
        "simple as that", "case closed", "book it", "write that down",
    ]
    
    # Build message
    num_screams = random.randint(1, 2)
    scream = " ".join(random.sample(screams, num_screams))
    scorer_part = random.choice(scorer_reacts)
    reaction = random.choice(reactions)
    tangent = f" {random.choice(tangents)}" if random.random() < 0.5 else ""
    ending = random.choice(endings)
    
    # Random emoji clusters for variety
    emoji_clusters = ["💯💯", "🔥🔥", "🗣️🗣️", "😤😤", "💀💀", "🫡", "✍️📝", "🤫🧏", "😈😈", "🦍🦍"]
    emojis = random.choice(emoji_clusters) if random.random() < 0.3 else ending
    
    structures = [
        f"⚽ {scream}!!\n{match_info}\n\n{scorer_part}!! {reaction}!!{tangent} {emojis}",
        f"⚽ {scream}!!\n{match_info}\n\nAye listen... {scorer_part}!! {reaction}!!{tangent} {emojis}",
        f"⚽ {scream}!!\n{match_info}\n\nOn god bro... {scorer_part}!! {reaction}!!{tangent} {emojis}",
        f"⚽ {scream}!!\n{match_info}\n\nNah cuz... {scorer_part}!! {reaction}!!{tangent} {emojis}",
        f"⚽ {scream}!!\n{match_info}\n\nYo real talk... {reaction}!! {scorer_part}!!{tangent} {emojis}",
        f"⚽ {scream}!!\n{match_info}\n\nBro... {reaction}. {scorer_part}. Thats it thats all.{tangent} {emojis}",
        f"⚽ {scream}!!\n{match_info}\n\nAight bet. {scorer_part}. {reaction}. Say less.{tangent} {emojis}",
        f"⚽ {scream}!!\n{match_info}\n\n*slaps table* {scorer_part}!! {reaction}!!{tangent} {emojis}",
        f"⚽ {scream}!!\n{match_info}\n\nI TOLD YALL!! {scorer_part}!! Aint nobody listen to me tho smh {emojis}",
        f"⚽ {scream}!!\n{match_info}\n\nNobody:\nAbsolutely nobody:\n{scorer_part}!! {reaction}!! {emojis}",
        f"⚽ {scream}!!\n{match_info}\n\nHold on... did yall just SEE that?? {scorer_part}!! {reaction}!! {emojis}",
        f"⚽ {scream}!!\n{match_info}\n\nWait wait wait... {scorer_part}!! NAH THIS CRAZY!! {reaction}!!{tangent} {emojis}",
    ]
    
    return random.choice(structures)


def get_japanese_farmer_message(scorer: str, match_info: str, fantasy_info: dict = None) -> str:
    """
    Generate Japanese farmer commentary - wholesome chaos, broken english, farming metaphors
    L/R confusion, applying farm wisdom to soccer wrong, Netflix-quality character
    """
    
    # Helper to add L/R confusion to scorer name occasionally
    def japanify_name(name):
        if random.random() < 0.5:
            return name.replace('l', 'r').replace('L', 'R')
        return name
    
    jscorer = japanify_name(scorer)
    
    screams = [
        "GOOOOOARU", "YATTAAA", "SUGOIII", "NANI", "EHHHHH", "OHHHHH",
        "MASAKA", "INCREDIBRU", "WOWWWW", "AMAZINGGG", "YABAI YABAI YABAI",
        "HORA HORA HORA", "MAJI DE", "USO DESHO", "KAKKOI", "SUGOI NE",
        "WAHHHHH", "OOOOOI", "YOSHI YOSHI", "IKUZOOO", "KIMASHITAAA",
        "CHOTTO MATTE", "HONTOU NI", "NANDATO", "SASUGA", "EHHH NANI KORE",
    ]
    
    scorer_reacts = [
        f"{jscorer}-san is HARVEST TIME for goar",
        f"ahhh {jscorer} is rike best rice of entire season very good",
        f"{jscorer} he grow so beautifur rike my tomato prant I am so proud",
        f"this {jscorer} person is different vegetabru I think maybe eggprant",
        f"my farmer heart is FURR because of {jscorer} what a pray",
        f"wahhhh {jscorer}-kun make me so happy rike when good rain come after dry week",
        f"rook rook everybody {jscorer} is doing the thing again",
        f"even my cow Hanako excited about {jscorer} goar she moo very roud",
        f"{jscorer} smooth rike fresh tofu from morning market very nice",
        f"ahhhh {jscorer} is number one farmer of footbarr I am certain now",
        f"{jscorer} kick barr rike I kick chicken from my vegetabru garden every morning",
        f"oya oya {jscorer}-san is quite skirred ne I must admit",
        f"hmmm {jscorer} remind me of young burr in spring very strong very determine",
        f"{jscorer} he shoot rike my son throw rock at crow very accurate",
        f"this {jscorer} work harder than my tractor and tractor work very hard",
        f"I watch {jscorer} and think maybe I shourd have pray footbarr not farming",
    ]
    
    reactions = [
        "this is rike when rice grow perfect row by row yes yes very satisfy",
        "my heart is rike furr harvest moon so bright so beautifur",
        "I drop my hoe from excitement and hit my foot but worth it",
        "even scarecrow-san is impressed I can terr by his face",
        "this more beautifur than cherry brossom season and I rove cherry brossom",
        "I must terr other farmer in virrage about this immediaterey",
        "better than good rain in dry season better than finding extra egg from chicken",
        "my chicken arso cerebrate she do rittre dance I think",
        "the soir is happy today I can feer it in my bones",
        "this is why I wake up 4am every day to watch European footbarr",
        "beautifur rike morning dew on reaf before sun come up",
        "keeper-san try his best but no ruck I think poor man",
        "barr go in net rike seed go in soir naturar and easy",
        "goarkeeper had no chance poor man he try but faiir",
        "that was crean rike fresh vegetabru from garden this morning",
        "smooth technique rike pranting row by row no mistake",
        "precision rike when I cut daikon exact same size every time",
        "keeper move wrong way rike when cow go wrong direction very frustrating for him",
    ]
    
    tangents = [
        "my wife Yuki is arso screaming from kitchen she drop pot I think",
        "I armost farr in rice paddy from jumping I am not young anymore",
        "must drink sake to cerebrate this my speciar sake from 2019",
        "I carr my neighbor Tanaka-san about this he not answer maybe sreeping",
        "even my ord tractor make happy noise when goar happen I am not joking",
        "dog Pochi is barking he know good goar smart dog",
        "grandmother wake up from nap for this first time in month she care about footbarr",
        "I cry happy tear on my overarrs again wife say I too emotionar",
        "this remind me of 1987 harvest very good year best year maybe",
        "footbarr is beautifur rike nature everything connect",
        "I rearn from this goar how to be better farmer somehow",
        "simpre yet effective rike good compost take time but worth it",
        "I must pray footbarr with grandson tomorrow he wirr be inspired",
        "my back hurt from farming but heart feer good from goar fair trade",
        "I think this prayer is rike good fertirizier make everything grow",
        "tomorrow I work extra hard on farm because I feer so happy now",
        "wife say dinner ready but I cannot move I am frozen by beautifur goar",
    ]
    
    endings = [
        "🌾", "🍚", "🎌", "sugoi desu", "yatta ne", "gambatte", "hai hai hai",
        "very nice yes", "good good good", "excerrent desu", "number one ichiban",
        "arigatou footbarr", "banzai", "oishi goar", "kampai", "👨‍🌾",
        "ganbarimashou", "kawaii goar", "totemo ii", "subarashii", "omedetou",
    ]
    
    # Build message  
    num_screams = random.randint(1, 2)
    scream = " ".join(random.sample(screams, num_screams))
    scorer_part = random.choice(scorer_reacts)
    reaction = random.choice(reactions)
    tangent = f" {random.choice(tangents)}" if random.random() < 0.5 else ""
    ending = random.choice(endings)
    
    # Random emoji clusters for variety
    emoji_clusters = ["🌾🍚", "🎌🗻", "👨‍🌾🐄", "🍱🍙", "🌸🌸", "🐔🥚", "🍃🌱", "☀️🌾"]
    emojis = random.choice(emoji_clusters) if random.random() < 0.3 else ending
    
    structures = [
        f"⚽ {scream}!!\n{match_info}\n\n{scorer_part}!! {reaction}!!{tangent} {emojis}",
        f"⚽ {scream}!!\n{match_info}\n\nehhhh?! {scorer_part}!! {reaction}!!{tangent} {emojis}",
        f"⚽ {scream}!!\n{match_info}\n\noya oya... {scorer_part}!! {reaction}!!{tangent} {emojis}",
        f"⚽ {scream}!!\n{match_info}\n\nchotto matte... {scorer_part}!! {reaction}!!{tangent} {emojis}",
        f"⚽ {scream}!!\n{match_info}\n\nwah wah wah... {scorer_part}!! {reaction}!!{tangent} {emojis}",
        f"⚽ {scream}!!\n{match_info}\n\n*drops hoe in shock* {scorer_part}!! {reaction}!!{tangent} {emojis}",
        f"⚽ {scream}!!\n{match_info}\n\n*confused farmer noises* {scorer_part}!! {reaction}!!{tangent} {emojis}",
        f"⚽ {scream}!!\n{match_info}\n\nYUKI-CHAN COME QUICK!! {scorer_part}!! {reaction}!!{tangent} {emojis}",
        f"⚽ {scream}!!\n{match_info}\n\nara ara... {scorer_part}!! this is incredibru content!!{tangent} {emojis}",
        f"⚽ {scream}!!\n{match_info}\n\n*bows respectfurry* {scorer_part}!! arigatou gozaimasu!! {reaction}!!{tangent} {emojis}",
        f"⚽ {scream}!!\n{match_info}\n\nhontou ni?! rearry?! {scorer_part}!! {reaction}!! I cannot berieve my farmer eyes {emojis}",
        f"⚽ {scream}!!\n{match_info}\n\n*happy tractor noises* {scorer_part}!! even my tractor is cerebreating {emojis}",
    ]
    
    return random.choice(structures)


def get_random_persona_message(scorer: str, match_info: str, fantasy_info: dict = None) -> str:
    """
    Randomly pick persona:
    - 50% Drunk Russian (fan favorite)
    - 50% split among others (Hillbilly, Chicago, Japanese)
    """
    if random.random() < 0.5:
        # 50% Russian
        return get_drunk_russian_message(scorer, match_info, fantasy_info)
    else:
        # 50% split among other 3
        persona = random.choice([
            get_hillbilly_message,
            get_chicago_gangster_message,
            get_japanese_farmer_message,
        ])
        return persona(scorer, match_info, fantasy_info)


def update_rosters():
    """Fetch latest rosters from FPL API."""
    import sys
    sys.path.insert(0, '/root/.openclaw/workspace/fpl-edge')
    from data_layer import FPLDataLayer
    
    rosters = {
        "league_a": {"id": 157, "teams": {}},
        "league_b": {"id": 461, "teams": {}},
    }
    
    # Stoner's entry ID
    your_entry_id = 131923
    
    for league_key, league_id in [("league_a", 157), ("league_b", 461)]:
        dl = FPLDataLayer(league_id=league_id, your_entry_id=your_entry_id)
        dl.load_bootstrap()
        dl.load_league()
        
        for eid, entry in dl.entries.items():
            is_yours = entry.entry_id == your_entry_id
            squad = dl.load_squad(entry.entry_id)
            players = [dl.players[pid].name for pid in squad if pid in dl.players]
            
            rosters[league_key]["teams"][entry.name] = {
                "owner": entry.player_name,
                "entry_id": entry.entry_id,
                "is_yours": is_yours,
                "players": players,
            }
    
    # Save to file
    with open(ROSTER_FILE, 'w') as f:
        json.dump(rosters, f, indent=2)
    
    print(f"✅ Saved rosters to {ROSTER_FILE}")
    return rosters


def load_rosters() -> dict:
    """Load rosters from cache file."""
    if ROSTER_FILE.exists():
        with open(ROSTER_FILE) as f:
            return json.load(f)
    return update_rosters()


def find_player_team(scorer_name: str, rosters: dict = None) -> Tuple[Optional[str], Optional[str], bool, bool]:
    """
    Find which team(s) a player is on.
    Returns: (team_name, league, is_your_player, is_opponent_player)
    """
    if rosters is None:
        rosters = load_rosters()
    
    scorer_lower = scorer_name.lower()
    
    # Check common name variations
    # "Mohamed Salah" might appear as "Salah" in goal title
    scorer_parts = scorer_lower.split()
    
    your_player = False
    opponent_player = False
    found_team = None
    found_league = None
    
    for league_key in ["league_a", "league_b"]:
        league = rosters.get(league_key, {})
        
        for team_name, team_data in league.get("teams", {}).items():
            for player in team_data.get("players", []):
                player_lower = player.lower()
                
                # Check if scorer matches player (full name or last name)
                if scorer_lower in player_lower or any(part in player_lower for part in scorer_parts if len(part) > 3):
                    found_team = team_name
                    found_league = league_key
                    
                    if team_data.get("is_yours"):
                        your_player = True
                    else:
                        opponent_player = True
    
    return found_team, found_league, your_player, opponent_player


def get_fantasy_context(scorer_name: str, rosters: dict = None) -> Optional[dict]:
    """
    Get rich fantasy context for a scorer.
    Returns dict with team_name, owner, owner_first, is_yours, league or None.
    """
    if rosters is None:
        rosters = load_rosters()
    
    scorer_lower = scorer_name.lower()
    scorer_parts = scorer_lower.split()
    
    for league_key in ["league_a", "league_b"]:
        league = rosters.get(league_key, {})
        
        for team_name, team_data in league.get("teams", {}).items():
            for player in team_data.get("players", []):
                player_lower = player.lower()
                
                # Match logic: full name match or last name (>3 chars) match
                if scorer_lower in player_lower or any(part in player_lower for part in scorer_parts if len(part) > 3):
                    owner = team_data.get("owner", "")
                    owner_first = owner.split()[0] if owner else ""
                    
                    return {
                        "team_name": team_name,
                        "owner": owner,
                        "owner_first": owner_first,
                        "is_yours": team_data.get("is_yours", False),
                        "league": league_key,
                        "player_matched": player,  # The full player name we matched
                    }
    
    return None


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--update":
        update_rosters()
    else:
        # Test lookup
        rosters = load_rosters()
        
        test_players = ["Salah", "Haaland", "Palmer", "Saka", "Bruno Fernandes", "Isak"]
        
        for p in test_players:
            team, league, yours, opponent = find_player_team(p, rosters)
            status = "YOUR PLAYER! 🔥" if yours else ("OPPONENT ❌" if opponent else "neutral")
            print(f"{p}: {team} ({league}) - {status}")
