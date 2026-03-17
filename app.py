import os, sys, time, pickle, json, random, socket, signal, threading, asyncio, base64, binascii, ssl, re, urllib3, jwt, traceback, requests, aiohttp, pytz

from bundle_data import BUNDLE_MAP, get_bundle_menu
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
from threading import Thread
from emote_data import get_evo_emote_id, get_top_emotes_msg, get_evo_emotes_msg, get_yt_list_msg
from flask import Flask, jsonify, request
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from google.protobuf.timestamp_pb2 import Timestamp
from cfonts import render, say

from protobuf_decoder.protobuf_decoder import Parser
from xC4 import *
from xHeaders import *
from Pb2 import DEcwHisPErMsG_pb2, MajoRLoGinrEs_pb2, PorTs_pb2, MajoRLoGinrEq_pb2, sQ_pb2, Team_msg_pb2, title_pb2
from game_version import CLIENT_VERSION, CLIENT_VERSION_CODE, UNITY_VERSION, RELEASE_VERSION, ANDROID_OS_VERSION, USER_AGENT_MODEL

# =================== CONFIGURATION ======================
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)  

# VariabLes dyli 
#------------------------------------------#
online_writer = None
whisper_writer = None
spammer_uid = None
spam_chat_id = None
spam_uid = None
Spy = False
# --- Emote Spam Task Variables ---
fast_spam_running = False
fast_spam_task = None
custom_spam_running = False
custom_spam_task = None
lag_running = False
lag_task = None
spam_request_running = False
spam_request_task = None

evo_fast_spam_running = False
evo_fast_spam_task = None
evo_custom_spam_running = False
evo_custom_spam_task = None
evo_cycle_running = False
evo_cycle_task = None

Chat_Leave = False
ACTUAL_BOT_UID = None
silent_join_mode = False
current_squad_owner = None  # <--- এটি নতুন গ্লোবাল ভ্যারিয়েবল
DEV_SIGNATURE = "[FF0000] Dev:[FFFFFF]—͟͞͞ </> Ɽɩɗʋαɳʋℓ ɨѕℓαɱ"
# =================== HTTP HEADERS ======================
Hr = {
    'X-Unity-Version': UNITY_VERSION,
    'ReleaseVersion': RELEASE_VERSION,
    'Content-Type': 'application/x-www-form-urlencoded',
    'X-GA': 'v1 1',
    'User-Agent': f"Dalvik/2.1.0 (Linux; U; {ANDROID_OS_VERSION}; {USER_AGENT_MODEL} Build/PI)",
    'Connection': 'Keep-Alive',
    'Accept-Encoding': 'gzip'
}
# =======================================================

# Badge values for s1 to s5 commands
BADGE_VALUES = {
    "r1": 0,
    "r2": 64,
    "r3": 32768,    
    "r4": 262144,    
    "r5": 1048576,
    "r6": 2048
}

def dec_to_hex(decimal):
    """Convert decimal to hex string"""
    hex_str = hex(decimal)[2:]
    return hex_str.upper() if len(hex_str) % 2 == 0 else '0' + hex_str.upper()
    
async def ArohiAccepted(uid, code, K, V, region="SG"):
    """
    অটোমেটিকভাবে স্কোয়াড/টিম ইনভাইট একসেপ্ট করার ফাংশন
    """
    fields = {
        1: 4,
        2: {
            1: int(uid),
            3: int(uid),
            8: 1,
            9: {
                2: 161,
                4: "y[WW",
                6: 11,
                8: CLIENT_VERSION,
                9: 3,
                10: 1
            },
            10: str(code),
        }
    }
    
    if region.lower() == "ind":
        packet_header = '0514'
    elif region.lower() == "bd":
        packet_header = '0519'
    else:
        packet_header = '0515'
        
    proto_hex = (await CrEaTe_ProTo(fields)).hex()
    return await GeneRaTePk(proto_hex, packet_header, K, V)

async def encrypt_packet(packet_hex, key, iv):
    """Encrypt packet using AES CBC"""
    cipher = AES.new(key, AES.MODE_CBC, iv)
    packet_bytes = bytes.fromhex(packet_hex)
    padded_packet = pad(packet_bytes, AES.block_size)
    encrypted = cipher.encrypt(padded_packet)
    return encrypted.hex()

async def nmnmmmmn(packet_hex, key, iv):
    """Wrapper for encrypt_packet"""
    return await encrypt_packet(packet_hex, key, iv)

async def auto_welcome_emote(sender_uid, key, iv, region):
    """স্কোয়াডে জয়েন করার পর অটোমেটিকভাবে 909049012 ইমোট বট এবং সেন্ডার উভয়কে দেওয়ার ফাংশন"""
    global ACTUAL_BOT_UID
    try:
        emote_id = 909049012
        
        # বট অন হওয়ার পর যে আসল গেম ইউআইডি জেনারেট হয়েছে সেটি নেওয়া
        if not ACTUAL_BOT_UID:
            print("❌ [Error] Actual Bot Game UID not captured yet!")
            return
            
        bot_uid = ACTUAL_BOT_UID
        
        # স্কোয়াড পুরোপুরি সিঙ্ক হওয়ার জন্য ২ সেকেন্ড অপেক্ষা
        await asyncio.sleep(0.1) 
        
        # ১. সেন্ডারের (যে ইনভাইট করেছে বা জয়েন করেছে) আইডিতে ইমোট দেওয়া
        emote_packet_sender = await Emote_k(int(sender_uid), emote_id, key, iv, region)
        await SEndPacKeT(whisper_writer, online_writer, 'OnLine', emote_packet_sender)
        
        # সার্ভার যেন প্যাকেট ব্লক না করে তার জন্য সামান্য একটু গ্যাপ (0.2s)
        await asyncio.sleep(0.1)
        
        # ২. বটের নিজের আইডিতে ইমোট দেওয়া
        emote_packet_bot = await Emote_k(bot_uid, emote_id, key, iv, region)
        await SEndPacKeT(whisper_writer, online_writer, 'OnLine', emote_packet_bot)
        
        print(f"🤖 [Auto-Emote] Dual emote success! Bot: {bot_uid} & Sender: {sender_uid}")
    except Exception as e:
        print(f"Error sending auto welcome emote: {e}")

async def leave_squad(key, iv, region):
    """Leave squad"""
    fields = {
        1: 7,
        2: {
            1: 12480598706
        }
    }
    
    packet = (await CrEaTe_ProTo(fields)).hex()
    
    if region.lower() == "ind":
        packet_type = '0514'
    elif region.lower() == "bd":
        packet_type = "0519"
    else:
        packet_type = "0515"
        
    return await GeneRaTePk(packet, packet_type, key, iv)    
    
async def request_join_with_badge(target_uid, badge_value, key, iv, region):
    """Send join request with specific badge"""
    fields = {
        1: 33,
        2: {
            1: int(target_uid),
            2: region.upper(),
            3: 1,
            4: 1,
            5: bytes([1, 7, 9, 10, 11, 18, 25, 26, 32]),
            6: "iG:[C][B][FF0000] KRISHNA",
            7: 330,
            8: 1000,
            10: region.upper(),
            11: bytes([49, 97, 99, 52, 98, 56, 48, 101, 99, 102, 48, 52, 55, 56,
                       97, 52, 52, 50, 48, 51, 98, 102, 56, 102, 97, 99, 54, 49, 50, 48, 102, 53]),
            12: 1,
            13: int(target_uid),
            14: {
                1: 2203434355,
                2: 8,
                3: "\u0010\u0015\b\n\u000b\u0013\f\u000f\u0011\u0004\u0007\u0002\u0003\r\u000e\u0012\u0001\u0005\u0006"
            },
            16: 1,
            17: 1,
            18: 312,
            19: 46,
            23: bytes([16, 1, 24, 1]),
            24: int(await xBunnEr()),
            26: "",
            28: "",
            31: {
                1: 1,
                2: badge_value
            },
            32: badge_value,
            34: {
                1: int(target_uid),
                2: 8,
                3: bytes([15,6,21,8,10,11,19,12,17,4,14,20,7,2,1,5,16,3,13,18])
            }
        },
        10: "en",
        13: {
            2: 1,
            3: 1
        }
    }
    
    packet = (await CrEaTe_ProTo(fields)).hex()
    
    if region.lower() == "ind":
        packet_type = '0514'
    elif region.lower() == "bd":
        packet_type = "0519"
    else:
        packet_type = "0515"
        
    return await GeneRaTePk(packet, packet_type, key, iv)    

async def request_join_with_custom_profile(target_uid, badge_value, avatar_id, key, iv, region):
    """Custom avatar and badge setup for secondary accounts from JSON"""
    fields = {
        1: 33,
        2: {
            1: int(target_uid),
            2: region.upper(),
            3: 1,
            4: 1,
            5: bytes([1, 7, 9, 10, 11, 18, 25, 26, 32]),
            6: "iG:[C][B][FF0000] YT_SUPPORT",
            7: 330,
            8: 1000,
            10: region.upper(),
            11: bytes([49, 97, 99, 52, 98, 56, 48, 101, 99, 102, 48, 52, 55, 56,
                       97, 52, 52, 50, 48, 51, 98, 102, 56, 102, 97, 99, 54, 49, 50, 48, 102, 53]),
            12: 1,
            13: int(target_uid),
            14: {
                1: 2203434355,
                2: 8,
                3: "\u0010\u0015\b\n\u000b\u0013\f\u000f\u0011\u0004\u0007\u0002\u0003\r\u000e\u0012\u0001\u0005\u0006"
            },
            16: 1,
            17: 1,
            18: 312,
            19: 46,
            23: bytes([16, 1, 24, 1]),
            24: int(avatar_id),  # <--- এখানে xBunnEr() এর বদলে সরাসরি JSON থেকে পাওয়া avatar_id বসানো হয়েছে
            26: "",
            28: "",
            31: {
                1: 1,
                2: badge_value
            },
            32: badge_value,
            34: {
                1: int(target_uid),
                2: 8,
                3: bytes([15,6,21,8,10,11,19,12,17,4,14,20,7,2,1,5,16,3,13,18])
            }
        },
        10: "en",
        13: {
            2: 1,
            3: 1
        }
    }
    
    packet = (await CrEaTe_ProTo(fields)).hex()
    
    if region.lower() == "ind":
        packet_type = '0514'
    elif region.lower() == "bd":
        packet_type = "0519"
    else:
        packet_type = "0515"
        
    return await GeneRaTePk(packet, packet_type, key, iv)

async def send_single_invite_from_alt(account_info, target_uid, region):
    """Logs into the alt account temporarily, sends ONE invite SUPER FAST, and disconnects."""
    uid = account_info["uid"]
    pw = account_info["password"]
    # JSON থেকে ডাটা রিড করছে, যদি না পায় তবে ডিফল্ট একটা ভ্যালু নিবে
    badge_val = account_info.get("badge", 1048576)
    avatar_val = account_info.get("avatar", 902042010)

    try:
        # 1. Background Authentication
        open_id, access_token = await GeNeRaTeAccEss(uid, pw)
        if not open_id: return False, "Auth Failed (Garena Reject)"

        PyL = await EncRypTMajoRLoGin(open_id, access_token)
        MajoRLoGinResPonsE = await MajorLogin(PyL)
        if not MajoRLoGinResPonsE: return False, "MajorLogin Failed"

        MajoRLoGinauTh = await DecRypTMajoRLoGin(MajoRLoGinResPonsE)
        LoGinDaTa = await GetLoginData(MajoRLoGinauTh.url, PyL, MajoRLoGinauTh.token)
        DecodedLogin = await DecRypTLoGinDaTa(LoGinDaTa)
        OnLineiP, OnLineporT = DecodedLogin.Online_IP_Port.split(":")

        AutHToKen = await xAuThSTarTuP(int(MajoRLoGinauTh.account_uid), MajoRLoGinauTh.token, int(MajoRLoGinauTh.timestamp), MajoRLoGinauTh.key, MajoRLoGinauTh.iv)

        # 2. Temporary TCP Connection
        reader, writer = await asyncio.open_connection(OnLineiP, int(OnLineporT))
        writer.write(bytes.fromhex(AutHToKen))
        await writer.drain()

        # ডিলে কমিয়ে ০.১ সেকেন্ড করা হয়েছে যাতে লগিন হওয়ার সাথে সাথেই ইনভাইট যায়
        await asyncio.sleep(0.1) 

        # 3. Generate and send exact 1 single join packet (Using JSON Avatar)
        join_packet = await request_join_with_custom_profile(
            target_uid=target_uid,
            badge_value=badge_val,
            avatar_id=avatar_val,
            key=MajoRLoGinauTh.key,
            iv=MajoRLoGinauTh.iv,
            region=region
        )

        writer.write(join_packet)
        await writer.drain()

        # ইনভাইট সেন্ড হওয়ার পর দ্রুত কানেকশন ক্লোজ করার জন্য ডিলে কমানো হয়েছে
        await asyncio.sleep(0.1) 

        # 4. Clean Disconnect
        writer.close()
        await writer.wait_closed()
        
        return True, "Invite sent"
    except Exception as e:
        return False, str(e)


