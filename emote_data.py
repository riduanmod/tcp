# File Name: emote_data.py

EVO_EMOTE_MAP = {
    1: 909000063, # AK47
    2: 909000068, # SCAR
    3: 909000075, # MP40
    4: 909000081, # M1014
    5: 909000085, # XM8
    6: 909000098, # UMP
    7: 909000090, # FAMAS
    8: 909033002, # MP5
    9: 909035007, # M1887
    10: 909033001, # M4A1
    11: 909037011, # FAST
    12: 909035012, # AN94
    13: 909038010, # THOMPSON
    14: 909039011, # M1014 V2
    15: 909040010, # MP40 V2
    16: 909041005, # GROZA
    17: 909042008, # WOODPECKER
    18: 909038012, # G18
    19: 909045001, # PARAFAL
    20: 909049010, # P90
    21: 909051003  # M60
}

# Name based Emote Mapping (Short names added)
EVO_NAME_MAP = {
    "ak47": 909000063, "ak": 909000063,
    "scar": 909000068,
    "mp40": 909000075,
    "m1014": 909000081, "m10": 909000081,
    "xm8": 909000085,
    "ump": 909000098,
    "famas": 909000090,
    "mp5": 909033002,
    "m1887": 909035007,
    "m4a1": 909033001,
    "fast": 909037011,
    "an94": 909035012,
    "thompson": 909038010,
    "m1014v2": 909039011,
    "mp40v2": 909040010,
    "groza": 909041005,
    "woodpecker": 909042008,
    "g18": 909038012,
    "parafal": 909045001,
    "p90": 909049010,
    "m60": 909051003
}

TOP_EMOTE_MAP = {
    1: 909050002,  # Ninja
    2: 909042007,  # 100 Lvl
    3: 909050028,  # Auraboat
    4: 909049012,  # Flying Guns
    5: 909000045,  # I Heart You
    6: 909000034,  # Pirate Flag
    7: 909000012,  # Push Up
    8: 909000006   # Chicken
}

def get_evo_emote_id(query):
    if not query: return None
    query_str = str(query).lower().replace(" ", "")
    if query_str.isdigit() and len(query_str) <= 2:
        return EVO_EMOTE_MAP.get(int(query_str))
    return EVO_NAME_MAP.get(query_str)

def get_top_emotes_msg(signature):
    return f"""[C][B][FF0000]───  Top  Emote  SL  ───
[FFFFFF] 1 [FFFF00]> Ninja
[FFFFFF] 2 > 100 Lvl
[FFFFFF] 3 > Auraboat
[FFFFFF] 4 > Flying Guns
[FFFFFF] 5 > I Heart You
[FFFFFF] 6 > Pirate Flag
[FFFFFF] 7 > Push Up
[FFFFFF] 8 > Chicken
[FF0000]────────────
{signature}
[FF0000]────────────"""

def get_evo_emotes_msg(signature):
    return f"""[C][B][FF0000]─── Evo  Emotes  SL ───
[FFFFFF] 1  > AK47
[FFFFFF] 2  > SCAR
[FFFFFF] 3  > MP40
[FFFFFF] 4  > M1014
[FFFFFF] 5  > XM8
[FFFFFF] 6  > UMP
[FFFFFF] 7  > FAMAS
[FFFFFF] 8  > MP5
[FFFFFF] 9  > M1887
[FFFFFF] 10 > M4A1
[FFFFFF] 11 > FAST
[FFFFFF] 12 > AN94
[FFFFFF] 13 > THOMPSON
[FFFFFF] 14 > M1014V2
[FFFFFF] 15 > MP40V2
[FFFFFF] 16 > GROZA
[FFFFFF] 17 > WOODPECKER
[FFFFFF] 18 > G18
[FFFFFF] 19 > PARAFAL
[FFFFFF] 20 > P90
[FFFFFF] 21 > M60
[FF0000]────────────
{signature}
[FF0000]────────────"""

def get_yt_list_msg(signature):
    return f"""[C][B][FF0000]──  Available  YouTuber  ──
[FFFFFF] 1 > rrr
[FFFFFF] 2 > tonde 
[FFFFFF] 3 > kabbo
[FFFFFF] 4 > blade 
[FFFFFF] 5 > flicker
[FFFFFF] 6 > zara
[FFFFFF] 7 > roxman
[FF0000]────────────
[00FF00]Usage: /yt [name] [uid]
[FFFFFF]Example: /yt tonde 6075[FFFFFF]498411
[FF0000]────────────
{signature}
[FF0000]────────────"""