async def process_yt_invite(account_info, target_uid, region, chat_type, reply_uid, reply_chat_id, main_key, main_iv):
    """Background task handler for the /yt command"""
    success, msg = await send_single_invite_from_alt(account_info, target_uid, region)
    if success:
        success_msg = f"[B][C][00FF00]✅ Successfully Sent 1 Join Request!\n🎯 Target: {target_uid}\n👤 From: {account_info['name']}\n"
        await safe_send_message(chat_type, success_msg, reply_uid, reply_chat_id, main_key, main_iv)
    else:
        error_msg = f"[B][C][FF0000]❌ Failed to send invite from '{account_info['name']}': {msg}\n"
        await safe_send_message(chat_type, error_msg, reply_uid, reply_chat_id, main_key, main_iv)

async def process_all_yt_invites(accounts, delay_time, target_uid, region, chat_type, reply_uid, reply_chat_id, main_key, main_iv):
    """Background task to send invites from all YT accounts sequentially"""
    for index, acc in enumerate(accounts):
        success, msg = await send_single_invite_from_alt(acc, target_uid, region)
        
        if success:
            success_msg = f"[B][C][00FF00]✅ Invite Sent ({index+1}/{len(accounts)})!\n🎯 Target: {target_uid}\n👤 From: {acc['name']}\n"
            await safe_send_message(chat_type, success_msg, reply_uid, reply_chat_id, main_key, main_iv)
        else:
            error_msg = f"[B][C][FF0000]❌ Failed from '{acc['name']}': {msg}\n"
            await safe_send_message(chat_type, error_msg, reply_uid, reply_chat_id, main_key, main_iv)
        
        # যদি এটি শেষ অ্যাকাউন্ট না হয়, তাহলে JSON-এ দেওয়া সময় অনুযায়ী গ্যাপ দিবে
        if index < len(accounts) - 1:
            wait_msg = f"[FFFFFF]⏳ Waiting {delay_time} seconds before next invite...\n"
            await safe_send_message(chat_type, wait_msg, reply_uid, reply_chat_id, main_key, main_iv)
            await asyncio.sleep(delay_time)
            
    # সব ইনভাইট শেষ হলে ফাইনাল মেসেজ
    final_msg = f"[B][C][FFFF00]🎉 ALL INVITES COMPLETED!\n[FFFFFF]Successfully processed {len(accounts)} accounts for UID {target_uid}.\n"
    await safe_send_message(chat_type, final_msg, reply_uid, reply_chat_id, main_key, main_iv)
                
async def reset_bot_state(key, iv, region):
    """Reset bot to solo mode before spam"""
    try:
        leave_packet = await leave_squad(key, iv, region)
        await SEndPacKeT(whisper_writer, online_writer, 'OnLine', leave_packet)
        await asyncio.sleep(0.5)
        print("✅ Bot state reset - left squad")
        return True
    except Exception as e:
        print(f"❌ Error resetting bot: {e}")
        return False    

async def handle_badge_command(cmd, inPuTMsG, uid, chat_id, key, iv, region, chat_type):
    """Handle individual badge commands"""
    parts = inPuTMsG.strip().split()
    if len(parts) < 2:
        error_msg = f"[B][C][FF0000]❌ Usage: /{cmd} (uid)\nExample: /{cmd} 123456789\n"
        await safe_send_message(chat_type, error_msg, uid, chat_id, key, iv)
        return
    
    target_uid = parts[1]
    badge_value = BADGE_VALUES.get(cmd, 1048576)
    
    if not target_uid.isdigit():
        error_msg = f"[B][C][FF0000]❌ Please write a valid player ID!\n"
        await safe_send_message(chat_type, error_msg, uid, chat_id, key, iv)
        return
    
    initial_msg = f"[B][C][1E90FF]🌀 Request received! Preparing to spam {target_uid}...\n"
    await safe_send_message(chat_type, initial_msg, uid, chat_id, key, iv)
    
    try:
        await reset_bot_state(key, iv, region)
        join_packet = await request_join_with_badge(target_uid, badge_value, key, iv, region)
        spam_count = 5
        
        for i in range(spam_count):
            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', join_packet)
            print(f"✅ Sent /{cmd} request #{i+1} with badge {badge_value}")
            await asyncio.sleep(0.1)
        
        success_msg = f"[B][C][00FF00]✅ Successfully Sent {spam_count} Join Requests!\n🎯 Target: {target_uid}\n🏷️ Badge: {badge_value}\n"
        await safe_send_message(chat_type, success_msg, uid, chat_id, key, iv)
        
        await asyncio.sleep(1)
        await reset_bot_state(key, iv, region)
        
    except Exception as e:
        error_msg = f"[B][C][FF0000]❌ Error in /{cmd}: {str(e)}\n"
        await safe_send_message(chat_type, error_msg, uid, chat_id, key, iv)

# ---- Random Colores ----
def get_random_color():
    colors = [
        "[FF0000]", "[00FF00]", "[0000FF]", "[FFFF00]", "[FF00FF]", "[00FFFF]", "[FFFFFF]", "[FFA500]",
        "[A52A2A]", "[800080]", "[000000]", "[808080]", "[C0C0C0]", "[FFC0CB]", "[FFD700]", "[ADD8E6]",
        "[90EE90]", "[D2691E]", "[DC143C]", "[00CED1]", "[9400D3]", "[F08080]", "[20B2AA]", "[FF1493]",
        "[7CFC00]", "[B22222]", "[FF4500]", "[DAA520]", "[00BFFF]", "[00FF7F]", "[4682B4]", "[6495ED]",
        "[5F9EA0]", "[DDA0DD]", "[E6E6FA]", "[B0C4DE]", "[556B2F]", "[8FBC8F]", "[2E8B57]", "[3CB371]",
        "[6B8E23]", "[808000]", "[B8860B]", "[CD5C5C]", "[8B0000]", "[FF6347]", "[FF8C00]", "[BDB76B]",
        "[9932CC]", "[8A2BE2]", "[4B0082]", "[6A5ACD]", "[7B68EE]", "[4169E1]", "[1E90FF]", "[191970]",
        "[00008B]", "[000080]", "[008080]", "[008B8B]", "[B0E0E6]", "[AFEEEE]", "[E0FFFF]", "[F5F5DC]",
        "[FAEBD7]"
    ]
    return random.choice(colors)

async def execute_troll_sequence(team_code, key, iv, region):
    """স্বাধীন ট্রল ফাংশন: জয়েন, ইমোট, মেসেজ এবং লিভ এর লজিক"""
    global silent_join_mode, current_squad_owner, ACTUAL_BOT_UID

    # সাইলেন্ট মোড অন এবং ওনার আইডি রিসেট
    silent_join_mode = True
    current_squad_owner = None

    try:
        # ১. জয়েন প্যাকেট পাঠানো
        join_packet = await GenJoinSquadsPacket(team_code, key, iv)
        await SEndPacKeT(whisper_writer, online_writer, 'OnLine', join_packet)
        print(f"🤖 [Troll] Joined team: {team_code}")

        # স্কোয়াডের ডাটা সিঙ্ক হওয়ার জন্য অপেক্ষা (TcPOnLine থেকে আইডি রিসিভ করা)
        for _ in range(15): # সর্বোচ্চ ৩ সেকেন্ড অপেক্ষা করবে
            if current_squad_owner is not None:
                break
            await asyncio.sleep(0.2)

        # স্ক্রিনে ক্যারেক্টার শো করার জন্য আপনার দেওয়া ০.৫ সেকেন্ড ডিলে
        await asyncio.sleep(0.5)

        if not current_squad_owner:
            print("❌ [Troll] Error: Could not get squad owner UID. Aborting.")
            return

        # ২. ইমোট দেওয়া
        emote_id = 909000034
        emote_packet = await Emote_k(ACTUAL_BOT_UID, emote_id, key, iv, region)
        await SEndPacKeT(whisper_writer, online_writer, 'OnLine', emote_packet)
        print(f"🎭 [Troll] Performed emote: {emote_id}")

        await asyncio.sleep(0.5)

        # ৩. মেসেজ দেওয়া
        troll_msg = "[B][C][FFFFFF]Arey kibhabe bot team e chole aslam? Team e to dekhi sobai pura noob!"
        P = await SEndMsG(0, troll_msg, current_squad_owner, current_squad_owner, key, iv)
        await SEndPacKeT(whisper_writer, online_writer, 'ChaT', P)
        print("💬 [Troll] Sent message!")

        # ৪. লিভ নেওয়ার জন্য অপেক্ষা (৪.০ সেকেন্ড)
        await asyncio.sleep(4.0)

        leave_packet = await ExiT(None, key, iv)
        await SEndPacKeT(whisper_writer, online_writer, 'OnLine', leave_packet)
        print(f"🚪 [Troll] Left team.")

    except Exception as e:
        print(f"❌ [Troll] Failed: {e}")
    finally:
        # কাজ শেষে সব নরমাল করে দেওয়া
        silent_join_mode = False
        current_squad_owner = None


        
async def encrypted_proto(encoded_hex):
    key = b'Yg&tc%DEuh6%Zc^8'
    iv = b'6oyZDr22E3ychjM%'
    cipher = AES.new(key, AES.MODE_CBC, iv)
    padded_message = pad(encoded_hex, AES.block_size)
    encrypted_payload = cipher.encrypt(padded_message)
    return encrypted_payload
    
async def GeNeRaTeAccEss(uid, password):
    url = "https://100067.connect.garena.com/oauth/guest/token/grant"
    headers = {
        "Host": "100067.connect.garena.com",
        "User-Agent": f"Dalvik/2.1.0 (Linux; U; {ANDROID_OS_VERSION}; {USER_AGENT_MODEL} Build/PI)",
        "Content-Type": "application/x-www-form-urlencoded"
    }
    # বাকি কোড অপরিবর্তিত থাকবে...

    data = {
        "uid": uid,
        "password": password,
        "response_type": "token",
        "client_type": "2",
        "client_secret": "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3",
        "client_id": "100067"
    }
    
    # SSL Bypass for Termux environment
    ssl_ctx = ssl.create_default_context()
    ssl_ctx.check_hostname = False
    ssl_ctx.verify_mode = ssl.CERT_NONE
    
    try:
        # Using TCPConnector for robust connection handling
        connector = aiohttp.TCPConnector(ssl=ssl_ctx)
        async with aiohttp.ClientSession(connector=connector) as session:
            async with session.post(url, headers=headers, data=data, timeout=15) as response:
                if response.status != 200:
                    print(f"\n[Auth Error] Garena Server Rejected. Status Code: {response.status}")
                    return None, None
                d = await response.json()
                return d.get("open_id"), d.get("access_token")
    except Exception as e:
        print(f"\n[Auth Exception] Connection Timeout/Failed: {str(e)}")
        return None, None



async def EncRypTMajoRLoGin(open_id, access_token):
    major_login = MajoRLoGinrEq_pb2.MajorLogin()
    major_login.event_time = str(datetime.now())[:-7]
    major_login.game_name = "free fire"
    major_login.platform_id = 1
    major_login.client_version = CLIENT_VERSION
    major_login.system_software = f"{ANDROID_OS_VERSION} / API-28 (PQ3B.190801.10101846/G9650ZHU2ARC6)"
    major_login.system_hardware = "Handheld"
    major_login.telecom_operator = "Verizon"
    major_login.network_type = "WIFI"
    major_login.screen_width = 1920
    major_login.screen_height = 1080
    major_login.screen_dpi = "280"
    major_login.processor_details = "ARM64 FP ASIMD AES VMH | 2865 | 4"
    major_login.memory = 3003
    major_login.gpu_renderer = "Adreno (TM) 640"
    major_login.gpu_version = "OpenGL ES 3.1 v1.46"
    major_login.unique_device_id = "Google|34a7dcdf-a7d5-4cb6-8d7e-3b0e448a0c57"
    major_login.client_ip = "223.191.51.89"
    major_login.language = "en"
    major_login.open_id = open_id
    major_login.open_id_type = "4"
    major_login.device_type = "Handheld"
    memory_available = major_login.memory_available
    memory_available.version = 55
    memory_available.hidden_value = 81
    major_login.access_token = access_token
    major_login.platform_sdk_id = 1
    major_login.network_operator_a = "Verizon"
    major_login.network_type_a = "WIFI"
    major_login.client_using_version = "7428b253defc164018c604a1ebbfebdf"
    major_login.external_storage_total = 36235
    major_login.external_storage_available = 31335
    major_login.internal_storage_total = 2519
    major_login.internal_storage_available = 703
    major_login.game_disk_storage_available = 25010
    major_login.game_disk_storage_total = 26628
    major_login.external_sdcard_avail_storage = 32992
    major_login.external_sdcard_total_storage = 36235
    major_login.login_by = 3
    major_login.library_path = "/data/app/com.dts.freefireth-YPKM8jHEwAJlhpmhDhv5MQ==/lib/arm64"
    major_login.reg_avatar = 1
    major_login.library_token = "5b892aaabd688e571f688053118a162b|/data/app/com.dts.freefireth-YPKM8jHEwAJlhpmhDhv5MQ==/base.apk"
    major_login.channel_type = 3
    major_login.cpu_type = 2
    major_login.cpu_architecture = "64"
    major_login.client_version_code = CLIENT_VERSION_CODE
    # বাকি কোড অপরিবর্তিত থাকবে...

    major_login.graphics_api = "OpenGLES2"
    major_login.supported_astc_bitset = 16383
    major_login.login_open_id_type = 4
    major_login.analytics_detail = b"FwQVTgUPX1UaUllDDwcWCRBpWA0FUgsvA1snWlBaO1kFYg=="
    major_login.loading_time = 13564
    major_login.release_channel = "android"
    major_login.extra_info = "KqsHTymw5/5GB23YGniUYN2/q47GATrq7eFeRatf0NkwLKEMQ0PK5BKEk72dPflAxUlEBir6Vtey83XqF593qsl8hwY="
    major_login.android_engine_init_flag = 110009
    major_login.if_push = 1
    major_login.is_vpn = 1
    major_login.origin_platform_type = "4"
    major_login.primary_platform_type = "4"
    string = major_login.SerializeToString()
    return  await encrypted_proto(string)

async def MajorLogin(payload):
    url = "https://loginbp.ggblueshark.com/MajorLogin"
    ssl_context = ssl.create_default_context()
    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE
    async with aiohttp.ClientSession() as session:
        async with session.post(url, data=payload, headers=Hr, ssl=ssl_context) as response:
            if response.status == 200: return await response.read()
            return None

async def GetLoginData(base_url, payload, token):
    url = f"{base_url}/GetLoginData"
    ssl_context = ssl.create_default_context()
    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE
    Hr['Authorization']= f"Bearer {token}"
    async with aiohttp.ClientSession() as session:
        async with session.post(url, data=payload, headers=Hr, ssl=ssl_context) as response:
            if response.status == 200: return await response.read()
            return None

async def DecRypTMajoRLoGin(MajoRLoGinResPonsE):
    proto = MajoRLoGinrEs_pb2.MajorLoginRes()
    proto.ParseFromString(MajoRLoGinResPonsE)
    return proto

async def DecRypTLoGinDaTa(LoGinDaTa):
    proto = PorTs_pb2.GetLoginData()
    proto.ParseFromString(LoGinDaTa)
    return proto

async def DecodeWhisperMessage(hex_packet):
    packet = bytes.fromhex(hex_packet)
    proto = DEcwHisPErMsG_pb2.DecodeWhisper()
    proto.ParseFromString(packet)
    return proto
    
async def decode_team_packet(hex_packet):
    packet = bytes.fromhex(hex_packet)
    proto = sQ_pb2.recieved_chat()
    proto.ParseFromString(packet)
    return proto
    
async def xAuThSTarTuP(TarGeT, token, timestamp, key, iv):
    uid_hex = hex(TarGeT)[2:]
    uid_length = len(uid_hex)
    encrypted_timestamp = await DecodE_HeX(timestamp)
    encrypted_account_token = token.encode().hex()
    encrypted_packet = await EnC_PacKeT(encrypted_account_token, key, iv)
    encrypted_packet_length = hex(len(encrypted_packet) // 2)[2:]
    if uid_length == 9: headers = '0000000'
    elif uid_length == 8: headers = '00000000'
    elif uid_length == 10: headers = '000000'
    elif uid_length == 7: headers = '000000000'
    else: print('Unexpected length') ; headers = '0000000'
    return f"0115{headers}{uid_hex}{encrypted_timestamp}00000{encrypted_packet_length}{encrypted_packet}"
     
async def cHTypE(H):
    if not H: return 'Squid'
    elif H == 1: return 'CLan'
    elif H == 2: return 'PrivaTe'
    
async def SEndMsG(H , message , Uid , chat_id , key , iv):
    TypE = await cHTypE(H)
    if TypE == 'Squid': msg_packet = await xSEndMsgsQ(message , chat_id , key , iv)
    elif TypE == 'CLan': msg_packet = await xSEndMsg(message , 1 , chat_id , chat_id , key , iv)
    elif TypE == 'PrivaTe': msg_packet = await xSEndMsg(message , 2 , Uid , Uid , key , iv)
    return msg_packet

async def SEndPacKeT(OnLinE , ChaT , TypE , PacKeT):
    if TypE == 'ChaT' and ChaT: whisper_writer.write(PacKeT) ; await whisper_writer.drain()
    elif TypE == 'OnLine': online_writer.write(PacKeT) ; await online_writer.drain()
    else: return 'UnsoPorTed TypE ! >> ErrrroR (:():)' 
async def show_message_on_head(text, target_uid, key, iv, region="BD"):
    """
    ক্যারেক্টারের মাথার উপর টেক্সট বাবল শো করানোর ফাইনাল এক্সিকিউশন ফাংশন।
    """
    global whisper_writer, online_writer, ACTUAL_BOT_UID
    try:
        # মেসেজটি সুন্দরভাবে দেখানোর জন্য বোল্ড এবং ডিফল্ট কালার যুক্ত করা
        formatted_msg = f"[B][C][FFFF00]{text}" 
        
        # গেমের 3D ক্যারেক্টারের মাথার উপর মেসেজ ভাসানোর মূল শর্ত হলো:
        # Packet এর Sender UID আর লবিতে দাঁড়িয়ে থাকা বটের UID হুবহু এক হতে হবে।
        if not ACTUAL_BOT_UID:
            print("❌ [Error] Bot UID not found! Cannot show overhead message.")
            return False
            
        # xC4.py এর নতুন ফাংশনটি কল করা হচ্ছে
        bubble_packet = await Msg_Sq_Overhead(formatted_msg, target_uid, ACTUAL_BOT_UID, key, iv, region)
        
        # TCP সকেটে প্যাকেট পুশ করা
        if whisper_writer and online_writer:
            await SEndPacKeT(whisper_writer, online_writer, 'ChaT', bubble_packet)
            print(f"💬 [Success] মাথার উপর শো করানো হয়েছে: {text}")
            return True
        else:
            print("❌ [Error] TCP Writers are not connected.")
            return False
    except Exception as e:
        print(f"❌ [Error] Failed to show message on head: {e}")
        return False

        
async def safe_send_message(chat_type, message, target_uid, chat_id, key, iv, max_retries=3):
    """Safely send message with retry mechanism"""
    for attempt in range(max_retries):
        try:
            P = await SEndMsG(chat_type, message, target_uid, chat_id, key, iv)
            await SEndPacKeT(whisper_writer, online_writer, 'ChaT', P)
            print(f"Message sent successfully on attempt {attempt + 1}")
            return True
        except Exception as e:
            print(f"Failed to send message (attempt {attempt + 1}): {e}")
            if attempt < max_retries - 1:
                await asyncio.sleep(0.5)
    return False

async def evo_emote_spam(uids, number, key, iv, region):
    """Send evolution emotes based on number mapping"""
    try:
        emote_id = EMOTE_MAP.get(int(number))
        if not emote_id:
            return False, f"Invalid number! Use 1-21 only."
        
        success_count = 0
        for uid in uids:
            try:
                uid_int = int(uid)
                H = await Emote_k(uid_int, emote_id, key, iv, region)
                await SEndPacKeT(whisper_writer, online_writer, 'OnLine', H)
                success_count += 1
                await asyncio.sleep(0.1)
            except Exception as e:
                print(f"Error sending evo emote to {uid}: {e}")
        
        return True, f"Sent evolution emote {number} (ID: {emote_id}) to {success_count} player(s)"
    except Exception as e:
        return False, f"Error in evo_emote_spam: {str(e)}"

async def evo_fast_emote_spam(uids, number, key, iv, region):
    """Fast evolution emote spam function"""
    global evo_fast_spam_running
    count = 0
    max_count = 25
    
    emote_id = EMOTE_MAP.get(int(number))
    if not emote_id:
        return False, f"Invalid number! Use 1-21 only."
    
    while evo_fast_spam_running and count < max_count:
        for uid in uids:
            try:
                uid_int = int(uid)
                H = await Emote_k(uid_int, emote_id, key, iv, region)
                await SEndPacKeT(whisper_writer, online_writer, 'OnLine', H)
            except Exception as e:
                print(f"Error in evo_fast_emote_spam for uid {uid}: {e}")
        
        count += 1
        await asyncio.sleep(0.1)
    
    return True, f"Completed fast evolution emote spam {count} times"

async def evo_custom_emote_spam(uids, number, times, key, iv, region):
    """Custom evolution emote spam with specified repeat times"""
    global evo_custom_spam_running
    count = 0
    
    emote_id = EMOTE_MAP.get(int(number))
    if not emote_id:
        return False, f"Invalid number! Use 1-21 only."
    
    while evo_custom_spam_running and count < times:
        for uid in uids:
            try:
                uid_int = int(uid)
                H = await Emote_k(uid_int, emote_id, key, iv, region)
                await SEndPacKeT(whisper_writer, online_writer, 'OnLine', H)
            except Exception as e:
                print(f"Error in evo_custom_emote_spam for uid {uid}: {e}")
        
        count += 1
        await asyncio.sleep(0.1)
    
    return True, f"Completed custom evolution emote spam {count} times"
# ==========================================
# EMOTE SPAM & CYCLE ASYNC ROUTINES
# ==========================================

async def fast_emote_spam(uids, emote_id, key, iv, region):
    global fast_spam_running, whisper_writer, online_writer
    count = 0
    max_count = 25 # সেফটি লিমিট
    while fast_spam_running and count < max_count:
        tasks = []
        for uid in uids:
            if uid.isdigit():
                tasks.append(SEndPacKeT(whisper_writer, online_writer, 'OnLine', await Emote_k(int(uid), int(emote_id), key, iv, region)))
        if tasks:
            await asyncio.gather(*tasks)
        count += 1
        await asyncio.sleep(0.1)

async def custom_emote_spam(uid, emote_id, times, key, iv, region):
    global custom_spam_running, whisper_writer, online_writer
    count = 0
    while custom_spam_running and count < times:
        try:
            H = await Emote_k(int(uid), int(emote_id), key, iv, region)
            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', H)
            count += 1
            await asyncio.sleep(0.1)
        except: break

async def evo_custom_spam_routine(uids, emote_num, times, key, iv, region):
    global evo_custom_spam_running, whisper_writer, online_writer
    emote_id = get_evo_emote_id(str(emote_num)) # existing import used
    if not emote_id: return
    count = 0
    while evo_custom_spam_running and count < times:
        tasks = []
        for uid in uids:
            if uid.isdigit():
                tasks.append(SEndPacKeT(whisper_writer, online_writer, 'OnLine', await Emote_k(int(uid), emote_id, key, iv, region)))
        if tasks:
            await asyncio.gather(*tasks)
        count += 1
        await asyncio.sleep(0.1)
async def lag_team_loop(team_code, key, iv, region):
    global lag_running, whisper_writer, online_writer
    while lag_running:
        try:
            join_packet = await GenJoinSquadsPacket(team_code, key, iv)
            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', join_packet)
            await asyncio.sleep(0.01)
            leave_packet = await ExiT(None, key, iv)
            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', leave_packet)
            await asyncio.sleep(0.01)
        except:
            await asyncio.sleep(0.1)

async def spam_request_loop(target_uid, key, iv, region):
    global spam_request_running, whisper_writer, online_writer, ACTUAL_BOT_UID
    count = 0
    max_requests = 100 
    badges = [64, 32768, 2048, 1048576, 262144]
    bot_uid = ACTUAL_BOT_UID if ACTUAL_BOT_UID else 12345678
    
    while spam_request_running and count < max_requests:
        try:
            current_badge = badges[count % len(badges)]
            PAc = await OpEnSq(key, iv, region)
            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', PAc)
            await asyncio.sleep(0.1) 
            
            V = await Send_Cosmetic_Invite(target_uid, current_badge, bot_uid, key, iv, region)
            if V: await SEndPacKeT(whisper_writer, online_writer, 'OnLine', V)
            await asyncio.sleep(0.1)
            
            E = await ExiT(None, key, iv)
            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', E)
            
            count += 1
            await asyncio.sleep(0.3)
        except Exception as e:
            await asyncio.sleep(0.5)
            
async def auto_evo_cycle_routine(uid, key, iv, region):
    global evo_cycle_running, whisper_writer, online_writer
    evo_list = [909000063, 909000068, 909000075, 909000081, 909000085, 909000098, 909000090, 909033002, 909035007, 909033001]
    index = 0
    while evo_cycle_running:
        try:
            emote_id = evo_list[index % len(evo_list)]
            H = await Emote_k(int(uid), emote_id, key, iv, region)
            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', H)
            await asyncio.sleep(3) # ৩ সেকেন্ড পরপর বদলাবে
            index += 1
        except Exception: break
                
async def TcPOnLine(ip, port, key, iv, AutHToKen, region, reconnect_delay=0.5):
    global online_writer , whisper_writer , spammer_uid , spam_chat_id , spam_uid , XX , uid , Spy, data2, Chat_Leave, fast_spam_running, fast_spam_task, custom_spam_running, custom_spam_task, evo_fast_spam_running, evo_fast_spam_task, evo_custom_spam_running, evo_custom_spam_task, evo_cycle_running, evo_cycle_task, silent_join_mode, current_squad_owner, ACTUAL_BOT_UID
    while True:
        try:
            reader , writer = await asyncio.open_connection(ip, int(port))
            online_writer = writer
            bytes_payload = bytes.fromhex(AutHToKen)
            online_writer.write(bytes_payload)
            await online_writer.drain()
            while True:
                data2 = await reader.read(9999)
                if not data2: break
                
                d_hex = data2.hex()
                
                # [AUTO ACCEPT SQUAD INVITE LOGIC]
                if d_hex.startswith('0500'):
                    try:
                        packet_str = await DeCode_PackEt(d_hex[10:])
                        if packet_str:
                            packet_json = json.loads(packet_str)
                            if '5' in packet_json and 'data' in packet_json['5'] and '8' in packet_json['5']['data']:
                                squad_owner = packet_json['5']['data']['1']['data']
                                code = packet_json['5']['data']['8']['data']
                                
                                Join = await ArohiAccepted(squad_owner, code, key, iv, region) 
                                if Join:
                                    await SEndPacKeT(whisper_writer, online_writer, 'OnLine', Join)
                    except Exception as e:
                        pass
                                
                if d_hex.startswith('0500') and len(d_hex) > 1000:
                    try:
                        packet = await DeCode_PackEt(d_hex[10:])
                        packet = json.loads(packet)
                        OwNer_UiD , CHaT_CoDe , SQuAD_CoDe = await GeTSQDaTa(packet)

                        # গ্লোবাল ভ্যারিয়েবলে স্কোয়াডের মালিকের আইডি সেট করা হচ্ছে (যাতে execute_troll_sequence ব্যবহার করতে পারে)
                        current_squad_owner = OwNer_UiD

                        JoinCHaT = await AutH_Chat(3 , OwNer_UiD , CHaT_CoDe, key,iv)
                        await SEndPacKeT(whisper_writer , online_writer , 'ChaT' , JoinCHaT)

                        # যদি সাইলেন্ট মোড (Troll) অফ থাকে, তবেই নরমাল ওয়েলকাম দিবে
                        if not silent_join_mode:
                            message = f'[B][C]{get_random_color()}\n- WeLComE To Riduan Emote Bot ! '
                            P = await SEndMsG(0 , message , OwNer_UiD , OwNer_UiD , key , iv)
                            await SEndPacKeT(whisper_writer , online_writer , 'ChaT' , P)
         
                            try:
                                await auto_welcome_emote(OwNer_UiD, key, iv, region)
                            except Exception as emote_error:
                                pass
                        else:
                            print("🤖 [Silent Mode] Skipped auto-welcome and auto-emote.")
                            
                    except:
                        # ব্যাকআপ এক্সেপশন ব্লক (একদম আগের মতোই, শুধু ট্রলের লজিক রিমুভ করা হয়েছে)
                        if d_hex.startswith('0500') and len(d_hex) > 1000:
                            try:
                                packet = await DeCode_PackEt(d_hex[10:])
                                packet = json.loads(packet)
                                OwNer_UiD , CHaT_CoDe , SQuAD_CoDe = await GeTSQDaTa(packet)
                                
                                current_squad_owner = OwNer_UiD

                                JoinCHaT = await AutH_Chat(3 , OwNer_UiD , CHaT_CoDe, key,iv)
                                await SEndPacKeT(whisper_writer , online_writer , 'ChaT' , JoinCHaT)

                                if not silent_join_mode:
                                    message = f"[B][C]{get_random_color()}\n- WeLComE To Riduan Emote Bot ! \n\n{get_random_color()}- Commands : @a {xMsGFixinG('player_uid')} {xMsGFixinG('909042007')}\n\n[00FF00]Dev : @{xMsGFixinG('Riduan_Apis')}"
                                    P = await SEndMsG(0 , message , OwNer_UiD , OwNer_UiD , key , iv)
                                    await SEndPacKeT(whisper_writer , online_writer , 'ChaT' , P)
                            except:
                                pass

            if online_writer:
                online_writer.close() 
                await online_writer.wait_closed() 
                online_writer = None

        except Exception as e: 
            print(f"- ErroR With {ip}:{port} - {e}") 
            online_writer = None
        
        await asyncio.sleep(reconnect_delay)

                            
async def TcPChaT(ip, port, AutHToKen, key, iv, LoGinDaTaUncRypTinG, ready_event, region , reconnect_delay=0.5):
    print(region, 'TCP CHAT')

    global whisper_writer , spammer_uid , spam_chat_id , spam_uid , online_writer , chat_id , XX , uid , Spy, data2, Chat_Leave, fast_spam_running, fast_spam_task, custom_spam_running, custom_spam_task, evo_fast_spam_running, evo_fast_spam_task, evo_custom_spam_running, evo_custom_spam_task, evo_cycle_running, evo_cycle_task, lag_running, lag_task, spam_request_running, spam_request_task

    while True:
        try:
            reader , writer = await asyncio.open_connection(ip, int(port))
            whisper_writer = writer
            bytes_payload = bytes.fromhex(AutHToKen)
            whisper_writer.write(bytes_payload)
            await whisper_writer.drain()
            ready_event.set()
            if LoGinDaTaUncRypTinG.Clan_ID:
                clan_id = LoGinDaTaUncRypTinG.Clan_ID
                clan_compiled_data = LoGinDaTaUncRypTinG.Clan_Compiled_Data
                print('\n - TarGeT BoT in CLan ! ')
                print(f' - Clan Uid > {clan_id}')
                print(f' - BoT ConnEcTed WiTh CLan ChaT SuccEssFuLy ! ')
                pK = await AuthClan(clan_id , clan_compiled_data , key , iv)
                if whisper_writer: whisper_writer.write(pK) ; await whisper_writer.drain()
            while True:
                data = await reader.read(9999)
                if not data: break
                
                if data.hex().startswith("120000"):

                    msg = await DeCode_PackEt(data.hex()[10:])
                    chatdata = json.loads(msg)
                    try:
                        response = await DecodeWhisperMessage(data.hex()[10:])
                        uid = response.Data.uid
                        chat_id = response.Data.Chat_ID
                        XX = response.Data.chat_type
                        inPuTMsG = response.Data.msg.lower()
                        print(f"Received message: {inPuTMsG} from UID: {uid} in chat type: {XX}")
                    except:
                        response = None

                    if response:
                        # [FIX] Prevent Infinite Loop: Ignore empty messages, System (UID 0), and Bot's own messages
                        if not inPuTMsG.strip() or uid == 0 or uid == ACTUAL_BOT_UID:
                            continue

            
                        if inPuTMsG.strip().startswith('/inv '):
                            parts = inPuTMsG.strip().split()
                            if len(parts) < 2:
                                error_msg = f"[B][C][FF0000]❌ ERROR! Usage: /inv (uid)\nExample: /inv 123456789\n"
                                await safe_send_message(response.Data.chat_type, error_msg, uid, chat_id, key, iv)
                            else:
                                target_uid = parts[1]
                                initial_message = f"[B][C]{get_random_color()}\nCreating 5-Player Group and sending request to {target_uid}...\n"
                                await safe_send_message(response.Data.chat_type, initial_message, uid, chat_id, key, iv)
                                try:
                                    PAc = await OpEnSq(key, iv, region)
                                    await SEndPacKeT(whisper_writer, online_writer, 'OnLine', PAc)
                                    await asyncio.sleep(0.3)
                                    C = await cHSq(5, int(target_uid), key, iv, region)
                                    await SEndPacKeT(whisper_writer, online_writer, 'OnLine', C)
                                    await asyncio.sleep(0.3)
                                    V = await SEnd_InV(5, int(target_uid), key, iv, region)
                                    await SEndPacKeT(whisper_writer, online_writer, 'OnLine', V)
                                    await asyncio.sleep(0.3)
                                    E = await ExiT(None, key, iv)
                                    await asyncio.sleep(2)
                                    await SEndPacKeT(whisper_writer, online_writer, 'OnLine', E)
                                    success_message = f"[B][C][00FF00]✅ SUCCESS! 5-Player Group invitation sent successfully to {target_uid}!\n"
                                    await safe_send_message(response.Data.chat_type, success_message, uid, chat_id, key, iv)
                                except Exception as e:
                                    error_msg = f"[B][C][FF0000]❌ ERROR sending invite: {str(e)}\n"
                                    await safe_send_message(response.Data.chat_type, error_msg, uid, chat_id, key, iv)

                        if inPuTMsG.startswith(("/3")):
                            initial_message = f"[B][C]{get_random_color()}\n\nCreating 3-Player Group...\n\n"
                            await safe_send_message(response.Data.chat_type, initial_message, uid, chat_id, key, iv)
                            PAc = await OpEnSq(key, iv, region)
                            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', PAc)
                            C = await cHSq(3, uid, key, iv, region)
                            await asyncio.sleep(0.3)
                            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', C)
                            V = await SEnd_InV(3, uid, key, iv, region)
                            await asyncio.sleep(0.3)
                            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', V)
                            E = await ExiT(None, key, iv)
                            await asyncio.sleep(3.5)
                            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', E)
                            success_message = f"[B][C][00FF00]✅ SUCCESS! 3-Player Group invitation sent successfully to {uid}!\n"
                            await safe_send_message(response.Data.chat_type, success_message, uid, chat_id, key, iv)

                        if inPuTMsG.startswith(("/5")):
                            initial_message = f"[B][C]{get_random_color()}\n\nSending Group Invitation...\n\n"
                            await safe_send_message(response.Data.chat_type, initial_message, uid, chat_id, key, iv)
                            PAc = await OpEnSq(key, iv, region)
                            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', PAc)
                            C = await cHSq(5, uid, key, iv, region)
                            await asyncio.sleep(0.3)
                            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', C)
                            V = await SEnd_InV(5, uid, key, iv, region)
                            await asyncio.sleep(0.3)
                            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', V)
                            E = await ExiT(None, key, iv)
                            await asyncio.sleep(3.5)
                            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', E)
                            success_message = f"[B][C][00FF00]✅ SUCCESS! Group invitation sent successfully to {uid}!\n"
                            await safe_send_message(response.Data.chat_type, success_message, uid, chat_id, key, iv)

                        if inPuTMsG.startswith(("/6")):
                            initial_message = f"[B][C]{get_random_color()}\n\nCreating 6-Player Group...\n\n"
                            await safe_send_message(response.Data.chat_type, initial_message, uid, chat_id, key, iv)
                            PAc = await OpEnSq(key, iv, region)
                            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', PAc)
                            C = await cHSq(6, uid, key, iv, region)
                            await asyncio.sleep(0.3)
                            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', C)
                            V = await SEnd_InV(6, uid, key, iv, region)
                            await asyncio.sleep(0.3)
                            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', V)
                            E = await ExiT(None, key, iv)
                            await asyncio.sleep(3.5)
                            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', E)
                            success_message = f"[B][C][00FF00]✅ SUCCESS! 6-Player Group invitation sent successfully to {uid}!\n"
                            await safe_send_message(response.Data.chat_type, success_message, uid, chat_id, key, iv)

                        if inPuTMsG.startswith('/join'):
                            parts = inPuTMsG.strip().split()
                            if len(parts) < 2:
                                error_msg = f"[B][C][FF0000]❌ ERROR! Usage: ! (team_code)\nExample: ! ABC123\n"
                                await safe_send_message(response.Data.chat_type, error_msg, uid, chat_id, key, iv)
                            else:
                                CodE = parts[1]
                                sender_uid = response.Data.uid
                                initial_message = f"[B][C]{get_random_color()}\nJoining squad with code: {CodE}...\n"
                                await safe_send_message(response.Data.chat_type, initial_message, uid, chat_id, key, iv)
                                try:
                                    EM = await GenJoinSquadsPacket(CodE, key, iv)
                                    await SEndPacKeT(whisper_writer, online_writer, 'OnLine', EM)
                                    await asyncio.sleep(2)
                                    try:
                                        await auto_rings_emote_dual(sender_uid, key, iv, region)
                                    except Exception as emote_error:
                                        print(f"Dual emote failed but join succeeded: {emote_error}")
                                    success_message = f"[B][C][00FF00]✅ SUCCESS! Joined squad: {CodE}!\n💍 Dual Rings emote activated!\n🤖 Bot + You = 💕\n"
                                    await safe_send_message(response.Data.chat_type, success_message, uid, chat_id, key, iv)
                                except Exception as e:
                                    print(f"Join failed: {e}")
                                    error_msg = f"[B][C][FF0000]❌ ERROR! Failed to join squad: {str(e)}\n"
                                    await safe_send_message(response.Data.chat_type, error_msg, uid, chat_id, key, iv)
                
                        if inPuTMsG.startswith('/solo'):
                            initial_message = f"[B][C]{get_random_color()}\nLeaving current squad...\n"
                            await safe_send_message(response.Data.chat_type, initial_message, uid, chat_id, key, iv)
                            leave = await ExiT(uid,key,iv)
                            await SEndPacKeT(whisper_writer , online_writer , 'OnLine' , leave)
                            success_message = f"[B][C][00FF00]✅ SUCCESS! Left the squad successfully!\n"
                            await safe_send_message(response.Data.chat_type, success_message, uid, chat_id, key, iv)

                        if inPuTMsG.strip().startswith('/pinv '):
                            parts = inPuTMsG.strip().split()
                            if len(parts) >= 3:
                                code = parts[1]
                                target_uid = parts[2]
                                initial_msg = f"[B][C][FFA500]🚀 Joining {code} & Sending VIP Invite...\n"
                                await safe_send_message(response.Data.chat_type, initial_msg, uid, chat_id, key, iv)
                                try:
                                    join_packet = await GenJoinSquadsPacket(code, key, iv)
                                    await SEndPacKeT(whisper_writer, online_writer, 'OnLine', join_packet)
                                    await asyncio.sleep(0.5)
                                    
                                    invite_packet = await RedZed_Prime_Invite(code, target_uid, ACTUAL_BOT_UID, key, iv, region)
                                    if invite_packet:
                                        await SEndPacKeT(whisper_writer, online_writer, 'OnLine', invite_packet)
                                        success_msg = f"[B][C][00FF00]✅ Prime Invite Sent to {target_uid}!\n"
                                        await safe_send_message(response.Data.chat_type, success_msg, uid, chat_id, key, iv)
                                    
                                    await asyncio.sleep(1)
                                    await SEndPacKeT(whisper_writer, online_writer, 'OnLine', await ExiT(None, key, iv))
                                except Exception as e:
                                    print(f"PINV Error: {e}")
                            else:
                                error_msg = "[B][C][FF0000]⚠️ Usage: /pinv [TeamCode] [UID]\n"
                                await safe_send_message(response.Data.chat_type, error_msg, uid, chat_id, key, iv)

                        if inPuTMsG.strip().startswith('/spm '):
                            parts = inPuTMsG.strip().split()
                            if len(parts) >= 2:
                                target = parts[1]
                                if spam_request_task and not spam_request_task.done():
                                    spam_request_running = False
                                    spam_request_task.cancel()
                                spam_request_running = True
                                spam_request_task = asyncio.create_task(spam_request_loop(target, key, iv, region))
                                msg = f"[B][C][00FF00]🚀 Spam Invite Started on {target}!\n"
                                await safe_send_message(response.Data.chat_type, msg, uid, chat_id, key, iv)
                            else:
                                error_msg = "[B][C][FF0000]⚠️ Usage: /spm [UID]\n"
                                await safe_send_message(response.Data.chat_type, error_msg, uid, chat_id, key, iv)

                        if inPuTMsG.strip() == '/sspm':
                            spam_request_running = False
                            if spam_request_task: spam_request_task.cancel()
                            msg = "[B][C][FFFF00]🛑 Spam Request Stopped\n"
                            await safe_send_message(response.Data.chat_type, msg, uid, chat_id, key, iv)

                        if inPuTMsG.strip().startswith('/lag '):
                            parts = inPuTMsG.strip().split()
                            if len(parts) >= 2:
                                code = parts[1]
                                if lag_task and not lag_task.done():
                                    lag_running = False
                                    lag_task.cancel()
                                lag_running = True
                                lag_task = asyncio.create_task(lag_team_loop(code, key, iv, region))
                                msg = f"[B][C][FF0000]⚠️ LAG Activated on Team: {code}\n"
                                await safe_send_message(response.Data.chat_type, msg, uid, chat_id, key, iv)
                            else:
                                error_msg = "[B][C][FF0000]⚠️ Usage: /lag [TeamCode]\n"
                                await safe_send_message(response.Data.chat_type, error_msg, uid, chat_id, key, iv)

                        if inPuTMsG.strip() == '/stop lag':
                            lag_running = False
                            if lag_task: lag_task.cancel()
                            msg = "[B][C][FFFF00]🛑 Team Lag Stopped\n"
                            await safe_send_message(response.Data.chat_type, msg, uid, chat_id, key, iv)
                                                        
                        # ==========================================
                        # 🎭 ALL EMOTE COMMANDS (MODIFIED)
                        # ==========================================

                        if inPuTMsG.strip().startswith('/tem '):
                            parts = inPuTMsG.strip().split()
                            if len(parts) >= 3:
                                uid_t = parts[1]
                                enum = parts[2]
                                top_emotes = {1: 909050002, 2: 909042007, 3: 909050028, 4: 909049012, 5: 909000045, 6: 909000034, 7: 909000012, 8: 909000006}
                                emote_id = top_emotes.get(int(enum)) if enum.isdigit() else None
                                if emote_id:
                                    await SEndPacKeT(whisper_writer, online_writer, 'OnLine', await Emote_k(int(uid_t), emote_id, key, iv, region))
                                    await safe_send_message(response.Data.chat_type, f"[B][C][00FF00]✅ Top Emote {enum} Sent!", uid, chat_id, key, iv)
                                else:
                                    await safe_send_message(response.Data.chat_type, "[B][C][FF0000]❌ Invalid Top ID (1-8)", uid, chat_id, key, iv)
                            else:
                                await safe_send_message(response.Data.chat_type, "[B][C][FF0000]⚠️ Usage: /tem [UID] [1-8]", uid, chat_id, key, iv)

                        # [MODIFIED] একাধিক ইউজারকে এক সাথে ইমোট
                        if inPuTMsG.strip().startswith('/em '):
                            parts = inPuTMsG.strip().split()
                            if len(parts) >= 3:
                                emote_id = parts[-1]
                                target_uids = parts[1:-1]
                                if emote_id.isdigit():
                                    tasks = []
                                    valid_count = 0
                                    for t_uid in target_uids:
                                        if t_uid.isdigit():
                                            tasks.append(SEndPacKeT(whisper_writer, online_writer, 'OnLine', await Emote_k(int(t_uid), int(emote_id), key, iv, region)))
                                            valid_count += 1
                                    if tasks:
                                        await asyncio.gather(*tasks)
                                        await safe_send_message(response.Data.chat_type, f"[B][C][00FF00]✅ Emote Sent to {valid_count} Players instantly!", uid, chat_id, key, iv)
                                else:
                                     await safe_send_message(response.Data.chat_type, "[B][C][FF0000]⚠️ Emote ID must be numbers!", uid, chat_id, key, iv)
                            else:
                                await safe_send_message(response.Data.chat_type, "[B][C][FF0000]⚠️ Usage: /em [UID1] [UID2] ... [EmoteID]", uid, chat_id, key, iv)

                        if inPuTMsG.strip().startswith('/fem '):
                            parts = inPuTMsG.strip().split()
                            if len(parts) >= 3:
                                uid_t = parts[1]
                                eid = parts[2]
                                if eid.isdigit():
                                    if fast_spam_task and not fast_spam_task.done():
                                        fast_spam_running = False
                                        fast_spam_task.cancel()
                                    fast_spam_running = True
                                    fast_spam_task = asyncio.create_task(fast_emote_spam([uid_t], int(eid), key, iv, region))
                                    await safe_send_message(response.Data.chat_type, f"[B][C][00FF00]✅ Fast Emote Spam Started!", uid, chat_id, key, iv)
                            else:
                                await safe_send_message(response.Data.chat_type, "[B][C][FF0000]⚠️ Usage: /fem [UID] [EmoteID]", uid, chat_id, key, iv)

                        if inPuTMsG.strip().startswith('/cem '):
                            parts = inPuTMsG.strip().split()
                            if len(parts) >= 4:
                                uid_t = parts[1]
                                eid = parts[2]
                                times = parts[3]
                                if eid.isdigit() and times.isdigit():
                                    if custom_spam_task and not custom_spam_task.done():
                                        custom_spam_running = False
                                        custom_spam_task.cancel()
                                    custom_spam_running = True
                                    custom_spam_task = asyncio.create_task(custom_emote_spam(uid_t, int(eid), int(times), key, iv, region))
                                    await safe_send_message(response.Data.chat_type, f"[B][C][00FF00]✅ Custom Emote ({times}x) Started!", uid, chat_id, key, iv)
                            else:
                                await safe_send_message(response.Data.chat_type, "[B][C][FF0000]⚠️ Usage: /cem [UID] [EmoteID] [Count]", uid, chat_id, key, iv)

                        # [MODIFIED] গ্রুপে ঢুকে ০.৫ সেকেন্ডে ইমোট দিয়ে লিভ
                        if inPuTMsG.strip().startswith('/re '):
                            parts = inPuTMsG.strip().split()
                            if len(parts) >= 4:
                                team_code = parts[1]
                                emote_id = parts[-1]
                                target_uids = parts[2:-1]
                                
                                if emote_id.isdigit():
                                    await safe_send_message(response.Data.chat_type, f"[B][C][FFD700]⚡ Fast Hit & Run Mode Active!\nTeam: {team_code}", uid, chat_id, key, iv)
                                    try:
                                        join_packet = await GenJoinSquadsPacket(team_code, key, iv)
                                        await SEndPacKeT(whisper_writer, online_writer, 'OnLine', join_packet)
                                        
                                        # লবিতে সিংক হওয়ার জন্য ঠিক ০.৫ সেকেন্ড অপেক্ষা
                                        await asyncio.sleep(0.1) 
                                        
                                        # একাধিক আইডি থাকলে একসাথে ইমোট পাঠাবে
                                        tasks = []
                                        for t_uid in target_uids:
                                            if t_uid.isdigit():
                                                H = await Emote_k(int(t_uid), int(emote_id), key, iv, region)
                                                tasks.append(SEndPacKeT(whisper_writer, online_writer, 'OnLine', H))
                                        if tasks:
                                            await asyncio.gather(*tasks)
                                        
                                        # প্যাকেট যাওয়ার জন্য 0.1s ডিলে দিয়ে লিভ
                                        await asyncio.sleep(0.1)
                                        leave_packet = await ExiT(None, key, iv)
                                        await SEndPacKeT(whisper_writer, online_writer, 'OnLine', leave_packet)
                                        
                                        await safe_send_message(response.Data.chat_type, f"[B][C][00FF00]✅ Done: Hit & Run Complete!", uid, chat_id, key, iv)
                                    except Exception as e:
                                        print(f"RE Error: {e}")
                                else:
                                    await safe_send_message(response.Data.chat_type, "[B][C][FF0000]⚠️ Emote ID must be a number!", uid, chat_id, key, iv)
                            else:
                                await safe_send_message(response.Data.chat_type, "[B][C][FF0000]⚠️ Usage: /re [TeamCode] [UID1] [UID2]... [EmoteID]", uid, chat_id, key, iv)

                        if inPuTMsG.strip() == '/stop ef':
                            fast_spam_running = False
                            custom_spam_running = False
                            if fast_spam_task: fast_spam_task.cancel()
                            if custom_spam_task: custom_spam_task.cancel()
                            await safe_send_message(response.Data.chat_type, "[B][C][FF0000]🛑 Normal Emote Spam Stopped", uid, chat_id, key, iv)

                        # ==========================================
                        # 🌟 EVO EMOTE COMMANDS (MODIFIED)
                        # ==========================================

                        if inPuTMsG.strip().startswith('/fe '):
                            parts = inPuTMsG.strip().split()
                            if len(parts) >= 3:
                                uid_t = parts[1]
                                enum = parts[2]
                                emote_id = get_evo_emote_id(enum)
                                if emote_id:
                                    if evo_fast_spam_task and not evo_fast_spam_task.done():
                                        evo_fast_spam_running = False
                                        evo_fast_spam_task.cancel()
                                    evo_fast_spam_running = True
                                    evo_fast_spam_task = asyncio.create_task(fast_emote_spam([uid_t], emote_id, key, iv, region))
                                    await safe_send_message(response.Data.chat_type, f"[B][C][9400D3]✅ Fast Evo Spam Started!", uid, chat_id, key, iv)
                                else:
                                    await safe_send_message(response.Data.chat_type, "[B][C][FF0000]❌ Invalid Evo Name/ID (1-21)", uid, chat_id, key, iv)
                            else:
                                await safe_send_message(response.Data.chat_type, "[B][C][FF0000]⚠️ Usage: /fe [UID] [1-21]", uid, chat_id, key, iv)

                        if inPuTMsG.strip().startswith('/ce '):
                            parts = inPuTMsG.strip().split()
                            if len(parts) >= 4:
                                uid_t = parts[1]
                                enum = parts[2]
                                times = parts[3]
                                if times.isdigit():
                                    if evo_custom_spam_task and not evo_custom_spam_task.done():
                                        evo_custom_spam_running = False
                                        evo_custom_spam_task.cancel()
                                    evo_custom_spam_running = True
                                    evo_custom_spam_task = asyncio.create_task(evo_custom_spam_routine([uid_t], enum, int(times), key, iv, region))
                                    await safe_send_message(response.Data.chat_type, f"[B][C][9400D3]✅ Custom Evo ({times}x) Started!", uid, chat_id, key, iv)
                                else:
                                    await safe_send_message(response.Data.chat_type, "[B][C][FF0000]⚠️ Count must be a number", uid, chat_id, key, iv)
                            else:
                                await safe_send_message(response.Data.chat_type, "[B][C][FF0000]⚠️ Usage: /ce [UID] [1-21] [Count]", uid, chat_id, key, iv)

                        if inPuTMsG.strip().startswith('/aec '):
                            parts = inPuTMsG.strip().split()
                            if len(parts) >= 2:
                                uid_t = parts[1]
                                if evo_cycle_task and not evo_cycle_task.done():
                                    evo_cycle_running = False
                                    evo_cycle_task.cancel()
                                evo_cycle_running = True
                                evo_cycle_task = asyncio.create_task(auto_evo_cycle_routine(uid_t, key, iv, region))
                                await safe_send_message(response.Data.chat_type, f"[B][C][9400D3]✅ Auto Evo Cycle Started!", uid, chat_id, key, iv)
                            else:
                                await safe_send_message(response.Data.chat_type, "[B][C][FF0000]⚠️ Usage: /aec [UID]", uid, chat_id, key, iv)

                        if inPuTMsG.strip() == '/stop ec':
                            evo_fast_spam_running = False
                            evo_custom_spam_running = False
                            evo_cycle_running = False
                            if evo_fast_spam_task: evo_fast_spam_task.cancel()
                            if evo_custom_spam_task: evo_custom_spam_task.cancel()
                            if evo_cycle_task: evo_cycle_task.cancel()
                            await safe_send_message(response.Data.chat_type, "[B][C][FF0000]🛑 Evo Spam/Cycle Stopped", uid, chat_id, key, iv)

                            
                                                       
                        if inPuTMsG.strip().startswith('/r1'):
                            await handle_badge_command('r1', inPuTMsG, uid, chat_id, key, iv, region, response.Data.chat_type)
    
                        if inPuTMsG.strip().startswith('/r2'):
                            await handle_badge_command('r2', inPuTMsG, uid, chat_id, key, iv, region, response.Data.chat_type)

                        if inPuTMsG.strip().startswith('/r3'):
                            await handle_badge_command('r3', inPuTMsG, uid, chat_id, key, iv, region, response.Data.chat_type)

                        if inPuTMsG.strip().startswith('/r4'):
                            await handle_badge_command('r4', inPuTMsG, uid, chat_id, key, iv, region, response.Data.chat_type)

                        if inPuTMsG.strip().startswith('/r5'):
                            await handle_badge_command('r5', inPuTMsG, uid, chat_id, key, iv, region, response.Data.chat_type)

                        if inPuTMsG.strip().startswith('/r6'):
                            await handle_badge_command('r6', inPuTMsG, uid, chat_id, key, iv, region, response.Data.chat_type)
                            
                        # ==========================================
                        # Title Command Logic (Bug Fixed)
                        # ==========================================
                        if inPuTMsG.strip().startswith('/title') or inPuTMsG.strip() == 'title':
                            parts = inPuTMsG.strip().split()
                            arg = parts[1].lower() if len(parts) > 1 else ""

                            title_map = {
                                "1y": 904090014,
                                "2y": 904090015,
                                "4y": 904090024,
                                "5y": 904090025,
                                "6y": 904090026,
                                "7y": 904090027,
                                "8y": 904990070,
                                "9y": 904990071,
                                "10y": 904990072
                            }
                            title_list = list(title_map.values())
                            display_name = "BLACK666FF" # আপনার ইচ্ছামতো নাম দিতে পারেন

                            # ১. নির্দিষ্ট টাইটেল (যেমন: /title 1y)
                            if arg in title_map:
                                target_tid = title_map[arg]
                                initial_msg = f"[B][C][00FF00]⏳ Sending {arg.upper()} Title..."
                                await safe_send_message(response.Data.chat_type, initial_msg, uid, chat_id, key, iv)
                                
                                try:
                                    # UID এর জায়গায় ACTUAL_BOT_UID ব্যবহার করা হয়েছে যাতে সার্ভার রিজেক্ট না করে
                                    pkt = await Make_Title_Packet(ACTUAL_BOT_UID, chat_id, target_tid, display_name, key, iv)
                                    if pkt:
                                        await SEndPacKeT(whisper_writer, online_writer, 'ChaT', pkt)
                                        success_msg = f"[B][C][00FF00]✅ Success: {arg.upper()} Title Sent!"
                                        await safe_send_message(response.Data.chat_type, success_msg, uid, chat_id, key, iv)
                                except Exception as e:
                                    print(f"Title Send Error: {e}")
                                    error_msg = f"[B][C][FF0000]❌ Error sending {arg.upper()} Title!"
                                    await safe_send_message(response.Data.chat_type, error_msg, uid, chat_id, key, iv)

                            # ২. ভুল কোড দিলে
                            elif arg and arg not in title_map:
                                error_msg = "[B][C][FF0000]❌ Invalid Title Code!\n[FFFFFF]Available: 1y, 2y, 4y, 5y, 6y, 7y, 8y, 9y, 10y"
                                await safe_send_message(response.Data.chat_type, error_msg, uid, chat_id, key, iv)

                            # ৩. সব টাইটেল একসাথে (শুধু /title দিলে)
                            else:
                                initial_msg = f"[B][C][00FF00]⏳ Sending All Titles...\n[FFFFFF]Please wait..."
                                await safe_send_message(response.Data.chat_type, initial_msg, uid, chat_id, key, iv)
                                success_count = 0
                                
                                for tid in title_list:
                                    try:
                                        # UID এর জায়গায় ACTUAL_BOT_UID ব্যবহার করা হয়েছে
                                        pkt = await Make_Title_Packet(ACTUAL_BOT_UID, chat_id, tid, display_name, key, iv)
                                        if pkt:
                                            await SEndPacKeT(whisper_writer, online_writer, 'ChaT', pkt)
                                            success_count += 1
                                            await asyncio.sleep(1.2) # সার্ভার ব্যান এড়াতে ডিলে
                                    except Exception as e:
                                        print(f"Loop Title Send Error: {e}")
                                        
                                if success_count > 0:
                                    success_msg = f"[B][C][00FF00]✅ All {success_count} Titles Sent Successfully!"
                                    await safe_send_message(response.Data.chat_type, success_msg, uid, chat_id, key, iv)
                                else:
                                    error_msg = "[B][C][FF0000]❌ Failed to send any titles."
                                    await safe_send_message(response.Data.chat_type, error_msg, uid, chat_id, key, iv)

                                    
                        # ==========================================
                        # Bundle Command (Animation & Equip)
                        # ==========================================
                        if inPuTMsG.strip().startswith('/bundle') or inPuTMsG.strip() == 'bundle':
                            parts = inPuTMsG.strip().split()
                            
                            # যদি শুধু /bundle লেখে
                            if len(parts) < 2:
                                bundle_list = get_bundle_menu("Developer : Riduan")
                                await safe_send_message(response.Data.chat_type, bundle_list, uid, chat_id, key, iv)
                            
                            # যদি বান্ডিলের নাম সহ লেখে
                            else:
                                bundle_name = parts[1].lower()
                                bundle_id = BUNDLE_MAP.get(bundle_name)
        
                                if bundle_id:
                                    initial_msg = f"[B][C][FFFF00]🎬 Playing Animation...\n[FFFFFF]Changing to {bundle_name.upper()}"
                                    await safe_send_message(response.Data.chat_type, initial_msg, uid, chat_id, key, iv)
            
                                    try:
                                        # ১. Animation Packet Play
                                        anim_pkt = await send_bundle_animation(bundle_id, key, iv, region)
                                        if anim_pkt and online_writer:
                                            online_writer.write(anim_pkt)
                                            await online_writer.drain()
                                        
                                        # এনিমেশন দেখানোর জন্য ২ সেকেন্ড অপেক্ষা
                                        await asyncio.sleep(2.0)
    
                                        # ২. Equip Packet Play
                                        equip_pkt = await send_bundle_equip(bundle_id, key, iv, region)
                                        if equip_pkt and online_writer:
                                            online_writer.write(equip_pkt)
                                            await online_writer.drain()
                                            
                                            success_msg = f"[B][C][00FF00]✅ EQUIPPED!\n🎁 {bundle_name.upper()} Applied."
                                            await safe_send_message(response.Data.chat_type, success_msg, uid, chat_id, key, iv)
                                        else:
                                            await safe_send_message(response.Data.chat_type, "[FF0000]❌ Failed to equip bundle.", uid, chat_id, key, iv)
                                            
                                    except Exception as e:
                                        print(f"Bundle Cmd Error: {e}")
                                        await safe_send_message(response.Data.chat_type, f"[FF0000]❌ System Error Occurred!", uid, chat_id, key, iv)
                                else:
                                    await safe_send_message(response.Data.chat_type, "[FF0000]❌ Invalid bundle name! Type /bundle to see list.", uid, chat_id, key, iv)

                        # ==========================================
                        # YouTube / Custom Account Invite Commands (All, Single)
                        # ==========================================
                        if inPuTMsG.strip().startswith('/yt ') or inPuTMsG.strip() == '/yt':

                            parts = inPuTMsG.strip().split()
                            
                            try:
                                # JSON ফাইল রিড করা হচ্ছে (menu_design রিমুভ করা হয়েছে)
                                with open("yt_accounts.json", "r") as f:
                                    yt_data = json.load(f)
                                accounts = yt_data.get("accounts", [])
                                delay_time = yt_data.get("delay_between_invites_seconds", 3)
                            except Exception as e:
                                error_msg = f"[B][C][FF0000]❌ System Error reading config: {str(e)}\n"
                                await safe_send_message(response.Data.chat_type, error_msg, uid, chat_id, key, iv)
                                continue

                            # কমান্ডটি শুধু /yt হলে এরর দিবে (List এরর থেকে সরানো হয়েছে)
                            if len(parts) < 2:
                                error_msg = "[B][C][FF0000]❌ ERROR! Usage:\n/yt {uid}\n/yt {name} {uid}\n"
                                await safe_send_message(response.Data.chat_type, error_msg, uid, chat_id, key, iv)

                            # কমান্ড ২ ওয়ার্ডের হলে (যেমন: /yt 123456789)
                            elif len(parts) == 2:
                                if parts[1].isdigit():
                                    # সব অ্যাকাউন্ট থেকে স্প্যাম (/yt 123456789)
                                    target_uid = parts[1]
                                    initial_msg = f"[B][C][1E90FF]🌀 Mass YT Invites Initiated!\n[FFFFFF]Target: {target_uid}\n[FFFFFF]Total Accounts: {len(accounts)}\n[FFFFFF]Delay Gap: {delay_time}s\n"
                                    await safe_send_message(response.Data.chat_type, initial_msg, uid, chat_id, key, iv)
                                    
                                    # ব্যাকগ্রাউন্ডে সব আইডি থেকে ইনভাইট পাঠানো শুরু
                                    asyncio.create_task(
                                        process_all_yt_invites(
                                            accounts=accounts,
                                            delay_time=delay_time,
                                            target_uid=target_uid,
                                            region=region,
                                            chat_type=response.Data.chat_type,
                                            reply_uid=uid,
                                            reply_chat_id=chat_id,
                                            main_key=key,
                                            main_iv=iv
                                        )
                                    )
                                else:
                                    error_msg = "[B][C][FF0000]❌ Invalid format!\nUse: /yt {uid}\n"
                                    await safe_send_message(response.Data.chat_type, error_msg, uid, chat_id, key, iv)

                            # কমান্ড ৩ ওয়ার্ডের হলে (যেমন: /yt rrr 123456789)
                            elif len(parts) >= 3:
                                acc_name = parts[1].lower()
                                target_uid = parts[2]

                                if not target_uid.isdigit():
                                    error_msg = "[B][C][FF0000]❌ Please enter a valid Target UID!\n"
                                    await safe_send_message(response.Data.chat_type, error_msg, uid, chat_id, key, iv)
                                else:
                                    # নির্দিষ্ট নাম অনুযায়ী অ্যাকাউন্ট খোঁজা
                                    selected_acc = next((acc for acc in accounts if acc["name"].lower() == acc_name), None)

                                    if not selected_acc:
                                        # List রিমুভ করায় এরর মেসেজ আপডেট করা হয়েছে
                                        error_msg = f"[B][C][FF0000]❌ Account '{acc_name}' not found!\nPlease check the configured names.\n"
                                        await safe_send_message(response.Data.chat_type, error_msg, uid, chat_id, key, iv)
                                    else:
                                        # সিঙ্গেল অ্যাকাউন্ট থেকে ইনভাইট
                                        initial_msg = f"[B][C][1E90FF]🌀 Connecting to '{selected_acc['name']}' to send 1 invite to {target_uid}...\n"
                                        await safe_send_message(response.Data.chat_type, initial_msg, uid, chat_id, key, iv)

                                        asyncio.create_task(
                                            process_yt_invite(
                                                account_info=selected_acc,
                                                target_uid=target_uid,
                                                region=region,
                                                chat_type=response.Data.chat_type,
                                                reply_uid=uid,
                                                reply_chat_id=chat_id,
                                                main_key=key,
                                                main_iv=iv
                                            )
                                        )


                                                                            
                        if inPuTMsG.strip().startswith('/start'):
                            initial_message = f"[B][C]{get_random_color()}\nStarting match...\n"
                            await safe_send_message(response.Data.chat_type, initial_message, uid, chat_id, key, iv)
                            EM = await FS(key , iv)
                            await SEndPacKeT(whisper_writer , online_writer , 'OnLine' , EM)
                            success_message = f"[B][C][00FF00]✅ SUCCESS! Match starting command sent!\n"
                            await safe_send_message(response.Data.chat_type, success_message, uid, chat_id, key, iv)

                        if inPuTMsG.strip().startswith('/troll'):
                            parts = inPuTMsG.strip().split()
                            if len(parts) < 2:
                                error_msg = f"[B][C][FF0000]❌ ERROR! Usage: /troll (team_code)\nExample: /troll ABC123\n"
                                await safe_send_message(response.Data.chat_type, error_msg, uid, chat_id, key, iv)
                            else:
                                team_code = parts[1]
                                
                                initial_message = f"[B][C][FF9900]🎭 TROLL SEQUENCE INITIATED!\n\n[FFFFFF]🎯 Target Team: [00FF00]{team_code}\n[FFFFFF]🤖 Action: [00FF00]Join -> Emote -> Message -> Leave\n"
                                await safe_send_message(response.Data.chat_type, initial_message, uid, chat_id, key, iv)
                                
                                # আলাদা টাস্ক হিসেবে স্বাধীন ফাংশনটিকে কল করা হলো (Main thread block করবে না)
                                asyncio.create_task(execute_troll_sequence(team_code, key, iv, region))

                        if inPuTMsG.strip().lower() == "/admin":
                            admin_info = "[FF0000]Admin info missing"
                            try:
                                if os.path.exists("admin_msg.txt"):
                                    with open("admin_msg.txt", "r", encoding='utf-8') as f:
                                        admin_info = f.read()
                            except Exception as e:
                                print(f"Error reading admin_msg.txt: {e}")
                            
                            await safe_send_message(response.Data.chat_type, admin_info, uid, chat_id, key, iv)
                                                            
                        # ==========================================
                        # Top Emote & Evo Emote ID Lists (/ylist, /tlist, /elist)
                        # ==========================================
                        if inPuTMsG.strip() in ['/ylist', '/ytlist']:
                            list_msg = get_yt_list_msg(DEV_SIGNATURE)
                            await safe_send_message(response.Data.chat_type, list_msg, uid, chat_id, key, iv)
                                                    
                        if inPuTMsG.strip() in ['/tlist', '/toplist']:
                            top_msg = get_top_emotes_msg(DEV_SIGNATURE)
                            await safe_send_message(response.Data.chat_type, top_msg, uid, chat_id, key, iv)

                        if inPuTMsG.strip() in ['/elist', '/evolist']:
                            evo_msg = get_evo_emotes_msg(DEV_SIGNATURE)
                            await safe_send_message(response.Data.chat_type, evo_msg, uid, chat_id, key, iv)


                        # ==========================================
                        # EVO Emote Commands (Name & Number Supported)
                        # ==========================================
                        if inPuTMsG.strip().startswith('/evo '):
                            print('Processing evo command in any chat type')
                            parts = inPuTMsG.strip().split()
                            if len(parts) < 2:
                                error_msg = f"[B][C][FF0000]❌ ERROR! Usage: /evo uid1 [uid2] name_or_number\nExample: /evo 123456789 ak47\n"
                                await safe_send_message(response.Data.chat_type, error_msg, uid, chat_id, key, iv)
                            else:
                                uids = []
                                query = None
                                
                                # আলাদা করা হচ্ছে UID এবং ইমোটের নাম/সিরিয়াল
                                for part in parts[1:]:
                                    if part.isdigit() and len(part) > 3: # UID সাধারণত বড় হয়
                                        uids.append(part)
                                    else:
                                        query = part
                                        break
                                
                                if not uids or not query:
                                    error_msg = f"[B][C][FF0000]❌ ERROR! Invalid format! Usage: /evo uid1 [uid2] name_or_number\n"
                                    await safe_send_message(response.Data.chat_type, error_msg, uid, chat_id, key, iv)
                                else:
                                    emote_id = get_evo_emote_id(query)
                                    if not emote_id:
                                        error_msg = f"[B][C][FF0000]❌ ERROR! Invalid Name or Number! Type /eid to see list.\n"
                                        await safe_send_message(response.Data.chat_type, error_msg, uid, chat_id, key, iv)
                                    else:
                                        initial_message = f"[B][C]{get_random_color()}\nSending evolution emote '{query.upper()}'...\n"
                                        await safe_send_message(response.Data.chat_type, initial_message, uid, chat_id, key, iv)
                                        
                                        success_count = 0
                                        for target_uid in uids:
                                            try:
                                                H = await Emote_k(int(target_uid), emote_id, key, iv, region)
                                                await SEndPacKeT(whisper_writer, online_writer, 'OnLine', H)
                                                success_count += 1
                                                await asyncio.sleep(0.1)
                                            except Exception as e:
                                                pass
                                        
                                        if success_count > 0:
                                            success_msg = f"[B][C][00FF00]✅ SUCCESS! Sent evolution emote '{query.upper()}' to {success_count} player(s)\n"
                                        else:
                                            success_msg = f"[B][C][FF0000]❌ ERROR! Failed to send emote.\n"
                                        await safe_send_message(response.Data.chat_type, success_msg, uid, chat_id, key, iv)



                        parts = inPuTMsG.strip().lower().split()
                        if parts and parts[0] in ("help", "/help", "menu", "/menu", "commands", "/commands"):
                            print(f"Help command detected from UID: {uid} in chat type: {response.Data.chat_type}")
                            
                            menu_1 = f"""[C][B][FF0000] ───  Team   Control  ───
[FFD700]Create Team (3,5,6 Players)
[E6E6E6]/3 /5 /6
[FFD700]Bot Join Team 
[E6E6E6]/join [tc] 
[FFD700]Bot Leave Team
[E6E6E6]/solo 
[FFD700]Start Match
[E6E6E6]/start [tc]
[FFD700]Bot Invisible Join
[E6E6E6]/troll [tc]
[FFD700]Activate Rank Boost
[E6E6E6]/boost 
[FFD700]Chat with AI
[E6E6E6]/ai [msg] 
[FFD700]Show Admin
[E6E6E6]/admin
[FF0000]────────────
{DEV_SIGNATURE}
[FF0000]────────────"""

                            menu_2 = f"""[C][B][FF0000]───── Spam ─────
[FFD700]VIP Player Invite
[E6E6E6]/pinv [tc] [uid]
[FFD700]Invite Player 
[E6E6E6]/inv [uid] 
[FFD700]Spam Team Invites
[FFFFFF]/spm [uid]
[FFD700]Stop Invite Spam
[FFFFFF]/sspm
[FFD700]Spam Start Match
[FFFFFF]/ssm
[FFD700]Stop Start Spam
[FFFFFF]/sss
[FFD700]Lag Team Lobby
[FFFFFF]/lag [code]
[FFD700]Stop Team Lag
[FFFFFF]/stop lag
[FF0000]────────────
{DEV_SIGNATURE}
[FF0000]────────────"""

                            menu_3 = f"""[C][B][FF0000]──── All   Emote ────
[FFD700]Send Top Emote
[FFFFFF]/tem [UID] [1-8]
[FFD700]Send Single Emote
[FFFFFF]/em [UID] [E-I'd]
[FFD700]Fast Emote Spam
[FFFFFF]/fem [UID] [E-I'd]
[FFD700]Custom Duration Emote Spam
[FFFFFF]/cem [UID] [E-I'd] [Time]
[FFD700]Team Emote Interaction
[FFFFFF]/re [TC] [UID] [E-I'd]
[FFD700]Stop Normal Emote Spam
[FFFFFF]/stop ef
[FF0000]──── Evo  Emote ────
[FFD700]Auto All Evo Play
[FFFFFF]/aec [UID]
[FFD700]Send Evo Emote
[FFFFFF]/evo [UID] [1-21]
[FFD700]Fast Evo Emote Spam
[FFFFFF]/fe [UID] [1-21]
[FFD700]Custom Duration Evo Spam
[FFFFFF]/ce [UID] [1-21] [Time]
[FFD700]Stop Evo Emote Spam
[FFFFFF]/stop ec
[FF0000]────────────
{DEV_SIGNATURE}
[FF0000]────────────"""

                            menu_4 = f"""[C][B][FF0000] ───  Badge Requests  ───
[FFD700]No Badge
[E6E6E6]/r1 [uid]                            
[FFD700]Small V-Badge
[E6E6E6]/r2 [uid]
[FFD700]New V-Badge
[E6E6E6]/r3 [uid]
[FFD700]Pro Badge
[E6E6E6]/r4 [uid]
[FFD700]Craftland Badge
[E6E6E6]/r5 [uid]
[FFD700]Moderator Badge
[E6E6E6]/r6 [uid]
[FFD700] Prime 8 Badge
[E6E6E6]/r7 [uid]
[FF0000]────────────
{DEV_SIGNATURE}
[FF0000]────────────"""

                            menu_5 = f"""[C][B][FF0000]─── Emote  SL  &  ID ───
[FFD700]Top Emotes ID
[FFFFFF]/tid
[FFD700]Evo Emotes ID
[FFFFFF]/eid
[FF0000]────────────
{DEV_SIGNATURE}
[FF0000]────────────"""

                            menu_6 = f"""[C][B][FF0000]───  Admin  Control  ───
[FFD700]New Friend Add
[FFFFFF]/add [uid]
[FFD700] Delete Bot Friend
[FFFFFF]/del [uid]
[FFD700]Bot Join Guild
[FFFFFF]/gj [Guild id]
[FFD700]Bot Leave Guild
[FFFFFF]/gl [Guild id]
[FFD700]Mute Bot Responses
[FFFFFF]/mute [time] 
[FFD700]Unmute Bot Responses
[FFFFFF]/unmute
[FFD700]Block Users
[FFFFFF]/block [uid] 
[FFD700]Unblock Users
[FFFFFF]/unblock [uid]
[FFD700]Check Bot Status
[FFFFFF]/status
[FFD700]Shutdown & On Bot
[FFFFFF]/stop /on
[FF0000]────────────
{DEV_SIGNATURE}
[FF0000]────────────"""

                            all_menus = [menu_1, menu_2, menu_3, menu_4, menu_5, menu_6]

                            # চেক করা হচ্ছে ইউজারের কমান্ডে কোনো নাম্বার দেওয়া আছে কি না
                            if len(parts) > 1 and parts[1].isdigit():
                                menu_num = int(parts[1])
                                if 1 <= menu_num <= len(all_menus):
                                    # নির্দিষ্ট নাম্বারের মেনু সেন্ড করবে
                                    await safe_send_message(response.Data.chat_type, all_menus[menu_num - 1], uid, chat_id, key, iv)
                                else:
                                    # ভুল নাম্বার দিলে এরর মেসেজ
                                    error_msg = f"[B][C][FF0000]❌ Invalid Menu Number!\n[FFFFFF]Please use 1 to {len(all_menus)}"
                                    await safe_send_message(response.Data.chat_type, error_msg, uid, chat_id, key, iv)
                            else:
                                # কোনো নাম্বার না দিলে (অর্থাৎ শুধু /help লিখলে) সবগুলো মেনু সিরিয়ালি সেন্ড করবে
                                for m in all_menus:
                                    await safe_send_message(response.Data.chat_type, m, uid, chat_id, key, iv)
                                    await asyncio.sleep(0.3)
                            
                            response = None

            whisper_writer.close() ; await whisper_writer.wait_closed() ; whisper_writer = None
                    	
        except Exception as e: print(f"ErroR {ip}:{port} - {e}") ; whisper_writer = None
        await asyncio.sleep(reconnect_delay)

# Main Execution Function (Production Level)
async def MaiiiinE():
    global BOT_ACCOUNT_UID, BOT_ACCOUNT_PASS
    
    try:
        with open("bot_config.json", "r") as f:
            config = json.load(f)
            Uid = config.get("uid")
            Pw = config.get("password")
            BOT_ACCOUNT_UID = Uid
            BOT_ACCOUNT_PASS = Pw
    except Exception as e:
        print(f"[Error] Failed to read bot_config.json: {e}")
        return

    while True:
        print("\n[System] Starting Login Sequence...")
        try:
            open_id, access_token = await GeNeRaTeAccEss(Uid, Pw)
            
            if not open_id: 
                print("[Error] Login Failed! Retrying in 3 seconds...")
                await asyncio.sleep(3)
                continue
            
            PyL = await EncRypTMajoRLoGin(open_id, access_token)
            MajoRLoGinResPonsE = await MajorLogin(PyL)
            if not MajoRLoGinResPonsE: 
                print("[Error] Major Login Failed! Retrying...")
                await asyncio.sleep(3)
                continue
            
            MajoRLoGinauTh = await DecRypTMajoRLoGin(MajoRLoGinResPonsE)
            
            global API_TOKEN, API_URL
            API_TOKEN = MajoRLoGinauTh.token
            API_URL = MajoRLoGinauTh.url
            
            LoGinDaTa = await GetLoginData(MajoRLoGinauTh.url, PyL, MajoRLoGinauTh.token)
            if not LoGinDaTa: 
                print("[Error] GetLoginData Failed! Retrying...")
                await asyncio.sleep(3)
                continue
            
            DecodedLogin = await DecRypTLoGinDaTa(LoGinDaTa)
            OnLineiP, OnLineporT = DecodedLogin.Online_IP_Port.split(":")
            ChaTiP, ChaTporT = DecodedLogin.AccountIP_Port.split(":")

            
            AutHToKen = await xAuThSTarTuP(int(MajoRLoGinauTh.account_uid), MajoRLoGinauTh.token, int(MajoRLoGinauTh.timestamp), MajoRLoGinauTh.key, MajoRLoGinauTh.iv)
            
            # ---- [এই ২ লাইন নতুন যোগ করবেন] ----
            global ACTUAL_BOT_UID
            ACTUAL_BOT_UID = int(MajoRLoGinauTh.account_uid)
            
            # --- Terminal UI Banner Display ---
            os.system('clear')
            try:
                print(render('Riduan', colors=['white', 'green'], align='center'))
            except:
                print("🤖 Riduan BOT")
            print("\n┌────────────────────────────────────┐")
            print("│ ██████████████████████████████████ │")
            print("└────────────────────────────────────┘")
            print(f"🔹 UID: {MajoRLoGinauTh.account_uid}")
            print(f"🔹 Name: {DecodedLogin.AccountName}")
            print(f"🔹 Status: 🟢 READY & ONLINE")
            print("")
            print("💡 Type /help inside Free Fire chat for commands")
            print("---------------------------------------------")
            
            ready_event = asyncio.Event()
            
            task1 = asyncio.create_task(TcPChaT(ChaTiP, ChaTporT, AutHToKen, MajoRLoGinauTh.key, MajoRLoGinauTh.iv, DecodedLogin, ready_event, MajoRLoGinauTh.region))
            await ready_event.wait()
            task2 = asyncio.create_task(TcPOnLine(OnLineiP, OnLineporT, MajoRLoGinauTh.key, MajoRLoGinauTh.iv, AutHToKen, MajoRLoGinauTh.region))

            # Wait until connection drops
            done, pending = await asyncio.wait([task1, task2], return_when=asyncio.FIRST_COMPLETED)
            
            print("\n[Warning] Connection Lost with Server. Cleaning up for Re-Login...")
            for task in pending: task.cancel()
            
            await asyncio.sleep(3)
            
        except Exception as e:
            print(f"[Critical Error] Main Loop crashed: {e}")
            traceback.print_exc()
            await asyncio.sleep(5)


def handle_keyboard_interrupt(signum, frame):
    """Clean handling for Ctrl+C"""
    print("\n\n🛑 Bot shutdown requested...")
    print("👋 Thanks for using Riduan Bot!")
    sys.exit(0)

# Register the signal handler
signal.signal(signal.SIGINT, handle_keyboard_interrupt)
    
async def StarTinG():
    while True:
        try:
            await asyncio.wait_for(MaiiiinE() , timeout = 7 * 60 * 60)
        except KeyboardInterrupt:
            print("\n\n🛑 Bot shutdown by user")
            print("👋 Thanks for using Riduan Bot!")
            break
        except asyncio.TimeoutError: print("Token ExpiRed ! , ResTartinG")
        except Exception as e: print(f"ErroR TcP - {e} => ResTarTinG ...")

if __name__ == '__main__':
    asyncio.run(StarTinG())