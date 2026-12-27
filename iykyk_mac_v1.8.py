import atexit
import calendar
import difflib
import ctypes
import email.utils
import gc
import hashlib
import hmac
import io
import json
import math
import os
import platform
import queue
import random
import re
import shutil
import select
import socket
import ssl
import struct
import subprocess
import sys
import tempfile
import threading
import time
import traceback
import urllib.request
import uuid
import zipfile
import zlib
try:
    import winreg
except ImportError:
    winreg = None
try:
    import winsound
except ImportError:
    winsound = None
import atexit
import concurrent.futures
from collections import defaultdict, deque
import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk, messagebox

import cv2
import numpy as np
import adbutils
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageSequence, ImageTk

# ---------------------------- CONFIG ----------------------------
CURRENT_VERSION = "1.8"
GITHUB_REPO = "anon12311/iykyk"
GIST_PASSWORD_RAW_URL = "https://gist.githubusercontent.com/anon12311/91292c1c8be40026aebcfbd4f33c268a/raw/password.txt"
FALLBACK_ACCESS_CODE = "TERMLINK2026"  # Used only if GIST_PASSWORD_RAW_URL is not set
FALLBACK_ASSET_KEY = "mahdi"

BASE_DIR = os.path.dirname(os.path.abspath(sys.executable if getattr(sys, "frozen", False) else __file__))
ASSET_PACK_PATH = os.path.join(BASE_DIR, "assets.dat")
TIMER_FILE = os.path.join(BASE_DIR, "tower_sync.txt")
PC_LIMITS_FILE = os.path.join(BASE_DIR, "tower_caps.json")
PRESETS_FILE = os.path.join(BASE_DIR, "profiles.json")
CYCLE_GUARD_FILE = os.path.join(BASE_DIR, "cycle_guard.json")
INSTANCE_FILE = os.path.join(BASE_DIR, "node_target.json")
LOCK_DIR = os.path.join(tempfile.gettempdir(), "iykyk_locks")

EXPECTED_WIDTH, EXPECTED_HEIGHT = 720, 1280
ADB_HOST, ADB_PORT = "127.0.0.1", 5037
ADB_SOCKET_TIMEOUT = 15.0
EMULATOR_PORTS = (
    # MuMu Player 12 (Priority)
    16384, 7555, 16416, 16448, 16480, 16512, 16544, 22471, 26944,
    # LDPlayer, BlueStacks & Standard ADB
    5555, 5557, 5559, 5561, 5563, 5565, 5554, 5556, 5558, 5575, 5585, 5595,
    # NoxPlayer
    62001, 62025, 62026, 62027, 62028,
    # MEmu Play
    21503, 21513, 21523, 21533,
)

# ------------------------ STEALTH CODE SANITIZER ------------------------
_STEALTH_PHRASES = (
    # Package / Template paths & filenames first
    (r"com\.[A-Za-z0-9_.-]*(?:blazing|naruto|nbr|bandai)[A-Za-z0-9_.-]*", "target.pkg.bin"),
    (r"templates/[A-Za-z0-9_./-]+", "vault://sig_node"),
    (r"blazing_butler_locks", "iykyk_locks"),
    (r"BlazingButler\.exe", "iykyk.exe"),
    (r"\[Re-Entry Memory\]", "[NODE-CACHE]"),
    (r"Re-Entry Memory", "NODE-CACHE"),
    (r"\[Weekly:ramen_[a-z]+\]", "[SUPPLY:MAT-R]"),
    (r"\[Weekly:scroll_[a-z]+\]", "[SUPPLY:MAT-S]"),
    (r"\[Weekly:ryo\]", "[SUPPLY:MAT-G]"),
    (r"\bramen_[a-z]+\b", "MAT-R"),
    (r"\bscroll_[a-z]+\b", "MAT-S"),
    (r"Learned Trial Mission", "CACHED CALIBRATION NODE"),
    (r"Learned Mission", "CACHED SUPPLY NODE"),
    (r"Discipline of the Heart|Cultivation of Skill|Application of the Body|Demonstration of Bravery|Accumulation of Wisdom", "CAL-NODE"),
    (r"\[HEART\]|\(HEART\)", "ELEM-H"),
    (r"\[SKILL\]|\(SKILL\)", "ELEM-S"),
    (r"\[BODY\]|\(BODY\)", "ELEM-B"),
    (r"\[BRAVERY\]|\(BRAVERY\)", "ELEM-V"),
    (r"\[WISDOM\]|\(WISDOM\)", "ELEM-W"),
    (r"Select Trial Element", "SELECT CAL-ELEM"),
    (r"Select Trial Difficulty", "SELECT CAL-TIER"),
    (r"Trial Element", "CAL-ELEM"),
    (r"Trial Difficulty", "CAL-TIER"),
    (r"Trial Navigation", "CAL-NAV"),
    (r"Switch Emergency -> Trial Mission", "SWITCH OP -> CAL-NODE"),
    (r"Emergency Navigation", "OP-NAV"),
    (r"Emergency Category Tab", "OP-TAB"),
    (r"Emergency Tab", "OP-TAB"),
    (r"Emergency Mission", "SUPPLY-OP"),
    (r"Open Story & Gaiden", "OPEN ARCHIVE"),
    (r"Toggle Hard Mode", "TOGGLE TIER-H"),
    (r"\(Story Hard\)", "(SUB-A // TIER-H)"),
    (r"\(Story Normal\)", "(SUB-A // TIER-N)"),
    (r"\(Gaiden Hard\)", "(SUB-B // TIER-H)"),
    (r"\(Gaiden Normal\)", "(SUB-B // TIER-N)"),
    (r"Story Grinder \(SUB-A - Hard\)|Story Grinder \(Standard - Hard\)", "ARCHIVE-SWEEP (SUB-A // TIER-H)"),
    (r"Story Grinder \(SUB-A - Normal\)|Story Grinder \(Standard - Normal\)", "ARCHIVE-SWEEP (SUB-A // TIER-N)"),
    (r"Story Grinder \(SUB-B - Hard\)|Story Grinder \(Gaiden - Hard\)", "ARCHIVE-SWEEP (SUB-B // TIER-H)"),
    (r"Story Grinder \(SUB-B - Normal\)|Story Grinder \(Gaiden - Normal\)", "ARCHIVE-SWEEP (SUB-B // TIER-N)"),
    (r"Story Navigation", "ARCHIVE-NAV"),
    (r"Story Mode", "ARCHIVE-MODE"),
    (r"Event Expired / Missing", "TARGET EXPIRED / MISSING"),
    (r"Weekly Banner", "SUPPLY BANNER"),
    (r"Mission Banner Snapshot", "NODE SNAPSHOT"),
    (r"Mission OCR Title", "NODE OCR LOCK"),
    # Specific compound labels (longest match first)
    (r"Ninja Road \+ Phantom Castle Mode Active", "SYS // SEQ-20 + TOWER (DUAL) PROTOCOL ENGAGED"),
    (r"Ninja Road Only Mode Active", "SYS // SEQ-20 LOOP PROTOCOL ENGAGED"),
    (r"Phantom Castle Only Mode Active", "SYS // TOWER-OPS PROTOCOL ENGAGED"),
    (r"Story Grinder Mode Active — Automatic Progression", "SYS // ARCHIVE-SWEEP PROTOCOL ENGAGED"),
    (r"Standard Mission Active:", "SYS // SUPPLY-NODE ACTIVE:"),
    (r"Trial Mission Active —", "SYS // CALIBRATION-NODE ACTIVE —"),
    (r"Active Ninja Road Run Detected", "ACTIVE SEQ-20 PROCESS DETECTED"),
    (r"Active Ninja Road Screen Detected - Entering Ninja Road Mode", "ACTIVE SEQ-20 BUFFER DETECTED - ATTACHING PIPE"),
    (r"Mid-Battle / Non-Menu Screen Detected - Monitoring Ninja Road", "ACTIVE EXECUTION FRAME DETECTED - ATTACHING MONITOR"),
    (r"Starting Ninja Road Run #", "INITIATING SEQ-20 CYCLE #"),
    (r"Start Ninja Road Run", "DISPATCH SEQ-20 CYCLE"),
    (r"Skip Ninja Road Results Animation", "SKIP SEQ-20 BUFFER"),
    (r"Switched Ninja Road deck:", "UNIT SET MUTATION:"),
    (r"Returning to Ninja Road; PC retry available at", "RESUMING SEQ-20; TOWER RE-SYNC AT"),
    (r"Returning to Ninja Road until", "RESUMING SEQ-20 UNTIL"),
    (r"returning to Ninja Road until", "resuming SEQ-20 until"),
    (r"NR Recovery - Return to Main Menu \(Villages\)", "SEQ-20 RECOVERY -> HOME-NODE"),
    (r"NR Recovery - Return to Main Menu \(Back\)", "SEQ-20 RECOVERY -> RETURN"),
    (r"Return to Main Menu \(Villages\)", "RETURN -> HOME-NODE"),
    (r"Return to Main Menu \(Back\)", "RETURN -> PREV"),
    (r"Exit Phantom Castle to Main Menu \(Villages\)", "DETACH TOWER -> HOME-NODE"),
    (r"Exit Phantom Castle to Main Menu", "DETACH TOWER -> HOME-NODE"),
    (r"Navigating to Ninja Road", "ROUTING -> SEQ-20"),
    (r"Navigating to Phantom Castle", "ROUTING -> TOWER"),
    (r"Open Ninja Road", "MOUNT SEQ-20"),
    (r"Open Phantom Castle", "MOUNT TOWER"),
    (r"Phantom Castle screen detected inside Ninja Road mode", "TOWER SIGNATURE DETECTED INSIDE SEQ-20 BUFFER"),
    (r"Paused - Are You Here\?", "HOLD // HUMAN CHECK"),
    (r"\[Human Check\].*", "[SYS-CHECK] Verification prompt detected — HOLD active; answer manually then F3."),
    (r"Are you here\?", "HUMAN CHECK"),
    (r"Night pause active —", "OFF-HOURS NODE HOLD —"),
    (r"Paused - Caught Up to Story", "HOLD // ARCHIVE EOF"),
    (r"Dismiss New Character / Reveal", "ADVANCE ARCHIVE REVEAL"),
    (r"Paused - Shinobi Defeated", "HOLD // UNIT FAULT"),
    (r"Paused - Stuck Screen", "HOLD // FRAME STALL"),
    (r"Paused - App Crash", "HOLD // PROC FAULT"),
    (r"Paused - Out of Refills", "HOLD // CELLS DEPLETED"),
    (r"\[Safety Break\]", "[CYCLE-GUARD]"),
    (r"\[Hourly Cap\]", "[CYCLE-QUOTA]"),
    (r"\[Humanizer\]", "[CYCLE-GUARD]"),
    (r"Low Stamina Rest", "DEEP COOL-DOWN"),
    (r"Scheduled Break", "IDLE WINDOW"),
    (r"Hourly Quota", "CYCLE QUOTA"),
    (r"Sleep Window active", "OFF-HOURS WINDOW active"),
    (r"Sleep Window", "OFF-HOURS IDLE"),
    (r"resting until wake-up\.", "holding until scheduled cycle resume."),
    (r"Resuming - Launching Game", "RESUMING // REMOUNTING TARGET-PROC"),
    (r"Resting -", "HOLD //"),
    (r"Closed game cleanly; will reopen and log back in after break\.", "TARGET-PROC SUSPENDED; auto-remount scheduled."),
    (r"Could not close app cleanly", "TARGET-PROC suspend fault"),
    (r"Keeping game open on current stage during break so progress stays loaded\.", "Holding TARGET-PROC active during cool-down to preserve node pointer."),
    (r"Break complete — relaunching game and navigating back in\.\.\.", "COOL-DOWN complete — remounting TARGET-PROC and re-entering protocol..."),
    (r"Break complete — relaunching game and routing back to mode\.\.\.", "COOL-DOWN complete — remounting TARGET-PROC and re-entering protocol..."),
    (r"Relaunch command failed", "Remount command fault"),
    (r"Break complete — resuming operations\.", "COOL-DOWN complete — resuming operations."),
    (r"Break complete — resuming active window\.", "COOL-DOWN complete — resuming active window."),
    (r"Active-window refill cap reached", "Window cell cap reached"),
    (r"resting before refilling again\.", "entering cool-down cycle."),
    (r"Reached rolling hourly limit", "Reached rolling hourly cycle quota"),
    (r"runs in rolling hour\.", "cycles in rolling hour."),
    (r"resting ~(\d+)m until", r"cool-down ~\1m until"),
    (r"\bHumanizer\b", "CYCLE-GUARD"),
    (r"\bSafety Break\b", "CYCLE-GUARD"),
    (r"Caught up to story", "Archive EOF reached"),
    (r"Story Grinder", "ARCHIVE-SWEEP"),
    (r"Trial Mission", "CALIBRATION-NODE"),
    (r"Standard Mission", "SUPPLY-NODE"),
    (r"Ninja Road", "SEQ-20"),
    (r"Phantom Castle", "TOWER-OPS"),
    (r"Blazing Butler", "iykyk"),
    (r"Naruto Blazing", "TARGET-PROC"),
    (r"Six Paths", "TERMLINK"),
    (r"Master Jiraiya", "SYS-GUARD"),
    (r"Granny Cat Coins", "TOKENS"),
    (r"Granny Cat", "VENDOR"),
    (r"Friend Summon", "CRED-DUMP"),
    (r"Present Box", "INBOX"),
    (r"Take All", "FLUSH ALL"),
    (r"3★ Stamina Pills \(\+50\)|3★ Stamina Pills|3\* Stamina Pills", "CELL-T3 (+50)"),
    (r"2★ Stamina Pills \(\+25\)|2★ Stamina Pills|2\* Stamina Pills", "CELL-T2 (+25)"),
    (r"Stamina Refill", "PWR RECHARGE"),
    (r"Decline Refill", "DECLINE RECHARGE"),
    (r"Stamina Pills|Stamina Pill", "PWR-CELLS"),
    (r"No Stamina Pills", "ZERO PWR-CELLS"),
    (r"Ninja Pearls|Ninja Pearl", "CORE-CELLS"),
    (r"5 Ninja Pearls", "5 CORE UNITS"),
    (r"Restore Stamina", "RESTORE PWR"),
    (r"Stamina Restored", "PWR RESTORED"),
    (r"Half Stamina", "0.5x PWR"),
    (r"stamina regeneration|stamina regen", "PWR recharge"),
    (r"no stamina remaining|Out of Stamina", "PWR DEPLETED"),
    (r"NR Stamina", "SEQ-20 PWR"),
    (r"NR Strategy Team Firm Swipe", "SEQ-MATRIX UNIT FIRM-SWIPE"),
    (r"NR Strategy Team Arrow Fallback", "SEQ-MATRIX UNIT ARROW"),
    (r"NR Strategy Team", "SEQ-MATRIX UNIT"),
    (r"NR Strategy Map", "SEQ-MATRIX NODE"),
    (r"NR Strategy", "SEQ-MATRIX"),
    (r"NR Retreat", "ABORT-GATE"),
    (r"Planned retreat active:", "Abort gate armed:"),
    (r"will retreat on", "will abort on"),
    (r"Confirm Planned Retreat", "CONFIRM ABORT GATE"),
    (r"Planned Retreat", "ABORT GATE TRIGGERED"),
    (r"Dismiss Retreat Dialog", "CLEAR ABORT PROMPT"),
    (r"Dismiss Special Reward", "CLEAR BONUS PAYLOAD"),
    (r"Special Reward", "BONUS PAYLOAD"),
    (r"Dismiss Level Up", "CLEAR RANK-UP"),
    (r"Level Up", "RANK-UP"),
    (r"Map Ready!!", "NODE READY"),
    (r"Ready!!", "SYNC READY"),
    (r"Confirm Depart", "CONFIRM DISPATCH"),
    (r"Post-Battle Next|Post-Mission Next", "CYCLE ADVANCE"),
    (r"Mission Complete Banner", "CYCLE COMPLETE SIGNAL"),
    (r"Team Wiped - Dismiss Pop-up", "UNIT FAULT - ACK"),
    (r"Team Wiped", "UNIT FAULT"),
    (r"Secret Technique|Secret Tech", "ACT-B"),
    (r"Secret ->", "ACT-B ->"),
    (r"Secret ON", "ACT-B [ON]"),
    (r"Secret OFF", "ACT-B [OFF]"),
    (r"Ninjutsu", "ACT-A"),
    (r"PC Victory Banner", "TOWER WIN SIGNAL"),
    (r"PC Start Battle", "TOWER ENGAGE"),
    (r"PC Select Opponent", "TOWER TARGET LOCK"),
    (r"PC Post-Fight Reward OK", "TOWER PAYLOAD ACK"),
    (r"PC Runs Limit Popup OK", "TOWER QUOTA ACK"),
    (r"PC Runs Limit Popup", "TOWER QUOTA SIGNAL"),
    (r"Hardware touch active:.*", "Direct HID channel active"),
    (r"Hardware touch unavailable.*", "Standard input channel active"),
    (r"/dev/input/\S+", "HID-DEV"),
    (r"\bsendevent\b", "hid-io"),
    (r"Select Helper #(\d+)", r"SELECT UNIT #\1"),
    (r"Select Helper", "SELECT UNIT"),
    (r"Villages", "HOME-NODE"),
    (r"Defeat Prompt - Decline Continue", "FAULT PROMPT - DECLINE"),
    (r"Select Story Mode", "SELECT ARCHIVE MODE"),
    (r"Back from Mission Peek", "BACK FROM NODE PROBE"),
    (r"Mission Peek", "NODE PROBE"),
    (r"Auto Re-Entry", "AUTO-RELINK"),
    (r"Step Back for Mission Snapshot", "STEP BACK SNAPSHOT"),
    (r"List Tap", "Multi-Tap"),
    (r"Story Stage Select", "ARCHIVE INDEX"),
    (r"Story Mission", "ARCHIVE OP"),
    (r"Story", "ARCHIVE"),
    (r"Auto-Battle", "AUTO-EXEC"),
    (r"Multi-Instance", "MULTI-NODE"),
    (r"Active Butlers", "Active Nodes"),
    (r"Butler", "iykyk"),
    (r"Shinobi", "OPERATOR"),
    (r"\bWeekly\b", "SUPPLY-TAB"),
    (r"\bTrial\b", "CAL-NODE"),
    (r"Jiraiya|Hiruzen|Tsunade|Minato|Orochimaru|Itachi|Akatsuki|Konoha|Sharingan|Rinnegan|Naruto|Blazing", "SYS"),
    (r"\bMap\s+(\d+/20)\b", r"NODE \1"),
    (r"\bMap\s+(\d+)\b", r"NODE \1"),
    (r"\bmap\(s\)", "node(s)"),
    (r"\bRamen\b", "MAT-R"),
    (r"\bScrolls?\b", "MAT-S"),
    (r"\bRyo\b", "MAT-G"),
    (r"\bImpact\b", "OP-I"),
    (r"\bEmergency\b", "OP-E"),
    (r"\bGaiden\b", "SUB-B"),
    (r"\bPills?\b", "CELLS"),
    (r"\bPearls?\b", "CORES"),
    (r"\bStamina\b|\bSTAMINA\b|\bstamina\b", "PWR"),
    (r"\bPC\b", "TWR"),
    (r"\bNR\b", "SEQ-20"),
    (r"\bFP\b", "CRED"),
    (r"\bNinja\b", "NODE"),
    (r"\bgame\b", "TARGET-PROC"),
    (r"🛡️|🛡|🥷|👹|🔥|🍥|🍜|🏯|💎|💊|🎋|📜|🏆|🚩|🤝|🎁|📖|⚔️|🔌|🌀|🧭|🌙|📦|⌨️|🔔|🔕|🛑|⚠️|⚠", ""),
    (r"  +", " "),
)
_COMPILED_STEALTH = [(re.compile(pat, re.IGNORECASE), repl) for pat, repl in _STEALTH_PHRASES]


def sanitize_stealth_text(msg: str) -> str:
    """Translates internal runtime telemetry into opaque code-language for Pip-Boy CRT display."""
    if not msg:
        return ""
    s = str(msg)
    for pat, repl in _COMPILED_STEALTH:
        s = pat.sub(repl, s)
    # Collapse leftover spacing artifacts from stripped emojis
    s = re.sub(r"\[\s+", "[", s)
    return s.strip() if msg.strip() else msg


def probe_open_emulator_ports(ports=EMULATOR_PORTS, timeout=0.10):
    """Rapidly probes localhost ports in parallel to find active ADB endpoints."""
    def _check(p):
        try:
            with socket.create_connection((ADB_HOST, p), timeout=timeout):
                return p
        except OSError:
            return None

    with concurrent.futures.ThreadPoolExecutor(max_workers=min(20, len(ports))) as executor:
        return [p for p in executor.map(_check, ports) if p is not None]


def load_selected_instance() -> dict:
    """Loads persisted target node endpoint from node_target.json."""
    try:
        with open(INSTANCE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            return {
                "serial": str(data.get("serial") or "").strip(),
                "name": str(data.get("name") or "").strip(),
            }
    except (OSError, json.JSONDecodeError, ValueError):
        pass
    return {"serial": "", "name": ""}


def save_selected_instance(serial: str, name: str = ""):
    """Persists the selected node endpoint (or empty for Auto)."""
    try:
        with open(INSTANCE_FILE, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "serial": str(serial or "").strip(),
                    "name": str(name or "").strip(),
                },
                f,
                indent=2,
            )
    except OSError:
        pass


def _find_mumu_manager_exe() -> str:
    _, install_dir = MuMuNemuIpcCapture._find_mumu_sdk()
    candidate_roots = [install_dir] if install_dir else []
    candidate_roots.extend([
        r"C:\Program Files\Netease\MuMuPlayerGlobal-12.0",
        r"C:\Program Files\Netease\MuMuPlayer-12.0",
        r"C:\Program Files\Netease\MuMu Player 12",
        r"D:\Program Files\Netease\MuMuPlayerGlobal-12.0",
        r"D:\Program Files\Netease\MuMuPlayer-12.0",
    ])
    seen = set()
    for root in candidate_roots:
        if not root:
            continue
        norm = os.path.normpath(root)
        if norm in seen or not os.path.isdir(norm):
            continue
        seen.add(norm)
        for rel in (
            os.path.join("nx_main", "MuMuManager.exe"),
            os.path.join("shell", "MuMuManager.exe"),
            os.path.join("nx_device", "12.0", "shell", "MuMuManager.exe"),
        ):
            p = os.path.join(norm, rel)
            if os.path.isfile(p):
                return p
    return ""


def _is_local_port_open(port: int, timeout: float = 0.10) -> bool:
    try:
        with socket.create_connection((ADB_HOST, int(port)), timeout=timeout):
            return True
    except OSError:
        return False


def list_mumu_instances() -> list:
    """Queries running MuMuPlayer 12 VM nodes with names & canonical ADB ports."""
    mgr = _find_mumu_manager_exe()
    if not mgr:
        return []
    try:
        res = subprocess.run(
            [mgr, "info", "-v", "all"],
            capture_output=True,
            text=True,
            timeout=3.5,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        if res.returncode != 0 or not (res.stdout or "").strip():
            return []
        data = json.loads(res.stdout)
    except Exception:
        return []

    raw_items = []
    if isinstance(data, dict):
        if "index" in data:
            raw_items.append((data.get("index", 0), data))
        else:
            for k, v in data.items():
                if isinstance(v, dict):
                    raw_items.append((v.get("index", k), v))

    results = []
    for raw_idx, info in raw_items:
        started = bool(info.get("is_process_started")) or str(info.get("player_state", "")).lower() == "start_finished"
        if not started:
            continue
        try:
            idx = int(raw_idx)
        except (TypeError, ValueError):
            continue
        name = str(info.get("name") or f"VM-{idx:02d}").strip()
        primary_port = 16384 + 32 * idx
        raw_host = str(info.get("adb_host_ip") or "").strip()
        try:
            raw_port = int(info.get("adb_port") or 0)
        except (TypeError, ValueError):
            raw_port = 0

        if raw_host and raw_host not in ("0.0.0.0", "127.0.0.1") and raw_port > 0:
            host = raw_host
            port = raw_port
        elif raw_host == "127.0.0.1" and raw_port > 0:
            host = ADB_HOST
            port = raw_port
        elif _is_local_port_open(primary_port):
            host = ADB_HOST
            port = primary_port
        elif raw_port > 0 and _is_local_port_open(raw_port):
            host = ADB_HOST
            port = raw_port
        else:
            host = ADB_HOST
            port = primary_port

        serial = f"{host}:{port}"
        aliases = {
            serial,
            f"{ADB_HOST}:{primary_port}",
            f"{ADB_HOST}:{5555 + 2 * idx}",
            f"emulator-{5554 + 2 * idx}",
        }
        if raw_host and raw_port > 0:
            aliases.add(f"{raw_host}:{raw_port}")
        if idx == 0:
            aliases.add(f"{ADB_HOST}:7555")
        if raw_port > 0:
            aliases.add(f"{ADB_HOST}:{raw_port}")

        results.append(
            {
                "serial": serial,
                "port": port,
                "name": name,
                "mumu_index": idx,
                "aliases": aliases,
            }
        )

    results.sort(key=lambda item: item["mumu_index"])
    return results


def get_adb_device_resolution(dev, timeout: float = 2.0):
    """Queries Android `wm size` and returns active (width, height), or None if unavailable."""
    if dev is None:
        return None
    try:
        try:
            out = str(dev.shell("wm size", timeout=timeout) or "")
        except TypeError:
            out = str(dev.shell("wm size") or "")
    except Exception:
        return None
    for pat in (
        r"Override size:\s*(\d+)\s*x\s*(\d+)",
        r"Physical size:\s*(\d+)\s*x\s*(\d+)",
        r"(\d{3,4})\s*x\s*(\d{3,4})",
    ):
        m = re.search(pat, out, re.IGNORECASE)
        if m:
            return (int(m.group(1)), int(m.group(2)))
    return None


def is_expected_resolution(res) -> bool:
    """Returns True only when a queried emulator resolution matches 720x1280 portrait."""
    return res == (EXPECTED_WIDTH, EXPECTED_HEIGHT)


def probe_devices_resolutions(devices, timeout: float = 2.0) -> dict:
    """Concurrently queries `wm size` across candidate ADB devices."""
    devs = list(devices or ())
    if not devs:
        return {}
    out = {}
    workers = min(8, max(1, len(devs)))
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
        fut_map = {ex.submit(get_adb_device_resolution, d, timeout): str(getattr(d, "serial", "") or "").strip() for d in devs}
        for fut, ser in fut_map.items():
            if not ser:
                continue
            try:
                out[ser] = fut.result()
            except Exception:
                out[ser] = None
    return out


def _resolve_adb_exe() -> str:
    """Finds adb on Windows or macOS (including ~/platform-tools/adb and Homebrew)."""
    candidates = []
    if os.name != "nt":
        home = os.path.expanduser("~")
        candidates.extend([
            os.path.join(home, "platform-tools", "adb"),
            "/opt/homebrew/bin/adb",
            "/usr/local/bin/adb",
            "/usr/bin/adb",
        ])
    found = shutil.which("adb")
    if found:
        candidates.append(found)
    for path in candidates:
        if path and os.path.isfile(path) and os.access(path, os.X_OK):
            return path
    try:
        p = adbutils.adb_path()
        if p and os.path.isfile(p):
            return p
    except Exception:
        pass
    return "adb"


def recover_stale_adb_bridge(adb_client=None, target_serial: str = "", hard_restart: bool = False) -> bool:
    """Recovers offline/stale LDPlayer/MuMu/BlueStacks ADB sockets without restarting the emulator."""
    ran = False
    flags = subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0
    adb_exe = _resolve_adb_exe()
    has_adb_bin = os.path.isfile(adb_exe) or bool(shutil.which(adb_exe))
    if target_serial and ":" in target_serial and adb_client is not None:
        try:
            adb_client.disconnect(target_serial)
        except Exception:
            pass
    if has_adb_bin:
        try:
            subprocess.run([adb_exe, "reconnect", "offline"], capture_output=True, timeout=4.0, creationflags=flags)
            ran = True
        except Exception:
            pass
        if hard_restart:
            try:
                subprocess.run([adb_exe, "kill-server"], capture_output=True, timeout=4.0, creationflags=flags)
                time.sleep(0.6)
                subprocess.run([adb_exe, "start-server"], capture_output=True, timeout=6.0, creationflags=flags)
                time.sleep(0.8)
                ran = True
            except Exception:
                pass
        if target_serial and ":" in target_serial:
            try:
                subprocess.run([adb_exe, "connect", target_serial], capture_output=True, timeout=4.0, creationflags=flags)
                ran = True
            except Exception:
                pass
    if target_serial and ":" in target_serial and adb_client is not None:
        try:
            adb_client.connect(target_serial, timeout=2.5)
            ran = True
        except Exception:
            pass
    return ran


def discover_emulator_instances(adb_client) -> list:
    """Returns deduplicated active 720x1280 VM/ADB endpoints."""
    mumu_list = list_mumu_instances()
    all_aliases = set()
    ports_to_connect = []
    seen_ports = set()

    for item in mumu_list:
        all_aliases.update(item.get("aliases", ()))
        if ":" in item["serial"] and not item["serial"].startswith(f"{ADB_HOST}:"):
            try:
                adb_client.connect(item["serial"], timeout=1.0)
            except Exception:
                pass
        p = int(item["port"])
        if p not in seen_ports:
            seen_ports.add(p)
            ports_to_connect.append(p)

    # Also reconnect last saved instance serial (supports LAN/Wi-Fi ADB like 192.168.x.x:5555)
    saved_ser = ""
    try:
        saved_ser = str((load_selected_instance() or {}).get("serial", "") or "").strip()
        if saved_ser and ":" in saved_ser:
            adb_client.connect(saved_ser, timeout=1.0)
    except Exception:
        pass

    for p in probe_open_emulator_ports():
        if p not in seen_ports:
            seen_ports.add(p)
            ports_to_connect.append(p)

    for p in ports_to_connect:
        try:
            adb_client.connect(f"{ADB_HOST}:{p}", timeout=1.0)
        except Exception:
            pass

    try:
        adb_devices = adb_client.device_list()
    except Exception:
        adb_devices = []
    if (not adb_devices) and (ports_to_connect or saved_ser):
        recover_stale_adb_bridge(adb_client, target_serial=saved_ser, hard_restart=True)
        if saved_ser and ":" in saved_ser:
            try:
                adb_client.connect(saved_ser, timeout=1.5)
            except Exception:
                pass
        for p in ports_to_connect:
            try:
                adb_client.connect(f"{ADB_HOST}:{p}", timeout=1.5)
            except Exception:
                pass
        try:
            adb_devices = adb_client.device_list()
        except Exception:
            adb_devices = []
    res_by_serial = probe_devices_resolutions(adb_devices, timeout=2.5)
    unresolved = [d for d in adb_devices if res_by_serial.get(str(getattr(d, "serial", "") or "").strip()) is None]
    if unresolved:
        time.sleep(0.45)
        res_by_serial.update(probe_devices_resolutions(unresolved, timeout=2.5))

    entries = []
    seen_serials = set()

    for item in mumu_list:
        serial = item["serial"]
        if serial in seen_serials:
            continue
        m_res = res_by_serial.get(serial)
        if m_res is None:
            for al in item.get("aliases", ()):
                if al in res_by_serial:
                    m_res = res_by_serial[al]
                    break
        if not is_expected_resolution(m_res):
            continue
        seen_serials.add(serial)
        claimed, _ = is_device_claimed_by_other(serial)
        tag = " [BUSY]" if claimed else ""
        entries.append(
            {
                "serial": serial,
                "port": item["port"],
                "name": item["name"],
                "mumu_index": item["mumu_index"],
                "label": f"{item['name']} (VM#{item['mumu_index']} // {item['port']}){tag}",
                "claimed": claimed,
            }
        )

    for d in adb_devices:
        serial = str(getattr(d, "serial", "") or "").strip()
        if not serial or serial in seen_serials or serial in all_aliases:
            continue
        if not is_expected_resolution(res_by_serial.get(serial)):
            continue
        seen_serials.add(serial)
        claimed, _ = is_device_claimed_by_other(serial)
        tag = " [BUSY]" if claimed else ""
        port_part = serial.split(":")[-1] if ":" in serial else serial
        try:
            port_val = int(port_part)
        except ValueError:
            port_val = 0
        entries.append(
            {
                "serial": serial,
                "port": port_val,
                "name": serial,
                "mumu_index": None,
                "label": f"ADB ({serial}){tag}",
                "claimed": claimed,
            }
        )

    return entries


class MuMuNemuIpcCapture:
    """Direct shared-memory framebuffer capture (~2-5 ms per frame)."""

    def __init__(self):
        self._dll = None
        self._install_dir = None
        self._cid = 0
        self._w = EXPECTED_WIDTH
        self._h = EXPECTED_HEIGHT
        self._buf = None
        self._calibrated = False
        self._flip_y = True
        self._cvt_code = cv2.COLOR_RGBA2BGR
        self._fail_streak = 0
        self._dll_dir_handles = []
        self.serial = None

    @staticmethod
    def _find_mumu_sdk():
        roots = []
        if winreg is not None:
            for hive in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
                for sub in (
                    r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall",
                    r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall",
                ):
                    try:
                        with winreg.OpenKey(hive, sub) as k:
                            for i in range(winreg.QueryInfoKey(k)[0]):
                                sk_name = winreg.EnumKey(k, i)
                                with winreg.OpenKey(k, sk_name) as sk:
                                    try:
                                        dn, _ = winreg.QueryValueEx(sk, "DisplayName")
                                    except OSError:
                                        dn = ""
                                    if any(tok in dn.lower() for tok in ("mumu", "nemu")):
                                        for vn in ("InstallLocation", "UninstallString", "DisplayIcon"):
                                            try:
                                                val, _ = winreg.QueryValueEx(sk, vn)
                                                cleaned = val.strip().strip('"')
                                                if cleaned.lower().endswith((".exe", ".ico")):
                                                    cleaned = os.path.dirname(cleaned)
                                                if "nx_main" in cleaned.lower():
                                                    cleaned = os.path.dirname(cleaned)
                                                if os.path.isdir(cleaned):
                                                    roots.append(cleaned)
                                            except OSError:
                                                pass
                    except OSError:
                        pass
        roots.extend([
            r"C:\Program Files\Netease\MuMuPlayerGlobal-12.0",
            r"C:\Program Files\Netease\MuMuPlayer-12.0",
            r"C:\Program Files\Netease\MuMu Player 12",
            r"D:\Program Files\Netease\MuMuPlayerGlobal-12.0",
            r"D:\Program Files\Netease\MuMuPlayer-12.0",
        ])
        seen = set()
        for root in roots:
            norm = os.path.normpath(root)
            if norm in seen or not os.path.isdir(norm):
                continue
            seen.add(norm)
            for rel_dll in (
                os.path.join("nx_main", "sdk", "external_renderer_ipc.dll"),
                os.path.join("nx_device", "12.0", "shell", "sdk", "external_renderer_ipc.dll"),
                os.path.join("shell", "sdk", "external_renderer_ipc.dll"),
            ):
                dll_p = os.path.join(norm, rel_dll)
                if os.path.isfile(dll_p):
                    return dll_p, norm
        return None, None

    @staticmethod
    def _candidate_indices(serial: str):
        m = re.search(r":(\d+)$", str(serial or ""))
        if m:
            port = int(m.group(1))
            if port >= 16384 and (port - 16384) % 32 == 0:
                return [(port - 16384) // 32]
            if port == 7555:
                return [0]
            return []
        return []

    def disconnect(self):
        if self._dll is not None and self._cid > 0:
            try:
                self._dll.nemu_disconnect(self._cid)
            except Exception:
                pass
        self._cid = 0
        self._buf = None
        self._calibrated = False
        self._fail_streak = 0
        self._dll_dir_handles = []
        self.serial = None

    def ensure_connected(self, serial: str) -> bool:
        if self._cid > 0 and self.serial == serial and self._buf is not None:
            return True
        self.disconnect()
        dll_path, install_dir = self._find_mumu_sdk()
        if not dll_path:
            return False
        try:
            self._dll_dir_handles = []
            if hasattr(os, "add_dll_directory"):
                for d in (
                    os.path.dirname(dll_path),
                    os.path.join(install_dir, "nx_main"),
                    os.path.join(install_dir, "nx_device", "12.0", "shell"),
                ):
                    if d and os.path.isdir(d):
                        try:
                            self._dll_dir_handles.append(os.add_dll_directory(d))
                        except Exception:
                            pass
            try:
                dll = ctypes.CDLL(dll_path, winmode=0)
            except TypeError:
                dll = ctypes.CDLL(dll_path)
            dll.nemu_connect.argtypes = [ctypes.c_wchar_p, ctypes.c_int]
            dll.nemu_connect.restype = ctypes.c_int
            dll.nemu_disconnect.argtypes = [ctypes.c_int]
            dll.nemu_disconnect.restype = None
            dll.nemu_capture_display.argtypes = [
                ctypes.c_int, ctypes.c_uint, ctypes.c_int,
                ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_ubyte),
            ]
            dll.nemu_capture_display.restype = ctypes.c_int
        except Exception:
            return False

        for idx in self._candidate_indices(serial):
            try:
                cid = int(dll.nemu_connect(install_dir, int(idx)))
                if cid <= 0:
                    continue
                w = ctypes.c_int(0)
                h = ctypes.c_int(0)
                rc = int(dll.nemu_capture_display(cid, 0, 0, ctypes.byref(w), ctypes.byref(h), None))
                if rc == 0 and w.value == EXPECTED_WIDTH and h.value == EXPECTED_HEIGHT:
                    self._dll = dll
                    self._install_dir = install_dir
                    self._cid = cid
                    self._w = w.value
                    self._h = h.value
                    self._buf = (ctypes.c_ubyte * (self._w * self._h * 4))()
                    self._calibrated = False
                    self._fail_streak = 0
                    self.serial = serial
                    return True
                dll.nemu_disconnect(cid)
            except Exception:
                pass
        return False

    def _read_raw_rgba(self):
        if self._cid <= 0 or self._dll is None or self._buf is None:
            return None
        w = ctypes.c_int(self._w)
        h = ctypes.c_int(self._h)
        buf_len = self._w * self._h * 4
        rc = int(self._dll.nemu_capture_display(self._cid, 0, buf_len, ctypes.byref(w), ctypes.byref(h), self._buf))
        if rc != 0 or w.value != EXPECTED_WIDTH or h.value != EXPECTED_HEIGHT:
            return None
        arr = np.ctypeslib.as_array(self._buf).reshape((self._h, self._w, 4))
        if int(arr[:, :, :3].max()) == 0:
            return None
        return arr

    def calibrate_against_adb(self, adb_bgr) -> bool:
        if adb_bgr is None or adb_bgr.shape[:2] != (EXPECTED_HEIGHT, EXPECTED_WIDTH):
            return False
        raw = self._read_raw_rgba()
        if raw is None:
            return False
        adb_i16 = adb_bgr.astype(np.int16)
        cands = []
        for flip_y in (True, False):
            src = np.flipud(raw) if flip_y else raw
            for code in (cv2.COLOR_RGBA2BGR, cv2.COLOR_BGRA2BGR):
                cand = cv2.cvtColor(src, code).astype(np.int16)
                full_diff = float(np.mean(np.abs(cand - adb_i16)))
                top_diff = float(np.mean(np.abs(cand[:52, :] - adb_i16[:52, :])))
                eff_diff = min(full_diff, top_diff)
                cands.append((eff_diff, flip_y, code))
        cands.sort(key=lambda x: x[0])
        best_eff, best_flip, best_code = cands[0]
        second_eff = cands[1][0] if len(cands) > 1 else 999.0
        if best_eff < 35.0 and best_eff < (second_eff - 6.0):
            self._flip_y, self._cvt_code = best_flip, best_code
            self._calibrated = True
            return True
        return False

    def capture_bgr_and_gray(self):
        raw = self._read_raw_rgba()
        if raw is None:
            self._fail_streak += 1
            if self._fail_streak >= 2:
                self.disconnect()
            return None, None
        self._fail_streak = 0
        src = np.flipud(raw) if self._flip_y else raw
        bgr = cv2.cvtColor(src, self._cvt_code)
        gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
        return bgr, gray


_WINRT_OCR_PS_SCRIPT = r"""param([string]$ImgPath)
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
Add-Type -AssemblyName System.Runtime.WindowsRuntime
[void][Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType=WindowsRuntime]
[void][Windows.Graphics.Imaging.BitmapDecoder, Windows.Foundation, ContentType=WindowsRuntime]
[void][Windows.Storage.StorageFile, Windows.Foundation, ContentType=WindowsRuntime]
$asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
function Await($op, $resType) {
    $t = $asTaskGeneric.MakeGenericMethod($resType).Invoke($null, @($op))
    $t.Wait()
    return $t.Result
}
$eng = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
if ($null -eq $eng) { exit 0 }
$file = Await ([Windows.Storage.StorageFile]::GetFileFromPathAsync($ImgPath)) ([Windows.Storage.StorageFile])
$stream = Await ($file.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
try {
    $dec = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
    $bmp = Await ($dec.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
    $res = Await ($eng.RecognizeAsync($bmp)) ([Windows.Media.Ocr.OcrResult])
    foreach ($line in $res.Lines) {
        $minX = 9999.0; $minY = 9999.0; $maxX = 0.0; $maxY = 0.0
        foreach ($w in $line.Words) {
            $r = $w.BoundingRect
            if ($r.X -lt $minX) { $minX = $r.X }
            if ($r.Y -lt $minY) { $minY = $r.Y }
            if (($r.X + $r.Width) -gt $maxX) { $maxX = $r.X + $r.Width }
            if (($r.Y + $r.Height) -gt $maxY) { $maxY = $r.Y + $r.Height }
        }
        Write-Output ('{0}|{1}|{2}' -f [int][math]::Round(($minX+$maxX)/2), [int][math]::Round(($minY+$maxY)/2), $line.Text)
    }
} finally {
    if ($stream) { $stream.Dispose() }
}
"""


def winrt_ocr_lines(bgr_img, roi=None, scale: float = 1.0, timeout: float = 6.0) -> list:
    """Runs silent built-in Windows WinRT OCR on a BGR frame/ROI and returns [(cx, cy, text), ...]."""
    if os.name != "nt" or bgr_img is None or getattr(bgr_img, "size", 0) == 0:
        return []
    ox, oy = 0, 0
    crop = bgr_img
    if roi is not None:
        h, w = bgr_img.shape[:2]
        x1 = max(0, min(w - 1, int(roi[0])))
        y1 = max(0, min(h - 1, int(roi[1])))
        x2 = max(x1 + 1, min(w, int(roi[2])))
        y2 = max(y1 + 1, min(h, int(roi[3])))
        crop = bgr_img[y1:y2, x1:x2]
        ox, oy = x1, y1
    eff_scale = max(0.5, float(scale))
    if eff_scale != 1.0:
        cw = max(8, int(round(crop.shape[1] * eff_scale)))
        ch = max(8, int(round(crop.shape[0] * eff_scale)))
        crop = cv2.resize(crop, (cw, ch), interpolation=cv2.INTER_CUBIC)
    ok_enc, enc_buf = cv2.imencode(".png", crop)
    if not ok_enc:
        return []
    tmp_img = None
    ps_path = os.path.join(tempfile.gettempdir(), "tl_ocr_v1.ps1")
    try:
        if not os.path.isfile(ps_path):
            with open(ps_path, "w", encoding="utf-8") as pf:
                pf.write(_WINRT_OCR_PS_SCRIPT)
        tf = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
        tmp_img = tf.name
        tf.write(enc_buf.tobytes())
        tf.close()
        proc = subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps_path, tmp_img],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=float(timeout),
            creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0,
        )
        lines = []
        for raw_ln in (proc.stdout or "").splitlines():
            parts = raw_ln.split("|", 2)
            if len(parts) != 3:
                continue
            try:
                lx = int(parts[0])
                ly = int(parts[1])
            except ValueError:
                continue
            txt = parts[2].strip()
            if txt:
                lines.append((ox + int(round(lx / eff_scale)), oy + int(round(ly / eff_scale)), txt))
        return lines
    except Exception:
        return []
    finally:
        if tmp_img and os.path.isfile(tmp_img):
            try:
                os.remove(tmp_img)
            except OSError:
                pass


def parse_mission_header_text(lines: list) -> tuple:
    """Extracts (clean_title, rank) from Select Team / Results / Difficulty OCR lines."""
    if not lines:
        return ("", "")
    candidates = [str(ln[2] if isinstance(ln, (tuple, list)) and len(ln) >= 3 else ln).strip() for ln in lines]
    joined = " ".join(c for c in candidates if c).strip()
    if not joined:
        return ("", "")
    # Strip trailing '*Recommended Range...' note present on Select Team header bar
    joined = re.split(r"\*?\s*recomm?end", joined, maxsplit=1, flags=re.IGNORECASE)[0].strip()
    m = re.search(r"(?:^|\s|(?<=[a-zA-Z]))([\[\(\|I1l4])\s*(SS|S|A|B|C)\s*([\]\)\|I1l])\s*$", joined)
    if m:
        rank = m.group(2).upper()
        title = joined[:m.start()].strip(" -:•|")
        return (title, rank)
    m2 = re.search(r"(?:^|\s)(SS|S|A|B|C)\s*([\]\)\|I1l])\s*$", joined)
    if m2:
        rank = m2.group(1).upper()
        title = joined[:m2.start()].strip(" -:•|")
        return (title, rank)
    return (joined.strip(" -:•|"), "")


def is_process_running(pid: int) -> bool:
    """Checks if a Windows/POSIX process ID is currently alive."""
    if not pid or pid <= 0:
        return False
    if os.name == "nt":
        try:
            PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
            handle = ctypes.windll.kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, int(pid))
            if not handle:
                return False
            exit_code = ctypes.c_ulong()
            ok = ctypes.windll.kernel32.GetExitCodeProcess(handle, ctypes.byref(exit_code))
            ctypes.windll.kernel32.CloseHandle(handle)
            return bool(ok and exit_code.value == 259)
        except Exception:
            return True
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def is_device_claimed_by_other(serial: str, current_pid: int = None) -> tuple:
    """Returns (is_claimed_by_other: bool, owner_pid: int)."""
    os.makedirs(LOCK_DIR, exist_ok=True)
    my_pid = current_pid or os.getpid()
    safe_serial = re.sub(r"[^a-zA-Z0-9_.-]", "_", str(serial))
    lock_path = os.path.join(LOCK_DIR, f"{safe_serial}.lock")
    if not os.path.isfile(lock_path):
        return False, 0
    try:
        with open(lock_path, "r", encoding="utf-8") as f:
            owner_pid = int(f.read().strip())
        if owner_pid == my_pid:
            return False, owner_pid
        if is_process_running(owner_pid):
            return True, owner_pid
        os.remove(lock_path)
    except Exception:
        pass
    return False, 0


def claim_device(serial: str, current_pid: int = None) -> bool:
    """Atomically claims an ADB endpoint lock for this PID."""
    os.makedirs(LOCK_DIR, exist_ok=True)
    my_pid = current_pid or os.getpid()
    safe_serial = re.sub(r"[^a-zA-Z0-9_.-]", "_", str(serial))
    lock_path = os.path.join(LOCK_DIR, f"{safe_serial}.lock")
    claimed, owner_pid = is_device_claimed_by_other(serial, my_pid)
    if claimed:
        return False
    try:
        if os.path.isfile(lock_path):
            with open(lock_path, "r", encoding="utf-8") as f:
                existing = int(f.read().strip())
            if existing == my_pid:
                return True
            if not is_process_running(existing):
                os.remove(lock_path)
            else:
                return False
    except Exception:
        pass
    try:
        fd = os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(str(my_pid))
        return True
    except FileExistsError:
        claimed_now, _ = is_device_claimed_by_other(serial, my_pid)
        return not claimed_now
    except Exception:
        return False


def release_device(serial: str, current_pid: int = None):
    """Releases a lock owned by the current PID."""
    if not serial:
        return
    my_pid = current_pid or os.getpid()
    safe_serial = re.sub(r"[^a-zA-Z0-9_.-]", "_", str(serial))
    lock_path = os.path.join(LOCK_DIR, f"{safe_serial}.lock")
    try:
        if os.path.isfile(lock_path):
            with open(lock_path, "r", encoding="utf-8") as f:
                owner = int(f.read().strip())
            if owner == my_pid:
                os.remove(lock_path)
    except Exception:
        pass


def count_active_butler_instances(current_pid: int = None) -> int:
    """Counts active terminal nodes with live PID locks."""
    if not os.path.isdir(LOCK_DIR):
        return 1
    active_pids = set()
    for fname in os.listdir(LOCK_DIR):
        if not fname.endswith(".lock"):
            continue
        fp = os.path.join(LOCK_DIR, fname)
        try:
            with open(fp, "r", encoding="utf-8") as f:
                pid = int(f.read().strip())
            if is_process_running(pid):
                active_pids.add(pid)
            else:
                os.remove(fp)
        except Exception:
            pass
    return max(1, len(active_pids))


def _cleanup_my_locks():
    if not os.path.isdir(LOCK_DIR):
        return
    my_pid = os.getpid()
    for fname in os.listdir(LOCK_DIR):
        if not fname.endswith(".lock"):
            continue
        fp = os.path.join(LOCK_DIR, fname)
        try:
            with open(fp, "r", encoding="utf-8") as f:
                if int(f.read().strip()) == my_pid:
                    os.remove(fp)
        except Exception:
            pass


atexit.register(_cleanup_my_locks)

NR_MAP_MATCH_THRESHOLD = 0.76
NR_MAP_OVERRULE_THRESHOLD = 0.89
NR_RETREAT_OPTIONS = [
    ("FULL CYCLE (N20 / FAULT)", 0),
    ("ABORT AT N06 (AFTER N05)", 6),
    ("ABORT AT N11 (AFTER N10)", 11),
    ("ABORT AT N16 (AFTER N15)", 16),
]

REFILL_OPTIONS = [
    ("NONE (WAIT REGEN)", "NONE"),
    ("CELL-T2 (+25 PWR)", "PILLS_2"),
    ("CELL-T3 (+50 PWR)", "PILLS_3"),
    ("CORE-CELL (FULL)", "PEARLS"),
    ("T2 -> CORE FALLBACK", "PILLS_2_FALLBACK"),
    ("T3 -> CORE FALLBACK", "PILLS_3_FALLBACK"),
]

DEPLETION_FALLBACK_OPTIONS = {
    "PILLS_3": [
        ("ALT TIER CELL", "SWITCH_PILL"),
        ("WAIT REGEN", "WAIT"),
        ("DEEP COOL-DOWN", "LONG_REST"),
        ("USE CORE-CELL", "PEARLS"),
        ("HALT EXEC", "STOP"),
    ],
    "PILLS_2": [
        ("ALT TIER CELL", "SWITCH_PILL"),
        ("WAIT REGEN", "WAIT"),
        ("DEEP COOL-DOWN", "LONG_REST"),
        ("USE CORE-CELL", "PEARLS"),
        ("HALT EXEC", "STOP"),
    ],
    "PEARLS": [
        ("WAIT REGEN", "WAIT"),
        ("DEEP COOL-DOWN", "LONG_REST"),
        ("HALT EXEC", "STOP"),
    ],
    "PILLS_2_FALLBACK": [
        ("WAIT REGEN", "WAIT"),
        ("DEEP COOL-DOWN", "LONG_REST"),
        ("HALT EXEC", "STOP"),
    ],
    "PILLS_3_FALLBACK": [
        ("WAIT REGEN", "WAIT"),
        ("DEEP COOL-DOWN", "LONG_REST"),
        ("HALT EXEC", "STOP"),
    ],
    "NONE": [
        ("WAIT REGEN", "WAIT"),
        ("DEEP COOL-DOWN", "LONG_REST"),
    ],
}

STANDARD_MISSION_DATA = {
    "MAT-R": [("S", 50), ("A", 20), ("B", 12), ("C", 6)],
    "MAT-S": [("A", 30), ("B", 12), ("C", 6)],
    "MAT-G": [("B", 20), ("C", 10)],
    "OP-I": [("S", 40), ("A", 30), ("B", 20)],
    "OP-E": [("A", 30), ("B", 20), ("C", 10)],
}

TRIAL_MISSION_DATA = [("A", 30), ("B", 20)]

STORY_DIFFICULTY_DATA = {
    "SUB-A": [("N", 20), ("H", 24)],
    "SUB-B": [("N", 26), ("H", 30)],
}

TRIAL_ELEMENT_CHOICES = ("AUTO", "ELEM-H", "ELEM-S", "ELEM-B", "ELEM-V", "ELEM-W")
TRIAL_ELEMENT_MAP = {
    "HEART (HIRUZEN)": "HEART",
    "SKILL (JIRAIYA)": "SKILL",
    "BODY (TSUNADE)": "BODY",
    "BRAVERY (MINATO)": "BRAVERY",
    "WISDOM (OROCHIMARU)": "WISDOM",
    "ELEM-H": "HEART",
    "ELEM-S": "SKILL",
    "ELEM-B": "BODY",
    "ELEM-V": "BRAVERY",
    "ELEM-W": "WISDOM",
    "HEART": "HEART",
    "SKILL": "SKILL",
    "BODY": "BODY",
    "BRAVERY": "BRAVERY",
    "WISDOM": "WISDOM",
}
TRIAL_ELEMENT_KEYWORDS = {
    "HEART": ("hiruzen", "liruzen", "emergency test", "discipline of the heart", "heart"),
    "SKILL": ("jiraiya", "training with jiraiya", "cultivation of skill", "skill"),
    "BODY": ("tsunade", "wager with tsunade", "application of the body", "body"),
    "BRAVERY": ("minato", "practice with minato", "demonstration of bravery", "bravery"),
    "WISDOM": ("orochimaru", "experiment", "accumulation of wisdom", "wisdom"),
}
TRIAL_ELEMENT_TEMPLATES = {
    "HEART": "templates/trial_elem_heart.png",
    "SKILL": "templates/trial_elem_skill.png",
    "BODY": "templates/trial_elem_body.png",
    "BRAVERY": "templates/trial_elem_bravery.png",
    "WISDOM": "templates/trial_elem_wisdom.png",
}
EM_TAB_COORDS = {
    "Weekly": (156, 292),
    "Impact": (360, 292),
    "Event": (564, 292),
}
EM_TAB_ROIS = {
    "Weekly": (75, 276, 240, 306),
    "Impact": (275, 276, 445, 306),
    "Event": (475, 276, 645, 306),
}
WEEKLY_MISSION_CATALOG = {
    "ramen_heart": {"template": "templates/weekly_ramen_heart.png", "keywords": ("heartwarming",)},
    "ramen_body": {"template": "templates/weekly_ramen_body.png", "keywords": ("energizing",)},
    "ramen_skill": {"template": "templates/weekly_ramen_skill.png", "keywords": ("skill-up", "skill up")},
    "ramen_bravery": {"template": "templates/weekly_ramen_bravery.png", "keywords": ("inspiring",)},
    "ramen_wisdom": {"template": "templates/weekly_ramen_wisdom.png", "keywords": ("brain food",)},
    "ramen_all": {"template": "templates/weekly_ramen_all.png", "keywords": ("all cups", "all cup")},
    "scroll_heart": {"template": "templates/weekly_scroll_heart.png", "keywords": ("heart scroll", "heart scrolls")},
    "scroll_skill": {"template": "templates/weekly_scroll_skill.png", "keywords": ("skill scroll", "skill scrolls")},
    "scroll_body": {"template": "templates/weekly_scroll_body.png", "keywords": ("body scroll", "body scrolls")},
    "scroll_bravery": {"template": "templates/weekly_scroll_bravery.png", "keywords": ("bravery scroll", "bravery scrolls")},
    "scroll_wisdom": {"template": "templates/weekly_scroll_wisdom.png", "keywords": ("wisdom scroll", "wisdom scrolls")},
    "scroll_all": {"template": "templates/weekly_scroll_all.png", "keywords": ("all scroll", "all scrolls")},
    "ryo": {"template": "templates/weekly_ryo.png", "keywords": ("rich quick", "getting rich", "ryo acquisition")},
}
_OCR_BOILERPLATE_WORDS = frozenset({
    "impact", "emergency", "chance", "get", "days", "day", "left", "half",
    "stamina", "usage", "complete", "perfect", "new", "select", "mission",
    "weekly", "event", "enhance", "awaken", "trial", "solo", "only",
})

PC_MAX_STAMINA = 10
PC_REGEN_SECONDS = 50 * 60
NR_REGEN_SECONDS = 20 * 60
PC_ONLY_RETRY_SECONDS = 50 * 60
MAX_PC_HOURLY = 40
MAX_PC_DAILY = 150
DEFAULT_MISSION_STAMINA = 50
COOLDOWN_SCREENSHOT_INTERVAL = 45.0
RAMEN_REWARD_REVEAL_X, RAMEN_REWARD_REVEAL_Y = 360, 1150
REWARD_POPUP_TAP_X, REWARD_POPUP_TAP_Y = 360, 880

NR_STRATEGY_FILE = os.path.join(BASE_DIR, "seq_matrix.json")
NR_TOGGLE_CHOICES = ("Keep", "ON", "OFF")
NR_TEAM_CHOICES = ("Keep", "Team 1", "Team 2", "Team 3")
NR_TIMING_CHOICES = ("Instant", "After 1st Unit", "After 2nd Unit")
NR_TIMING_DELAY_SEC = {
    "Instant": 0.0,
    "After 1st Unit": 1.25,
    "After 2nd Unit": 3.50,
}
NR_TOGGLE_DOT_OFFSETS = {
    "ninjutsu": (-16, 24),
    "secret": (-17, 29),
}


def is_nr_rule_active(entry) -> bool:
    if not isinstance(entry, dict):
        return False
    return (
        entry.get("team", "Keep") in ("Team 1", "Team 2", "Team 3")
        or entry.get("ninjutsu", "Keep") in ("ON", "OFF")
        or entry.get("secret", "Keep") in ("ON", "OFF")
    )


def load_nr_strategy() -> dict:
    """Loads per-node matrix rules (1..20) from seq_matrix.json."""
    default = {
        m: {"team": "Keep", "ninjutsu": "Keep", "secret": "Keep", "timing": "Instant"}
        for m in range(1, 21)
    }
    try:
        if os.path.exists(NR_STRATEGY_FILE):
            with open(NR_STRATEGY_FILE, "r", encoding="utf-8") as f:
                raw = json.load(f)
            if isinstance(raw, dict):
                for m in range(1, 21):
                    entry = raw.get(str(m)) or raw.get(m)
                    if isinstance(entry, dict):
                        tm = entry.get("team", "Keep")
                        nj = entry.get("ninjutsu", "Keep")
                        sc = entry.get("secret", "Keep")
                        ti = entry.get("timing", "Instant")
                        default[m] = {
                            "team": tm if tm in NR_TEAM_CHOICES else "Keep",
                            "ninjutsu": nj if nj in NR_TOGGLE_CHOICES else "Keep",
                            "secret": sc if sc in NR_TOGGLE_CHOICES else "Keep",
                            "timing": ti if ti in NR_TIMING_CHOICES else "Instant",
                        }
    except Exception:
        pass
    return default


def save_nr_strategy(strategy: dict):
    """Persists per-node matrix rules (1..20) to seq_matrix.json."""
    clean = {}
    for m in range(1, 21):
        entry = strategy.get(m) or strategy.get(str(m)) or {}
        tm = entry.get("team", "Keep")
        nj = entry.get("ninjutsu", "Keep")
        sc = entry.get("secret", "Keep")
        ti = entry.get("timing", "Instant")
        clean[str(m)] = {
            "team": tm if tm in NR_TEAM_CHOICES else "Keep",
            "ninjutsu": nj if nj in NR_TOGGLE_CHOICES else "Keep",
            "secret": sc if sc in NR_TOGGLE_CHOICES else "Keep",
            "timing": ti if ti in NR_TIMING_CHOICES else "Instant",
        }
    try:
        with open(NR_STRATEGY_FILE, "w", encoding="utf-8") as f:
            json.dump(clean, f, indent=2)
    except OSError:
        pass


HELPER_TAP_X, HELPER_TAP_Y = 351, 440
HELPER_CARD_YS = (445, 619, 793)
REFILL_PILLS_FALLBACK_X, REFILL_PILLS_FALLBACK_Y = 266, 883
REFILL_PEARLS_FALLBACK_X, REFILL_PEARLS_FALLBACK_Y = 454, 883
PILL_3STAR_FALLBACK_X, PILL_3STAR_FALLBACK_Y = 470, 800
PILL_USE_FALLBACK_X, PILL_USE_FALLBACK_Y = 509, 824
REFILL_CLOSE_FALLBACK_X, REFILL_CLOSE_FALLBACK_Y = 622, 360
CAROUSEL_X, CAROUSEL_Y = 75, 1000
CAROUSEL_SWIPE_START_X, CAROUSEL_SWIPE_START_Y = 540, 1000
CAROUSEL_SWIPE_END_X, CAROUSEL_SWIPE_END_Y = 180, 1000
MAX_ADB_RETRIES = 5
MAX_NAVIGATION_ATTEMPTS = 12
ADB_RETRY_DELAY = 3
MAX_LOG_LINES = 1500

ACTION_COOLDOWN = 0.55
TRANSITION_TIMEOUT = 12
STUCK_WARNING = 60
DAILY_RESET_TIMEOUT = 120

HOME_MENU_TEMPLATES = (
    "templates/menu_ninja_trial.png",
    "templates/menu_notice.png",
    "templates/menu_present.png",
)

TEMPLATE_ROI = {
    "templates/auto_off.png": (500, 0, 720, 120),
    "templates/auto_on.png": (400, 0, 720, 120),
    "templates/next_btn.png": (140, 1040, 580, 1280),
    "templates/ramen_start_mission.png": (110, 840, 610, 1240),
    "templates/no_teams_ok.png": (170, 520, 550, 940),
    "templates/mission_complete.png": (10, 360, 710, 920),
    "templates/story_results_header.png": (0, 0, 520, 140),
    "templates/nr_retreat_btn.png": (15, 850, 420, 1070),
    "templates/nr_premap_retreat_btn.png": (15, 870, 380, 1060),
    "templates/nr_retreat_yes.png": (310, 520, 670, 770),
    "templates/stamina_yes.png": (310, 520, 670, 800),
    "templates/stamina_no.png": (40, 500, 420, 920),
    "templates/ramen_stamina_no.png": (40, 500, 420, 920),
    "templates/nr_ninjutsu_btn.png": (0, 1060, 720, 1220),
    "templates/nr_secret_btn.png": (0, 1060, 720, 1220),
    "templates/nr_select_team.png": (150, 1215, 570, 1280),
    "templates/nav_summon_btn.png": (220, 1130, 380, 1280),
    "templates/nav_villages_btn.png": (0, 1130, 130, 1280),
    "templates/friend_summon_tab_edge.png": (0, 260, 720, 410),
    "templates/friend_summon_bulk_btn.png": (50, 960, 290, 1100),
    "templates/friend_summon_20k_btn.png": (180, 740, 540, 920),
    "templates/friend_summon_confirm_header.png": (20, 290, 700, 500),
    "templates/friend_summon_confirm_btn.png": (170, 810, 550, 990),
    "templates/friend_summon_results_header.png": (0, 165, 480, 275),
    "templates/friend_summon_results_done.png": (180, 970, 540, 1100),
    "templates/friend_summon_not_enough_fp.png": (130, 760, 590, 1000),
    "templates/title_screen_login.png": (0, 40, 560, 320),
    "templates/menu_ninja_trial.png": (555, 145, 720, 565),
    "templates/menu_notice.png": (555, 145, 720, 565),
    "templates/menu_present.png": (555, 145, 720, 565),
    "templates/present_take_all.png": (480, 250, 720, 380),
    "templates/present_no_presents.png": (150, 630, 570, 780),
    "templates/present_confirm_btn.png": (220, 800, 500, 970),
    "templates/present_take_all_popup.png": (200, 290, 520, 440),
    "templates/present_take_all_grey.png": (480, 250, 720, 380),
    "templates/summon_down_arrow.png": (280, 1000, 440, 1145),
    "templates/midnight_recovery/quicksave_prompt_context.png": (60, 490, 660, 700),
    "templates/midnight_recovery/quicksave_no.png": (110, 660, 370, 820),
    "templates/midnight_recovery/quicksave_delete_context.png": (60, 450, 660, 730),
    "templates/midnight_recovery/quicksave_delete_yes.png": (340, 700, 610, 850),
    "templates/comm_error_ok.png": (200, 560, 520, 860),
    "templates/restore_stamina_header.png": (40, 180, 680, 1080),
    "templates/restore_stamina_close.png": (480, 200, 715, 480),
    "templates/refill_pills_btn.png": (40, 350, 680, 1080),
    "templates/refill_pearls_btn.png": (40, 350, 680, 1080),
    "templates/pill_2star_btn.png": (40, 350, 680, 1080),
    "templates/pill_3star_btn.png": (40, 350, 680, 1080),
    "templates/pill_use_btn.png": (40, 350, 680, 1080),
    "templates/refill_confirm_btn.png": (40, 350, 680, 1080),
    "templates/stamina_restored_ok.png": (40, 350, 680, 1080),
    "templates/large_sphere_ok.png": (200, 500, 520, 900),
    "templates/stamina_restored_popup_ok.png": (200, 580, 520, 780),
    "templates/ramen_level_up_ok.png": (200, 580, 520, 780),
    "templates/stamina_restored_popup_text.png": (120, 400, 600, 620),
    "templates/nav_back_btn.png": (0, 1140, 140, 1275),
    "templates/select_helper.png": (70, 225, 705, 305),
    "templates/ready_btn.png": (150, 870, 715, 1060),
    "templates/menu_nr_btn.png": (40, 920, 680, 1140),
    "templates/menu_pc_btn.png": (40, 920, 680, 1140),
    "templates/challenge_btn.png": (150, 880, 570, 1080),
    "templates/depart_btn.png": (150, 880, 570, 1080),
    "templates/select_team_header.png": (130, 140, 580, 260),
    "templates/modal_close_btn.png": (200, 880, 520, 1040),
    "templates/story_select_mode_header.png": (100, 165, 540, 285),
    "templates/story_menu_header.png": (100, 100, 500, 250),
    "templates/story_sub_banner.png": (100, 340, 640, 480),
    "templates/story_new_badge_menu.png": (0, 200, 180, 1150),
    "templates/story_new_badge_sub.png": (0, 350, 180, 1000),
    "templates/story_complete_badge_menu.png": (10, 240, 150, 560),
    "templates/story_complete_badge.png": (10, 350, 150, 1000),
    "templates/story_play_style_header.png": (80, 120, 640, 260),
    "templates/story_solo_mission_btn.png": (20, 400, 400, 780),
    "templates/story_special_reward_title.png": (40, 90, 680, 620),
    "templates/story_special_reward_ok.png": (140, 480, 580, 1200),
    "templates/story_5pearls_title.png": (30, 130, 690, 480),
    "templates/story_5pearls_ok.png": (140, 520, 580, 1180),
    "templates/story_mission_complete_btn.png": (0, 1140, 280, 1275),
    "templates/story_next_mission_disabled.png": (440, 1140, 720, 1275),
    "templates/defeat_continue_title.png": (180, 280, 540, 450),
    "templates/defeat_continue_no.png": (60, 540, 360, 720),
    "templates/defeat_giveup_title.png": (180, 200, 540, 370),
    "templates/defeat_giveup_yes.png": (350, 580, 660, 760),
    "templates/no_stamina_pills_text.png": (150, 420, 570, 500),
    "templates/no_stamina_pills_title.png": (180, 320, 600, 430),
    "templates/menu_story_btn.png": (80, 910, 640, 1140),
    "templates/menu_trial_btn.png": (120, 910, 600, 1140),
    "templates/menu_emergency_mission.png": (40, 910, 680, 1140),
    "templates/trial_header.png": (110, 165, 500, 265),
    "templates/em_header.png": (110, 165, 610, 265),
    "templates/rank_tier_a.png": (70, 440, 240, 1100),
    "templates/rank_tier_b.png": (70, 440, 240, 1100),
    "templates/ramen_tier_s.png": (70, 440, 240, 1100),
    "templates/trial_elem_heart.png": (120, 260, 680, 1120),
    "templates/trial_elem_skill.png": (120, 260, 680, 1120),
    "templates/trial_elem_body.png": (120, 260, 680, 1120),
    "templates/trial_elem_bravery.png": (120, 260, 680, 1120),
    "templates/trial_elem_wisdom.png": (120, 260, 680, 1120),
    "templates/weekly_ramen_heart.png": (70, 320, 660, 1120),
    "templates/weekly_ramen_body.png": (70, 320, 660, 1120),
    "templates/weekly_ramen_skill.png": (70, 320, 660, 1120),
    "templates/weekly_ramen_bravery.png": (70, 320, 660, 1120),
    "templates/weekly_ramen_wisdom.png": (70, 320, 660, 1120),
    "templates/weekly_ramen_all.png": (70, 320, 660, 1120),
    "templates/weekly_scroll_heart.png": (70, 320, 660, 1120),
    "templates/weekly_scroll_skill.png": (70, 320, 660, 1120),
    "templates/weekly_scroll_body.png": (70, 320, 660, 1120),
    "templates/weekly_scroll_bravery.png": (70, 320, 660, 1120),
    "templates/weekly_scroll_wisdom.png": (70, 320, 660, 1120),
    "templates/weekly_scroll_all.png": (70, 320, 660, 1120),
    "templates/weekly_ryo.png": (70, 320, 660, 1120),
}

# ------------------------ ACTION INVENTORY ----------------------
SHARED_ACTIONS = [
    ("templates/auto_off.png", "Enable Auto-Battle", 0.90),
    ("templates/next_btn.png", "Post-Battle Next", 0.78),
]

NINJA_ROAD_ACTIONS = SHARED_ACTIONS + [
    ("templates/no_teams_ok.png", "Team Wiped - Dismiss Pop-up", 0.85),
    ("templates/mission_complete.png", "Mission Complete Banner", 0.85),
    ("templates/ready_btn.png", "Map Ready!!", 0.74),
    ("templates/depart_btn.png", "Confirm Depart", 0.80),
    ("templates/ramen_start_mission.png", "Start Ninja Road Run", 0.72),
    ("templates/challenge_btn.png", "Start Ninja Road Run", 0.74),
]

PHANTOM_CASTLE_ACTIONS = [
    ("templates/pc_victory.png", "PC Victory Banner", 0.83),
] + SHARED_ACTIONS + [
    ("templates/stamina_no.png", "PC Out of Stamina - Decline Refill", 0.78),
    ("templates/ramen_stamina_no.png", "PC Out of Stamina - Decline Refill", 0.78),
    ("templates/pc_runs_limit_ok.png", "PC Runs Limit Popup OK", 0.88),
    ("templates/pc_reward_ok.png", "PC Post-Fight Reward OK", 0.85),
    ("templates/pc_start_btn.png", "PC Start Battle", 0.85),
    ("templates/pc_opponent.png", "PC Select Opponent", 0.85),
]

MISSION_TEMPLATES = [
    ("templates/ramen_start_mission.png", "Mission Start Button", 0.72),
    ("templates/mission_complete.png", "Mission Complete Banner (shared)", 0.85),
    ("templates/stamina_restored_popup_ok.png", "Stamina Restored Popup OK", 0.62),
    ("templates/ramen_level_up_ok.png", "Mission Level Up Popup OK", 0.62),
    ("templates/stamina_restored_popup_text.png", "Stamina Restored Popup Text", 0.65),
    ("templates/next_btn.png", "Post-Mission Next (shared)", 0.78),
    ("templates/ramen_retry.png", "Mission Retry Button", 0.78),
]

STORY_TEMPLATES = [
    ("templates/story_new_badge_menu.png", "Story New Stage Badge", 0.75),
    ("templates/story_new_badge_sub.png", "Story New Mission Badge", 0.75),
    ("templates/story_complete_badge_menu.png", "Story Complete Stage Badge", 0.75),
    ("templates/story_complete_badge.png", "Story Complete Mission Badge", 0.75),
    ("templates/story_sub_banner.png", "Story Inside Stage Banner", 0.78),
    ("templates/story_menu_header.png", "Story Stage Select Header", 0.78),
    ("templates/story_play_style_header.png", "Select Play Style Header", 0.78),
    ("templates/story_solo_mission_btn.png", "Solo Mission Button", 0.78),
    ("templates/story_special_reward_title.png", "Special Reward Title", 0.78),
    ("templates/story_special_reward_ok.png", "Special Reward OK Button", 0.75),
    ("templates/story_5pearls_title.png", "5 Pearls Reward Title", 0.78),
    ("templates/story_5pearls_ok.png", "5 Pearls Reward OK Button", 0.75),
    ("templates/story_mission_complete_btn.png", "Story Mission Complete Button", 0.75),
    ("templates/story_next_mission_disabled.png", "Story Next Mission Disabled", 0.85),
    ("templates/defeat_continue_title.png", "Defeat Continue Title", 0.78),
    ("templates/defeat_continue_no.png", "Defeat Continue Decline Button", 0.75),
    ("templates/defeat_giveup_title.png", "Defeat Give Up Title", 0.78),
    ("templates/defeat_giveup_yes.png", "Defeat Give Up Confirm Button", 0.75),
    ("templates/story_results_header.png", "Story Results Header", 0.72),
    ("templates/select_team_header.png", "Select Team Header", 0.72),
]

STAMINA_REFILL_TEMPLATES = [
    "templates/restore_stamina_header.png",
    "templates/restore_stamina_close.png",
    "templates/refill_pills_btn.png",
    "templates/refill_pearls_btn.png",
    "templates/pill_2star_btn.png",
    "templates/pill_3star_btn.png",
    "templates/pill_use_btn.png",
    "templates/refill_confirm_btn.png",
    "templates/stamina_restored_ok.png",
    "templates/large_sphere_ok.png",
]

MULTI_SCALE_TEMPLATES = set(STAMINA_REFILL_TEMPLATES) | {
    "templates/select_helper.png",
    "templates/nav_summon_btn.png",
    "templates/nr_select_team.png",
    "templates/nav_villages_btn.png",
    "templates/present_take_all.png",
    "templates/present_no_presents.png",
    "templates/menu_present.png",
    "templates/present_confirm_btn.png",
    "templates/present_take_all_popup.png",
    "templates/summon_down_arrow.png",
    "templates/friend_summon_tab_edge.png",
    "templates/friend_summon_bulk_btn.png",
    "templates/friend_summon_20k_btn.png",
    "templates/friend_summon_confirm_header.png",
    "templates/friend_summon_confirm_btn.png",
    "templates/friend_summon_results_header.png",
    "templates/friend_summon_results_done.png",
    "templates/friend_summon_not_enough_fp.png",
    "templates/menu_nr_btn.png",
    "templates/menu_pc_btn.png",
    "templates/challenge_btn.png",
    "templates/depart_btn.png",
    "templates/ramen_start_mission.png",
    "templates/next_btn.png",
    "templates/story_new_badge_menu.png",
    "templates/story_new_badge_sub.png",
    "templates/story_complete_badge_menu.png",
    "templates/story_complete_badge.png",
    "templates/story_solo_mission_btn.png",
    "templates/story_mission_complete_btn.png",
    "templates/story_5pearls_title.png",
    "templates/story_5pearls_ok.png",
    "templates/story_special_reward_title.png",
    "templates/story_special_reward_ok.png",
    "templates/nr_premap_retreat_btn.png",
    "templates/defeat_continue_no.png",
    "templates/defeat_giveup_yes.png",
    "templates/stamina_no.png",
    "templates/ramen_stamina_no.png",
    "templates/comm_error_ok.png",
}

OPTIONAL_MISSION_TEMPLATES = [
    "templates/select_helper.png",
    "templates/stamina_yes.png",
    "templates/stamina_no.png",
    "templates/ramen_stamina_no.png",
    "templates/stamina_restored_ok.png",
    "templates/stamina_restored_popup_ok.png",
    "templates/ramen_level_up_ok.png",
    "templates/stamina_restored_popup_text.png",
    "templates/trial_missions_banner.png",
    "templates/trial_mission_entry.png",
    "templates/select_team_header.png",
    "templates/modal_close_btn.png",
    "templates/no_stamina_pills_text.png",
    "templates/no_stamina_pills_title.png",
    "templates/nr_premap_retreat_btn.png",
    "templates/menu_story_btn.png",
    "templates/menu_trial_btn.png",
    "templates/trial_header.png",
    "templates/em_header.png",
    "templates/rank_tier_a.png",
    "templates/rank_tier_b.png",
    "templates/ramen_tier_s.png",
    "templates/trial_elem_heart.png",
    "templates/trial_elem_skill.png",
    "templates/trial_elem_body.png",
    "templates/trial_elem_bravery.png",
    "templates/trial_elem_wisdom.png",
    "templates/weekly_ramen_heart.png",
    "templates/weekly_ramen_body.png",
    "templates/weekly_ramen_skill.png",
    "templates/weekly_ramen_bravery.png",
    "templates/weekly_ramen_wisdom.png",
    "templates/weekly_ramen_all.png",
    "templates/weekly_scroll_heart.png",
    "templates/weekly_scroll_skill.png",
    "templates/weekly_scroll_body.png",
    "templates/weekly_scroll_bravery.png",
    "templates/weekly_scroll_wisdom.png",
    "templates/weekly_scroll_all.png",
    "templates/weekly_ryo.png",
] + [p for p, _, _ in STORY_TEMPLATES]

DAILY_RESET_TEMPLATES = [
    "templates/midnight_recovery/warning.png",
    "templates/midnight_recovery/title_screen.png",
    "templates/midnight_recovery/data_update_context.png",
    "templates/midnight_recovery/data_update.png",
    "templates/midnight_recovery/login_bonus_context.png",
    "templates/midnight_recovery/login_bonus.png",
    "templates/midnight_recovery/news_context.png",
    "templates/midnight_recovery/news.png",
    "templates/midnight_recovery/quicksave_prompt_context.png",
    "templates/midnight_recovery/quicksave_no.png",
    "templates/midnight_recovery/quicksave_delete_context.png",
    "templates/midnight_recovery/quicksave_delete_yes.png",
]

HOW_TO_USE_SECTIONS = [
    (
        "01 // TARGET ENVIRONMENT & TRANSPORT SETUP",
        [
            "DISPLAY SPEC: Configure target VM viewport to 720x1280 portrait at 240-320 DPI.",
            "TRANSPORT BRIDGE: Enable ADB debugging in VM settings, then select your exact VM instance from the header dropdown (or leave on Auto).",
            "ATTACH: Launch target runtime on any screen state and trigger EXECUTE.",
        ],
    ),
    (
        "02 // EXECUTION PROTOCOLS & WORKLOAD TIERS",
        [
            "SEQ-20 + TOWER (DUAL): Primary loop runs 20-node sequence cycles and switches to Tower Ops whenever stamina charges are ready (with Cycle Guard 01:00-07:00 night pause & 30m-150m variable return pacing).",
            "SEQ-20 LOOP ONLY / TOWER OPS ONLY: Dedicated single-track execution for 20-node sequences or Tower Ops.",
            "CALIBRATION NODE (TRIAL): Select Tier A or B to lock exact recharge wait timing; selects top support unit and loops.",
            "SUPPLY NODE (STANDARD): Select resource class (MAT-R / MAT-S / MAT-G / OP-I / OP-E) and tier so cooldown timers match node cost.",
        ],
    ),
    (
        "03 // ABORT GATE & SEQ-MATRIX",
        [
            "ABORT GATE: Configure FULL CYCLE (N20 / FAULT) or early exit triggers at N06, N11, or N16 for rapid token accumulation.",
            "SEQ MATRIX: Configure per-node UNIT switches (SET-1/2/3) and ACT-A / ACT-B states (ON/OFF).",
            "HOT ATTACH: Pausing/resuming on any N01-N20 node re-locks immediately via high-confidence OCR match.",
        ],
    ),
    (
        "04 // PWR RECHARGE CELLS & TIMERS",
        [
            "0.5x PWR: Halves node resource cost display and regeneration countdowns across SEQ-20 (10m vs 20m) and SUPPLY/CALIBRATION nodes.",
            "RECHARGE: Choose NONE, CELL-T2 (+25), CELL-T3 (+50), CORE-CELL (Full), or fallback chains up to MAX quota (or UNLIM with depletion fallback).",
        ],
    ),
    (
        "05 // WATCHDOG RECOVERY & HOTKEYS",
        [
            "00:00 UTC SYNC: Automatically handles daily reset handshakes, binary patch confirms, inbox sweeps, and mode restoration.",
            "F3 (HOLD): Freezes/resumes active loop and pauses uptime clock.",
            "F4 (DRAIN): Completes the active cycle cleanly, halts, and writes the terminal audit summary.",
            "SYNC / COPY / CLS: Check anon12311/iykyk Releases for binary updates, copy stdout, or flush terminal buffer.",
        ],
    ),
    (
        "06 // MULTI-NODE ISOLATION (UP TO 3 TERMINALS)",
        [
            "INSTANCE PINNING: Select distinct VM endpoints in the top header; iykyk never falls back to another running VM when pinned.",
            "LOCK ISOLATION: Timer files, quota caps, and lock handles are stored independently per endpoint serial.",
            "STABILITY TIP: Cap multi-instance VMs at 30 FPS with 2 cores / 2 GB RAM per VM to prevent memory pressure.",
        ],
    ),
]


# ==============================================================================
# OPERATOR IDENTITY & REMOTE SECURITY MANAGER
# ==============================================================================
class UserIdentity:
    """Manages persistent machine auth key (BB-XXXX-XXXX) and hardware signature."""
    _FILE_NAME = ".user_identity"

    @classmethod
    def _stable_machine_seed(cls) -> str:
        guid = ""
        if os.name == "nt" and winreg is not None:
            try:
                access = winreg.KEY_READ | getattr(winreg, "KEY_WOW64_64KEY", 0)
                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Cryptography", 0, access) as k:
                    val, _ = winreg.QueryValueEx(k, "MachineGuid")
                    if val:
                        guid = str(val).strip().lower()
            except Exception:
                guid = ""
        elif sys.platform == "darwin":
            id_file = os.path.join(os.path.expanduser("~"), ".iykyk_mac_id")
            try:
                if os.path.isfile(id_file):
                    with open(id_file, "r", encoding="utf-8") as f:
                        saved = f.read().strip().lower()
                    if saved:
                        return saved
            except Exception:
                pass
            try:
                out = subprocess.check_output(
                    ["/usr/sbin/ioreg", "-rd1", "-c", "IOPlatformExpertDevice"],
                    text=True,
                    stderr=subprocess.DEVNULL,
                    timeout=5.0,
                )
                m = re.search(r'"IOPlatformUUID"\s*=\s*"([^"]+)"', out)
                if m:
                    guid = m.group(1).strip().lower()
            except Exception:
                guid = ""
            if not guid:
                try:
                    out = subprocess.check_output(
                        ["/usr/sbin/system_profiler", "SPHardwareDataType"],
                        text=True,
                        stderr=subprocess.DEVNULL,
                        timeout=8.0,
                    )
                    m = re.search(r"Hardware UUID:\s*([0-9A-Fa-f-]+)", out)
                    if m:
                        guid = m.group(1).strip().lower()
                except Exception:
                    guid = ""
            user = (os.environ.get("USERNAME") or os.environ.get("USER") or "").strip().lower()
            seed = f"{guid}_{user}" if guid else f"{platform.node().strip().lower()}_{user}_{uuid.getnode()}"
            try:
                with open(id_file, "w", encoding="utf-8") as f:
                    f.write(seed)
            except Exception:
                pass
            return seed
        user = (os.environ.get("USERNAME") or os.environ.get("USER") or "").strip().lower()
        if guid:
            return f"{guid}_{user}"
        return f"{platform.node().strip().lower()}_{user}_{uuid.getnode()}"

    @classmethod
    def get_machine_key(cls) -> str:
        try:
            h = hashlib.sha256(cls._stable_machine_seed().encode("utf-8")).hexdigest()[:8].upper()
            return f"BB-{h[:4]}-{h[4:8]}"
        except Exception:
            return "BB-UNKNOWN-00"

    @classmethod
    def get_legacy_machine_key(cls) -> str:
        try:
            raw = f"{uuid.getnode()}_{platform.node()}_{os.environ.get('USERNAME') or os.environ.get('USER') or ''}"
            h = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:8].upper()
            return f"BB-{h[:4]}-{h[4:8]}"
        except Exception:
            return ""

    SAFE_TAG_ALPHABET = "2346789ABCDEFGHJKMNPQRTUVWXYZ"

    @classmethod
    def get_hardware_id(cls) -> str:
        try:
            h = hashlib.sha256(cls._stable_machine_seed().encode("utf-8")).hexdigest()[:12].upper()
            return f"{h[:4]}-{h[4:8]}-{h[8:12]}"
        except Exception:
            return "HWID-UNKNOWN-00"

    @classmethod
    def get_visual_tag(cls, machine_key: str = "", hwid: str = "") -> str:
        """Returns a deterministic camera-legible 6-char identifier (XXX-XXX) for telemetry/watermarks."""
        try:
            mk = str(machine_key or cls.get_machine_key()).strip().upper()
            hw = str(hwid or cls.get_hardware_id()).strip().upper()
            digest = hashlib.sha256(f"termlink-rev-v1|{mk}|{hw}".encode("utf-8")).digest()
            alpha = cls.SAFE_TAG_ALPHABET
            chars = "".join(alpha[digest[i] % len(alpha)] for i in range(6))
            return f"{chars[:3]}-{chars[3:6]}"
        except Exception:
            return "4K9-M2P"

    @classmethod
    def get_identity_path(cls) -> str:
        return os.path.join(BASE_DIR, cls._FILE_NAME)

    @classmethod
    def load(cls):
        hwid = cls.get_hardware_id()
        p = cls.get_identity_path()
        if os.path.exists(p):
            try:
                with open(p, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    user = data.get("discord_username")
                    if user and str(user).strip():
                        return str(user).strip(), hwid
            except Exception:
                pass
        return None, hwid

    @classmethod
    def save(cls, discord_username: str):
        hwid = cls.get_hardware_id()
        p = cls.get_identity_path()
        try:
            with open(p, "w", encoding="utf-8") as f:
                json.dump({
                    "discord_username": discord_username.strip(),
                    "hwid": hwid,
                    "registered_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
                }, f, indent=2)
        except Exception:
            pass


class DiscordTelemetry:
    """Sends, live-updates, and auto-deletes opaque terminal telemetry cards on the admin Discord webhook."""

    _lock = threading.Lock()
    _active_msg_id = None
    _active_webhook_base = ""
    _session_start_unix = 0

    @staticmethod
    def _telemetry_record_path(pid: int = None) -> str:
        p = int(pid if pid is not None else os.getpid())
        return os.path.join(LOCK_DIR, f"telemetry_{p}.json")

    @staticmethod
    def _build_webhook_urls(webhook_url: str, msg_id: str = None):
        from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode
        parts = urlsplit(str(webhook_url).strip())
        q = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True) if k.lower() != "wait"]
        if msg_id:
            base_path = parts.path.rstrip("/") + f"/messages/{msg_id}"
            return urlunsplit((parts.scheme, parts.netloc, base_path, urlencode(q), ""))
        q.append(("wait", "true"))
        return urlunsplit((parts.scheme, parts.netloc, parts.path.rstrip("/"), urlencode(q), ""))

    @classmethod
    def _save_active_record(cls, webhook_url: str, msg_id: str):
        try:
            os.makedirs(LOCK_DIR, exist_ok=True)
            with open(cls._telemetry_record_path(), "w", encoding="utf-8") as f:
                json.dump({"webhook_url": webhook_url, "msg_id": msg_id, "pid": os.getpid()}, f)
        except Exception:
            pass

    @classmethod
    def _remove_active_record(cls, pid: int = None):
        try:
            rp = cls._telemetry_record_path(pid)
            if os.path.exists(rp):
                os.remove(rp)
        except Exception:
            pass

    @classmethod
    def _delete_message_http(cls, webhook_url: str, msg_id: str, timeout: float = 2.5):
        if not webhook_url or not msg_id:
            return
        try:
            del_url = cls._build_webhook_urls(webhook_url, msg_id=msg_id)
            req = urllib.request.Request(
                del_url,
                headers={"User-Agent": f"iykyk/{CURRENT_VERSION}"},
                method="DELETE",
            )
            with open_url_safe(req, timeout=timeout):
                pass
        except urllib.error.HTTPError as he:
            if he.code != 404:
                pass
        except Exception:
            pass

    @classmethod
    def cleanup_stale_messages(cls):
        try:
            if not os.path.isdir(LOCK_DIR):
                return
            my_pid = os.getpid()
            for fname in os.listdir(LOCK_DIR):
                if not (fname.startswith("telemetry_") and fname.endswith(".json")):
                    continue
                fp = os.path.join(LOCK_DIR, fname)
                try:
                    with open(fp, "r", encoding="utf-8") as f:
                        rec = json.load(f)
                    pid = int(rec.get("pid", 0))
                    if pid == my_pid:
                        continue
                    if pid > 0 and is_process_running(pid):
                        continue
                    cls._delete_message_http(rec.get("webhook_url", ""), rec.get("msg_id", ""), timeout=2.5)
                    os.remove(fp)
                except Exception:
                    try:
                        os.remove(fp)
                    except Exception:
                        pass
        except Exception:
            pass

    @classmethod
    def delete_live_status(cls, sync: bool = True):
        def _worker():
            with cls._lock:
                try:
                    wurl = cls._active_webhook_base
                    mid = cls._active_msg_id
                    if (not wurl or not mid) and os.path.exists(cls._telemetry_record_path()):
                        try:
                            with open(cls._telemetry_record_path(), "r", encoding="utf-8") as f:
                                rec = json.load(f)
                            wurl = wurl or str(rec.get("webhook_url", ""))
                            mid = mid or str(rec.get("msg_id", ""))
                        except Exception:
                            pass
                    if wurl and mid:
                        cls._delete_message_http(wurl, mid, timeout=2.5 if sync else 4.0)
                    cls._active_msg_id = None
                    cls._active_webhook_base = ""
                    cls._remove_active_record()
                except Exception:
                    pass

        if sync:
            _worker()
        else:
            threading.Thread(target=_worker, daemon=True).start()

    @classmethod
    def _build_embed_payload(cls, discord_user: str, hwid: str, edition: str, signal: str, mode: str,
                             uptime_sec: float = 0.0, mode_uptime_sec: float = 0.0, cooldown_sec: float = 0.0,
                             start_unix: int = 0, stats_summary: str = "", color: int = 1834812,
                             key_label: str = "", node_tag: str = "",
                             in_cooldown: bool = False, guard_info: str = "", recent_logs: str = ""):
        pc_base = f"{os.environ.get('USERNAME') or os.environ.get('USER') or 'Unknown'}@{platform.node()}"
        eff_label = str(key_label or "").strip() or RemoteSecurityManager.get_key_label(
            discord_user, UserIdentity.get_legacy_machine_key()
        )
        host_display = f"{pc_base} ({eff_label})" if eff_label else pc_base
        eff_tag = str(node_tag or "").strip() or UserIdentity.get_visual_tag(discord_user, hwid)

        def _fmt_u(secs: float) -> str:
            u_sec = max(0, int(secs))
            uh, urem = divmod(u_sec, 3600)
            um, us = divmod(urem, 60)
            return f"{uh:02d}h {um:02d}m {us:02d}s"

        total_uptime_str = _fmt_u(uptime_sec)
        mode_uptime_str = _fmt_u(mode_uptime_sec)
        cooldown_str = _fmt_u(cooldown_sec)
        cooldown_display = f"{cooldown_str} (IN COOLDOWN)" if in_cooldown else cooldown_str
        status_display = "IN COOLDOWN" if in_cooldown else signal
        ts = int(start_unix or time.time())
        fields = [
            {"name": "Operator Key", "value": f"**{discord_user}**", "inline": True},
            {"name": "Host", "value": f"`{host_display}`", "inline": True},
            {"name": "Visual Tag", "value": f"**`{eff_tag}`**", "inline": True},
            {"name": "Status", "value": f"**{status_display}**", "inline": True},
            {"name": "Mode", "value": f"`{mode}`", "inline": False},
            {"name": "Build", "value": f"`{edition}`", "inline": True},
            {"name": "Total Uptime", "value": f"`{total_uptime_str}`", "inline": True},
            {"name": "Mode Uptime", "value": f"`{mode_uptime_str}`", "inline": True},
            {"name": "Cooldown", "value": f"`{cooldown_display}`", "inline": True},
            {"name": "Started", "value": f"<t:{ts}:R> (<t:{ts}:t>)", "inline": True},
            {"name": "HWID", "value": f"`{hwid}`", "inline": False},
        ]
        if guard_info:
            fields.append({"name": "Guard", "value": f"`{str(guard_info)[:140]}`", "inline": False})
        if stats_summary:
            fields.append({"name": "Telemetry", "value": f"`{stats_summary}`", "inline": False})
        if recent_logs:
            safe_logs = str(recent_logs).replace("```", "'''")[-950:]
            fields.append({"name": "Recent Logs (Last 5)", "value": f"```txt\n{safe_logs}\n```", "inline": False})
        return {
            "username": "iykyk // TERMLINK",
            "embeds": [
                {
                    "title": "📡 TERMLINK Live Node",
                    "color": int(color),
                    "fields": fields,
                    "footer": {"text": f"iykyk v{CURRENT_VERSION} // TERMLINK"},
                    "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                }
            ],
        }

    @classmethod
    def upsert_live_status(cls, webhook_url: str, discord_user: str, hwid: str, edition: str,
                           signal: str = "STANDBY", mode: str = "STANDBY", uptime_sec: float = 0.0,
                           mode_uptime_sec: float = 0.0, cooldown_sec: float = 0.0, start_unix: int = 0,
                           stats_summary: str = "", color: int = 1834812, start_new: bool = False,
                           sync: bool = False, key_label: str = "", node_tag: str = "",
                           in_cooldown: bool = False, guard_info: str = "", recent_logs: str = ""):
        if not webhook_url or not str(webhook_url).startswith("http"):
            return

        def _worker():
            with cls._lock:
                try:
                    wurl = str(webhook_url).strip()
                    if start_new:
                        cls.cleanup_stale_messages()
                    if start_new or cls._active_webhook_base != wurl or not cls._session_start_unix:
                        cls._session_start_unix = int(start_unix or time.time())
                    elif start_unix:
                        cls._session_start_unix = int(start_unix)
                    if start_new or cls._active_webhook_base != wurl:
                        cls._active_msg_id = None
                        cls._active_webhook_base = wurl

                    payload = cls._build_embed_payload(
                        discord_user, hwid, edition, signal, mode,
                        uptime_sec=uptime_sec,
                        mode_uptime_sec=mode_uptime_sec,
                        cooldown_sec=cooldown_sec,
                        start_unix=cls._session_start_unix,
                        stats_summary=stats_summary,
                        color=color,
                        key_label=key_label,
                        node_tag=node_tag,
                        in_cooldown=in_cooldown,
                        guard_info=guard_info,
                        recent_logs=recent_logs,
                    )
                    data = json.dumps(payload).encode("utf-8")
                    headers = {
                        "User-Agent": f"iykyk/{CURRENT_VERSION}",
                        "Content-Type": "application/json",
                    }
                    timeout = 2.5 if sync else 5.0

                    if cls._active_msg_id:
                        patch_url = cls._build_webhook_urls(wurl, msg_id=cls._active_msg_id)
                        req = urllib.request.Request(patch_url, data=data, headers=headers, method="PATCH")
                        try:
                            with open_url_safe(req, timeout=timeout):
                                return
                        except urllib.error.HTTPError as he:
                            if he.code == 404:
                                cls._active_msg_id = None
                            else:
                                return
                        except Exception:
                            return

                    post_url = cls._build_webhook_urls(wurl, msg_id=None)
                    req = urllib.request.Request(post_url, data=data, headers=headers, method="POST")
                    with open_url_safe(req, timeout=timeout) as resp:
                        raw = resp.read().decode("utf-8", errors="ignore")
                        if raw:
                            parsed = json.loads(raw)
                            if isinstance(parsed, dict) and parsed.get("id"):
                                cls._active_msg_id = str(parsed["id"])
                                cls._save_active_record(wurl, cls._active_msg_id)
                except Exception:
                    pass

        if sync:
            _worker()
        else:
            threading.Thread(target=_worker, daemon=True).start()

    @classmethod
    def send_activity(cls, webhook_url: str, discord_user: str, hwid: str, edition: str, action: str = "Online", mode: str = "N/A"):
        cls.upsert_live_status(
            webhook_url, discord_user, hwid, edition,
            signal=action, mode=mode, start_new=(action == "Node Unlocked"),
            node_tag=UserIdentity.get_visual_tag(discord_user, hwid),
        )

    _last_ping_sig = ""
    _last_ping_mono = 0.0

    @classmethod
    def send_user_ping(cls, webhook_url: str, user_id: str, title: str, reason: str,
                       mode: str = "", hwid: str = "", key_label: str = "", node_tag: str = "",
                       color: int = 0xFFB833, sync: bool = False):
        wurl = str(webhook_url or "").strip()
        uid = str(user_id or "").strip()
        if not wurl.startswith("http") or not uid.isdigit():
            return
        sig = f"{uid}:{title}:{reason}"
        now_m = time.monotonic()
        if sig == cls._last_ping_sig and (now_m - cls._last_ping_mono) < 90.0:
            return
        cls._last_ping_sig = sig
        cls._last_ping_mono = now_m

        def _worker():
            try:
                fields = [
                    {"name": "Reason", "value": f"`{reason or title}`", "inline": False},
                    {"name": "Mode", "value": f"`{mode or 'N/A'}`", "inline": True},
                ]
                payload = {
                    "username": "iykyk // ALERTS",
                    "content": f"<@{uid}> ⚠️ **{title}**",
                    "allowed_mentions": {"parse": [], "users": [uid]},
                    "embeds": [
                        {
                            "title": f"🔔 {title}",
                            "color": int(color),
                            "fields": fields,
                            "footer": {"text": f"iykyk v{CURRENT_VERSION} // USER ALERT"},
                            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                        }
                    ],
                }
                data = json.dumps(payload).encode("utf-8")
                headers = {
                    "User-Agent": f"iykyk/{CURRENT_VERSION}",
                    "Content-Type": "application/json",
                }
                req = urllib.request.Request(cls._build_webhook_urls(wurl, msg_id=None), data=data, headers=headers, method="POST")
                with open_url_safe(req, timeout=3.0 if sync else 5.0):
                    pass
            except Exception:
                pass

        if sync:
            _worker()
        else:
            threading.Thread(target=_worker, daemon=True).start()


class PublicNetworkTelemetry:
    """Single-message public Discord telemetry aggregating active nodes & cumulative uptime."""
    ZW_ALPHABET = ("\u200b", "\u200c", "\u200d", "\u2060")
    ZW_INDEX = {ch: i for i, ch in enumerate(ZW_ALPHABET)}
    STALE_NODE_SEC = 210
    MAX_STORED_NODES = 80

    _net_lock = threading.Lock()
    _delta_lock = threading.Lock()
    _node_id_bytes = None
    _pending_delta_sec = 0.0
    _session_uptime_sec = 0.0
    _created_msg_id = None
    _last_webhook_url = ""
    _last_msg_id = ""
    _last_users_mult = 1.0
    _last_uptime_mult = 1.0
    _last_offset_sec = 0.0
    _active_joined = False
    _left = False

    @classmethod
    def _get_node_id_bytes(cls) -> bytes:
        if cls._node_id_bytes is None:
            seed = f"{UserIdentity.get_machine_key()}:{UserIdentity.get_hardware_id()}:{os.getpid()}:{time.time_ns()}"
            cls._node_id_bytes = hashlib.sha1(seed.encode("utf-8", errors="ignore")).digest()[:3]
        return cls._node_id_bytes

    @staticmethod
    def _build_webhook_base(webhook_url: str) -> str:
        return (webhook_url or "").strip().split("?", 1)[0].rstrip("/")

    @staticmethod
    def _parse_server_unix(headers) -> int:
        try:
            date_hdr = headers.get("Date") if headers is not None else None
            if date_hdr:
                dt = email.utils.parsedate_to_datetime(date_hdr)
                if dt is not None:
                    return int(dt.timestamp())
        except Exception:
            pass
        return int(time.time())

    @classmethod
    def _encode_hidden_state(cls, total_sec: int, nodes: dict) -> str:
        valid_items = []
        for nid, val in (nodes or {}).items():
            if not isinstance(nid, (bytes, bytearray)) or len(nid) != 3:
                continue
            if isinstance(val, (tuple, list)) and len(val) >= 2:
                ts_i = max(0, int(val[0])) & 0xFFFFFFFF
                up_i = max(0, min(0xFFFFFFFF, int(val[1])))
            else:
                ts_i = max(0, int(val)) & 0xFFFFFFFF
                up_i = 0
            valid_items.append((bytes(nid), ts_i, up_i))
        valid_items.sort(key=lambda trio: trio[1], reverse=True)
        items = valid_items[:cls.MAX_STORED_NODES]
        base_ts = items[0][1] if items else 0
        max_bytes = (2048 - 24) // 4
        pkt = b""
        while True:
            kept = [
                (nid, min(255, max(0, base_ts - ts_i)), up_i)
                for nid, ts_i, up_i in items
            ]
            body = struct.pack(">IH", base_ts, len(kept)) + b"".join(
                nid + bytes((age,)) + struct.pack(">I", up_i)
                for nid, age, up_i in kept
            )
            crc = zlib.crc32(body) & 0xFFFF
            raw_pkt = b"IK4" + struct.pack(">H", crc) + body
            comp_pkt = b"IKN" + struct.pack(">H", crc) + zlib.compress(body, 9)
            pkt = comp_pkt if len(comp_pkt) < len(raw_pkt) else raw_pkt
            if len(pkt) <= max_bytes or not items:
                break
            items = items[:-max(1, len(items) // 10)]
        zw = cls.ZW_ALPHABET
        return "".join(
            zw[(b >> 6) & 3] + zw[(b >> 4) & 3] + zw[(b >> 2) & 3] + zw[b & 3]
            for b in pkt
        )

    @classmethod
    def _decode_hidden_state(cls, footer_text: str) -> tuple:
        try:
            chars = [ch for ch in (footer_text or "") if ch in cls.ZW_INDEX]
            if len(chars) < 20 or (len(chars) % 4) != 0:
                return (0, {})
            idx = cls.ZW_INDEX
            pkt = bytes(
                (idx[chars[i]] << 6) | (idx[chars[i + 1]] << 4) | (idx[chars[i + 2]] << 2) | idx[chars[i + 3]]
                for i in range(0, len(chars), 4)
            )
            if len(pkt) < 5:
                return (0, {})
            magic = pkt[:3]
            if magic not in (b"IK1", b"IKZ", b"IK2", b"IKC", b"IK3", b"IKM", b"IK4", b"IKN"):
                return (0, {})
            crc = struct.unpack(">H", pkt[3:5])[0]
            body = zlib.decompress(pkt[5:]) if magic in (b"IKZ", b"IKC", b"IKM", b"IKN") else pkt[5:]
            if (zlib.crc32(body) & 0xFFFF) != crc:
                return (0, {})
            if magic in (b"IK4", b"IKN"):
                if len(body) < 6:
                    return (0, {})
                base_ts, count = struct.unpack(">IH", body[:6])
                nodes = {}
                off = 6
                for _ in range(count):
                    if off + 8 > len(body):
                        break
                    nid = body[off:off + 3]
                    age = body[off + 3]
                    u_sec = struct.unpack(">I", body[off + 4:off + 8])[0]
                    nodes[nid] = (max(0, base_ts - age), int(u_sec))
                    off += 8
                total_sec = sum(v[1] for v in nodes.values())
                return (int(total_sec), nodes)
            if magic in (b"IK3", b"IKM"):
                if len(body) < 14:
                    return (0, {})
                total_sec, base_ts, count = struct.unpack(">QIH", body[:14])
                nodes = {}
                off = 14
                for _ in range(count):
                    if off + 4 > len(body):
                        break
                    nid = body[off:off + 3]
                    age = body[off + 3]
                    nodes[nid] = (max(0, base_ts - age), 0)
                    off += 4
                return (int(total_sec), nodes)
            if magic in (b"IK2", b"IKC"):
                if len(body) < 14:
                    return (0, {})
                total_sec, base_ts, count = struct.unpack(">QIH", body[:14])
                nodes = {}
                off = 14
                for _ in range(count):
                    if off + 5 > len(body):
                        break
                    nid = body[off:off + 3]
                    age = struct.unpack(">H", body[off + 3:off + 5])[0]
                    nodes[nid] = (max(0, base_ts - age), 0)
                    off += 5
                return (int(total_sec), nodes)
            if len(body) < 10:
                return (0, {})
            total_sec, count = struct.unpack(">QH", body[:10])
            nodes = {}
            off = 10
            for _ in range(count):
                if off + 7 > len(body):
                    break
                nid = body[off:off + 3]
                ts = struct.unpack(">I", body[off + 3:off + 7])[0]
                nodes[nid] = (int(ts), 0)
                off += 7
            return (int(total_sec), nodes)
        except Exception:
            return (0, {})

    @staticmethod
    def _format_cumulative_uptime(total_sec: float) -> str:
        s = max(0, int(total_sec))
        days, rem = divmod(s, 86400)
        hours, rem = divmod(rem, 3600)
        mins, secs = divmod(rem, 60)
        if days > 0:
            return f"{days:,}d {hours:02d}h {mins:02d}m"
        return f"{hours:02d}h {mins:02d}m {secs:02d}s"

    @classmethod
    def _build_payload(cls, total_real_sec: int, nodes: dict, users_mult: float, uptime_mult: float, offset_sec: float, now_unix: int) -> bytes:
        real_active = len(nodes)
        u_mult = max(0.0, float(users_mult))
        t_mult = max(0.0, float(uptime_mult))
        off_s = max(0.0, float(offset_sec))
        display_users = 0 if real_active <= 0 else max(1, int(math.floor(real_active * (u_mult if u_mult > 0 else 1.0) + 0.5)))
        display_uptime_sec = 0 if real_active <= 0 else int(max(0.0, float(total_real_sec) * t_mult + off_s))
        uptime_str = cls._format_cumulative_uptime(display_uptime_sec)
        zw_state = cls._encode_hidden_state(total_real_sec, nodes)
        status_line = (
            "● **NETWORK ONLINE** — Live aggregate node telemetry"
            if display_users > 0
            else "○ **NETWORK STANDBY** — Awaiting active node links"
        )
        embed_color = 0x1BFF3C if display_users > 0 else 0x116622
        payload = {
            "username": "iykyk // NETWORK",
            "embeds": [{
                "title": ">_ iykyk // NETWORK TELEMETRY",
                "description": status_line,
                "color": embed_color,
                "fields": [
                    {"name": "Active Nodes", "value": f"**`{display_users:,}`** online", "inline": True},
                    {"name": "Cumulative Uptime", "value": f"**`{uptime_str}`**", "inline": True},
                    {"name": "Last Sync", "value": f"<t:{int(now_unix)}:R>  •  <t:{int(now_unix)}:T>", "inline": False},
                ],
                "footer": {"text": f"iykyk // ROBCO TERMLINK{zw_state}."},
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(int(now_unix))),
            }],
        }
        return json.dumps(payload, ensure_ascii=False).encode("utf-8")

    @classmethod
    def set_uptime(cls, total_sec: float):
        val = max(0.0, float(total_sec))
        with cls._delta_lock:
            cls._session_uptime_sec = val

    @classmethod
    def add_uptime(cls, delta_sec: float):
        d = max(0.0, float(delta_sec))
        if d <= 0.0:
            return
        with cls._delta_lock:
            cls._pending_delta_sec += d
            cls._session_uptime_sec += d

    @classmethod
    def sync_status(
        cls,
        webhook_url: str,
        msg_id: str = "",
        users_mult: float = 1.0,
        uptime_mult: float = 1.0,
        offset_sec: float = 0.0,
        leaving: bool = False,
        sync: bool = False,
        log_cb=None,
    ):
        wurl = (webhook_url or "").strip()
        if not wurl or not wurl.startswith("http"):
            return

        def _worker():
            with cls._net_lock:
                if leaving and (not cls._active_joined or cls._left):
                    return
                cls._last_webhook_url = wurl
                cls._last_msg_id = (msg_id or "").strip()
                cls._last_users_mult = float(users_mult)
                cls._last_uptime_mult = float(uptime_mult)
                cls._last_offset_sec = float(offset_sec)

                base = cls._build_webhook_base(wurl)
                pinned_id = (msg_id or "").strip()
                if pinned_id and cls._created_msg_id and cls._created_msg_id != pinned_id:
                    orphan_id = cls._created_msg_id
                    cls._created_msg_id = None
                    try:
                        del_req = urllib.request.Request(
                            f"{base}/messages/{orphan_id}",
                            headers={"User-Agent": f"iykyk/{CURRENT_VERSION}"},
                            method="DELETE",
                        )
                        with open_url_safe(del_req, timeout=3.0):
                            pass
                    except Exception:
                        pass
                eff_msg_id = pinned_id or (cls._created_msg_id or "")
                with cls._delta_lock:
                    delta_int = int(cls._pending_delta_sec)
                    my_uptime_int = max(0, int(cls._session_uptime_sec))
                my_id = cls._get_node_id_bytes()
                timeout = 3.0 if sync else 6.0
                headers_get = {"User-Agent": f"iykyk/{CURRENT_VERSION}"}
                headers_json = {"Content-Type": "application/json", "User-Agent": f"iykyk/{CURRENT_VERSION}"}

                try:
                    if eff_msg_id:
                        get_url = f"{base}/messages/{eff_msg_id}"
                        get_req = urllib.request.Request(get_url, headers=headers_get, method="GET")
                        try:
                            with open_url_safe(get_req, timeout=timeout) as resp:
                                server_now = cls._parse_server_unix(resp.headers)
                                raw = resp.read().decode("utf-8", errors="ignore")
                            parsed = json.loads(raw) if raw else {}
                            embeds = parsed.get("embeds") or [] if isinstance(parsed, dict) else []
                            footer_text = ""
                            if embeds and isinstance(embeds[0], dict):
                                footer_obj = embeds[0].get("footer") or {}
                                if isinstance(footer_obj, dict):
                                    footer_text = str(footer_obj.get("text", "") or "")
                            _total_legacy, nodes = cls._decode_hidden_state(footer_text)
                            nodes = {
                                k: (v[0], v[1]) for k, v in nodes.items()
                                if isinstance(v, (tuple, list))
                                and (server_now - v[0]) <= cls.STALE_NODE_SEC
                                and (v[0] - server_now) <= 300
                            }
                            if leaving:
                                nodes.pop(my_id, None)
                            else:
                                nodes[my_id] = (server_now, my_uptime_int)
                            new_total = sum(max(0, int(v[1])) for v in nodes.values())
                            data = cls._build_payload(new_total, nodes, users_mult, uptime_mult, offset_sec, server_now)
                            patch_req = urllib.request.Request(get_url, data=data, headers=headers_json, method="PATCH")
                            with open_url_safe(patch_req, timeout=timeout):
                                with cls._delta_lock:
                                    cls._pending_delta_sec = max(0.0, cls._pending_delta_sec - delta_int)
                                if leaving:
                                    cls._left = True
                                else:
                                    cls._active_joined = True
                                    cls._left = False
                                return
                        except urllib.error.HTTPError as he:
                            if he.code == 404:
                                if pinned_id:
                                    return
                                cls._created_msg_id = None
                                if leaving:
                                    cls._left = True
                                    return
                            else:
                                return
                        except Exception:
                            return

                    if leaving:
                        cls._left = True
                        return

                    now_unix = int(time.time())
                    nodes = {my_id: (now_unix, my_uptime_int)}
                    new_total = my_uptime_int
                    data = cls._build_payload(new_total, nodes, users_mult, uptime_mult, offset_sec, now_unix)
                    post_req = urllib.request.Request(f"{base}?wait=true", data=data, headers=headers_json, method="POST")
                    with open_url_safe(post_req, timeout=timeout) as resp:
                        raw = resp.read().decode("utf-8", errors="ignore")
                    parsed = json.loads(raw) if raw else {}
                    if isinstance(parsed, dict) and parsed.get("id"):
                        cls._created_msg_id = str(parsed["id"])
                        with cls._delta_lock:
                            cls._pending_delta_sec = max(0.0, cls._pending_delta_sec - delta_int)
                        cls._active_joined = True
                        cls._left = False
                        if callable(log_cb):
                            log_cb(
                                f"[SYNC] Public network card created (ID: {cls._created_msg_id}) — "
                                f"set PUBLIC_MSG_ID={cls._created_msg_id} in Gist."
                            )
                except Exception:
                    pass

        if sync:
            _worker()
        else:
            threading.Thread(target=_worker, daemon=True).start()

    @classmethod
    def sync_from_config(cls, leaving: bool = False, sync: bool = False, log_cb=None):
        wurl = RemoteSecurityManager.public_webhook_url or (cls._last_webhook_url if leaving else "")
        if not wurl:
            return
        if RemoteSecurityManager.public_webhook_url:
            mid = RemoteSecurityManager.public_msg_id
            u_m = RemoteSecurityManager.public_users_mult
            t_m = RemoteSecurityManager.public_uptime_mult
            off_s = RemoteSecurityManager.public_uptime_offset_sec
        else:
            mid = cls._last_msg_id
            u_m = cls._last_users_mult
            t_m = cls._last_uptime_mult
            off_s = cls._last_offset_sec
        cls.sync_status(
            wurl,
            msg_id=mid,
            users_mult=u_m,
            uptime_mult=t_m,
            offset_sec=off_s,
            leaving=leaving,
            sync=sync,
            log_cb=log_cb,
        )

    @classmethod
    def leave_sync(cls):
        cls.sync_from_config(leaving=True, sync=True)


def _cleanup_telemetry_on_exit():
    try:
        DiscordTelemetry.delete_live_status(sync=True)
    except Exception:
        pass
    try:
        PublicNetworkTelemetry.leave_sync()
    except Exception:
        pass


atexit.register(_cleanup_telemetry_on_exit)


class RemoteSecurityManager:
    """Validates remote permissions, checks ban lists, and syncs remote webhook."""
    banned_users = []
    allowed_users = []
    key_labels = {}
    key_mentions = {}
    webhook_url = ""
    ping_webhook_url = ""
    public_webhook_url = ""
    public_msg_id = ""
    public_users_mult = 1.0
    public_uptime_mult = 1.0
    public_uptime_offset_sec = 0.0
    asset_key = FALLBACK_ASSET_KEY
    hotpatch_version = ""
    hotpatch_url = ""
    hotpatch_sha256 = ""
    hotpatch_mode = "GRACEFUL"
    min_version = ""
    force_update = False
    kill_all = False
    kill_reason = ""
    allowed_section_present = False
    remote_commands = []

    @staticmethod
    def _strip_inline_comment(val: str, keep_slashes: bool = False) -> str:
        if keep_slashes:
            return re.split(r"\s+#", str(val), maxsplit=1)[0].strip()
        return re.split(r"\s*(?:#|//)", str(val), maxsplit=1)[0].strip()

    @staticmethod
    def _parse_nonneg_float(raw_val: str):
        try:
            v = float(raw_val)
            return v if (math.isfinite(v) and v >= 0.0) else None
        except Exception:
            return None

    @staticmethod
    def _extract_entries(raw_val: str) -> list:
        cleaned = re.split(r"\s+(?:#|//)", raw_val, maxsplit=1)[0].strip()
        if not cleaned:
            return []
        entries = []
        for part in cleaned.split(","):
            token = part.strip()
            if not token:
                continue
            key_match = re.search(r"\bBB-[A-Z0-9]{4}-[A-Z0-9]{4}\b", token, re.IGNORECASE)
            if key_match:
                entries.append(key_match.group(0).upper())
            else:
                entries.append(token.split()[0])
        return entries

    @classmethod
    def _extract_entries_and_labels(cls, raw_val: str) -> tuple:
        parts = re.split(r"\s*(?:#|//)", str(raw_val), maxsplit=1)
        left = parts[0].strip()
        comment = parts[1].strip() if len(parts) > 1 else ""
        entries = cls._extract_entries(left) if left else []
        labels = {}
        if comment and entries:
            c_name = comment
            if "|" in comment:
                c_name = comment.split("|", 1)[0].strip()
            else:
                c_name = re.sub(r"<@!?\d{15,22}>", "", comment).strip()
            if c_name:
                for e in entries:
                    labels[str(e).upper()] = c_name
        return entries, labels

    @classmethod
    def _extract_mentions(cls, raw_val: str, entries: list) -> dict:
        parts = re.split(r"\s*(?:#|//)", str(raw_val), maxsplit=1)
        comment = parts[1].strip() if len(parts) > 1 else ""
        mentions = {}
        if comment and entries:
            uid = ""
            if "|" in comment:
                m_uid = re.search(r"(\d{15,22})", comment.split("|", 1)[1])
                if m_uid:
                    uid = m_uid.group(1)
            else:
                m_uid = re.search(r"<@!?(\d{15,22})>", comment)
                if m_uid:
                    uid = m_uid.group(1)
            if uid:
                for e in entries:
                    mentions[str(e).upper()] = uid
        return mentions

    @classmethod
    def get_key_mention(cls, *keys) -> str:
        for k in keys:
            if not k:
                continue
            uid = cls.key_mentions.get(str(k).strip().upper(), "")
            if uid:
                return uid
        return ""

    @classmethod
    def get_key_label(cls, *keys) -> str:
        for k in keys:
            if not k:
                continue
            lbl = cls.key_labels.get(str(k).strip().upper(), "")
            if lbl:
                return lbl
        return ""

    @classmethod
    def parse_server_config(cls, raw_text: str):
        valid_codes = []
        asset_key = FALLBACK_ASSET_KEY
        half_stam = False
        pc_avail = True
        webhook = ""
        ping_webhook = ""
        pub_webhook = ""
        pub_msg_id = ""
        pub_mult = None
        pub_users_mult = None
        pub_uptime_mult = None
        pub_offset_hrs = 0.0
        min_ver = ""
        force_upd = False
        hp_ver = ""
        hp_url = ""
        hp_sha = ""
        hp_mode = "GRACEFUL"
        kill_all = False
        kill_reason = ""
        allowed_section_present = False
        r_cmds = []
        banned = []
        allowed = []
        labels = {}
        mentions = {}
        current_section = None

        for raw_line in raw_text.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            if line.startswith("#") or line.startswith("[") or line.startswith("//"):
                if "[" in line:
                    current_section = None
                continue
            upper = line.upper()
            if upper.startswith("ASSET_KEY="):
                current_section = None
                asset_key = line.split("=", 1)[1].strip()
            elif upper.startswith("HALF_STAMINA=") or upper.startswith("HALFSTAMINA="):
                current_section = None
                val = line.split("=", 1)[1].strip().lower()
                half_stam = val in ("yes", "true", "1", "on")
            elif upper.startswith("PHANTOM_CASTLE=") or upper.startswith("PHANTOMCASTLE=") or upper.startswith("PC="):
                current_section = None
                val = line.split("=", 1)[1].strip().lower()
                pc_avail = val not in ("no", "false", "0", "off", "closed", "inactive")
            elif upper.startswith("WEBHOOK_URL=") or upper.startswith("WEBHOOK="):
                current_section = None
                webhook = cls._strip_inline_comment(line.split("=", 1)[1], keep_slashes=True)
            elif upper.startswith("PING_WEBHOOK_URL=") or upper.startswith("PINGS_WEBHOOK_URL=") or upper.startswith("ALERT_WEBHOOK_URL="):
                current_section = None
                ping_webhook = cls._strip_inline_comment(line.split("=", 1)[1], keep_slashes=True)
            elif upper.startswith("PUBLIC_WEBHOOK_URL=") or upper.startswith("PUBLIC_WEBHOOK="):
                current_section = None
                pub_webhook = cls._strip_inline_comment(line.split("=", 1)[1], keep_slashes=True)
            elif upper.startswith("PUBLIC_MSG_ID=") or upper.startswith("PUBLIC_MESSAGE_ID="):
                current_section = None
                raw_mid = cls._strip_inline_comment(line.split("=", 1)[1])
                pub_msg_id = raw_mid if raw_mid.isdigit() else ""
            elif upper.startswith("PUBLIC_MULT=") or upper.startswith("PUBLIC_MULTIPLIER="):
                current_section = None
                parsed_f = cls._parse_nonneg_float(cls._strip_inline_comment(line.split("=", 1)[1]))
                if parsed_f is not None:
                    pub_mult = parsed_f
            elif upper.startswith("PUBLIC_USERS_MULT=") or upper.startswith("PUBLIC_USER_MULT="):
                current_section = None
                parsed_f = cls._parse_nonneg_float(cls._strip_inline_comment(line.split("=", 1)[1]))
                if parsed_f is not None:
                    pub_users_mult = parsed_f
            elif upper.startswith("PUBLIC_UPTIME_MULT="):
                current_section = None
                parsed_f = cls._parse_nonneg_float(cls._strip_inline_comment(line.split("=", 1)[1]))
                if parsed_f is not None:
                    pub_uptime_mult = parsed_f
            elif upper.startswith("PUBLIC_UPTIME_OFFSET_HRS=") or upper.startswith("PUBLIC_UPTIME_BASE_HRS="):
                current_section = None
                parsed_f = cls._parse_nonneg_float(cls._strip_inline_comment(line.split("=", 1)[1]))
                if parsed_f is not None:
                    pub_offset_hrs = parsed_f
            elif upper.startswith("REMOTE_CMD="):
                current_section = None
                raw_val = line.split("=", 1)[1].strip()
                for entry in raw_val.split(";"):
                    parts = [p.strip() for p in entry.split("|")]
                    if len(parts) >= 3 and parts[0] and parts[1]:
                        try:
                            r_cmds.append((parts[0].upper(), parts[1].lower(), int(float(parts[2]))))
                        except Exception:
                            pass
            elif upper.startswith("MIN_VERSION=") or upper.startswith("REQUIRED_VERSION="):
                current_section = None
                min_ver = cls._strip_inline_comment(line.split("=", 1)[1]).lstrip("vV").strip()
            elif upper.startswith("FORCE_UPDATE=") or upper.startswith("AUTO_UPDATE="):
                current_section = None
                val = cls._strip_inline_comment(line.split("=", 1)[1]).lower()
                force_upd = val in ("yes", "true", "1", "on")
            elif upper.startswith("HOTPATCH_VERSION="):
                current_section = None
                hp_ver = cls._strip_inline_comment(line.split("=", 1)[1]).lstrip("vV").strip()
            elif upper.startswith("HOTPATCH_URL="):
                current_section = None
                hp_url = cls._strip_inline_comment(line.split("=", 1)[1], keep_slashes=True)
            elif upper.startswith("HOTPATCH_SHA256="):
                current_section = None
                hp_sha = cls._strip_inline_comment(line.split("=", 1)[1]).lower()
            elif upper.startswith("HOTPATCH_MODE="):
                current_section = None
                raw_hm = cls._strip_inline_comment(line.split("=", 1)[1]).upper()
                hp_mode = "FORCE" if raw_hm == "FORCE" else "GRACEFUL"
            elif upper.startswith("KILL_ALL=") or upper.startswith("SHUTDOWN_ALL=") or upper.startswith("EMERGENCY_STOP=") or upper.startswith("GLOBAL_KILL="):
                current_section = None
                val = cls._strip_inline_comment(line.split("=", 1)[1]).lower()
                kill_all = val in ("yes", "true", "1", "on")
            elif upper.startswith("KILL_REASON=") or upper.startswith("SHUTDOWN_REASON=") or upper.startswith("MAINTENANCE_MSG="):
                current_section = None
                kill_reason = cls._strip_inline_comment(line.split("=", 1)[1], keep_slashes=True)
            elif upper.startswith("ALLOWED_USERS=") or upper.startswith("ALLOWED=") or upper.startswith("WHITELIST="):
                current_section = "ALLOWED"
                allowed_section_present = True
                raw_allowed = line.split("=", 1)[1].strip()
                ents, lbls = cls._extract_entries_and_labels(raw_allowed)
                allowed.extend(ents)
                labels.update(lbls)
                mentions.update(cls._extract_mentions(raw_allowed, ents))
            elif upper.startswith("BANNED_USERS=") or upper.startswith("BANNED="):
                current_section = "BANNED"
                raw_banned = line.split("=", 1)[1].strip()
                ents, lbls = cls._extract_entries_and_labels(raw_banned)
                banned.extend(ents)
                labels.update(lbls)
                mentions.update(cls._extract_mentions(raw_banned, ents))
            elif "=" in line:
                current_section = None
                continue
            elif current_section == "ALLOWED":
                ents, lbls = cls._extract_entries_and_labels(line)
                allowed.extend(ents)
                labels.update(lbls)
                mentions.update(cls._extract_mentions(line, ents))
            elif current_section == "BANNED":
                ents, lbls = cls._extract_entries_and_labels(line)
                banned.extend(ents)
                labels.update(lbls)
                mentions.update(cls._extract_mentions(line, ents))
            else:
                bb_match = re.search(r"\bBB-[A-Z0-9]{4}-[A-Z0-9]{4}\b", line, re.IGNORECASE)
                if bb_match:
                    k_up = bb_match.group(0).upper()
                    allowed.append(k_up)
                    _, lbls = cls._extract_entries_and_labels(line)
                    labels.update(lbls)
                    mentions.update(cls._extract_mentions(line, [k_up]))
                else:
                    valid_codes.append(line)

        base_mult = pub_mult if pub_mult is not None else 1.0
        cls.webhook_url = webhook
        cls.ping_webhook_url = ping_webhook or webhook
        cls.public_webhook_url = pub_webhook
        cls.public_msg_id = pub_msg_id
        cls.public_users_mult = pub_users_mult if pub_users_mult is not None else base_mult
        cls.public_uptime_mult = pub_uptime_mult if pub_uptime_mult is not None else base_mult
        cls.public_uptime_offset_sec = max(0.0, pub_offset_hrs) * 3600.0
        cls.min_version = min_ver
        cls.force_update = force_upd
        cls.asset_key = asset_key or FALLBACK_ASSET_KEY
        cls.hotpatch_version = hp_ver
        cls.hotpatch_url = hp_url
        cls.hotpatch_sha256 = hp_sha
        cls.hotpatch_mode = hp_mode
        cls.kill_all = kill_all
        cls.kill_reason = kill_reason
        cls.allowed_section_present = allowed_section_present
        cls.banned_users = banned
        cls.allowed_users = allowed
        cls.key_labels = labels
        cls.key_mentions = mentions
        cls.remote_commands = r_cmds
        return valid_codes, asset_key, half_stam, pc_avail, webhook, banned, allowed

    @classmethod
    def get_matching_remote_commands(cls, *identities) -> list:
        if not cls.remote_commands:
            return []
        cand = {
            str(x).strip().upper().lstrip("@")
            for x in identities
            if x and str(x).strip()
        }
        out = []
        for target, action, ts in cls.remote_commands:
            t_norm = str(target).strip().upper().lstrip("@")
            if t_norm == "ALL" or t_norm in cand:
                out.append((target, action, ts))
        return out

    @classmethod
    def is_banned(cls, discord_user: str, hwid: str, legacy_key: str = "") -> bool:
        if not cls.banned_users:
            return False
        candidates = {
            str(x).lower().lstrip("@").strip()
            for x in (discord_user, hwid, legacy_key)
            if x and str(x).strip()
        }
        for b in cls.banned_users:
            if b.lower().lstrip("@").strip() in candidates:
                return True
        return False

    @classmethod
    def is_allowed(cls, discord_user: str, hwid: str, legacy_key: str = "") -> bool:
        if not cls.allowed_users:
            return False if cls.allowed_section_present else True
        candidates = {
            str(x).lower().lstrip("@").strip()
            for x in (discord_user, hwid, legacy_key)
            if x and str(x).strip()
        }
        for a in cls.allowed_users:
            if a.lower().lstrip("@").strip() in candidates:
                return True
        return False

    @classmethod
    def is_kill_all_active(cls) -> bool:
        return bool(cls.kill_all)

    @classmethod
    def requires_forced_update(cls, current_version: str = CURRENT_VERSION) -> bool:
        if not cls.min_version:
            return False
        return parse_version_tuple(current_version) < parse_version_tuple(cls.min_version)


class DiscordRegistrationDialog(tk.Toplevel):
    """Pip-Boy CRT prompt if manual operator handle registration is ever requested."""
    def __init__(self, parent, on_complete):
        super().__init__(parent)
        self.on_complete = on_complete
        self.title("iykyk // OPERATOR HANDSHAKE")
        self.geometry("430x250")
        self.resizable(False, False)
        self.configure(bg="#010501")
        self.transient(parent)
        self.grab_set()
        self.protocol("WM_DELETE_WINDOW", lambda: os._exit(0))

        tk.Frame(self, bg="#1bff3c", height=2).pack(fill="x")
        body = tk.Frame(self, bg="#051207", padx=22, pady=18, highlightthickness=1, highlightbackground="#0f3d16")
        body.pack(fill="both", expand=True, padx=12, pady=12)

        tk.Label(
            body, text=">_ OPERATOR REGISTRATION", bg="#051207", fg="#1bff3c",
            font=("Consolas", 12, "bold"),
        ).pack(anchor="w")
        tk.Label(
            body,
            text="INPUT OPERATOR IDENTIFIER TO BIND LOCAL NODE:",
            bg="#051207", fg="#18b832", font=("Consolas", 9),
            justify="left",
        ).pack(anchor="w", pady=(6, 12))

        self.entry_var = tk.StringVar()
        self.entry = tk.Entry(
            body, textvariable=self.entry_var, bg="#010501", fg="#9effad",
            insertbackground="#1bff3c", relief="flat", font=("Consolas", 11, "bold"),
            highlightthickness=1, highlightbackground="#1bff3c",
        )
        self.entry.pack(fill="x", ipady=6)
        self.entry.focus_set()
        self.entry.bind("<Return>", lambda _e: self._submit())

        self.err_lbl = tk.Label(body, text="", bg="#051207", fg="#ff3b30", font=("Consolas", 8, "bold"))
        self.err_lbl.pack(anchor="w", pady=(4, 8))

        tk.Button(
            body, text="[ BIND IDENTIFIER ]", bg="#1bff3c", fg="#010501",
            activebackground="#9effad", activeforeground="#010501",
            relief="flat", font=("Consolas", 10, "bold"), pady=5, cursor="hand2",
            command=self._submit,
        ).pack(fill="x")

    def _submit(self):
        val = self.entry_var.get().strip()
        if len(val) < 2:
            self.err_lbl.configure(text="ERR: VALID OPERATOR IDENTIFIER REQUIRED")
            return
        UserIdentity.save(val)
        self.destroy()
        if callable(self.on_complete):
            self.on_complete(val)


class AssetVault:
    """Loads pre-auth CRT icon and decrypts all payloads in RAM on terminal unlock."""

    MAGIC = b"BBVAULT2"

    def __init__(self):
        self._files = {}
        self.unlocked = False
        self.using_pack = os.path.isfile(ASSET_PACK_PATH)
        if self.using_pack:
            self._load_public_gate_assets()

    @staticmethod
    def _derive_keys(key_str: str, salt: bytes):
        master = hashlib.pbkdf2_hmac("sha256", key_str.encode("utf-8"), salt, 120_000, dklen=64)
        return master[:32], master[32:]

    @staticmethod
    def _xor_ctr_stream(data: bytes, enc_key: bytes, nonce: bytes) -> bytes:
        total = len(data)
        if total == 0:
            return b""
        n_blocks = (total + 31) // 32
        prefix = enc_key + nonce
        sha256 = hashlib.sha256
        pack_u32 = struct.Struct(">I").pack
        ks = b"".join(sha256(prefix + pack_u32(i)).digest() for i in range(n_blocks))[:total]
        return np.bitwise_xor(
            np.frombuffer(data, dtype=np.uint8),
            np.frombuffer(ks, dtype=np.uint8),
        ).tobytes()

    @staticmethod
    def _unpack_archive(compressed: bytes) -> dict:
        raw_archive = zlib.decompress(compressed)
        header_len = struct.unpack(">I", raw_archive[:4])[0]
        index = json.loads(raw_archive[4 : 4 + header_len].decode("utf-8"))
        payload_start = 4 + header_len
        out = {}
        for rel_path, (offset, length) in index.items():
            out[rel_path.replace("\\", "/")] = raw_archive[payload_start + offset : payload_start + offset + length]
        return out

    def _load_public_gate_assets(self):
        try:
            with open(ASSET_PACK_PATH, "rb") as f:
                header = f.read(12)
                if len(header) < 12 or header[:8] != self.MAGIC:
                    return
                pub_len = struct.unpack(">I", header[8:12])[0]
                pub_blob = f.read(pub_len)
            self._files.update(self._unpack_archive(pub_blob))
        except Exception:
            pass

    def unlock(self, key_str: str) -> bool:
        if not self.using_pack:
            self.unlocked = True
            return True
        if not key_str:
            return False

        with open(ASSET_PACK_PATH, "rb") as f:
            blob = f.read()

        if len(blob) < 76 or blob[:8] != self.MAGIC:
            raise ValueError("Invalid or corrupted assets.dat header.")

        pub_len = struct.unpack(">I", blob[8:12])[0]
        sec_offset = 12 + pub_len
        sec_blob = blob[sec_offset:]
        if len(sec_blob) < 64:
            raise ValueError("Corrupted encrypted payload in assets.dat.")

        salt = sec_blob[:16]
        nonce = sec_blob[16:32]
        tag = sec_blob[32:64]
        ciphertext = sec_blob[64:]

        enc_key, mac_key = self._derive_keys(key_str, salt)
        expected_tag = hmac.new(mac_key, self.MAGIC + salt + nonce + ciphertext, hashlib.sha256).digest()
        if not hmac.compare_digest(tag, expected_tag):
            return False

        self._files.update(self._unpack_archive(self._xor_ctr_stream(ciphertext, enc_key, nonce)))
        self.unlocked = True
        return True

    def get_bytes(self, rel_path: str):
        norm = rel_path.replace("\\", "/")
        if not getattr(sys, "frozen", False):
            full_path = os.path.join(BASE_DIR, norm)
            if os.path.isfile(full_path):
                with open(full_path, "rb") as f:
                    return f.read()
        if self.using_pack:
            return self._files.get(norm)
        full_path = os.path.join(BASE_DIR, norm)
        if os.path.isfile(full_path):
            with open(full_path, "rb") as f:
                return f.read()
        return None


ASSET_VAULT = AssetVault()


def format_duration(seconds):
    return (
        f"{int(seconds // 3600):02d}h "
        f"{int((seconds % 3600) // 60):02d}m "
        f"{int(seconds % 60):02d}s"
    )


def format_short_duration(seconds):
    """Formats seconds compactly (e.g. 45s, 1m 00s, 1h 05m 12s)."""
    sec = max(0, int(round(float(seconds))))
    if sec < 60:
        return f"{sec}s"
    if sec < 3600:
        m, s = divmod(sec, 60)
        return f"{m}m {s:02d}s"
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    return f"{h}h {m:02d}m {s:02d}s"


def parse_version_tuple(version_str):
    cleaned = version_str.strip().lstrip("vV")
    nums = [int(part) for part in re.findall(r"\d+", cleaned)]
    return tuple(nums) if nums else (0,)


def open_url_safe(req, timeout=10):
    """Opens HTTPS URLs with verified SSL context."""
    try:
        import certifi
        ctx = ssl.create_default_context(cafile=certifi.where())
    except Exception:
        ctx = ssl.create_default_context()
    try:
        return urllib.request.urlopen(req, timeout=timeout, context=ctx)
    except ssl.SSLError:
        unverified = ssl._create_unverified_context()
        return urllib.request.urlopen(req, timeout=timeout, context=unverified)


def register_private_font_windows(font_path=None, font_bytes=None):
    return False


def normalize_hud_digits(gray_patch):
    """Subtracts HUD median background so digits stand out cleanly."""
    arr = gray_patch.astype(np.float32)
    bg_floor = float(np.percentile(arr, 45))
    peak = float(np.max(arr))
    span = max(35.0, peak - bg_floor)
    cleaned = np.clip((arr - bg_floor) * (255.0 / span), 0.0, 255.0)
    return cleaned.astype(np.uint8)


def strip_outer_black_bg(pil_rgba, threshold=34):
    return pil_rgba


def crop_visible_alpha(pil_rgba, alpha_min=45):
    arr = np.asarray(pil_rgba)
    ys, xs = np.where(arr[:, :, 3] >= alpha_min)
    if ys.size > 0 and xs.size > 0:
        return pil_rgba.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))
    bbox = pil_rgba.getbbox()
    return pil_rgba.crop(bbox) if bbox else pil_rgba


# ==================== GITHUB AUTO-UPDATER ====================
class GitHubAutoUpdater:
    """Checks anon12311/iykyk GitHub Releases on startup and periodically, applying forced or confirmed OTA patches."""

    def __init__(self, root, log_callback, on_before_forced_update=None):
        self.root = root
        self.log = log_callback
        self.on_before_forced_update = on_before_forced_update
        self.checking = False
        self._dismissed_tags = set()
        self._forced_in_progress = False

    def check_async(self, manual=False, periodic=False, forced_override=False):
        if self.checking or self._forced_in_progress:
            return
        self.checking = True
        threading.Thread(target=self._worker, args=(manual, periodic, forced_override), daemon=True).start()

    def _worker(self, manual=False, periodic=False, forced_override=False):
        try:
            if not getattr(sys, "frozen", False):
                if manual or not periodic:
                    self.log("[SYNC] Running from .py source; binary OTA update skipped.")
                if manual:
                    self.root.after(
                        0,
                        lambda: messagebox.showinfo(
                            "iykyk SYNC",
                            "Running from raw .py source.\nBuild with build_bot.bat to test binary updates.",
                        ),
                    )
                return

            if manual or not periodic:
                self.log("[SYNC] Querying upstream release manifest...")
            api_url = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest?t={int(time.time())}"
            req = urllib.request.Request(
                api_url,
                headers={
                    "User-Agent": f"iykyk/{CURRENT_VERSION}",
                    "Accept": "application/vnd.github+json",
                    "Cache-Control": "no-cache",
                },
            )
            try:
                with open_url_safe(req, timeout=10) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
            except Exception as e:
                if manual or not periodic:
                    self.log(f"[SYNC WARN] Release check failed: {e}")
                if manual:
                    self.root.after(
                        0,
                        lambda err=str(e): messagebox.showwarning(
                            "Sync Check Failed",
                            f"Could not reach upstream repository:\n{err}\n\n"
                            "Verify a published Latest release exists.",
                        ),
                    )
                return

            latest_tag = str(data.get("tag_name", "")).strip()
            if not latest_tag:
                if manual or not periodic:
                    self.log("[SYNC WARN] Upstream returned empty tag.")
                return

            if parse_version_tuple(latest_tag) <= parse_version_tuple(CURRENT_VERSION):
                if manual or not periodic:
                    self.log(f"[SYNC] Terminal build current (v{CURRENT_VERSION}).")
                if manual:
                    self.root.after(
                        0,
                        lambda: messagebox.showinfo(
                            "Build Current",
                            f"Running latest build (v{CURRENT_VERSION}).",
                        ),
                    )
                return

            zip_asset = next(
                (
                    a
                    for a in data.get("assets", [])
                    if str(a.get("name", "")).lower().endswith(".zip")
                    and any(tok in str(a.get("name", "")).lower() for tok in ("iykyk", "stripped"))
                ),
                None,
            )
            if zip_asset is None:
                zip_asset = next(
                    (a for a in data.get("assets", []) if str(a.get("name", "")).lower().endswith(".zip")),
                    None,
                )

            min_ver = RemoteSecurityManager.min_version
            must_force = bool(
                forced_override
                or RemoteSecurityManager.force_update
                or RemoteSecurityManager.requires_forced_update(CURRENT_VERSION)
            )

            if must_force:
                if zip_asset is None or (min_ver and parse_version_tuple(latest_tag) < parse_version_tuple(min_ver)):
                    self.log(
                        f"[SYNC WARN] Mandatory build ({min_ver or latest_tag}) pending upstream bundle; retrying on next sync."
                    )
                    return
                download_url = zip_asset.get("browser_download_url")
                self._forced_in_progress = True
                self.log(f"[SYNC] Mandatory update enforced (v{CURRENT_VERSION} -> {latest_tag}). Halting op and applying patch...")
                if callable(self.on_before_forced_update):
                    ev = threading.Event()

                    def _run_hook():
                        try:
                            self.on_before_forced_update()
                        finally:
                            ev.set()

                    try:
                        self.root.after(0, _run_hook)
                        ev.wait(timeout=2.0)
                    except Exception:
                        pass
                self._download_and_apply(latest_tag, download_url, forced=True)
                return

            if zip_asset is None:
                self.log(f"[SYNC WARN] Tag {latest_tag} found, but no .zip bundle is attached.")
                if manual:
                    self.root.after(
                        0,
                        lambda: messagebox.showwarning(
                            "Bundle Missing",
                            f"Release {latest_tag} has no attached .zip archive.",
                        ),
                    )
                return

            if periodic and not manual and latest_tag in self._dismissed_tags:
                return

            download_url = zip_asset.get("browser_download_url")
            release_notes = (data.get("body") or "").strip()
            self.log(f"[SYNC] New build available: {latest_tag}")
            self.root.after(0, lambda: self._prompt_user(latest_tag, download_url, release_notes))
        finally:
            self.checking = False

    def _prompt_user(self, latest_tag, download_url, release_notes):
        notes_preview = f"\n\nChangelog:\n{release_notes[:240]}" if release_notes else ""
        msg = (
            f"iykyk {latest_tag} is available!\n"
            f"Local version: v{CURRENT_VERSION}{notes_preview}\n\n"
            "Fetch and patch local binary now?"
        )
        if messagebox.askyesno("iykyk // Update Ready", msg):
            if callable(self.on_before_forced_update):
                try:
                    self.on_before_forced_update()
                except Exception:
                    pass
            self.log(f"[SYNC] Streaming package {latest_tag}...")
            threading.Thread(
                target=self._download_and_apply,
                args=(latest_tag, download_url, False),
                daemon=True,
            ).start()
        else:
            self._dismissed_tags.add(latest_tag)

    def _download_and_apply(self, latest_tag, download_url, forced=False):
        try:
            if os.name != "nt":
                import webbrowser
                self.log(f"[SYNC] Update {latest_tag} available — opening download page in browser (macOS).")
                try:
                    webbrowser.open(download_url)
                except Exception:
                    pass
                return
            temp_root = os.path.join(tempfile.gettempdir(), "iykyk_update")
            if os.path.exists(temp_root):
                shutil.rmtree(temp_root, ignore_errors=True)
            os.makedirs(temp_root, exist_ok=True)

            zip_path = os.path.join(temp_root, "update.zip")
            extract_dir = os.path.join(temp_root, "extracted")

            req = urllib.request.Request(
                download_url,
                headers={"User-Agent": f"iykyk/{CURRENT_VERSION}"},
            )
            with open_url_safe(req, timeout=60) as resp, open(zip_path, "wb") as out_f:
                shutil.copyfileobj(resp, out_f)

            with zipfile.ZipFile(zip_path, "r") as zf:
                zf.extractall(extract_dir)

            current_exe_name = os.path.basename(sys.executable)
            source_dir = extract_dir
            new_exe_name = current_exe_name

            for dirpath, _dirnames, filenames in os.walk(extract_dir):
                exe_files = [f for f in filenames if f.lower().endswith(".exe")]
                if exe_files:
                    source_dir = dirpath
                    new_exe_name = (
                        "iykyk.exe"
                        if "iykyk.exe" in exe_files
                        else exe_files[0]
                    )
                    break

            bat_path = os.path.join(tempfile.gettempdir(), "apply_iykyk_update.bat")
            target_exe = os.path.join(BASE_DIR, new_exe_name)
            cleanup_old_exe = ""
            if current_exe_name.lower() != new_exe_name.lower():
                cleanup_old_exe = f'del /F /Q "{os.path.join(BASE_DIR, current_exe_name)}" > nul 2>&1\r\n'

            bat_content = (
                "@echo off\r\n"
                "timeout /t 2 /nobreak > nul\r\n"
                f'taskkill /F /IM "{current_exe_name}" > nul 2>&1\r\n'
                f'taskkill /F /IM "{new_exe_name}" > nul 2>&1\r\n'
                "timeout /t 1 /nobreak > nul\r\n"
                f'xcopy /E /Y /I /Q "{source_dir}\\*" "{BASE_DIR}\\" > nul\r\n'
                f"{cleanup_old_exe}"
                f'del /F /Q "{os.path.join(BASE_DIR, "hotpatch.dat")}" > nul 2>&1\r\n'
                f'start "" "{target_exe}" --hotpatch-resume\r\n'
                f'rmdir /S /Q "{temp_root}" > nul 2>&1\r\n'
                'del "%~f0"\r\n'
            )
            with open(bat_path, "w", encoding="utf-8") as bf:
                bf.write(bat_content)

            self.log(f"[SYNC] Patch {latest_tag} staged. Rebooting terminal...")
            DiscordTelemetry.delete_live_status(sync=True)
            PublicNetworkTelemetry.leave_sync()
            subprocess.Popen(
                ["cmd.exe", "/c", bat_path],
                creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0,
            )
            self.root.after(300, lambda: os._exit(0))
        except Exception as e:
            self._forced_in_progress = False
            self.log(f"[SYNC ERR] Patch failed: {e}")
            if not forced:
                self.root.after(
                    0,
                    lambda err=str(e): messagebox.showerror("Patch Failed", f"Could not apply update:\n{err}"),
                )


# ==================== ENCRYPTED HOT-PATCH ENGINE (BBPATCH1) ====================
class HotPatchManager:
    """Downloads, verifies (SHA-256 + HMAC), stages, and boots encrypted live code patches."""

    MAGIC = b"BBPATCH1"
    PATCH_FILE = os.path.join(BASE_DIR, "hotpatch.dat")
    RESUME_FILE = os.path.join(BASE_DIR, "hotpatch_resume.json")

    @staticmethod
    def _derive_keys(key_str: str, salt: bytes):
        master = hashlib.pbkdf2_hmac("sha256", str(key_str or FALLBACK_ASSET_KEY).encode("utf-8"), salt, 120_000, dklen=64)
        return master[:32], master[32:]

    @staticmethod
    def _xor_ctr(data: bytes, enc_key: bytes, nonce: bytes) -> bytes:
        out = bytearray(len(data))
        pos = 0
        blk = 0
        total = len(data)
        while pos < total:
            ks = hashlib.sha256(enc_key + nonce + struct.pack(">I", blk)).digest()
            n = min(32, total - pos)
            for i in range(n):
                out[pos + i] = data[pos + i] ^ ks[i]
            pos += n
            blk += 1
        return bytes(out)

    @classmethod
    def encrypt_payload(cls, payload_dict: dict, key_str: str) -> bytes:
        raw_json = json.dumps(payload_dict, separators=(",", ":")).encode("utf-8")
        comp = zlib.compress(raw_json, level=6)
        salt = os.urandom(16)
        nonce = os.urandom(16)
        enc_key, mac_key = cls._derive_keys(key_str, salt)
        cipher = cls._xor_ctr(comp, enc_key, nonce)
        mac = hmac.new(mac_key, cls.MAGIC + salt + nonce + cipher, hashlib.sha256).digest()
        return cls.MAGIC + salt + nonce + mac + cipher

    @classmethod
    def decrypt_payload(cls, blob: bytes, key_str: str) -> dict:
        if not blob or len(blob) < 73 or blob[:8] != cls.MAGIC:
            raise ValueError("Invalid hotpatch header")
        salt = blob[8:24]
        nonce = blob[24:40]
        tag = blob[40:72]
        cipher = blob[72:]
        enc_key, mac_key = cls._derive_keys(key_str, salt)
        expected = hmac.new(mac_key, cls.MAGIC + salt + nonce + cipher, hashlib.sha256).digest()
        if not hmac.compare_digest(tag, expected):
            raise ValueError("Hotpatch HMAC verification failed")
        comp = cls._xor_ctr(cipher, enc_key, nonce)
        raw_json = zlib.decompress(comp)
        data = json.loads(raw_json.decode("utf-8"))
        if not isinstance(data, dict):
            raise ValueError("Corrupt hotpatch payload")
        return data

    @classmethod
    def get_active_version(cls) -> str:
        return str(os.environ.get("IYKYK_HOTPATCH_ACTIVE") or CURRENT_VERSION).strip()

    @classmethod
    def download_and_stage(cls, url: str, expected_sha256: str, key_str: str):
        wurl = str(url or "").strip()
        exp_sha = str(expected_sha256 or "").strip().lower()
        if not wurl.startswith("http") or len(exp_sha) != 64:
            return (False, "", "Invalid hotpatch URL or SHA-256")
        tmp_path = cls.PATCH_FILE + ".tmp"
        try:
            sep = "&" if "?" in wurl else "?"
            req = urllib.request.Request(
                f"{wurl}{sep}t={int(time.time())}",
                headers={"User-Agent": f"iykyk/{cls.get_active_version()}", "Cache-Control": "no-cache"},
            )
            with open_url_safe(req, timeout=25) as resp:
                blob = resp.read()
            actual_sha = hashlib.sha256(blob).hexdigest().lower()
            if actual_sha != exp_sha:
                return (False, "", f"SHA-256 mismatch ({actual_sha[:10]} != {exp_sha[:10]})")
            payload = cls.decrypt_payload(blob, key_str)
            p_ver = str(payload.get("version") or "").strip().lstrip("vV")
            if not p_ver:
                return (False, "", "Missing version in hotpatch payload")
            with open(tmp_path, "wb") as f:
                f.write(blob)
            os.replace(tmp_path, cls.PATCH_FILE)
            return (True, p_ver, f"Staged hotpatch v{p_ver}")
        except Exception as exc:
            try:
                if os.path.isfile(tmp_path):
                    os.remove(tmp_path)
            except Exception:
                pass
            return (False, "", str(exc))

    @classmethod
    def load_if_newer(cls, key_str: str):
        if not os.path.isfile(cls.PATCH_FILE):
            return None
        try:
            with open(cls.PATCH_FILE, "rb") as f:
                blob = f.read()
            payload = cls.decrypt_payload(blob, key_str)
            p_ver = str(payload.get("version") or "").strip().lstrip("vV")
            if not p_ver or parse_version_tuple(p_ver) <= parse_version_tuple(CURRENT_VERSION):
                try:
                    os.remove(cls.PATCH_FILE)
                except Exception:
                    pass
                return None
            return payload
        except Exception:
            try:
                os.remove(cls.PATCH_FILE)
            except Exception:
                pass
            return None

    @classmethod
    def save_resume_state(cls, state_dict: dict):
        try:
            data = dict(state_dict or {})
            data["saved_at"] = time.time()
            with open(cls.RESUME_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception:
            pass

    @classmethod
    def pop_resume_state(cls, max_age_sec: float = 3600.0):
        if not os.path.isfile(cls.RESUME_FILE):
            return None
        try:
            with open(cls.RESUME_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            os.remove(cls.RESUME_FILE)
            if isinstance(data, dict) and (time.time() - float(data.get("saved_at", 0.0))) <= max_age_sec:
                return data
        except Exception:
            try:
                os.remove(cls.RESUME_FILE)
            except Exception:
                pass
        return None

    @classmethod
    def peek_staged_version(cls, key_str: str = FALLBACK_ASSET_KEY) -> str:
        """Returns staged hotpatch version if newer than CURRENT_VERSION, else CURRENT_VERSION."""
        try:
            payload = cls.load_if_newer(key_str or RemoteSecurityManager.asset_key or FALLBACK_ASSET_KEY)
            if isinstance(payload, dict):
                p_ver = str(payload.get("version") or "").strip().lstrip("vV")
                if p_ver and parse_version_tuple(p_ver) > parse_version_tuple(CURRENT_VERSION):
                    return p_ver
        except Exception:
            pass
        return CURRENT_VERSION


# ==================== AUTOMATION ENGINE ====================
class BlazingBotEngine:
    HUMANIZER_PRESETS = {
        "OFF": {
            "preset": "OFF",
            "touch_hold_min_ms": 0,
            "touch_hold_max_ms": 0,
            "jitter_scale": 0.0,
            "double_tap_prob": 0.0,
            "timing_scale": 0.0,
            "hesitation_prob": 0.0,
            "breaks_enabled": False,
            "active_min_m": 60,
            "active_max_m": 90,
            "break_min_m": 15,
            "break_max_m": 30,
            "close_game_on_break": True,
            "hourly_run_cap": 0,
            "low_stamina_rest": False,
            "rest_min_m": 180,
            "rest_max_m": 200,
            "per_cycle_refill_cap": 0,
            "sleep_window_enabled": False,
            "sleep_start_hour": 1,
            "sleep_end_hour": 8,
            "sleep_jitter_m": 25,
        },
        "LIGHT": {
            "preset": "LIGHT",
            "touch_hold_min_ms": 55,
            "touch_hold_max_ms": 115,
            "jitter_scale": 0.65,
            "double_tap_prob": 0.12,
            "timing_scale": 0.60,
            "hesitation_prob": 0.04,
            "breaks_enabled": True,
            "active_min_m": 65,
            "active_max_m": 110,
            "break_min_m": 10,
            "break_max_m": 25,
            "close_game_on_break": True,
            "hourly_run_cap": 0,
            "low_stamina_rest": False,
            "rest_min_m": 180,
            "rest_max_m": 200,
            "per_cycle_refill_cap": 0,
            "sleep_window_enabled": False,
            "sleep_start_hour": 1,
            "sleep_end_hour": 8,
            "sleep_jitter_m": 25,
        },
        "REALISTIC": {
            "preset": "REALISTIC",
            "touch_hold_min_ms": 60,
            "touch_hold_max_ms": 145,
            "jitter_scale": 1.0,
            "double_tap_prob": 0.20,
            "timing_scale": 1.0,
            "hesitation_prob": 0.08,
            "breaks_enabled": True,
            "active_min_m": 45,
            "active_max_m": 90,
            "break_min_m": 15,
            "break_max_m": 45,
            "close_game_on_break": True,
            "hourly_run_cap": 0,
            "low_stamina_rest": False,
            "rest_min_m": 180,
            "rest_max_m": 200,
            "per_cycle_refill_cap": 0,
            "sleep_window_enabled": False,
            "sleep_start_hour": 1,
            "sleep_end_hour": 8,
            "sleep_jitter_m": 25,
        },
        "CAUTIOUS": {
            "preset": "CAUTIOUS",
            "touch_hold_min_ms": 75,
            "touch_hold_max_ms": 165,
            "jitter_scale": 1.25,
            "double_tap_prob": 0.25,
            "timing_scale": 1.40,
            "hesitation_prob": 0.14,
            "breaks_enabled": True,
            "active_min_m": 35,
            "active_max_m": 65,
            "break_min_m": 20,
            "break_max_m": 55,
            "close_game_on_break": True,
            "hourly_run_cap": 8,
            "low_stamina_rest": True,
            "rest_min_m": 180,
            "rest_max_m": 200,
            "per_cycle_refill_cap": 2,
            "sleep_window_enabled": False,
            "sleep_start_hour": 1,
            "sleep_end_hour": 8,
            "sleep_jitter_m": 25,
        },
    }

    SAFE_DOUBLE_TAP_TEMPLATES = frozenset({
        "next_btn.png",
        "ready_btn.png",
        "mission_complete.png",
        "pc_victory.png",
        "story_special_reward_ok.png",
        "pc_reward_ok.png",
        "ramen_level_up_ok.png",
        "challenge_btn.png",
        "depart_btn.png",
        "ramen_start_mission.png",
        "ramen_retry.png",
    })

    FORBIDDEN_DOUBLE_TAP_KEYWORDS = (
        "auto_off", "auto_on", "ninjutsu", "secret", "retreat", "back",
        "stamina", "refill", "pill", "pearl", "defeat", "summon",
        "present", "quicksave", "close",
    )

    AUTO_REENTRY_MODES = ("NINJA_ROAD_ONLY", "DUAL_MODE", "PHANTOM_CASTLE_ONLY", "TRIAL_MISSION_ONLY", "RAMEN_MISSION_ONLY", "STORY_GRINDER")

    @classmethod
    def normalize_humanizer_config(cls, raw_cfg=None) -> dict:
        cfg = raw_cfg if isinstance(raw_cfg, dict) else {}
        preset = str(cfg.get("preset", "REALISTIC") or "REALISTIC").strip().upper()
        if preset not in cls.HUMANIZER_PRESETS and preset != "CUSTOM":
            preset = "REALISTIC"
        base = dict(cls.HUMANIZER_PRESETS.get(preset, cls.HUMANIZER_PRESETS["REALISTIC"]))
        out = dict(base)
        out["preset"] = preset
        if preset in cls.HUMANIZER_PRESETS:
            return out

        def _int_v(k, lo, hi, default):
            try:
                return max(lo, min(hi, int(float(cfg.get(k, default)))))
            except Exception:
                return default

        def _flt_v(k, lo, hi, default):
            try:
                v = float(cfg.get(k, default))
                return max(lo, min(hi, v)) if math.isfinite(v) else default
            except Exception:
                return default

        def _bool_v(k, default):
            v = cfg.get(k, default)
            if isinstance(v, str):
                return v.strip().lower() in ("1", "true", "yes", "on")
            return bool(v)

        h_min = _int_v("touch_hold_min_ms", 0, 220, base["touch_hold_min_ms"])
        h_max = _int_v("touch_hold_max_ms", h_min, 240, max(h_min, base["touch_hold_max_ms"]))
        a_min = _int_v("active_min_m", 5, 600, base["active_min_m"])
        a_max = _int_v("active_max_m", a_min, 720, max(a_min, base["active_max_m"]))
        b_min = _int_v("break_min_m", 1, 360, base["break_min_m"])
        b_max = _int_v("break_max_m", b_min, 480, max(b_min, base["break_max_m"]))
        r_min = _int_v("rest_min_m", 15, 600, base["rest_min_m"])
        r_max = _int_v("rest_max_m", r_min, 720, max(r_min, base["rest_max_m"]))

        out.update({
            "preset": "CUSTOM",
            "touch_hold_min_ms": h_min,
            "touch_hold_max_ms": h_max,
            "jitter_scale": _flt_v("jitter_scale", 0.0, 2.0, base["jitter_scale"]),
            "double_tap_prob": _flt_v("double_tap_prob", 0.0, 0.50, base["double_tap_prob"]),
            "timing_scale": _flt_v("timing_scale", 0.0, 2.5, base["timing_scale"]),
            "hesitation_prob": _flt_v("hesitation_prob", 0.0, 0.35, base["hesitation_prob"]),
            "breaks_enabled": _bool_v("breaks_enabled", base["breaks_enabled"]),
            "active_min_m": a_min,
            "active_max_m": a_max,
            "break_min_m": b_min,
            "break_max_m": b_max,
            "close_game_on_break": _bool_v("close_game_on_break", base["close_game_on_break"]),
            "hourly_run_cap": _int_v("hourly_run_cap", 0, 60, base["hourly_run_cap"]),
            "low_stamina_rest": _bool_v("low_stamina_rest", base["low_stamina_rest"]),
            "rest_min_m": r_min,
            "rest_max_m": r_max,
            "per_cycle_refill_cap": _int_v("per_cycle_refill_cap", 0, 50, base["per_cycle_refill_cap"]),
            "sleep_window_enabled": _bool_v("sleep_window_enabled", base["sleep_window_enabled"]),
            "sleep_start_hour": _int_v("sleep_start_hour", 0, 23, base["sleep_start_hour"]),
            "sleep_end_hour": _int_v("sleep_end_hour", 0, 23, base["sleep_end_hour"]),
            "sleep_jitter_m": _int_v("sleep_jitter_m", 0, 60, base["sleep_jitter_m"]),
        })
        return out

    class _HardwareTouchDriver:
        """Writes genuine touchscreen input events via zero-fork binary stream over ADB exec, with sendevent/ADB fallback."""

        _SKIP_NAMES = ("joystick", "gamepad", "power", "sleep", "video", "keyboard", "kbd")
        _ERR_TOKENS = ("denied", "not found", "invalid", "could not", "read-only", "no such", "failed")

        def __init__(self):
            self._lock = threading.Lock()
            self._stream_conn = None
            self._stream_serial = ""
            self.reset()

        def close_stream(self):
            conn = getattr(self, "_stream_conn", None)
            self._stream_conn = None
            self._stream_serial = ""
            if conn is not None:
                try:
                    conn.close()
                except Exception:
                    pass

        def reset(self):
            self.close_stream()
            self.probed = False
            self.enabled = False
            self.device_path = ""
            self.device_name = ""
            self.protocol = ""
            self.min_x = 0
            self.max_x = 0
            self.min_y = 0
            self.max_y = 0
            self.has_btn_touch = False
            self.pressure_max = 0
            self.major_max = 0
            self.frac_sleep_ok = False
            self.ev_size = 0
            self.ev_fmt = ""
            self.binary_stream_ok = False
            self._tracking_id = 1

        @classmethod
        def _parse_getevent_candidates(cls, raw_text: str) -> list:
            blocks = re.split(r"(?=add device\s+\d+:)", str(raw_text or ""))
            cands = []
            for blk in blocks:
                m_dev = re.search(r"add device\s+\d+:\s*(/dev/input/event\d+)", blk)
                if not m_dev:
                    continue
                dev_path = m_dev.group(1).strip()
                m_name = re.search(r'name:\s*"([^"]*)"', blk)
                dev_name = m_name.group(1).strip() if m_name else dev_path
                low_name = dev_name.lower()
                if any(k in low_name for k in cls._SKIP_NAMES):
                    continue

                is_direct = "INPUT_PROP_DIRECT" in blk
                has_btn_touch = False
                m_key = re.search(r"KEY\s*\(0001\):(.*?)(?=\n\s*(?:REL|ABS|SW|MSC|LED|SND|FF|REP|input props):|\Z)", blk, re.S)
                if m_key:
                    tokens = [t.rstrip("*").upper() for t in m_key.group(1).split()]
                    has_btn_touch = ("014A" in tokens) or ("BTN_TOUCH" in tokens)

                abs_axes = {}
                m_abs = re.search(r"ABS\s*\(0003\):(.*?)(?=\n\s*(?:REL|SW|MSC|LED|SND|FF|REP|input props):|\Z)", blk, re.S)
                if m_abs:
                    for line in m_abs.group(1).splitlines():
                        m_ax = re.search(r"(?:^|\s)([0-9a-fA-F]{4})\s*:.*?min\s+(-?\d+),\s*max\s+(-?\d+)", line)
                        if m_ax:
                            code = m_ax.group(1).lower()
                            abs_axes[code] = (int(m_ax.group(2)), int(m_ax.group(3)))

                has_mt_x = "0035" in abs_axes and abs_axes["0035"][1] > abs_axes["0035"][0]
                has_mt_y = "0036" in abs_axes and abs_axes["0036"][1] > abs_axes["0036"][0]
                has_mt_slot = "002f" in abs_axes
                has_mt_tid = "0039" in abs_axes
                has_abs_x = "0000" in abs_axes and abs_axes["0000"][1] > abs_axes["0000"][0]
                has_abs_y = "0001" in abs_axes and abs_axes["0001"][1] > abs_axes["0001"][0]

                proto = ""
                tier = 99
                ax_x = ax_y = None
                if is_direct and has_mt_x and has_mt_y and has_mt_slot and has_mt_tid:
                    proto, tier, ax_x, ax_y = "MT_B", 1, abs_axes["0035"], abs_axes["0036"]
                elif has_mt_x and has_mt_y and has_mt_slot and has_mt_tid and ("mouse" not in low_name):
                    proto, tier, ax_x, ax_y = "MT_B", 2, abs_axes["0035"], abs_axes["0036"]
                elif has_mt_x and has_mt_y and (is_direct or "mouse" not in low_name):
                    proto, tier, ax_x, ax_y = "MT_A", 3, abs_axes["0035"], abs_axes["0036"]
                elif is_direct and has_abs_x and has_abs_y and has_btn_touch and ("mouse" not in low_name):
                    proto, tier, ax_x, ax_y = "SINGLE", 4, abs_axes["0000"], abs_axes["0001"]
                if not proto or ax_x is None or ax_y is None:
                    continue

                p_max = max(0, abs_axes["003a"][1]) if "003a" in abs_axes else 0
                maj_code = "0030" if "0030" in abs_axes else ("0031" if "0031" in abs_axes else "")
                m_max = max(0, abs_axes[maj_code][1]) if maj_code else 0
                cands.append({
                    "tier": tier,
                    "dev_path": dev_path,
                    "dev_name": dev_name,
                    "proto": proto,
                    "min_x": int(ax_x[0]),
                    "max_x": int(ax_x[1]),
                    "min_y": int(ax_y[0]),
                    "max_y": int(ax_y[1]),
                    "has_btn_touch": bool(has_btn_touch),
                    "pressure_max": int(p_max),
                    "major_max": int(m_max),
                })
            cands.sort(key=lambda c: c["tier"])
            return cands

        def probe(self, device, log_cb=None) -> bool:
            self.reset()
            self.probed = True
            if device is None:
                return False
            try:
                raw_ev = str(device.shell("getevent -p", timeout=5.0) or "")
            except Exception:
                return False

            cands = self._parse_getevent_candidates(raw_ev)
            if not cands:
                if log_cb:
                    log_cb("[Input] Hardware touch unavailable -> using ADB swipe fallback")
                return False

            chosen = cands[0]
            span_x = chosen["max_x"] - chosen["min_x"]
            span_y = chosen["max_y"] - chosen["min_y"]
            if span_x <= 0 or span_y <= 0 or span_x > span_y:
                if log_cb:
                    log_cb("[Input] Hardware touch unavailable (landscape digitizer bounds) -> using ADB swipe fallback")
                return False

            # Check orientation from dumpsys input / window displays to avoid transposed axes
            try:
                di = str(device.shell("dumpsys input 2>/dev/null | grep -iE 'SurfaceOrientation|orientation' | head -n 12", timeout=3.0) or "")
                if re.search(r"SurfaceOrientation:\s*[13]\b", di) or re.search(r"ROTATION_(?:90|270)\b", di):
                    if log_cb:
                        log_cb("[Input] Hardware touch unavailable (rotated display surface) -> using ADB swipe fallback")
                    return False
            except Exception:
                pass

            dev_path = chosen["dev_path"]
            if callable(getattr(device, "open_transport", None)):
                for sz, fmt in ((24, "<qqHHi"), (16, "<iiHHi")):
                    c = None
                    try:
                        c = device.open_transport(timeout=4.0)
                        c.send_command(f"exec:dd of={dev_path} bs={sz} count=1 2>&1; echo __RC=$?")
                        c.check_okay()
                        c.conn.sendall(struct.pack(fmt, 0, 0, 0, 0, 0))
                        out = str(c.read_until_close(encoding="utf-8") or "")
                        low_out = out.lower()
                        if "__RC=0" in out and not any(err in low_out for err in self._ERR_TOKENS):
                            self.ev_size = sz
                            self.ev_fmt = fmt
                            self.binary_stream_ok = True
                            break
                    except Exception:
                        pass
                    finally:
                        if c is not None:
                            try:
                                c.close()
                            except Exception:
                                pass

            if not self.binary_stream_ok:
                chk_cmd = (
                    f"sendevent {dev_path} 0 0 0; rc=$?; "
                    "sleep 0.01 >/dev/null 2>&1; slp=$?; "
                    "echo __HW_RC=$rc __SLP_RC=$slp"
                )
                try:
                    chk_out = str(device.shell(chk_cmd, timeout=5.0) or "")
                except Exception:
                    if log_cb:
                        log_cb("[Input] Hardware touch unavailable -> using ADB swipe fallback")
                    return False

                low_chk = chk_out.lower()
                if "__HW_RC=0" not in chk_out or any(err in low_chk for err in self._ERR_TOKENS):
                    if log_cb:
                        log_cb("[Input] Hardware touch unavailable -> using ADB swipe fallback")
                    return False
                self.frac_sleep_ok = ("__SLP_RC=0" in chk_out)

            self.device_path = dev_path
            self.device_name = chosen["dev_name"]
            self.protocol = chosen["proto"]
            self.min_x = chosen["min_x"]
            self.max_x = chosen["max_x"]
            self.min_y = chosen["min_y"]
            self.max_y = chosen["max_y"]
            self.has_btn_touch = chosen["has_btn_touch"]
            self.pressure_max = chosen["pressure_max"]
            self.major_max = chosen["major_max"]
            self.enabled = True
            if log_cb:
                mode_tag = f"stream-{self.ev_size}B, non-root" if self.binary_stream_ok else "non-root"
                log_cb(
                    f'[Input] Hardware touch active: {self.device_path} '
                    f'("{self.device_name}", {self.protocol} {self.max_x}x{self.max_y}, {mode_tag})'
                )
            return True

        def _map_xy(self, x, y, sw=EXPECTED_WIDTH, sh=EXPECTED_HEIGHT) -> tuple:
            nx = max(0.0, min(1.0, float(x) / max(1, int(sw) - 1)))
            ny = max(0.0, min(1.0, float(y) / max(1, int(sh) - 1)))
            hx = self.min_x + int(round(nx * (self.max_x - self.min_x)))
            hy = self.min_y + int(round(ny * (self.max_y - self.min_y)))
            hx = max(self.min_x, min(self.max_x, hx))
            hy = max(self.min_y, min(self.max_y, hy))
            return (hx, hy)

        def _point_events(self, hx: int, hy: int, is_down: bool = False, tid: int = 1) -> list:
            p = self.protocol
            if p == "MT_B":
                evs = [(3, 47, 0)]
                if is_down:
                    evs.append((3, 57, tid))
                evs.append((3, 53, hx))
                evs.append((3, 54, hy))
                if self.major_max > 0:
                    evs.append((3, 48, min(self.major_max, random.randint(4, 10))))
                if self.pressure_max > 0:
                    evs.append((3, 58, min(self.pressure_max, random.randint(35, 95))))
                if is_down and self.has_btn_touch:
                    evs.append((1, 330, 1))
                evs.append((0, 0, 0))
                return evs
            if p == "MT_A":
                evs = [(3, 53, hx), (3, 54, hy)]
                if self.major_max > 0:
                    evs.append((3, 48, min(self.major_max, random.randint(4, 10))))
                if self.pressure_max > 0:
                    evs.append((3, 58, min(self.pressure_max, random.randint(35, 95))))
                if is_down and self.has_btn_touch:
                    evs.append((1, 330, 1))
                evs.append((0, 2, 0))
                evs.append((0, 0, 0))
                return evs
            # SINGLE
            evs = [(3, 0, hx), (3, 1, hy)]
            if is_down:
                evs.append((1, 330, 1))
            evs.append((0, 0, 0))
            return evs

        def _up_events(self) -> list:
            p = self.protocol
            if p == "MT_B":
                evs = [(3, 47, 0), (3, 57, -1)]
                if self.has_btn_touch:
                    evs.append((1, 330, 0))
                evs.append((0, 0, 0))
                return evs
            if p == "MT_A":
                evs = [(0, 2, 0)]
                if self.has_btn_touch:
                    evs.append((1, 330, 0))
                evs.append((0, 0, 0))
                return evs
            return [(1, 330, 0), (0, 0, 0)]

        def _pack_events(self, events: list) -> bytes:
            fmt = self.ev_fmt or "<qqHHi"
            return b"".join(struct.pack(fmt, 0, 0, t, c, v) for t, c, v in events)

        def _emit_point_cmds(self, hx: int, hy: int, is_down: bool = False, tid: int = 1) -> list:
            return [f"$E {t} {c} {v}" for t, c, v in self._point_events(hx, hy, is_down=is_down, tid=tid)]

        def _emit_up_cmds(self) -> list:
            return [f"$E {t} {c} {v}" for t, c, v in self._up_events()]

        def _ensure_stream(self, device):
            serial = str(getattr(device, "serial", "") or "")
            conn = getattr(self, "_stream_conn", None)
            if conn is not None:
                if serial != self._stream_serial or getattr(conn, "closed", False):
                    self.close_stream()
                else:
                    sock = getattr(conn, "conn", None)
                    if sock is not None and callable(getattr(sock, "fileno", None)):
                        try:
                            fd = sock.fileno()
                            if isinstance(fd, int) and fd >= 0:
                                r, _, _ = select.select([sock], [], [], 0)
                                if r:
                                    self.close_stream()
                        except (OSError, ValueError):
                            self.close_stream()
            if self._stream_conn is None:
                c = device.open_transport(timeout=ADB_SOCKET_TIMEOUT)
                c.send_command(f"exec:cat > {self.device_path}")
                c.check_okay()
                sock = getattr(c, "conn", None)
                if sock is not None:
                    try:
                        sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                    except Exception:
                        pass
                    try:
                        sock.settimeout(ADB_SOCKET_TIMEOUT)
                    except Exception:
                        pass
                self._stream_conn = c
                self._stream_serial = serial
            return self._stream_conn

        def _send_frame(self, device, frame_bytes: bytes, allow_reopen: bool = True) -> bool:
            try:
                c = self._ensure_stream(device)
                c.conn.sendall(frame_bytes)
                return True
            except Exception:
                self.close_stream()
                if allow_reopen:
                    try:
                        c = self._ensure_stream(device)
                        c.conn.sendall(frame_bytes)
                        return True
                    except Exception:
                        self.close_stream()
                self.binary_stream_ok = False
                if not self.frac_sleep_ok:
                    self.enabled = False
                return False

        def _run_shell_checked(self, device, stmts: list) -> bool:
            cmd = f"E='sendevent {self.device_path}'; " + "; ".join(stmts)
            try:
                out = str(device.shell(cmd, timeout=ADB_SOCKET_TIMEOUT) or "").lower()
                if any(err in out for err in self._ERR_TOKENS):
                    self.enabled = False
                    return False
                return True
            except Exception:
                self.enabled = False
                return False

        def tap(self, device, x1, y1, x2, y2, hold_ms, sw=EXPECTED_WIDTH, sh=EXPECTED_HEIGHT) -> bool:
            if not self.enabled or device is None:
                return False
            with self._lock:
                tid = self._tracking_id
                self._tracking_id = (tid % 60000) + 1
                hx1, hy1 = self._map_xy(x1, y1, sw=sw, sh=sh)
                hx2, hy2 = self._map_xy(x2, y2, sw=sw, sh=sh)
                hold_s = max(0.035, min(0.320, float(hold_ms) / 1000.0))
                drifted = (hx2 != hx1 or hy2 != hy1)
                if self.binary_stream_ok:
                    down_bytes = self._pack_events(self._point_events(hx1, hy1, is_down=True, tid=tid))
                    if not self._send_frame(device, down_bytes, allow_reopen=True):
                        return False
                    if drifted:
                        t_a = hold_s * random.uniform(0.38, 0.55)
                        time.sleep(t_a)
                        move_bytes = self._pack_events(self._point_events(hx2, hy2, is_down=False, tid=tid))
                        self._send_frame(device, move_bytes, allow_reopen=False)
                        time.sleep(max(0.010, hold_s - t_a))
                    else:
                        time.sleep(hold_s)
                    up_bytes = self._pack_events(self._up_events())
                    return self._send_frame(device, up_bytes, allow_reopen=True)

            down_cmds = self._emit_point_cmds(hx1, hy1, is_down=True, tid=tid)
            up_cmds = self._emit_up_cmds()
            if self.frac_sleep_ok:
                seq = list(down_cmds)
                if drifted:
                    t_a = max(0.018, (hold_s * random.uniform(0.38, 0.55)) - 0.012)
                    t_b = max(0.018, (hold_s - t_a) - 0.012)
                    seq.append(f"sleep {t_a:.3f}")
                    seq.extend(self._emit_point_cmds(hx2, hy2, is_down=False, tid=tid))
                    seq.append(f"sleep {t_b:.3f}")
                else:
                    eff_wait = max(0.025, hold_s - 0.018)
                    seq.append(f"sleep {eff_wait:.3f}")
                seq.extend(up_cmds)
                return self._run_shell_checked(device, seq)

            if not self._run_shell_checked(device, down_cmds):
                return False
            if drifted:
                t_a = hold_s * 0.45
                time.sleep(t_a)
                if not self._run_shell_checked(device, self._emit_point_cmds(hx2, hy2, is_down=False, tid=tid)):
                    return False
                time.sleep(max(0.01, hold_s - t_a))
            else:
                time.sleep(hold_s)
            return self._run_shell_checked(device, up_cmds)

        def swipe(self, device, sx, sy, ex, ey, duration_sec, sw=EXPECTED_WIDTH, sh=EXPECTED_HEIGHT) -> bool:
            if not self.enabled or not self.binary_stream_ok or device is None:
                return False
            with self._lock:
                tid = self._tracking_id
                self._tracking_id = (tid % 60000) + 1
                dur = max(0.08, float(duration_sec))
                steps = max(8, min(28, int(round(dur / 0.014))))
                dx = float(ex) - float(sx)
                dy = float(ey) - float(sy)
                dist = math.hypot(dx, dy) or 1.0
                px = -dy / dist
                py = dx / dist
                bow_amp = random.uniform(-10.0, 10.0)

                hx0, hy0 = self._map_xy(sx, sy, sw=sw, sh=sh)
                if not self._send_frame(device, self._pack_events(self._point_events(hx0, hy0, is_down=True, tid=tid)), allow_reopen=True):
                    return False

                t0 = time.perf_counter()
                for i in range(1, steps + 1):
                    u = float(i) / float(steps)
                    ease = 0.35 * u + 0.65 * (u * u * (3.0 - 2.0 * u))
                    bow = bow_amp * math.sin(math.pi * u)
                    ix = float(sx) + dx * ease + px * bow
                    iy = float(sy) + dy * ease + py * bow
                    hx, hy = self._map_xy(ix, iy, sw=sw, sh=sh)
                    rem = (t0 + dur * u) - time.perf_counter()
                    if rem > 0.0005:
                        time.sleep(rem)
                    if not self._send_frame(device, self._pack_events(self._point_events(hx, hy, is_down=False, tid=tid)), allow_reopen=False):
                        try:
                            self._send_frame(device, self._pack_events(self._up_events()), allow_reopen=True)
                        except Exception:
                            pass
                        return False

                time.sleep(0.010)
                return self._send_frame(device, self._pack_events(self._up_events()), allow_reopen=True)

    @staticmethod
    def _build_rhythm_profile(seed_str: str = "") -> dict:
        """Derives subtle permanent per-PC timing/touch/offset multipliers so no two bots share identical averages."""
        try:
            seed = str(seed_str or "").strip().lower()
            if not seed:
                seed = f"{platform.node().strip().lower()}|{(os.environ.get('USERNAME') or os.environ.get('USER') or '').strip().lower()}"
            d = hashlib.sha256(f"bb-rhythm-v1|{seed}".encode("utf-8")).digest()
            return {
                "hold_offset_ms": int(-10 + round((d[0] / 255.0) * 24)),
                "timing_mult": round(0.86 + (d[1] / 255.0) * 0.32, 3),
                "jitter_bias_x": int(-3 + round((d[2] / 255.0) * 6)),
                "jitter_bias_y": int(-3 + round((d[3] / 255.0) * 6)),
                "dtap_mult": round(0.75 + (d[4] / 255.0) * 0.50, 3),
            }
        except Exception:
            return {
                "hold_offset_ms": 0,
                "timing_mult": 1.0,
                "jitter_bias_x": 0,
                "jitter_bias_y": 0,
                "dtap_mult": 1.0,
            }

    def __init__(self, log_callback, state_callback, loading_callback=None, device_callback=None):
        self.log_callback = log_callback
        self.state_callback = state_callback
        _raw_lc = loading_callback or (lambda *args: None)
        self.loading_callback = lambda p, txt="": _raw_lc(p, sanitize_stealth_text(txt))
        self.device_callback = device_callback

        self.running = False
        self.paused = False
        self.stop_now = False
        self.stop_after_current = False
        self.selected_mode = "DUAL_MODE"
        self.retreat_at_map = 0
        self.refill_mode = "NONE"
        self.max_refills = 0
        self.half_stamina = False
        self.mission_subtype = "MAT-R"
        self.mission_difficulty = "S"
        self.mission_stamina_cost = DEFAULT_MISSION_STAMINA

        # Runtime refill tracking
        self.unlimited_refills = False
        self.depletion_fallback = "WAIT"
        self.last_color_frame = None
        self.pills_depleted = False
        self.pills_2_depleted = False
        self.pills_3_depleted = False
        self.pearls_depleted = False
        self.refill_stage = "IDLE"
        self.refill_target_type = None
        self.refill_pill_clicks = 0
        self.refill_pearl_clicks = 0
        self.refill_last_step_at = 0.0

        self.adb = adbutils.AdbClient(host=ADB_HOST, port=ADB_PORT, socket_timeout=ADB_SOCKET_TIMEOUT)
        self.device = None
        self.preferred_serial = ""
        self.preferred_label = ""
        self.connection_retries = 0
        self._hw_touch = self._HardwareTouchDriver()
        self._raw_screencap_supported = True
        self._raw_fail_streak = 0
        self._ipc_capture = MuMuNemuIpcCapture()
        self._ipc_retry_after = 0.0

        self._tpl_lock = threading.Lock()
        self.template_cache = {}
        self.color_template_cache = {}
        self._frame_match_cache = {}
        self.missing_templates = []
        self.nr_map_templates = {}
        self.resumed_from_pause = False

        self.previous_fingerprint = None
        self.last_screen_change = time.monotonic()
        self.last_watchdog_log = 0.0
        self.watchdog_stuck_ticks = 0
        self.watchdog_recovery_attempts = 0

        self.last_action_at = defaultdict(float)
        self.last_action_label = "None"
        self.last_executable_action = None
        self.pending_transition = None

        self.navigation_attempts = 0
        self.carousel_rotations = 0
        self._carousel_sweep_dir = None
        self._carousel_sweep_target = None
        self._last_carousel_card = None
        self._last_carousel_strip = None
        self.consecutive_back_taps = 0
        self.home_menu_frames = 0
        self.pc_main_menu_reached = False
        self.leaving_pc = False
        self.returning_from_pc = False
        self.non_menu_streak = 0
        self.daily_reset_recovering = False
        self.daily_reset_started = 0.0
        self.helper_tap_attempts = 0
        self.live_fp_bank = 0
        self.last_capture_ms = 0.0
        self.last_capture_tier = "IDLE"
        self.frame_seq = 0
        self.active_game_package = None
        self.last_crash_relaunch_at = 0.0
        self.data_update_downloading = False
        self.live_nr_next_at = 0.0
        self.live_pc_next_at = 0.0
        self.live_mission_next_at = 0.0
        self.humanizer = self.normalize_humanizer_config()
        self.is_on_scheduled_break = False
        self.break_resume_epoch = 0.0
        self.break_reason = ""
        self._break_relaunch_pending = False
        self._run_completion_times = deque()
        self._active_window_start_mono = 0.0
        self._active_window_limit_sec = 0.0
        self._cycle_refills_used = 0
        self._hourly_cap_jitter = 0
        self._hourly_cap_rolled_at = 0.0
        self._pending_inter_run_pause = False
        self._rhythm_profile = self._build_rhythm_profile()
        self._sleep_drift_day = ""
        self._sleep_start_drift_sec = 0.0
        self._sleep_end_drift_sec = 0.0
        self._last_carousel_card = None
        self._reset_reentry_memory()

        self.stats = self._fresh_stats()

    def _fresh_stats(self):
        return {
            "start_time": time.time(),
            "nr_completed": 0,
            "nr_retreats": 0,
            "nr_wipes": 0,
            "wipe_stages": [],
            "all_run_final_stages": [],
            "total_nr_maps": 0,
            "pc_battles": 0,
            "pc_victories": 0,
            "pc_losses": 0,
            "pc_cycles": 0,
            "mission_runs": 0,
            "pills_spent": 0,
            "pearls_spent": 0,
            "friend_summons": 0,
            "daily_resets": 0,
            "crash_recoveries": 0,
            "run_splits": [],
        }

    def log(self, message):
        self.log_callback(f"[{time.strftime('%H:%M:%S')}] {sanitize_stealth_text(message)}")

    def update_ui(self, status_text=None):
        snapshot = dict(self.stats)
        snapshot["all_run_final_stages"] = list(self.stats["all_run_final_stages"])
        snapshot["wipe_stages"] = list(self.stats["wipe_stages"])
        snapshot["run_splits"] = list(self.stats.get("run_splits", []))
        st = sanitize_stealth_text(status_text) if status_text else status_text
        self.state_callback(st, snapshot, self.running, self.paused)

    # -------------------- PC TIMERS & UTC SERVER LIMITS -----------------
    def get_timer_file(self):
        if self.device is not None:
            clean_serial = re.sub(r"[^a-zA-Z0-9_-]", "_", str(self.device.serial))
            dev_file = os.path.join(BASE_DIR, f"tower_sync_{clean_serial}.txt")
            if os.path.exists(dev_file) or not os.path.exists(TIMER_FILE):
                return dev_file
        return TIMER_FILE

    def get_pc_limits_file(self):
        if self.device is not None:
            clean_serial = re.sub(r"[^a-zA-Z0-9_-]", "_", str(self.device.serial))
            dev_file = os.path.join(BASE_DIR, f"tower_caps_{clean_serial}.json")
            if os.path.exists(dev_file) or not os.path.exists(PC_LIMITS_FILE):
                return dev_file
        return PC_LIMITS_FILE

    def load_last_pc_time(self):
        try:
            with open(self.get_timer_file(), "r") as f:
                return float(f.read().strip())
        except (OSError, ValueError):
            return 0.0

    def save_last_pc_time(self, timestamp):
        try:
            with open(self.get_timer_file(), "w") as f:
                f.write(str(timestamp))
        except OSError as e:
            self.log(f"[Warning] Could not save PC timer: {e}")

    @staticmethod
    def _current_utc_day_str(now_epoch=None):
        """Returns YYYY-MM-DD in UTC so daily caps reset at 00:00 UTC (12:00 AM London GMT) worldwide."""
        return time.strftime("%Y-%m-%d", time.gmtime(now_epoch if now_epoch is not None else time.time()))

    def load_pc_limits(self):
        now = time.time()
        utc_day = self._current_utc_day_str(now)
        try:
            with open(self.get_pc_limits_file(), "r", encoding="utf-8") as f:
                data = json.load(f)
            hourly_ts = [float(t) for t in data.get("hourly_timestamps", []) if (now - float(t)) < 3600.0]
            saved_day = str(data.get("day", utc_day))
            daily_count = int(data.get("daily_count", 0)) if saved_day == utc_day else 0
            return deque(sorted(hourly_ts)), daily_count, utc_day
        except Exception:
            return deque(), 0, utc_day

    def save_pc_limits(self, hourly_dq, daily_count, day_str):
        try:
            with open(self.get_pc_limits_file(), "w", encoding="utf-8") as f:
                json.dump(
                    {
                        "day": day_str,
                        "daily_count": int(daily_count),
                        "hourly_timestamps": list(hourly_dq),
                    },
                    f,
                )
        except OSError as e:
            self.log(f"[Warning] Could not save PC limits: {e}")

    def check_pc_server_cap(self, hourly_dq, daily_count, limit_day):
        now = time.time()
        utc_day = self._current_utc_day_str(now)
        if limit_day != utc_day:
            limit_day = utc_day
            daily_count = 0

        while hourly_dq and (now - hourly_dq[0]) >= 3600.0:
            hourly_dq.popleft()

        if daily_count >= MAX_PC_DAILY:
            gt = time.gmtime(now)
            next_utc_reset = float(
                calendar.timegm((gt.tm_year, gt.tm_mon, gt.tm_mday + 1, 0, 1, 0, 0, 0, 0))
            )
            return False, next_utc_reset, f"daily limit ({daily_count}/{MAX_PC_DAILY})", daily_count, limit_day

        if len(hourly_dq) >= MAX_PC_HOURLY:
            resume_epoch = hourly_dq[0] + 3602.0
            return False, resume_epoch, f"hourly limit ({len(hourly_dq)}/{MAX_PC_HOURLY})", daily_count, limit_day

        return True, 0.0, "", daily_count, limit_day

    def _discover_blazing_package(self) -> str:
        if self.device is None:
            return self.active_game_package or "com.reblazing.nbrc"
        if getattr(self, "_cached_blazing_pkg", ""):
            self.active_game_package = self._cached_blazing_pkg
            return self._cached_blazing_pkg
        try:
            out = self.device.shell("pm list packages", timeout=3.5) or ""
            pkgs = [ln.split(":", 1)[1].strip() for ln in out.splitlines() if ln.startswith("package:")]
            for exact in ("com.reblazing.nbrc", "com.bandainamcoent.narutoblazingna", "com.bandainamcoent.narutoblazingjp"):
                if exact in pkgs:
                    self._cached_blazing_pkg = exact
                    self.active_game_package = exact
                    return exact
            for p in pkgs:
                pl = p.lower()
                if any(tok in pl for tok in ("reblazing", "narutoblazing", "nbrc")):
                    self._cached_blazing_pkg = p
                    self.active_game_package = p
                    return p
        except Exception:
            pass
        return self.active_game_package or "com.reblazing.nbrc"

    def _detect_foreground_package(self) -> str:
        if self.device is None:
            return ""
        try:
            out = self.device.shell("dumpsys window", timeout=2.5) or ""
            launcher_words = (
                "launcher", "lawnchair", "home", "systemui", "settings", "inputmethod",
                "nexuslauncher", "trebuchet", "miui.home", "ldmnq", "mumu", "bluestacks",
                "nox", "vending", "gms", "webview", "packageinstaller", "permissioncontroller", "quickstep",
            )
            for line in out.splitlines():
                if "mCurrentFocus" in line or "mFocusedApp" in line:
                    m = re.search(r"([A-Za-z0-9_]+(?:\.[A-Za-z0-9_]+)+)/", line)
                    if m:
                        pkg = m.group(1)
                        if not any(lw in pkg.lower() for lw in launcher_words):
                            self.active_game_package = pkg
                        return pkg
        except Exception:
            pass
        return ""

    def _try_crash_relaunch(self, reason="launcher detected") -> bool:
        if getattr(self, "is_on_scheduled_break", False):
            return False
        if not self.active_game_package or self.device is None:
            return False
        now = time.monotonic()
        if (now - self.last_crash_relaunch_at) < 30.0 or self.stats.get("crash_recoveries", 0) >= 10:
            return False
        fg = self._detect_foreground_package()
        if fg == self.active_game_package:
            return False
        try:
            self.device.shell(f"monkey -p {self.active_game_package} -c android.intent.category.LAUNCHER 1", timeout=4.0)
            self.last_crash_relaunch_at = now
            self.stats["crash_recoveries"] = self.stats.get("crash_recoveries", 0) + 1
            self.daily_reset_recovering = True
            self.daily_reset_started = now
            self.log(f"[Crash Recovery] Game closed ({reason}) — relaunching {self.active_game_package}...")
            self.update_ui("Recovering from App Crash")
            self._human_sleep(5.0)
            return True
        except Exception:
            return False

    def release_current_device(self):
        """Releases the device lock if owned by this process."""
        if getattr(self, "_ipc_capture", None) is not None:
            self._ipc_capture.disconnect()
        if getattr(self, "_hw_touch", None) is not None:
            self._hw_touch.reset()
        if self.device is not None:
            release_device(self.device.serial)
            self.device = None

    def _probe_hardware_touch(self):
        try:
            self._hw_touch.probe(self.device, log_cb=self.log)
        except Exception:
            if getattr(self, "_hw_touch", None) is not None:
                self._hw_touch.reset()

    def set_preferred_device(self, serial: str, label: str = ""):
        """Pins this engine to a specific emulator ADB serial (or empty for Auto)."""
        target = str(serial or "").strip()
        self.preferred_serial = target
        self.preferred_label = str(label or "").strip()
        if self.device is not None and target and self.device.serial != target:
            self.release_current_device()
            self.active_game_package = None

    # ------------------------- ADB HANDLING -------------------------
    def _attach_bounded_adb_timeouts(self, dev):
        if dev is None or getattr(dev, "_bb_bounded_timeouts", False):
            return
        orig_shell = dev.shell
        def _bounded_shell(cmdargs, stream=False, timeout=ADB_SOCKET_TIMEOUT, encoding="utf-8", rstrip=True):
            eff = ADB_SOCKET_TIMEOUT if (timeout is None or timeout > ADB_SOCKET_TIMEOUT) else timeout
            return orig_shell(cmdargs, stream=stream, timeout=eff, encoding=encoding, rstrip=rstrip)
        orig_open = dev.open_transport
        def _bounded_open_transport(command=None, timeout=ADB_SOCKET_TIMEOUT):
            eff = ADB_SOCKET_TIMEOUT if (timeout is None or timeout > ADB_SOCKET_TIMEOUT) else timeout
            return orig_open(command=command, timeout=eff)
        dev.shell = _bounded_shell
        dev.open_transport = _bounded_open_transport
        dev._bb_bounded_timeouts = True

    def connect_emulator(self, report_loading: bool = False):
        def _emit_loading(pct, text):
            if report_loading:
                self.loading_callback(pct, text)

        _emit_loading(0.12, "Connecting to ADB server (127.0.0.1)...")
        if self.device is not None and self.preferred_serial and self.device.serial != self.preferred_serial:
            self.release_current_device()
            self.active_game_package = None

        last_wrong_res_only = False
        for attempt in range(1, MAX_ADB_RETRIES + 1):
            if self.stop_now:
                return False
            last_wrong_res_only = False
            try:
                # If already assigned and responsive, verify resolution, claim and proceed
                if self.device is not None and (not self.preferred_serial or self.device.serial == self.preferred_serial):
                    try:
                        _emit_loading(0.20, f"Checking device ({self.device.serial})...")
                        cur_res = get_adb_device_resolution(self.device, timeout=2.5)
                        if cur_res is not None and not is_expected_resolution(cur_res):
                            self.log(
                                f"[ADB] Releasing {self.device.serial} ({cur_res[0]}x{cur_res[1]} != {EXPECTED_WIDTH}x{EXPECTED_HEIGHT})."
                            )
                            self.release_current_device()
                        if self.device is not None:
                            self.device.shell("echo connected", timeout=ADB_SOCKET_TIMEOUT)
                            self._cached_blazing_pkg = ""
                            self._discover_blazing_package()
                            claim_device(self.device.serial)
                            self._raw_screencap_supported = True
                            self._raw_fail_streak = 0
                            if not self.active_game_package:
                                self._detect_foreground_package()
                            if not self._hw_touch.probed:
                                self._probe_hardware_touch()
                            _emit_loading(0.70, f"Connected to {self.device.serial}")
                            if self.device_callback:
                                self.device_callback(self.device.serial)
                            return True
                    except Exception:
                        pass

                if self.preferred_serial:
                    disp_target = self.preferred_label or self.preferred_serial
                    _emit_loading(0.25, f"Connecting to {disp_target}...")
                    try:
                        self.adb.connect(self.preferred_serial, timeout=2.0)
                    except Exception:
                        pass
                    all_devices = self.adb.device_list()
                    target_dev = next((d for d in all_devices if d.serial == self.preferred_serial), None)
                    if target_dev is None:
                        self.log(f"[ADB] Target instance {self.preferred_serial} not found (attempt {attempt}/{MAX_ADB_RETRIES})...")
                        if attempt < MAX_ADB_RETRIES and not self.stop_now:
                            if attempt >= 2:
                                self.log("[ADB] Resetting stale ADB bridge to recover emulator...")
                                recover_stale_adb_bridge(self.adb, target_serial=self.preferred_serial, hard_restart=True)
                            time.sleep(ADB_RETRY_DELAY)
                            continue
                        _emit_loading(-1.0, f"⚠️ Selected emulator ({disp_target}) is not reachable!")
                        return False

                    t_res = get_adb_device_resolution(target_dev, timeout=2.5)
                    if not is_expected_resolution(t_res):
                        res_txt = f"{t_res[0]}x{t_res[1]}" if t_res else "unknown"
                        self.log(
                            f"[ADB] Selected emulator {disp_target} is {res_txt}; requires {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}."
                        )
                        _emit_loading(-1.0, f"⚠️ {disp_target} is {res_txt} (requires {EXPECTED_WIDTH}x{EXPECTED_HEIGHT})!")
                        return False

                    is_claimed, owner_pid = is_device_claimed_by_other(target_dev.serial)
                    if is_claimed:
                        self.log(f"[ADB] Selected instance {target_dev.serial} is already in use by Butler PID {owner_pid}.")
                        _emit_loading(-1.0, f"⚠️ {target_dev.serial} is claimed by another Butler window!")
                        return False

                    chosen_device = target_dev
                else:
                    # Rapidly probe open emulator ports concurrently (~0.15s)
                    _emit_loading(0.25, "Scanning for active emulators...")
                    open_ports = probe_open_emulator_ports()
                    total_open = max(1, len(open_ports))
                    for idx, port in enumerate(open_ports):
                        if self.stop_now:
                            return False
                        port_progress = 0.25 + (idx / total_open) * 0.35
                        _emit_loading(port_progress, f"Connecting to emulator port {port}...")
                        try:
                            self.adb.connect(f"{ADB_HOST}:{port}", timeout=2.0)
                        except Exception:
                            pass

                    all_devices = self.adb.device_list()
                    if not all_devices and attempt < MAX_ADB_RETRIES:
                        self.log("[ADB] Resetting stale ADB bridge to recover emulator...")
                        recover_stale_adb_bridge(self.adb, hard_restart=(attempt >= 2))
                        for port in probe_open_emulator_ports():
                            try:
                                self.adb.connect(f"{ADB_HOST}:{port}", timeout=2.0)
                            except Exception:
                                pass
                        all_devices = self.adb.device_list()
                    if not all_devices:
                        raise RuntimeError("No ADB devices detected")

                    res_by_serial = probe_devices_resolutions(all_devices, timeout=2.5)
                    matching_devices = []
                    wrong_res = []
                    for d in all_devices:
                        d_res = res_by_serial.get(d.serial)
                        if is_expected_resolution(d_res):
                            matching_devices.append(d)
                        else:
                            wrong_res.append((d.serial, d_res))

                    if wrong_res:
                        ignored_txt = ", ".join(
                            f"{s} ({r[0]}x{r[1]})" if r else f"{s} (unknown)"
                            for s, r in wrong_res
                        )
                        self.log(
                            f"[ADB] Ignored {len(wrong_res)} non-{EXPECTED_WIDTH}x{EXPECTED_HEIGHT} emulator(s): {ignored_txt}"
                        )

                    if not matching_devices:
                        last_wrong_res_only = True
                        raise RuntimeError(f"No {EXPECTED_WIDTH}x{EXPECTED_HEIGHT} emulator found")

                    # Filter out matching devices currently claimed by another active Butler window
                    available_devices = []
                    my_serial = self.device.serial if self.device is not None else None

                    for d in matching_devices:
                        is_claimed, _ = is_device_claimed_by_other(d.serial)
                        if not is_claimed:
                            available_devices.append(d)

                    if not available_devices:
                        claimed_info = ", ".join(
                            f"{d.serial} (in use by Butler PID {is_device_claimed_by_other(d.serial)[1]})"
                            for d in matching_devices
                        )
                        self.log(f"[ADB] All {len(matching_devices)} detected {EXPECTED_WIDTH}x{EXPECTED_HEIGHT} emulator(s) are in use: {claimed_info}")
                        _emit_loading(-1.0, "⚠️ All matching emulators are currently claimed by other Butler windows!")
                        return False

                    def _auto_dev_rank(dev):
                        s = str(getattr(dev, "serial", "") or "")
                        m = re.search(r":(\d+)$", s)
                        if m:
                            p = int(m.group(1))
                            if p >= 16384 and (p - 16384) % 32 == 0:
                                return (0, p, s)
                            if p == 7555:
                                return (2, p, s)
                            if p in (5555, 5557, 5559, 5561, 5563, 5565):
                                return (3, p, s)
                            return (1, p, s)
                        return (4, 0, s)

                    available_devices.sort(key=_auto_dev_rank)

                    # Prefer previously assigned device if still available, else first free 720x1280 instance
                    chosen_device = next(
                        (d for d in available_devices if d.serial == my_serial),
                        available_devices[0],
                    )

                if self.device is not None and self.device.serial != chosen_device.serial:
                    self.release_current_device()
                self._hw_touch.reset()
                self._ipc_capture.disconnect()
                self._ipc_retry_after = 0.0

                claim_device(chosen_device.serial)
                self._attach_bounded_adb_timeouts(chosen_device)
                self.device = chosen_device
                _emit_loading(0.68, f"Found device {self.device.serial}...")
                _emit_loading(0.74, f"Handshaking with {self.device.serial}...")
                self.device.shell("echo connected", timeout=ADB_SOCKET_TIMEOUT)
                self._cached_blazing_pkg = ""
                self._discover_blazing_package()

                if self.device_callback:
                    self.device_callback(self.device.serial)

                active_count = count_active_butler_instances()
                total_detected = len(matching_devices) if not self.preferred_serial else len(all_devices)

                self.log(f"[ADB] Connected to {self.device.serial}")
                if active_count > 1 or total_detected > 1:
                    self.log(f"⚡ [Multi-Instance Active] Assigned slot: {self.device.serial} | Active Butlers: {active_count} | Detected Emulators: {total_detected}")
                    self.log("⚠️ [MULTI-INSTANCE ADVISORY] Running multiple emulators simultaneously consumes heavy CPU, GPU & RAM.")
                    self.log("   Recommended to prevent crashes / freezes:")
                    self.log("   • Cap emulator display to 30 FPS in emulator settings (avoid 60+ FPS mode).")
                    self.log("   • Allocate 2 CPU Cores and 2 GB RAM per emulator instance.")
                    self.log("   • Close unused browser tabs and heavy background apps.")

                self._raw_screencap_supported = True
                self._raw_fail_streak = 0
                self._detect_foreground_package()
                self._probe_hardware_touch()
                _emit_loading(0.78, f"Connected to {self.device.serial}!")
                return True
            except Exception as e:
                self.log(f"[ADB] Attempt {attempt}/{MAX_ADB_RETRIES}: {e}")

            self.connection_retries += 1
            if attempt < MAX_ADB_RETRIES and not self.stop_now:
                _emit_loading(0.55, f"Retrying ADB connection ({attempt}/{MAX_ADB_RETRIES})...")
            time.sleep(ADB_RETRY_DELAY)

        if last_wrong_res_only:
            _emit_loading(-1.0, f"⚠️ No {EXPECTED_WIDTH}x{EXPECTED_HEIGHT} emulator found! Set emulator to {EXPECTED_WIDTH}x{EXPECTED_HEIGHT} Portrait.")
        else:
            _emit_loading(-1.0, "⚠️ No ADB device found! Start emulator & enable ADB.")
        return False

    # ------------------------- TEMPLATE CACHE -----------------------
    def get_template(self, rel_path, optional=False):
        if rel_path in self.template_cache:
            cached = self.template_cache[rel_path]
            if cached is None and not optional and rel_path not in self.missing_templates:
                self.missing_templates.append(rel_path)
            return cached

        with self._tpl_lock:
            if rel_path in self.template_cache:
                cached = self.template_cache[rel_path]
                if cached is None and not optional and rel_path not in self.missing_templates:
                    self.missing_templates.append(rel_path)
                return cached

            norm = rel_path.replace("\\", "/")
            raw_bytes = ASSET_VAULT.get_bytes(norm)
            if not raw_bytes:
                self.template_cache[rel_path] = None
                if not optional and rel_path not in self.missing_templates:
                    self.missing_templates.append(rel_path)
                return None

            try:
                file_buf = np.frombuffer(raw_bytes, dtype=np.uint8)
                decoded = cv2.imdecode(file_buf, cv2.IMREAD_GRAYSCALE) if file_buf.size > 0 else None
                if decoded is not None and decoded.ndim == 2 and decoded.size > 0:
                    array = np.ascontiguousarray(decoded, dtype=np.uint8)
                else:
                    with Image.open(io.BytesIO(raw_bytes)) as image:
                        with image.convert("L") as grayscale:
                            array = np.ascontiguousarray(np.array(grayscale, copy=True), dtype=np.uint8)
                if array.ndim != 2 or array.size == 0:
                    raise ValueError("Empty or invalid grayscale image")

                h, w = array.shape
                item = {
                    "image": array,
                    "width": w,
                    "height": h,
                    "roi": TEMPLATE_ROI.get(rel_path),
                    "letter_mask": None,
                    "fg_mask": None,
                    "ink_mask": None,
                    "digit_box": None,
                    "clean_digit": None,
                }

                if norm.endswith("title_screen.png"):
                    fg_mask = (array > 170).astype(np.uint8) * 255
                    ink_mask = (array < 45).astype(np.uint8) * 255
                    if int(np.count_nonzero(fg_mask)) >= 50 and int(np.count_nonzero(ink_mask)) >= 50:
                        item["letter_mask"] = cv2.bitwise_or(fg_mask, ink_mask)
                        item["fg_mask"] = fg_mask > 0
                        item["ink_mask"] = ink_mask > 0

                if "nr_maps/" in norm:
                    variants = []
                    for sc in (1.0, 0.95, 0.91):
                        if sc == 1.0:
                            v_arr = array
                        else:
                            sw_v = max(8, int(round(w * sc)))
                            sh_v = max(8, int(round(h * sc)))
                            v_arr = cv2.resize(array, (sw_v, sh_v), interpolation=cv2.INTER_AREA)
                        vh, vw = v_arr.shape
                        dy1 = max(0, int(round(vh * 0.10)))
                        dy2 = min(vh, int(round(vh * 0.92)))
                        dx1 = max(0, int(round(vw * 0.40)))
                        dx2 = min(vw, int(round(vw * 0.76)))
                        if (dy2 - dy1) >= 8 and (dx2 - dx1) >= 6:
                            variants.append((v_arr, (dy1, dy2, dx1, dx2), normalize_hud_digits(v_arr[dy1:dy2, dx1:dx2])))
                    item["map_variants"] = variants
                    if variants:
                        item["digit_box"] = variants[0][1]
                        item["clean_digit"] = variants[0][2]

                self.template_cache[rel_path] = item
                return item
            except Exception as e:
                self.log(f"[Template Error] {rel_path}: {e}")
                self.template_cache[rel_path] = None
                if not optional and rel_path not in self.missing_templates:
                    self.missing_templates.append(rel_path)
                return None

    def get_template_bgr(self, rel_path, optional=True):
        if rel_path in self.color_template_cache:
            return self.color_template_cache[rel_path]
        with self._tpl_lock:
            if rel_path in self.color_template_cache:
                return self.color_template_cache[rel_path]
            norm = rel_path.replace("\\", "/")
            raw_bytes = ASSET_VAULT.get_bytes(norm)
            if not raw_bytes:
                self.color_template_cache[rel_path] = None
                return None
            try:
                file_buf = np.frombuffer(raw_bytes, dtype=np.uint8)
                decoded = cv2.imdecode(file_buf, cv2.IMREAD_COLOR) if file_buf.size > 0 else None
                if decoded is None or decoded.ndim != 3 or decoded.size == 0:
                    raise ValueError("Invalid color template")
                arr = np.ascontiguousarray(decoded, dtype=np.uint8)
                h, w = arr.shape[:2]
                item = {"image": arr, "width": w, "height": h, "roi": TEMPLATE_ROI.get(rel_path)}
                self.color_template_cache[rel_path] = item
                return item
            except Exception:
                self.color_template_cache[rel_path] = None
                return None

    def _get_last_bgr_720(self, fallback_gray=None):
        bgr = getattr(self, "last_color_frame", None)
        if bgr is None or getattr(bgr, "size", 0) == 0:
            if fallback_gray is None:
                return None
            bgr = cv2.cvtColor(fallback_gray, cv2.COLOR_GRAY2BGR)
        h, w = bgr.shape[:2]
        if (w, h) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
            return cv2.resize(bgr, (EXPECTED_WIDTH, EXPECTED_HEIGHT), interpolation=cv2.INTER_AREA)
        return bgr

    def match_template_bgr(self, bgr, rel_path, roi=None, optional=True):
        if bgr is None or getattr(bgr, "size", 0) == 0:
            return None
        tpl = self.get_template_bgr(rel_path, optional=optional)
        if tpl is None:
            return None
        tw, th = tpl["width"], tpl["height"]
        eff_roi = roi if roi is not None else tpl.get("roi")
        bh, bw = bgr.shape[:2]
        if eff_roi is not None:
            rx1 = max(0, min(bw - 1, int(eff_roi[0])))
            ry1 = max(0, min(bh - 1, int(eff_roi[1])))
            rx2 = max(rx1 + 1, min(bw, int(eff_roi[2])))
            ry2 = max(ry1 + 1, min(bh, int(eff_roi[3])))
            area = bgr[ry1:ry2, rx1:rx2]
        else:
            rx1, ry1 = 0, 0
            area = bgr
        if area.shape[0] < th or area.shape[1] < tw:
            return None
        res = cv2.matchTemplate(area, tpl["image"], cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(res)
        if not np.isfinite(max_val):
            return None
        return (float(max_val), (int(max_loc[0] + rx1), int(max_loc[1] + ry1)), tw, th)

    def _get_reentry_cache_files(self) -> tuple:
        clean_serial = "default"
        if self.device is not None and getattr(self.device, "serial", None):
            clean_serial = re.sub(r"[^a-zA-Z0-9_-]", "_", str(self.device.serial))
        json_p = os.path.join(BASE_DIR, f"node_cache_{clean_serial}.json")
        png_p = os.path.join(BASE_DIR, f"node_crop_{clean_serial}.png")
        return json_p, png_p

    def _reset_reentry_memory(self):
        self._reentry_title = ""
        self._reentry_rank = ""
        self._reentry_em_tab = ""
        self._reentry_weekly_key = ""
        self._reentry_trial_elem = ""
        self._reentry_story_hard = False
        self._reentry_banner_bgr = None
        self._reentry_title_learned = False
        self._story_nav_toggled = False
        self._nav_scroll_count = 0
        self._nav_tab_queue = []
        self._nav_tab_idx = 0
        self._nav_last_list_gray = None
        self._nav_diff_scrolled = False
        self._nav_peek_mode = False
        self._nav_peek_active = False
        self._nav_peeked_sigs = []
        self._nav_peek_attempts = 0
        self._nav_peek_need_top_reset = False

    def _save_reentry_cache(self):
        try:
            json_p, png_p = self._get_reentry_cache_files()
            payload = {
                "selected_mode": self.selected_mode,
                "mission_subtype": self.mission_subtype,
                "mission_difficulty": self.mission_difficulty,
                "title": self._reentry_title,
                "rank": self._reentry_rank,
                "em_tab": self._reentry_em_tab,
                "weekly_key": self._reentry_weekly_key,
                "trial_elem": self._reentry_trial_elem,
                "story_hard": bool(self._reentry_story_hard),
            }
            with open(json_p, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2)
            if self._reentry_banner_bgr is not None and getattr(self._reentry_banner_bgr, "size", 0) > 0:
                cv2.imwrite(png_p, self._reentry_banner_bgr)
            elif os.path.isfile(png_p):
                try:
                    os.remove(png_p)
                except OSError:
                    pass
        except Exception:
            pass

    def _load_reentry_cache(self):
        self._reset_reentry_memory()
        try:
            json_p, png_p = self._get_reentry_cache_files()
            if not os.path.isfile(json_p):
                return
            with open(json_p, "r", encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, dict):
                return
            if data.get("selected_mode") != self.selected_mode:
                return
            if self.selected_mode == "RAMEN_MISSION_ONLY":
                if str(data.get("mission_subtype", "")) != str(self.mission_subtype):
                    return
                if str(data.get("mission_difficulty", "")) != str(self.mission_difficulty):
                    return
            elif self.selected_mode == "TRIAL_MISSION_ONLY":
                if str(data.get("mission_difficulty", "")) != str(self.mission_difficulty):
                    return
                explicit_el = self._resolve_trial_element(allow_learned=False)
                cached_el = str(data.get("trial_elem", "")).upper()
                if explicit_el and cached_el and explicit_el != cached_el:
                    return
            elif self.selected_mode == "STORY_GRINDER":
                if str(data.get("mission_subtype", "")) != str(self.mission_subtype):
                    return
                if str(data.get("mission_difficulty", "")) != str(self.mission_difficulty):
                    return
            self._reentry_title = str(data.get("title", "") or "")
            self._reentry_rank = str(data.get("rank", "") or "")
            self._reentry_em_tab = str(data.get("em_tab", "") or "")
            self._reentry_weekly_key = str(data.get("weekly_key", "") or "")
            self._reentry_trial_elem = str(data.get("trial_elem", "") or "")
            self._reentry_story_hard = bool(data.get("story_hard", False))
            if os.path.isfile(png_p):
                buf = np.fromfile(png_p, dtype=np.uint8)
                im = cv2.imdecode(buf, cv2.IMREAD_COLOR) if buf.size > 0 else None
                if im is not None and im.size > 0:
                    self._reentry_banner_bgr = im
            if self._reentry_title or self._reentry_weekly_key or self._reentry_trial_elem or self._reentry_banner_bgr is not None:
                self._reentry_title_learned = True
        except Exception:
            pass

    @staticmethod
    def _detect_active_em_tab(bgr) -> str:
        """Returns 'Weekly', 'Impact', or 'Event' when on Emergency Mission list, else ''."""
        if bgr is None or getattr(bgr, "size", 0) == 0:
            return ""
        h, w = bgr.shape[:2]
        if (w, h) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
            bgr = cv2.resize(bgr, (EXPECTED_WIDTH, EXPECTED_HEIGHT), interpolation=cv2.INTER_AREA)
        best_tab = ""
        best_score = -999.0
        second_score = -999.0
        for tab_name, (x1, y1, x2, y2) in EM_TAB_ROIS.items():
            patch = bgr[y1:y2, x1:x2]
            if patch.size == 0:
                continue
            b_m, _g_m, r_m = patch.mean(axis=(0, 1))
            diff = float(r_m - b_m)
            if diff > best_score:
                second_score = best_score
                best_score = diff
                best_tab = tab_name
            elif diff > second_score:
                second_score = diff
        if best_score >= 45.0 and (best_score - second_score) >= 25.0:
            return best_tab
        return ""

    @staticmethod
    def _match_mini_banner_on_list(bgr, mini_bgr, scales=(1.38, 1.43, 1.48), thresh: float = 0.78):
        """Matches a downscaled Difficulty-screen mini banner against the full Mission List in color."""
        if bgr is None or mini_bgr is None or getattr(bgr, "size", 0) == 0 or getattr(mini_bgr, "size", 0) == 0:
            return None
        h, w = bgr.shape[:2]
        if (w, h) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
            bgr = cv2.resize(bgr, (EXPECTED_WIDTH, EXPECTED_HEIGHT), interpolation=cv2.INTER_AREA)
        roi = bgr[325:1115, 50:670]
        mh, mw = mini_bgr.shape[:2]
        best = None
        for sc in scales:
            tw = max(16, int(round(mw * sc)))
            th = max(16, int(round(mh * sc)))
            if th > roi.shape[0] or tw > roi.shape[1]:
                continue
            tpl = cv2.resize(mini_bgr, (tw, th), interpolation=cv2.INTER_CUBIC)
            res = cv2.matchTemplate(roi, tpl, cv2.TM_CCOEFF_NORMED)
            _, val, _, loc = cv2.minMaxLoc(res)
            if np.isfinite(val) and float(val) >= float(thresh):
                if best is None or float(val) > best[0]:
                    cx = 50 + int(loc[0] + tw // 2)
                    cy = 325 + int(loc[1] + th // 2)
                    best = (float(val), cx, cy)
        return best

    @staticmethod
    def _normalize_ocr_tokens(text: str) -> list:
        cleaned = re.sub(r"[^a-z0-9\s]+", " ", str(text or "").lower())
        return [
            tok for tok in cleaned.split()
            if len(tok) >= 2 and tok not in _OCR_BOILERPLATE_WORDS
        ]

    @classmethod
    def _titles_similarity(cls, a: str, b: str) -> float:
        """Computes fuzzy token/substring similarity between two mission titles (tolerant of minor OCR noise)."""
        a_toks = cls._normalize_ocr_tokens(a)
        b_toks = cls._normalize_ocr_tokens(b)
        if not a_toks or not b_toks:
            return 0.0
        a_clean = " ".join(a_toks)
        b_clean = " ".join(b_toks)
        if a_clean in b_clean or b_clean in a_clean:
            return 0.92
        hits = 0
        for ta in a_toks:
            if ta in b_toks:
                hits += 1
            elif max(difflib.SequenceMatcher(None, ta, tb).ratio() for tb in b_toks) >= 0.78:
                hits += 1
        overlap = hits / max(1, len(a_toks))
        seq = difflib.SequenceMatcher(None, a_clean, b_clean).ratio()
        return max(float(overlap), float(seq))

    @classmethod
    def _fuzzy_match_ocr_banner(cls, bgr, target_title: str, min_score: float = 0.62):
        """Fallback OCR banner locator using filtered word-token overlap and sequence similarity."""
        if bgr is None or not target_title:
            return None
        if not cls._normalize_ocr_tokens(target_title):
            return None
        lines = winrt_ocr_lines(bgr, roi=(75, 330, 650, 1110), scale=1.0, timeout=6.0)
        best = None
        for cx, cy, txt in lines:
            sc = cls._titles_similarity(target_title, txt)
            if sc >= min_score and (best is None or sc > best[0]):
                best = (float(sc), int(cx), int(cy), txt)
        return best

    @staticmethod
    def _find_visible_em_banners(bgr) -> list:
        """Locates clickable full Emergency/Impact banner centers and badge-free 96x28 color signatures."""
        if bgr is None or getattr(bgr, "size", 0) == 0:
            return []
        im = bgr
        if im.shape[:2] != (EXPECTED_HEIGHT, EXPECTED_WIDTH):
            im = cv2.resize(im, (EXPECTED_WIDTH, EXPECTED_HEIGHT), interpolation=cv2.INTER_AREA)
        pole = im[330:1095, 650:682]
        if pole.size == 0:
            return []
        pb = pole[:, :, 0].astype(np.int16)
        pg = pole[:, :, 1].astype(np.int16)
        pr = pole[:, :, 2].astype(np.int16)
        is_gold = ((pr > 135) & (pg > 95) & ((pr - pb) > 45)).mean(axis=1) > 0.45
        runs = []
        start = None
        for i, v in enumerate(is_gold):
            if v and start is None:
                start = i
            elif not v and start is not None:
                if i - start >= 12:
                    runs.append((330 + start, 330 + i))
                start = None
        if start is not None and len(is_gold) - start >= 12:
            runs.append((330 + start, 330 + len(is_gold)))
        merged = []
        for y1, y2 in runs:
            if merged and y1 - merged[-1][1] <= 22:
                merged[-1] = (merged[-1][0], y2)
            else:
                merged.append((y1, y2))
        out = []
        for y1, y2 in merged:
            h = y2 - y1
            if h >= 95:
                cy = (y1 + y2) // 2 if h <= 145 else (y1 + 61)
                if 385 <= cy <= 1055:
                    crop = im[max(0, cy - 48):min(EXPECTED_HEIGHT, cy + 48), 130:590]
                    if crop.size > 0:
                        sig = cv2.resize(crop, (96, 28), interpolation=cv2.INTER_AREA)
                        out.append((int(cy), sig))
        return out

    @staticmethod
    def _is_banner_sig_seen(sig, seen_sigs: list, thresh: float = 0.78) -> bool:
        """Checks whether a 96x28 banner artwork signature was already opened in this peek sweep."""
        if sig is None or not seen_sigs:
            return False
        inner = sig[3:25, 4:92]
        if inner.size == 0:
            return False
        for prev in seen_sigs:
            if prev is None or prev.shape != sig.shape:
                continue
            res = cv2.matchTemplate(prev, inner, cv2.TM_CCOEFF_NORMED)
            _, val, _, _ = cv2.minMaxLoc(res)
            if np.isfinite(val) and float(val) >= float(thresh):
                return True
        return False

    @classmethod
    def _match_difficulty_screen_title(cls, bgr, target_title: str, min_score: float = 0.62):
        """Checks whether any difficulty-row title on an opened mission matches the target stage name."""
        if bgr is None or not target_title:
            return None
        diff_noise = frozenset({"stamina", "required", "recommended", "range", "short", "mid", "long"})
        t_toks = [t for t in cls._normalize_ocr_tokens(target_title) if t not in diff_noise]
        if not t_toks:
            return None
        lines = winrt_ocr_lines(bgr, roi=(85, 420, 650, 1110), scale=1.5, timeout=5.0)
        best = None
        for _cx, _cy, txt in lines:
            cleaned, _ = parse_mission_header_text([txt])
            c_toks = [t for t in cls._normalize_ocr_tokens(cleaned or txt) if t not in diff_noise]
            if not c_toks:
                continue
            sc = cls._titles_similarity(" ".join(t_toks), " ".join(c_toks))
            if sc >= min_score and (best is None or sc > best[0]):
                best = (float(sc), cleaned or txt)
        return best

    @staticmethod
    def _normalize_ocr_text(text: str) -> str:
        return (
            str(text or "")
            .lower()
            .replace("0", "o")
            .replace("1", "l")
            .replace("|", "l")
            .replace("5", "s")
            .replace("8", "b")
        )

    @staticmethod
    def _resolve_weekly_key_from_text(title: str) -> str:
        low = BlazingBotEngine._normalize_ocr_text(title)
        if not low:
            return ""
        for key, meta in WEEKLY_MISSION_CATALOG.items():
            if any(kw in low for kw in meta["keywords"]):
                return key
        if "scroll" in low:
            for elem in ("heart", "skill", "body", "bravery", "wisdom", "all"):
                if elem in low:
                    return f"scroll_{elem}"
        if "ramen" in low or "cup" in low:
            for elem, word in (
                ("heart", "heart"), ("body", "energiz"), ("skill", "skill"),
                ("bravery", "inspir"), ("wisdom", "brain"), ("all", "all"),
            ):
                if word in low:
                    return f"ramen_{elem}"
        if "rich" in low or "ryo" in low:
            return "ryo"
        return ""

    def _resolve_trial_element(self, allow_learned: bool = True) -> str:
        sub_up = str(getattr(self, "mission_subtype", "") or "").strip().upper()
        if sub_up in TRIAL_ELEMENT_MAP:
            return TRIAL_ELEMENT_MAP[sub_up]
        if not allow_learned:
            return ""
        learned = str(getattr(self, "_reentry_trial_elem", "") or "").strip().upper()
        if learned in TRIAL_ELEMENT_TEMPLATES:
            return learned
        t_low = str(getattr(self, "_reentry_title", "") or "").lower()
        for elem, kws in TRIAL_ELEMENT_KEYWORDS.items():
            if any(kw in t_low for kw in kws):
                return elem
        return ""

    def _identify_trial_element_from_difficulty(self, bgr) -> str:
        """Matches the Difficulty-screen Trial mini banner against the 5 element templates."""
        if bgr is None or getattr(bgr, "size", 0) == 0:
            return ""
        h, w = bgr.shape[:2]
        if (w, h) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
            bgr = cv2.resize(bgr, (EXPECTED_WIDTH, EXPECTED_HEIGHT), interpolation=cv2.INTER_AREA)
        mini = bgr[295:425, 130:590]
        if mini.size == 0:
            return ""
        best_elem = ""
        best_sc = 0.0
        for elem, rel_path in TRIAL_ELEMENT_TEMPLATES.items():
            tpl = self.get_template_bgr(rel_path, optional=True)
            if tpl is None:
                continue
            tpl_im = tpl["image"]
            th, tw = tpl_im.shape[:2]
            for sc in (1.35, 1.43, 1.50):
                rw = max(16, int(round(mini.shape[1] * sc)))
                rh = max(16, int(round(mini.shape[0] * sc)))
                sub_m = cv2.resize(mini, (rw, rh), interpolation=cv2.INTER_CUBIC)
                if sub_m.shape[0] < th or sub_m.shape[1] < tw:
                    continue
                res = cv2.matchTemplate(sub_m, tpl_im, cv2.TM_CCOEFF_NORMED)
                _, val, _, _ = cv2.minMaxLoc(res)
                if np.isfinite(val) and float(val) > best_sc:
                    best_sc = float(val)
                    best_elem = elem
        return best_elem if best_sc >= 0.78 else ""

    def _learn_mission_from_screen(self, bgr, gray, screen: str = "SELECT_TEAM"):
        """Passively learns exact mission title, rank, Weekly/Trial identity & mini banner."""
        if bgr is None or getattr(bgr, "size", 0) == 0:
            return False
        h, w = bgr.shape[:2]
        if (w, h) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
            bgr = cv2.resize(bgr, (EXPECTED_WIDTH, EXPECTED_HEIGHT), interpolation=cv2.INTER_AREA)

        changed = False
        if screen == "DIFFICULTY":
            mini = bgr[305:402, 165:565].copy()
            if mini.size > 0:
                self._reentry_banner_bgr = mini
                if self.selected_mode == "TRIAL_MISSION_ONLY" and not self._reentry_trial_elem:
                    el = self._identify_trial_element_from_difficulty(bgr)
                    if el:
                        self._reentry_trial_elem = el
                if not self._reentry_title:
                    try:
                        d_lines = winrt_ocr_lines(bgr, roi=(145, 480, 620, 585), scale=1.5, timeout=4.0)
                        d_title, _d_rk = parse_mission_header_text(d_lines)
                        if d_title:
                            self._reentry_title = d_title
                            if self.selected_mode != "TRIAL_MISSION_ONLY" and not self._reentry_weekly_key:
                                wk = self._resolve_weekly_key_from_text(d_title)
                                if wk:
                                    self._reentry_weekly_key = wk
                                    self._reentry_em_tab = "Weekly"
                    except Exception:
                        pass
                self._reentry_title_learned = True
                changed = True
            if changed:
                self._save_reentry_cache()
            return changed

        if self._reentry_title_learned and (self._reentry_title or self._reentry_weekly_key or self._reentry_trial_elem):
            return False

        roi = (155, 296, 530, 332) if screen == "SELECT_TEAM" else (145, 130, 620, 215)
        scale_val = 3.0 if screen == "SELECT_TEAM" else 2.0
        lines = winrt_ocr_lines(bgr, roi=roi, scale=scale_val, timeout=5.0)
        title, rank = parse_mission_header_text(lines)
        if not title:
            return False

        old_title = str(self._reentry_title or "")
        if old_title and self._titles_similarity(old_title, title) < 0.60:
            self._reentry_banner_bgr = None
            self._reentry_weekly_key = ""

        self._reentry_title = title
        if rank:
            self._reentry_rank = rank
        self._reentry_title_learned = True
        changed = True

        if self.selected_mode == "TRIAL_MISSION_ONLY":
            t_low = title.lower()
            for elem, kws in TRIAL_ELEMENT_KEYWORDS.items():
                if any(kw in t_low for kw in kws):
                    self._reentry_trial_elem = elem
                    break
            self.log(
                f"[Re-Entry Memory] Learned Trial Mission: '{title}'"
                + (f" [{self._reentry_trial_elem}]" if self._reentry_trial_elem else "")
                + (f" (Rank {rank})" if rank else "")
            )
        else:
            wk = self._resolve_weekly_key_from_text(title)
            if wk:
                self._reentry_weekly_key = wk
                self._reentry_em_tab = "Weekly"
            elif not self._reentry_em_tab:
                sub = str(self.mission_subtype or "").upper()
                if sub in ("IMPACT", "OP-I"):
                    self._reentry_em_tab = "Impact"
                elif sub in ("EMERGENCY", "OP-E"):
                    self._reentry_em_tab = "Event"
                elif sub in ("RAMEN", "SCROLLS", "RYO", "MAT-R", "MAT-S", "MAT-G"):
                    self._reentry_em_tab = "Weekly"
            self.log(
                f"[Re-Entry Memory] Learned Mission: '{title}'"
                + (f" (Rank {rank})" if rank else "")
                + (f" [Weekly:{wk}]" if wk else "")
            )
        if changed:
            self._save_reentry_cache()
        return changed

    def _has_explicit_story_difficulty(self) -> bool:
        diff = str(getattr(self, "mission_difficulty", "") or "").strip().upper()
        return diff in ("NORMAL", "HARD", "N", "H", "TIER-N", "TIER-H")

    def _is_story_hard_selected(self) -> bool:
        diff = str(getattr(self, "mission_difficulty", "") or "").strip().upper()
        if diff in ("HARD", "H", "TIER-H"):
            return True
        if diff in ("NORMAL", "N", "TIER-N"):
            return False
        return bool(getattr(self, "_reentry_story_hard", False))

    def _learn_story_mode_from_screen(self, bgr, gray, screen: str = "SELECT_TEAM"):
        """Passively learns Normal vs Hard difficulty for Story Grinder auto re-entry."""
        if self._has_explicit_story_difficulty():
            want_hard = self._is_story_hard_selected()
            if self._reentry_story_hard != want_hard:
                self._reentry_story_hard = want_hard
                self._save_reentry_cache()
            self._reentry_title_learned = True
            return True
        if bgr is None or getattr(bgr, "size", 0) == 0:
            return False
        roi = (10, 285, 620, 405) if screen == "SELECT_TEAM" else (10, 100, 650, 230)
        lines = winrt_ocr_lines(bgr, roi=roi, scale=1.0, timeout=5.0)
        joined = " ".join(str(ln[2]) for ln in lines).lower()
        if "hard" in joined:
            if not self._reentry_story_hard:
                self._reentry_story_hard = True
                self._save_reentry_cache()
            self._reentry_title_learned = True
            return True
        if "normal" in joined:
            if self._reentry_story_hard:
                self._reentry_story_hard = False
                self._save_reentry_cache()
            self._reentry_title_learned = True
            return True
        return False

    def _capture_mission_reentry_before_close(self) -> bool:
        """
        Ensures we have a reliable mission fingerprint before closing the game on break.
        Returns True if safe to close & re-enter; False if game should stay open on stage.
        """
        if self.selected_mode == "TRIAL_MISSION_ONLY":
            if self._resolve_trial_element():
                return True
        elif self.selected_mode == "RAMEN_MISSION_ONLY":
            if self._reentry_weekly_key or (self._reentry_banner_bgr is not None and self._reentry_em_tab):
                return True

        try:
            g0 = self.get_gray_screenshot()
            b0 = self._get_last_bgr_720(g0)
            if self.is_visible(g0, "templates/ramen_start_mission.png", 0.72, optional=True) or self.is_visible(g0, "templates/select_team_header.png", 0.75, optional=True):
                self._learn_mission_from_screen(b0, g0, screen="SELECT_TEAM")
            elif self.is_visible(g0, "templates/ramen_retry.png", 0.76, optional=True):
                self._learn_mission_from_screen(b0, g0, screen="RESULTS")
        except Exception:
            pass

        if self.selected_mode == "TRIAL_MISSION_ONLY" and self._resolve_trial_element():
            return True
        if self.selected_mode == "RAMEN_MISSION_ONLY" and self._reentry_weekly_key:
            return True

        # Only tap Back on pre-battle / category menus that actually have a Back button
        for _ in range(5):
            try:
                g = self.get_gray_screenshot()
                b = self._get_last_bgr_720(g)
            except Exception:
                break
            if self.selected_mode == "TRIAL_MISSION_ONLY":
                if self.is_visible(g, "templates/trial_header.png", 0.78, optional=True):
                    if self.is_visible(g, "templates/rank_tier_a.png", 0.75, optional=True) or self.is_visible(g, "templates/rank_tier_b.png", 0.75, optional=True):
                        self._learn_mission_from_screen(b, g, screen="DIFFICULTY")
                        if self._resolve_trial_element():
                            return True
                    break
            else:
                if self.is_visible(g, "templates/em_header.png", 0.78, optional=True):
                    cur_tab = self._detect_active_em_tab(b)
                    if cur_tab:
                        self._reentry_em_tab = cur_tab
                        self._save_reentry_cache()
                        return bool(self._reentry_banner_bgr is not None or len(str(self._reentry_title or "").strip()) >= 5)
                    self._learn_mission_from_screen(b, g, screen="DIFFICULTY")
                    self.safe_click(68, 220, "Inspect Emergency Category Tab", jitter_x=20, jitter_y=12)
                    self._human_sleep(1.4)
                    try:
                        g2 = self.get_gray_screenshot()
                        b2 = self._get_last_bgr_720(g2)
                        tab2 = self._detect_active_em_tab(b2)
                        if tab2:
                            self._reentry_em_tab = tab2
                            self._save_reentry_cache()
                    except Exception:
                        pass
                    return bool(self._reentry_banner_bgr is not None or len(str(self._reentry_title or "").strip()) >= 5)

            has_back = (
                self.is_visible(g, "templates/select_helper.png", 0.72, optional=True)
                or self.is_visible(g, "templates/select_team_header.png", 0.72, optional=True)
                or self.is_visible(g, "templates/ramen_start_mission.png", 0.72, optional=True)
                or self.is_visible(g, "templates/story_play_style_header.png", 0.72, optional=True)
            )
            if not has_back:
                break
            # Always tap top-left yellow 'Back' button (68, 210); nav_back_btn.png is the bottom-left Villages button!
            self.safe_click(68, 210, "Step Back for Mission Snapshot", jitter_x=20, jitter_y=12)
            self._human_sleep(1.3)

        if self.selected_mode == "TRIAL_MISSION_ONLY":
            return bool(self._resolve_trial_element())
        return bool(self._reentry_weekly_key or self._reentry_banner_bgr is not None or self._reentry_title)

    def warm_all_templates(self):
        """Background pre-warmer: decodes all local templates into RAM at GUI launch for 0ms Start."""
        try:
            warm_paths = set(DAILY_RESET_TEMPLATES)
            warm_paths.update(HOME_MENU_TEMPLATES)
            warm_paths.update(STAMINA_REFILL_TEMPLATES)
            warm_paths.update(OPTIONAL_MISSION_TEMPLATES)
            warm_paths.update(
                p for p in (
                    "templates/menu_emergency_mission.png",
                    "templates/menu_trial_btn.png",
                    "templates/menu_story_btn.png",
                    "templates/story_select_mode_header.png",
                    "templates/nav_back_btn.png",
                    "templates/menu_nr_btn.png",
                    "templates/menu_pc_btn.png",
                    "templates/title_screen_login.png",
                    "templates/comm_error_ok.png",
                    "templates/stamina_no.png",
                    "templates/stamina_yes.png",
                    "templates/nr_retreat_btn.png",
                    "templates/nr_retreat_yes.png",
                    "templates/nav_villages_btn.png",
                    "templates/nav_summon_btn.png",
                    "templates/menu_present.png",
                    "templates/present_take_all.png",
                    "templates/present_take_all_popup.png",
                    "templates/present_confirm_btn.png",
                    "templates/present_no_presents.png",
                    "templates/summon_down_arrow.png",
                    "templates/friend_summon_tab_edge.png",
                    "templates/friend_summon_bulk_btn.png",
                    "templates/friend_summon_20k_btn.png",
                    "templates/friend_summon_confirm_header.png",
                    "templates/friend_summon_confirm_btn.png",
                    "templates/friend_summon_results_header.png",
                    "templates/friend_summon_results_done.png",
                    "templates/friend_summon_not_enough_fp.png",
                )
            )
            warm_paths.update(path for path, _, _ in NINJA_ROAD_ACTIONS)
            warm_paths.update(path for path, _, _ in PHANTOM_CASTLE_ACTIONS)
            warm_paths.update(path for path, _, _ in MISSION_TEMPLATES)
            warm_paths.update(path for path, _, _ in STORY_TEMPLATES)
            for idx in range(1, 21):
                warm_paths.add(f"templates/nr_maps/map_{idx}.png")
                warm_paths.add(f"templates/nr_maps/map_{idx:02d}.png")
            for p in warm_paths:
                self.get_template(p, optional=True)
        except Exception:
            pass

    def preload_templates(self, report_loading: bool = False):
        # Keep valid warm templates in RAM across runs; only retry previously missing ones
        for k in [k for k, v in list(self.template_cache.items()) if v is None]:
            self.template_cache.pop(k, None)
        self.missing_templates.clear()
        self.nr_map_templates.clear()

        paths = set(DAILY_RESET_TEMPLATES)
        paths.add("templates/menu_emergency_mission.png")
        paths.add("templates/nav_back_btn.png")
        paths.add("templates/menu_nr_btn.png")
        paths.add("templates/menu_pc_btn.png")

        self.get_template("templates/title_screen_login.png", optional=True)
        self.get_template("templates/human_check_header.png", optional=True)
        self.get_template("templates/comm_error_ok.png", optional=True)
        self.get_template("templates/story_special_reward_title.png", optional=True)
        self.get_template("templates/story_special_reward_ok.png", optional=True)
        self.get_template("templates/menu_trial_btn.png", optional=True)
        self.get_template("templates/menu_story_btn.png", optional=True)
        for home_path in HOME_MENU_TEMPLATES:
            self.get_template(home_path, optional=True)

        missing_refill = []
        for refill_path in STAMINA_REFILL_TEMPLATES:
            if self.get_template(refill_path, optional=True) is None:
                missing_refill.append(os.path.basename(refill_path))
        if missing_refill:
            self.log(f"[Template Warning] Missing {len(missing_refill)} vault://pwr_node entries.")

        if self.selected_mode in ("NINJA_ROAD_ONLY", "DUAL_MODE"):
            paths.update(path for path, _, _ in NINJA_ROAD_ACTIONS)
            for opt_nr in (
                "templates/stamina_no.png",
                "templates/stamina_yes.png",
                "templates/nr_retreat_btn.png",
                "templates/nr_retreat_yes.png",
                "templates/auto_on.png",
                "templates/story_results_header.png",
                "templates/nav_villages_btn.png",
                "templates/nav_summon_btn.png",
                "templates/menu_present.png",
                "templates/present_take_all.png",
                "templates/present_take_all_popup.png",
                "templates/present_confirm_btn.png",
                "templates/present_no_presents.png",
                "templates/summon_down_arrow.png",
                "templates/friend_summon_tab_edge.png",
                "templates/friend_summon_bulk_btn.png",
                "templates/friend_summon_20k_btn.png",
                "templates/friend_summon_confirm_header.png",
                "templates/friend_summon_confirm_btn.png",
                "templates/friend_summon_results_header.png",
                "templates/friend_summon_results_done.png",
                "templates/friend_summon_not_enough_fp.png",
            ):
                self.get_template(opt_nr, optional=True)

        if self.selected_mode in ("PHANTOM_CASTLE_ONLY", "DUAL_MODE"):
            paths.update(path for path, _, _ in PHANTOM_CASTLE_ACTIONS)

        if self.selected_mode in ("RAMEN_MISSION_ONLY", "TRIAL_MISSION_ONLY"):
            paths.update(path for path, _, _ in MISSION_TEMPLATES)
            for opt_path in OPTIONAL_MISSION_TEMPLATES:
                self.get_template(opt_path, optional=True)

        if self.selected_mode in ("DEV_TEST_FRIEND_SUMMON", "DEV_TEST_PRESENT_BOX"):
            for p in (
                "templates/nav_villages_btn.png",
                "templates/nav_summon_btn.png",
                "templates/menu_present.png",
                "templates/present_take_all.png",
                "templates/present_take_all_popup.png",
                "templates/present_confirm_btn.png",
                "templates/present_no_presents.png",
                "templates/summon_down_arrow.png",
                "templates/friend_summon_tab_edge.png",
                "templates/friend_summon_bulk_btn.png",
                "templates/friend_summon_20k_btn.png",
                "templates/friend_summon_confirm_header.png",
                "templates/friend_summon_confirm_btn.png",
                "templates/friend_summon_results_header.png",
                "templates/friend_summon_results_done.png",
                "templates/friend_summon_not_enough_fp.png",
            ):
                self.get_template(p, optional=True)

        if self.selected_mode == "STORY_GRINDER":
            paths.update(path for path, _, _ in MISSION_TEMPLATES)
            paths.update(path for path, _, _ in STORY_TEMPLATES)
            for opt_path in OPTIONAL_MISSION_TEMPLATES:
                self.get_template(opt_path, optional=True)

        if report_loading:
            self.loading_callback(0.82, "Preloading mission vision templates...")
        self.log("[Templates] Preloading selected-mode and recovery templates...")
        for path in sorted(paths):
            if self.get_template(path) is None:
                self.log(f"[Template Warning] Missing or invalid: {path}")

        loaded = sum(v is not None for v in self.template_cache.values())

        if self.selected_mode in ("NINJA_ROAD_ONLY", "DUAL_MODE"):
            for idx in range(1, 21):
                for candidate in (f"templates/nr_maps/map_{idx}.png", f"templates/nr_maps/map_{idx:02d}.png"):
                    item = self.get_template(candidate, optional=True)
                    if item is not None:
                        self.nr_map_templates[idx] = item
                        break
            self.log(
                f"[Templates] Loaded {loaded} core + {len(self.nr_map_templates)}/20 NR map templates."
            )
        else:
            self.log(f"[Templates] Loaded {loaded}; missing/invalid {len(self.missing_templates)}.")

        if report_loading:
            self.loading_callback(0.95, f"Loaded {loaded} templates; checking neural cache...")

    # ------------------------ SCREEN CAPTURE ------------------------
    def _pil_to_frames(self, image):
        """Converts a PIL image into both full-color BGR (for Story badge checks) and 8-bit grayscale."""
        arr = np.asarray(image)
        if arr.ndim == 2:
            gray = np.ascontiguousarray(arr, dtype=np.uint8)
            self.last_color_frame = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
            return gray
        if arr.shape[2] == 4:
            self.last_color_frame = cv2.cvtColor(arr, cv2.COLOR_RGBA2BGR)
            return cv2.cvtColor(arr, cv2.COLOR_RGBA2GRAY)
        self.last_color_frame = cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)
        return cv2.cvtColor(arr, cv2.COLOR_RGB2GRAY)

    def _decode_raw_screencap(self, raw: bytes):
        """Decodes uncompressed Android `screencap` binary output (12/16/20-byte header + RGBA/RGBX/BGRA_8888)."""
        if not raw or len(raw) < 16:
            return None
        w, h, fmt = struct.unpack_from("<III", raw, 0)
        if not (300 <= w <= 3000 and 300 <= h <= 3000) or fmt not in (1, 2, 5):
            return None
        px_bytes = w * h * 4
        hdr_len = len(raw) - px_bytes
        if hdr_len not in (12, 16, 20):
            return None
        buf = np.frombuffer(raw, dtype=np.uint8, offset=hdr_len, count=px_bytes).reshape((h, w, 4))
        if int(buf.max()) == 0:
            return None
        if fmt == 5:  # PIXEL_FORMAT_BGRA_8888
            self.last_color_frame = cv2.cvtColor(buf, cv2.COLOR_BGRA2BGR)
            return cv2.cvtColor(buf, cv2.COLOR_BGRA2GRAY)
        # PIXEL_FORMAT_RGBA_8888 (1) or RGBX_8888 (2)
        self.last_color_frame = cv2.cvtColor(buf, cv2.COLOR_RGBA2BGR)
        return cv2.cvtColor(buf, cv2.COLOR_RGBA2GRAY)

    def _read_adb_exec_raw_bytes(self, cmd: str, timeout: float = 8.0):
        c = None
        try:
            c = self.device.open_transport(timeout=timeout)
            try:
                c.conn.settimeout(timeout)
            except Exception:
                pass
            c.send_command(cmd)
            c.check_okay()
            chunks = []
            deadline = time.monotonic() + timeout + 2.0
            while True:
                if time.monotonic() > deadline:
                    raise TimeoutError("ADB raw screencap stream timed out")
                b = c.conn.recv(262144)
                if not b:
                    break
                chunks.append(b)
            return b"".join(chunks)
        finally:
            if c is not None:
                try:
                    c.close()
                except Exception:
                    pass

    def _capture_gray_frame(self):
        t_cap0 = time.perf_counter()
        gray = None
        tier_used = "IDLE"
        serial = getattr(self.device, "serial", None)

        # Tier -1: MuMuPlayer 12 Direct RAM IPC (~2-5 ms, zero Android screencap spawn)
        if serial and time.monotonic() >= getattr(self, "_ipc_retry_after", 0.0):
            if self._ipc_capture.ensure_connected(serial):
                if not self._ipc_capture._calibrated:
                    try:
                        raw_ref = self._read_adb_exec_raw_bytes("exec:screencap")
                        arr_ref = self._decode_raw_screencap(raw_ref)
                        if arr_ref is not None and self.last_color_frame is not None:
                            if self._ipc_capture.calibrate_against_adb(self.last_color_frame):
                                gray = arr_ref
                                tier_used = "IPC"
                                self.log(f"[Capture] MuMu IPC calibrated for {serial} (direct RAM capture active).")
                            else:
                                self._ipc_capture.disconnect()
                                self._ipc_retry_after = time.monotonic() + 15.0
                                gray = arr_ref
                                tier_used = "RAW"
                    except Exception:
                        self._ipc_capture.disconnect()
                        self._ipc_retry_after = time.monotonic() + 15.0
                else:
                    ipc_bgr, ipc_gray = self._ipc_capture.capture_bgr_and_gray()
                    if ipc_gray is not None and ipc_gray.size > 0:
                        self.last_color_frame = ipc_bgr
                        gray = ipc_gray
                        tier_used = "IPC"
            else:
                self._ipc_retry_after = time.monotonic() + 15.0

        # Tier 0: Raw uncompressed exec:screencap over localhost
        if gray is None and getattr(self, "_raw_screencap_supported", True):
            try:
                raw = self._read_adb_exec_raw_bytes("exec:screencap")
                arr = self._decode_raw_screencap(raw)
                if arr is not None and arr.size > 0:
                    gray = arr
                    tier_used = "RAW"
                    self._raw_fail_streak = 0
                elif raw:
                    self._raw_fail_streak = getattr(self, "_raw_fail_streak", 0) + 1
                    if self._raw_fail_streak >= 3:
                        self._raw_screencap_supported = False
            except Exception:
                gray = None

        # Tier 1: Primary adbutils screenshot (error_ok=False raises exception on failure instead of dummy black)
        if gray is None:
            try:
                image = self.device.screenshot(error_ok=False)
                if image is not None:
                    arr = self._pil_to_frames(image)
                    if arr.size > 0:
                        gray = arr
                        tier_used = "PNG"
                    image.close()
            except Exception:
                gray = None

        # Tier 2: Binary-safe exec:screencap -p (bypasses Windows CRLF / PTY line ending corruption)
        if gray is None:
            try:
                c = self.device.open_transport(timeout=10.0)
                try:
                    c.conn.settimeout(10.0)
                except Exception:
                    pass
                c.send_command("exec:screencap -p")
                c.check_okay()
                raw = c.read_until_close(encoding=None)
                c.close()
                if raw and raw.startswith(b"\x89PNG\r\n\x1a\n"):
                    with Image.open(io.BytesIO(raw)) as img:
                        arr = self._pil_to_frames(img)
                        if arr.size > 0:
                            gray = arr
                            tier_used = "PNG"
            except Exception:
                gray = None

        # Tier 3: File-based screencap via sync (completely immune to socket streaming dropouts)
        if gray is None:
            try:
                self.device.shell("screencap /sdcard/bb_cap.png")
                raw = self.device.sync.read_bytes("/sdcard/bb_cap.png")
                self.device.shell("rm -f /sdcard/bb_cap.png")
                if raw:
                    with Image.open(io.BytesIO(raw)) as img:
                        arr = self._pil_to_frames(img)
                        if arr.size > 0:
                            gray = arr
                            tier_used = "SYNC"
            except Exception:
                gray = None

        if gray is None or gray.ndim != 2 or gray.size == 0:
            raise RuntimeError("Corrupt, black, or unreadable ADB screenshot (all capture tiers failed)")
        self.last_capture_ms = (time.perf_counter() - t_cap0) * 1000.0
        self.last_capture_tier = tier_used
        self.frame_seq += 1
        self._frame_match_cache.clear()
        return gray

    def get_gray_screenshot(self):
        try:
            gray = self._capture_gray_frame()
            h, w = gray.shape
            if (w, h) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
                self.log(
                    f"[Warning] Actual screenshot {w}x{h}; expected "
                    f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}."
                )
            return gray
        except Exception as e:
            self.home_menu_frames = 0
            self.log(f"[ADB] Screenshot failed: {e}; reconnecting.")
            if not self.connect_emulator():
                raise RuntimeError("ADB screenshot failed and reconnect failed")
            return self._capture_gray_frame()

    def is_sub_badge_genuinely_new(self, bx, by, bw, bh):
        """Verifies that a detected mission sub-badge is genuine red 'New' and not a cyan 'Complete' badge."""
        if self.last_color_frame is None:
            return True
        h, w = self.last_color_frame.shape[:2]
        y1 = min(h - 1, max(0, by + bh // 2))
        y2 = min(h, max(0, by + bh))
        x1 = min(w - 1, max(0, bx))
        x2 = min(w, max(0, bx + bw))
        if y2 <= y1 or x2 <= x1:
            return True
        badge_roi = self.last_color_frame[y1:y2, x1:x2]
        b = float(badge_roi[:, :, 0].mean())
        g = float(badge_roi[:, :, 1].mean())
        r = float(badge_roi[:, :, 2].mean())
        # Red badge has predominant red channel (R > B + 35 and R > G + 25); Complete badge has high blue/green
        return (r > b + 35) and (r > g + 25)

    # ----------------------- SCREEN WATCHDOG ------------------------
    @staticmethod
    def fingerprint(gray):
        return cv2.resize(gray, (32, 32), interpolation=cv2.INTER_AREA).astype(np.float32)

    def replay_last_action(self, is_third_try=False):
        """Retries the last recorded user/bot action when screen is unresponsive.
        On the 3rd consecutive retry attempt, applies a firm deep tap with longer press duration.
        """
        if not self.last_executable_action:
            self.log("[Watchdog] No previous action recorded on current screen to retry.")
            return False
        act = self.last_executable_action
        act_type = act.get("action")
        label = act.get("label", "Last Action")

        # Safety Check: Verify current screen matches the screen where the action was originally executed
        if act.get("screen_before") is not None:
            curr_gray = self.get_gray_screenshot()
            curr_fp = self.fingerprint(curr_gray)
            screen_delta = float(np.mean(np.abs(curr_fp - act["screen_before"])))
            if screen_delta >= 2.0:
                self.log(
                    f"⚠️ [Watchdog Safety] Screen has changed since '{label}' was performed (delta={screen_delta:.1f}). "
                    "Skipping retry to avoid misclicking on a different screen."
                )
                self.last_executable_action = None
                return False

        try:
            if act_type in ("tap", "click", "deep_tap"):
                x, y = act["x"], act["y"]
                bounds = act.get("bounds")
                rx, ry = self._sample_human_point(x, y, bounds=bounds, jitter_px=5)
                if is_third_try:
                    # User requirement: 3rd retry attempt must be a deeper tap
                    self.log(
                        f"[Watchdog Recovery 3/3] Screen still unchanged after 5m. "
                        f"Executing FIRM DEEP TAP on '{label}' at ({rx}, {ry})..."
                    )
                    ms = random.randint(235, 285) if self.humanizer.get("preset") != "OFF" else 250
                    self._adb_human_press(rx, ry, hold_ms=ms)
                    time.sleep(random.uniform(0.08, 0.14) if self.humanizer.get("preset") != "OFF" else 0.08)
                    rx2, ry2 = self._sample_human_point(x, y, bounds=bounds, jitter_px=4)
                    self._adb_human_press(rx2, ry2, hold_ms=ms)
                    self.last_action_label = f"Deep Tap ({label})"
                    return True
                else:
                    self.log(
                        f"[Watchdog Recovery {self.watchdog_recovery_attempts}/3] Screen unchanged for 5m. "
                        f"Retrying last action: '{label}' at ({rx}, {ry})..."
                    )
                    self._adb_human_press(rx, ry)
                    if act.get("double_tap", False):
                        time.sleep(random.uniform(0.11, 0.20) if self.humanizer.get("preset") != "OFF" else 0.06)
                        rx2, ry2 = self._sample_human_point(x, y, bounds=bounds, jitter_px=3)
                        self._adb_human_press(rx2, ry2)
                    self.last_action_label = label
                    return True
            elif act_type == "swipe":
                sx, sy, ex, ey = act["sx"], act["sy"], act["ex"], act["ey"]
                dur = act.get("duration", 0.30)
                self.log(
                    f"[Watchdog Recovery {self.watchdog_recovery_attempts}/3] Screen unchanged for 5m. "
                    f"Retrying last swipe: '{label}'..."
                )
                return self.safe_swipe(int(sx), int(sy), int(ex), int(ey), duration=dur, label=label)
        except Exception as e:
            self.log(f"[ADB] Watchdog recovery action failed: {e}")
            return False
        return False

    def monitor_screen(self, gray, intentional_wait=False):
        current = self.fingerprint(gray)
        now = time.monotonic()
        if intentional_wait:
            self.previous_fingerprint = current
            self.last_screen_change = now
            self.last_watchdog_log = now
            self.watchdog_stuck_ticks = 0
            self.watchdog_recovery_attempts = 0
            return

        if self.previous_fingerprint is None:
            self.previous_fingerprint = current
            self.last_screen_change = now
            self.watchdog_stuck_ticks = 0
            self.watchdog_recovery_attempts = 0
            return

        delta = float(np.mean(np.abs(current - self.previous_fingerprint)))
        if delta >= 1.5:
            self.previous_fingerprint = current
            self.last_screen_change = now
            if self.watchdog_stuck_ticks > 0 or self.watchdog_recovery_attempts > 0:
                self.watchdog_stuck_ticks = 0
                self.watchdog_recovery_attempts = 0
        elif (
            now - self.last_screen_change >= STUCK_WARNING
            and now - self.last_watchdog_log >= STUCK_WARNING
        ):
            self.watchdog_stuck_ticks += 1
            self.last_watchdog_log = now

            if self.watchdog_stuck_ticks >= 1 and self._try_crash_relaunch("screen stuck"):
                self.watchdog_stuck_ticks = 0
                self.last_screen_change = now
                return
            if self.watchdog_stuck_ticks < 5:
                self.log(
                    f"[Watchdog] Screen barely changed for {format_short_duration(STUCK_WARNING)} ({self.watchdog_stuck_ticks}/5). "
                    "No automatic blind tap will be sent."
                )
            else:
                # 5 consecutive watchdog warnings without screen change (~5 minutes)
                if (
                    self.watchdog_recovery_attempts < 3
                    and self._dismiss_blocking_nav_modal(gray, "Watchdog Recovery")
                ):
                    self.watchdog_recovery_attempts += 1
                    self.watchdog_stuck_ticks = 0
                    self.last_screen_change = now
                    return
                if not self.last_executable_action:
                    if (
                        self.selected_mode in ("NINJA_ROAD_ONLY", "PHANTOM_CASTLE_ONLY", "DUAL_MODE")
                        and self.watchdog_recovery_attempts < 2
                        and (
                            self.find_and_tap(gray, "templates/restore_stamina_close.png", 0.75, "[Watchdog Recovery] Close Stamina Popup", optional=True)
                            or self.find_and_tap(gray, "templates/nav_villages_btn.png", 0.76, "[Watchdog Recovery] Return to Main Menu (Villages)", optional=True)
                            or self.find_and_tap(gray, "templates/nav_back_btn.png", 0.80, "[Watchdog Recovery] Return to Main Menu (Back)", optional=True)
                        )
                    ):
                        self.watchdog_recovery_attempts += 1
                        self.watchdog_stuck_ticks = 0
                        self.last_screen_change = now
                        return
                    self.log(
                        "⚠️ [Watchdog Auto-Pause] Screen unchanged for 5m with no active button tap to retry. "
                        "Butler safely paused to protect your account. Check emulator and press F3 to resume."
                    )
                    self.paused = True
                    self.update_ui("Paused - Stuck Screen")
                    self.watchdog_stuck_ticks = 0
                    self.watchdog_recovery_attempts = 0
                elif self.watchdog_recovery_attempts < 3:
                    self.watchdog_recovery_attempts += 1
                    is_third = (self.watchdog_recovery_attempts == 3)
                    success = self.replay_last_action(is_third_try=is_third)
                    self.watchdog_stuck_ticks = 0
                    self.last_screen_change = now
                    if not success:
                        if self._try_crash_relaunch("emulator home screen detected"):
                            self.watchdog_stuck_ticks = 0
                            self.last_screen_change = now
                            return
                        if (
                            self.selected_mode in ("NINJA_ROAD_ONLY", "PHANTOM_CASTLE_ONLY", "DUAL_MODE")
                            and (
                                self.find_and_tap(gray, "templates/restore_stamina_close.png", 0.75, "[Watchdog Recovery] Close Stamina Popup", optional=True)
                                or self.find_and_tap(gray, "templates/nav_villages_btn.png", 0.76, "[Watchdog Recovery] Return to Main Menu (Villages)", optional=True)
                                or self.find_and_tap(gray, "templates/nav_back_btn.png", 0.80, "[Watchdog Recovery] Return to Main Menu (Back)", optional=True)
                            )
                        ):
                            self.watchdog_recovery_attempts += 1
                            self.watchdog_stuck_ticks = 0
                            self.last_screen_change = now
                            return
                        self.log(
                            "⚠️ [Watchdog Auto-Pause] Screen appears stuck on an unfamiliar view. "
                            "Butler safely paused. Check emulator and press F3 to resume."
                        )
                        self.paused = True
                        self.update_ui("Paused - Stuck Screen")
                else:
                    # 3 recovery attempts failed; auto-pause with informative error message
                    act_label = (
                        self.last_executable_action.get("label", "Unknown Action")
                        if self.last_executable_action
                        else "Unknown Action"
                    )
                    self.log(
                        f"⚠️ [Watchdog Auto-Pause] Screen failed to respond after 3 recovery attempts on '{act_label}'. "
                        "Butler safely paused to prevent wasting stamina. Check emulator and press F3 to resume."
                    )
                    self.paused = True
                    self.update_ui("Paused - Stuck Screen")
                    self.watchdog_stuck_ticks = 0
                    self.watchdog_recovery_attempts = 0

    # ---------------------- MATCHING AND TAPPING --------------------
    def _frame_cache_key(self, gray, rel_path: str):
        sh, sw = gray.shape[:2]
        return (
            self.frame_seq,
            int(gray[0, 0]),
            int(gray[sh // 2, sw // 2]),
            id(gray),
            rel_path,
        )

    def match_template(self, gray, rel_path, optional=False):
        cache_key = self._frame_cache_key(gray, rel_path)
        if cache_key in self._frame_match_cache:
            return self._frame_match_cache[cache_key]

        cached = self.get_template(rel_path, optional=optional)
        if cached is None:
            return None

        search = gray
        ox = oy = 0
        roi = cached["roi"]
        if roi is not None:
            x1, y1, x2, y2 = map(int, roi)
            sh, sw = gray.shape
            x1, x2 = max(0, min(x1, sw)), max(0, min(x2, sw))
            y1, y2 = max(0, min(y1, sh)), max(0, min(y2, sh))
            if x2 <= x1 or y2 <= y1:
                return None
            search = gray[y1:y2, x1:x2]
            ox, oy = x1, y1

        try:
            best_score = -1.0
            best_loc = (0, 0)
            best_w = cached["width"]
            best_h = cached["height"]

            if best_h <= search.shape[0] and best_w <= search.shape[1]:
                result = cv2.matchTemplate(search, cached["image"], cv2.TM_CCOEFF_NORMED)
                _, score, _, loc = cv2.minMaxLoc(result)
                if np.isfinite(score):
                    best_score = float(score)
                    best_loc = loc

            # Tolerate Windows DPI / Snipping Tool scaling on stamina refill, helper & start mission templates
            preferred = cached.get("best_scale")
            is_refill_tpl = rel_path in STAMINA_REFILL_TEMPLATES
            min_ms_floor = 0.35 if rel_path in (
                "templates/story_special_reward_title.png",
                "templates/story_special_reward_ok.png",
                "templates/story_5pearls_title.png",
                "templates/story_5pearls_ok.png",
            ) else 0.46
            if rel_path in MULTI_SCALE_TEMPLATES and best_score < 0.78 and (is_refill_tpl or best_score >= min_ms_floor):
                base_scales = (
                    (0.96, 1.04, 0.90, 1.10, 0.84, 0.80, 1.16)
                    if is_refill_tpl
                    else (0.96, 1.04, 0.92, 1.08, 0.86, 1.14)
                )
                ladder = (preferred,) + base_scales if preferred else base_scales
                seen = set()
                for sc in ladder:
                    if sc is None or sc in seen or sc == 1.0:
                        continue
                    seen.add(sc)
                    sw_t = max(8, int(round(cached["width"] * sc)))
                    sh_t = max(8, int(round(cached["height"] * sc)))
                    if sh_t > search.shape[0] or sw_t > search.shape[1]:
                        continue
                    interp = cv2.INTER_AREA if sc < 1.0 else cv2.INTER_LINEAR
                    resized = cv2.resize(cached["image"], (sw_t, sh_t), interpolation=interp)
                    res = cv2.matchTemplate(search, resized, cv2.TM_CCOEFF_NORMED)
                    _, m_score, _, m_loc = cv2.minMaxLoc(res)
                    if np.isfinite(m_score) and float(m_score) > best_score:
                        best_score = float(m_score)
                        best_loc = m_loc
                        best_w = sw_t
                        best_h = sh_t
                        if best_score >= 0.78:
                            cached["best_scale"] = sc
                            break

            if best_score >= 0.0 and rel_path in (
                "templates/challenge_btn.png",
                "templates/pc_start_btn.png",
            ):
                color_f = getattr(self, "last_color_frame", None)
                if (
                    color_f is not None
                    and len(color_f.shape) >= 3
                    and color_f.shape[:2] == gray.shape[:2]
                ):
                    rx = max(0, best_loc[0] + ox)
                    ry = max(0, best_loc[1] + oy)
                    roi_bgr = color_f[
                        ry : min(color_f.shape[0], ry + best_h),
                        rx : min(color_f.shape[1], rx + best_w),
                    ]
                    if roi_bgr.size > 0:
                        mean_bgr = roi_bgr.mean(axis=(0, 1))
                        r_minus_b = float(mean_bgr[2]) - float(mean_bgr[0])
                        if rel_path == "templates/challenge_btn.png" and r_minus_b < 18.0:
                            best_score = -1.0
                        elif rel_path == "templates/pc_start_btn.png" and r_minus_b > 18.0:
                            best_score = -1.0

            out = (
                (
                    best_score,
                    (best_loc[0] + ox, best_loc[1] + oy),
                    best_w,
                    best_h,
                )
                if best_score >= 0.0
                else None
            )
            if len(self._frame_match_cache) > 256:
                self._frame_match_cache.clear()
            self._frame_match_cache[cache_key] = out
            return out
        except Exception as e:
            self.log(f"[OpenCV] {rel_path}: {e}")
            return None

    def match_title_screen(self, gray):
        rel_path = "templates/midnight_recovery/title_screen.png"
        cache_key = self._frame_cache_key(gray, rel_path)
        if cache_key in self._frame_match_cache:
            return self._frame_match_cache[cache_key]

        cached = self.get_template(rel_path)
        if cached is None:
            return None

        sh, sw = gray.shape
        y1 = int(sh * 0.55)
        y2 = int(sh * 0.92)
        search = gray[y1:y2, :]

        tw, th = cached["width"], cached["height"]
        if th > search.shape[0] or tw > search.shape[1]:
            return None

        mask = cached.get("letter_mask")
        fg_mask = cached.get("fg_mask")
        ink_mask = cached.get("ink_mask")
        try:
            out = None
            if mask is not None and fg_mask is not None and ink_mask is not None:
                try:
                    res = cv2.matchTemplate(search, cached["image"], cv2.TM_CCOEFF_NORMED, mask=mask)
                except Exception:
                    res = cv2.matchTemplate(search, cached["image"], cv2.TM_CCORR_NORMED, mask=mask)
                _, score, _, loc = cv2.minMaxLoc(res)
                if np.isfinite(score):
                    patch = search[loc[1] : loc[1] + th, loc[0] : loc[0] + tw]
                    if patch.shape == mask.shape:
                        fg_mean = float(np.mean(patch[fg_mask]))
                        ink_mean = float(np.mean(patch[ink_mask]))
                        if (fg_mean - ink_mean) >= 60.0:
                            out = (float(score), (loc[0], loc[1] + y1), tw, th)
            else:
                res = cv2.matchTemplate(search, cached["image"], cv2.TM_CCOEFF_NORMED)
                _, score, _, loc = cv2.minMaxLoc(res)
                out = (float(score), (loc[0], loc[1] + y1), tw, th)
            if len(self._frame_match_cache) > 256:
                self._frame_match_cache.clear()
            self._frame_match_cache[cache_key] = out
            return out
        except Exception as e:
            self.log(f"[OpenCV] Title screen match error: {e}")
            return None

    def is_visible(self, gray, rel_path, threshold=0.85, optional=False):
        if rel_path.endswith("title_screen.png"):
            res = self.match_title_screen(gray)
            return res is not None and res[0] >= threshold
        result = self.match_template(gray, rel_path, optional=optional)
        return result is not None and result[0] >= threshold

    def is_on_title_screen(self, gray, threshold=0.75):
        if self.is_visible(gray, "templates/title_screen_login.png", threshold, optional=True):
            return True
        return self.is_visible(gray, "templates/midnight_recovery/title_screen.png", threshold, optional=True)

    def _is_ready_btn_enabled(self, ready_match, gray) -> bool:
        """Returns False if Ready!! is greyed out (disabled) and True when bright white (enabled)."""
        if self.last_color_frame is not None and ready_match is not None:
            _, (rx, ry), rw, rh = ready_match
            sh, sw = self.last_color_frame.shape[:2]
            x1, y1 = max(0, rx), max(0, ry)
            x2, y2 = min(sw, rx + rw), min(sh, ry + rh)
            if x2 > x1 and y2 > y1:
                patch = self.last_color_frame[y1:y2, x1:x2]
                white_ratio = float((patch.min(axis=2) > 180).mean())
                bright_ratio = float((patch.max(axis=2) > 195).mean())
                if white_ratio < 0.025 and bright_ratio < 0.08:
                    return False
        return True

    def _match_nr_ready_or_fallback(self, gray, threshold=0.74):
        """Matches pulsing Ready!! or anchors off static left-side Retreat button on the NR pre-map bar."""
        res = self.match_template(gray, "templates/ready_btn.png")
        if res is not None and res[0] >= threshold:
            return res
        ret = self.match_template(gray, "templates/nr_premap_retreat_btn.png", optional=True)
        if ret is not None and ret[0] >= 0.78:
            rx = max(0, min(gray.shape[1] - ret[2], gray.shape[1] - (ret[1][0] + ret[2])))
            ry = ret[1][1]
            return (ret[0], (rx, ry), ret[2], ret[3])
        return None

    def _is_take_all_enabled(self, match_res) -> bool:
        if self.last_color_frame is None or match_res is None:
            return True
        _, (lx, ly), tw, th = match_res
        sh, sw = self.last_color_frame.shape[:2]
        x1, y1 = max(0, lx), max(0, ly)
        x2, y2 = min(sw, lx + tw), min(sh, ly + th)
        if x2 <= x1 or y2 <= y1:
            return True
        patch = self.last_color_frame[y1:y2, x1:x2]
        mean_b = float(patch[:, :, 0].mean())
        mean_r = float(patch[:, :, 2].mean())
        return (mean_r - mean_b) >= 35.0

    def _read_nr_toggle_states(self, gray):
        """Reads Ninjutsu & Secret Technique toggle dot colors (orange=ON, gray=OFF) from the bottom battle HUD."""
        out = {"ninjutsu": (None, None), "secret": (None, None)}
        if self.last_color_frame is None:
            return out
        sh, sw = self.last_color_frame.shape[:2]
        specs = (
            ("ninjutsu", "templates/nr_ninjutsu_btn.png", NR_TOGGLE_DOT_OFFSETS["ninjutsu"]),
            ("secret", "templates/nr_secret_btn.png", NR_TOGGLE_DOT_OFFSETS["secret"]),
        )
        for key, tmpl, (dx, dy) in specs:
            res = self.match_template(gray, tmpl, optional=True)
            if res is None or res[0] < 0.75:
                continue
            _, (lx, ly), tw, th = res
            exp_x, exp_y = lx + dx, ly + dy
            x1 = max(0, min(sw - 1, exp_x - 12))
            x2 = max(x1 + 1, min(sw, exp_x + 12))
            y1 = max(0, min(sh - 1, exp_y - 12))
            y2 = max(y1 + 1, min(sh, exp_y + 12))
            win = self.last_color_frame[y1:y2, x1:x2]
            if win.size == 0:
                continue
            bright = win.mean(axis=2)
            by, bx = np.unravel_index(np.argmax(bright), bright.shape)
            px, py = x1 + int(bx), y1 + int(by)
            patch = self.last_color_frame[max(0, py - 3):min(sh, py + 4), max(0, px - 3):min(sw, px + 4)]
            if patch.size == 0:
                continue
            b = float(patch[:, :, 0].mean())
            r = float(patch[:, :, 2].mean())
            mean_v = float(patch.mean())
            if (r - b) >= 40.0 and r >= 150.0:
                state = "ON"
            elif abs(r - b) <= 25.0 and mean_v >= 110.0:
                state = "OFF"
            else:
                state = None
            tap_x = lx + tw // 2
            tap_y = ly + th // 2
            out[key] = (state, (tap_x, tap_y))
        return out

    # Class constants for Home Carousel ring topology (left-to-right; Swipe Left = +1, Swipe Right = -1)
    CAROUSEL_RING = ("STORY", "EM", "TRIAL", "PC", "NR")
    CAROUSEL_CARD_TEMPLATES = (
        ("STORY", "templates/menu_story_btn.png"),
        ("EM", "templates/menu_emergency_mission.png"),
        ("TRIAL", "templates/menu_trial_btn.png"),
        ("PC", "templates/menu_pc_btn.png"),
        ("NR", "templates/menu_nr_btn.png"),
    )

    def _switch_nr_team_on_ready(self, gray, target_team: int, current_team: int):
        """Switches the Ninja Road pre-battle team deck (1..3) with humanized swipe geometry, settle delay, arrow + firm retry."""
        target_team = max(1, min(3, int(target_team)))
        current_team = max(1, min(3, int(current_team)))
        if target_team == current_team:
            return current_team, gray
        is_hum = self.humanizer.get("preset") != "OFF"
        # Let the Map Ready!! screen finish its entrance transition before touching the team deck
        self._human_sleep(0.25)
        try:
            gray = self.get_gray_screenshot()
        except Exception:
            pass
        diff = target_team - current_team
        steps = abs(diff)
        base_sx, base_ex = (560, 160) if diff > 0 else (160, 560)
        arrow_x = 697 if diff > 0 else 23
        for step_i in range(steps):
            before_strip = gray[1040:1205, 70:650].copy() if gray is not None else None
            s_x = base_sx + (random.randint(-38, 38) if is_hum else 0)
            e_x = base_ex + (random.randint(-38, 38) if is_hum else 0)
            s_y = 1120 + (random.randint(-28, 28) if is_hum else 0)
            e_y = s_y + (random.randint(-18, 18) if is_hum else 0)
            sw_dur = random.uniform(0.18, 0.28) if is_hum else 0.26
            self.safe_swipe(
                s_x, s_y, e_x, e_y, duration=sw_dur,
                label=f"NR Strategy Team {current_team} -> {target_team} ({step_i + 1}/{steps})",
            )
            self._human_sleep(0.42)
            gray = self.get_gray_screenshot()
            if before_strip is not None and gray is not None:
                mean_diff = float(np.mean(np.abs(gray[1040:1205, 70:650].astype(np.int16) - before_strip.astype(np.int16))))
                if mean_diff < 4.0:
                    self.safe_click(
                        arrow_x, 1037,
                        f"NR Strategy Team Arrow Fallback {current_team} -> {target_team} ({step_i + 1}/{steps})",
                        jitter_x=8, jitter_y=18,
                    )
                    self._human_sleep(0.45)
                    gray = self.get_gray_screenshot()
                    mean_diff2 = float(np.mean(np.abs(gray[1040:1205, 70:650].astype(np.int16) - before_strip.astype(np.int16))))
                    if mean_diff2 < 4.0:
                        fx1 = (580 if diff > 0 else 140) + (random.randint(-30, 30) if is_hum else 0)
                        fx2 = (140 if diff > 0 else 580) + (random.randint(-30, 30) if is_hum else 0)
                        fy1 = 1100 + (random.randint(-22, 22) if is_hum else 0)
                        fy2 = fy1 + (random.randint(-18, 18) if is_hum else 0)
                        fdur = random.uniform(0.24, 0.34) if is_hum else 0.32
                        self.safe_swipe(
                            fx1, fy1, fx2, fy2, duration=fdur,
                            label=f"NR Strategy Team Firm Swipe {current_team} -> {target_team} ({step_i + 1}/{steps})",
                        )
                        self._human_sleep(0.45)
                        gray = self.get_gray_screenshot()
        # Extra brief settle after final slide so Ready!! launches with the newly selected team
        self._human_sleep(0.15)
        try:
            gray = self.get_gray_screenshot()
        except Exception:
            pass
        self.log(f"[NR Strategy] Switched Ninja Road deck: Team {current_team} -> Team {target_team}.")
        return target_team, gray

    def detect_nr_map_number(self, gray, allowed_stages=None, return_score=False, debug_on_miss=False, is_home=None, hint_stage=None, skip_guards=False):
        if not self.nr_map_templates:
            self._last_nr_map_margin = 0.0
            return (None, 0.0) if return_score else None

        if not skip_guards:
            on_home = self.is_on_main_menu(gray, skip_map_check=True) if is_home is None else is_home
            if (
                on_home
                or self.is_on_title_screen(gray, 0.70)
                or self.is_visible(gray, "templates/challenge_btn.png", 0.75, optional=True)
                or self.is_visible(gray, "templates/ramen_start_mission.png", 0.72, optional=True)
                or self.is_visible(gray, "templates/nav_back_btn.png", 0.90, optional=True)
                or self.is_visible(gray, "templates/next_btn.png", 0.75, optional=True)
                or self.is_visible(gray, "templates/no_teams_ok.png", 0.75, optional=True)
                or self.is_visible(gray, "templates/mission_complete.png", 0.80, optional=True)
            ):
                self._last_nr_map_margin = 0.0
                return (None, 0.0) if return_score else None

        sh, sw = gray.shape
        if sh < 120 or sw < 360:
            self._last_nr_map_margin = 0.0
            return (None, 0.0) if return_score else None

        hud_crop = gray[0:120, 80:360]

        def _score_stage(stage):
            cached = self.nr_map_templates.get(stage)
            if cached is None:
                return None
            variants = cached.get("map_variants")
            if not variants:
                variants = [(cached["image"], cached.get("digit_box"), cached.get("clean_digit"))]
            best_comb = -1.0
            for v_arr, d_box, clean_tmpl in variants:
                th, tw = v_arr.shape[:2]
                if th > hud_crop.shape[0] or tw > hud_crop.shape[1]:
                    continue
                try:
                    res = cv2.matchTemplate(hud_crop, v_arr, cv2.TM_CCOEFF_NORMED)
                    _, full_sc, _, loc = cv2.minMaxLoc(res)
                    if not np.isfinite(full_sc) or full_sc < 0.42:
                        continue
                    sc_val = float(full_sc)
                    if clean_tmpl is not None and d_box is not None:
                        dy1, dy2, dx1, dx2 = d_box
                        wy1 = max(0, loc[1] + dy1 - 3)
                        wy2 = min(hud_crop.shape[0], loc[1] + dy2 + 3)
                        wx1 = max(0, loc[0] + dx1 - 3)
                        wx2 = min(hud_crop.shape[1], loc[0] + dx2 + 3)
                        live_win = hud_crop[wy1:wy2, wx1:wx2]
                        if live_win.shape[0] >= clean_tmpl.shape[0] and live_win.shape[1] >= clean_tmpl.shape[1]:
                            clean_live = normalize_hud_digits(live_win)
                            if float(np.std(clean_tmpl)) > 5.0 and float(np.std(clean_live)) > 5.0:
                                d_res = cv2.matchTemplate(clean_live, clean_tmpl, cv2.TM_CCOEFF_NORMED)
                                _, digit_sc, _, _ = cv2.minMaxLoc(d_res)
                                if np.isfinite(digit_sc):
                                    sc_val = 0.86 * float(digit_sc) + 0.14 * float(full_sc)
                    if sc_val > best_comb:
                        best_comb = sc_val
                except Exception:
                    pass
            return (best_comb, stage) if best_comb >= 0.0 else None

        if not allowed_stages and hint_stage is not None and 1 <= hint_stage <= 20:
            fast_window = [s for s in (hint_stage - 1, hint_stage, hint_stage + 1) if 1 <= s <= 20 and s in self.nr_map_templates]
            if fast_window:
                fast_scored = []
                for stage in fast_window:
                    res_st = _score_stage(stage)
                    if res_st is not None:
                        fast_scored.append(res_st)
                if fast_scored:
                    fast_scored.sort(reverse=True)
                    f_best, f_stage = fast_scored[0]
                    f_runner = fast_scored[1][0] if len(fast_scored) > 1 else 0.0
                    f_margin = (f_best - f_runner) if len(fast_scored) > 1 else 1.0
                    if f_best >= NR_MAP_OVERRULE_THRESHOLD and f_margin >= 0.025:
                        self._last_nr_map_margin = f_margin
                        return (f_stage, f_best) if return_score else f_stage

        candidates = allowed_stages if allowed_stages else sorted(self.nr_map_templates.keys())
        scored = []
        for stage in candidates:
            res_st = _score_stage(stage)
            if res_st is not None:
                scored.append(res_st)

        if not scored:
            self._last_nr_map_margin = 0.0
            return (None, 0.0) if return_score else None

        scored.sort(reverse=True)
        best_score, best_stage = scored[0]
        runner_score = scored[1][0] if len(scored) > 1 else 0.0
        self._last_nr_map_margin = (best_score - runner_score) if len(scored) > 1 else 1.0
        if best_score >= NR_MAP_MATCH_THRESHOLD:
            return (best_stage, best_score) if return_score else best_stage

        if debug_on_miss:
            runner_up = f", map_{scored[1][1]}.png ({scored[1][0]:.2f})" if len(scored) > 1 else ""
            self.log(
                f"[NR Map Debug] Top candidate map_{best_stage}.png ({best_score:.2f}{runner_up}) "
                f"below {NR_MAP_MATCH_THRESHOLD:.2f}."
            )
        return (None, best_score) if return_score else None

    def has_active_nr_ui(self, gray, allow_map_only=False, is_home=None):
        if (
            self.is_visible(gray, "templates/pc_opponent.png", 0.78, optional=True)
            or self.is_visible(gray, "templates/pc_start_btn.png", 0.80, optional=True)
        ):
            return False
        for path, _, threshold in NINJA_ROAD_ACTIONS:
            if self.is_visible(gray, path, threshold, optional=True):
                return True
        if allow_map_only:
            stage, score = self.detect_nr_map_number(gray, return_score=True, is_home=is_home)
            return stage is not None and score >= NR_MAP_OVERRULE_THRESHOLD
        return False

    def has_in_progress_nr_battle(self, gray, is_home=None):
        """Returns True ONLY when inside an active Ninja Road run or post-battle screen (never on Start Mission / Depart)."""
        if (
            self.is_visible(gray, "templates/challenge_btn.png", 0.74, optional=True)
            or self.is_visible(gray, "templates/ramen_start_mission.png", 0.72, optional=True)
            or self.is_visible(gray, "templates/depart_btn.png", 0.80, optional=True)
        ):
            return False
        for path, threshold in (
            ("templates/ready_btn.png", 0.80),
            ("templates/auto_off.png", 0.90),
            ("templates/auto_on.png", 0.85),
            ("templates/no_teams_ok.png", 0.85),
            ("templates/mission_complete.png", 0.85),
            ("templates/next_btn.png", 0.78),
            ("templates/story_results_header.png", 0.80),
        ):
            if self.is_visible(gray, path, threshold, optional=True):
                return True
        stage, score = self.detect_nr_map_number(gray, return_score=True, is_home=is_home)
        return stage is not None and score >= NR_MAP_OVERRULE_THRESHOLD

    def is_on_main_menu(self, gray, skip_map_check=False):
        if (
            self.is_on_title_screen(gray, 0.68)
            or self.is_visible(gray, "templates/midnight_recovery/warning.png", 0.78, optional=True)
            or self.is_visible(gray, "templates/midnight_recovery/data_update_context.png", 0.78, optional=True)
            or self.is_visible(gray, "templates/trial_header.png", 0.80, optional=True)
            or self.is_visible(gray, "templates/em_header.png", 0.80, optional=True)
            or self.is_visible(gray, "templates/story_select_mode_header.png", 0.78, optional=True)
            or self.is_visible(gray, "templates/story_menu_header.png", 0.78, optional=True)
            or self.is_visible(gray, "templates/story_sub_banner.png", 0.78, optional=True)
            or self.is_visible(gray, "templates/story_play_style_header.png", 0.78, optional=True)
        ):
            return False

        # In-battle UI has Auto button at top right (checked in 0.4ms)
        if self.is_visible(gray, "templates/auto_off.png", 0.85, optional=True):
            return False

        if not skip_map_check and self.has_active_nr_ui(gray, allow_map_only=True, is_home=False):
            return False

        if (
            self.is_visible(gray, "templates/pc_opponent.png", 0.82, optional=True)
            or self.is_visible(gray, "templates/pc_start_btn.png", 0.82, optional=True)
            or self.is_visible(gray, "templates/pc_victory.png", 0.82, optional=True)
            or self.is_visible(gray, "templates/pc_reward_ok.png", 0.82, optional=True)
            or self.is_visible(gray, "templates/ramen_start_mission.png", 0.75, optional=True)
            or self.is_visible(gray, "templates/ramen_retry.png", 0.78, optional=True)
            or self.is_visible(gray, "templates/select_helper.png", 0.72, optional=True)
            or self.is_visible(gray, "templates/select_team_header.png", 0.76, optional=True)
        ):
            return False

        # Check Home carousel buttons & Present/Notice/Trial badges BEFORE nav_back_btn
        # (when the carousel lands on Phantom Castle, the Villages button darkens and matches nav_back_btn ~0.94!).
        if (
            self.is_visible(gray, "templates/menu_nr_btn.png", 0.78)
            or self.is_visible(gray, "templates/menu_pc_btn.png", 0.78)
            or self.is_visible(gray, "templates/menu_emergency_mission.png", 0.78)
            or self.is_visible(gray, "templates/menu_trial_btn.png", 0.78, optional=True)
            or self.is_visible(gray, "templates/menu_story_btn.png", 0.78, optional=True)
        ):
            return True

        # Tight text-only crops exclude top-right red notification badges; 0.68 tolerates animated auras.
        if any(self.is_visible(gray, path, 0.68, optional=True) for path in HOME_MENU_TEMPLATES):
            return True

        if self.is_visible(gray, "templates/nav_back_btn.png", 0.90):
            return False

        # Secondary Home Screen check: 6 white-outlined tab labels (Villages..Other) on the bottom scroll bar
        sh, sw = gray.shape
        if sh >= 1270 and sw >= 700 and float(np.mean(gray)) > 55.0:
            label_strip = gray[1248:1272, 12:708]
            tab_width = label_strip.shape[1] // 6
            outlined_tabs = 0
            for idx in range(6):
                sl = label_strip[:, idx * tab_width : (idx + 1) * tab_width]
                white_px = int(np.count_nonzero(sl > 215))
                dark_px = int(np.count_nonzero(sl < 55))
                if 18 <= white_px <= 550 and dark_px >= 60:
                    outlined_tabs += 1
            if outlined_tabs >= 4:
                return True

        return False

    def note_transition(self, action, before):
        self.pending_transition = {
            "action": action,
            "before": self.fingerprint(before),
            "started": time.monotonic(),
            "warned": False,
        }

    def verify_transition(self, gray):
        if self.pending_transition is None:
            return

        now = time.monotonic()
        delta = float(np.mean(np.abs(self.fingerprint(gray) - self.pending_transition["before"])))
        if delta >= 1.5:
            self.log(f"[Transition] Screen changed after {self.pending_transition['action']}.")
            self.pending_transition = None
            self.last_executable_action = None
        elif (
            now - self.pending_transition["started"] >= TRANSITION_TIMEOUT
            and not self.pending_transition["warned"]
        ):
            self.log(
                f"[Transition Warning] No visible screen change after "
                f"{self.pending_transition['action']}. Rechecking current screen."
            )
            self.pending_transition["warned"] = True

    # -------------------- HUMANIZER & SAFETY GUARD --------------------
    def _is_safe_double_tap(self, rel_path="", label="") -> bool:
        cfg = self.humanizer
        if cfg.get("preset") == "OFF" or float(cfg.get("double_tap_prob", 0.0)) <= 0.0:
            return False
        base = os.path.basename(str(rel_path or "")).lower()
        if base not in self.SAFE_DOUBLE_TAP_TEMPLATES:
            return False
        rp_low = str(rel_path or "").lower()
        lbl_low = str(label or "").lower()
        for kw in self.FORBIDDEN_DOUBLE_TAP_KEYWORDS:
            if kw in rp_low or kw in lbl_low:
                return False
        return True

    def _sample_human_point(
        self, x, y, bounds=None, jitter_px=5, sw=EXPECTED_WIDTH, sh=EXPECTED_HEIGHT, jitter_x=None, jitter_y=None
    ) -> tuple:
        cfg = self.humanizer
        j_scale = float(cfg.get("jitter_scale", 0.0))
        if cfg.get("preset") == "OFF" or j_scale <= 0.0:
            return (max(0, min(int(x), sw - 1)), max(0, min(int(y), sh - 1)))

        rp = getattr(self, "_rhythm_profile", None) or {}
        b_scale = min(1.0, j_scale)
        bias_x = int(round(rp.get("jitter_bias_x", 0) * b_scale))
        bias_y = int(round(rp.get("jitter_bias_y", 0) * b_scale))

        if bounds is not None and len(bounds) == 4:
            left, top, width, height = map(int, bounds)
            max_dx = min(int(round(16 * j_scale)), max(2, int(width * 0.28)))
            max_dy = min(int(round(14 * j_scale)), max(2, int(height * 0.28)))
            margin_x = max(2, int(width * 0.18))
            margin_y = max(2, int(height * 0.18))
            min_x = left + margin_x
            max_x = max(min_x, left + max(1, width) - 1 - margin_x)
            min_y = top + margin_y
            max_y = max(min_y, top + max(1, height) - 1 - margin_y)
            dx = max(-max_dx, min(max_dx, int(round(random.gauss(0.0, max(1.0, max_dx * 0.45))))))
            dy = max(-max_dy, min(max_dy, int(round(random.gauss(0.0, max(1.0, max_dy * 0.45))))))
            tx = max(min_x, min(int(x) + bias_x + dx, max_x))
            ty = max(min_y, min(int(y) + bias_y + dy, max_y))
        elif jitter_x is not None or jitter_y is not None:
            rad_x = max(1, min(180, int(round((jitter_x if jitter_x is not None else jitter_px) * j_scale))))
            rad_y = max(1, min(140, int(round((jitter_y if jitter_y is not None else jitter_px) * j_scale))))
            dx = max(-rad_x, min(rad_x, int(round(random.gauss(0.0, max(0.8, rad_x * 0.48))))))
            dy = max(-rad_y, min(rad_y, int(round(random.gauss(0.0, max(0.8, rad_y * 0.48))))))
            tx = int(x) + bias_x + dx
            ty = int(y) + bias_y + dy
        else:
            rad = max(1, min(14, int(round(jitter_px * j_scale))))
            dx = max(-rad, min(rad, int(round(random.gauss(0.0, max(0.8, rad * 0.48))))))
            dy = max(-rad, min(rad, int(round(random.gauss(0.0, max(0.8, rad * 0.48))))))
            tx = int(x) + bias_x + dx
            ty = int(y) + bias_y + dy

        return (max(0, min(tx, sw - 1)), max(0, min(ty, sh - 1)))

    def _adb_human_press(self, x, y, hold_ms=None, sw=EXPECTED_WIDTH, sh=EXPECTED_HEIGHT):
        cfg = self.humanizer
        if cfg.get("preset") == "OFF" or int(cfg.get("touch_hold_max_ms", 0)) <= 0:
            ix = max(0, min(int(x), sw - 1))
            iy = max(0, min(int(y), sh - 1))
            self.device.click(ix, iy)
            return (ix, iy, ix, iy, 0)
        if hold_ms is not None:
            ms = max(45, min(320, int(hold_ms)))
        else:
            rp = getattr(self, "_rhythm_profile", None) or {}
            lo = max(35, int(cfg.get("touch_hold_min_ms", 60)))
            hi = max(lo, int(cfg.get("touch_hold_max_ms", 145)))
            base_ms = int(round(random.triangular(lo, hi, lo + (hi - lo) * 0.38)))
            ms = max(45, min(220, base_ms + int(rp.get("hold_offset_ms", 0))))
        dx = random.choices((-2, -1, 0, 1, 2), weights=(8, 28, 28, 28, 8))[0]
        dy = random.choices((-2, -1, 0, 1, 2), weights=(8, 28, 28, 28, 8))[0]
        x1 = max(0, min(int(x), sw - 1))
        y1 = max(0, min(int(y), sh - 1))
        x2 = max(0, min(x1 + dx, sw - 1))
        y2 = max(0, min(y1 + dy, sh - 1))
        if getattr(self, "_hw_touch", None) is not None and self._hw_touch.enabled:
            if self._hw_touch.tap(self.device, x1, y1, x2, y2, ms, sw=sw, sh=sh):
                return (x1, y1, x2, y2, ms)
        self.device.shell(f"input swipe {x1} {y1} {x2} {y2} {ms}", timeout=ADB_SOCKET_TIMEOUT)
        return (x1, y1, x2, y2, ms)

    def _interruptible_sleep(self, sec: float, keep_watchdog_quiet: bool = False):
        end_at = time.monotonic() + max(0.0, float(sec))
        while time.monotonic() < end_at:
            if self.stop_now or self.paused:
                break
            rem = end_at - time.monotonic()
            time.sleep(min(0.25, max(0.0, rem)))
            if keep_watchdog_quiet:
                self.last_screen_change = time.monotonic()

    def _human_delay(self, base_sec: float, kind: str = "menu") -> float:
        cfg = self.humanizer
        t_scale = float(cfg.get("timing_scale", 0.0))
        if cfg.get("preset") == "OFF" or t_scale <= 0.0:
            return float(base_sec)
        rp = getattr(self, "_rhythm_profile", None) or {}
        t_mult = float(rp.get("timing_mult", 1.0))
        h_prob = float(cfg.get("hesitation_prob", 0.0))
        if kind == "inter_run":
            eff = max(0.8, min(3.2, random.lognormvariate(math.log(1.5), 0.35) * max(0.5, t_scale) * t_mult))
            if random.random() < min(0.06, h_prob):
                eff += random.uniform(2.5, 5.5)
            return eff
        mult = max(0.68, min(1.35, random.lognormvariate(0.0, 0.22)))
        eff = float(base_sec) * (1.0 + (mult - 1.0) * t_scale) * t_mult
        if kind == "menu" and random.random() < h_prob:
            eff += random.uniform(0.7, 1.8)
        return eff

    def _human_sleep(self, base_sec: float, spread: float = 0.22, min_sec: float = 0.03):
        base = max(0.0, float(base_sec))
        cfg = self.humanizer
        t_scale = float(cfg.get("timing_scale", 0.0))
        if cfg.get("preset") == "OFF" or t_scale <= 0.0 or base <= 0.04:
            time.sleep(base)
            return
        rp = getattr(self, "_rhythm_profile", None) or {}
        t_mult = float(rp.get("timing_mult", 1.0))
        eff_spread = min(0.35, max(0.08, float(spread) * min(1.35, max(0.5, t_scale))))
        lo = max(float(min_sec), base * (1.0 - eff_spread))
        hi = base * (1.0 + eff_spread)
        mode_v = max(lo, min(hi, base * t_mult))
        time.sleep(random.triangular(lo, hi, mode_v))

    def _can_close_game_for_mode(self) -> bool:
        return self.selected_mode in self.AUTO_REENTRY_MODES

    def _enter_safety_break(
        self,
        duration_sec: float,
        reason: str,
        force_close_if_supported: bool = True,
        force_close_override: bool = False,
    ) -> bool:
        dur = max(5.0, float(duration_sec))
        self.is_on_scheduled_break = True
        self.break_reason = reason
        self.break_resume_epoch = time.time() + dur
        closed_game = False
        try:
            dur_disp = f"{int(round(dur))}s" if dur < 90.0 else f"{max(1, int(round(dur / 60.0)))}m"
            resume_str = time.strftime("%H:%M:%S", time.localtime(self.break_resume_epoch))
            self.log(f"[Safety Break] {reason}: resting ~{dur_disp} until {resume_str}.")
            self.update_ui(f"Resting - {reason} (until {resume_str})")

            if force_close_override:
                should_close = bool(force_close_if_supported and self.device is not None)
                mode_allows = True
            else:
                should_close = bool(
                    self.humanizer.get("close_game_on_break", True)
                    and force_close_if_supported
                    and self.device is not None
                )
                mode_allows = self._can_close_game_for_mode()

            if should_close:
                if not self.active_game_package or any(lw in self.active_game_package.lower() for lw in ("lawnchair", "launcher", "systemui")):
                    self._discover_blazing_package()
                if force_close_override and not self.active_game_package:
                    self.active_game_package = self._discover_blazing_package()
                if mode_allows and not force_close_override and self.selected_mode in ("RAMEN_MISSION_ONLY", "TRIAL_MISSION_ONLY"):
                    if not self._capture_mission_reentry_before_close():
                        mode_allows = False
                        self.log("[Safety Break] Mission fingerprint not ready yet; keeping game open safely for this break.")
                if mode_allows and self.active_game_package:
                    try:
                        self.device.shell(f"am force-stop {self.active_game_package}", timeout=5.0)
                        time.sleep(0.8)
                        pids = (self.device.shell(f"pidof {self.active_game_package}", timeout=2.5) or "").strip()
                        if pids:
                            self.device.shell(f"am force-stop {self.active_game_package}", timeout=5.0)
                            time.sleep(0.6)
                            pids = (self.device.shell(f"pidof {self.active_game_package}", timeout=2.5) or "").strip()
                        if pids:
                            closed_game = False
                            self.log(f"[Safety Break] Game ({self.active_game_package}) stayed open after force-stop; idling safely instead.")
                        else:
                            closed_game = True
                            pkg_note = f" ({self.active_game_package})" if force_close_override else ""
                            self.log(f"[Safety Break] Closed game cleanly{pkg_note}; will reopen and log back in after break.")
                    except Exception as e:
                        self.log(f"[Safety Break] Could not close app cleanly ({e}); idling safely instead.")
                elif not mode_allows:
                    self.log("[Safety Break] Keeping game open on current stage during break so progress stays loaded.")

            while time.time() < self.break_resume_epoch and not self.stop_now and not self.stop_after_current:
                now_m = time.monotonic()
                self.last_screen_change = now_m
                self.last_watchdog_log = now_m
                self.watchdog_stuck_ticks = 0
                if self.paused:
                    t0 = time.time()
                    time.sleep(1.0)
                    self.break_resume_epoch += max(0.0, time.time() - t0)
                else:
                    time.sleep(min(1.0, max(0.05, self.break_resume_epoch - time.time())))
        finally:
            self.is_on_scheduled_break = False
            self.break_resume_epoch = 0.0
            self.break_reason = ""

        if self.stop_now or self.stop_after_current:
            return False

        self._cycle_refills_used = 0
        self._active_window_start_mono = time.monotonic()
        a_min = int(self.humanizer.get("active_min_m", 45))
        a_max = max(a_min, int(self.humanizer.get("active_max_m", 90)))
        self._active_window_limit_sec = random.uniform(a_min * 60.0, a_max * 60.0)

        if closed_game and self.active_game_package and self.device is not None:
            try:
                self.device.shell(
                    f"monkey -p {self.active_game_package} -c android.intent.category.LAUNCHER 1",
                    timeout=5.0,
                )
                now_m = time.monotonic()
                self.last_crash_relaunch_at = now_m
                self.daily_reset_recovering = True
                self.daily_reset_started = now_m
                self._break_relaunch_pending = True
                self.home_menu_frames = 0
                self.log("[Safety Break] Break complete — relaunching game and navigating back in...")
                self.update_ui("Resuming - Launching Game")
                self._interruptible_sleep(5.0, keep_watchdog_quiet=True)
                return True
            except Exception as e:
                self.log(f"[Safety Break] Relaunch command failed ({e}); recovering cleanly.")
        self.log("[Safety Break] Break complete — resuming operations.")
        return False

    def force_relaunch_game(self) -> bool:
        """Closes and relaunches Blazing on the active ADB device on remote command."""
        if self.device is None:
            self.log("[Remote] Cannot relaunch game: no active ADB device connected.")
            return False
        if not self.active_game_package:
            self._discover_blazing_package()
        pkg = self.active_game_package or "com.reblazing.nbrc"
        try:
            self.device.shell(f"am force-stop {pkg}", timeout=5.0)
            time.sleep(1.5)
            self.device.shell(
                f"monkey -p {pkg} -c android.intent.category.LAUNCHER 1",
                timeout=5.0,
            )
            now_m = time.monotonic()
            self.last_crash_relaunch_at = now_m
            self.daily_reset_recovering = True
            self.daily_reset_started = now_m
            self._break_relaunch_pending = True
            self.home_menu_frames = 0
            self.log("[Remote] Relaunched game cleanly; navigating back into mode...")
            self.update_ui("Resuming - Launching Game")
            return True
        except Exception as exc:
            self.log(f"[Remote] Relaunch command failed ({exc}).")
            return False

    def _compute_sleep_window_remaining_sec(self, now_wall=None) -> float:
        """Returns remaining seconds if local time falls inside the optional Sleep Window, else 0.0."""
        cfg = self.humanizer
        if not cfg.get("sleep_window_enabled", False):
            return 0.0
        start_h = int(cfg.get("sleep_start_hour", 1))
        end_h = int(cfg.get("sleep_end_hour", 8))
        if start_h == end_h:
            return 0.0
        jitter_m = max(0, int(cfg.get("sleep_jitter_m", 25)))
        now = float(now_wall if now_wall is not None else time.time())
        lt = time.localtime(now)
        day_key = f"{lt.tm_year:04d}-{lt.tm_mon:02d}-{lt.tm_mday:02d}"
        if getattr(self, "_sleep_drift_day", "") != day_key:
            self._sleep_drift_day = day_key
            j_sec = jitter_m * 60.0
            self._sleep_start_drift_sec = random.uniform(-j_sec, j_sec) if j_sec > 0 else 0.0
            self._sleep_end_drift_sec = random.uniform(-j_sec, j_sec) if j_sec > 0 else 0.0

        mid_epoch = time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday, 0, 0, 0, lt.tm_wday, lt.tm_yday, lt.tm_isdst))
        dur_h = (end_h - start_h) % 24
        for day_off in (-86400.0, 0.0, 86400.0):
            win_start = mid_epoch + day_off + start_h * 3600.0 + self._sleep_start_drift_sec
            win_end = max(
                win_start + 1800.0,
                win_start + dur_h * 3600.0 + (self._sleep_end_drift_sec - self._sleep_start_drift_sec),
            )
            if win_start <= now < win_end:
                return float(win_end - now)
        return 0.0

    def _check_boundary_safety_pause(self) -> tuple:
        if self._pending_inter_run_pause:
            self._pending_inter_run_pause = False
            if self.humanizer.get("preset") != "OFF" and not self.stop_now and not self.stop_after_current:
                pause_s = self._human_delay(2.5, "inter_run")
                self._interruptible_sleep(pause_s, keep_watchdog_quiet=True)
                if self.stop_now or self.stop_after_current:
                    return (False, False)

        cfg = self.humanizer
        if cfg.get("sleep_window_enabled", False):
            sleep_rem = self._compute_sleep_window_remaining_sec()
            if sleep_rem >= 60.0:
                sh = int(cfg.get("sleep_start_hour", 1))
                eh = int(cfg.get("sleep_end_hour", 8))
                jm = int(cfg.get("sleep_jitter_m", 25))
                self.log(f"[Safety Break] Sleep Window active ({sh:02d}:00-{eh:02d}:00 ±{jm}m) — resting until wake-up.")
                relaunched = self._enter_safety_break(sleep_rem, "Sleep Window")
                return (True, relaunched)

        cap = int(cfg.get("hourly_run_cap", 0) or 0)
        now_w = time.time()
        if cap > 0:
            while self._run_completion_times and (now_w - self._run_completion_times[0]) > 3600.0:
                self._run_completion_times.popleft()
            if (now_w - self._hourly_cap_rolled_at) >= 3600.0 or self._hourly_cap_rolled_at <= 0.0:
                self._hourly_cap_rolled_at = now_w
                self._hourly_cap_jitter = random.choice((-1, 0, 1)) if cfg.get("preset") != "OFF" else 0
            eff_cap = max(1, cap + self._hourly_cap_jitter)
            if len(self._run_completion_times) >= eff_cap:
                wait_s = max(60.0, (self._run_completion_times[0] + 3600.0) - now_w) + random.uniform(60.0, 240.0)
                self.log(f"[Hourly Cap] Reached {len(self._run_completion_times)}/{eff_cap} runs in rolling hour.")
                relaunched = self._enter_safety_break(wait_s, "Hourly Quota")
                return (True, relaunched)

        if cfg.get("breaks_enabled", False) and self._active_window_limit_sec > 0.0:
            if (time.monotonic() - self._active_window_start_mono) >= self._active_window_limit_sec:
                b_min = int(cfg.get("break_min_m", 15))
                b_max = max(b_min, int(cfg.get("break_max_m", 45)))
                brk_s = random.uniform(b_min * 60.0, b_max * 60.0)
                relaunched = self._enter_safety_break(brk_s, "Scheduled Break")
                return (True, relaunched)

        return (False, False)

    def _is_pc_night_pause_active(self, now_wall=None) -> tuple:
        """Skips Phantom Castle overnight (01:00-07:00 +/-18m local) when Humanizer != OFF."""
        if self.humanizer.get("preset") == "OFF":
            return (False, 0.0)
        now = float(now_wall if now_wall is not None else time.time())
        lt = time.localtime(now)
        day_key = f"{lt.tm_year:04d}-{lt.tm_mon:02d}-{lt.tm_mday:02d}"
        if getattr(self, "_pc_night_drift_day", "") != day_key:
            self._pc_night_drift_day = day_key
            self._pc_night_start_drift = random.uniform(-18.0 * 60.0, 18.0 * 60.0)
            self._pc_night_end_drift = random.uniform(-18.0 * 60.0, 18.0 * 60.0)
        mid_epoch = time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday, 0, 0, 0, lt.tm_wday, lt.tm_yday, lt.tm_isdst))
        for day_off in (-86400.0, 0.0, 86400.0):
            win_start = mid_epoch + day_off + 1 * 3600.0 + self._pc_night_start_drift
            win_end = mid_epoch + day_off + 7 * 3600.0 + self._pc_night_end_drift
            if win_start <= now < win_end:
                return (True, float(win_end))
        return (False, 0.0)

    def _pick_next_pc_wait_sec(self) -> float:
        """Returns 25m when OFF, or a human-varied 30m/1h/1h30m/2h/2h30m return interval when Guard is ON."""
        if self.humanizer.get("preset") == "OFF":
            return float(PC_REGEN_SECONDS)
        chosen_min = random.choice((30, 60, 90, 120, 150))
        return float(max(25 * 60, chosen_min * 60 + random.randint(-90, 180)))

    def is_human_check_visible(self, gray) -> bool:
        """Detects the in-game 'Are you here?' anti-bot modal without clicking or solving it."""
        if gray is None or getattr(gray, "size", 0) == 0:
            return False
        m = self.match_template(gray[150:520, 100:620], "templates/human_check_header.png", optional=True)
        if m is not None and m[0] >= 0.78:
            return True
        now_m = time.monotonic()
        last_ocr = float(getattr(self, "_last_human_check_ocr_at", 0.0))
        if (now_m - last_ocr) >= 3.0 and gray.shape[0] >= 520 and gray.shape[1] >= 520:
            # Bright parchment/cream interior pre-filter avoids running OCR on battles/menus
            if float(gray[380:520, 200:520].mean()) >= 148.0:
                self._last_human_check_ocr_at = now_m
                bgr = self._get_last_bgr_720(gray)
                if bgr is not None:
                    lines = winrt_ocr_lines(bgr, roi=(110, 240, 610, 700), scale=1.0, timeout=3.0)
                    joined = " ".join(str(ln[2]) for ln in lines).lower()
                    if any(tok in joined for tok in (
                        "are you here",
                        "played for a long time",
                        "answer one question",
                        "start your battle again",
                    )):
                        return True
        return False

    def find_and_tap(
        self,
        gray,
        rel_path,
        threshold=0.85,
        label="",
        click_anchor="center",
        double_tap=False,
        optional=False,
        precomputed_match=None,
    ):
        now = time.monotonic()
        if rel_path.endswith("ready_btn.png"):
            btn_cd = 0.20 if self.humanizer.get("preset") == "OFF" else random.uniform(0.20, 0.28)
        elif (
            rel_path in STAMINA_REFILL_TEMPLATES
            or rel_path.endswith((
                "next_btn.png",
                "nr_retreat_btn.png",
                "nr_retreat_yes.png",
                "stamina_yes.png",
                "depart_btn.png",
                "challenge_btn.png",
                "ramen_start_mission.png",
                "auto_off.png",
            ))
        ):
            btn_cd = 0.30
        else:
            btn_cd = ACTION_COOLDOWN
        if self.humanizer.get("preset") != "OFF" and not rel_path.endswith("ready_btn.png"):
            btn_cd *= random.uniform(0.85, 1.30)
        if now - self.last_action_at[rel_path] < btn_cd:
            return False

        if precomputed_match is not None:
            result = precomputed_match
        elif rel_path.endswith("title_screen.png"):
            result = self.match_title_screen(gray)
        else:
            result = self.match_template(gray, rel_path, optional=optional)

        if result is None:
            return False

        score, (left, top), width, height = result
        if score < threshold:
            return False

        sh, sw = gray.shape
        if click_anchor == "top_left":
            x, y = left, top
        else:
            x = left + width // 2
            y = top + height // 2
        x = max(0, min(int(x), sw - 1))
        y = max(0, min(int(y), sh - 1))

        if self.humanizer.get("preset") != "OFF" and not rel_path.endswith((
            "ready_btn.png", "auto_off.png", "nr_ninjutsu_btn.png", "nr_secret_btn.png"
        )):
            extra = self._human_delay(0.18, "menu") - 0.18
            if extra > 0.05:
                self._interruptible_sleep(extra, keep_watchdog_quiet=True)
                if self.stop_now or self.paused:
                    return False

        bounds = None if click_anchor == "top_left" else (left, top, width, height)
        tx, ty = self._sample_human_point(x, y, bounds=bounds, jitter_px=4, sw=sw, sh=sh)
        rp_dtap = float((getattr(self, "_rhythm_profile", None) or {}).get("dtap_mult", 1.0))
        eff_dtap_prob = min(0.50, max(0.0, float(self.humanizer.get("double_tap_prob", 0.0)) * rp_dtap))
        auto_double = (not double_tap) and self._is_safe_double_tap(rel_path, label) and (
            random.random() < eff_dtap_prob
        )
        eff_double = bool(double_tap or auto_double)

        try:
            self._adb_human_press(tx, ty, sw=sw, sh=sh)
            if eff_double:
                gap = random.uniform(0.11, 0.22) if self.humanizer.get("preset") != "OFF" else 0.06
                time.sleep(gap)
                tx2, ty2 = self._sample_human_point(tx, ty, bounds=bounds, jitter_px=2, sw=sw, sh=sh)
                self._adb_human_press(tx2, ty2, sw=sw, sh=sh)
            self.last_action_at[rel_path] = time.monotonic()
            self.last_action_label = label or rel_path
            fp = self.fingerprint(gray)
            self.last_executable_action = {
                "action": "tap",
                "x": int(x),
                "y": int(y),
                "bounds": bounds,
                "label": label or rel_path,
                "double_tap": bool(double_tap),
                "rel_path": rel_path,
                "screen_before": fp,
            }
            self.log(f"{label} (Match: {score:.2f}) -> {'Double-tap' if eff_double else 'Tap'} ({tx}, {ty})")
            return True
        except Exception as e:
            self.log(f"[ADB] Tap failed: {e}")
            return False

    def safe_click(self, x, y, label, jitter_px=5, allow_double=False, jitter_x=None, jitter_y=None):
        try:
            tx, ty = self._sample_human_point(
                int(x), int(y), bounds=None, jitter_px=jitter_px, jitter_x=jitter_x, jitter_y=jitter_y
            )
            self._adb_human_press(tx, ty)
            did_double = False
            if allow_double and self.humanizer.get("preset") != "OFF":
                lbl_low = str(label or "").lower()
                if not any(kw in lbl_low for kw in self.FORBIDDEN_DOUBLE_TAP_KEYWORDS):
                    rp_dtap = float((getattr(self, "_rhythm_profile", None) or {}).get("dtap_mult", 1.0))
                    eff_dtap_prob = min(0.50, max(0.0, float(self.humanizer.get("double_tap_prob", 0.0)) * rp_dtap))
                    if random.random() < eff_dtap_prob:
                        time.sleep(random.uniform(0.11, 0.22))
                        tx2, ty2 = self._sample_human_point(tx, ty, bounds=None, jitter_px=2)
                        self._adb_human_press(tx2, ty2)
                        did_double = True
            self.last_action_label = label
            fp = self.previous_fingerprint.copy() if self.previous_fingerprint is not None else None
            self.last_executable_action = {
                "action": "click",
                "x": int(x),
                "y": int(y),
                "label": label,
                "double_tap": False,
                "screen_before": fp,
            }
            self.log(f"{label} -> {'Double-tap' if did_double else 'Tap'} ({tx}, {ty})")
            return True
        except Exception as e:
            self.log(f"[ADB] Click failed: {e}")
            return False

    def safe_deep_tap(self, x, y, label, duration=0.12, double=True, jitter_px=3, jitter_x=None, jitter_y=None):
        try:
            tx, ty = self._sample_human_point(
                int(x), int(y), bounds=None, jitter_px=jitter_px, jitter_x=jitter_x, jitter_y=jitter_y
            )
            eff_dur = duration + (random.uniform(-0.015, 0.025) if self.humanizer.get("preset") != "OFF" else 0.0)
            ms = max(60, int(round(eff_dur * 1000)))
            self._adb_human_press(tx, ty, hold_ms=ms)
            if double:
                time.sleep(random.uniform(0.08, 0.16) if self.humanizer.get("preset") != "OFF" else 0.08)
                tx2, ty2 = self._sample_human_point(tx, ty, bounds=None, jitter_px=2)
                self._adb_human_press(tx2, ty2, hold_ms=ms)
            self.last_action_label = label
            fp = self.previous_fingerprint.copy() if self.previous_fingerprint is not None else None
            self.last_executable_action = {
                "action": "deep_tap",
                "x": int(x),
                "y": int(y),
                "label": label,
                "duration": duration,
                "double": double,
                "screen_before": fp,
            }
            t_txt = f"Deep Tap ({tx}, {ty}) [{ms}ms x 2]" if double else f"Deep Tap ({tx}, {ty}) [{ms}ms]"
            self.log(f"{label} -> {t_txt}")
            return True
        except Exception as e:
            self.log(f"[ADB] Deep tap failed: {e}")
            return False

    def safe_list_tap(self, x, y, label, taps=2, jitter_px=4, jitter_x=None, jitter_y=None):
        """
        Multi-tap helper for Naruto Blazing's Unity ScrollView lists (Trial elements,
        Emergency/Impact/Event banners, Difficulty rows). Single taps on resting scroll lists
        are frequently swallowed by the game engine; 2 quick humanized presses (escalating to 3
        on consecutive retries of the same label) reliably open every list banner.
        """
        try:
            prev_lbl = getattr(self, "_list_tap_last_label", "")
            streak = int(getattr(self, "_list_tap_streak", 0))
            if prev_lbl == label and self.last_action_label == label:
                streak += 1
            else:
                streak = 1
            self._list_tap_last_label = label
            self._list_tap_streak = streak

            eff_taps = max(2, int(taps))
            if streak >= 2:
                eff_taps = max(eff_taps, 3)

            tx, ty = self._sample_human_point(
                int(x), int(y), bounds=None, jitter_px=jitter_px, jitter_x=jitter_x, jitter_y=jitter_y
            )
            is_hum = self.humanizer.get("preset") != "OFF"
            ms = random.randint(72, 95) if is_hum else 80
            for idx in range(eff_taps):
                if idx > 0:
                    time.sleep(random.uniform(0.08, 0.13) if is_hum else 0.09)
                    tx_i, ty_i = self._sample_human_point(tx, ty, bounds=None, jitter_px=1)
                    ms_i = random.randint(70, 92) if is_hum else 80
                else:
                    tx_i, ty_i, ms_i = tx, ty, ms
                self._adb_human_press(tx_i, ty_i, hold_ms=ms_i)

            self.last_action_label = label
            fp = self.previous_fingerprint.copy() if self.previous_fingerprint is not None else None
            self.last_executable_action = {
                "action": "deep_tap",
                "x": int(x),
                "y": int(y),
                "label": label,
                "duration": ms / 1000.0,
                "double": True,
                "screen_before": fp,
            }
            self.log(f"{label} -> List Tap ({tx}, {ty}) [{ms}ms x {eff_taps}]")
            return True
        except Exception as e:
            self.log(f"[ADB] List tap failed: {e}")
            return False

    def safe_swipe(self, sx, sy, ex, ey, duration=0.30, label="Swipe", human_scroll=None):
        fp = self.previous_fingerprint.copy() if self.previous_fingerprint is not None else None
        is_hum = self.humanizer.get("preset") != "OFF"
        is_vert_scroll = (
            bool(human_scroll)
            if human_scroll is not None
            else (abs(int(ex) - int(sx)) <= 20 and abs(int(ey) - int(sy)) >= 120)
        )
        if is_hum and is_vert_scroll:
            x_off = max(-105, min(105, int(round(random.gauss(0.0, 55.0)))))
            sx_i = max(195, min(525, int(sx) + x_off))
            slant = random.randint(-28, 28)
            ex_i = max(165, min(555, sx_i + slant))
            dy_shift = random.randint(-20, 20)
            len_jitter = random.randint(-16, 16)
            sy_i = max(280, min(1080, int(sy) + dy_shift))
            ey_i = max(240, min(1100, int(ey) + dy_shift + len_jitter))
            eff_dur = max(0.16, float(duration) * random.uniform(0.84, 1.18))
        elif is_hum:
            jx1 = random.randint(-4, 4)
            jy1 = random.randint(-4, 4)
            jx2 = random.randint(-4, 4)
            jy2 = random.randint(-4, 4)
            eff_dur = max(0.08, float(duration) + random.uniform(-0.02, 0.03))
            sx_i = max(0, min(int(sx) + jx1, EXPECTED_WIDTH - 1))
            sy_i = max(0, min(int(sy) + jy1, EXPECTED_HEIGHT - 1))
            ex_i = max(0, min(int(ex) + jx2, EXPECTED_WIDTH - 1))
            ey_i = max(0, min(int(ey) + jy2, EXPECTED_HEIGHT - 1))
        else:
            eff_dur = max(0.08, float(duration))
            sx_i = max(0, min(int(sx), EXPECTED_WIDTH - 1))
            sy_i = max(0, min(int(sy), EXPECTED_HEIGHT - 1))
            ex_i = max(0, min(int(ex), EXPECTED_WIDTH - 1))
            ey_i = max(0, min(int(ey), EXPECTED_HEIGHT - 1))

        action_meta = {
            "action": "swipe",
            "sx": int(sx),
            "sy": int(sy),
            "ex": int(ex),
            "ey": int(ey),
            "duration": duration,
            "label": label,
            "screen_before": fp,
        }
        if is_hum and getattr(self, "_hw_touch", None) is not None and self._hw_touch.enabled:
            if self._hw_touch.swipe(self.device, sx_i, sy_i, ex_i, ey_i, eff_dur):
                self.last_action_label = label
                self.last_executable_action = action_meta
                self.log(f"{label} -> ({sx_i}, {sy_i}) to ({ex_i}, {ey_i})")
                return True
        try:
            self.device.swipe(sx_i, sy_i, ex_i, ey_i, duration=eff_dur)
            self.last_action_label = label
            self.last_executable_action = action_meta
            self.log(f"{label} -> ({sx_i}, {sy_i}) to ({ex_i}, {ey_i})")
            return True
        except Exception:
            try:
                ms = int(eff_dur * 1000)
                self.device.shell(f"input swipe {sx_i} {sy_i} {ex_i} {ey_i} {ms}")
                self.last_action_label = label
                self.last_executable_action = action_meta
                self.log(f"{label} (shell) -> ({sx_i}, {sy_i}) to ({ex_i}, {ey_i})")
                return True
            except Exception as e2:
                self.log(f"[ADB] Swipe failed: {e2}")
                return False

    def _detect_current_carousel_card(self, gray):
        if gray is None or getattr(gray, "size", 0) == 0:
            return None
        best_card = None
        best_score = 0.0
        for name, tpl in self.CAROUSEL_CARD_TEMPLATES:
            m = self.match_template(gray, tpl, optional=True)
            if m is not None and m[0] >= 0.74 and m[0] > best_score:
                best_score = float(m[0])
                best_card = name
        return best_card

    def rotate_carousel(self, gray=None, target=None):
        # Rotate event carousel in one locked direction (no overshoot ping-pong) using calibrated 1-card swipes.
        is_hum = self.humanizer.get("preset") != "OFF"
        if self.carousel_rotations == 0 or target != getattr(self, "_carousel_sweep_target", None):
            self._carousel_sweep_dir = None
            self._last_carousel_card = None
            self._last_carousel_strip = None
            self._carousel_sweep_target = target

        cur_strip = None
        if gray is not None and getattr(gray, "ndim", 0) >= 2 and gray.shape[0] >= 1120 and gray.shape[1] >= 600:
            cur_strip = gray[860:1120, 120:600]
        cur_card = self._detect_current_carousel_card(gray) if gray is not None else None

        if getattr(self, "_carousel_sweep_dir", None) is None:
            if target in self.CAROUSEL_RING and cur_card is not None and cur_card != target:
                n = len(self.CAROUSEL_RING)
                i_c = self.CAROUSEL_RING.index(cur_card)
                i_t = self.CAROUSEL_RING.index(target)
                dist_left = (i_t - i_c) % n
                dist_right = (i_c - i_t) % n
                if dist_left < dist_right:
                    self._carousel_sweep_dir = True
                elif dist_right < dist_left:
                    self._carousel_sweep_dir = False
                else:
                    self._carousel_sweep_dir = random.choice((True, False)) if is_hum else True
            else:
                self._carousel_sweep_dir = True
        elif self.carousel_rotations > 0 and (self.carousel_rotations % 8) == 0:
            self._carousel_sweep_dir = not self._carousel_sweep_dir

        direction_left = bool(self._carousel_sweep_dir)

        stuck_boost = False
        if cur_card is not None and cur_card == getattr(self, "_last_carousel_card", None):
            stuck_boost = True
        elif (
            cur_strip is not None
            and getattr(self, "_last_carousel_strip", None) is not None
            and cur_strip.shape == self._last_carousel_strip.shape
        ):
            if float(np.mean(np.abs(cur_strip.astype(np.float32) - self._last_carousel_strip.astype(np.float32)))) < 8.0:
                stuck_boost = True
        self._last_carousel_card = cur_card
        self._last_carousel_strip = cur_strip.copy() if cur_strip is not None else None

        if self.carousel_rotations >= 8 and not stuck_boost:
            base_sx, base_ex = 470, 245
            dur = random.uniform(0.25, 0.31) if is_hum else 0.28
        else:
            base_sx, base_ex = 490, 225
            dur = random.uniform(0.21, 0.27) if is_hum else 0.24

        if stuck_boost:
            base_sx += 55
            base_ex -= 55
            dur += 0.04

        self.carousel_rotations += 1
        sx = max(90, min(630, base_sx + (random.randint(-24, 24) if is_hum else 0)))
        ex = max(90, min(630, base_ex + (random.randint(-24, 24) if is_hum else 0)))
        sy = CAROUSEL_SWIPE_START_Y + (random.randint(-24, 24) if is_hum else 0)
        ey = sy + (random.randint(-16, 16) if is_hum else 0)
        if direction_left:
            self.safe_swipe(sx, sy, ex, ey, duration=dur, label="Rotate menu carousel (Swipe Left)", human_scroll=False)
        else:
            self.safe_swipe(ex, sy, sx, ey, duration=dur, label="Rotate menu carousel (Swipe Right)", human_scroll=False)
        self._human_sleep(0.68, spread=0.20)

    def is_helper_select_screen(self, gray):
        # Explicit rejection guards: never detect helper list on Home, Trial, Emergency, Play Style, Select Team, modals, or Story menus
        if (
            self.is_on_main_menu(gray)
            or self.is_visible(gray, "templates/select_team_header.png", 0.78, optional=True)
            or self.is_visible(gray, "templates/modal_close_btn.png", 0.80, optional=True)
            or self.is_visible(gray, "templates/trial_header.png", 0.76, optional=True)
            or self.is_visible(gray, "templates/em_header.png", 0.76, optional=True)
            or self.is_visible(gray, "templates/story_select_mode_header.png", 0.76, optional=True)
            or self.is_visible(gray, "templates/story_menu_header.png", 0.78, optional=True)
            or self.is_visible(gray, "templates/story_sub_banner.png", 0.78, optional=True)
            or self.is_visible(gray, "templates/story_play_style_header.png", 0.75, optional=True)
            or self.is_visible(gray, "templates/ramen_solo_mission.png", 0.72, optional=True)
            or self.is_visible(gray, "templates/story_solo_mission_btn.png", 0.72, optional=True)
        ):
            return False, 0.0

        res = self.match_template(gray, "templates/select_helper.png", optional=True)
        if res is not None and res[0] >= 0.75:
            return True, res[0]
        # If select_helper.png loaded cleanly and clearly rejected this screen (<0.55), never fall through to variance heuristic
        if res is not None and res[0] < 0.55:
            return False, 0.0
        # Fallback check only when select_helper template is absent or borderline (0.55..0.75)
        sh, sw = gray.shape
        if (
            sh >= 1270
            and sw >= 700
            and self.is_visible(gray, "templates/nav_back_btn.png", 0.90)
            and not self.is_visible(gray, "templates/ramen_start_mission.png", 0.72, optional=True)
            and not self.is_visible(gray, "templates/ramen_retry.png", 0.72, optional=True)
            and not self.is_stamina_popup_visible(gray)
        ):
            list_strip = gray[360:950, 140:640]
            if list_strip.size > 0 and float(np.std(list_strip)) > 35.0 and float(np.mean(list_strip)) > 55.0:
                return True, 0.0
        return False, 0.0

    def try_select_helper(self, gray, mission_label):
        now = time.monotonic()
        if now - self.last_action_at["templates/select_helper.png"] < ACTION_COOLDOWN:
            return False
        matched, sc = self.is_helper_select_screen(gray)
        if matched:
            self.helper_tap_attempts += 1
            is_hum = self.humanizer.get("preset") != "OFF"
            if is_hum:
                cands = [(0, HELPER_CARD_YS[0], 0.74)]
                if self.helper_tap_attempts == 1 and gray is not None and getattr(gray, "ndim", 0) >= 2:
                    sh, sw = gray.shape[:2]
                    if sw >= 580:
                        for idx, weight in ((1, 0.19), (2, 0.07)):
                            cy = HELPER_CARD_YS[idx]
                            if sh >= cy + 50:
                                strip = gray[cy - 45:cy + 45, 195:575]
                                if strip.size > 0 and float(np.std(strip)) > 28.0 and float(np.mean(strip)) > 55.0:
                                    cands.append((idx, cy, weight))
                card_idx, base_y, _ = random.choices(cands, weights=[w for _, _, w in cands], k=1)[0]
                tap_x = max(200, min(560, int(round(random.gauss(375.0, 75.0)))))
                tap_y = max(base_y - 26, min(base_y + 26, int(round(random.gauss(float(base_y), 13.0)))))
                which_card = "Top Helper" if card_idx == 0 else f"Helper #{card_idx + 1}"
            else:
                tap_x = HELPER_TAP_X
                tap_y = HELPER_TAP_Y
                which_card = "Top Helper"
            sc_txt = f" (Match: {sc:.2f})" if sc > 0.0 else " (Helper List Detected)"

            if self.safe_deep_tap(
                tap_x, tap_y,
                f"{mission_label} - Select {which_card}{sc_txt}",
                duration=0.12,
                double=True,
                jitter_x=6,
                jitter_y=5,
            ):
                self.note_transition(f"{mission_label} - Select {which_card}", gray)
                self.last_action_at["templates/select_helper.png"] = now
                self._human_sleep(1.5)
                return True
        else:
            self.helper_tap_attempts = 0
        return False

    # ---------------- STORY GRINDER DETECTOR ------------------
    def _is_story_5pearls_modal(self, gray) -> bool:
        """Returns True only for First Time Completion Reward (5 Ninja Pearls), disambiguated from Special Reward."""
        if gray is None or gray.size == 0:
            return False
        if self.is_visible(gray, "templates/story_special_reward_title.png", 0.58, optional=True):
            return False
        return bool(self.is_visible(gray, "templates/story_5pearls_title.png", 0.80, optional=True))

    def _find_story_modal_ok_pos(self, gray):
        """Finds the centered OK button inside any Story reward modal across modal heights and resolutions."""
        if gray is None or gray.size == 0:
            return None
        sh, sw = gray.shape[:2]
        sx, sy = sw / 720.0, sh / 1280.0

        def _rx(x):
            return max(0, min(sw, int(round(x * sx))))

        def _ry(y):
            return max(0, min(sh, int(round(y * sy))))

        for tpl_path, min_sc in (
            ("templates/story_special_reward_ok.png", 0.74),
            ("templates/story_5pearls_ok.png", 0.68),
        ):
            m_ok = self.match_template(gray, tpl_path, optional=True)
            if m_ok is not None and m_ok[0] >= min_sc:
                return (int(m_ok[1][0] + m_ok[2] // 2), int(m_ok[1][1] + m_ok[3] // 2))

        rx1, ry1, rx2, ry2 = _rx(140), _ry(480), _rx(580), _ry(1200)
        roi_g = gray[ry1:ry2, rx1:rx2]
        for fb_path, fb_sc in (
            ("templates/pc_reward_ok.png", 0.70),
            ("templates/stamina_restored_ok.png", 0.72),
        ):
            fb_tpl = self.get_template(fb_path, optional=True)
            if fb_tpl is not None and roi_g.shape[0] >= fb_tpl["height"] and roi_g.shape[1] >= fb_tpl["width"]:
                res = cv2.matchTemplate(roi_g, fb_tpl["image"], cv2.TM_CCOEFF_NORMED)
                _, sc, _, loc = cv2.minMaxLoc(res)
                if np.isfinite(sc) and float(sc) >= fb_sc:
                    return (rx1 + int(loc[0] + fb_tpl["width"] // 2), ry1 + int(loc[1] + fb_tpl["height"] // 2))

        bgr = getattr(self, "last_color_frame", None)
        if bgr is not None and len(bgr.shape) >= 3 and bgr.shape[:2] == gray.shape[:2]:
            x1, y1, x2, y2 = _rx(180), _ry(480), _rx(540), _ry(1200)
            if y2 > y1 and x2 > x1:
                low = bgr[y1:y2, x1:x2]
                lb, lr = low[:, :, 0].astype(np.int16), low[:, :, 2].astype(np.int16)
                lgray = gray[y1:y2, x1:x2]
                btn_mask = (lgray < 165) & ((lr - lb) > 12)
                k = cv2.getStructuringElement(cv2.MORPH_RECT, (11, 7))
                closed = cv2.morphologyEx(btn_mask.astype(np.uint8) * 255, cv2.MORPH_CLOSE, k)
                num_lbl, _labels, stats, centroids = cv2.connectedComponentsWithStats(closed, connectivity=8)
                best = None
                for i in range(1, num_lbl):
                    bx, by, bw, bh, area = stats[i]
                    cx_full = x1 + centroids[i][0]
                    cy_full = y1 + centroids[i][1]
                    if _rx(105) <= bw <= _rx(240) and _ry(36) <= bh <= _ry(100) and _rx(270) <= cx_full <= _rx(450):
                        ab_y1 = max(0, y1 + by - _ry(30))
                        ab_y2 = max(ab_y1 + 1, y1 + by - _ry(5))
                        ab_x1, ab_x2 = _rx(270), _rx(450)
                        if ab_y2 <= bgr.shape[0] and ab_x2 > ab_x1:
                            ab = bgr[ab_y1:ab_y2, ab_x1:ab_x2]
                            if ab.size > 0:
                                ab_cream = float(
                                    (
                                        (ab[:, :, 2].astype(np.int16) > 170)
                                        & (ab[:, :, 1].astype(np.int16) > 165)
                                        & (ab[:, :, 0].astype(np.int16) > 115)
                                    ).mean()
                                )
                                if ab_cream > 0.50 and (best is None or area > best[0]):
                                    best = (int(area), int(round(cx_full)), int(round(cy_full)))
                if best is not None:
                    return (best[1], best[2])
        return None

    def _detect_special_reward_modal(self, gray, strict_title: bool = True):
        """Detects the variable-height Special Reward modal across modes and returns its OK button center."""
        if gray is None or gray.size == 0:
            return None
        if (
            self._is_story_5pearls_modal(gray)
            or self.is_visible(gray, "templates/stamina_restored_popup_text.png", 0.78, optional=True)
            or self.is_stamina_popup_visible(gray)
        ):
            return None

        sh, sw = gray.shape[:2]
        sx, sy = sw / 720.0, sh / 1280.0

        def _rx(x):
            return max(0, min(sw, int(round(x * sx))))

        def _ry(y):
            return max(0, min(sh, int(round(y * sy))))

        title_match = self.is_visible(gray, "templates/story_special_reward_title.png", 0.65, optional=True)
        if strict_title:
            if not title_match:
                return None
            ok_pos = self._find_story_modal_ok_pos(gray)
            if ok_pos is not None:
                return ok_pos
            if self.is_visible(gray, "templates/story_special_reward_title.png", 0.72, optional=True):
                return (_rx(360), _ry(980))
            return None

        ok_match = self.is_visible(gray, "templates/story_special_reward_ok.png", 0.72, optional=True)
        if title_match or ok_match:
            ok_pos = self._find_story_modal_ok_pos(gray)
            if ok_pos is not None:
                return ok_pos
            if title_match:
                return (_rx(360), _ry(900))

        bgr = getattr(self, "last_color_frame", None)
        if bgr is not None and len(bgr.shape) >= 3 and bgr.shape[:2] == gray.shape[:2]:
            mid = bgr[_ry(220):_ry(920), _rx(100):_rx(620)]
            if mid.size > 0:
                mb, mg, mr = mid[:, :, 0].astype(np.int16), mid[:, :, 1].astype(np.int16), mid[:, :, 2].astype(np.int16)
                cream = (mr > 175) & (mg > 170) & (mb > 120) & ((mr - mb) > 12) & ((mg - mb) > 10) & ((mr - mg) < 40)
                if float(cream.mean()) >= 0.36:
                    top = bgr[_ry(115):_ry(560), _rx(120):_rx(600)]
                    if top.size > 0:
                        tb, tg, tr = top[:, :, 0].astype(np.int16), top[:, :, 1].astype(np.int16), top[:, :, 2].astype(np.int16)
                        banner_px = (tr > 150) & ((tr - tb) > 65) & (tg < 195)
                        row_counts = banner_px.sum(axis=1)
                        max_row_w = int(row_counts.max()) if row_counts.size else 0
                        banner_rows = int((row_counts >= max(1, _rx(120))).sum())
                        if banner_rows >= max(1, _ry(12)) and max_row_w >= max(1, _rx(180)):
                            ok_pos = self._find_story_modal_ok_pos(gray)
                            if ok_pos is not None:
                                return ok_pos
        return None

    def _detect_story_special_reward_modal(self, gray):
        """Detects the Special Reward modal across heights/emulators and returns its OK button center."""
        return self._detect_special_reward_modal(gray, strict_title=False)

    def dismiss_special_reward_popup(self, gray, mission_label="Mission", strict_title: bool = True) -> bool:
        """Detects a Special Reward popup anywhere across modes and dynamically taps its OK button."""
        if self.paused or self.stop_now:
            return False
        sr_ok_pos = self._detect_special_reward_modal(gray, strict_title=strict_title)
        if sr_ok_pos is None:
            return False
        self.safe_click(sr_ok_pos[0], sr_ok_pos[1], f"{mission_label} - Dismiss Special Reward (OK)", jitter_x=40, jitter_y=12)
        self.note_transition("Dismiss Special Reward", gray)
        self.log(f"🎁 [{mission_label}] Dismissed Special Reward popup.")
        return True

    def _detect_story_state(self, gray):
        """Identifies any current screen in the Story Grinder pipeline."""
        if (
            self.is_on_main_menu(gray)
            or self.is_visible(gray, "templates/story_select_mode_header.png", 0.78, optional=True)
        ):
            return "STORY_NAVIGATE_HOME"
        # 1. Post-results modal popups and buttons
        if self._is_story_5pearls_modal(gray):
            return "STORY_POST_RESULTS"
        if self._detect_story_special_reward_modal(gray) is not None:
            return "STORY_POST_RESULTS"
        if self.is_level_up_popup_visible(gray):
            return "STORY_POST_RESULTS"
        if self.is_stamina_popup_visible(gray):
            return "STORY_REFILL_FLOW"
        if self.is_visible(gray, "templates/story_mission_complete_btn.png", 0.75, optional=True):
            return "STORY_POST_RESULTS"
        if self.is_visible(gray, "templates/next_btn.png", 0.75):
            return "STORY_POST_RESULTS"
        if self.is_visible(gray, "templates/story_results_header.png", 0.72, optional=True):
            return "STORY_POST_RESULTS"

        # 2. In-battle defeat prompts or victory banners
        if self.is_visible(gray, "templates/defeat_continue_title.png", 0.80, optional=True):
            return "STORY_IN_BATTLE"
        if self.is_visible(gray, "templates/defeat_giveup_title.png", 0.80, optional=True):
            return "STORY_IN_BATTLE"
        if self.is_visible(gray, "templates/mission_complete.png", 0.85):
            return "STORY_IN_BATTLE"

        # 3. Pre-battle menus
        if (
            self.is_visible(gray, "templates/story_play_style_header.png", 0.75, optional=True)
            or self.is_visible(gray, "templates/story_solo_mission_btn.png", 0.72, optional=True)
        ):
            return "STORY_PLAY_STYLE"
        if (
            self.is_visible(gray, "templates/select_team_header.png", 0.72, optional=True)
            or self.is_visible(gray, "templates/ramen_start_mission.png", 0.70)
        ):
            return "STORY_SELECT_TEAM"

        helper_here, _ = self.is_helper_select_screen(gray)
        if (
            (helper_here or self.is_visible(gray, "templates/select_helper.png", 0.75, optional=True))
            and not self.is_visible(gray, "templates/story_menu_header.png", 0.75, optional=True)
        ):
            return "STORY_SELECT_HELPER"

        # 4. Story navigation
        if (
            self.is_visible(gray, "templates/story_sub_banner.png", 0.72, optional=True)
            or self.is_visible(gray, "templates/story_stamina_required.png", 0.68, optional=True)
        ):
            return "STORY_STAGE_MISSION_LIST"
        if self.is_visible(gray, "templates/story_menu_header.png", 0.75, optional=True):
            return "STORY_STAGE_SELECT"

        return "STORY_IN_BATTLE"

    # ---------------- STAMINA REFILL POPUP HANDLER ------------------
    def _reset_refill_flow(self):
        self.refill_stage = "IDLE"
        self.refill_target_type = None
        self.refill_pill_clicks = 0
        self.refill_pearl_clicks = 0
        self.refill_last_step_at = 0.0

    def _total_refills_used(self):
        return int(self.stats["pills_spent"]) + int(self.stats["pearls_spent"])

    def _choose_active_refill_type(self):
        """Returns 'PILLS_2', 'PILLS_3', 'PEARLS', or None based on REFILL setting, MAX cap, unlimited mode, and depletion."""
        if self.refill_mode == "NONE":
            return None
        per_cap = int(self.humanizer.get("per_cycle_refill_cap", 0) or 0)
        if self.refill_stage == "IDLE" and per_cap > 0 and self._cycle_refills_used >= per_cap:
            return None
        if not self.unlimited_refills and self._total_refills_used() >= self.max_refills:
            return None

        # Check if dynamic target is already locked
        target = self.refill_target_type
        if target:
            if target == "PILLS_3" and (self.pills_3_depleted or self.pills_depleted):
                target = None
            elif target == "PILLS_2" and (self.pills_2_depleted or self.pills_depleted):
                target = None
            elif target == "PEARLS" and self.pearls_depleted:
                target = None
            if target:
                return target

        if self.refill_mode == "PILLS_3":
            if not (self.pills_3_depleted or self.pills_depleted):
                return "PILLS_3"
            if self.unlimited_refills:
                if self.depletion_fallback == "SWITCH_PILL" and not (self.pills_2_depleted or self.pills_depleted):
                    return "PILLS_2"
                if self.depletion_fallback == "PEARLS" and not self.pearls_depleted:
                    return "PEARLS"
            return None

        if self.refill_mode == "PILLS_2":
            if not (self.pills_2_depleted or self.pills_depleted):
                return "PILLS_2"
            if self.unlimited_refills:
                if self.depletion_fallback == "SWITCH_PILL" and not (self.pills_3_depleted or self.pills_depleted):
                    return "PILLS_3"
                if self.depletion_fallback == "PEARLS" and not self.pearls_depleted:
                    return "PEARLS"
            return None

        if self.refill_mode == "PEARLS":
            return None if self.pearls_depleted else "PEARLS"

        if self.refill_mode == "PILLS_2_FALLBACK":
            if not (self.pills_2_depleted or self.pills_depleted):
                return "PILLS_2"
            return None if self.pearls_depleted else "PEARLS"

        if self.refill_mode == "PILLS_3_FALLBACK":
            if not (self.pills_3_depleted or self.pills_depleted):
                return "PILLS_3"
            return None if self.pearls_depleted else "PEARLS"

        return None

    def _tap_refill_close_or_fallback(self, gray, label):
        if self.find_and_tap(gray, "templates/restore_stamina_close.png", 0.58, label, optional=True):
            return True
        now = time.monotonic()
        if now - self.last_action_at["refill_close_fallback"] >= ACTION_COOLDOWN:
            self.last_action_at["refill_close_fallback"] = now
            return self.safe_click(REFILL_CLOSE_FALLBACK_X, REFILL_CLOSE_FALLBACK_Y, f"{label} (Fallback)")
        return False

    def _find_modal_ok_button(self, gray, threshold=0.76):
        """Finds the centered dialog OK button (e.g. Stamina Pills Used / Stamina Restored) inside the modal box."""
        for tpl_path, min_thr in (
            ("templates/large_sphere_ok.png", threshold),
            ("templates/stamina_restored_ok.png", threshold),
            ("templates/story_5pearls_ok.png", max(0.82, threshold)),
        ):
            m = self.match_template(gray, tpl_path, optional=True)
            if m is not None and m[0] >= min_thr:
                _sc, (lx, ly), tw, th = m
                cx = lx + tw // 2
                cy = ly + th // 2
                if 305 <= cx <= 415 and 520 <= cy <= 880:
                    return tpl_path, m
        return None, None

    def _find_pill_use_button(self, gray, threshold=0.72):
        """Finds the orange 'Use' button on the right half of the Large/Vigor Sphere confirmation modal."""
        m = self.match_template(gray, "templates/pill_use_btn.png", optional=True)
        if m is not None and m[0] >= threshold:
            _sc, (lx, ly), tw, th = m
            cx = lx + tw // 2
            cy = ly + th // 2
            if 415 <= cx <= 560 and 580 <= cy <= 920:
                return m
        return None

    @staticmethod
    def _is_patch_undimmed(gray, match_res, min_mean=62.0):
        """Returns False when a bottom button (like Retry) is darkened behind an active center modal popup."""
        if match_res is None:
            return False
        _sc, (lx, ly), tw, th = match_res
        sh, sw = gray.shape[:2]
        x1, y1 = max(0, int(lx)), max(0, int(ly))
        x2, y2 = min(sw, int(lx + tw)), min(sh, int(ly + th))
        if x2 <= x1 or y2 <= y1:
            return True
        return float(gray[y1:y2, x1:x2].mean()) >= float(min_mean)

    def is_stamina_popup_visible(self, gray):
        """Detects any step of the Restore Stamina / Stamina Pills / Refill / OK confirmation chain."""
        if self.refill_stage != "IDLE" and self._find_modal_ok_button(gray, 0.76)[0] is not None:
            return True
        if self._find_pill_use_button(gray, 0.74) is not None:
            return True
        return (
            self.is_visible(gray, "templates/restore_stamina_close.png", 0.76, optional=True)
            or self.is_visible(gray, "templates/restore_stamina_header.png", 0.72, optional=True)
            or self.is_visible(gray, "templates/refill_pills_btn.png", 0.72, optional=True)
            or self.is_visible(gray, "templates/refill_pearls_btn.png", 0.72, optional=True)
            or self.is_visible(gray, "templates/pill_3star_btn.png", 0.72, optional=True)
            or self.is_visible(gray, "templates/pill_2star_btn.png", 0.70, optional=True)
            or (self.refill_stage in ("OPENED_PEARLS", "PEARL_CHOSEN") and self.is_visible(gray, "templates/refill_confirm_btn.png", 0.70, optional=True))
            or self.is_visible(gray, "templates/no_stamina_pills_title.png", 0.80, optional=True)
            or self.is_visible(gray, "templates/no_stamina_pills_text.png", 0.75, optional=True)
        )

    def handle_stamina_popup(self, gray, context_label):
        """
        Handles the Restore Stamina popup flow for Ninja Road, Standard Missions, and Trial Missions.
        Screen-driven across all states (including IDLE and CONFIRMED_WAIT_OK retries) so animations
        or re-entries never misclick or fall through to darkened buttons behind an active modal.
        Returns:
          - "ACTIVE"    : Still inside the refill popup chain (keep polling).
          - "REFILLED"  : Final 'OK' dismissed after refilling.
          - "DECLINED"  : Closed via 'X' (start normal stamina cooldown wait).
          - None        : No stamina popup visible.
        """
        if self.paused or self.stop_now:
            return None

        now = time.monotonic()
        hdr_res = self.match_template(gray, "templates/restore_stamina_header.png", optional=True)
        pills_res = self.match_template(gray, "templates/refill_pills_btn.png", optional=True)
        pearls_res = self.match_template(gray, "templates/refill_pearls_btn.png", optional=True)
        close_res = self.match_template(gray, "templates/restore_stamina_close.png", optional=True)
        p2_res = self.match_template(gray, "templates/pill_2star_btn.png", optional=True)
        p3_res = self.match_template(gray, "templates/pill_3star_btn.png", optional=True)
        refill_confirm_res = self.match_template(gray, "templates/refill_confirm_btn.png", optional=True)

        ok_thresh = 0.74 if self.refill_stage == "CONFIRMED_WAIT_OK" else 0.78
        ok_tpl_found, ok_match = self._find_modal_ok_button(gray, ok_thresh)
        use_match = self._find_pill_use_button(gray, 0.72)

        p3_valid = (
            p3_res is not None
            and p3_res[0] >= 0.70
            and (p3_res[1][0] + p3_res[2] // 2) >= 390
        )
        p2_valid = (
            p2_res is not None
            and p2_res[0] >= 0.68
            and (p2_res[1][0] + p2_res[2] // 2) <= 350
        )
        pills_valid = pills_res is not None and pills_res[0] >= 0.72
        pearls_valid = pearls_res is not None and pearls_res[0] >= 0.72
        has_close_x = close_res is not None and close_res[0] >= 0.76
        has_refill_btn = (
            refill_confirm_res is not None
            and refill_confirm_res[0] >= 0.70
            and self.refill_stage in ("OPENED_PEARLS", "PEARL_CHOSEN")
        )
        has_restored_ok = ok_tpl_found is not None
        has_generic_ok = (
            self.refill_stage == "CONFIRMED_WAIT_OK"
            and not use_match
            and self.is_visible(gray, "templates/no_teams_ok.png", 0.75, optional=True)
        )
        in_pill_select = p3_valid or p2_valid
        in_popup1 = (
            not (has_restored_ok or has_generic_ok or use_match or has_refill_btn or in_pill_select)
            and (
                pills_valid
                or pearls_valid
                or (hdr_res is not None and hdr_res[0] >= 0.74)
            )
        )

        # Step 0: Check for 'You have no Stamina Pills' Alert Dialog
        has_no_pills = (
            self.is_visible(gray, "templates/no_stamina_pills_text.png", 0.75, optional=True)
            or self.is_visible(gray, "templates/no_stamina_pills_title.png", 0.80, optional=True)
        )
        if has_no_pills:
            self.log("[Stamina Refill] Game reported: 'You have no Stamina Pills.'")
            self.pills_depleted = True
            self.pills_2_depleted = True
            self.pills_3_depleted = True
            self.safe_click(360, 600, f"{context_label} - Dismiss No Stamina Pills (OK)", jitter_x=40, jitter_y=12)
            self.note_transition("Dismiss No Stamina Pills (OK)", gray)
            self._human_sleep(0.8)

            if (
                self.refill_mode in ("PILLS_2_FALLBACK", "PILLS_3_FALLBACK")
                or (self.unlimited_refills and self.depletion_fallback == "PEARLS")
                or (not self.unlimited_refills and self.refill_mode == "PEARLS")
            ):
                if not self.pearls_depleted:
                    self.log("[Stamina Refill] Stamina pills depleted; falling back to Ninja Pearls immediately.")
                    self.refill_target_type = "PEARLS"
                    self.refill_stage = "IDLE"
                    return "ACTIVE"

            self.log("[Stamina Refill] Stamina pills depleted; switching to stamina wait.")
            self._reset_refill_flow()
            return "DECLINED"

        # Step 4: Final 'OK' Confirmation Popup ("Used 1 x Large Sphere of Vitality" / "Refilled stamina")
        if has_restored_ok or has_generic_ok:
            ok_tpl = ok_tpl_found if has_restored_ok else "templates/no_teams_ok.png"
            pre_m = ok_match if has_restored_ok else None
            if self.find_and_tap(
                gray, ok_tpl, ok_thresh,
                f"{context_label} - Dismiss Stamina Restored (OK)", optional=True,
                precomputed_match=pre_m,
            ):
                self.note_transition("Dismiss Stamina Restored (OK)", gray)
                self._cycle_refills_used += 1
                self._reset_refill_flow()
                self._human_sleep(0.45)
                return "REFILLED"
            return "ACTIVE"

        # Step 3A: Pill 'Use' Confirmation Popup (works in IDLE, OPENED_PILLS, PILL_CHOSEN, and CONFIRMED_WAIT_OK retry)
        if use_match is not None:
            if self.refill_stage == "IDLE":
                target = self._choose_active_refill_type()
                if target not in ("PILLS_2", "PILLS_3"):
                    if self._tap_refill_close_or_fallback(gray, f"{context_label} - Close Stamina Pill (X)"):
                        self.note_transition("Close Stamina Pill (X)", gray)
                        self._reset_refill_flow()
                        self._human_sleep(0.40)
                        return "DECLINED"
                    return "ACTIVE"
                self.refill_target_type = target
            if self.refill_stage == "PILL_CHOSEN" and (now - self.refill_last_step_at) < 0.42:
                self._human_sleep(0.15)
                return "ACTIVE"
            if self.refill_stage == "CONFIRMED_WAIT_OK" and (now - self.refill_last_step_at) < 0.65:
                self._human_sleep(0.15)
                return "ACTIVE"

            was_confirmed = (self.refill_stage == "CONFIRMED_WAIT_OK")
            if self.find_and_tap(
                gray, "templates/pill_use_btn.png", 0.72,
                f"{context_label} - Confirm Stamina Pill (Use)", optional=True,
                precomputed_match=use_match,
            ):
                self.note_transition("Confirm Stamina Pill (Use)", gray)
                if not was_confirmed:
                    self.stats["pills_spent"] += 1
                    self.update_ui()
                    used = self._total_refills_used()
                    cap_str = "∞" if self.unlimited_refills else str(self.max_refills)
                    self.log(
                        f"[Stamina Refill] Used Stamina Pill ({used}/{cap_str} total refills; "
                        f"{self.stats['pills_spent']} Pill(s), {self.stats['pearls_spent']} Pearl(s))."
                    )
                self.refill_stage = "CONFIRMED_WAIT_OK"
                self.refill_last_step_at = time.monotonic()
                self._human_sleep(0.45)
            return "ACTIVE"

        # Step 3B: Ninja Pearl 'Refill' Confirmation Popup
        if has_refill_btn:
            if self.find_and_tap(
                gray, "templates/refill_confirm_btn.png", 0.70,
                f"{context_label} - Confirm Ninja Pearl (Refill)", optional=True,
                precomputed_match=refill_confirm_res,
            ):
                self.note_transition("Confirm Ninja Pearl (Refill)", gray)
                self.stats["pearls_spent"] += 1
                self.update_ui()
                used = self._total_refills_used()
                cap_str = "∞" if self.unlimited_refills else str(self.max_refills)
                self.log(
                    f"[Stamina Refill] Spent 1 Ninja Pearl ({used}/{cap_str} total refills; "
                    f"{self.stats['pills_spent']} Pill(s), {self.stats['pearls_spent']} Pearl(s))."
                )
                self.refill_stage = "CONFIRMED_WAIT_OK"
                self.refill_last_step_at = time.monotonic()
                self._human_sleep(0.45)
            return "ACTIVE"

        # Step 2: Which Stamina Pill? (2★ Vigor Sphere vs 3★ Large Sphere of Vitality)
        if in_pill_select:
            target = self.refill_target_type or self._choose_active_refill_type()
            if target not in ("PILLS_2", "PILLS_3"):
                if self._tap_refill_close_or_fallback(gray, f"{context_label} - Close Stamina Pills (X)"):
                    self.note_transition("Close Stamina Pills (X)", gray)
                    self._reset_refill_flow()
                    self._human_sleep(0.40)
                    return "DECLINED"
                return "ACTIVE"

            if self.refill_stage == "OPENED_PILLS" and (now - self.refill_last_step_at) < 0.38:
                self._human_sleep(0.15)
                return "ACTIVE"

            if self.refill_pill_clicks >= 4:
                star_txt = "2★ Vigor Sphere" if target == "PILLS_2" else "3★ Large Sphere"
                if target == "PILLS_2":
                    self.pills_2_depleted = True
                else:
                    self.pills_3_depleted = True
                self.refill_pill_clicks = 0

                if self.refill_mode in ("PILLS_2_FALLBACK", "PILLS_3_FALLBACK"):
                    self.pills_depleted = True
                    self.log(f"[Stamina Refill] No {star_txt} remaining; falling back to Ninja Pearls.")
                    self.refill_target_type = "PEARLS"
                    if self._tap_refill_close_or_fallback(gray, f"{context_label} - Back to Restore Stamina (X)"):
                        self.note_transition("Back to Restore Stamina (X)", gray)
                        self.refill_stage = "IDLE"
                        self._human_sleep(0.40)
                    return "ACTIVE"

                if self.unlimited_refills:
                    if self.depletion_fallback == "SWITCH_PILL":
                        other_target = "PILLS_2" if target == "PILLS_3" else "PILLS_3"
                        other_depleted = self.pills_2_depleted if other_target == "PILLS_2" else self.pills_3_depleted
                        other_txt = "2★ Vigor Spheres" if other_target == "PILLS_2" else "3★ Large Spheres"
                        if not other_depleted:
                            self.log(f"[Stamina Refill] No {star_txt} remaining; switching to {other_txt}.")
                            self.refill_target_type = other_target
                            return "ACTIVE"
                        self.pills_depleted = True
                        self.log("[Stamina Refill] Both 2★ and 3★ Stamina Pills depleted; switching to stamina wait.")
                        if self._tap_refill_close_or_fallback(gray, f"{context_label} - Close Restore Stamina (X)"):
                            self.note_transition("Close Restore Stamina (X)", gray)
                            self._reset_refill_flow()
                            self._human_sleep(0.40)
                            return "DECLINED"
                    elif self.depletion_fallback == "PEARLS":
                        self.log(f"[Stamina Refill] No {star_txt} remaining; falling back to Ninja Pearls.")
                        self.refill_target_type = "PEARLS"
                        if self._tap_refill_close_or_fallback(gray, f"{context_label} - Back to Restore Stamina (X)"):
                            self.note_transition("Back to Restore Stamina (X)", gray)
                            self.refill_stage = "IDLE"
                            self._human_sleep(0.40)
                    elif self.depletion_fallback == "STOP":
                        self.log(f"[Stamina Refill] No {star_txt} remaining; stopping bot as requested.")
                        self.stop_now = True
                        if self._tap_refill_close_or_fallback(gray, f"{context_label} - Close Restore Stamina (X)"):
                            self.note_transition("Close Restore Stamina (X)", gray)
                            self._reset_refill_flow()
                            self._human_sleep(0.40)
                            return "DECLINED"
                    else:  # "WAIT"
                        self.pills_depleted = True
                        self.log(f"[Stamina Refill] No {star_txt} remaining; switching to stamina wait.")
                        if self._tap_refill_close_or_fallback(gray, f"{context_label} - Close Restore Stamina (X)"):
                            self.note_transition("Close Restore Stamina (X)", gray)
                            self._reset_refill_flow()
                            self._human_sleep(0.40)
                            return "DECLINED"
                else:
                    self.pills_depleted = True
                    self.log(f"[Stamina Refill] No {star_txt} remaining; switching to stamina wait.")
                    if self._tap_refill_close_or_fallback(gray, f"{context_label} - Close Restore Stamina (X)"):
                        self.note_transition("Close Restore Stamina (X)", gray)
                        self._reset_refill_flow()
                        self._human_sleep(0.40)
                        return "DECLINED"
                return "ACTIVE"

            pill_tpl = "templates/pill_2star_btn.png" if target == "PILLS_2" else "templates/pill_3star_btn.png"
            pill_lbl = "Select 2★ Vigor Sphere" if target == "PILLS_2" else "Select 3★ Large Sphere of Vitality"
            pre_pill = p2_res if (target == "PILLS_2" and p2_valid) else (p3_res if (target == "PILLS_3" and p3_valid) else None)
            tapped_pill = self.find_and_tap(
                gray, pill_tpl, 0.68, f"{context_label} - {pill_lbl}",
                optional=True, precomputed_match=pre_pill,
            )
            if not tapped_pill and target == "PILLS_3":
                if now - self.last_action_at["pill_3star_fallback"] >= ACTION_COOLDOWN:
                    self.last_action_at["pill_3star_fallback"] = now
                    if p2_res is not None and p2_res[0] >= 0.65:
                        _, (p2_x, p2_y), p2_w, p2_h = p2_res
                        fb_x = max(60, min(gray.shape[1] - 60, gray.shape[1] - (p2_x + p2_w // 2)))
                        fb_y = max(100, min(gray.shape[0] - 100, p2_y + p2_h // 2))
                    else:
                        fb_x, fb_y = PILL_3STAR_FALLBACK_X, PILL_3STAR_FALLBACK_Y
                    tapped_pill = self.safe_click(
                        fb_x, fb_y,
                        f"{context_label} - {pill_lbl} (Fallback)",
                    )
            if tapped_pill:
                self.note_transition(pill_lbl, gray)
                self.refill_stage = "PILL_CHOSEN"
                self.refill_pill_clicks += 1
                self.refill_last_step_at = time.monotonic()
                self._human_sleep(0.45)
            return "ACTIVE"

        # Step 1: Main Restore Stamina Popup
        if in_popup1:
            target = self._choose_active_refill_type()
            if target is None:
                per_cap = int(self.humanizer.get("per_cycle_refill_cap", 0) or 0)
                if per_cap > 0 and self._cycle_refills_used >= per_cap:
                    self.log(
                        f"[Stamina Refill] Active-window refill cap reached ({self._cycle_refills_used}/{per_cap}); "
                        "switching to stamina wait."
                    )
                elif self.refill_mode != "NONE" and not self.unlimited_refills and self._total_refills_used() >= self.max_refills:
                    self.log(
                        f"[Stamina Refill] Max refill cap reached ({self._total_refills_used()}/{self.max_refills}). "
                        "Switching to stamina wait."
                    )
                if self._tap_refill_close_or_fallback(gray, f"{context_label} - Close Restore Stamina (X)"):
                    self.note_transition("Close Restore Stamina (X)", gray)
                    self._reset_refill_flow()
                    self._human_sleep(0.40)
                    return "DECLINED"
                return "ACTIVE"

            self.refill_target_type = target
            self.refill_pill_clicks = 0
            self.refill_last_step_at = time.monotonic()

            if target in ("PILLS_2", "PILLS_3"):
                tapped_open = self.find_and_tap(
                    gray, "templates/refill_pills_btn.png", 0.72,
                    f"{context_label} - Choose Stamina Pills", optional=True,
                    precomputed_match=(pills_res if pills_valid else None),
                )
                if not tapped_open:
                    if now - self.last_action_at["templates/refill_pills_btn.png"] >= ACTION_COOLDOWN:
                        self.last_action_at["templates/refill_pills_btn.png"] = now
                        tapped_open = self.safe_click(
                            REFILL_PILLS_FALLBACK_X, REFILL_PILLS_FALLBACK_Y,
                            f"{context_label} - Choose Stamina Pills (Fallback)",
                        )
                if tapped_open:
                    self.note_transition("Choose Stamina Pills", gray)
                    self.refill_stage = "OPENED_PILLS"
                    self._human_sleep(0.42)
                    return "ACTIVE"
            elif target == "PEARLS":
                tapped_open = self.find_and_tap(
                    gray, "templates/refill_pearls_btn.png", 0.72,
                    f"{context_label} - Choose Ninja Pearls", optional=True,
                    precomputed_match=(pearls_res if pearls_valid else None),
                )
                if not tapped_open:
                    if now - self.last_action_at["templates/refill_pearls_btn.png"] >= ACTION_COOLDOWN:
                        self.last_action_at["templates/refill_pearls_btn.png"] = now
                        tapped_open = self.safe_click(
                            REFILL_PEARLS_FALLBACK_X, REFILL_PEARLS_FALLBACK_Y,
                            f"{context_label} - Choose Ninja Pearls (Fallback)",
                        )
                if tapped_open:
                    self.note_transition("Choose Ninja Pearls", gray)
                    self.refill_stage = "OPENED_PEARLS"
                    self._human_sleep(0.42)
                    return "ACTIVE"

            return "ACTIVE"

        # Modal / Transition Hold Guard (never leak taps to darkened Confirm Depart / Retry underneath)
        if has_close_x:
            if self.refill_stage == "IDLE" and self._choose_active_refill_type() is None:
                if self._tap_refill_close_or_fallback(gray, f"{context_label} - Close Restore Stamina (X)"):
                    self.note_transition("Close Restore Stamina (X)", gray)
                    self._reset_refill_flow()
                    self._human_sleep(0.40)
                    return "DECLINED"
            self._human_sleep(0.20)
            return "ACTIVE"
        if self.refill_stage == "CONFIRMED_WAIT_OK" and (now - self.refill_last_step_at) <= 4.5:
            self._human_sleep(0.20)
            return "ACTIVE"
        if self.refill_stage != "IDLE" and (now - self.refill_last_step_at) <= 2.5:
            self._human_sleep(0.18)
            return "ACTIVE"
        if self.refill_stage != "IDLE" and (now - self.refill_last_step_at) > 5.0:
            self._reset_refill_flow()
        return None

    def is_level_up_popup_visible(self, gray):
        """Checks if the Level Up / Stamina Restored popup is visible on screen."""
        return (
            self.is_visible(gray, "templates/stamina_restored_popup_ok.png", 0.80, optional=True)
            or self.is_visible(gray, "templates/ramen_level_up_ok.png", 0.80, optional=True)
            or self.is_visible(gray, "templates/stamina_restored_popup_text.png", 0.80, optional=True)
        )

    def dismiss_level_up_popup(self, gray, mission_label="Mission"):
        """
        Dismisses the Level Up / Stamina Restored popup ('Your stamina has been fully restored.')
        that appears after completing a mission when the player's Ninja Rank increases.
        """
        if self.paused or self.stop_now:
            return False

        # Tier 1: Check the exact OK button template
        for tpl in ("templates/stamina_restored_popup_ok.png", "templates/ramen_level_up_ok.png"):
            if self.find_and_tap(gray, tpl, 0.80, f"Dismiss {mission_label} Level Up / Stamina Restored (OK)"):
                return True

        ok_tpl, ok_match = self._find_modal_ok_button(gray, 0.80)
        if ok_tpl and self.find_and_tap(
            gray, ok_tpl, 0.80,
            f"Dismiss {mission_label} Stamina Restored (OK)", optional=True, precomputed_match=ok_match
        ):
            return True

        # Tier 2: Check for the dialog text 'Your stamina has been fully restored.'
        if self.is_visible(gray, "templates/stamina_restored_popup_text.png", 0.80, optional=True):
            self.safe_click(360, 690, f"Dismiss {mission_label} Level Up / Stamina Restored (OK)", jitter_x=40, jitter_y=12)
            return True

        return False

    def _dismiss_blocking_nav_modal(self, gray, context="Navigation") -> bool:
        """Dismisses blocking non-Pearl popups (No / Close / OK) before menu navigation taps."""
        for tpl in ("templates/stamina_no.png", "templates/ramen_stamina_no.png"):
            if self.find_and_tap(gray, tpl, 0.78, f"[{context}] Dismiss Stamina Popup (No)", optional=True):
                self.note_transition("Dismiss Stamina Popup (No)", gray)
                self._human_sleep(0.45)
                return True
        if self.is_stamina_popup_visible(gray):
            if not self.find_and_tap(
                gray, "templates/restore_stamina_close.png", 0.75,
                f"[{context}] Close Restore Stamina Popup", optional=True,
            ):
                self.safe_click(622, 360, f"[{context}] Close Restore Stamina Popup (Fallback)", jitter_x=12, jitter_y=12)
            self._human_sleep(0.45)
            return True
        if self.dismiss_special_reward_popup(gray, context, strict_title=True):
            self._human_sleep(0.55)
            return True
        if self.dismiss_level_up_popup(gray, context):
            self.note_transition(f"Dismiss {context} Level Up (OK)", gray)
            self._human_sleep(0.45)
            return True
        for tpl, thr, lbl in (
            ("templates/comm_error_ok.png", 0.78, f"[{context}] Dismiss Communication / Data Popup (OK)"),
            ("templates/modal_close_btn.png", 0.78, f"[{context}] Dismiss Modal (Close)"),
            ("templates/pc_reward_ok.png", 0.82, f"[{context}] Dismiss PC Reward Popup (OK)"),
            ("templates/pc_runs_limit_ok.png", 0.82, f"[{context}] Dismiss PC Limit Popup (OK)"),
            ("templates/no_teams_ok.png", 0.85, f"[{context}] Dismiss No Teams Popup (OK)"),
        ):
            if self.find_and_tap(gray, tpl, thr, lbl, optional=True):
                self.note_transition(lbl, gray)
                self._human_sleep(0.45)
                return True
        return False

    # ------------------------ NAVIGATION ----------------------------
    def navigate_to_pc(self, gray, is_home=None):
        if self.has_in_progress_nr_battle(gray, is_home=is_home):
            self.log("[Mode Switch] Active Ninja Road run in progress; finishing/retreating before Phantom Castle.")
            return "NINJA_ROAD"

        if self._dismiss_blocking_nav_modal(gray, "Mode Switch"):
            return "SWITCH_TO_PC"

        in_nr_screen = (
            self.is_visible(gray, "templates/challenge_btn.png", 0.78, optional=True)
            or self.is_visible(gray, "templates/ramen_start_mission.png", 0.72, optional=True)
            or self.is_visible(gray, "templates/depart_btn.png", 0.80, optional=True)
            or self.is_visible(gray, "templates/ready_btn.png", 0.80, optional=True)
            or self.detect_nr_map_number(gray, is_home=is_home) is not None
        )

        if not in_nr_screen and self.find_and_tap(
            gray, "templates/menu_pc_btn.png", 0.78, "Open Phantom Castle"
        ):
            self.note_transition("Open Phantom Castle", gray)
            self.navigation_attempts = 0
            self.carousel_rotations = 0
            self.non_menu_streak = 0
            self.pc_main_menu_reached = False
            self.home_menu_frames = 0
            return "PHANTOM_CASTLE"

        if not in_nr_screen and (
            self.is_visible(gray, "templates/pc_start_btn.png", 0.85, optional=True)
            or self.is_visible(gray, "templates/pc_opponent.png", 0.85, optional=True)
        ):
            self.navigation_attempts = 0
            self.carousel_rotations = 0
            self.non_menu_streak = 0
            self.pc_main_menu_reached = False
            self.home_menu_frames = 0
            return "PHANTOM_CASTLE"

        on_home = self.is_on_main_menu(gray) if is_home is None else is_home

        if not on_home:
            if not self.pc_main_menu_reached or in_nr_screen or self.non_menu_streak >= 3:
                if (
                    self.find_and_tap(gray, "templates/nav_villages_btn.png", 0.76, "Back to Main Menu (Villages)", optional=True)
                    or self.find_and_tap(gray, "templates/nav_back_btn.png", 0.80, "Back to Main Menu")
                ):
                    self.note_transition("Back to Main Menu", gray)
                    self.pc_main_menu_reached = True
                    self.navigation_attempts = 0
                    self.non_menu_streak = 0
                    self.home_menu_frames = 0
                    self.log("[Navigation] Main menu reached; scanning carousel for Phantom Castle.")
                    self._human_sleep(0.90)
                    return "SWITCH_TO_PC"
                if self.non_menu_streak >= 4:
                    self.safe_click(52, 1206, "Fallback Villages Button (To Main Menu)", jitter_x=22, jitter_y=16)
                    self.pc_main_menu_reached = True
                    self.non_menu_streak = 0
                    self.home_menu_frames = 0
                    self._human_sleep(0.95)
                    return "SWITCH_TO_PC"
            self.non_menu_streak += 1
            self.home_menu_frames = 0
            self._human_sleep(0.55)
            return "SWITCH_TO_PC"

        self.non_menu_streak = 0
        self.navigation_attempts += 1
        if self.navigation_attempts > MAX_NAVIGATION_ATTEMPTS:
            self.log("[Navigation] PC navigation attempts capped; restarting search.")
            self.navigation_attempts = 0
            self.carousel_rotations = 0
            self._carousel_sweep_dir = None
            self._human_sleep(3)
            return "SWITCH_TO_PC"

        self.rotate_carousel(gray, target="PC")
        return "SWITCH_TO_PC"

    def navigate_to_nr(self, gray, is_home=None):
        if self._dismiss_blocking_nav_modal(gray, "Mode Switch"):
            return "SWITCH_TO_NR"

        if not self.leaving_pc and (
            self.is_visible(gray, "templates/pc_opponent.png", 0.80, optional=True)
            or self.is_visible(gray, "templates/pc_start_btn.png", 0.82, optional=True)
        ):
            self.leaving_pc = True

        on_home = self.is_on_main_menu(gray) if is_home is None else is_home

        if self.leaving_pc:
            in_nr_screen = (
                self.is_visible(gray, "templates/challenge_btn.png", 0.78, optional=True)
                or self.is_visible(gray, "templates/ramen_start_mission.png", 0.72, optional=True)
                or self.is_visible(gray, "templates/depart_btn.png", 0.82, optional=True)
                or self.detect_nr_map_number(gray, is_home=on_home) is not None
            )
            still_in_pc = not in_nr_screen and (
                self.is_visible(gray, "templates/pc_opponent.png", 0.86)
                or self.is_visible(gray, "templates/pc_start_btn.png", 0.86)
                or self.is_visible(gray, "templates/pc_runs_limit_ok.png", 0.86)
                or self.is_visible(gray, "templates/pc_reward_ok.png", 0.86)
            )
            if still_in_pc:
                if (
                    self.find_and_tap(gray, "templates/nav_villages_btn.png", 0.76, "Exit Phantom Castle to Main Menu (Villages)", optional=True)
                    or self.find_and_tap(gray, "templates/nav_back_btn.png", 0.80, "Exit Phantom Castle to Main Menu")
                ):
                    self.note_transition("Exit Phantom Castle to Main Menu", gray)
                else:
                    self.safe_click(52, 1206, "Fallback Back Button (Exit PC)", jitter_x=22, jitter_y=16)
                self.navigation_attempts += 1
                self.home_menu_frames = 0
                self._human_sleep(0.85)
                return "SWITCH_TO_NR"
            else:
                self.leaving_pc = False
                self.non_menu_streak = 0

        if not self.leaving_pc and not on_home and self.has_active_nr_ui(gray, allow_map_only=True, is_home=on_home):
            self.navigation_attempts = 0
            self.carousel_rotations = 0
            self.consecutive_back_taps = 0
            self.returning_from_pc = False
            self.non_menu_streak = 0
            self.home_menu_frames = 0
            detected_stage, stage_sc = self.detect_nr_map_number(gray, return_score=True, is_home=on_home)
            if detected_stage is not None:
                self.log(
                    f"=== Active Ninja Road Run Detected (Map {detected_stage}/20, Match: {stage_sc:.2f}) - Resuming ==="
                )
            else:
                self.log("=== Active Ninja Road Screen Detected - Entering Ninja Road Mode ===")
            return "NINJA_ROAD"

        if self.find_and_tap(gray, "templates/menu_nr_btn.png", 0.78, "Open Ninja Road"):
            self.note_transition("Open Ninja Road", gray)
            self.navigation_attempts = 0
            self.carousel_rotations = 0
            self.consecutive_back_taps = 0
            self.returning_from_pc = False
            self.non_menu_streak = 0
            self.home_menu_frames = 0
            self._human_sleep(1.0)
            return "NINJA_ROAD"

        if not on_home:
            self.home_menu_frames = 0
            self.non_menu_streak += 1
            if self.non_menu_streak < 3:
                # Allow newly opened sub-screen or Ninja Road time to render its UI before tapping Back
                self._human_sleep(0.8)
                return "SWITCH_TO_NR"

            if self.consecutive_back_taps < 3 and (
                self.find_and_tap(gray, "templates/nav_villages_btn.png", 0.76, "Back to Main Menu (Villages)", optional=True)
                or self.find_and_tap(gray, "templates/nav_back_btn.png", 0.80, "Back to Main Menu")
            ):
                self.note_transition("Back to Main Menu", gray)
                self.navigation_attempts += 1
                self.consecutive_back_taps += 1
                self._human_sleep(0.9)
                return "SWITCH_TO_NR"

            if self.consecutive_back_taps >= 3:
                self.consecutive_back_taps = 0
                self.safe_click(52, 1206, "Fallback Back Button", jitter_x=22, jitter_y=16)
                self._human_sleep(1.0)
                return "SWITCH_TO_NR"

            if not self.returning_from_pc and self.non_menu_streak >= 8:
                self.navigation_attempts = 0
                self.consecutive_back_taps = 0
                self.non_menu_streak = 0
                self.log("=== Mid-Battle / Non-Menu Screen Detected - Monitoring Ninja Road ===")
                return "NINJA_ROAD"
            self._human_sleep(0.5)
            return "SWITCH_TO_NR"

        self.consecutive_back_taps = 0
        self.non_menu_streak = 0
        self.navigation_attempts += 1
        if self.navigation_attempts > MAX_NAVIGATION_ATTEMPTS:
            self.log("[Navigation] NR navigation attempts capped; restarting search.")
            self.navigation_attempts = 0
            self.carousel_rotations = 0
            self._carousel_sweep_dir = None
            self._human_sleep(2.0)
            return "SWITCH_TO_NR"

        self.rotate_carousel(gray, target="NR")
        return "SWITCH_TO_NR"

    # ------------------- DAILY RESET & STARTUP SCREEN RECOVERY ------------------
    def _finish_daily_reset_recovery(self, pc_retry_until):
        self.daily_reset_recovering = False
        self.data_update_downloading = False
        if not self._break_relaunch_pending:
            self.stats["daily_resets"] += 1
        self._break_relaunch_pending = False
        self.navigation_attempts = 0
        self.carousel_rotations = 0
        self._carousel_sweep_dir = None
        self._last_carousel_card = None
        self._last_carousel_strip = None
        self.consecutive_back_taps = 0
        self.leaving_pc = False
        self.returning_from_pc = False
        self.non_menu_streak = 0
        self.home_menu_frames = 0
        self.update_ui()

        if self.selected_mode == "PHANTOM_CASTLE_ONLY":
            if time.time() < pc_retry_until:
                self.log("[Startup / Reset] Complete. Resuming Phantom Castle cooldown wait.")
                return "PC_WAIT"
            self.log("[Startup / Reset] Complete. Scanning Main Menu for Phantom Castle.")
            self.pc_main_menu_reached = True
            return "SWITCH_TO_PC"
        elif self.selected_mode == "TRIAL_MISSION_ONLY":
            self._nav_scroll_count = 0
            self._nav_diff_scrolled = False
            self.log("[Startup / Reset] Returned to Main Menu. Navigating to Trial Mission.")
            return "MISSION_NAVIGATE_TRIAL"
        elif self.selected_mode == "RAMEN_MISSION_ONLY":
            self._nav_scroll_count = 0
            self._nav_tab_queue = []
            self._nav_tab_idx = 0
            self._nav_last_list_gray = None
            self._nav_diff_scrolled = False
            self.log("[Startup / Reset] Returned to Main Menu. Navigating to Emergency Mission.")
            return "MISSION_NAVIGATE_EMERGENCY"
        elif self.selected_mode == "STORY_GRINDER":
            self._story_nav_toggled = False
            self.log("[Startup / Reset] Complete. Navigating to Story Mode.")
            return "STORY_NAVIGATE_HOME"
        else:
            self.log("[Startup / Reset] Complete. Resuming Ninja Road navigation from Main Menu.")
            return "SWITCH_TO_NR"

    def handle_daily_reset_recovery(self, gray, current_mode, pc_retry_until, is_home=None):
        def touch_recovery(reason="Startup / Daily Reset sequence detected."):
            if not self.daily_reset_recovering:
                self.daily_reset_recovering = True
                self.log(f"[Startup / Reset] {reason}")
                self.update_ui("Navigating Startup / Reset")
            self.daily_reset_started = time.monotonic()

        login_match = self.match_template(gray, "templates/title_screen_login.png", optional=True)
        login_thresh = 0.72 if self.daily_reset_recovering else 0.76
        has_discord_login = login_match is not None and login_match[0] >= login_thresh

        title_thresh = 0.68 if self.daily_reset_recovering else 0.76
        on_title_screen = has_discord_login or self.is_visible(
            gray, "templates/midnight_recovery/title_screen.png", title_thresh
        )

        if self.is_visible(gray, "templates/midnight_recovery/warning.png", 0.80):
            touch_recovery()
            if self.find_and_tap(
                gray, "templates/midnight_recovery/warning.png", 0.80,
                "[Startup / Reset] Dismiss Warning Screen",
            ):
                self.note_transition("Dismiss Warning Screen", gray)
                self._human_sleep(2.2)
            return True, current_mode

        if on_title_screen:
            touch_recovery()
            now = time.monotonic()
            if now - self.last_action_at["title_screen_tap"] >= 2.2:
                if has_discord_login:
                    if self.safe_click(
                        360, 795,
                        f"[Startup / Reset] Title Screen Detected (Discord Anchor: {login_match[0]:.2f}) - Tap To Start",
                        jitter_x=90, jitter_y=42,
                    ):
                        self.note_transition("Title Screen - Tap To Start", gray)
                        self.last_action_at["title_screen_tap"] = now
                        self._human_sleep(2.5)
                elif self.find_and_tap(
                    gray, "templates/midnight_recovery/title_screen.png", title_thresh,
                    "[Startup / Reset] Title Screen - Tap To Start",
                ):
                    self.note_transition("Title Screen - Tap To Start", gray)
                    self.last_action_at["title_screen_tap"] = now
                    self._human_sleep(2.5)
            return True, current_mode

        if self.is_visible(gray, "templates/midnight_recovery/data_update_context.png", 0.80):
            touch_recovery()
            if self.find_and_tap(
                gray, "templates/midnight_recovery/data_update.png", 0.80,
                "[Startup / Reset] Confirm Data Update (OK)",
            ):
                self.note_transition("Confirm Data Update (OK)", gray)
                self.data_update_downloading = True
                self.log("[Startup / Reset] Data update download started (allowing up to 10m)...")
                self._human_sleep(2.5)
            return True, current_mode

        if self.is_visible(gray, "templates/midnight_recovery/login_bonus_context.png", 0.80):
            touch_recovery()
            self.data_update_downloading = False
            if self.find_and_tap(
                gray, "templates/midnight_recovery/login_bonus.png", 0.80,
                "[Startup / Reset] Claim Login Bonus (Confirm)",
            ):
                self.note_transition("Claim Login Bonus (Confirm)", gray)
                self._human_sleep(2.0)
            return True, current_mode

        if self.is_visible(gray, "templates/midnight_recovery/quicksave_prompt_context.png", 0.78, optional=True):
            touch_recovery("Post-crash Quicksave prompt detected.")
            if self.find_and_tap(
                gray, "templates/midnight_recovery/quicksave_no.png", 0.76,
                "[Crash Recovery] Decline Quicksave (No)", optional=True,
            ):
                self.note_transition("Decline Quicksave (No)", gray)
                self._human_sleep(1.6)
            return True, current_mode

        if self.is_visible(gray, "templates/midnight_recovery/quicksave_delete_context.png", 0.78, optional=True):
            touch_recovery("Quicksave delete confirmation detected.")
            if self.find_and_tap(
                gray, "templates/midnight_recovery/quicksave_delete_yes.png", 0.76,
                "[Crash Recovery] Confirm Quicksave Delete (Yes)", optional=True,
            ):
                self.note_transition("Confirm Quicksave Delete (Yes)", gray)
                self._human_sleep(2.0)
            return True, current_mode

        if self.is_visible(gray, "templates/midnight_recovery/news_context.png", 0.80):
            touch_recovery()
            self.data_update_downloading = False
            if self.find_and_tap(
                gray, "templates/midnight_recovery/news.png", 0.80,
                "[Startup / Reset] Close News Popup",
            ):
                self.note_transition("Close News Popup", gray)
                self._human_sleep(2.2)
            return True, current_mode

        if self.daily_reset_recovering:
            on_home = self.is_on_main_menu(gray) if is_home is None else is_home
            on_known_game_screen = (
                on_home
                or self.has_active_nr_ui(gray, allow_map_only=True, is_home=on_home)
                or self.is_visible(gray, "templates/nav_back_btn.png", 0.90)
                or self.is_visible(gray, "templates/pc_opponent.png", 0.82, optional=True)
                or self.is_visible(gray, "templates/pc_start_btn.png", 0.82, optional=True)
                or self.is_visible(gray, "templates/ramen_start_mission.png", 0.75, optional=True)
                or self.is_visible(gray, "templates/ramen_retry.png", 0.78, optional=True)
            )

            if on_known_game_screen:
                new_mode = self._finish_daily_reset_recovery(pc_retry_until)
                return True, new_mode

            reset_timeout = 600.0 if getattr(self, "data_update_downloading", False) else DAILY_RESET_TIMEOUT
            if time.monotonic() - self.daily_reset_started > reset_timeout:
                self.log("[Startup / Reset] Timed out waiting for next screen; resuming normal mode.")
                new_mode = self._finish_daily_reset_recovery(pc_retry_until)
                return True, new_mode

            self._human_sleep(1.2)
            return True, current_mode

        return False, current_mode

    # ---------------------------- REPORT ----------------------------
    def log_session_report(self):
        elapsed = time.time() - self.stats["start_time"]
        ended = self.stats["nr_completed"] + self.stats["nr_retreats"] + self.stats["nr_wipes"]
        avg_all = (
            f"N{np.mean(self.stats['all_run_final_stages']):.1f}/20"
            if self.stats["all_run_final_stages"] else "N/A"
        )
        best_map = (
            f"N{max(self.stats['all_run_final_stages']):02d}/20"
            if self.stats["all_run_final_stages"] else "N/A"
        )
        stage_history = ", ".join(map(str, self.stats["all_run_final_stages"])) or "None"
        pc_rate = (
            f"{100 * self.stats['pc_victories'] / self.stats['pc_battles']:.1f}%"
            if self.stats["pc_battles"] else "N/A"
        )
        pc_active = self.selected_mode in ("PHANTOM_CASTLE_ONLY", "DUAL_MODE")

        lines = [
            "",
            "=" * 54,
            "                 iykyk AUDIT SUMMARY",
            "=" * 54,
            f"  TOTAL UPTIME              : {format_duration(elapsed)}",
        ]
        if self.selected_mode in ("NINJA_ROAD_ONLY", "DUAL_MODE"):
            lines += [
                "-" * 54,
                "  [SEC-20 LOOP]",
                f"  CYCLES COMPLETED          : {ended}",
                f"  FULL COMPLETIONS (N20)    : {self.stats['nr_completed']}",
                f"  ABORT GATES TRIGGERED     : {self.stats['nr_retreats']}",
                f"  UNIT FAULTS               : {self.stats['nr_wipes']}",
                f"  MEAN NODE REACHED         : {avg_all}",
                f"  PEAK NODE REACHED         : {best_map}",
                f"  NODE HISTORY              : {stage_history}",
                f"  TOTAL NODES PROCESSED     : {self.stats['total_nr_maps']}",
            ]
        if pc_active:
            lines += [
                "-" * 54,
                "  [TOWER-OPS]",
                f"  TOWER OPS EXECUTED        : {self.stats['pc_battles']}",
                f"  WIN / LOSS RATIO          : {self.stats['pc_victories']}W - {self.stats['pc_losses']}L ({pc_rate})",
                f"  TOWER CYCLES COMPLETED    : {self.stats['pc_cycles']}",
            ]
        if self.selected_mode in ("RAMEN_MISSION_ONLY", "TRIAL_MISSION_ONLY"):
            section_name = (
                f"CALIBRATION NODE ({self.mission_subtype.upper()} // TIER-{self.mission_difficulty})"
                if self.selected_mode == "TRIAL_MISSION_ONLY"
                else f"SUPPLY NODE ({self.mission_subtype.upper()} // TIER-{self.mission_difficulty})"
            )
            lines += [
                "-" * 54,
                f"  [{section_name}]",
                f"  CYCLES COMPLETED          : {self.stats['mission_runs']}",
            ]
        if self.selected_mode == "STORY_GRINDER":
            s_tier_u = "H" if self._is_story_hard_selected() else "N"
            lines += [
                "-" * 54,
                f"  [ARCHIVE-SWEEP ({self.mission_subtype.upper()} // TIER-{s_tier_u})]",
                f"  ENTRIES CLEARED           : {self.stats['mission_runs']}",
                f"  CORE UNITS COLLECTED      : {self.stats.get('pearls_claimed', 0)}",
            ]
        lines += [
            "-" * 54,
            "  [PWR CELLS & STABILITY]",
            f"  PWR CELLS CONSUMED        : {self.stats['pills_spent']}",
            f"  CORE CELLS CONSUMED       : {self.stats['pearls_spent']}",
            f"  CRED DUMPS (20K)          : {self.stats.get('friend_summons', 0)}",
            f"  UTC SYNC RECOVERIES       : {self.stats['daily_resets']}",
            f"  PROC FAULT RECOVERIES     : {self.stats.get('crash_recoveries', 0)}",
            f"  TRANSPORT RECONNECTS      : {self.connection_retries}",
            f"  LAST SIGNAL               : {sanitize_stealth_text(self.last_action_label)}",
            "=" * 54,
            "",
        ]
        for line in lines:
            self.log_callback(line)
    # ------------------------- MAIN WORKER --------------------------
    def run(
        self,
        selected_mode,
        refill_mode="NONE",
        max_refills=0,
        retreat_at_map=0,
        half_stamina=False,
        mission_subtype="MAT-R",
        mission_difficulty="S",
        mission_stamina_cost=DEFAULT_MISSION_STAMINA,
        unlimited_refills=False,
        depletion_fallback="WAIT",
        auto_friend_summon=False,
        nr_strategy=None,
        humanizer_cfg=None,
    ):
        self.selected_mode = selected_mode
        self.refill_mode = str(refill_mode or "NONE")
        self.max_refills = max(0, int(max_refills))
        self.retreat_at_map = max(0, int(retreat_at_map))
        self.half_stamina = bool(half_stamina)
        self.mission_subtype = str(mission_subtype or "MAT-R")
        self.mission_difficulty = str(mission_difficulty or "S")
        self.mission_stamina_cost = max(1, int(mission_stamina_cost))
        self.unlimited_refills = bool(unlimited_refills)
        self.auto_friend_summon = bool(auto_friend_summon)
        self.nr_strategy = {
            int(m): {
                "team": r.get("team", "Keep"),
                "ninjutsu": r.get("ninjutsu", "Keep"),
                "secret": r.get("secret", "Keep"),
                "timing": r.get("timing", "Instant"),
            }
            for m, r in (nr_strategy or {}).items()
            if is_nr_rule_active(r)
        }
        self.depletion_fallback = str(depletion_fallback or "WAIT")
        if humanizer_cfg is not None:
            self.humanizer = self.normalize_humanizer_config(humanizer_cfg)
        self.is_on_scheduled_break = False
        self.break_resume_epoch = 0.0
        self.break_reason = ""
        self._break_relaunch_pending = False
        self._run_completion_times.clear()
        self._cycle_refills_used = 0
        self._hourly_cap_jitter = 0
        self._hourly_cap_rolled_at = 0.0
        self._pending_inter_run_pause = False
        self._rhythm_profile = self._build_rhythm_profile()
        self._sleep_drift_day = ""
        self._sleep_start_drift_sec = 0.0
        self._sleep_end_drift_sec = 0.0
        self._load_reentry_cache()
        if self.selected_mode == "STORY_GRINDER" and self._has_explicit_story_difficulty():
            self._reentry_story_hard = self._is_story_hard_selected()
        self._active_window_start_mono = time.monotonic()
        _a_min = int(self.humanizer.get("active_min_m", 45))
        _a_max = max(_a_min, int(self.humanizer.get("active_max_m", 90)))
        self._active_window_limit_sec = random.uniform(_a_min * 60.0, _a_max * 60.0)

        self.pills_depleted = False
        self.pills_2_depleted = False
        self.pills_3_depleted = False
        self.pearls_depleted = False
        self._reset_refill_flow()

        self.running = True
        self.paused = False
        self.stop_now = False
        self.stop_after_current = False
        self.resumed_from_pause = False
        self.connection_retries = 0
        self.previous_fingerprint = None
        self.pending_transition = None
        self.last_executable_action = None
        self.watchdog_stuck_ticks = 0
        self.watchdog_recovery_attempts = 0
        self.navigation_attempts = 0
        self.carousel_rotations = 0
        self._carousel_sweep_dir = None
        self._carousel_sweep_target = None
        self._last_carousel_card = None
        self._last_carousel_strip = None
        self.consecutive_back_taps = 0
        self.home_menu_frames = 0
        self.pc_main_menu_reached = False
        self.leaving_pc = False
        self.returning_from_pc = False
        self.non_menu_streak = 0
        self.daily_reset_recovering = False
        self.data_update_downloading = False
        self.live_nr_next_at = 0.0
        self.live_pc_next_at = 0.0
        self.live_mission_next_at = 0.0
        self.stats = self._fresh_stats()

        nr_cooldown_duration = (NR_REGEN_SECONDS // 2) if self.half_stamina else NR_REGEN_SECONDS
        effective_mission_stam = (
            max(1, self.mission_stamina_cost // 2) if self.half_stamina else self.mission_stamina_cost
        )
        mission_cooldown_duration = effective_mission_stam * 60

        self.update_ui("Connecting ADB...")

        try:
            if not self.connect_emulator(report_loading=True):
                self.log("[Error] No ADB device found. Start your emulator and enable ADB.")
                return

            pc_event_active = selected_mode in ("PHANTOM_CASTLE_ONLY", "DUAL_MODE")
            self.preload_templates(report_loading=True)
            last_pc_run_time = self.load_last_pc_time()
            pc_hourly_dq, pc_daily_count, pc_limit_day = self.load_pc_limits()
            pc_next_wait_sec = self._pick_next_pc_wait_sec()
            self.loading_callback(1.0, "Ready! Launching mission...")

            def _detect_any_mission_state(frame, default_state="MISSION_START"):
                if (
                    self.is_visible(frame, "templates/defeat_continue_title.png", 0.80, optional=True)
                    or self.is_visible(frame, "templates/defeat_giveup_title.png", 0.80, optional=True)
                ):
                    return "MISSION_IN_BATTLE"
                if self.is_stamina_popup_visible(frame):
                    return "MISSION_REFILL_FLOW"
                if self._detect_special_reward_modal(frame, strict_title=True) is not None:
                    return "MISSION_POST_NEXT"
                if self.is_level_up_popup_visible(frame):
                    return "MISSION_POST_NEXT"
                if self.is_visible(frame, "templates/ramen_retry.png", 0.78):
                    return "MISSION_RETRY"
                if (
                    self.is_visible(frame, "templates/next_btn.png", 0.78)
                    or self.is_level_up_popup_visible(frame)
                ):
                    return "MISSION_POST_NEXT"
                if self.is_visible(frame, "templates/mission_complete.png", 0.85):
                    return "MISSION_IN_BATTLE"
                helper_ok, _ = self.is_helper_select_screen(frame)
                if (
                    helper_ok
                    or self.is_visible(frame, "templates/ramen_start_mission.png", 0.72)
                    or self.is_visible(frame, "templates/select_team_header.png", 0.78, optional=True)
                ):
                    return "MISSION_START"
                if selected_mode == "TRIAL_MISSION_ONLY" and self.is_visible(frame, "templates/trial_header.png", 0.78, optional=True):
                    return "MISSION_NAVIGATE_TRIAL"
                if selected_mode == "RAMEN_MISSION_ONLY" and self.is_visible(frame, "templates/em_header.png", 0.78, optional=True):
                    return "MISSION_NAVIGATE_EMERGENCY"
                if self.is_on_main_menu(frame):
                    return "MISSION_NAVIGATE_TRIAL" if selected_mode == "TRIAL_MISSION_ONLY" else "MISSION_NAVIGATE_EMERGENCY"
                if self.is_visible(frame, "templates/auto_off.png", 0.90):
                    return "MISSION_IN_BATTLE"
                return default_state

            if selected_mode in ("DEV_TEST_FRIEND_SUMMON", "DEV_TEST_PRESENT_BOX"):
                mode = "FRIEND_SUMMON"
            elif selected_mode == "PHANTOM_CASTLE_ONLY":
                mode = "SWITCH_TO_PC"
            elif selected_mode in ("RAMEN_MISSION_ONLY", "TRIAL_MISSION_ONLY"):
                mode = "MISSION_START"
            else:
                mode = "SWITCH_TO_NR"

            runs_started = 0
            nr_run_logged = False
            current_map = 0
            last_logged_map = 0
            map_just_detected = False
            nr_ready_stage_locked = False
            nr_ready_tapped_at = 0.0
            nr_battle_frames_since_ready = 0
            nr_retreating = False
            nr_retreat_tapped = False
            nr_retreat_tapped_at = 0.0
            post_retreat_cleanup = False
            nr_run_active = False
            nr_results_flow = False
            last_nr_next_at = 0.0
            nr_unfamiliar_menu_since = 0.0
            last_nr_map_scan_at = 0.0
            nr_stamina_cooldown_until = 0.0
            nr_fp_bank = 0
            self.live_fp_bank = 0
            fs_only_presents = False
            fs_return_mode = "SWITCH_TO_NR"
            fs_stage = "GO_SUMMON"
            fs_entered_at = 0.0
            fs_last_action_at = 0.0
            fs_swipe_attempts = 0
            fs_present_claims = 0
            fs_done_tapped = False
            fs_summon_counted = False
            fs_retry_cooldown_until = 0.0
            nr_strat_map = 0
            nr_strat_init_map = 0
            nr_strat_started = 0.0
            nr_strat_taps = 0
            nr_strat_delay_sec = 0.0
            nr_strat_hud_first_seen = 0.0
            nr_team_switch_attempts = 0
            active_nr_team = 1
            nr_wiped_teams = set()
            nr_wiped_skip_logged_map = 0
            run_timer_started_at = 0.0
            run_timer_paused_sec = 0.0

            def _start_run_timer():
                nonlocal run_timer_started_at, run_timer_paused_sec
                run_timer_started_at = time.monotonic()
                run_timer_paused_sec = 0.0

            def _cancel_run_timer():
                nonlocal run_timer_started_at, run_timer_paused_sec
                run_timer_started_at = 0.0
                run_timer_paused_sec = 0.0

            def _finish_run_timer(kind="clear"):
                nonlocal run_timer_started_at, run_timer_paused_sec
                if run_timer_started_at <= 0.0:
                    return
                dur = max(1.0, (time.monotonic() - run_timer_started_at) - run_timer_paused_sec)
                run_timer_started_at = 0.0
                run_timer_paused_sec = 0.0
                seq = len(self.stats["run_splits"]) + 1
                self.stats["run_splits"].append((dur, kind, seq))
                if len(self.stats["run_splits"]) > 20:
                    self.stats["run_splits"] = self.stats["run_splits"][-20:]
                now_w = time.time()
                self._run_completion_times.append(now_w)
                while self._run_completion_times and (now_w - self._run_completion_times[0]) > 3600.0:
                    self._run_completion_times.popleft()
                if self.humanizer.get("preset") != "OFF":
                    self._pending_inter_run_pause = True

            def _arm_nr_toggle_strategy(stage_num: int):
                nonlocal nr_strat_map, nr_strat_started, nr_strat_taps, nr_strat_delay_sec, nr_strat_hud_first_seen
                r = self.nr_strategy.get(stage_num, {})
                has_toggles = r.get("ninjutsu", "Keep") in ("ON", "OFF") or r.get("secret", "Keep") in ("ON", "OFF")
                if has_toggles and selected_mode in ("NINJA_ROAD_ONLY", "DUAL_MODE"):
                    nr_strat_map = stage_num
                    nr_strat_started = time.monotonic()
                    nr_strat_taps = 0
                    nr_strat_delay_sec = 0.0
                    nr_strat_hud_first_seen = 0.0
                else:
                    nr_strat_map = 0
                    nr_strat_delay_sec = 0.0
                    nr_strat_hud_first_seen = 0.0

            def _log_nr_run_started_once():
                nonlocal nr_run_logged, runs_started
                if nr_run_logged:
                    return
                nr_run_logged = True
                runs_started = len(self.stats["all_run_final_stages"]) + 1
                self.log(f"=== Starting Ninja Road Run #{runs_started} ===")

            def _award_nr_fp(final_map, is_retreat=False):
                nonlocal nr_fp_bank
                if not self.auto_friend_summon or selected_mode not in ("NINJA_ROAD_ONLY", "DUAL_MODE"):
                    return
                if is_retreat:
                    earned = 1000 if final_map >= 10 else (500 if final_map >= 5 else 0)
                else:
                    if final_map >= 11:
                        earned = 1000
                    elif final_map >= 6:
                        earned = 500
                    else:
                        earned = 0
                if earned > 0:
                    nr_fp_bank += earned
                    self.live_fp_bank = nr_fp_bank
                    self.log(f"[Friend Summon] +{earned:,} FP earned (Bank: {nr_fp_bank:,} / 20,000 FP)")
            pc_retry_until = 0.0
            next_cooldown_check_at = 0.0
            loop_cycles = 0

            pc_state = "IDLE"
            pc_battle_started_at = 0.0
            pc_match_pending_count = False

            def _commit_pc_match():
                nonlocal pc_match_pending_count, pc_daily_count, pc_limit_day
                if not pc_match_pending_count:
                    return
                pc_match_pending_count = False
                pc_hourly_dq.append(time.time())
                pc_daily_count += 1
                self.save_pc_limits(pc_hourly_dq, pc_daily_count, pc_limit_day)
                self.log(
                    f"[Phantom Castle] Match {len(pc_hourly_dq)}/{MAX_PC_HOURLY} this hour "
                    f"({pc_daily_count}/{MAX_PC_DAILY} today UTC)."
                )

            mission_auto_enabled = False
            mission_run_active = True
            mission_retry_screen_wait_started = 0.0
            mission_post_next_wait_started = 0.0
            mission_retry_last_tap = 0.0
            mission_retry_until = 0.0
            if selected_mode == "STORY_GRINDER":
                s_diff_lbl = "Hard" if self._is_story_hard_selected() else "Normal"
                mission_label = f"Story Grinder ({self.mission_subtype} - {s_diff_lbl})"
            elif selected_mode == "TRIAL_MISSION_ONLY":
                mission_label = f"Trial Mission ({self.mission_difficulty})"
            else:
                mission_label = f"{self.mission_subtype} ({self.mission_difficulty})"

            mode_names = {
                "NINJA_ROAD_ONLY": "Ninja Road Only Mode Active",
                "PHANTOM_CASTLE_ONLY": "Phantom Castle Only Mode Active",
                "RAMEN_MISSION_ONLY": f"Standard Mission Active: {self.mission_subtype} — {self.mission_difficulty} Rank",
                "TRIAL_MISSION_ONLY": f"Trial Mission Active — {self.mission_difficulty} Rank",
                "DUAL_MODE": "Ninja Road + Phantom Castle Mode Active",
                "STORY_GRINDER": "Story Grinder Mode Active — Automatic Progression",
                "DEV_TEST_FRIEND_SUMMON": "[Dev Test] Friend Summon (Present Box -> x100 Bulk)",
                "DEV_TEST_PRESENT_BOX": "[Dev Test] Present Box Claim (Take All + Confirm)",
            }
            self.log(mode_names[selected_mode])
            if self.half_stamina:
                self.log(
                    f"[Half Stamina] 50% stamina event active (NR wait: {nr_cooldown_duration // 60}m, "
                    f"Mission cost: {effective_mission_stam} stamina -> {mission_cooldown_duration // 60}m wait)."
                )
            elif selected_mode in ("RAMEN_MISSION_ONLY", "TRIAL_MISSION_ONLY", "STORY_GRINDER"):
                self.log(
                    f"[{mission_label}] Stamina cost: {effective_mission_stam} "
                    f"(regen wait: {mission_cooldown_duration // 60}m)."
                )

            if selected_mode != "PHANTOM_CASTLE_ONLY":
                refill_lbl = next((lbl for lbl, code in REFILL_OPTIONS if code == self.refill_mode), self.refill_mode)
                if self.refill_mode != "NONE":
                    if self.unlimited_refills:
                        fb_desc = {
                            "WAIT": "Wait for stamina regen",
                            "SWITCH_PILL": "Switch to other pill tier (then wait)",
                            "PEARLS": "Fallback to Ninja Pearls (then wait)",
                            "STOP": "Stop bot",
                        }.get(self.depletion_fallback, self.depletion_fallback)
                        self.log(f"[Stamina Refill] Mode: {refill_lbl} (Unlimited • On Empty: {fb_desc}).")
                    else:
                        self.log(f"[Stamina Refill] Mode: {refill_lbl} (Max {self.max_refills} refill(s)).")
                else:
                    self.log("[Stamina Refill] Disabled (will wait for stamina regeneration).")

            if pc_event_active:
                self.log(
                    f"[Phantom Castle] Server limits active (resets 00:00 UTC): "
                    f"{len(pc_hourly_dq)}/{MAX_PC_HOURLY} hourly, {pc_daily_count}/{MAX_PC_DAILY} daily."
                )
            if selected_mode in ("NINJA_ROAD_ONLY", "DUAL_MODE"):
                if self.retreat_at_map > 0:
                    self.log(
                        f"[NR Retreat] Planned retreat active: will retreat on Map {self.retreat_at_map}/20 "
                        f"(after clearing Map {self.retreat_at_map - 1})."
                    )
                else:
                    self.log("[NR Retreat] Full run mode active (clear Map 20 or wipe).")

            if selected_mode in ("RAMEN_MISSION_ONLY", "TRIAL_MISSION_ONLY"):
                self.log(f"[{mission_label}] Leave the emulator on Select Helper or Start Mission (or Home Menu if previously run).")
                probe_frame = self.get_gray_screenshot()
                mode = _detect_any_mission_state(probe_frame, default_state="MISSION_START")
            elif selected_mode == "STORY_GRINDER":
                self.log("[Story Grinder] Leave the emulator on the Stage Selection screen or inside any story stage.")
                probe_frame = self.get_gray_screenshot()
                mode = self._detect_story_state(probe_frame)
                self.log(f"📖 [Story Grinder] Initial state detected: {mode}")

            story_stage_verified_complete = False
            self.update_ui("Running")

            while not self.stop_now:
                if self.paused:
                    self.update_ui("Paused")
                    t_p = time.monotonic()
                    self._human_sleep(0.4)
                    if run_timer_started_at > 0.0:
                        run_timer_paused_sec += (time.monotonic() - t_p)
                    continue

                if self.resumed_from_pause:
                    self.resumed_from_pause = False
                    story_stage_verified_complete = False
                    nr_run_logged = False
                    current_map = 0
                    last_logged_map = 0
                    map_just_detected = False
                    nr_ready_stage_locked = False
                    nr_ready_tapped_at = 0.0
                    nr_battle_frames_since_ready = 0
                    nr_retreating = False
                    nr_retreat_tapped = False
                    post_retreat_cleanup = False
                    nr_results_flow = False
                    last_nr_next_at = 0.0
                    nr_unfamiliar_menu_since = 0.0
                    nr_strat_map = 0
                    nr_strat_init_map = 0
                    nr_strat_delay_sec = 0.0
                    nr_strat_hud_first_seen = 0.0
                    fs_entered_at = time.monotonic()
                    fs_last_action_at = time.monotonic()
                    self.consecutive_back_taps = 0
                    self._reset_refill_flow()
                    self.home_menu_frames = 0
                    next_cooldown_check_at = 0.0
                    if selected_mode in ("RAMEN_MISSION_ONLY", "TRIAL_MISSION_ONLY"):
                        probe_frame = self.get_gray_screenshot()
                        mode = _detect_any_mission_state(probe_frame, default_state="MISSION_IN_BATTLE")
                    elif selected_mode == "STORY_GRINDER":
                        probe_frame = self.get_gray_screenshot()
                        mode = self._detect_story_state(probe_frame)

                loop_cycles += 1
                if loop_cycles % 1000 == 0:
                    gc.collect()

                try:
                    now_wall = time.time()
                    pc_cap_ok, pc_cap_resume, pc_cap_reason, pc_daily_count, pc_limit_day = self.check_pc_server_cap(
                        pc_hourly_dq, pc_daily_count, pc_limit_day
                    )
                    pc_night_active, pc_night_resume = self._is_pc_night_pause_active(now_wall)
                    pc_is_ready = (
                        pc_event_active
                        and pc_cap_ok
                        and (not pc_night_active)
                        and (now_wall - last_pc_run_time >= pc_next_wait_sec)
                        and (now_wall >= pc_retry_until)
                    )
                    if nr_stamina_cooldown_until > 0.0 and now_wall >= nr_stamina_cooldown_until:
                        nr_stamina_cooldown_until = 0.0
                    self.live_nr_next_at = (
                        nr_stamina_cooldown_until
                        if (selected_mode in ("NINJA_ROAD_ONLY", "DUAL_MODE") and nr_stamina_cooldown_until > now_wall)
                        else 0.0
                    )
                    pc_next_ts = (
                        max(
                            pc_retry_until,
                            pc_cap_resume,
                            pc_night_resume if pc_night_active else 0.0,
                            (last_pc_run_time + pc_next_wait_sec) if last_pc_run_time > 0 else 0.0,
                        )
                        if pc_event_active
                        else 0.0
                    )
                    self.live_pc_next_at = pc_next_ts if pc_next_ts > now_wall else 0.0
                    self.live_mission_next_at = (
                        mission_retry_until
                        if (selected_mode in ("RAMEN_MISSION_ONLY", "TRIAL_MISSION_ONLY", "STORY_GRINDER") and mission_retry_until > now_wall)
                        else 0.0
                    )

                    in_stamina_wait = (
                        (mode == "PC_WAIT" and now_wall < pc_retry_until)
                        or (mode == "MISSION_STAMINA_WAIT" and now_wall < mission_retry_until)
                        or (mode == "STORY_STAMINA_WAIT" and now_wall < mission_retry_until)
                        or (mode == "NINJA_ROAD" and now_wall < nr_stamina_cooldown_until and not pc_is_ready)
                    )
                    if in_stamina_wait:
                        if self.stop_after_current:
                            self.log("[F4 Stop] Stopping during stamina cooldown wait.")
                            break
                        now_mono = time.monotonic()
                        if now_mono < next_cooldown_check_at and not self.daily_reset_recovering:
                            time.sleep(min(2.0, next_cooldown_check_at - now_mono))
                            continue
                        next_cooldown_check_at = now_mono + COOLDOWN_SCREENSHOT_INTERVAL
                    else:
                        next_cooldown_check_at = 0.0

                    tick_t0 = time.perf_counter()
                    gray = self.get_gray_screenshot()
                    if self.is_human_check_visible(gray):
                        _cancel_run_timer()
                        self.paused = True
                        self.log("⚠️ [Human Check] 'Are you here?' prompt detected! Bot paused safely — answer manually, then press F3 to resume.")
                        self.update_ui("Paused - Are You Here?")
                        if winsound is not None:
                            try:
                                winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
                            except Exception:
                                pass
                        continue
                    if gray.shape[1] > gray.shape[0]:
                        if self._try_crash_relaunch("landscape desktop frame"):
                            continue
                    self.monitor_screen(gray, intentional_wait=in_stamina_wait)
                    if not in_stamina_wait:
                        self.verify_transition(gray)

                    nr_fast_tick = (
                        mode == "NINJA_ROAD"
                        and not self.daily_reset_recovering
                        and (current_map > 0 or nr_retreating or nr_results_flow)
                        and (time.monotonic() - self.last_screen_change) < 8.0
                        and (loop_cycles % 6 != 0)
                    )
                    if nr_fast_tick:
                        is_home_now = False
                    else:
                        # Evaluate Home Screen once per frame and pass to downstream helpers
                        is_home_now = self.is_on_main_menu(gray)
                        if is_home_now and self.active_game_package is None:
                            self._detect_foreground_package()

                        prev_resets = self.stats["daily_resets"]
                        handled_reset, mode = self.handle_daily_reset_recovery(gray, mode, pc_retry_until, is_home=is_home_now)
                        if self.stats["daily_resets"] > prev_resets:
                            pc_daily_count = 0
                            pc_limit_day = self._current_utc_day_str()
                            self.save_pc_limits(pc_hourly_dq, pc_daily_count, pc_limit_day)
                        if handled_reset:
                            continue

                    if self.find_and_tap(
                        gray,
                        "templates/comm_error_ok.png",
                        0.78,
                        "[Connection] Communication / Data popup dismissed",
                        optional=True,
                    ):
                        self.pending_transition = None
                        self._human_sleep(1.5)
                        continue

                    if is_home_now:
                        self.home_menu_frames = min(2, self.home_menu_frames + 1)
                    else:
                        self.home_menu_frames = 0

                    acted = False

                    # ================ NINJA ROAD =================
                    if mode == "NINJA_ROAD":
                        if self.home_menu_frames >= 2:
                            self.log("[Navigation] Home screen detected; routing back to Ninja Road.")
                            nr_retreating = False
                            nr_retreat_tapped = False
                            post_retreat_cleanup = False
                            nr_results_flow = False
                            current_map = 0
                            last_logged_map = 0
                            map_just_detected = False
                            nr_ready_stage_locked = False
                            nr_ready_tapped_at = 0.0
                            nr_battle_frames_since_ready = 0
                            mode = "SWITCH_TO_NR"
                            continue

                        nr_scanned_this_frame = False
                        hi_stage, hi_score = None, 0.0
                        ready_still_here = (self._match_nr_ready_or_fallback(gray, 0.72) is not None)
                        if not nr_results_flow and not nr_retreating and not post_retreat_cleanup:
                            now_scan = time.monotonic()
                            scan_interval = 0.20 if (current_map > 0 and (current_map + 1) in self.nr_strategy) else 0.50
                            if current_map == 0 or (now_scan - last_nr_map_scan_at >= scan_interval):
                                hi_stage, hi_score = self.detect_nr_map_number(
                                    gray,
                                    return_score=True,
                                    is_home=is_home_now,
                                    hint_stage=(current_map if current_map > 0 else None),
                                    skip_guards=(current_map > 0),
                                )
                                last_nr_map_scan_at = now_scan
                                nr_scanned_this_frame = True

                            if nr_ready_stage_locked:
                                battle_hud_here = (not ready_still_here) and (
                                    hi_stage is not None
                                    or self.is_visible(gray, "templates/auto_on.png", 0.82, optional=True)
                                    or self.is_visible(gray, "templates/auto_off.png", 0.82, optional=True)
                                )
                                if battle_hud_here:
                                    nr_battle_frames_since_ready += 1
                                    if nr_battle_frames_since_ready >= 2:
                                        nr_ready_stage_locked = False
                                elif (not ready_still_here) and (now_scan - nr_ready_tapped_at) >= 4.5:
                                    nr_ready_stage_locked = False

                            if (
                                not ready_still_here
                                and hi_stage is not None
                                and hi_score >= NR_MAP_OVERRULE_THRESHOLD
                                and getattr(self, "_last_nr_map_margin", 0.0) >= 0.025
                                and hi_stage != current_map
                            ):
                                current_map = hi_stage
                                map_just_detected = True
                                if current_map != nr_strat_init_map:
                                    nr_strat_init_map = current_map
                                    _arm_nr_toggle_strategy(current_map)
                                if current_map != last_logged_map:
                                    _log_nr_run_started_once()
                                    self.log(f"--- [Map {current_map}/20] (Locked @ {hi_score:.2f}) ---")
                                    last_logged_map = current_map
                            elif current_map == 0:
                                in_battle_hud = (
                                    self.is_visible(gray, "templates/ready_btn.png", 0.78, optional=True)
                                    or self.is_visible(gray, "templates/auto_off.png", 0.85, optional=True)
                                    or self.is_visible(gray, "templates/auto_on.png", 0.85, optional=True)
                                )
                                if in_battle_hud:
                                    startup_stage, st_score = self.detect_nr_map_number(gray, return_score=True, is_home=is_home_now)
                                    if startup_stage is not None:
                                        current_map = startup_stage
                                        nr_run_active = True
                                        map_just_detected = True
                                        if current_map != nr_strat_init_map:
                                            nr_strat_init_map = current_map
                                            _arm_nr_toggle_strategy(current_map)
                                        if current_map != last_logged_map:
                                            _log_nr_run_started_once()
                                            self.log(f"--- [Map {current_map}/20] (Detected @ {st_score:.2f}) ---")
                                            last_logged_map = current_map

                        self.update_ui(
                            f"Running - Ninja Road (Map {current_map}/20)"
                            if current_map > 0
                            else "Running - Ninja Road"
                        )
                        if (
                            self.is_visible(gray, "templates/challenge_btn.png", 0.78, optional=True)
                            or self.is_visible(gray, "templates/ramen_start_mission.png", 0.72, optional=True)
                        ):
                            nr_results_flow = False
                            if self.stop_after_current:
                                self.log("[F4 Stop] Ninja Road run concluded.")
                                break
                            if (
                                current_map == 0
                                and not nr_run_active
                                and not nr_retreating
                                and not self.is_stamina_popup_visible(gray)
                            ):
                                brk_hit, brk_rel = self._check_boundary_safety_pause()
                                if brk_rel:
                                    mode = "SWITCH_TO_NR"
                                    continue
                                if brk_hit:
                                    continue

                        if (
                            current_map == 0
                            and not nr_retreating
                            and not nr_results_flow
                            and not post_retreat_cleanup
                            and (
                                self.is_visible(gray, "templates/pc_opponent.png", 0.80, optional=True)
                                or self.is_visible(gray, "templates/pc_start_btn.png", 0.82, optional=True)
                            )
                        ):
                            _cancel_run_timer()
                            if pc_is_ready and not self.stop_after_current:
                                self.log("[Mode Switch] Phantom Castle screen detected inside Ninja Road mode; switching to Phantom Castle.")
                                mode = "PHANTOM_CASTLE"
                            else:
                                self.log("[Mode Switch] Phantom Castle screen detected inside Ninja Road mode; exiting to Main Menu.")
                                self.leaving_pc = True
                                self.returning_from_pc = True
                                self.non_menu_streak = 0
                                mode = "SWITCH_TO_NR"
                            continue

                        if (
                            current_map == 0
                            and pc_is_ready
                            and not self.stop_after_current
                            and not nr_results_flow
                            and not post_retreat_cleanup
                            and (
                                time.time() < nr_stamina_cooldown_until
                                or self.is_visible(gray, "templates/depart_btn.png", 0.80, optional=True)
                            )
                        ):
                            self.log("[Mode Switch] Phantom Castle stamina ready; switching to Phantom Castle.")
                            _cancel_run_timer()
                            self.pc_main_menu_reached = False
                            self.non_menu_streak = 0
                            mode = "SWITCH_TO_PC"
                            acted = True
                            continue

                        if time.time() < nr_stamina_cooldown_until and not pc_is_ready:
                            if self.stop_after_current:
                                self.log("[F4 Stop] Ninja Road stamina unavailable.")
                                break
                            self._human_sleep(2)
                            continue

                        # ---------- Restore Stamina Popup in Ninja Road ----------
                        if current_map == 0:
                            nr_refill_res = self.handle_stamina_popup(gray, "Ninja Road")
                            if nr_refill_res == "ACTIVE":
                                _cancel_run_timer()
                                continue
                            elif nr_refill_res == "REFILLED":
                                _cancel_run_timer()
                                nr_stamina_cooldown_until = 0.0
                                continue
                            elif nr_refill_res == "DECLINED":
                                _cancel_run_timer()
                                if self.stop_after_current:
                                    break
                                use_long_rest = (self.depletion_fallback == "LONG_REST") or bool(self.humanizer.get("low_stamina_rest", False))
                                if use_long_rest:
                                    r_min = int(self.humanizer.get("rest_min_m", 180))
                                    r_max = max(r_min, int(self.humanizer.get("rest_max_m", 200)))
                                    relaunched = self._enter_safety_break(
                                        random.uniform(r_min * 60.0, r_max * 60.0),
                                        "Low Stamina Rest",
                                    )
                                    nr_stamina_cooldown_until = 0.0
                                    if relaunched:
                                        mode = "SWITCH_TO_NR"
                                    continue
                                nr_stamina_cooldown_until = time.time() + nr_cooldown_duration
                                resume = time.strftime("%H:%M:%S", time.localtime(nr_stamina_cooldown_until))
                                self.log(f"[NR Stamina] Cooldown until {resume}.")
                                if pc_is_ready:
                                    mode = "SWITCH_TO_PC"
                                continue
                            if self.dismiss_special_reward_popup(gray, "Ninja Road", strict_title=True):
                                self._human_sleep(0.55)
                                acted = True
                                continue
                            if self.dismiss_level_up_popup(gray, "Ninja Road"):
                                self.note_transition("Dismiss Ninja Road Level Up (OK)", gray)
                                self._human_sleep(0.30)
                                continue

                        # ---------- Fast Post-NR Results Animation Skipper ----------
                        if current_map == 0 and not nr_retreating:
                            on_nr_results = self.is_visible(gray, "templates/story_results_header.png", 0.80, optional=True)
                            if (
                                on_nr_results
                                and not self.is_visible(gray, "templates/next_btn.png", 0.76, optional=True)
                                and not self.is_visible(gray, "templates/challenge_btn.png", 0.78, optional=True)
                                and not self.is_visible(gray, "templates/depart_btn.png", 0.78, optional=True)
                                and not self.is_visible(gray, "templates/ramen_start_mission.png", 0.72, optional=True)
                                and not self.is_visible(gray, "templates/nav_villages_btn.png", 0.76, optional=True)
                                and not self.is_visible(gray, "templates/nav_back_btn.png", 0.80, optional=True)
                            ):
                                now_skip = time.monotonic()
                                if (
                                    now_skip - self.last_action_at["nr_results_skip"] >= 0.32
                                    and now_skip - last_nr_next_at >= 0.70
                                ):
                                    self.safe_click(400, 240, "Skip Ninja Road Results Animation", jitter_x=130, jitter_y=55)
                                    self.last_action_at["nr_results_skip"] = now_skip
                                    acted = True
                                    self._human_sleep(0.18)
                                    continue

                        # ---------- Planned Retreat Execution ----------
                        if nr_retreating:
                            def _record_and_finish_retreat():
                                nonlocal current_map, last_logged_map, map_just_detected, nr_retreating, nr_retreat_tapped, post_retreat_cleanup, nr_results_flow, nr_ready_stage_locked, nr_ready_tapped_at, nr_battle_frames_since_ready, active_nr_team, nr_run_logged
                                _finish_run_timer("clear")
                                cleared = max(1, current_map - 1)
                                self.stats["nr_retreats"] += 1
                                self.stats["all_run_final_stages"].append(cleared)
                                self.log(f"[Stats] Retreated on Map {current_map}/20 ({cleared} map(s) cleared).")
                                _award_nr_fp(cleared, is_retreat=True)
                                nr_run_active = False
                                nr_run_logged = False
                                nr_results_flow = True
                                active_nr_team = 1
                                current_map = 0
                                last_logged_map = 0
                                map_just_detected = False
                                nr_ready_stage_locked = False
                                nr_ready_tapped_at = 0.0
                                nr_battle_frames_since_ready = 0
                                nr_retreating = False
                                nr_retreat_tapped = False
                                post_retreat_cleanup = True
                                self.update_ui()

                            if self.find_and_tap(
                                gray, "templates/nr_retreat_yes.png", 0.80,
                                "Confirm Planned Retreat (Yes.)", optional=True,
                            ) or self.find_and_tap(
                                gray, "templates/stamina_yes.png", 0.80,
                                "Confirm Planned Retreat (Yes.)", optional=True,
                            ):
                                self.note_transition("Confirm Planned Retreat (Yes.)", gray)
                                _record_and_finish_retreat()
                                self._human_sleep(0.45)
                                continue

                            no_match = self.match_template(gray, "templates/stamina_no.png", optional=True)
                            if no_match is not None and no_match[0] >= 0.72:
                                _, (nx, ny), nw, nh = no_match
                                if ny < 740:
                                    yes_x = gray.shape[1] - (nx + nw // 2)
                                    yes_y = ny + nh // 2
                                    if self.safe_click(yes_x, yes_y, "Confirm Planned Retreat (Yes.)", jitter_x=36, jitter_y=14):
                                        self.note_transition("Confirm Planned Retreat (Yes.)", gray)
                                        _record_and_finish_retreat()
                                        self._human_sleep(0.45)
                                        continue

                            ready_visible = self.is_visible(gray, "templates/ready_btn.png", 0.80)
                            if nr_retreat_tapped and not ready_visible and (time.monotonic() - nr_retreat_tapped_at) >= 0.80:
                                if (
                                    self.is_visible(gray, "templates/challenge_btn.png", 0.78)
                                    or self.is_visible(gray, "templates/ramen_start_mission.png", 0.72)
                                ):
                                    nr_retreating = False
                                    nr_retreat_tapped = False
                                    post_retreat_cleanup = False
                                    current_map = 0
                                    last_logged_map = 0
                                    map_just_detected = False
                                else:
                                    if self.safe_click(452, 638, "Confirm Planned Retreat (Yes.)", jitter_x=36, jitter_y=14):
                                        self.note_transition("Confirm Planned Retreat (Yes.)", gray)
                                        _record_and_finish_retreat()
                                        self._human_sleep(0.45)
                                        continue

                            ready_match = self.match_template(gray, "templates/ready_btn.png")
                            if ready_match is not None and ready_match[0] >= 0.85:
                                if not nr_retreat_tapped or (time.monotonic() - nr_retreat_tapped_at) >= 1.6:
                                    if not (
                                        self.find_and_tap(
                                            gray, "templates/nr_premap_retreat_btn.png", 0.78,
                                            f"Planned Retreat on Map {current_map}/20", optional=True,
                                        )
                                        or self.find_and_tap(
                                            gray, "templates/nr_retreat_btn.png", 0.80,
                                            f"Planned Retreat on Map {current_map}/20", optional=True,
                                        )
                                    ):
                                        _, (rx, ry), rw, rh = ready_match
                                        retreat_x = gray.shape[1] - (rx + rw // 2)
                                        retreat_y = ry + rh // 2
                                        self.safe_click(
                                            retreat_x, retreat_y,
                                            f"Planned Retreat on Map {current_map}/20",
                                        )
                                    self.note_transition("Tap Retreat Button", gray)
                                    _finish_run_timer("clear")
                                    nr_retreat_tapped = True
                                    nr_retreat_tapped_at = time.monotonic()
                                    self._human_sleep(0.40)
                                    continue

                        # ---------- Auto-Switch Team When Team 1/2 Wipes (Ready!! is greyed out) ----------
                        if (
                            not nr_retreating
                            and not nr_results_flow
                            and not post_retreat_cleanup
                            and not self.is_visible(gray, "templates/no_teams_ok.png", 0.85, optional=True)
                        ):
                            _rdy_sw = self._match_nr_ready_or_fallback(gray, 0.74)
                            if (
                                _rdy_sw is not None
                                and _rdy_sw[0] >= 0.74
                                and not self._is_ready_btn_enabled(_rdy_sw, gray)
                            ):
                                if nr_team_switch_attempts < 3:
                                    if nr_team_switch_attempts == 0:
                                        self.log(f"[Ninja Road] Team wiped on Map {current_map or 1}/20 — switching to next team...")
                                    nr_wiped_teams.add(active_nr_team)
                                    self.safe_click(697, 1037, f"Switch Ninja Road Team ({nr_team_switch_attempts + 1}/3)", jitter_x=8, jitter_y=18)
                                    active_nr_team = (active_nr_team % 3) + 1
                                    nr_team_switch_attempts += 1
                                    nr_ready_stage_locked = False
                                    map_just_detected = True
                                    self._human_sleep(0.65)
                                    continue

                        # ---------- Per-Map Strategy Toggles (Ninjutsu / Secret) ----------
                        if nr_strat_map and not nr_retreating and not nr_results_flow and not post_retreat_cleanup:
                            if time.monotonic() - nr_strat_started > (22.0 + nr_strat_delay_sec) or nr_strat_taps >= 6:
                                self.log(f"[NR Strategy] Map {nr_strat_map}: could not confirm toggles; skipping.")
                                nr_strat_map = 0
                            else:
                                rules = self.nr_strategy.get(nr_strat_map, {})
                                states = self._read_nr_toggle_states(gray)
                                hud_vis = (states["ninjutsu"][1] is not None or states["secret"][1] is not None)
                                if hud_vis and nr_strat_hud_first_seen <= 0.0:
                                    nr_strat_hud_first_seen = time.monotonic()
                                delay_anchor = (
                                    nr_strat_hud_first_seen
                                    if nr_strat_hud_first_seen > 0.0
                                    else ((nr_ready_tapped_at + 0.55) if nr_ready_tapped_at > 0.0 else nr_strat_started)
                                )
                                if nr_strat_delay_sec <= 0.0 or (time.monotonic() - delay_anchor) >= nr_strat_delay_sec:
                                    to_tap = []
                                    all_ok = True
                                    any_rule = False
                                    for key, nice in (("ninjutsu", "Ninjutsu"), ("secret", "Secret")):
                                        want = rules.get(key, "Keep")
                                        if want not in ("ON", "OFF"):
                                            continue
                                        any_rule = True
                                        cur, pt = states.get(key, (None, None))
                                        if cur is None or pt is None:
                                            all_ok = False
                                        elif cur != want:
                                            all_ok = False
                                            to_tap.append((pt[0], pt[1], nice, want))
                                    if to_tap:
                                        for idx, (tx, ty, nice, want) in enumerate(to_tap):
                                            self.safe_click(tx, ty, f"NR Strategy Map {nr_strat_map} - {nice} -> {want}")
                                            nr_strat_taps += 1
                                            if idx < len(to_tap) - 1:
                                                time.sleep(0.04)
                                        self._human_sleep(0.12)
                                        continue
                                    if any_rule and all_ok:
                                        parts = []
                                        if rules.get("ninjutsu", "Keep") in ("ON", "OFF"):
                                            parts.append(f"Ninjutsu {rules['ninjutsu']}")
                                        if rules.get("secret", "Keep") in ("ON", "OFF"):
                                            parts.append(f"Secret {rules['secret']}")
                                        self.log(f"[NR Strategy] Map {nr_strat_map}: {' / '.join(parts)} confirmed.")
                                        nr_strat_map = 0

                        # ---------- Standard Ninja Road Loop ----------
                        if not nr_retreating:
                            retreat_no_match = self.match_template(gray, "templates/stamina_no.png", optional=True)
                            if retreat_no_match is not None and retreat_no_match[0] >= 0.85:
                                _, (_mx, my), _mw, _mh = retreat_no_match
                                if my < 740:
                                    if self.find_and_tap(
                                        gray, "templates/stamina_no.png", 0.85,
                                        "Dismiss Retreat Dialog (No)", optional=True,
                                    ):
                                        self.note_transition("Dismiss Retreat Dialog (No)", gray)
                                        self._human_sleep(1.75)
                                        continue

                        for path, label, threshold in NINJA_ROAD_ACTIONS:
                            if (
                                "Start Ninja Road Run" in label
                                and pc_is_ready
                                and not self.stop_after_current
                                and self.is_visible(gray, path, threshold)
                            ):
                                self.log("[Mode Switch] Phantom Castle stamina ready.")
                                _cancel_run_timer()
                                self.pc_main_menu_reached = False
                                self.non_menu_streak = 0
                                mode = "SWITCH_TO_PC"
                                acted = True
                                break

                            if (
                                "Start Ninja Road Run" in label
                                and self.auto_friend_summon
                                and nr_fp_bank >= 20000
                                and time.monotonic() >= fs_retry_cooldown_until
                                and not self.stop_after_current
                                and self.is_visible(gray, path, threshold)
                            ):
                                self.log(f"[Friend Summon] {nr_fp_bank:,} FP banked! Going Home -> Present Box to claim FP before Friend Summon...")
                                fs_only_presents = False
                                fs_return_mode = "SWITCH_TO_NR"
                                fs_stage = "GO_HOME_FOR_PRESENTS"
                                fs_entered_at = time.monotonic()
                                fs_last_action_at = 0.0
                                fs_swipe_attempts = 0
                                fs_present_claims = 0
                                fs_done_tapped = False
                                fs_summon_counted = False
                                mode = "FRIEND_SUMMON"
                                acted = True
                                break

                            pre_match = None
                            if "Map Ready!!" in label:
                                ready_res = self._match_nr_ready_or_fallback(gray, threshold)
                                ready_ok = (
                                    ready_res is not None
                                    and ready_res[0] >= threshold
                                    and self._is_ready_btn_enabled(ready_res, gray)
                                )
                                pre_match = ready_res if ready_ok else None
                                if ready_ok:
                                    nr_team_switch_attempts = 0
                                    if nr_ready_stage_locked:
                                        if (time.monotonic() - nr_ready_tapped_at) < 0.90:
                                            pre_match = None
                                            continue
                                    else:
                                        if not nr_scanned_this_frame:
                                            hi_stage, hi_score = self.detect_nr_map_number(
                                                gray,
                                                return_score=True,
                                                is_home=is_home_now,
                                                hint_stage=(min(20, current_map + 1) if current_map > 0 else None),
                                                skip_guards=True,
                                            )
                                            last_nr_map_scan_at = time.monotonic()
                                            nr_scanned_this_frame = True
                                        det_stage, det_score = hi_stage, hi_score
                                        if (
                                            det_stage is not None
                                            and det_score >= NR_MAP_OVERRULE_THRESHOLD
                                            and getattr(self, "_last_nr_map_margin", 0.0) >= 0.025
                                        ):
                                            next_stage = det_stage
                                        elif map_just_detected and current_map > 0:
                                            next_stage = current_map
                                        elif current_map == 0:
                                            next_stage = det_stage if det_stage is not None else 1
                                        else:
                                            next_stage = min(20, current_map + 1)

                                        current_map = next_stage
                                        nr_ready_stage_locked = True
                                        nr_battle_frames_since_ready = 0
                                        map_just_detected = False
                                        if current_map != nr_strat_init_map:
                                            nr_strat_init_map = current_map
                                            _arm_nr_toggle_strategy(current_map)

                                        if current_map != last_logged_map:
                                            _log_nr_run_started_once()
                                            self.log(f"--- [Map {current_map}/20] ---")
                                            last_logged_map = current_map

                                        if self.retreat_at_map > 0 and current_map >= self.retreat_at_map:
                                            nr_strat_map = 0
                                            nr_retreating = True
                                            if not (
                                                self.find_and_tap(
                                                    gray, "templates/nr_premap_retreat_btn.png", 0.78,
                                                    f"Planned Retreat on Map {current_map}/20", optional=True,
                                                )
                                                or self.find_and_tap(
                                                    gray, "templates/nr_retreat_btn.png", 0.80,
                                                    f"Planned Retreat on Map {current_map}/20", optional=True,
                                                )
                                            ):
                                                _, (rx, ry), rw, rh = ready_res
                                                retreat_x = gray.shape[1] - (rx + rw // 2)
                                                retreat_y = ry + rh // 2
                                                self.safe_click(
                                                    retreat_x, retreat_y,
                                                    f"Planned Retreat on Map {current_map}/20",
                                                )
                                            self.note_transition("Tap Retreat Button", gray)
                                            _finish_run_timer("clear")
                                            nr_retreat_tapped = True
                                            nr_retreat_tapped_at = time.monotonic()
                                            self._human_sleep(0.40)
                                            acted = True
                                            break

                                        stage_rule = self.nr_strategy.get(current_map, {})
                                        want_team_lbl = stage_rule.get("team", "Keep")
                                        if want_team_lbl in ("Team 1", "Team 2", "Team 3") and selected_mode in ("NINJA_ROAD_ONLY", "DUAL_MODE"):
                                            want_team_idx = int(want_team_lbl.split()[-1])
                                            if want_team_idx in nr_wiped_teams:
                                                if nr_wiped_skip_logged_map != current_map:
                                                    self.log(f"[NR Strategy] Map {current_map}: {want_team_lbl} already wiped — staying on Team {active_nr_team}.")
                                                    nr_wiped_skip_logged_map = current_map
                                            elif want_team_idx != active_nr_team:
                                                active_nr_team, gray = self._switch_nr_team_on_ready(gray, want_team_idx, active_nr_team)
                                                ready_res = self._match_nr_ready_or_fallback(gray, threshold)
                                                if (
                                                    ready_res is None
                                                    or ready_res[0] < threshold
                                                    or not self._is_ready_btn_enabled(ready_res, gray)
                                                ):
                                                    nr_wiped_teams.add(want_team_idx)
                                                    self.log(f"[NR Strategy] Map {current_map}: {want_team_lbl} is wiped/unavailable; falling back to next active team.")
                                                    nr_ready_stage_locked = False
                                                    map_just_detected = True
                                                    pre_match = None
                                                    continue
                                                pre_match = ready_res

                            if "Map Ready!!" in label and pre_match is None:
                                continue
                            if (
                                ("Confirm Depart" in label or "Start Ninja Road Run" in label)
                                and self.is_stamina_popup_visible(gray)
                            ):
                                continue
                            if self.find_and_tap(gray, path, threshold, label, precomputed_match=pre_match):
                                self.note_transition(label, gray)

                                if "Start Ninja Road Run" in label:
                                    if run_timer_started_at <= 0.0:
                                        _start_run_timer()
                                    nr_run_logged = False
                                    active_nr_team = 1
                                    nr_wiped_teams.clear()
                                    nr_wiped_skip_logged_map = 0
                                    nr_team_switch_attempts = 0
                                    nr_strat_map = 0
                                    nr_strat_init_map = 0
                                    nr_run_active = True
                                    nr_results_flow = False
                                    current_map = 0
                                    last_logged_map = 0
                                    map_just_detected = False
                                    nr_ready_stage_locked = False
                                    nr_ready_tapped_at = 0.0
                                    nr_battle_frames_since_ready = 0
                                    nr_retreating = False
                                    nr_retreat_tapped = False
                                    post_retreat_cleanup = False
                                elif "Confirm Depart" in label:
                                    if run_timer_started_at <= 0.0:
                                        _start_run_timer()
                                    nr_run_logged = False
                                    active_nr_team = 1
                                    nr_wiped_teams.clear()
                                    nr_wiped_skip_logged_map = 0
                                    nr_strat_map = 0
                                    nr_strat_init_map = 0
                                    nr_run_active = True
                                    nr_results_flow = False
                                    current_map = 0
                                    last_logged_map = 0
                                    map_just_detected = False
                                    nr_ready_stage_locked = False
                                    nr_ready_tapped_at = 0.0
                                    nr_battle_frames_since_ready = 0
                                    nr_retreating = False
                                    nr_retreat_tapped = False
                                    post_retreat_cleanup = False
                                elif "Map Ready!!" in label:
                                    nr_run_active = True
                                    nr_results_flow = False
                                    nr_ready_tapped_at = time.monotonic()
                                    self.stats["total_nr_maps"] += 1
                                elif "Mission Complete Banner" in label:
                                    nr_strat_map = 0
                                    nr_strat_init_map = 0
                                    active_nr_team = 1
                                    nr_wiped_teams.clear()
                                    nr_wiped_skip_logged_map = 0
                                    if not post_retreat_cleanup and nr_run_active and not nr_results_flow:
                                        _finish_run_timer("clear")
                                        self.stats["nr_completed"] += 1
                                        self.stats["all_run_final_stages"].append(20)
                                        _award_nr_fp(20)
                                    nr_run_active = False
                                    nr_run_logged = False
                                    nr_results_flow = True
                                    post_retreat_cleanup = False
                                    current_map = 0
                                    last_logged_map = 0
                                    map_just_detected = False
                                    nr_ready_stage_locked = False
                                    nr_ready_tapped_at = 0.0
                                    nr_battle_frames_since_ready = 0
                                elif "Team Wiped" in label:
                                    nr_team_switch_attempts = 0
                                    nr_strat_map = 0
                                    nr_strat_init_map = 0
                                    active_nr_team = 1
                                    nr_wiped_teams.clear()
                                    nr_wiped_skip_logged_map = 0
                                    if not post_retreat_cleanup and nr_run_active and not nr_results_flow:
                                        _finish_run_timer("wipe")
                                        stage = current_map if current_map > 0 else 1
                                        cleared = max(0, stage - 1)
                                        self.stats["nr_wipes"] += 1
                                        self.stats["wipe_stages"].append(stage)
                                        self.stats["all_run_final_stages"].append(cleared)
                                        self.log(f"[Stats] Run ended on Map {stage}/20 ({cleared} map(s) cleared).")
                                        _award_nr_fp(stage)
                                    nr_run_active = False
                                    nr_run_logged = False
                                    nr_results_flow = True
                                    post_retreat_cleanup = False
                                    current_map = 0
                                    last_logged_map = 0
                                    map_just_detected = False
                                    nr_ready_stage_locked = False
                                    nr_ready_tapped_at = 0.0
                                    nr_battle_frames_since_ready = 0
                                elif "Post-Battle Next" in label:
                                    last_nr_next_at = time.monotonic()
                                    nr_strat_map = 0
                                    nr_strat_init_map = 0
                                    active_nr_team = 1
                                    nr_wiped_teams.clear()
                                    nr_wiped_skip_logged_map = 0
                                    if nr_run_active and not post_retreat_cleanup and not nr_results_flow:
                                        _finish_run_timer("clear" if current_map >= 20 else "wipe")
                                        if current_map >= 20:
                                            self.stats["nr_completed"] += 1
                                            self.stats["all_run_final_stages"].append(20)
                                            self.log("[Stats] Ninja Road full clear (20/20) recorded via Post-Battle Next.")
                                            _award_nr_fp(20)
                                        else:
                                            stage = current_map if current_map > 0 else 1
                                            cleared = max(0, stage - 1)
                                            self.stats["nr_wipes"] += 1
                                            self.stats["wipe_stages"].append(stage)
                                            self.stats["all_run_final_stages"].append(cleared)
                                            self.log(f"[Stats] Ninja Road run ended on Map {stage}/20 ({cleared} map(s) cleared, via Post-Battle Next).")
                                            _award_nr_fp(stage)
                                    nr_run_active = False
                                    nr_run_logged = False
                                    nr_results_flow = True
                                    post_retreat_cleanup = False
                                    current_map = 0
                                    last_logged_map = 0
                                    map_just_detected = False
                                    nr_ready_stage_locked = False
                                    nr_ready_tapped_at = 0.0
                                    nr_battle_frames_since_ready = 0

                                self.update_ui()
                                acted = True
                                if 'Map Ready!!' in label:
                                    if nr_strat_map and nr_strat_delay_sec <= 0.0:
                                        burst_end = time.monotonic() + 3.2
                                        rules = self.nr_strategy.get(nr_strat_map, {})
                                        while not self.stop_now and not self.paused and time.monotonic() < burst_end and nr_strat_taps < 6:
                                            time.sleep(0.02)
                                            try:
                                                b_gray = self.get_gray_screenshot()
                                            except Exception:
                                                break
                                            states = self._read_nr_toggle_states(b_gray)
                                            to_tap = []
                                            all_ok = True
                                            any_rule = False
                                            for key, nice in (("ninjutsu", "Ninjutsu"), ("secret", "Secret")):
                                                want = rules.get(key, "Keep")
                                                if want not in ("ON", "OFF"):
                                                    continue
                                                any_rule = True
                                                cur, pt = states.get(key, (None, None))
                                                if cur is None or pt is None:
                                                    all_ok = False
                                                elif cur != want:
                                                    all_ok = False
                                                    to_tap.append((pt[0], pt[1], nice, want))
                                            if to_tap:
                                                for idx, (tx, ty, nice, want) in enumerate(to_tap):
                                                    self.safe_click(tx, ty, f"NR Strategy Map {nr_strat_map} - {nice} -> {want}")
                                                    nr_strat_taps += 1
                                                    if idx < len(to_tap) - 1:
                                                        time.sleep(0.04)
                                                time.sleep(0.12)
                                                continue
                                            if any_rule and all_ok:
                                                parts = []
                                                if rules.get("ninjutsu", "Keep") in ("ON", "OFF"):
                                                    parts.append(f"Ninjutsu {rules['ninjutsu']}")
                                                if rules.get("secret", "Keep") in ("ON", "OFF"):
                                                    parts.append(f"Secret {rules['secret']}")
                                                self.log(f"[NR Strategy] Map {nr_strat_map}: {' / '.join(parts)} confirmed.")
                                                nr_strat_map = 0
                                                break
                                    elif nr_strat_map:
                                        time.sleep(0.08)
                                    else:
                                        self._human_sleep(0.12)
                                elif "Enable Auto-Battle" in label:
                                    self._human_sleep(0.15)
                                elif "Post-Battle Next" in label:
                                    self._human_sleep(0.28)
                                elif "Start Ninja Road Run" in label or "Confirm Depart" in label:
                                    self._human_sleep(0.60)
                                else:
                                    self._human_sleep(0.32)
                                break

                        if (
                            acted
                            or current_map > 0
                            or nr_retreating
                            or time.time() < nr_stamina_cooldown_until
                            or self.stop_after_current
                        ):
                            nr_unfamiliar_menu_since = 0.0
                        else:
                            has_bottom_nav = (
                                self.is_visible(gray, "templates/nav_villages_btn.png", 0.76, optional=True)
                                or self.is_visible(gray, "templates/nav_back_btn.png", 0.80, optional=True)
                            )
                            is_known_nr_menu = (
                                self.is_visible(gray, "templates/challenge_btn.png", 0.78, optional=True)
                                or self.is_visible(gray, "templates/depart_btn.png", 0.78, optional=True)
                                or self.is_visible(gray, "templates/ramen_start_mission.png", 0.72, optional=True)
                                or self.is_visible(gray, "templates/next_btn.png", 0.76, optional=True)
                                or self.is_visible(gray, "templates/story_results_header.png", 0.80, optional=True)
                                or self.is_visible(gray, "templates/restore_stamina_header.png", 0.72, optional=True)
                            )
                            if has_bottom_nav and not is_known_nr_menu:
                                if nr_unfamiliar_menu_since <= 0.0:
                                    nr_unfamiliar_menu_since = time.monotonic()
                                elif time.monotonic() - nr_unfamiliar_menu_since >= 10.0:
                                    _cancel_run_timer()
                                    nr_results_flow = False
                                    post_retreat_cleanup = False
                                    nr_unfamiliar_menu_since = 0.0
                                    if self.is_on_main_menu(gray):
                                        self.log("[Ninja Road Recovery] Detected Main Menu while in Ninja Road mode; re-entering Ninja Road.")
                                        self.leaving_pc = False
                                        self.returning_from_pc = False
                                        self.non_menu_streak = 0
                                        mode = "SWITCH_TO_NR"
                                    else:
                                        self.log("[Ninja Road Recovery] Unrecognized menu/sub-screen detected for 10s; returning to Main Menu (Villages) to re-enter Ninja Road.")
                                        (
                                            self.find_and_tap(gray, "templates/nav_villages_btn.png", 0.76, "NR Recovery - Return to Main Menu (Villages)", optional=True)
                                            or self.find_and_tap(gray, "templates/nav_back_btn.png", 0.80, "NR Recovery - Return to Main Menu (Back)", optional=True)
                                        )
                                        self.leaving_pc = True
                                        self.returning_from_pc = True
                                        self.non_menu_streak = 0
                                        mode = "SWITCH_TO_NR"
                                        self._human_sleep(0.6)
                                    continue
                            else:
                                nr_unfamiliar_menu_since = 0.0

                        if self.stop_after_current and time.time() < nr_stamina_cooldown_until:
                            break

                    # =========== NINJA ROAD -> PHANTOM CASTLE ===========
                    elif mode == "SWITCH_TO_PC":
                        if pc_night_active:
                            retry_at = time.strftime("%H:%M:%S", time.localtime(pc_night_resume))
                            self.log(f"[Phantom Castle] Night pause active — resting until {retry_at}.")
                            if selected_mode == "PHANTOM_CASTLE_ONLY":
                                pc_retry_until = pc_night_resume
                                mode = "PC_WAIT"
                            else:
                                self.leaving_pc = True
                                self.returning_from_pc = True
                                mode = "SWITCH_TO_NR"
                            acted = True
                        elif not pc_cap_ok:
                            resume_at = time.strftime("%H:%M:%S", time.localtime(pc_cap_resume))
                            self.log(
                                f"[Phantom Castle] Reached {pc_cap_reason}. "
                                f"Next PC window at {resume_at}."
                            )
                            if selected_mode == "PHANTOM_CASTLE_ONLY":
                                pc_retry_until = pc_cap_resume
                                mode = "PC_WAIT"
                            else:
                                self.leaving_pc = True
                                self.returning_from_pc = True
                                mode = "SWITCH_TO_NR"
                            acted = True
                        else:
                            self.update_ui("Navigating to Phantom Castle")
                            mode = self.navigate_to_pc(gray, is_home=is_home_now)
                            acted = True

                    # ===== PHANTOM CASTLE-ONLY STAMINA / LIMIT WAIT =====
                    elif mode == "PC_WAIT":
                        self.update_ui("Waiting for PC Window")
                        if self.stop_after_current:
                            self.log("[F4 Stop] Stopping during Phantom Castle wait.")
                            break
                        remaining = pc_retry_until - time.time()
                        if remaining <= 0:
                            if pc_night_active:
                                pc_retry_until = pc_night_resume
                                retry_at = time.strftime("%H:%M:%S", time.localtime(pc_retry_until))
                                self.log(f"[Phantom Castle] Night pause active — resting until {retry_at}.")
                            else:
                                self.log("[Phantom Castle] Cooldown complete; resuming Phantom Castle.")
                                self.update_ui("Running - Phantom Castle")
                                mode = "SWITCH_TO_PC"
                        else:
                            time.sleep(min(2, remaining))
                        acted = True

                    # ================ PHANTOM CASTLE ====================
                    elif mode == "PHANTOM_CASTLE":
                        self.update_ui("Running - Phantom Castle")
                        if self.home_menu_frames >= 2:
                            self.log("[Navigation] Home screen detected; routing back to Phantom Castle.")
                            pc_state = "IDLE"
                            pc_match_pending_count = False
                            self.pc_main_menu_reached = True
                            mode = "SWITCH_TO_PC"
                            continue

                        if self.dismiss_special_reward_popup(gray, "Phantom Castle", strict_title=True):
                            self._human_sleep(0.55)
                            acted = True
                            continue

                        if self.dismiss_level_up_popup(gray, "Phantom Castle"):
                            self.note_transition("Dismiss Phantom Castle Level Up (OK)", gray)
                            self._human_sleep(0.30)
                            acted = True
                            continue

                        if (
                            pc_state == "STARTING"
                            and (
                                (time.monotonic() - pc_battle_started_at) >= 8.0
                                or self.is_visible(gray, "templates/auto_on.png", 0.82, optional=True)
                            )
                            and not self.is_visible(gray, "templates/pc_opponent.png", 0.85)
                            and not self.is_visible(gray, "templates/pc_start_btn.png", 0.85)
                        ):
                            pc_state = "IN_BATTLE"
                            _commit_pc_match()

                        if pc_state in ("OPPONENT_SELECTED", "LOBBY_CHALLENGED", "STARTING", "IN_BATTLE") and self.is_visible(
                            gray, "templates/pc_victory.png", 0.83
                        ):
                            _commit_pc_match()
                            if selected_mode == "PHANTOM_CASTLE_ONLY":
                                _finish_run_timer("clear")
                            self.stats["pc_victories"] += 1
                            self.stats["pc_battles"] += 1
                            pc_state = "POST_BATTLE"
                            self.log("[Stats] Phantom Castle battle recorded as Victory.")
                            self.update_ui()

                        for path, label, threshold in PHANTOM_CASTLE_ACTIONS:
                            if "PC Runs Limit Popup" in label:
                                is_pre_battle_limit = (
                                    pc_state == "OPPONENT_SELECTED"
                                    or (
                                        pc_state in ("STARTING", "LOBBY_CHALLENGED")
                                        and (time.monotonic() - pc_battle_started_at) < 7.0
                                    )
                                )
                                if not is_pre_battle_limit:
                                    continue

                            if "PC Select Opponent" in label:
                                if not pc_cap_ok:
                                    resume_at = time.strftime("%H:%M:%S", time.localtime(pc_cap_resume))
                                    self.log(
                                        f"[Phantom Castle] Reached {pc_cap_reason}. "
                                        f"Pausing PC until {resume_at}."
                                    )
                                    pc_state = "IDLE"
                                    pc_match_pending_count = False
                                    if selected_mode == "PHANTOM_CASTLE_ONLY":
                                        self.pc_main_menu_reached = False
                                        pc_retry_until = pc_cap_resume
                                        mode = "PC_WAIT"
                                    else:
                                        self.leaving_pc = True
                                        self.returning_from_pc = True
                                        self.non_menu_streak = 0
                                        mode = "SWITCH_TO_NR"
                                    acted = True
                                    break
                                if pc_state in ("IDLE", "POST_BATTLE") and self.is_visible(gray, path, threshold, optional=True):
                                    brk_hit, brk_rel = self._check_boundary_safety_pause()
                                    if brk_rel:
                                        pc_state = "IDLE"
                                        pc_match_pending_count = False
                                        mode = "SWITCH_TO_NR" if selected_mode == "DUAL_MODE" else "SWITCH_TO_PC"
                                        acted = True
                                        break
                                    if brk_hit:
                                        acted = True
                                        break

                            if self.find_and_tap(gray, path, threshold, label):
                                self.note_transition(label, gray)

                                if "PC Select Opponent" in label:
                                    if pc_state in ("STARTING", "IN_BATTLE") and (
                                        time.monotonic() - pc_battle_started_at >= 8.0
                                    ):
                                        _commit_pc_match()
                                        if selected_mode == "PHANTOM_CASTLE_ONLY":
                                            _finish_run_timer("wipe")
                                        self.stats["pc_losses"] += 1
                                        self.stats["pc_battles"] += 1
                                        self.log("[Stats] Phantom Castle battle recorded as Loss.")
                                    pc_state = "STARTING"
                                    pc_battle_started_at = time.monotonic()
                                    pc_match_pending_count = True
                                    if selected_mode == "PHANTOM_CASTLE_ONLY":
                                        _start_run_timer()

                                elif "PC Start Battle" in label:
                                    if pc_state in ("STARTING", "IN_BATTLE") and (
                                        time.monotonic() - pc_battle_started_at >= 8.0
                                    ):
                                        _commit_pc_match()
                                        if selected_mode == "PHANTOM_CASTLE_ONLY":
                                            _finish_run_timer("wipe")
                                        self.stats["pc_losses"] += 1
                                        self.stats["pc_battles"] += 1
                                        self.log("[Stats] Phantom Castle battle recorded as Loss.")
                                    pc_state = "LOBBY_CHALLENGED"
                                    pc_match_pending_count = False

                                elif "Enable Auto-Battle" in label:
                                    pc_state = "IN_BATTLE"
                                    pc_battle_started_at = time.monotonic()
                                    _commit_pc_match()

                                elif "PC Victory Banner" in label:
                                    if pc_state in ("OPPONENT_SELECTED", "LOBBY_CHALLENGED", "STARTING", "IN_BATTLE"):
                                        _commit_pc_match()
                                        if selected_mode == "PHANTOM_CASTLE_ONLY":
                                            _finish_run_timer("clear")
                                        self.stats["pc_victories"] += 1
                                        self.stats["pc_battles"] += 1
                                        self.log("[Stats] Phantom Castle battle recorded as Victory.")
                                    pc_state = "POST_BATTLE"

                                elif "PC Post-Fight Reward OK" in label or "Post-Battle Next" in label:
                                    if pc_state in ("STARTING", "IN_BATTLE") and (
                                        time.monotonic() - pc_battle_started_at >= 8.0
                                    ):
                                        _commit_pc_match()
                                        if selected_mode == "PHANTOM_CASTLE_ONLY":
                                            _finish_run_timer("wipe")
                                        self.stats["pc_losses"] += 1
                                        self.stats["pc_battles"] += 1
                                        self.log("[Stats] Phantom Castle battle recorded as Loss.")
                                    pc_state = "POST_BATTLE"

                                elif "PC Runs Limit Popup" in label:
                                    for _ in range(2):
                                        self._human_sleep(0.35)
                                        try:
                                            chk_gray = self.get_gray_screenshot()
                                        except Exception:
                                            break
                                        if not self.find_and_tap(
                                            chk_gray, "templates/pc_runs_limit_ok.png", 0.80,
                                            "PC Runs Limit Popup OK (Confirm Close)", optional=True,
                                        ):
                                            break
                                    if selected_mode == "PHANTOM_CASTLE_ONLY":
                                        _cancel_run_timer()
                                    pc_state = "IDLE"
                                    pc_match_pending_count = False
                                    self.stats["pc_cycles"] += 1
                                    cooldown_started = time.time()
                                    self._human_sleep(1.2)

                                    if self.stop_after_current:
                                        self.log("[Phantom Castle] F4 stop requested; session complete.")
                                        mode = "DONE"
                                    elif selected_mode == "PHANTOM_CASTLE_ONLY":
                                        last_pc_run_time = cooldown_started
                                        self.save_last_pc_time(last_pc_run_time)
                                        self.pc_main_menu_reached = False
                                        pc_next_wait_sec = self._pick_next_pc_wait_sec()
                                        next_pc_epoch = max(cooldown_started + pc_next_wait_sec, pc_cap_resume)
                                        _np_on, _np_res = self._is_pc_night_pause_active(next_pc_epoch)
                                        if _np_on:
                                            next_pc_epoch = max(next_pc_epoch, _np_res)
                                        pc_retry_until = next_pc_epoch
                                        retry_at = time.strftime("%H:%M:%S", time.localtime(pc_retry_until))
                                        self.log(
                                            "[Phantom Castle] Server battle-limit popup dismissed. "
                                            f"Waiting until {retry_at}."
                                        )
                                        mode = "PC_WAIT"
                                    else:
                                        last_pc_run_time = cooldown_started
                                        self.save_last_pc_time(last_pc_run_time)
                                        pc_next_wait_sec = self._pick_next_pc_wait_sec()
                                        next_pc_epoch = max(last_pc_run_time + pc_next_wait_sec, pc_cap_resume)
                                        _np_on, _np_res = self._is_pc_night_pause_active(next_pc_epoch)
                                        if _np_on:
                                            next_pc_epoch = max(next_pc_epoch, _np_res)
                                        pc_retry_until = next_pc_epoch
                                        next_pc = time.strftime("%H:%M:%S", time.localtime(next_pc_epoch))
                                        self.log(
                                            "[Phantom Castle] Server battle-limit popup dismissed. "
                                            f"Returning to Ninja Road; PC retry available at {next_pc}."
                                        )
                                        self.leaving_pc = True
                                        self.returning_from_pc = True
                                        self.non_menu_streak = 0
                                        mode = "SWITCH_TO_NR"

                                elif "PC Out of Stamina" in label:
                                    for _ in range(3):
                                        self._human_sleep(0.35)
                                        try:
                                            chk_gray = self.get_gray_screenshot()
                                        except Exception:
                                            break
                                        if not (
                                            self.find_and_tap(
                                                chk_gray, "templates/stamina_no.png", 0.78,
                                                "PC Out of Stamina - Decline Refill (Confirm Close)", optional=True,
                                            )
                                            or self.find_and_tap(
                                                chk_gray, "templates/ramen_stamina_no.png", 0.78,
                                                "PC Out of Stamina - Decline Refill (Confirm Close)", optional=True,
                                            )
                                        ):
                                            break
                                    if selected_mode == "PHANTOM_CASTLE_ONLY":
                                        _cancel_run_timer()
                                    pc_state = "IDLE"
                                    pc_match_pending_count = False
                                    self.stats["pc_cycles"] += 1
                                    last_pc_run_time = time.time()
                                    self.save_last_pc_time(last_pc_run_time)

                                    if self.stop_after_current:
                                        self.log("[Phantom Castle] F4 stop requested; session complete.")
                                        mode = "DONE"
                                    else:
                                        pc_next_wait_sec = self._pick_next_pc_wait_sec()
                                        next_pc_epoch = max(last_pc_run_time + pc_next_wait_sec, pc_cap_resume)
                                        _np_on, _np_res = self._is_pc_night_pause_active(next_pc_epoch)
                                        if _np_on:
                                            next_pc_epoch = max(next_pc_epoch, _np_res)
                                        if selected_mode == "PHANTOM_CASTLE_ONLY":
                                            self.pc_main_menu_reached = False
                                            pc_retry_until = next_pc_epoch
                                            retry_at = time.strftime("%H:%M:%S", time.localtime(pc_retry_until))
                                            self.log(
                                                "[Phantom Castle] No stamina remaining. "
                                                f"Waiting until {retry_at} (~{int(round(pc_next_wait_sec / 60))}m)."
                                            )
                                            mode = "PC_WAIT"
                                        else:
                                            pc_retry_until = next_pc_epoch
                                            next_pc = time.strftime("%H:%M:%S", time.localtime(next_pc_epoch))
                                            self.log(
                                                f"[Mode Switch] PC stamina spent; "
                                                f"returning to Ninja Road until {next_pc} (~{int(round(pc_next_wait_sec / 60))}m)."
                                            )
                                            self.leaving_pc = True
                                            self.returning_from_pc = True
                                            self.non_menu_streak = 0
                                            mode = "SWITCH_TO_NR"

                                self.update_ui()
                                acted = True
                                if 'Map Ready!!' in label:
                                    self._human_sleep(0.27)
                                elif "PC Select Opponent" in label or "PC Start Battle" in label:
                                    self._human_sleep(0.55)
                                else:
                                    self._human_sleep(0.30)
                                break

                        if mode == "DONE":
                            break

                    # ========== TRIAL & STANDARD MISSION NAVIGATION ========
                    elif mode == "MISSION_NAVIGATE_TRIAL":
                        self.update_ui("Navigating to Trial Mission")
                        cur_bgr = self._get_last_bgr_720(gray)
                        helper_here, _ = self.is_helper_select_screen(gray)
                        if (
                            helper_here
                            or self.is_visible(gray, "templates/ramen_start_mission.png", 0.72)
                            or self.is_visible(gray, "templates/select_team_header.png", 0.78, optional=True)
                        ):
                            mode = "MISSION_START"
                        elif (
                            self.is_visible(gray, "templates/story_play_style_header.png", 0.75, optional=True)
                            or self.is_visible(gray, "templates/story_solo_mission_btn.png", 0.72, optional=True)
                            or self.is_visible(gray, "templates/ramen_solo_mission.png", 0.74, optional=True)
                        ):
                            if not (
                                self.find_and_tap(gray, "templates/ramen_solo_mission.png", 0.72, "Trial Mission - Solo Mission", optional=True)
                                or self.find_and_tap(gray, "templates/story_solo_mission_btn.png", 0.72, "Trial Mission - Solo Mission", optional=True)
                            ):
                                self.safe_click(200, 675, "Trial Mission - Solo Mission (Fallback)", jitter_x=62, jitter_y=18)
                            self.note_transition("Select Solo Mission", gray)
                            self._nav_unknown_streak = 0
                            self._human_sleep(2.4)
                        elif self.is_visible(gray, "templates/trial_header.png", 0.78, optional=True):
                            m_rank_a = self.match_template(gray, "templates/rank_tier_a.png", optional=True)
                            m_rank_b = self.match_template(gray, "templates/rank_tier_b.png", optional=True)
                            on_trial_diff = (
                                (m_rank_a is not None and m_rank_a[0] >= 0.76)
                                or (m_rank_b is not None and m_rank_b[0] >= 0.76)
                            )
                            if on_trial_diff:
                                target_rank = self._reentry_rank or self.mission_difficulty or "A"
                                chosen_m = m_rank_b if target_rank == "B" else m_rank_a
                                if chosen_m is not None and chosen_m[0] >= 0.76:
                                    tx = chosen_m[1][0] + chosen_m[2] // 2 + 180
                                    ty = chosen_m[1][1] + chosen_m[3] // 2
                                    self.safe_list_tap(min(560, tx), ty, f"Select Trial Difficulty ({target_rank})", jitter_x=75, jitter_y=14)
                                else:
                                    fb_y = 765 if target_rank == "B" else 560
                                    self.safe_list_tap(360, fb_y, f"Select Trial Difficulty ({target_rank} Fallback)", jitter_x=75, jitter_y=14)
                                self.note_transition(f"Select Trial Difficulty ({target_rank})", gray)
                                self._human_sleep(1.8)
                            else:
                                target_elem = self._resolve_trial_element()
                                if not target_elem:
                                    self.log("⚠️ [Trial Navigation] Could not identify which Trial Element to enter; select it manually or pick Element in UI and resume.")
                                    self.paused = True
                                    self.update_ui("Paused - Select Trial Element")
                                else:
                                    elem_tpl = TRIAL_ELEMENT_TEMPLATES.get(target_elem, "")
                                    elem_m = self.match_template_bgr(cur_bgr, elem_tpl, optional=True) if elem_tpl else None
                                    if elem_m is not None and elem_m[0] >= 0.80:
                                        _, (ex, ey), ew, eh = elem_m
                                        self.safe_list_tap(ex + ew // 2, ey + eh // 2, f"Select Trial Element ({target_elem})", jitter_x=55, jitter_y=14)
                                        self.note_transition(f"Select Trial Element ({target_elem})", gray)
                                        self._nav_scroll_count = 0
                                        self._human_sleep(1.8)
                                    else:
                                        if self._nav_scroll_count < 3:
                                            self.safe_swipe(360, 820, 360, 520, duration=0.45, label="Scroll Trial Elements Down")
                                            self._nav_scroll_count += 1
                                        elif self._nav_scroll_count < 6:
                                            self.safe_swipe(360, 520, 360, 820, duration=0.45, label="Scroll Trial Elements Up")
                                            self._nav_scroll_count += 1
                                        else:
                                            self._nav_scroll_count = 0
                                            self.log(f"⚠️ [Trial Navigation] Trial Element ({target_elem}) not found after scrolling; retrying.")
                                        self._human_sleep(1.2)
                        elif self.is_visible(gray, "templates/em_header.png", 0.78, optional=True):
                            self.safe_click(648, 210, "Switch Emergency -> Trial Mission", jitter_x=20, jitter_y=12)
                            self.note_transition("Switch Emergency -> Trial Mission", gray)
                            self._human_sleep(1.6)
                        elif self.find_and_tap(
                            gray, "templates/menu_trial_btn.png", 0.78,
                            "Open Trial Mission", optional=True,
                        ):
                            self.note_transition("Open Trial Mission", gray)
                            self.carousel_rotations = 0
                            self._carousel_sweep_dir = None
                            self._nav_scroll_count = 0
                            self._human_sleep(2.0)
                        elif is_home_now:
                            self.rotate_carousel(gray, target="TRIAL")
                            self._human_sleep(0.25)
                        elif self._dismiss_blocking_nav_modal(gray, "Trial Navigation"):
                            self._nav_unknown_streak = 0
                            self._human_sleep(0.8)
                        elif getattr(self, "_nav_unknown_streak", 0) < 2:
                            self._nav_unknown_streak = getattr(self, "_nav_unknown_streak", 0) + 1
                            self._human_sleep(0.8)
                        elif (
                            self.find_and_tap(gray, "templates/nav_villages_btn.png", 0.76, "Return to Villages (Home)", optional=True)
                            or self.find_and_tap(gray, "templates/nav_back_btn.png", 0.80, "Back to Main Menu", optional=True)
                        ):
                            self._nav_unknown_streak = 0
                            self.note_transition("Back toward Main Menu", gray)
                            self._human_sleep(1.0)
                        else:
                            mode = _detect_any_mission_state(gray, default_state="MISSION_NAVIGATE_TRIAL")
                        acted = True

                    elif mode == "MISSION_NAVIGATE_EMERGENCY":
                        self.update_ui(f"Navigating to {mission_label}")
                        cur_bgr = self._get_last_bgr_720(gray)
                        helper_here, _ = self.is_helper_select_screen(gray)
                        if (
                            helper_here
                            or self.is_visible(gray, "templates/ramen_start_mission.png", 0.72)
                            or self.is_visible(gray, "templates/select_team_header.png", 0.78, optional=True)
                        ):
                            mode = "MISSION_START"
                        elif (
                            self.is_visible(gray, "templates/story_play_style_header.png", 0.75, optional=True)
                            or self.is_visible(gray, "templates/story_solo_mission_btn.png", 0.72, optional=True)
                            or self.is_visible(gray, "templates/ramen_solo_mission.png", 0.74, optional=True)
                        ):
                            if not (
                                self.find_and_tap(gray, "templates/ramen_solo_mission.png", 0.72, f"{mission_label} - Solo Mission", optional=True)
                                or self.find_and_tap(gray, "templates/story_solo_mission_btn.png", 0.72, f"{mission_label} - Solo Mission", optional=True)
                            ):
                                self.safe_click(200, 675, f"{mission_label} - Solo Mission (Fallback)", jitter_x=62, jitter_y=18)
                            self.note_transition("Select Solo Mission", gray)
                            self._nav_unknown_streak = 0
                            self._human_sleep(2.4)
                        elif self.is_visible(gray, "templates/em_header.png", 0.78, optional=True):
                            active_tab = self._detect_active_em_tab(cur_bgr)
                            if not active_tab:
                                want_tab_cur = (
                                    self._nav_tab_queue[min(self._nav_tab_idx, len(self._nav_tab_queue) - 1)]
                                    if self._nav_tab_queue else ""
                                )
                                if getattr(self, "_nav_peek_active", False):
                                    dm = self._match_difficulty_screen_title(cur_bgr, self._reentry_title, min_score=0.62)
                                    self._nav_peek_active = False
                                    if dm is not None:
                                        self._nav_peek_mode = False
                                        self._nav_peeked_sigs = []
                                        self._nav_peek_attempts = 0
                                        self._nav_peek_need_top_reset = False
                                        if want_tab_cur in EM_TAB_COORDS:
                                            self._reentry_em_tab = want_tab_cur
                                        self._reentry_banner_bgr = None
                                        self._learn_mission_from_screen(cur_bgr, gray, screen="DIFFICULTY")
                                        self.log(
                                            f"[Auto Re-Entry] Matched '{self._reentry_title}' inside opened mission ({dm[1]}) — "
                                            "saved banner snapshot for future re-entry."
                                        )
                                    else:
                                        self._nav_last_list_gray = None
                                        self._nav_diff_scrolled = False
                                        self.safe_click(68, 210, "Back from Mission Peek", jitter_x=20, jitter_y=12)
                                        self.note_transition("Back from Mission Peek", gray)
                                        self._human_sleep(1.5)
                                        acted = True
                                        continue
                                if self._reentry_banner_bgr is None:
                                    self._learn_mission_from_screen(cur_bgr, gray, screen="DIFFICULTY")
                                want_rank = str(self._reentry_rank or self.mission_difficulty or "S").upper()
                                tapped_rank = False
                                if want_rank == "S":
                                    rs = self.match_template(gray, "templates/ramen_tier_s.png", optional=True)
                                    if rs is not None and rs[0] >= 0.76:
                                        self.safe_list_tap(360, rs[1][1] + rs[3] // 2, f"Select {mission_label} Rank (S)", jitter_x=75, jitter_y=14)
                                        tapped_rank = True
                                elif want_rank == "A":
                                    ra = self.match_template(gray, "templates/rank_tier_a.png", optional=True)
                                    if ra is not None and ra[0] >= 0.76:
                                        self.safe_list_tap(360, ra[1][1] + ra[3] // 2, f"Select {mission_label} Rank (A)", jitter_x=75, jitter_y=14)
                                        tapped_rank = True
                                elif want_rank == "B":
                                    rb = self.match_template(gray, "templates/rank_tier_b.png", optional=True)
                                    if rb is not None and rb[0] >= 0.76:
                                        self.safe_list_tap(360, rb[1][1] + rb[3] // 2, f"Select {mission_label} Rank (B)", jitter_x=75, jitter_y=14)
                                        tapped_rank = True
                                if not tapped_rank:
                                    diff_lines = winrt_ocr_lines(cur_bgr, roi=(85, 420, 650, 1110), scale=1.5, timeout=5.0)
                                    for _lx, ly, txt in diff_lines:
                                        m_rk = re.search(r"(?:^|\s|(?<=[a-zA-Z]))[\[\(\|I1l4]?\s*(SS|S|A|B|C)\s*[\]\)\|I1l](?:\s|$)", txt)
                                        if m_rk and m_rk.group(1).upper() == want_rank:
                                            self.safe_list_tap(360, max(460, min(1060, int(ly) + 30)), f"Select {mission_label} Rank ({want_rank})", jitter_x=75, jitter_y=14)
                                            tapped_rank = True
                                            break
                                if tapped_rank:
                                    self._nav_diff_scrolled = False
                                    self.note_transition(f"Select Rank ({want_rank})", gray)
                                    self._human_sleep(1.8)
                                elif not self._nav_diff_scrolled:
                                    self._nav_diff_scrolled = True
                                    self.safe_swipe(360, 860, 360, 500, duration=0.35, label=f"Scroll {mission_label} Difficulties Down")
                                    self._human_sleep(1.1)
                                else:
                                    self._nav_diff_scrolled = False
                                    self.log(f"⚠️ [Navigation] Rank '{want_rank}' not found on Difficulty screen; pausing safely.")
                                    self.paused = True
                                    self.update_ui(f"Paused - Rank {want_rank} Not Found")
                            else:
                                if not self._nav_tab_queue:
                                    sub_u = str(self.mission_subtype or "").upper()
                                    if self._reentry_weekly_key or self._reentry_em_tab == "Weekly" or sub_u in ("RAMEN", "SCROLLS", "RYO", "MAT-R", "MAT-S", "MAT-G"):
                                        self._nav_tab_queue = ["Weekly"]
                                    elif self._reentry_em_tab == "Impact" or sub_u in ("IMPACT", "OP-I"):
                                        self._nav_tab_queue = ["Impact", "Event"]
                                    elif self._reentry_em_tab == "Event" or sub_u in ("EMERGENCY", "OP-E"):
                                        self._nav_tab_queue = ["Event", "Impact"]
                                    else:
                                        self._nav_tab_queue = [active_tab] + [t for t in ("Impact", "Event", "Weekly") if t != active_tab]
                                    self._nav_tab_idx = 0
                                    self._nav_scroll_count = 0
                                    self._nav_last_list_gray = None
                                    self._nav_peek_mode = False
                                    self._nav_peek_active = False
                                    self._nav_peeked_sigs = []
                                    self._nav_peek_attempts = 0
                                    self._nav_peek_need_top_reset = False

                                want_tab = self._nav_tab_queue[min(self._nav_tab_idx, len(self._nav_tab_queue) - 1)]
                                if active_tab != want_tab:
                                    tx, ty = EM_TAB_COORDS[want_tab]
                                    self.safe_click(tx, ty, f"Switch Emergency Tab ({want_tab})", jitter_x=50, jitter_y=14)
                                    self._nav_scroll_count = 0
                                    self._nav_last_list_gray = None
                                    self._nav_peek_mode = False
                                    self._nav_peek_active = False
                                    self._nav_peeked_sigs = []
                                    self._nav_peek_attempts = 0
                                    self._nav_peek_need_top_reset = False
                                    self._human_sleep(1.4)
                                else:
                                    if (
                                        not self._reentry_weekly_key
                                        and self._reentry_banner_bgr is None
                                        and not self._reentry_title
                                    ):
                                        self.log(
                                            "[Navigation] No mission cached yet; open your target mission once "
                                            "or start from Select Helper/Team, then resume."
                                        )
                                        self.paused = True
                                        self.update_ui("Paused - Open Mission First")
                                        acted = True
                                        continue

                                    if self._nav_peek_mode:
                                        vis_banners = self._find_visible_em_banners(cur_bgr)
                                        next_pick = next(
                                            ((cy_b, sig_b) for cy_b, sig_b in vis_banners if not self._is_banner_sig_seen(sig_b, self._nav_peeked_sigs, thresh=0.78)),
                                            None,
                                        )
                                        if next_pick is not None and self._nav_peek_attempts < 18:
                                            cy_b, sig_b = next_pick
                                            self._nav_peeked_sigs.append(sig_b)
                                            self._nav_peek_attempts += 1
                                            self._nav_peek_active = True
                                            self._nav_diff_scrolled = False
                                            self.safe_list_tap(360, cy_b, f"Mission Peek ({want_tab} #{self._nav_peek_attempts})", jitter_x=75, jitter_y=14)
                                            self.note_transition("Mission Peek", gray)
                                            self._human_sleep(1.8)
                                        else:
                                            list_crop = gray[360:1080, 95:340].astype(np.float32)
                                            at_bottom = False
                                            if self._nav_last_list_gray is not None and list_crop.shape == self._nav_last_list_gray.shape:
                                                if float(np.mean(np.abs(list_crop - self._nav_last_list_gray))) < 2.5:
                                                    at_bottom = True
                                            if not at_bottom and self._nav_scroll_count < 16 and self._nav_peek_attempts < 18:
                                                self._nav_last_list_gray = list_crop
                                                self._nav_scroll_count += 1
                                                self.safe_swipe(360, 820, 360, 580, duration=0.48, label=f"Scroll {want_tab} List Down ({self._nav_scroll_count})")
                                                self._human_sleep(1.1)
                                            elif self._nav_peek_need_top_reset and self._nav_peek_attempts < 18:
                                                self._nav_peek_need_top_reset = False
                                                self._nav_scroll_count = 0
                                                self._nav_last_list_gray = None
                                                for _ in range(4):
                                                    if self.stop_now or self.paused:
                                                        break
                                                    self.safe_swipe(360, 540, 360, 920, duration=0.35, label=f"Scroll {want_tab} List Up")
                                                    self._human_sleep(0.55)
                                                self._human_sleep(0.8)
                                            else:
                                                self._nav_tab_idx += 1
                                                self._nav_scroll_count = 0
                                                self._nav_last_list_gray = None
                                                self._nav_peek_mode = False
                                                self._nav_peek_active = False
                                                self._nav_peeked_sigs = []
                                                self._nav_peek_attempts = 0
                                                self._nav_peek_need_top_reset = False
                                                if self._nav_tab_idx >= len(self._nav_tab_queue):
                                                    label_t = self._reentry_title or self._reentry_weekly_key or mission_label
                                                    self.log(
                                                        f"🛑 [Event Expired / Missing] '{label_t}' was not found on Emergency Mission tabs "
                                                        f"({', '.join(self._nav_tab_queue)}). It may have expired while resting — stopping safely."
                                                    )
                                                    mode = "DONE"
                                    else:
                                        tap_pos = None
                                        hit_desc = ""
                                        if self._reentry_weekly_key and self._reentry_weekly_key in WEEKLY_MISSION_CATALOG:
                                            w_tpl = WEEKLY_MISSION_CATALOG[self._reentry_weekly_key]["template"]
                                            wm = self.match_template_bgr(cur_bgr, w_tpl, optional=True)
                                            if wm is not None and wm[0] >= 0.78:
                                                tap_pos = (wm[1][0] + wm[2] // 2, wm[1][1] + wm[3] // 2)
                                                hit_desc = f"Weekly Banner ({self._reentry_weekly_key}, {wm[0]:.2f})"
                                        if tap_pos is None and want_tab == "Weekly":
                                            sub_u = str(self.mission_subtype or "").upper()
                                            cand_wkeys = []
                                            if sub_u in ("RYO", "MAT-G"):
                                                cand_wkeys = ["ryo"]
                                            elif sub_u in ("SCROLLS", "MAT-S"):
                                                cand_wkeys = ["scroll_all", "scroll_heart", "scroll_skill", "scroll_body", "scroll_bravery", "scroll_wisdom"]
                                            elif sub_u in ("RAMEN", "MAT-R"):
                                                cand_wkeys = ["ramen_all", "ramen_heart", "ramen_skill", "ramen_body", "ramen_bravery", "ramen_wisdom"]
                                            for wk in cand_wkeys:
                                                w_tpl = WEEKLY_MISSION_CATALOG[wk]["template"]
                                                wm = self.match_template_bgr(cur_bgr, w_tpl, optional=True)
                                                if wm is not None and wm[0] >= 0.78:
                                                    tap_pos = (wm[1][0] + wm[2] // 2, wm[1][1] + wm[3] // 2)
                                                    hit_desc = f"Weekly Visual ({wk}, {wm[0]:.2f})"
                                                    break
                                        if tap_pos is None and self._reentry_banner_bgr is not None:
                                            bm = self._match_mini_banner_on_list(cur_bgr, self._reentry_banner_bgr, thresh=0.74)
                                            if bm is not None:
                                                tap_pos = (bm[1], bm[2])
                                                hit_desc = f"Mission Banner Snapshot ({bm[0]:.2f})"
                                        if tap_pos is None and self._reentry_title and not self._reentry_weekly_key:
                                            om = self._fuzzy_match_ocr_banner(cur_bgr, self._normalize_ocr_text(self._reentry_title), min_score=0.60)
                                            if om is not None:
                                                tap_pos = (360, max(355, min(1090, om[2])))
                                                hit_desc = f"Mission OCR Title ('{self._reentry_title}', {om[0]:.2f})"

                                        if tap_pos is not None:
                                            self.safe_list_tap(tap_pos[0], tap_pos[1], f"Open {hit_desc}", jitter_x=55, jitter_y=14)
                                            self.note_transition(f"Open {hit_desc}", gray)
                                            self._nav_scroll_count = 0
                                            self._nav_last_list_gray = None
                                            self._nav_diff_scrolled = False
                                            self._nav_peek_mode = False
                                            self._nav_peek_active = False
                                            self._human_sleep(1.8)
                                        else:
                                            list_crop = gray[360:1080, 95:340].astype(np.float32)
                                            at_bottom = False
                                            if self._nav_last_list_gray is not None and list_crop.shape == self._nav_last_list_gray.shape:
                                                if float(np.mean(np.abs(list_crop - self._nav_last_list_gray))) < 2.5:
                                                    at_bottom = True
                                            if not at_bottom and self._nav_scroll_count < 16:
                                                self._nav_last_list_gray = list_crop
                                                self._nav_scroll_count += 1
                                                self.safe_swipe(360, 820, 360, 580, duration=0.48, label=f"Scroll {want_tab} List Down ({self._nav_scroll_count})")
                                                self._human_sleep(1.1)
                                            elif want_tab in ("Event", "Impact") and self._reentry_banner_bgr is None and not self._reentry_weekly_key and self._reentry_title:
                                                self.log(
                                                    f"[Auto Re-Entry] '{self._reentry_title}' not visible on {want_tab} banner titles — "
                                                    "peeking missions to find & cache its banner."
                                                )
                                                self._nav_peek_mode = True
                                                self._nav_peek_active = False
                                                self._nav_peeked_sigs = []
                                                self._nav_peek_attempts = 0
                                                self._nav_peek_need_top_reset = (self._nav_scroll_count > 0)
                                                self._nav_scroll_count = 0
                                                self._nav_last_list_gray = None
                                            else:
                                                self._nav_tab_idx += 1
                                                self._nav_scroll_count = 0
                                                self._nav_last_list_gray = None
                                                if self._nav_tab_idx >= len(self._nav_tab_queue):
                                                    label_t = self._reentry_title or self._reentry_weekly_key or mission_label
                                                    self.log(
                                                        f"🛑 [Event Expired / Missing] '{label_t}' was not found on Emergency Mission tabs "
                                                        f"({', '.join(self._nav_tab_queue)}). It may have expired while resting — stopping safely."
                                                    )
                                                    mode = "DONE"
                        elif self.find_and_tap(
                            gray, "templates/menu_emergency_mission.png", 0.78,
                            "Open Emergency Missions", optional=True,
                        ):
                            self.note_transition("Open Emergency Missions", gray)
                            self.carousel_rotations = 0
                            self._carousel_sweep_dir = None
                            self._nav_scroll_count = 0
                            self._nav_last_list_gray = None
                            self._nav_peek_mode = False
                            self._nav_peek_active = False
                            self._nav_peeked_sigs = []
                            self._nav_peek_attempts = 0
                            self._nav_peek_need_top_reset = False
                            self._human_sleep(2.0)
                        elif is_home_now:
                            self.rotate_carousel(gray, target="EM")
                            self._human_sleep(0.25)
                        elif self._dismiss_blocking_nav_modal(gray, "Emergency Navigation"):
                            self._nav_unknown_streak = 0
                            self._human_sleep(0.8)
                        elif getattr(self, "_nav_unknown_streak", 0) < 2:
                            self._nav_unknown_streak = getattr(self, "_nav_unknown_streak", 0) + 1
                            self._human_sleep(0.8)
                        elif (
                            self.find_and_tap(gray, "templates/nav_villages_btn.png", 0.76, "Return to Villages (Home)", optional=True)
                            or self.find_and_tap(gray, "templates/nav_back_btn.png", 0.80, "Back to Main Menu", optional=True)
                        ):
                            self._nav_unknown_streak = 0
                            self.note_transition("Back toward Main Menu", gray)
                            self._human_sleep(1.0)
                        else:
                            mode = _detect_any_mission_state(gray, default_state="MISSION_NAVIGATE_EMERGENCY")
                        acted = True

                    # ========== STANDARD & TRIAL MISSION LOOP ==============
                    elif mode == "MISSION_START":
                        self.update_ui(f"Running - {mission_label}")
                        if self.stop_after_current:
                            self.log(f"[F4 Stop] {mission_label} stopped before starting another run.")
                            mode = "DONE"
                        elif not mission_run_active and not self.is_stamina_popup_visible(gray) and (brk := self._check_boundary_safety_pause())[0]:
                            if brk[1]:
                                mode = "MISSION_NAVIGATE_TRIAL" if selected_mode == "TRIAL_MISSION_ONLY" else "MISSION_NAVIGATE_EMERGENCY"
                            continue
                        elif is_home_now and self.home_menu_frames >= 2:
                            mode = "MISSION_NAVIGATE_TRIAL" if selected_mode == "TRIAL_MISSION_ONLY" else "MISSION_NAVIGATE_EMERGENCY"
                            continue
                        elif self.is_stamina_popup_visible(gray):
                            mission_auto_enabled = False
                            mode = "MISSION_REFILL_FLOW"
                        elif self.find_and_tap(
                            gray, "templates/modal_close_btn.png", 0.80,
                            "Dismiss Modal / Sync Skill Details (Close)", optional=True
                        ):
                            self.note_transition("Dismiss Modal Popup", gray)
                            self._human_sleep(0.5)
                        elif self.try_select_helper(gray, mission_label):
                            pass
                        elif self.is_visible(gray, "templates/ramen_start_mission.png", 0.72) and (
                            not self._reentry_title_learned and self._learn_mission_from_screen(self._get_last_bgr_720(gray), gray, screen="SELECT_TEAM") and False
                        ):
                            pass
                        elif self.find_and_tap(
                            gray, "templates/ramen_start_mission.png", 0.72, f"Start {mission_label}"
                        ):
                            self.note_transition(f"Start {mission_label}", gray)
                            _start_run_timer()
                            mission_auto_enabled = False
                            mission_run_active = True
                            mode = "MISSION_IN_BATTLE"
                        elif self.is_visible(gray, "templates/select_team_header.png", 0.78, optional=True):
                            if not self._reentry_title_learned:
                                self._learn_mission_from_screen(self._get_last_bgr_720(gray), gray, screen="SELECT_TEAM")
                            self.log(f"[{mission_label}] Select Team screen active; launching mission.")
                            self.safe_click(360, 1024, f"Start {mission_label} (Coordinate Fallback)", jitter_x=80, jitter_y=18)
                            self.note_transition(f"Start {mission_label}", gray)
                            _start_run_timer()
                            mission_auto_enabled = False
                            mission_run_active = True
                            mode = "MISSION_IN_BATTLE"
                        else:
                            detected = _detect_any_mission_state(gray, default_state="MISSION_START")
                            if detected != "MISSION_START":
                                mode = detected
                        acted = True

                    elif mode == "MISSION_IN_BATTLE":
                        self.update_ui(f"Running - {mission_label} (In Battle)")
                        # 1. Defeat Prompts (Revive prompt / Give Up prompt)
                        if self.is_visible(gray, "templates/defeat_continue_title.png", 0.80, optional=True):
                            if not self.find_and_tap(
                                gray, "templates/defeat_continue_no.png", 0.75,
                                "Defeat Prompt - Decline Continue (No)", optional=True
                            ):
                                self.safe_click(208, 638, "Defeat Prompt - Decline Continue (No)", jitter_x=36, jitter_y=14)
                            self.note_transition("Decline Continue (No)", gray)
                            self._human_sleep(1.0)
                            acted = True
                        elif self.is_visible(gray, "templates/defeat_giveup_title.png", 0.80, optional=True):
                            if not self.find_and_tap(
                                gray, "templates/defeat_giveup_yes.png", 0.75,
                                "Give Up Prompt - Confirm Give Up (Yes)", optional=True
                            ):
                                self.safe_click(510, 678, "Give Up Prompt - Confirm Give Up (Yes)", jitter_x=36, jitter_y=14)
                            self.note_transition("Confirm Give Up (Yes)", gray)
                            _cancel_run_timer()
                            self._human_sleep(1.0)
                            self.log("💀 [Shinobi Defeat] Your squad has fallen in battle! The enemy shinobi proved too formidable.")
                            self.log("📜 [Tsunade's Medical Corps] 'A true shinobi's strength isn't never falling — it's rising every time you do. Retreat to the Hidden Leaf Village!'")
                            self.log(f"🔥 [Will of Fire - Advice] This {mission_label} Stage is currently too challenging for your squad. Train at the Ramen Dojo, awaken your characters to 6★, enhance their stats with Limit Breaks and Speed Pills, and return when your chakra is ready. Butler paused.")
                            self.paused = True
                            self.update_ui("Paused - Shinobi Defeated")
                            mode = "MISSION_START"
                            acted = True
                        elif self.is_stamina_popup_visible(gray):
                            mode = "MISSION_REFILL_FLOW"
                            acted = True
                        elif self.dismiss_level_up_popup(gray, mission_label):
                            self.note_transition("Dismiss Level Up / Stamina Restored (OK)", gray)
                            self._human_sleep(0.5)
                            acted = True
                        elif not mission_auto_enabled and self.find_and_tap(
                            gray, "templates/auto_off.png", 0.90, "Enable Auto-Battle"
                        ):
                            self.note_transition("Enable Auto-Battle", gray)
                            mission_auto_enabled = True
                            self._human_sleep(0.4)
                            acted = True
                        elif self.find_and_tap(
                            gray, "templates/mission_complete.png", 0.85, "Dismiss Mission Complete"
                        ):
                            self.note_transition("Dismiss Mission Complete", gray)
                            if mission_run_active:
                                _finish_run_timer("clear")
                                self.stats["mission_runs"] += 1
                                self.update_ui()
                                mission_run_active = False
                            if self.stop_after_current:
                                self.log(f"[F4 Stop] Current {mission_label} completed.")
                                mode = "DONE"
                            else:
                                mission_post_next_wait_started = time.time()
                                mode = "MISSION_POST_NEXT"
                            acted = True
                        else:
                            detected = _detect_any_mission_state(gray, default_state="MISSION_IN_BATTLE")
                            if detected not in ("MISSION_IN_BATTLE", "MISSION_START"):
                                mode = detected
                                acted = True
                            elif detected == "MISSION_START" and (
                                self.is_visible(gray, "templates/ramen_start_mission.png", 0.72)
                                or self.is_visible(gray, "templates/select_team_header.png", 0.78, optional=True)
                            ):
                                mode = "MISSION_START"
                                acted = True
                            else:
                                self._human_sleep(0.40)

                    elif mode == "MISSION_POST_NEXT":
                        if mission_run_active:
                            _finish_run_timer("clear")
                            self.stats["mission_runs"] += 1
                            self.update_ui()
                            mission_run_active = False
                        helper_here, _ = self.is_helper_select_screen(gray)
                        if (
                            helper_here
                            or self.is_visible(gray, "templates/ramen_start_mission.png", 0.72)
                            or self.is_visible(gray, "templates/select_team_header.png", 0.78, optional=True)
                        ):
                            self.log(f"[{mission_label}] Returned to Helper / Team screen.")
                            mode = "MISSION_START"
                            acted = True
                        elif self.dismiss_special_reward_popup(gray, mission_label, strict_title=True):
                            mission_post_next_wait_started = time.time()
                            self._human_sleep(0.65)
                            acted = True
                        elif self.dismiss_level_up_popup(gray, mission_label):
                            self.note_transition("Dismiss Level Up / Stamina Restored (OK)", gray)
                            mission_post_next_wait_started = time.time()
                            self._human_sleep(0.5)
                            acted = True
                        elif self.find_and_tap(
                            gray, "templates/next_btn.png", 0.78, f"{mission_label} Post-Mission Next"
                        ):
                            self.note_transition(f"{mission_label} Post-Mission Next", gray)
                            mission_post_next_wait_started = time.time()
                            self._human_sleep(0.7)
                            # Stay in MISSION_POST_NEXT to dismiss consecutive Next screens (e.g. Trial Mission Acquired Coins -> EXP)
                            mode = "MISSION_POST_NEXT"
                            acted = True
                        elif (
                            (r_m := self.match_template(gray, "templates/ramen_retry.png")) is not None
                            and r_m[0] >= 0.78
                            and self._is_patch_undimmed(gray, r_m, 62.0)
                            and self.find_and_tap(
                                gray, "templates/ramen_retry.png", 0.78, f"Retry {mission_label}",
                                precomputed_match=r_m,
                            )
                        ):
                            self.note_transition(f"Retry {mission_label}", gray)
                            mission_retry_last_tap = time.time()
                            self._human_sleep(0.6)
                            mode = "MISSION_RETRY_CHECK"
                            acted = True
                        elif time.time() - mission_post_next_wait_started >= 2.0:
                            # Settle wait elapsed and no Next/Retry button appeared: we are on Acquired Reward tab.
                            # Double-tap neutral bottom area (360, 1150) to start and instant-speed-reveal rewards!
                            self.safe_click(
                                RAMEN_REWARD_REVEAL_X, RAMEN_REWARD_REVEAL_Y,
                                f"Advance {mission_label} Acquired Reward Screen (1/2)",
                                jitter_x=150, jitter_y=42,
                            )
                            self._human_sleep(0.20)
                            self.safe_click(
                                RAMEN_REWARD_REVEAL_X, RAMEN_REWARD_REVEAL_Y,
                                f"Speed Reveal {mission_label} Rewards (2/2)",
                                jitter_x=150, jitter_y=42,
                            )
                            self._human_sleep(0.35)
                            self.safe_click(
                                REWARD_POPUP_TAP_X, REWARD_POPUP_TAP_Y,
                                f"Dismiss New Reward Popup ({mission_label}) (1/2)",
                                jitter_x=40, jitter_y=12,
                            )
                            self._human_sleep(0.35)
                            self.safe_click(
                                REWARD_POPUP_TAP_X, REWARD_POPUP_TAP_Y,
                                f"Dismiss New Reward Popup ({mission_label}) (2/2)",
                                jitter_x=40, jitter_y=12,
                            )
                            self._human_sleep(0.35)
                            mission_retry_screen_wait_started = time.time()
                            mission_post_next_wait_started = time.time()
                            mode = "MISSION_RETRY"
                            acted = True
                        else:
                            # Settle wait: give the screen time to finish fade-in animation to show Next
                            self._human_sleep(0.35)
                            acted = True

                    elif mode == "MISSION_RETRY":
                        if mission_run_active:
                            _finish_run_timer("clear")
                            self.stats["mission_runs"] += 1
                            self.update_ui()
                            mission_run_active = False
                        if self.stop_after_current:
                            self.log(f"[F4 Stop] {mission_label} stopped after completing run.")
                            mode = "DONE"
                            acted = True
                            continue
                        if not self.is_stamina_popup_visible(gray) and (brk_r := self._check_boundary_safety_pause())[0]:
                            if brk_r[1]:
                                mode = "MISSION_NAVIGATE_TRIAL" if selected_mode == "TRIAL_MISSION_ONLY" else "MISSION_NAVIGATE_EMERGENCY"
                            acted = True
                            continue
                        if not self._reentry_title_learned and self.is_visible(gray, "templates/ramen_retry.png", 0.78):
                            self._learn_mission_from_screen(self._get_last_bgr_720(gray), gray, screen="RESULTS")
                        helper_here, _ = self.is_helper_select_screen(gray)
                        if self.is_stamina_popup_visible(gray):
                            mode = "MISSION_REFILL_FLOW"
                        elif helper_here or self.is_visible(gray, "templates/ramen_start_mission.png", 0.72):
                            mode = "MISSION_START"
                        elif self.dismiss_special_reward_popup(gray, mission_label, strict_title=True):
                            mission_retry_screen_wait_started = time.time()
                            self._human_sleep(0.65)
                        elif self.dismiss_level_up_popup(gray, mission_label):
                            self.note_transition("Dismiss Level Up / Stamina Restored (OK)", gray)
                            mission_retry_screen_wait_started = time.time()
                            self._human_sleep(0.5)
                        elif (
                            (r_m := self.match_template(gray, "templates/ramen_retry.png")) is not None
                            and r_m[0] >= 0.78
                            and self._is_patch_undimmed(gray, r_m, 62.0)
                            and self.find_and_tap(
                                gray, "templates/ramen_retry.png", 0.78, f"Retry {mission_label}",
                                precomputed_match=r_m,
                            )
                        ):
                            self.note_transition(f"Retry {mission_label}", gray)
                            mission_retry_last_tap = time.time()
                            self._human_sleep(0.6)
                            mode = "MISSION_RETRY_CHECK"
                        elif (
                            self.match_template(gray, "templates/ramen_retry.png") is not None
                            and not self._is_patch_undimmed(gray, self.match_template(gray, "templates/ramen_retry.png"), 62.0)
                            and self.find_and_tap(gray, "templates/modal_close_btn.png", 0.78, "Dismiss Dimming Modal", optional=True)
                        ):
                            self.note_transition("Dismiss Dimming Modal", gray)
                            self._human_sleep(0.5)
                        elif self.find_and_tap(
                            gray, "templates/next_btn.png", 0.78, f"{mission_label} Post-Mission Next"
                        ):
                            self.note_transition(f"{mission_label} Post-Mission Next", gray)
                            mission_post_next_wait_started = time.time()
                            self._human_sleep(0.7)
                            mode = "MISSION_POST_NEXT"
                        elif time.time() - mission_retry_screen_wait_started >= 2.0:
                            self.log(f"[{mission_label}] Retry button not yet visible; double-tapping screen to speed-reveal rewards.")
                            self.safe_click(RAMEN_REWARD_REVEAL_X, RAMEN_REWARD_REVEAL_Y, f"Advance {mission_label} Screen (1/2)", jitter_x=150, jitter_y=42)
                            self._human_sleep(0.20)
                            self.safe_click(RAMEN_REWARD_REVEAL_X, RAMEN_REWARD_REVEAL_Y, f"Speed Reveal {mission_label} Screen (2/2)", jitter_x=150, jitter_y=42)
                            self._human_sleep(0.35)
                            self.safe_click(REWARD_POPUP_TAP_X, REWARD_POPUP_TAP_Y, f"Dismiss New Reward Popup ({mission_label}) (1/2)", jitter_x=40, jitter_y=12)
                            self._human_sleep(0.35)
                            self.safe_click(REWARD_POPUP_TAP_X, REWARD_POPUP_TAP_Y, f"Dismiss New Reward Popup ({mission_label}) (2/2)", jitter_x=40, jitter_y=12)
                            self._human_sleep(0.35)
                            mission_retry_screen_wait_started = time.time()
                        else:
                            self._human_sleep(0.35)
                        acted = True

                    elif mode == "MISSION_RETRY_CHECK":
                        if self.dismiss_special_reward_popup(gray, mission_label, strict_title=True):
                            mission_post_next_wait_started = time.time()
                            self._human_sleep(0.65)
                            mode = "MISSION_POST_NEXT"
                            acted = True
                            continue
                        if self.find_and_tap(
                            gray, "templates/modal_close_btn.png", 0.80,
                            "Dismiss Modal / Sync Skill Details (Close)", optional=True
                        ):
                            self.note_transition("Dismiss Modal Popup", gray)
                            self._human_sleep(0.5)
                        elif self.find_and_tap(
                            gray, "templates/next_btn.png", 0.78, f"{mission_label} Post-Mission Next"
                        ):
                            self.note_transition(f"{mission_label} Post-Mission Next", gray)
                            self._human_sleep(0.7)
                            mode = "MISSION_POST_NEXT"
                        helper_here, _ = self.is_helper_select_screen(gray)
                        if self.is_stamina_popup_visible(gray):
                            mode = "MISSION_REFILL_FLOW"
                        elif helper_here and self.try_select_helper(gray, mission_label):
                            mode = "MISSION_START"
                        elif (
                            helper_here
                            or self.is_visible(gray, "templates/ramen_start_mission.png", 0.72)
                            or self.is_visible(gray, "templates/select_team_header.png", 0.78, optional=True)
                        ):
                            self.log(f"[{mission_label}] Returned to Team / Start Mission screen.")
                            mode = "MISSION_START"
                        elif time.time() - mission_retry_last_tap >= 5 and self.is_visible(
                            gray, "templates/ramen_retry.png", 0.78
                        ):
                            self.log(f"[{mission_label}] Retry screen still visible; tapping Retry again.")
                            mode = "MISSION_RETRY"
                        else:
                            self._human_sleep(0.35)
                        acted = True

                    elif mode == "MISSION_REFILL_FLOW":
                        _cancel_run_timer()
                        res = self.handle_stamina_popup(gray, mission_label)
                        helper_here, _ = self.is_helper_select_screen(gray)
                        if res == "ACTIVE":
                            pass
                        elif res == "REFILLED":
                            mission_auto_enabled = False
                            if helper_here:
                                mode = "MISSION_START"
                            elif self.is_visible(gray, "templates/ramen_start_mission.png", 0.72):
                                mode = "MISSION_START"
                            elif self.is_visible(gray, "templates/ramen_retry.png", 0.78):
                                mode = "MISSION_RETRY"
                            else:
                                mode = "MISSION_IN_BATTLE"
                        elif res == "DECLINED":
                            use_long_rest = (self.depletion_fallback == "LONG_REST") or bool(self.humanizer.get("low_stamina_rest", False))
                            if use_long_rest and not self.stop_after_current:
                                r_min = int(self.humanizer.get("rest_min_m", 180))
                                r_max = max(r_min, int(self.humanizer.get("rest_max_m", 200)))
                                relaunched = self._enter_safety_break(
                                    random.uniform(r_min * 60.0, r_max * 60.0),
                                    "Low Stamina Rest",
                                )
                                mission_retry_until = 0.0
                                mode = ("MISSION_NAVIGATE_TRIAL" if selected_mode == "TRIAL_MISSION_ONLY" else "MISSION_NAVIGATE_EMERGENCY") if relaunched else "MISSION_START"
                                acted = True
                                continue
                            mission_retry_until = time.time() + mission_cooldown_duration
                            retry_at = time.strftime("%H:%M:%S", time.localtime(mission_retry_until))
                            wait_mins = mission_cooldown_duration // 60
                            self.log(
                                f"[{mission_label}] Not enough stamina ({effective_mission_stam} needed). "
                                f"Waiting {wait_mins} minute(s) until {retry_at}."
                            )
                            mode = "MISSION_STAMINA_WAIT"
                        else:
                            if helper_here:
                                mode = "MISSION_START"
                            elif self.is_visible(gray, "templates/ramen_start_mission.png", 0.72):
                                mode = "MISSION_START"
                            elif self.is_visible(gray, "templates/ramen_retry.png", 0.78):
                                mode = "MISSION_RETRY"
                            else:
                                mission_auto_enabled = False
                                mode = "MISSION_IN_BATTLE"
                        acted = True

                    elif mode == "MISSION_STAMINA_WAIT":
                        self.update_ui(f"Waiting for {mission_label} Stamina")
                        if self.stop_after_current:
                            self.log(f"[F4 Stop] Stopping during {mission_label} stamina wait.")
                            mode = "DONE"
                            acted = True
                        else:
                            remaining = mission_retry_until - time.time()
                            if remaining <= 0:
                                mission_retry_until = 0.0
                                self.log(f"[{mission_label}] Stamina wait complete; resuming.")
                                self.update_ui(f"Running - {mission_label}")
                                if self.is_visible(gray, "templates/ramen_retry.png", 0.78):
                                    mode = "MISSION_RETRY"
                                else:
                                    mode = "MISSION_START"
                            else:
                                time.sleep(min(2, remaining))
                            acted = True

                    # ========== STORY GRINDER PIPELINE ==========
                    elif selected_mode == "STORY_GRINDER" or mode.startswith("STORY_"):
                        if self.stop_after_current and mode not in ("STORY_IN_BATTLE", "STORY_POST_RESULTS"):
                            self.log("[F4 Stop] Story Grinder stopped safely between missions.")
                            mode = "DONE"
                            acted = True
                            continue
                        if mode not in ("STORY_IN_BATTLE", "STORY_POST_RESULTS", "STORY_REFILL_FLOW", "STORY_STAMINA_WAIT", "STORY_NAVIGATE_HOME") and not mission_run_active:
                            if not self.is_stamina_popup_visible(gray) and (brk_s := self._check_boundary_safety_pause())[0]:
                                if brk_s[1]:
                                    self._story_nav_toggled = False
                                    mode = "STORY_NAVIGATE_HOME"
                                acted = True
                                continue

                        # Check for Stamina Refill popup anytime (exclude STORY_POST_RESULTS & STORY_REFILL_FLOW to prevent deadlock)
                        if mode not in ("STORY_POST_RESULTS", "STORY_REFILL_FLOW") and self.is_stamina_popup_visible(gray):
                            mode = "STORY_REFILL_FLOW"
                            acted = True

                        elif mode == "STORY_NAVIGATE_HOME":
                            self.update_ui("Navigating to Story Mode")
                            if (
                                self.is_visible(gray, "templates/story_sub_banner.png", 0.72, optional=True)
                                or self.is_visible(gray, "templates/story_play_style_header.png", 0.75, optional=True)
                                or self.is_visible(gray, "templates/select_team_header.png", 0.72, optional=True)
                                or self.is_visible(gray, "templates/ramen_start_mission.png", 0.70, optional=True)
                            ):
                                mode = self._detect_story_state(gray)
                            elif self.is_visible(gray, "templates/story_select_mode_header.png", 0.78, optional=True):
                                is_gaiden = self.mission_subtype in ("Gaiden", "SUB-B")
                                is_hard = self._is_story_hard_selected()
                                if is_gaiden:
                                    tx, ty = (524, 1044) if is_hard else (190, 1044)
                                    m_lbl = f"Select Story Mode (Gaiden {'Hard' if is_hard else 'Normal'})"
                                else:
                                    tx, ty = (524, 610) if is_hard else (190, 610)
                                    m_lbl = f"Select Story Mode (Story {'Hard' if is_hard else 'Normal'})"
                                self._story_nav_toggled = True
                                self.safe_click(tx, ty, m_lbl, jitter_x=50, jitter_y=14)
                                self.note_transition(m_lbl, gray)
                                self._human_sleep(2.0)
                            elif self.is_visible(gray, "templates/story_menu_header.png", 0.75, optional=True):
                                is_hard = self._is_story_hard_selected()
                                if self.mission_subtype in ("Gaiden", "SUB-B") and not self._story_nav_toggled:
                                    self._story_nav_toggled = True
                                    self.safe_click(655, 220, "Story Grinder - Open Gaiden", jitter_x=22, jitter_y=12)
                                    self.note_transition("Story Grinder - Open Gaiden", gray)
                                    self._human_sleep(1.5)
                                elif is_hard and not self._story_nav_toggled:
                                    self._story_nav_toggled = True
                                    self.safe_click(530, 220, "Story Grinder - Toggle Hard Mode", jitter_x=22, jitter_y=12)
                                    self.note_transition("Story Grinder - Toggle Hard Mode", gray)
                                    self._human_sleep(1.5)
                                else:
                                    mode = "STORY_STAGE_SELECT"
                            elif self.find_and_tap(
                                gray, "templates/menu_story_btn.png", 0.78,
                                "Open Story & Gaiden", optional=True,
                            ):
                                self._story_nav_toggled = False
                                self.carousel_rotations = 0
                                self._carousel_sweep_dir = None
                                self.note_transition("Open Story & Gaiden", gray)
                                self._human_sleep(2.0)
                            elif is_home_now:
                                self.rotate_carousel(gray, target="STORY")
                                self._human_sleep(0.25)
                            elif self._dismiss_blocking_nav_modal(gray, "Story Navigation"):
                                self._human_sleep(0.8)
                            elif (
                                self.find_and_tap(gray, "templates/nav_villages_btn.png", 0.76, "Return to Villages (Home)", optional=True)
                                or self.find_and_tap(gray, "templates/nav_back_btn.png", 0.80, "Back to Main Menu", optional=True)
                            ):
                                self.note_transition("Back toward Main Menu", gray)
                                self._human_sleep(1.0)
                            else:
                                detected_s = self._detect_story_state(gray)
                                if detected_s != "STORY_NAVIGATE_HOME":
                                    mode = detected_s
                            acted = True

                        elif mode == "STORY_AUTO_DETECT":
                            mode = self._detect_story_state(gray)
                            acted = True

                        elif mode == "STORY_STAGE_SELECT":
                            self.update_ui("Story - Selecting Stage")
                            # 1. Check if the top stage scroll is already COMPLETE (highest stage 100% finished)
                            top_scroll_complete = self.match_template(gray[240:450, 10:160], "templates/story_complete_badge_menu.png", optional=True)
                            is_top_stage_complete = (top_scroll_complete is not None and top_scroll_complete[0] >= 0.70)

                            # 2. Check if a newly unlocked stage has the red "New" badge on Stage Selection menu
                            new_badge = self.match_template(gray[240:1100, 10:160], "templates/story_new_badge_menu.png", optional=True)
                            has_new_stage = False
                            new_stage_y = 350
                            if new_badge is not None and new_badge[0] >= 0.70:
                                _, (nbx, nby), nbw, nbh = new_badge
                                real_x = nbx + 10
                                real_y = nby + 240
                                if self.is_sub_badge_genuinely_new(real_x, real_y, nbw, nbh):
                                    has_new_stage = True
                                    new_stage_y = int(real_y + 90)

                            # Three looks of Stage Select:
                            # Look 1: Top stage has COMPLETE badge (or verified complete from inside) -> 100% caught up!
                            if (is_top_stage_complete or story_stage_verified_complete) and not has_new_stage:
                                self.log("🏆 [Story Grinder] ALL STORY STAGES COMPLETED! The highest stage is 100% finished.")
                                self.log("🌟 [Will of Fire] You have caught up to the latest story stage in the game! Butler safely paused to preserve stamina.")
                                self.paused = True
                                self.update_ui("Paused - Caught Up to Story")
                                mode = "STORY_AUTO_DETECT"
                                acted = True
                            # Look 2: Freshly unlocked stage has NEW badge -> Enter it
                            elif has_new_stage:
                                story_stage_verified_complete = False
                                self.safe_deep_tap(360, new_stage_y, "Story Grinder - Enter New Stage Scroll", duration=0.15, double=True, jitter_x=105, jitter_y=16)
                                self.note_transition("Enter New Stage", gray)
                                self._human_sleep(2.0)
                                mode = "STORY_STAGE_MISSION_LIST"
                                acted = True
                            # If already inside a stage mission list somehow
                            elif (
                                self.is_visible(gray, "templates/story_sub_banner.png", 0.72, optional=True)
                                or self.is_visible(gray, "templates/story_stamina_required.png", 0.75, optional=True)
                            ):
                                mode = "STORY_STAGE_MISSION_LIST"
                                acted = True
                            # Look 3: Top stage has NOTHING (neither New nor Complete) -> In-Progress stage (e.g. Hard Mode)!
                            elif self.is_visible(gray, "templates/story_menu_header.png", 0.75, optional=True):
                                self.log("📖 [Story Grinder] Top stage scroll is in-progress (doing battles). Entering stage...")
                                self.safe_deep_tap(360, 350, "Story Grinder - Enter In-Progress Stage Scroll", duration=0.15, double=True, jitter_x=105, jitter_y=16)
                                self.note_transition("Enter In-Progress Stage Scroll", gray)
                                self._human_sleep(2.0)
                                mode = "STORY_STAGE_MISSION_LIST"
                                acted = True
                            else:
                                mode = self._detect_story_state(gray)
                                acted = True

                        elif mode == "STORY_STAGE_MISSION_LIST":
                            self.update_ui("Story - Selecting Mission")
                            # 1. Check if Play Style popup already opened
                            if (
                                self.is_visible(gray, "templates/story_play_style_header.png", 0.75, optional=True)
                                or self.is_visible(gray, "templates/story_solo_mission_btn.png", 0.72, optional=True)
                            ):
                                mode = "STORY_PLAY_STYLE"
                                acted = True
                            else:
                                # 2. Check if the top mission card is ALREADY Complete (stage 100% cleared)
                                top_card_complete = self.match_template(gray[460:560, 10:100], "templates/story_complete_badge.png", optional=True)
                                is_top_card_complete = (top_card_complete is not None and top_card_complete[0] >= 0.75)

                                # Check if any genuine RED New badge exists on any mission card
                                new_sub = self.match_template(gray[380:1050, 10:150], "templates/story_new_badge_sub.png", optional=True)
                                has_real_new = False
                                if new_sub is not None and new_sub[0] >= 0.75:
                                    _, (nx, ny), nw, nh = new_sub
                                    real_x = nx + 10
                                    real_y = ny + 380
                                    if self.is_sub_badge_genuinely_new(real_x, real_y, nw, nh):
                                        has_real_new = True

                                # If top card is Complete AND no New badges exist: the stage is 100% finished!
                                if is_top_card_complete and not has_real_new:
                                    story_stage_verified_complete = True
                                    self.log("📜 [Story Grinder] Current Stage is already fully cleared. Returning to Stage Selection...")
                                    if not self.find_and_tap(
                                        gray, "templates/story_back_btn.png", 0.75,
                                        "Back to Stage Select", optional=True
                                    ):
                                        self.safe_click(65, 180, "Back to Stage Select", jitter_x=20, jitter_y=12)
                                    self.note_transition("Back to Stage Select", gray)
                                    self._human_sleep(2.0)
                                    mode = "STORY_STAGE_SELECT"
                                    acted = True
                                else:
                                    story_stage_verified_complete = False
                                    # Select latest battle card at (376, 561) via firm deep tap
                                    # Handles both 'New' (freshly unlocked) and 'Nothing' (in-progress / retry)
                                    self.safe_deep_tap(376, 561, "Story Grinder - Select Latest Battle", duration=0.12, double=True, jitter_x=105, jitter_y=16)
                                    self.note_transition("Select Latest Battle", gray)
                                    self._human_sleep(1.8)
                                    mode = "STORY_PLAY_STYLE"
                                    acted = True

                        elif mode == "STORY_PLAY_STYLE":
                            self.update_ui("Story - Selecting Play Style")
                            solo_match = self.match_template(gray, "templates/story_solo_mission_btn.png", optional=True)
                            if solo_match is not None and solo_match[0] >= 0.70:
                                _, (sx, sy), sw, sh = solo_match
                                tap_x = int(sx + sw // 2)
                                tap_y = int(sy + sh // 2)
                                self.safe_click(tap_x, tap_y, "Story Grinder - Select Solo Mission", jitter_x=62, jitter_y=18)
                                self.note_transition("Select Solo Mission", gray)
                                self._human_sleep(1.8)
                                mode = "STORY_SELECT_HELPER"
                            elif self.is_visible(gray, "templates/story_play_style_header.png", 0.75, optional=True):
                                self.safe_click(200, 675, "Story Grinder - Solo Mission (Fallback)", jitter_x=62, jitter_y=18)
                                self.note_transition("Select Solo Mission (Fallback)", gray)
                                self._human_sleep(1.8)
                                mode = "STORY_SELECT_HELPER"
                            else:
                                mode = self._detect_story_state(gray)
                            acted = True

                        elif mode == "STORY_SELECT_HELPER":
                            self.update_ui("Story - Selecting Helper")
                            if self.try_select_helper(gray, "Story Grinder"):
                                self._human_sleep(1.5)
                                mode = "STORY_SELECT_TEAM"
                            elif (
                                self.is_visible(gray, "templates/select_team_header.png", 0.72, optional=True)
                                or self.is_visible(gray, "templates/ramen_start_mission.png", 0.70)
                            ):
                                mode = "STORY_SELECT_TEAM"
                            else:
                                mode = self._detect_story_state(gray)
                            acted = True

                        elif mode == "STORY_SELECT_TEAM":
                            self.update_ui("Story - Launching Battle")
                            if not self._reentry_title_learned and (
                                self.is_visible(gray, "templates/ramen_start_mission.png", 0.70, optional=True)
                                or self.is_visible(gray, "templates/select_team_header.png", 0.72, optional=True)
                            ):
                                self._learn_story_mode_from_screen(self._get_last_bgr_720(gray), gray, screen="SELECT_TEAM")
                            if self.find_and_tap(
                                gray, "templates/ramen_start_mission.png", 0.70,
                                "Story Grinder - Start Mission"
                            ):
                                self.note_transition("Start Story Mission", gray)
                                _start_run_timer()
                                mission_auto_enabled = False
                                mission_run_active = True
                                self._human_sleep(1.8)
                                mode = "STORY_IN_BATTLE"
                            elif self.is_visible(gray, "templates/select_team_header.png", 0.72, optional=True):
                                self.safe_click(360, 1024, "Story Grinder - Start Mission (Coordinate Fallback)", jitter_x=80, jitter_y=18)
                                self.note_transition("Start Story Mission (Coordinate Fallback)", gray)
                                _start_run_timer()
                                mission_auto_enabled = False
                                mission_run_active = True
                                self._human_sleep(1.8)
                                mode = "STORY_IN_BATTLE"
                            elif gray.mean() < 25.0:
                                # Black loading / transition screen — stay in STORY_SELECT_TEAM and wait
                                self._human_sleep(0.40)
                            else:
                                mode = self._detect_story_state(gray)
                            acted = True

                        elif mode == "STORY_IN_BATTLE":
                            self.update_ui("Story - In Battle")
                            # 1. Defeat Prompts (Revive prompt / Give Up prompt)
                            if self.is_visible(gray, "templates/defeat_continue_title.png", 0.80, optional=True):
                                if not self.find_and_tap(
                                    gray, "templates/defeat_continue_no.png", 0.75,
                                    "Defeat Prompt - Decline Continue (No)", optional=True
                                ):
                                    self.safe_click(208, 638, "Defeat Prompt - Decline Continue (No)", jitter_x=36, jitter_y=14)
                                self.note_transition("Decline Continue (No)", gray)
                                self._human_sleep(1.0)
                                acted = True
                            elif self.is_visible(gray, "templates/defeat_giveup_title.png", 0.80, optional=True):
                                if not self.find_and_tap(
                                    gray, "templates/defeat_giveup_yes.png", 0.75,
                                    "Give Up Prompt - Confirm Give Up (Yes)", optional=True
                                ):
                                    self.safe_click(510, 678, "Give Up Prompt - Confirm Give Up (Yes)", jitter_x=36, jitter_y=14)
                                self.note_transition("Confirm Give Up (Yes)", gray)
                                _cancel_run_timer()
                                self._human_sleep(1.0)
                                self.log("💀 [Shinobi Defeat] Your squad has fallen in battle! The enemy shinobi proved too formidable.")
                                self.log("📜 [Tsunade's Medical Corps] 'A true shinobi's strength isn't never falling — it's rising every time you do. Retreat to the Hidden Leaf Village!'")
                                self.log("🔥 [Will of Fire - Advice] This Story Stage is currently too challenging for your squad. Train at the Ramen Dojo, awaken your characters to 6★, enhance their stats with Limit Breaks and Speed Pills, and return when your chakra is ready. Butler paused.")
                                self.paused = True
                                self.update_ui("Paused - Shinobi Defeated")
                                mode = "STORY_AUTO_DETECT"
                                acted = True
                            # 2. Auto-Battle Toggle
                            elif not mission_auto_enabled and self.find_and_tap(
                                gray, "templates/auto_off.png", 0.90, "Enable Auto-Battle"
                            ):
                                self.note_transition("Enable Auto-Battle", gray)
                                mission_auto_enabled = True
                                self._human_sleep(0.4)
                                acted = True
                            # 3. Mission Complete Victory
                            elif self.find_and_tap(
                                gray, "templates/mission_complete.png", 0.85, "Dismiss Mission Complete"
                            ):
                                self.note_transition("Dismiss Mission Complete", gray)
                                if mission_run_active:
                                    _finish_run_timer("clear")
                                    self.stats["mission_runs"] += 1
                                    self.update_ui()
                                    mission_run_active = False
                                self._human_sleep(0.8)
                                mode = "STORY_POST_RESULTS"
                                acted = True
                            # 4. Landed on Select Team screen (after Next Mission transition)
                            elif (
                                self.is_visible(gray, "templates/ramen_start_mission.png", 0.70)
                                or self.is_visible(gray, "templates/select_team_header.png", 0.72, optional=True)
                            ):
                                mode = "STORY_SELECT_TEAM"
                                acted = True
                            else:
                                detected = self._detect_story_state(gray)
                                if detected != "STORY_IN_BATTLE":
                                    mode = detected
                                    acted = True
                                else:
                                    self._human_sleep(0.40)

                        elif mode == "STORY_POST_RESULTS":
                            self.update_ui("Story - Results")
                            if mission_run_active:
                                _finish_run_timer("clear")
                                self.stats["mission_runs"] += 1
                                self.update_ui()
                                mission_run_active = False
                            # 1. 5 Ninja Pearls First-Time Completion Reward
                            if self._is_story_5pearls_modal(gray):
                                ok_pos = self._find_story_modal_ok_pos(gray) or (360, 860)
                                self.safe_click(ok_pos[0], ok_pos[1], "Story Grinder - Claim 5 Ninja Pearls (OK)", jitter_x=40, jitter_y=12)
                                self.note_transition("Claim 5 Ninja Pearls", gray)
                                self.stats["pearls_claimed"] = self.stats.get("pearls_claimed", 0) + 5
                                self.log("💎 [Story Grinder] Entire Stage Completed! 5 Ninja Pearls awarded to your Present Box!")
                                self.update_ui()
                                self._human_sleep(1.0)
                                acted = True
                            # 2. Special Reward Popup (Ryo / Items sent to Present Box)
                            elif (sr_ok_pos := self._detect_story_special_reward_modal(gray)) is not None:
                                self.safe_click(sr_ok_pos[0], sr_ok_pos[1], "Story Grinder - Dismiss Special Reward (OK)", jitter_x=40, jitter_y=12)
                                self.note_transition("Dismiss Special Reward", gray)
                                self.log("🎁 [Story Grinder] Dismissed Special Reward popup.")
                                self._human_sleep(0.8)
                                acted = True
                            # 3. Level Up / Stamina Restored Popup
                            elif self.dismiss_level_up_popup(gray, "Story Grinder"):
                                self.note_transition("Dismiss Level Up / Stamina Restored (OK)", gray)
                                self._human_sleep(0.5)
                                acted = True
                            # 4. Standard Results Next Button
                            elif self.find_and_tap(
                                gray, "templates/next_btn.png", 0.75, "Story Post-Mission Next"
                            ):
                                self.note_transition("Story Post-Mission Next", gray)
                                self._human_sleep(0.7)
                                acted = True
                            # 5. Acquired Rewards Screen (3 buttons: Mission Complete / Retry / Next Mission)
                            elif self.is_visible(gray, "templates/story_mission_complete_btn.png", 0.75, optional=True):
                                btn_right_gray = gray[1180:1250, 490:705]
                                dis_match = self.match_template(gray[1170:1260, 480:715], "templates/story_next_mission_disabled.png", optional=True)
                                is_disabled = (dis_match is not None and dis_match[0] >= 0.85) or (btn_right_gray.mean() < 72.0)
                                if is_disabled:
                                    self.safe_click(120, 1215, "Finish Stage - Mission Complete", jitter_x=48, jitter_y=16)
                                    self.note_transition("Finish Stage - Mission Complete", gray)
                                    self.log("🎉 [Story Grinder] All missions in this stage finished! Returning to Stage Selection menu.")
                                    self._human_sleep(2.0)
                                    mode = "STORY_STAGE_SELECT"
                                else:
                                    self.safe_click(600, 1215, "Advance to Next Story Mission", jitter_x=48, jitter_y=16)
                                    self.note_transition("Advance to Next Story Mission", gray)
                                    self.log("⚔️ [Story Grinder] Advancing to Next Story Mission.")
                                    self._human_sleep(1.5)
                                    mode = "STORY_SELECT_TEAM"
                                acted = True
                            # 6. Dismiss Modal / Close Button
                            elif self.find_and_tap(
                                gray, "templates/modal_close_btn.png", 0.80,
                                "Story Grinder - Dismiss Modal (Close)", optional=True,
                            ):
                                self.note_transition("Dismiss Modal (Close)", gray)
                                self._human_sleep(0.6)
                                acted = True
                            else:
                                detected = self._detect_story_state(gray)
                                if detected not in ("STORY_POST_RESULTS", "STORY_IN_BATTLE"):
                                    mode = detected
                                    acted = True
                                else:
                                    # Tap screen to speed reveal rewards or dismiss New Character showcases above bottom scrollbox
                                    self.safe_click(360, 1150, "Speed Reveal Story Rewards (1/2)", jitter_x=150, jitter_y=42)
                                    time.sleep(0.1)
                                    self.safe_click(360, 1150, "Speed Reveal Story Rewards (2/2)", jitter_x=150, jitter_y=42)
                                    self._human_sleep(0.35)
                                    self.safe_click(360, 540, "Dismiss New Character / Reveal (Story)", jitter_x=140, jitter_y=85)
                                    self._human_sleep(0.35)
                                    self.safe_click(REWARD_POPUP_TAP_X, REWARD_POPUP_TAP_Y, "Dismiss New Reward Popup (Story) (1/2)", jitter_x=40, jitter_y=12)
                                    self._human_sleep(0.35)
                                    self.safe_click(REWARD_POPUP_TAP_X, REWARD_POPUP_TAP_Y, "Dismiss New Reward Popup (Story) (2/2)", jitter_x=40, jitter_y=12)
                                    self._human_sleep(0.35)
                                    acted = True

                        elif mode == "STORY_REFILL_FLOW":
                            _cancel_run_timer()
                            res = self.handle_stamina_popup(gray, "Story Grinder")
                            if res == "ACTIVE":
                                pass
                            elif res == "REFILLED":
                                mission_auto_enabled = False
                                mode = "STORY_AUTO_DETECT"
                            elif res == "DECLINED":
                                use_long_rest = (self.depletion_fallback == "LONG_REST") or bool(self.humanizer.get("low_stamina_rest", False))
                                if use_long_rest and not self.stop_after_current:
                                    r_min = int(self.humanizer.get("rest_min_m", 180))
                                    r_max = max(r_min, int(self.humanizer.get("rest_max_m", 200)))
                                    s_rel = self._enter_safety_break(
                                        random.uniform(r_min * 60.0, r_max * 60.0),
                                        "Low Stamina Rest",
                                    )
                                    mission_retry_until = 0.0
                                    if s_rel:
                                        self._story_nav_toggled = False
                                        mode = "STORY_NAVIGATE_HOME"
                                    else:
                                        mode = "STORY_AUTO_DETECT"
                                    acted = True
                                    continue
                                mission_retry_until = time.time() + mission_cooldown_duration
                                retry_at = time.strftime("%H:%M:%S", time.localtime(mission_retry_until))
                                wait_mins = mission_cooldown_duration // 60
                                self.log(
                                    f"[Story Grinder] Not enough stamina ({effective_mission_stam} needed). "
                                    f"Waiting {wait_mins} minute(s) until {retry_at}."
                                )
                                mode = "STORY_STAMINA_WAIT"
                            else:
                                mode = "STORY_AUTO_DETECT"
                            acted = True

                        elif mode == "STORY_STAMINA_WAIT":
                            self.update_ui("Waiting for Story Stamina")
                            if self.stop_after_current:
                                self.log("[F4 Stop] Stopping during story stamina wait.")
                                mode = "DONE"
                                acted = True
                            else:
                                remaining = mission_retry_until - time.time()
                                if remaining <= 0:
                                    mission_retry_until = 0.0
                                    self.log("[Story Grinder] Stamina wait complete; resuming.")
                                    self.update_ui("Story - Selecting Stage")
                                    mode = "STORY_AUTO_DETECT"
                                else:
                                    time.sleep(min(2, remaining))
                                acted = True

                    # =========== AUTO FRIEND SUMMON (20K BULK) ===========
                    elif mode == "FRIEND_SUMMON":
                        self.update_ui("Present Box" if fs_only_presents else "Friend Summon (20k Bulk)")
                        now_fs = time.monotonic()
                        if now_fs - fs_entered_at > 150.0:
                            self.log("[Friend Summon] Timeout reached; exiting Friend Summon flow.")
                            fs_only_presents = False
                            fs_retry_cooldown_until = now_fs + 900.0
                            mode = fs_return_mode
                            acted = True
                        elif not fs_only_presents and self.is_visible(gray, "templates/friend_summon_not_enough_fp.png", 0.78, optional=True):
                            if not fs_done_tapped:
                                self.log("[Friend Summon] Not enough FP (< 20,000). Resetting bank & returning.")
                                nr_fp_bank = 0
                                self.live_fp_bank = 0
                            if not self.find_and_tap(gray, "templates/nav_villages_btn.png", 0.76, "Friend Summon - Villages (Home)", optional=True):
                                self.safe_click(360, 938, "Friend Summon - Not Enough FP (Back)", jitter_x=40, jitter_y=12)
                            self._human_sleep(0.65)
                            mode = fs_return_mode
                            acted = True
                        elif not fs_only_presents and (
                            self.is_visible(gray, "templates/friend_summon_results_header.png", 0.76, optional=True)
                            or self.is_visible(gray, "templates/friend_summon_results_done.png", 0.78, optional=True)
                        ):
                            if self.find_and_tap(gray, "templates/friend_summon_results_done.png", 0.76, "Friend Summon - Results (DONE)", optional=True):
                                if not fs_summon_counted:
                                    self.stats["friend_summons"] = self.stats.get("friend_summons", 0) + 1
                                    nr_fp_bank = max(0, nr_fp_bank - 20000)
                                    self.live_fp_bank = nr_fp_bank
                                    fs_summon_counted = True
                                    self.update_ui()
                                fs_done_tapped = True
                                fs_last_action_at = now_fs
                                self._human_sleep(0.55)
                                acted = True
                        elif not fs_only_presents and (
                            self.is_visible(gray, "templates/friend_summon_confirm_header.png", 0.76, optional=True)
                            and self.find_and_tap(gray, "templates/friend_summon_confirm_btn.png", 0.78, "Friend Summon - Confirm 100x (20k FP)", optional=True)
                        ):
                            fs_stage = "WAIT_RESULTS"
                            fs_last_action_at = now_fs
                            self._human_sleep(0.80)
                            acted = True
                        elif not fs_only_presents and self.find_and_tap(gray, "templates/friend_summon_20k_btn.png", 0.78, "Friend Summon - Select x100 (20k FP)", optional=True):
                            fs_last_action_at = now_fs
                            self._human_sleep(0.45)
                            acted = True
                        elif not fs_only_presents and self.is_visible(gray, "templates/friend_summon_bulk_btn.png", 0.72, optional=True):
                            if fs_done_tapped:
                                if self.find_and_tap(gray, "templates/nav_villages_btn.png", 0.76, "Friend Summon - Villages (Home)", optional=True):
                                    mode = fs_return_mode
                                    self._human_sleep(0.65)
                                    acted = True
                            elif self.find_and_tap(gray, "templates/friend_summon_bulk_btn.png", 0.72, "Friend Summon - Open Bulk Menu", optional=True):
                                fs_last_action_at = now_fs
                                self._human_sleep(0.45)
                                acted = True
                        elif fs_done_tapped:
                            if is_home_now:
                                mode = fs_return_mode
                                acted = True
                            elif self.find_and_tap(gray, "templates/nav_villages_btn.png", 0.76, "Friend Summon - Villages (Home)", optional=True):
                                self._human_sleep(0.65)
                                acted = True
                        elif fs_stage == "WAIT_RESULTS":
                            if now_fs - fs_last_action_at >= 0.60:
                                self.safe_click(360, 640, "Friend Summon - Advance Reveal", jitter_x=140, jitter_y=85)
                                fs_last_action_at = now_fs
                                acted = True
                        elif fs_stage == "GO_HOME_FOR_PRESENTS":
                            if is_home_now:
                                fs_stage = "GO_PRESENTS"
                                fs_last_action_at = now_fs
                                acted = True
                            elif self._dismiss_blocking_nav_modal(gray, "Friend Summon"):
                                fs_last_action_at = now_fs
                                acted = True
                            elif self.find_and_tap(gray, "templates/nav_villages_btn.png", 0.76, "Friend Summon - Villages (Home)", optional=True):
                                fs_last_action_at = now_fs
                                self._human_sleep(0.75)
                                acted = True
                        elif fs_stage == "GO_PRESENTS":
                            if (
                                self.is_visible(gray, "templates/present_no_presents.png", 0.78, optional=True)
                                or self.is_visible(gray, "templates/present_take_all.png", 0.78, optional=True)
                                or self.is_visible(gray, "templates/present_take_all_popup.png", 0.76, optional=True)
                                or self.is_visible(gray, "templates/present_confirm_btn.png", 0.78, optional=True)
                            ):
                                fs_stage = "CLAIM_PRESENTS"
                                fs_last_action_at = now_fs
                                acted = True
                            elif self.find_and_tap(gray, "templates/menu_present.png", 0.66, "Open Present Box", optional=True):
                                fs_stage = "CLAIM_PRESENTS"
                                fs_last_action_at = now_fs
                                self._human_sleep(0.75)
                                acted = True
                            elif is_home_now and (now_fs - fs_entered_at) >= 5.0 and (now_fs - fs_last_action_at) >= 3.0:
                                self.safe_click(665, 195, "Open Present Box (Fallback)", jitter_x=10, jitter_y=10)
                                fs_last_action_at = now_fs
                                self._human_sleep(0.75)
                                acted = True
                            elif (now_fs - fs_entered_at) >= 20.0:
                                if fs_only_presents:
                                    self.log("[Present Box] Could not open Present Box; returning.")
                                    fs_only_presents = False
                                    fs_retry_cooldown_until = now_fs + 900.0
                                    mode = fs_return_mode
                                else:
                                    self.log("[Present Box] Present Box unreachable — skipping to Summon...")
                                    fs_stage = "GO_SUMMON"
                                fs_last_action_at = now_fs
                                acted = True
                        elif fs_stage == "CLAIM_PRESENTS":
                            if (
                                self.is_visible(gray, "templates/present_take_all_popup.png", 0.76, optional=True)
                                or self.is_visible(gray, "templates/present_confirm_btn.png", 0.78, optional=True)
                            ):
                                if self.find_and_tap(gray, "templates/present_confirm_btn.png", 0.75, "Present Box - Confirm Claim", optional=True):
                                    fs_present_claims += 1
                                    fs_entered_at = now_fs
                                    fs_last_action_at = now_fs
                                    self._human_sleep(0.65)
                                    acted = True
                            elif self.is_visible(gray, "templates/present_no_presents.png", 0.78, optional=True):
                                if fs_only_presents:
                                    self.log("[Present Box] All presents claimed (box empty).")
                                    self.find_and_tap(gray, "templates/nav_villages_btn.png", 0.76, "Present Box - Villages (Home)", optional=True)
                                    fs_only_presents = False
                                    mode = fs_return_mode
                                else:
                                    self.log("[Present Box] No presents available — heading to Summon...")
                                    fs_stage = "GO_SUMMON"
                                fs_last_action_at = now_fs
                                acted = True
                            else:
                                take_res = self.match_template(gray, "templates/present_take_all.png", optional=True)
                                if take_res is not None and take_res[0] >= 0.78:
                                    if not self._is_take_all_enabled(take_res):
                                        if fs_only_presents:
                                            self.log("[Present Box] Take All is greyed out (box empty).")
                                            self.find_and_tap(gray, "templates/nav_villages_btn.png", 0.76, "Present Box - Villages (Home)", optional=True)
                                            fs_only_presents = False
                                            mode = fs_return_mode
                                        else:
                                            self.log("[Present Box] Take All is greyed out — heading to Summon...")
                                            fs_stage = "GO_SUMMON"
                                        fs_last_action_at = now_fs
                                        acted = True
                                    elif fs_present_claims < 15:
                                        if self.find_and_tap(gray, "templates/present_take_all.png", 0.78, "Present Box - Take All", optional=True, precomputed_match=take_res):
                                            fs_entered_at = now_fs
                                            fs_last_action_at = now_fs
                                            self._human_sleep(0.55)
                                            acted = True
                                    else:
                                        if fs_only_presents:
                                            self.log("[Present Box] Reached max Take All limit (15).")
                                            fs_only_presents = False
                                            mode = fs_return_mode
                                        else:
                                            self.log("[Present Box] Reached max Take All limit (15) — heading to Summon...")
                                            fs_stage = "GO_SUMMON"
                                        fs_last_action_at = now_fs
                                        acted = True
                        elif fs_stage == "GO_SUMMON":
                            if self.find_and_tap(gray, "templates/nav_summon_btn.png", 0.76, "Open Summon Tab", optional=True):
                                fs_stage = "FIND_BANNER"
                                fs_last_action_at = now_fs
                                self._human_sleep(0.80)
                                acted = True
                        elif fs_stage == "FIND_BANNER":
                            if self.find_and_tap(gray, "templates/summon_down_arrow.png", 0.78, "Scroll Down to Friend Summon Banner", optional=True):
                                fs_last_action_at = now_fs
                                self._human_sleep(0.55)
                                acted = True
                            elif self.find_and_tap(gray, "templates/friend_summon_tab_edge.png", 0.73, "Select Friend Summon Banner", optional=True):
                                fs_last_action_at = now_fs
                                self._human_sleep(0.50)
                                acted = True

                    # =========== PHANTOM CASTLE -> NINJA ROAD ===========
                    elif mode == "SWITCH_TO_NR":
                        if (
                            is_home_now
                            and self.auto_friend_summon
                            and nr_fp_bank >= 20000
                            and time.monotonic() >= fs_retry_cooldown_until
                            and not self.stop_after_current
                        ):
                            self.log(f"[Friend Summon] {nr_fp_bank:,} FP banked on Home Screen; claiming Present Box & Friend Summoning before returning to Ninja Road...")
                            self.leaving_pc = False
                            self.returning_from_pc = False
                            fs_only_presents = False
                            fs_return_mode = "SWITCH_TO_NR"
                            fs_stage = "GO_PRESENTS"
                            fs_entered_at = time.monotonic()
                            fs_last_action_at = 0.0
                            fs_swipe_attempts = 0
                            fs_present_claims = 0
                            fs_done_tapped = False
                            fs_summon_counted = False
                            mode = "FRIEND_SUMMON"
                        elif selected_mode in ("RAMEN_MISSION_ONLY", "TRIAL_MISSION_ONLY"):
                            mode = "MISSION_NAVIGATE_TRIAL" if selected_mode == "TRIAL_MISSION_ONLY" else "MISSION_NAVIGATE_EMERGENCY"
                        elif selected_mode == "STORY_GRINDER":
                            self.log("[Safety] Story Grinder mode blocked menu navigation; returning to Story Auto Detect.")
                            mode = "STORY_AUTO_DETECT"
                        else:
                            self.update_ui("Navigating to Ninja Road")
                            mode = self.navigate_to_nr(gray, is_home=is_home_now)
                        acted = True

                    else:
                        if selected_mode in ("RAMEN_MISSION_ONLY", "TRIAL_MISSION_ONLY"):
                            self.log(f"[{mission_label}] Unexpected state {mode}; re-evaluating mission state.")
                            mode = _detect_any_mission_state(gray, default_state="MISSION_START")
                        elif selected_mode == "STORY_GRINDER":
                            self.log(f"[Story Grinder] State {mode} re-evaluating...")
                            mode = "STORY_AUTO_DETECT"
                        else:
                            self.log(f"[Warning] Unknown mode {mode}; resetting to Ninja Road.")
                            mode = "NINJA_ROAD"

                    if mode == "DONE":
                        break

                    if not acted:
                        if mode == "NINJA_ROAD" and nr_strat_map:
                            target_tick = 0.06 if self.humanizer.get("preset") == "OFF" else random.uniform(0.06, 0.09)
                        elif mode in ("NINJA_ROAD", "PHANTOM_CASTLE", "FRIEND_SUMMON"):
                            target_tick = 0.14 if self.humanizer.get("preset") == "OFF" else random.uniform(0.10, 0.18)
                        else:
                            target_tick = 0.30 if self.humanizer.get("preset") == "OFF" else random.uniform(0.24, 0.48)
                        rem = target_tick - (time.perf_counter() - tick_t0)
                        if rem > 0.015:
                            time.sleep(rem)

                except Exception as e:
                    if self.stop_now:
                        break
                    self.log(f"[Warning] Main-loop error: {e}")
                    self.log("[ADB] Attempting reconnection...")
                    if not self.connect_emulator():
                        self.log("[Error] Emulator reconnection failed.")
                        break
                    time.sleep(ADB_RETRY_DELAY)

        except Exception:
            self.log("[CRASH] Unexpected error:\n" + traceback.format_exc())
        finally:
            self.running = False
            self.paused = False
            if getattr(self, "_hw_touch", None) is not None:
                self._hw_touch.close_stream()
            self.live_nr_next_at = 0.0
            self.live_pc_next_at = 0.0
            self.live_mission_next_at = 0.0
            self.log_session_report()
            self.update_ui("Stopped")
            gc.collect()


# ==================== PIP-BOY CRT ART & WIDGET ENGINE ====================

# Core Pip-Boy CRT Palette
CRT_ABYSS = "#010501"
CRT_BG = "#030a04"
CRT_PANEL = "#051207"
CRT_CARD = "#071709"
CRT_WELL = "#09200c"
CRT_DIM = "#0f3d16"
CRT_MID = "#18b832"
CRT_GREEN = "#1bff3c"
CRT_CORE = "#9effad"
CRT_AMBER = "#ffb000"
CRT_RED = "#ff3b30"

CRT_ABYSS_RGB = (1, 5, 1)
CRT_PANEL_RGB = (5, 18, 7)


class PipArtFactory:
    """Procedural CRT scanline generator, phosphor bloom text renderer, and vector icons."""

    def __init__(self):
        self._photo_refs = []
        self._text_cache = {}
        self._icon_cache = {}
        self._crt_cache = {}
        self._window_icon_photo = None
        self._mono_cache = None

    def get_mono_font(self, root=None) -> str:
        if self._mono_cache:
            return self._mono_cache
        try:
            fams = set(tkfont.families(root)) if root is not None else set(tkfont.families())
        except Exception:
            fams = set()
        for cand in ("Cascadia Mono", "Consolas", "Lucida Console", "Courier New"):
            if cand in fams:
                self._mono_cache = cand
                return cand
        self._mono_cache = "Consolas"
        return "Consolas"

    def get_tk_font_family(self, root=None, fallback="Consolas"):
        return self.get_mono_font(root) or fallback

    def reload_vault_assets(self):
        self._text_cache.clear()
        self._icon_cache.clear()
        self._crt_cache.clear()

    def apply_window_icon(self, root):
        ico_path = os.path.join(BASE_DIR, "app_icon.ico")
        if os.path.isfile(ico_path):
            try:
                root.iconbitmap(ico_path)
            except Exception:
                pass
        for rel in ("templates/ui_elements/app_icon.png", "ui_elements/app_icon.png", "app_icon.png"):
            raw = ASSET_VAULT.get_bytes(rel)
            if raw:
                try:
                    with Image.open(io.BytesIO(raw)) as im:
                        icon_img = im.convert("RGBA").resize((64, 64), Image.Resampling.LANCZOS)
                        self._window_icon_photo = ImageTk.PhotoImage(icon_img)
                        root.iconphoto(True, self._window_icon_photo)
                        return True
                except Exception:
                    pass
        if os.path.isfile(ico_path):
            try:
                root.iconbitmap(ico_path)
                return True
            except Exception:
                pass
        return False

    def build_crt_bg_pil(self, w, h, scanline_strength=0.32, radial_glow=0.08, top_rgb=(2, 9, 3)) -> Image.Image:
        key = (int(w), int(h), round(scanline_strength, 2), round(radial_glow, 2), top_rgb)
        if key in self._crt_cache:
            return self._crt_cache[key]
        w = max(8, int(w))
        h = max(8, int(h))
        yy = np.linspace(-1.0, 1.0, h, dtype=np.float32)[:, None]
        xx = np.linspace(-1.0, 1.0, w, dtype=np.float32)[None, :]
        dist2 = xx * xx + yy * yy
        glow = np.clip(1.0 - 0.55 * dist2, 0.0, 1.0)
        r = np.full((h, w), top_rgb[0], dtype=np.float32) + glow * (14.0 * radial_glow * 12.0)
        g = np.full((h, w), top_rgb[1], dtype=np.float32) + glow * (140.0 * radial_glow)
        b = np.full((h, w), top_rgb[2], dtype=np.float32) + glow * (22.0 * radial_glow * 12.0)
        # Alternate subtle horizontal scanlines
        scan_mask = np.ones((h, 1), dtype=np.float32)
        scan_mask[1::3, 0] = max(0.35, 1.0 - scanline_strength)
        rgb = np.stack([r, g, b], axis=2) * scan_mask[:, :, None]
        rgb = np.clip(rgb, 0, 255).astype(np.uint8)
        pil_img = Image.fromarray(rgb, mode="RGB")
        if len(self._crt_cache) > 24:
            self._crt_cache.clear()
        self._crt_cache[key] = pil_img
        return pil_img

    def render_phosphor_text(
        self,
        text,
        font_size=22,
        color_rgb=(27, 255, 60),
        core_rgb=(180, 255, 195),
        bg_rgb=(2, 10, 3),
        padding=(8, 4),
    ):
        key = (text, font_size, color_rgb, core_rgb, bg_rgb, padding)
        if key in self._text_cache:
            return self._text_cache[key]
        try:
            font = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", int(font_size * 2))
        except Exception:
            font = ImageFont.load_default()

        probe = Image.new("RGBA", (10, 10), (0, 0, 0, 0))
        pd = ImageDraw.Draw(probe)
        bbox = pd.textbbox((0, 0), text, font=font)
        tw = max(4, bbox[2] - bbox[0])
        th = max(4, bbox[3] - bbox[1])
        px, py = padding[0] * 2, padding[1] * 2
        cw, ch = tw + px * 2, th + py * 2

        glow = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.text((px - bbox[0], py - bbox[1]), text, font=font, fill=(color_rgb[0], color_rgb[1], color_rgb[2], 235))
        bloom = glow.filter(ImageFilter.GaussianBlur(5))

        core = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        cd = ImageDraw.Draw(core)
        cd.text((px - bbox[0], py - bbox[1]), text, font=font, fill=(core_rgb[0], core_rgb[1], core_rgb[2], 255))

        base = Image.new("RGBA", (cw, ch), (bg_rgb[0], bg_rgb[1], bg_rgb[2], 255))
        comp = Image.alpha_composite(base, bloom)
        comp = Image.alpha_composite(comp, core)
        out = comp.resize((max(1, cw // 2), max(1, ch // 2)), Image.Resampling.LANCZOS)
        photo = ImageTk.PhotoImage(out)
        self._text_cache[key] = photo
        self._photo_refs.append(photo)
        return photo

    def make_stat_icon(self, kind: str, size: int = 26):
        key = (kind, size)
        if key in self._icon_cache:
            return self._icon_cache[key]
        S = size * 2
        glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        core = Image.new("RGBA", (S, S), (0, 0, 0, 0))

        def draw_vec(target, col, w):
            d = ImageDraw.Draw(target)
            c = S // 2
            if kind == "radar":
                d.ellipse((6, 6, S - 6, S - 6), outline=col, width=w)
                d.ellipse((15, 15, S - 15, S - 15), outline=col, width=max(1, w - 1))
                d.line([(c, 4), (c, S - 4)], fill=col, width=max(1, w - 1))
                d.line([(4, c), (S - 4, c)], fill=col, width=max(1, w - 1))
                d.line([(c, c), (S - 9, 10)], fill=col, width=w)
            elif kind == "tower":
                d.rectangle((14, 16, S - 14, S - 6), outline=col, width=w)
                d.rectangle((20, 8, S - 20, 16), outline=col, width=w)
                d.line([(c, 3), (c, 8)], fill=col, width=w)
                for ry in (24, 32, 40):
                    if ry < S - 8:
                        d.line([(20, ry), (S - 20, ry)], fill=col, width=max(1, w - 1))
            elif kind == "supply":
                d.rounded_rectangle((12, 12, S - 12, S - 6), radius=6, outline=col, width=w)
                d.rectangle((20, 6, S - 20, 12), outline=col, width=w)
                d.line([(c, 20), (c, S - 16)], fill=col, width=w)
                d.line([(20, c + 3), (S - 20, c + 3)], fill=col, width=w)
            else:  # sync
                d.arc((8, 8, S - 8, S - 8), start=30, end=200, fill=col, width=w)
                d.arc((8, 8, S - 8, S - 8), start=210, end=380, fill=col, width=w)
                d.ellipse((c - 5, c - 5, c + 5, c + 5), fill=col)

        draw_vec(glow, (27, 255, 60, 220), 4)
        draw_vec(core, (165, 255, 180, 255), 2)
        bg = Image.new("RGBA", (S, S), (CRT_PANEL_RGB[0], CRT_PANEL_RGB[1], CRT_PANEL_RGB[2], 255))
        comp = Image.alpha_composite(bg, glow.filter(ImageFilter.GaussianBlur(3)))
        comp = Image.alpha_composite(comp, core)
        photo = ImageTk.PhotoImage(comp.resize((size, size), Image.Resampling.LANCZOS))
        self._icon_cache[key] = photo
        self._photo_refs.append(photo)
        return photo


class PipRadarEmblem(tk.Canvas):
    """Animated circular Pip-Boy CRT radar scope (rotating sweep & pulsing blips)."""

    def __init__(self, parent, size=48, bg_color=CRT_ABYSS):
        super().__init__(parent, width=size, height=size, bg=bg_color, bd=0, highlightthickness=0)
        self.size = size
        self.angle = 0.0
        self.state = "waiting"
        self._job = None
        self._draw_scope()
        self._animate()

    def set_state(self, state: str):
        self.state = state

    def _draw_scope(self):
        self.delete("all")
        s = self.size
        c = s / 2.0
        r = s / 2.0 - 3.0
        self.create_oval(3, 3, s - 3, s - 3, fill="#020b03", outline=CRT_GREEN, width=1.5)
        self.create_oval(c - r * 0.65, c - r * 0.65, c + r * 0.65, c + r * 0.65, outline=CRT_DIM, width=1)
        self.create_oval(c - r * 0.32, c - r * 0.32, c + r * 0.32, c + r * 0.32, outline=CRT_DIM, width=1)
        self.create_line(c, 4, c, s - 4, fill=CRT_DIM, width=1)
        self.create_line(4, c, s - 4, c, fill=CRT_DIM, width=1)

        if self.state != "waiting":
            col = CRT_GREEN if self.state == "running" else CRT_AMBER
            trail_col = "#0d4a18" if self.state == "running" else "#4a3304"
            # Trailing wedge
            self.create_arc(
                4, 4, s - 4, s - 4,
                start=math.degrees(-self.angle) + 90,
                extent=42,
                fill=trail_col,
                outline="",
                style="pieslice",
            )
            rad = self.angle - math.pi / 2.0
            nx = c + r * 0.92 * math.cos(rad)
            ny = c + r * 0.92 * math.sin(rad)
            self.create_line(c, c, nx, ny, fill=col, width=2)
            # Small target blips
            if self.state == "running":
                b1 = math.sin(self.angle * 0.7) > 0.0
                if b1:
                    self.create_oval(c + 5, c - 9, c + 8, c - 6, fill=CRT_CORE, outline="")
                self.create_oval(c - 10, c + 4, c - 7, c + 7, fill=CRT_GREEN, outline="")
        self.create_oval(c - 2, c - 2, c + 2, c + 2, fill=CRT_CORE, outline="")

    def _animate(self):
        try:
            if not self.winfo_exists():
                return
        except tk.TclError:
            return
        step = 0.24 if self.state == "running" else (0.09 if self.state == "resting" else 0.0)
        if step > 0.0:
            self.angle = (self.angle + step) % (2.0 * math.pi)
            self._draw_scope()
        self._job = self.after(95 if self.state == "running" else 180, self._animate)


class PipOscilloscope(tk.Canvas):
    """Animated scrolling CRT telemetry oscilloscope on right side of header."""

    def __init__(self, parent, width=72, height=42, bg_color=CRT_ABYSS):
        super().__init__(parent, width=width, height=height, bg=bg_color, bd=0, highlightthickness=1, highlightbackground=CRT_DIM)
        self.w = width
        self.h = height
        self.state = "waiting"
        self.phase = 0.0
        self.samples = [0.0] * 24
        self._job = None
        self._render()
        self._tick()

    def set_state(self, state: str):
        self.state = state

    def _tick(self):
        try:
            if not self.winfo_exists():
                return
        except tk.TclError:
            return
        self.phase += 0.55 if self.state == "running" else (0.20 if self.state == "resting" else 0.10)
        if self.state == "running":
            v = math.sin(self.phase) * 0.42 + math.sin(self.phase * 2.3) * 0.30
            if int(self.phase * 2) % 7 == 0:
                v += 0.35
        elif self.state == "resting":
            v = math.sin(self.phase) * 0.22
        else:
            v = 0.03 * math.sin(self.phase)
        self.samples.pop(0)
        self.samples.append(max(-0.92, min(0.92, v)))
        self._render()
        self._job = self.after(90 if self.state == "running" else 170, self._tick)

    def _render(self):
        self.delete("all")
        w, h = self.w, self.h
        mid = h / 2.0
        for gx in range(12, w, 12):
            self.create_line(gx, 0, gx, h, fill="#09240e")
        self.create_line(0, mid, w, mid, fill="#0d3515")
        pts = []
        n = len(self.samples)
        for i, val in enumerate(self.samples):
            x = 2 + (w - 4) * (i / max(1, n - 1))
            y = mid - val * (h * 0.38)
            pts.extend((x, y))
        col = CRT_GREEN if self.state == "running" else (CRT_AMBER if self.state == "resting" else CRT_MID)
        if len(pts) >= 4:
            self.create_line(*pts, fill=col, width=1.6, smooth=False)
            self.create_oval(pts[-2] - 2, pts[-1] - 2, pts[-2] + 2, pts[-1] + 2, fill=CRT_CORE if self.state == "running" else col, outline="")


class PipLoadingOverlay(tk.Frame):
    """CRT modal overlay displayed while ADB/VM handshake & template decryption run."""

    def __init__(self, parent, art_factory=None, on_cancel=None):
        super().__init__(parent, bg=CRT_ABYSS, highlightthickness=2, highlightbackground=CRT_GREEN)
        self.art = art_factory
        self.on_cancel = on_cancel
        self.active = False
        self.progress = 0.0
        self.status_text = "INITIALIZING TERMLINK..."
        self._spin_angle = 0.0
        self._anim_job = None

        inner = tk.Frame(self, bg=CRT_PANEL, padx=26, pady=20, highlightthickness=1, highlightbackground=CRT_DIM)
        inner.pack(fill="both", expand=True, padx=10, pady=10)

        tk.Label(
            inner, text=">_ TERMLINK BRIDGE INITIALIZATION",
            bg=CRT_PANEL, fg=CRT_GREEN, font=("Consolas", 11, "bold"),
        ).pack(pady=(0, 10))

        self.radar_canvas = tk.Canvas(inner, width=84, height=84, bg=CRT_ABYSS, bd=0, highlightthickness=1, highlightbackground=CRT_DIM)
        self.radar_canvas.pack(pady=(0, 12))

        self.status_lbl = tk.Label(
            inner, text=self.status_text, bg=CRT_PANEL, fg=CRT_CORE,
            font=("Consolas", 9, "bold"), wraplength=390,
        )
        self.status_lbl.pack(pady=(0, 8))

        self.bar_canvas = tk.Canvas(inner, width=360, height=20, bg=CRT_ABYSS, bd=0, highlightthickness=1, highlightbackground=CRT_MID)
        self.bar_canvas.pack(pady=(0, 12))

        self.cancel_btn = PipButton(inner, self.art, "✕ ABORT HANDSHAKE", self._cancel_clicked, width=190, height=30, palette="red", font_size=9)
        self.cancel_btn.pack()

    def show(self, status_text="Connecting transport..."):
        self.active = True
        self.progress = 0.05
        self.status_text = sanitize_stealth_text(status_text)
        self.status_lbl.configure(text=self.status_text, fg=CRT_CORE)
        self._redraw_bar()
        self.place(relx=0.5, rely=0.5, anchor="center", width=460, height=290)
        self.lift()
        self._animate()

    def update_progress(self, ratio: float, status_text: str):
        self.progress = max(0.0, min(1.0, float(ratio)))
        self.status_text = sanitize_stealth_text(status_text)
        self.status_lbl.configure(text=self.status_text, fg=CRT_CORE)
        self._redraw_bar()
        if self.progress >= 1.0:
            self.after(220, self.hide)

    def show_error(self, err_msg: str):
        self.status_text = sanitize_stealth_text(err_msg)
        self.status_lbl.configure(text=self.status_text, fg=CRT_RED)
        self._redraw_bar(error=True)
        self.after(2600, self.hide)

    def hide(self):
        self.active = False
        if self._anim_job is not None:
            try:
                self.after_cancel(self._anim_job)
            except Exception:
                pass
            self._anim_job = None
        self.place_forget()

    def _cancel_clicked(self):
        if callable(self.on_cancel):
            self.on_cancel()
        self.hide()

    def _redraw_bar(self, error=False):
        c = self.bar_canvas
        c.delete("all")
        segs = 20
        lit = int(round(self.progress * segs))
        fill_col = CRT_RED if error else CRT_GREEN
        pad = 3
        sw = (360 - pad * 2) / segs
        for i in range(segs):
            x1 = pad + i * sw + 1
            x2 = pad + (i + 1) * sw - 2
            col = fill_col if i < lit else "#071d0b"
            c.create_rectangle(x1, 3, x2, 17, fill=col, outline="")

    def _animate(self):
        if not self.active:
            return
        c = self.radar_canvas
        c.delete("all")
        c.create_oval(6, 6, 78, 78, outline=CRT_DIM, width=1.5)
        c.create_oval(22, 22, 62, 62, outline=CRT_DIM, width=1)
        c.create_line(42, 6, 42, 78, fill=CRT_DIM)
        c.create_line(6, 42, 78, 42, fill=CRT_DIM)
        rad = math.radians(self._spin_angle)
        nx = 42 + 34 * math.cos(rad)
        ny = 42 + 34 * math.sin(rad)
        c.create_line(42, 42, nx, ny, fill=CRT_GREEN, width=2)
        c.create_oval(nx - 2.5, ny - 2.5, nx + 2.5, ny + 2.5, fill=CRT_CORE, outline="")
        self._spin_angle = (self._spin_angle + 18) % 360
        self._anim_job = self.after(70, self._animate)


class PipPanel(tk.Frame):
    """Fallout Pip-Boy chamfered CRT frame with corner brackets & title cutout."""

    def __init__(self, parent, title="", bg_outer=CRT_ABYSS, bg_inner=CRT_PANEL, pad_x=12, pad_y=12, height=None, **kwargs):
        if height is not None:
            kwargs["height"] = height
        super().__init__(parent, bg=bg_outer, **kwargs)
        self._title = title
        self._bg_outer = bg_outer
        self._bg_inner = bg_inner
        if height is not None:
            self.pack_propagate(False)
            self.grid_propagate(False)
        self._canvas = tk.Canvas(
            self,
            bg=bg_outer,
            bd=0,
            highlightthickness=0,
            width=120,
            height=height if height is not None else 120,
        )
        self._canvas.pack(fill="both", expand=True)

        top_pad = 18 if title else pad_y
        self.inner = tk.Frame(self._canvas, bg=bg_inner)
        self._win_id = self._canvas.create_window(pad_x, top_pad, anchor="nw", window=self.inner)
        self._pad_x = pad_x
        self._top_pad = top_pad
        self._bot_pad = pad_y
        self._last_size = (0, 0)
        self._canvas.bind("<Configure>", self._redraw)

    def _redraw(self, event):
        w, h = int(event.width), int(event.height)
        if w < 30 or h < 30:
            return
        self._canvas.coords(self._win_id, self._pad_x, self._top_pad)
        self._canvas.itemconfigure(
            self._win_id,
            width=max(10, w - self._pad_x * 2),
            height=max(10, h - self._top_pad - self._bot_pad),
        )
        if (w, h) == self._last_size:
            return
        self._last_size = (w, h)
        c = self._canvas
        c.delete("frame_gfx")
        m = 4
        y_top = 8 if self._title else m
        c.create_rectangle(m, y_top, w - m, h - m, fill=self._bg_inner, outline=CRT_DIM, width=1, tags="frame_gfx")
        c.create_rectangle(m + 2, y_top + 2, w - m - 2, h - m - 2, outline="#0a2910", width=1, tags="frame_gfx")

        # Corner tactical brackets
        bl = 12
        for x, y, dx, dy in (
            (m, y_top, 1, 1),
            (w - m, y_top, -1, 1),
            (m, h - m, 1, -1),
            (w - m, h - m, -1, -1),
        ):
            c.create_line(x, y, x + dx * bl, y, fill=CRT_GREEN, width=2, tags="frame_gfx")
            c.create_line(x, y, x, y + dy * bl, fill=CRT_GREEN, width=2, tags="frame_gfx")

        if self._title:
            tag_txt = f" [ {self._title} ] "
            tx = m + 18
            tw = len(tag_txt) * 7 + 8
            c.create_rectangle(tx - 4, 0, tx + tw, 16, fill=self._bg_outer, outline="", tags="frame_gfx")
            c.create_text(tx, 8, text=tag_txt, anchor="w", fill=CRT_GREEN, font=("Consolas", 8, "bold"), tags="frame_gfx")


class PipButton(tk.Canvas):
    """Bevelled Pip-Boy CRT button with inverted high-contrast phosphor hover."""

    PALETTES = {
        "green": {"bg": "#061b09", "fg": CRT_GREEN, "bd": CRT_GREEN, "hov_bg": CRT_GREEN, "hov_fg": "#010501"},
        "amber": {"bg": "#1a1100", "fg": CRT_AMBER, "bd": CRT_AMBER, "hov_bg": CRT_AMBER, "hov_fg": "#010501"},
        "red":   {"bg": "#1f0606", "fg": CRT_RED,   "bd": CRT_RED,   "hov_bg": CRT_RED,   "hov_fg": "#010501"},
        "dim":   {"bg": "#040d05", "fg": CRT_MID,   "bd": CRT_DIM,   "hov_bg": CRT_MID,   "hov_fg": "#010501"},
    }

    def __init__(self, parent, art_factory, text, command, width=160, height=38, palette="green", font_size=10, bg_color=CRT_PANEL):
        super().__init__(parent, width=width, height=height, bg=bg_color, bd=0, highlightthickness=0, cursor="hand2")
        self.art = art_factory
        self._text = text
        self.command = command
        self._btn_w = width
        self._btn_h = height
        self._palette_name = palette if palette in self.PALETTES else "green"
        self._font_size = font_size
        self._state = "normal"
        self._hovered = False
        self._draw()
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)

    def _draw(self):
        self.delete("all")
        w, h = self._btn_w, self._btn_h
        p = self.PALETTES[self._palette_name]
        if self._state != "normal":
            bg, fg, bd = "#030904", "#114019", "#0a2710"
        elif self._hovered:
            bg, fg, bd = p["hov_bg"], p["hov_fg"], CRT_CORE
        else:
            bg, fg, bd = p["bg"], p["fg"], p["bd"]

        cham = 6
        poly = (cham, 1, w - 2, 1, w - 2, h - cham - 1, w - cham - 2, h - 2, 1, h - 2, 1, cham)
        self.create_polygon(*poly, fill=bg, outline=bd, width=1.5)
        # Corner ticks
        if self._state == "normal":
            tick_col = fg if self._hovered else bd
            self.create_line(w - 10, 4, w - 4, 4, fill=tick_col, width=1.5)
            self.create_line(w - 4, 4, w - 4, 10, fill=tick_col, width=1.5)
        self.create_text(w // 2, h // 2, text=self._text, fill=fg, font=("Consolas", self._font_size, "bold"))

    def set_text(self, text, palette=None, **_kwargs):
        self._text = text
        if palette and palette in self.PALETTES:
            self._palette_name = palette
        self._draw()

    def set_state(self, state):
        self._state = state
        self.configure(cursor="hand2" if state == "normal" else "arrow")
        if state != "normal":
            self._hovered = False
        self._draw()

    def _on_enter(self, _e):
        if self._state == "normal":
            self._hovered = True
            self._draw()

    def _on_leave(self, _e):
        if self._hovered:
            self._hovered = False
            self._draw()

    def _on_click(self, _e):
        if self._state == "normal" and callable(self.command):
            self.command()


class SectorRadar(tk.Frame):
    """20-node horizontal Pip-Boy sector progress strip."""

    def __init__(self, parent, art_factory=None, bg_outer=CRT_ABYSS, bg_inner=CRT_PANEL):
        super().__init__(parent, bg=bg_outer)
        self.art = art_factory
        self._current_stage = 0
        self._retreat_at = 0

        bar = PipPanel(self, title="SECTOR NODE ARRAY", bg_outer=bg_outer, bg_inner=bg_inner, pad_x=10, pad_y=6, height=56)
        bar.pack(fill="x")
        inner = bar.inner

        row = tk.Frame(inner, bg=bg_inner)
        row.pack(fill="both", expand=True)

        self.cells = {}
        for m in range(1, 21):
            is_gate = m in (5, 10, 15, 20)
            cell = tk.Label(
                row,
                text=f"{m:02d}",
                bg="#031005" if not is_gate else "#0a1904",
                fg=CRT_MID if not is_gate else CRT_AMBER,
                font=("Consolas", 8, "bold"),
                pady=3,
                highlightthickness=1,
                highlightbackground=CRT_DIM,
            )
            cell.pack(side="left", fill="x", expand=True, padx=1)
            self.cells[m] = cell

        self.stage_var = tk.StringVar(value="STANDBY")
        self.stage_lbl = tk.Label(
            row, textvariable=self.stage_var, width=12, anchor="e",
            bg=bg_inner, fg=CRT_GREEN, font=("Consolas", 9, "bold"),
        )
        self.stage_lbl.pack(side="right", padx=(8, 2))
        self._refresh_cells()

    def update_stage(self, stage: int, retreat_at: int = None):
        if stage is not None:
            self._current_stage = max(0, min(20, int(stage)))
        if retreat_at is not None:
            self._retreat_at = max(0, int(retreat_at))
        self._refresh_cells()

    def update_retreat(self, retreat_at: int):
        self._retreat_at = max(0, int(retreat_at))
        self._refresh_cells()

    def _refresh_cells(self):
        cur = self._current_stage
        ret = self._retreat_at
        for m in range(1, 21):
            lbl = self.cells[m]
            is_gate = m in (5, 10, 15, 20)
            if cur > 0 and m == cur:
                lbl.configure(bg=CRT_GREEN, fg="#010501", highlightbackground=CRT_CORE, text=f"{m:02d}")
            elif cur > 0 and m < cur:
                lbl.configure(bg="#0a3312", fg=CRT_CORE, highlightbackground=CRT_MID, text=f"{m:02d}")
            elif ret > 0 and m == ret:
                lbl.configure(bg="#1f1400", fg=CRT_AMBER, highlightbackground=CRT_AMBER, text="RET")
            elif is_gate:
                lbl.configure(bg="#0a1604", fg=CRT_AMBER, highlightbackground="#3d2c05", text=f"{m:02d}")
            else:
                lbl.configure(bg="#031005", fg="#146e24", highlightbackground=CRT_DIM, text=f"{m:02d}")

        if cur > 0:
            self.stage_var.set(f"NODE {cur:02d}/20")
            self.stage_lbl.configure(fg=CRT_GREEN)
        elif ret > 0:
            self.stage_var.set(f"EXIT @ N{ret:02d}")
            self.stage_lbl.configure(fg=CRT_AMBER)
        else:
            self.stage_var.set("STANDBY")
            self.stage_lbl.configure(fg=CRT_MID)


class CrtTerminal(tk.Frame):
    """Pip-Boy phosphor-green CRT stdout viewer with scanline backdrop, selection & scroll."""

    def __init__(self, parent, art_factory, font=("Consolas", 9), bg=CRT_ABYSS, **kwargs):
        super().__init__(parent, bg=bg, **kwargs)
        self.art = art_factory
        self.default_font = font
        self.bg_color = bg
        self.tags = {}
        self.lines = [[]]
        self.line_height = 18
        self.top_line_idx = 0
        self.yscrollcommand = None
        self.bg_enabled = True
        self.font_obj = tkfont.Font(font=self.default_font) if isinstance(self.default_font, (tuple, str)) else self.default_font

        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        self.canvas.pack(fill="both", expand=True)

        self._bg_photo = None
        self._bg_item = None
        self._text_items = []
        self._last_w, self._last_h = 0, 0
        self._pending_size = (0, 0)
        self._resize_job = None
        self._sel_start_idx = None
        self._sel_end_idx = None
        self._sel_box_items = []

        self.canvas.bind("<Configure>", self._on_resize)
        self.canvas.bind("<MouseWheel>", self._on_mousewheel)
        self.canvas.bind("<ButtonPress-1>", self._on_click)
        self.canvas.bind("<B1-Motion>", self._on_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_release)

    def tag_configure(self, tag, foreground=CRT_GREEN, font=None):
        f = font or self.default_font
        self.tags[tag] = {"fg": foreground, "font": f}

    def toggle_bg(self):
        self.bg_enabled = not self.bg_enabled
        if self._bg_item:
            self.canvas.itemconfigure(self._bg_item, state="normal" if self.bg_enabled else "hidden")
        return self.bg_enabled

    def set_yscrollcommand(self, cmd):
        self.yscrollcommand = cmd
        self._update_scrollbar()

    def _on_resize(self, event):
        w, h = event.width, event.height
        if w < 10 or h < 10:
            return
        if (w, h) != (self._last_w, self._last_h):
            self._pending_size = (w, h)
            if self._resize_job:
                self.after_cancel(self._resize_job)
            self._resize_job = self.after(60, self._render_bg)

    def _render_bg(self):
        self._resize_job = None
        w, h = self._pending_size
        if w < 10 or h < 10 or (w, h) == (self._last_w, self._last_h):
            return
        self._last_w, self._last_h = w, h
        pil = self.art.build_crt_bg_pil(w, h, scanline_strength=0.38, radial_glow=0.06, top_rgb=(2, 8, 3))
        self._bg_photo = ImageTk.PhotoImage(pil)
        if self._bg_item:
            self.canvas.itemconfigure(self._bg_item, image=self._bg_photo)
        else:
            self._bg_item = self.canvas.create_image(0, 0, anchor="nw", image=self._bg_photo)
            self.canvas.tag_lower(self._bg_item)
        if not self.bg_enabled and self._bg_item:
            self.canvas.itemconfigure(self._bg_item, state="hidden")
        self._render_text()

    def _total_lines(self):
        return len(self.lines)

    def _visible_capacity(self):
        h = self.canvas.winfo_height()
        if h <= 20:
            return 24
        return max(1, (h - 14) // self.line_height)

    def _update_scrollbar(self):
        if not self.yscrollcommand:
            return
        total = max(1, self._total_lines())
        cap = self._visible_capacity()
        if total <= cap:
            self.yscrollcommand(0.0, 1.0)
        else:
            first = self.top_line_idx / total
            last = min(1.0, (self.top_line_idx + cap) / total)
            self.yscrollcommand(first, last)

    def yview(self, *args):
        if not args:
            return (0.0, 1.0)
        action = args[0]
        total = self._total_lines()
        cap = self._visible_capacity()
        max_top = max(0, total - cap)
        if action == "moveto":
            self.top_line_idx = max(0, min(max_top, int(float(args[1]) * total)))
        elif action == "scroll":
            amt, unit = int(args[1]), args[2]
            step = amt * max(1, cap // 2) if unit == "pages" else amt
            self.top_line_idx = max(0, min(max_top, self.top_line_idx + step))
        self._render_text()
        self._update_scrollbar()

    def see(self, index):
        if index == "end":
            max_top = max(0, self._total_lines() - self._visible_capacity())
            self.top_line_idx = max_top
            self._render_text()
            self._update_scrollbar()

    def _on_mousewheel(self, event):
        delta = -1 if event.delta > 0 else 1
        self.yview("scroll", delta * 3, "units")
        return "break"

    def _y_to_line_idx(self, y):
        rel = max(0, (y - 8) // self.line_height)
        return max(0, min(len(self.lines) - 1, self.top_line_idx + rel))

    def _on_click(self, event):
        self.canvas.focus_set()
        idx = self._y_to_line_idx(event.y)
        self._sel_start_idx = idx
        self._sel_end_idx = idx
        self._render_selection()

    def _on_drag(self, event):
        if self._sel_start_idx is None:
            return
        self._sel_end_idx = self._y_to_line_idx(event.y)
        self._render_selection()

    def _on_release(self, event):
        if self._sel_start_idx is not None:
            self._sel_end_idx = self._y_to_line_idx(event.y)
            self._render_selection()

    def _render_selection(self):
        for item in self._sel_box_items:
            self.canvas.delete(item)
        self._sel_box_items.clear()
        if self._sel_start_idx is None or self._sel_end_idx is None:
            return
        start = min(self._sel_start_idx, self._sel_end_idx)
        end = max(self._sel_start_idx, self._sel_end_idx)
        cap = self._visible_capacity()
        w = max(self.canvas.winfo_width(), 200)
        for idx in range(max(start, self.top_line_idx), min(end + 1, self.top_line_idx + cap)):
            y1 = 8 + (idx - self.top_line_idx) * self.line_height
            box = self.canvas.create_rectangle(6, y1 - 1, w - 6, y1 + self.line_height - 2, fill="#0c3a14", outline="", tags="sel_box")
            self._sel_box_items.append(box)
        if self._bg_item:
            self.canvas.tag_lower(self._bg_item)
        for box in self._sel_box_items:
            if self._bg_item:
                self.canvas.tag_raise(box, self._bg_item)
        for t in self._text_items:
            self.canvas.tag_raise(t)

    def get(self, start_str, end_str):
        if self._sel_start_idx is not None and self._sel_end_idx is not None:
            s = min(self._sel_start_idx, self._sel_end_idx)
            e = max(self._sel_start_idx, self._sel_end_idx)
            return "\n".join("".join(seg for seg, _ in self.lines[i]) for i in range(s, min(e + 1, len(self.lines))))
        return "\n".join("".join(seg for seg, _ in line) for line in self.lines).strip()

    def delete(self, start_str, end_str):
        self.lines = [[]]
        self.top_line_idx = 0
        self._sel_start_idx = None
        self._sel_end_idx = None
        self._render_text()
        self._update_scrollbar()

    def _char_width(self):
        try:
            cw = self.font_obj.measure("M")
            if cw > 0:
                return cw
        except Exception:
            pass
        return 7.5

    def insert_runs(self, runs):
        w = self.canvas.winfo_width()
        max_px = max(240, w - 24) if w > 50 else 580
        avg_cw = self._char_width()
        wrap_limit = max(28, int(max_px / avg_cw) - 2)
        if not self.lines:
            self.lines = [[]]
        for text, tag in runs:
            parts = str(text).split("\n")
            for p_idx, part in enumerate(parts):
                if p_idx > 0:
                    self.lines.append([])
                rem = part
                while rem:
                    cur_len = sum(len(s) for s, _ in self.lines[-1])
                    space = wrap_limit - cur_len
                    if space <= 0:
                        self.lines.append([])
                        space = wrap_limit
                    if len(rem) <= space:
                        self.lines[-1].append((rem, tag))
                        rem = ""
                    else:
                        split_at = rem.rfind(" ", 1, space + 1)
                        if split_at <= 0:
                            split_at = space
                        chunk = rem[:split_at].rstrip()
                        if chunk:
                            self.lines[-1].append((chunk, tag))
                        rem = rem[split_at:].lstrip()
                        if rem:
                            self.lines.append([])
        if len(self.lines) > MAX_LOG_LINES:
            drop = len(self.lines) - MAX_LOG_LINES
            self.lines = self.lines[drop:]
            self.top_line_idx = max(0, self.top_line_idx - drop)

    def configure(self, **kwargs):
        pass

    def _render_text(self):
        for item in self._text_items:
            self.canvas.delete(item)
        self._text_items.clear()
        self._render_selection()
        cap = self._visible_capacity()
        start = self.top_line_idx
        end = min(len(self.lines), start + cap)
        y = 8
        for idx in range(start, end):
            line = self.lines[idx]
            x = 12
            for seg, tag in line:
                if not seg:
                    continue
                cfg = self.tags.get(tag, {"fg": CRT_GREEN, "font": self.default_font})
                tid = self.canvas.create_text(x, y, anchor="nw", text=seg, fill=cfg["fg"], font=cfg["font"])
                self._text_items.append(tid)
                bbox = self.canvas.bbox(tid)
                if bbox:
                    x = bbox[2]
            y += self.line_height

    def bind_view(self, sequence, func):
        self.canvas.bind(sequence, func)


# ==================== PIP-BOY ACCESS TERMINAL ====================
class AccessGateScreen(tk.Frame):
    """Fallout Pip-Boy CRT Terminal Auth Gate (with blinking cursor quote & Machine Key check)."""

    def __init__(self, root, on_unlock, art_factory):
        super().__init__(root, bg=CRT_ABYSS)
        self.root = root
        self.on_unlock = on_unlock
        self.art = art_factory
        self.attempts = 0
        self.checking = False
        self._bg_photo = None
        self._last_size = (0, 0)
        self._cursor_on = True
        self._cursor_job = None
        self.machine_key = UserIdentity.get_machine_key()

        self.root.title("iykyk // TERMLINK ACCESS")
        self.root.geometry("620x520")
        self.root.minsize(520, 440)
        self.root.configure(bg=CRT_ABYSS)

        self.pack(fill="both", expand=True)
        if os.environ.get("IYKYK_HOTPATCH_ACTIVE") and not RemoteSecurityManager.webhook_url:
            try:
                if GIST_PASSWORD_RAW_URL.startswith("http"):
                    sep = "&" if "?" in GIST_PASSWORD_RAW_URL else "?"
                    req = urllib.request.Request(
                        f"{GIST_PASSWORD_RAW_URL}{sep}t={int(time.time())}",
                        headers={"User-Agent": f"iykyk/{CURRENT_VERSION}", "Cache-Control": "no-cache"},
                    )
                    with open_url_safe(req, timeout=6.0) as resp:
                        RemoteSecurityManager.parse_server_config(resp.read().decode("utf-8"))
            except Exception:
                pass

        self._build_ui()
        self._cursor_job = self.after(520, self._blink_cursor)
        if "--hotpatch-resume" in sys.argv:
            self.after(250, self._verify_code)

    def _build_ui(self):
        self.canvas = tk.Canvas(self, bg=CRT_ABYSS, bd=0, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self._bg_item = self.canvas.create_image(0, 0, anchor="nw")

        # Outer & corner border items drawn dynamically in _on_resize
        disp_ver = HotPatchManager.peek_staged_version()
        self._hdr_bar = self.canvas.create_text(
            28, 28, anchor="nw",
            text=f"ROBCO TERMLINK // iykyk v{disp_ver} // {UserIdentity.get_visual_tag()}",
            fill=CRT_MID, font=("Consolas", 9, "bold"),
        )
        self._hdr_right = self.canvas.create_text(
            592, 28, anchor="ne",
            text="[VAULT: LOCKED]",
            fill=CRT_AMBER, font=("Consolas", 9, "bold"),
        )

        # Signature CRT Quote matching user reference screenshot
        self._quote_item = self.canvas.create_text(
            36, 62, anchor="nw",
            text='"TERMINAL GREEN IS FOR THOSE OF\nUS WHO WANT TO DRESS LIKE A SYSTEM\nBEHIND A SYSTEM."',
            fill=CRT_GREEN, font=("Consolas", 14, "bold"),
        )
        self._cursor_item = self.canvas.create_rectangle(256, 108, 270, 130, fill=CRT_GREEN, outline="")

        # Boxed Machine Auth Key
        self.key_box = tk.Frame(
            self.canvas,
            bg=CRT_PANEL,
            highlightbackground=CRT_GREEN,
            highlightthickness=1,
            padx=16,
            pady=8,
        )
        tk.Label(
            self.key_box,
            text="> LOCAL NODE IDENTIFIER [AUTH KEY]:",
            font=("Consolas", 8, "bold"),
            fg=CRT_MID,
            bg=CRT_PANEL,
        ).pack(anchor="w", pady=(0, 4))

        key_row = tk.Frame(self.key_box, bg=CRT_PANEL)
        key_row.pack(fill="x")
        self.key_val_lbl = tk.Label(
            key_row,
            text=self.machine_key,
            font=("Consolas", 16, "bold"),
            fg=CRT_CORE,
            bg=CRT_PANEL,
        )
        self.key_val_lbl.pack(side="left")

        self.copy_btn = PipButton(
            key_row, self.art, "COPY KEY", self._copy_key,
            width=108, height=28, palette="green", font_size=9, bg_color=CRT_PANEL,
        )
        self.copy_btn.pack(side="right")

        self._key_win = self.canvas.create_window(310, 232, anchor="center", window=self.key_box)

        self._inst_1 = self.canvas.create_text(
            310, 310, anchor="center",
            text="SEND IDENTIFIER TO:",
            fill=CRT_MID, font=("Consolas", 9, "bold"),
        )
        self._inst_2 = self.canvas.create_text(
            310, 332, anchor="center",
            text="'YOU KNOW WHO'",
            fill=CRT_CORE, font=("Consolas", 11, "bold"),
        )
        self._feedback_item = self.canvas.create_text(
            310, 372, anchor="center",
            text="> READY TO AUTHENTICATE NODE",
            fill=CRT_GREEN, font=("Consolas", 9, "bold"),
        )

        self.auth_btn = PipButton(
            self.canvas, self.art, "▶  AUTHENTICATE NODE", self._verify_code,
            width=270, height=40, palette="green", font_size=11, bg_color=CRT_ABYSS,
        )
        self._btn_win = self.canvas.create_window(310, 434, anchor="center", window=self.auth_btn)

        self.canvas.bind("<Configure>", self._on_resize)

    def _blink_cursor(self):
        try:
            if not self.winfo_exists():
                return
        except tk.TclError:
            return
        self._cursor_on = not self._cursor_on
        self.canvas.itemconfigure(self._cursor_item, state="normal" if self._cursor_on else "hidden")
        self._cursor_job = self.after(520, self._blink_cursor)

    def _refresh_btn_visual(self):
        if self.checking:
            self.auth_btn.set_text("HANDSHAKING...", palette="amber")
            self.auth_btn.set_state("disabled")
        else:
            self.auth_btn.set_text("▶  AUTHENTICATE NODE", palette="green")
            self.auth_btn.set_state("normal")

    def _copy_key(self):
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(self.machine_key)
            self.root.update()
            self._set_feedback("> IDENTIFIER COPIED TO CLIPBOARD", colour=CRT_CORE)
            self.copy_btn.set_text("COPIED ✓")
            self.after(1800, lambda: self.copy_btn.set_text("COPY KEY") if self.winfo_exists() else None)
        except Exception:
            pass

    def _set_feedback(self, text, colour=CRT_GREEN):
        self.canvas.itemconfigure(self._feedback_item, text=text, fill=colour)

    def _on_resize(self, event):
        w, h = int(event.width), int(event.height)
        if w < 200 or h < 200:
            return
        if (w, h) != self._last_size:
            self._last_size = (w, h)
            pil = self.art.build_crt_bg_pil(w, h, scanline_strength=0.35, radial_glow=0.07, top_rgb=(1, 7, 2))
            self._bg_photo = ImageTk.PhotoImage(pil)
            self.canvas.itemconfigure(self._bg_item, image=self._bg_photo)

            self.canvas.delete("gate_chrome")
            m = 10
            self.canvas.create_rectangle(m, m, w - m, h - m, outline=CRT_GREEN, width=2, tags="gate_chrome")
            self.canvas.create_rectangle(m + 4, m + 4, w - m - 4, h - m - 4, outline=CRT_DIM, width=1, tags="gate_chrome")
            # Header divider line
            self.canvas.create_line(m + 4, 48, w - m - 4, 48, fill=CRT_DIM, width=1, tags="gate_chrome")

            self.canvas.coords(self._hdr_bar, 24, 21)
            self.canvas.coords(self._hdr_right, w - 24, 21)

            cx = w * 0.5
            qx = max(28, int((w - 500) * 0.5))
            self.canvas.coords(self._quote_item, qx, 66)
            qb = self.canvas.bbox(self._quote_item)
            if qb:
                last_line_w = self._measure_last_quote_w()
                self.canvas.coords(self._cursor_item, qx + last_line_w + 8, qb[3] - 20, qx + last_line_w + 21, qb[3] - 2)
                self.canvas.tag_raise(self._cursor_item)

            kw = min(520, max(360, int(w * 0.78)))
            self.canvas.coords(self._key_win, cx, max(235, int(h * 0.48)))
            self.canvas.itemconfigure(self._key_win, width=kw)
            self.canvas.coords(self._inst_1, cx, max(315, int(h * 0.63)))
            self.canvas.coords(self._inst_2, cx, max(338, int(h * 0.675)))
            self.canvas.coords(self._feedback_item, cx, max(376, int(h * 0.75)))
            self.canvas.coords(self._btn_win, cx, max(430, int(h * 0.865)))
            self.canvas.tag_lower(self._bg_item)

    def _measure_last_quote_w(self):
        try:
            f = tkfont.Font(family="Consolas", size=14, weight="bold")
            return f.measure('BEHIND A SYSTEM."')
        except Exception:
            return 190

    def _verify_code(self):
        if self.checking:
            return
        self.checking = True
        self._refresh_btn_visual()
        self._set_feedback("> CONTACTING REMOTE CONFIG MANIFEST...", colour=CRT_AMBER)
        threading.Thread(target=self._check_worker, daemon=True).start()

    def _check_worker(self):
        valid_codes = []
        asset_key = FALLBACK_ASSET_KEY
        half_stamina_default = False
        phantom_castle_default = True
        network_error = None
        mkey = self.machine_key
        hw = UserIdentity.get_hardware_id()

        if GIST_PASSWORD_RAW_URL.startswith("http"):
            try:
                sep = "&" if "?" in GIST_PASSWORD_RAW_URL else "?"
                nocache_url = f"{GIST_PASSWORD_RAW_URL}{sep}t={int(time.time())}"
                req = urllib.request.Request(
                    nocache_url,
                    headers={
                        "User-Agent": f"iykyk/{CURRENT_VERSION}",
                        "Cache-Control": "no-cache",
                    },
                )
                with open_url_safe(req, timeout=8) as resp:
                    raw_text = resp.read().decode("utf-8")
                valid_codes, asset_key, half_stamina_default, phantom_castle_default, webhook, banned, allowed = RemoteSecurityManager.parse_server_config(raw_text)

                if RemoteSecurityManager.is_kill_all_active():
                    reason = RemoteSecurityManager.kill_reason or "NETWORK OFFLINE // MAINTENANCE LOCKDOWN"
                    self.root.after(0, lambda r=reason: self._handle_result(False, None, f"ERR // {r}", False, True))
                    return

                legacy_mkey = UserIdentity.get_legacy_machine_key()
                if RemoteSecurityManager.is_banned(mkey, hw, legacy_mkey):
                    self.root.after(0, lambda: self._handle_result(False, None, "ERR // ACCESS REVOKED BY OPERATOR", False, True))
                    return

                if not RemoteSecurityManager.is_allowed(mkey, hw, legacy_mkey):
                    msg = f"ERR // KEY {mkey} NOT WHITELISTED"
                    self.root.after(0, lambda: self._handle_result(False, None, msg, False, True))
                    return

            except Exception as e:
                err_msg = str(e)
                self.root.after(0, lambda err=err_msg: self._handle_result(False, err, None, False, True))
                return
        else:
            valid_codes = [FALLBACK_ACCESS_CODE]

        matched = True
        vault_error = None
        try:
            if not ASSET_VAULT.unlock(asset_key):
                matched = False
                vault_error = "ERR // INVALID ASSET KEY"
            else:
                UserIdentity.save(mkey)
                if RemoteSecurityManager.webhook_url:
                    disp_ver = HotPatchManager.peek_staged_version(asset_key)
                    DiscordTelemetry.send_activity(
                        RemoteSecurityManager.webhook_url,
                        mkey,
                        hw,
                        f"iykyk v{disp_ver}",
                        "Node Unlocked"
                    )
        except Exception as exc:
            matched = False
            vault_error = f"ERR // VAULT: {exc}"

        self.root.after(0, lambda: self._handle_result(matched, network_error, vault_error, half_stamina_default, phantom_castle_default))

    def _handle_result(self, matched, network_error, vault_error, half_stamina_default, phantom_castle_default=True):
        self.checking = False
        self._refresh_btn_visual()

        if matched:
            if self._cursor_job is not None:
                try:
                    self.after_cancel(self._cursor_job)
                except Exception:
                    pass
            try:
                self.art.reload_vault_assets()
                self.art.apply_window_icon(self.root)
            except Exception:
                pass
            self._set_feedback("> ACCESS GRANTED // MOUNTING TERMLINK...", colour=CRT_CORE)
            self.root.after(320, lambda: (self.destroy(), self.on_unlock(half_stamina_default, phantom_castle_default)))
            return

        self.attempts += 1
        if vault_error:
            self._set_feedback(f"> {vault_error}", colour=CRT_RED)
        elif network_error:
            self._set_feedback("> ERR // MANIFEST UNREACHABLE - CHECK LINK", colour=CRT_RED)
        else:
            self._set_feedback(f"> ERR // AUTH FAILED ({self.attempts})", colour=CRT_RED)


# ==================== SEQ MATRIX MODAL (PIP-BOY) ====================
class SeqMatrixDialog(tk.Toplevel):
    """Per-node (01..20) Unit Set / ACT-A / ACT-B configuration matrix."""

    UNIT_MAP = [("KEEP", "Keep"), ("SET-1", "Team 1"), ("SET-2", "Team 2"), ("SET-3", "Team 3")]
    TOGGLE_MAP = [("KEEP", "Keep"), ("ON", "ON"), ("OFF", "OFF")]

    def __init__(self, parent, current_strategy, on_save):
        super().__init__(parent)
        self.title("iykyk // SEQ-MATRIX [N01-N20]")
        self.geometry("515x725")
        self.minsize(485, 685)
        self.configure(bg=CRT_ABYSS)
        self.transient(parent)

        self.on_save = on_save
        self.vars = {}

        u_rev = {v: k for k, v in self.UNIT_MAP}
        t_rev = {v: k for k, v in self.TOGGLE_MAP}

        st = ttk.Style()
        st.configure(
            "Matrix.TCombobox",
            fieldbackground=CRT_BG, background=CRT_PANEL, foreground=CRT_GREEN,
            arrowcolor=CRT_GREEN, bordercolor=CRT_DIM, selectbackground=CRT_GREEN,
            selectforeground="#010501", padding=1,
        )
        st.map(
            "Matrix.TCombobox",
            fieldbackground=[("disabled", "#020702"), ("readonly", CRT_BG)],
            foreground=[("disabled", "#114518"), ("readonly", CRT_GREEN)],
            bordercolor=[("focus", CRT_GREEN), ("readonly", CRT_MID)],
            background=[("readonly", CRT_PANEL), ("active", CRT_WELL)],
        )

        tk.Frame(self, bg=CRT_GREEN, height=2).pack(fill="x")
        hdr = tk.Frame(self, bg=CRT_PANEL, padx=14, pady=7, highlightthickness=1, highlightbackground=CRT_DIM)
        hdr.pack(fill="x", padx=10, pady=(8, 4))
        tk.Label(
            hdr,
            text=">_ SEQ-MATRIX // PER-NODE EXECUTION RULES",
            bg=CRT_PANEL, fg=CRT_GREEN, font=("Consolas", 11, "bold"),
        ).pack(anchor="w")
        tk.Label(
            hdr,
            text="UNIT = pre-sync team swipe  |  ACT-A / ACT-B = ON/OFF toggles",
            bg=CRT_PANEL, fg=CRT_MID, font=("Consolas", 8),
        ).pack(anchor="w", pady=(1, 0))

        # Pack bottom buttons FIRST so they are never clipped on shorter displays
        btns = tk.Frame(self, bg=CRT_PANEL, padx=14, pady=8, highlightthickness=1, highlightbackground=CRT_DIM)
        btns.pack(fill="x", side="bottom", padx=10, pady=(4, 8))
        tk.Button(
            btns, text="[ RESET ALL ]", bg=CRT_BG, fg=CRT_AMBER, relief="flat",
            font=("Consolas", 9, "bold"), padx=10, pady=4, highlightthickness=1, highlightbackground=CRT_DIM,
            cursor="hand2", command=self._reset_all,
        ).pack(side="left")
        tk.Button(
            btns, text="[ CANCEL ]", bg=CRT_BG, fg=CRT_MID, relief="flat",
            font=("Consolas", 9, "bold"), padx=10, pady=4, highlightthickness=1, highlightbackground=CRT_DIM,
            cursor="hand2", command=self.destroy,
        ).pack(side="right", padx=(8, 0))
        tk.Button(
            btns, text="[ COMMIT MATRIX ]", bg=CRT_GREEN, fg="#010501", relief="flat",
            font=("Consolas", 9, "bold"), padx=14, pady=4, cursor="hand2", command=self._save,
        ).pack(side="right")

        cols = tk.Frame(self, bg=CRT_ABYSS, padx=16, pady=2)
        cols.pack(fill="x")
        tk.Label(cols, text="NODE", width=12, anchor="w", bg=CRT_ABYSS, fg=CRT_GREEN, font=("Consolas", 9, "bold")).grid(row=0, column=0, sticky="w")
        tk.Label(cols, text="UNIT", width=10, anchor="center", bg=CRT_ABYSS, fg=CRT_CORE, font=("Consolas", 9, "bold")).grid(row=0, column=1, padx=8)
        tk.Label(cols, text="ACT-A", width=10, anchor="center", bg=CRT_ABYSS, fg=CRT_MID, font=("Consolas", 9, "bold")).grid(row=0, column=2, padx=8)
        tk.Label(cols, text="ACT-B", width=10, anchor="center", bg=CRT_ABYSS, fg=CRT_AMBER, font=("Consolas", 9, "bold")).grid(row=0, column=3, padx=8)

        body = tk.Frame(self, bg=CRT_BG, padx=16, pady=4, highlightthickness=1, highlightbackground=CRT_DIM)
        body.pack(fill="both", expand=True, padx=10)

        for m in range(1, 21):
            entry = current_strategy.get(m) or current_strategy.get(str(m)) or {}
            tm_var = tk.StringVar(value=u_rev.get(entry.get("team", "Keep"), "KEEP"))
            nj_var = tk.StringVar(value=t_rev.get(entry.get("ninjutsu", "Keep"), "KEEP"))
            sc_var = tk.StringVar(value=t_rev.get(entry.get("secret", "Keep"), "KEEP"))
            self.vars[m] = (tm_var, nj_var, sc_var)

            is_gate = m in (5, 10, 15, 20)
            lbl_txt = f"N{m:02d} [CRIT]" if m == 20 else (f"N{m:02d} [GATE]" if is_gate else f"N{m:02d}")
            lbl_fg = CRT_AMBER if is_gate else CRT_GREEN
            tk.Label(
                body, text=lbl_txt, width=12, anchor="w", bg=CRT_BG, fg=lbl_fg,
                font=("Consolas", 9, "bold" if is_gate else "normal"),
            ).grid(row=m - 1, column=0, sticky="w", pady=1)

            ttk.Combobox(body, textvariable=tm_var, values=[k for k, _ in self.UNIT_MAP], state="readonly", width=9, style="Matrix.TCombobox", font=("Consolas", 9)).grid(row=m - 1, column=1, padx=8, pady=1)
            ttk.Combobox(body, textvariable=nj_var, values=[k for k, _ in self.TOGGLE_MAP], state="readonly", width=8, style="Matrix.TCombobox", font=("Consolas", 9)).grid(row=m - 1, column=2, padx=8, pady=1)
            ttk.Combobox(body, textvariable=sc_var, values=[k for k, _ in self.TOGGLE_MAP], state="readonly", width=8, style="Matrix.TCombobox", font=("Consolas", 9)).grid(row=m - 1, column=3, padx=8, pady=1)

    def _reset_all(self):
        for tm_var, nj_var, sc_var in self.vars.values():
            tm_var.set("KEEP")
            nj_var.set("KEEP")
            sc_var.set("KEEP")

    def _save(self):
        u_fwd = dict(self.UNIT_MAP)
        t_fwd = dict(self.TOGGLE_MAP)
        result = {
            m: {
                "team": u_fwd.get(tm_var.get(), "Keep"),
                "ninjutsu": t_fwd.get(nj_var.get(), "Keep"),
                "secret": t_fwd.get(sc_var.get(), "Keep"),
                "timing": "Instant",
            }
            for m, (tm_var, nj_var, sc_var) in self.vars.items()
        }
        save_nr_strategy(result)
        if self.on_save:
            self.on_save(result)
        self.destroy()


# ==================== PIP-BOY MAN-PAGE MODAL ====================
class HowToUseDialog(tk.Toplevel):
    """Pip-Boy CRT technical manual explaining protocols, cells, matrix rules, and isolation."""

    def __init__(self, parent, art_factory):
        super().__init__(parent)
        self.art = art_factory
        self.title("iykyk // MAN-PAGE")
        self.geometry("780x620")
        self.minsize(650, 500)
        self.configure(bg=CRT_ABYSS)
        self.transient(parent)
        self.grab_set()

        tk.Frame(self, bg=CRT_GREEN, height=2).pack(fill="x")

        hdr = tk.Frame(self, bg=CRT_ABYSS, padx=16, pady=10)
        hdr.pack(fill="x")
        title_img = self.art.render_phosphor_text("iykyk // FIELD MANUAL", font_size=18, bg_rgb=CRT_ABYSS_RGB)
        tk.Label(hdr, image=title_img, bg=CRT_ABYSS, bd=0).pack(side="left")

        close_btn = PipButton(hdr, self.art, "CLOSE [X]", self.destroy, width=106, height=30, palette="green", font_size=9, bg_color=CRT_ABYSS)
        close_btn.pack(side="right")

        body_frame = PipPanel(self, title="DOC // SPECIFICATION", bg_outer=CRT_ABYSS, bg_inner=CRT_PANEL, pad_x=10, pad_y=10)
        body_frame.pack(fill="both", expand=True, padx=16, pady=(0, 14))
        inner = body_frame.inner

        txt = tk.Text(
            inner,
            bg=CRT_PANEL, fg=CRT_GREEN, font=("Consolas", 9),
            relief="flat", bd=0, padx=12, pady=10, spacing1=2, spacing3=3,
            wrap="word", state="normal",
        )
        scroll = ttk.Scrollbar(inner, orient="vertical", command=txt.yview, style="Pip.Vertical.TScrollbar")
        txt.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y", padx=(0, 2), pady=2)
        txt.pack(side="left", fill="both", expand=True)

        txt.tag_configure("sec_title", foreground=CRT_AMBER, font=("Consolas", 11, "bold"), spacing1=8, spacing3=3)
        txt.tag_configure("bullet", foreground=CRT_GREEN, font=("Consolas", 9, "bold"))
        txt.tag_configure("lead", foreground=CRT_CORE, font=("Consolas", 9, "bold"))
        txt.tag_configure("desc", foreground=CRT_MID, font=("Consolas", 9))

        for section_title, bullets in HOW_TO_USE_SECTIONS:
            txt.insert("end", section_title + "\n", "sec_title")
            for item in bullets:
                txt.insert("end", "  > ", "bullet")
                if ":" in item:
                    head, rest = item.split(":", 1)
                    txt.insert("end", head + ":", "lead")
                    txt.insert("end", rest + "\n", "desc")
                else:
                    txt.insert("end", item + "\n", "desc")

        txt.configure(state="disabled")


def load_humanizer_config() -> dict:
    """Loads Cycle Guard pacing and idle configuration from cycle_guard.json."""
    try:
        if os.path.exists(CYCLE_GUARD_FILE):
            with open(CYCLE_GUARD_FILE, "r", encoding="utf-8") as f:
                raw = json.load(f)
            return BlazingBotEngine.normalize_humanizer_config(raw)
    except Exception:
        pass
    return BlazingBotEngine.normalize_humanizer_config({"preset": "REALISTIC"})


def save_humanizer_config(cfg: dict) -> dict:
    """Normalizes and persists Cycle Guard configuration to cycle_guard.json."""
    clean = BlazingBotEngine.normalize_humanizer_config(cfg)
    try:
        with open(CYCLE_GUARD_FILE, "w", encoding="utf-8") as f:
            json.dump(clean, f, indent=2)
    except OSError:
        pass
    return clean


# ==================== CYCLE GUARD MODAL (PIP-BOY) ====================
class CycleGuardDialog(tk.Toplevel):
    """Pip-Boy CRT modal for Cycle Guard pulse timing, burst probability, and idle windows."""

    PRESET_CHOICES = ("OFF", "LIGHT", "REALISTIC", "CAUTIOUS", "CUSTOM")

    def __init__(self, parent, art_factory, current_cfg, on_save):
        super().__init__(parent)
        self.art = art_factory
        self.title("iykyk // CYCLE GUARD")
        self.geometry("620x755")
        self.minsize(570, 680)
        self.configure(bg=CRT_ABYSS)
        self.transient(parent)

        self.on_save = on_save
        self._loading = False
        cfg = BlazingBotEngine.normalize_humanizer_config(current_cfg)

        tk.Frame(self, bg=CRT_GREEN, height=2).pack(fill="x")

        hdr = tk.Frame(self, bg=CRT_ABYSS, padx=16, pady=10)
        hdr.pack(fill="x")
        title_img = self.art.render_phosphor_text("CYCLE GUARD // PACING MATRIX", font_size=16, bg_rgb=CRT_ABYSS_RGB)
        tk.Label(hdr, image=title_img, bg=CRT_ABYSS, bd=0).pack(side="left")

        body_wrap = PipPanel(self, title="GUARD // PARAMETERS", bg_outer=CRT_ABYSS, bg_inner=CRT_PANEL, pad_x=10, pad_y=10)
        body_wrap.pack(fill="both", expand=True, padx=16, pady=(0, 8))
        body = body_wrap.inner

        # Preset row
        p_row = tk.Frame(body, bg=CRT_CARD, padx=10, pady=8, highlightthickness=1, highlightbackground=CRT_DIM)
        p_row.pack(fill="x", pady=(0, 8))
        tk.Label(p_row, text="PACING PROFILE:", bg=CRT_CARD, fg=CRT_CORE, font=("Consolas", 9, "bold")).pack(side="left")
        self.preset_var = tk.StringVar(value=cfg["preset"])
        self.preset_combo = ttk.Combobox(
            p_row, textvariable=self.preset_var, values=self.PRESET_CHOICES,
            state="readonly", width=13, style="Pip.TCombobox", font=("Consolas", 9, "bold"),
        )
        self.preset_combo.pack(side="left", padx=(8, 0))
        self.preset_combo.bind("<<ComboboxSelected>>", self._on_preset_selected)
        tk.Label(p_row, text="REALISTIC RECOMMENDED FOR STANDARD OPS", bg=CRT_CARD, fg=CRT_MID, font=("Consolas", 8)).pack(side="right")

        self.hold_min_var = tk.StringVar()
        self.hold_max_var = tk.StringVar()
        self.jitter_var = tk.StringVar()
        self.dtap_pct_var = tk.StringVar()
        self.timing_var = tk.StringVar()
        self.hesit_pct_var = tk.StringVar()
        self.breaks_var = tk.BooleanVar()
        self.act_min_var = tk.StringVar()
        self.act_max_var = tk.StringVar()
        self.brk_min_var = tk.StringVar()
        self.brk_max_var = tk.StringVar()
        self.close_proc_var = tk.BooleanVar()
        self.hourly_cap_var = tk.StringVar()
        self.refill_cap_var = tk.StringVar()
        self.low_pwr_var = tk.BooleanVar()
        self.rest_min_var = tk.StringVar()
        self.rest_max_var = tk.StringVar()
        self.sleep_en_var = tk.BooleanVar()
        self.sleep_start_var = tk.StringVar()
        self.sleep_end_var = tk.StringVar()
        self.sleep_jitter_var = tk.StringVar()

        def _card(title_txt, accent=CRT_GREEN):
            c = tk.Frame(body, bg=CRT_CARD, padx=10, pady=8, highlightthickness=1, highlightbackground=CRT_DIM)
            c.pack(fill="x", pady=(0, 8))
            tk.Label(c, text=title_txt, bg=CRT_CARD, fg=accent, font=("Consolas", 9, "bold")).pack(anchor="w", pady=(0, 4))
            return c

        def _entry(parent_f, var, w=6):
            e = tk.Entry(
                parent_f, textvariable=var, width=w, bg=CRT_ABYSS, fg=CRT_CORE,
                insertbackground=CRT_GREEN, relief="flat", highlightthickness=1,
                highlightbackground=CRT_DIM, justify="center", font=("Consolas", 9, "bold"),
            )
            e.bind("<KeyRelease>", lambda _e: self._mark_custom())
            return e

        c_pulse = _card("TOUCH PULSE PHYSICS (HOLD + JITTER + SAFE BURST)")
        r1 = tk.Frame(c_pulse, bg=CRT_CARD)
        r1.pack(fill="x", pady=2)
        tk.Label(r1, text="PULSE HOLD (ms):", bg=CRT_CARD, fg=CRT_GREEN, font=("Consolas", 9)).pack(side="left")
        _entry(r1, self.hold_min_var).pack(side="left", padx=(6, 4))
        tk.Label(r1, text="-", bg=CRT_CARD, fg=CRT_MID, font=("Consolas", 9)).pack(side="left")
        _entry(r1, self.hold_max_var).pack(side="left", padx=(4, 14))
        tk.Label(r1, text="COORD JITTER (0-2.0):", bg=CRT_CARD, fg=CRT_GREEN, font=("Consolas", 9)).pack(side="left")
        _entry(r1, self.jitter_var).pack(side="left", padx=(6, 0))

        r2 = tk.Frame(c_pulse, bg=CRT_CARD)
        r2.pack(fill="x", pady=(4, 0))
        tk.Label(r2, text="BURST PROB (0-50%):", bg=CRT_CARD, fg=CRT_GREEN, font=("Consolas", 9)).pack(side="left")
        _entry(r2, self.dtap_pct_var).pack(side="left", padx=(6, 10))
        tk.Label(r2, text="Strictly skips toggles, abort gates & cell prompts", bg=CRT_CARD, fg=CRT_MID, font=("Consolas", 8)).pack(side="left")

        c_time = _card("VARIANCE SCALE & HESITATION", CRT_CORE)
        r3 = tk.Frame(c_time, bg=CRT_CARD)
        r3.pack(fill="x", pady=2)
        tk.Label(r3, text="VARIANCE SCALE (0-2.5):", bg=CRT_CARD, fg=CRT_GREEN, font=("Consolas", 9)).pack(side="left")
        _entry(r3, self.timing_var).pack(side="left", padx=(6, 14))
        tk.Label(r3, text="HESITATION PROB (0-35%):", bg=CRT_CARD, fg=CRT_GREEN, font=("Consolas", 9)).pack(side="left")
        _entry(r3, self.hesit_pct_var).pack(side="left", padx=(6, 0))
        tk.Label(
            c_time,
            text="Per-node rhythm variance applies automatically whenever profile != OFF.",
            bg=CRT_CARD, fg=CRT_MID, font=("Consolas", 8),
        ).pack(anchor="w", pady=(3, 0))

        c_idle = _card("IDLE CYCLES & TARGET-PROC SUSPEND", CRT_AMBER)
        r4 = tk.Frame(c_idle, bg=CRT_CARD)
        r4.pack(fill="x", pady=2)
        tk.Checkbutton(
            r4, text="ENABLE IDLE CYCLES", variable=self.breaks_var, command=self._mark_custom,
            bg=CRT_CARD, fg=CRT_GREEN, selectcolor=CRT_ABYSS, activebackground=CRT_CARD,
            activeforeground=CRT_CORE, font=("Consolas", 9, "bold"), bd=0, highlightthickness=0,
        ).pack(side="left")
        tk.Checkbutton(
            r4, text="SUSPEND TARGET-PROC ON COOL-DOWN", variable=self.close_proc_var, command=self._mark_custom,
            bg=CRT_CARD, fg=CRT_AMBER, selectcolor=CRT_ABYSS, activebackground=CRT_CARD,
            activeforeground=CRT_AMBER, font=("Consolas", 9, "bold"), bd=0, highlightthickness=0,
        ).pack(side="right")

        r5 = tk.Frame(c_idle, bg=CRT_CARD)
        r5.pack(fill="x", pady=(4, 2))
        tk.Label(r5, text="ACTIVE WINDOW (m):", bg=CRT_CARD, fg=CRT_GREEN, font=("Consolas", 9)).pack(side="left")
        _entry(r5, self.act_min_var).pack(side="left", padx=(6, 4))
        tk.Label(r5, text="-", bg=CRT_CARD, fg=CRT_MID, font=("Consolas", 9)).pack(side="left")
        _entry(r5, self.act_max_var).pack(side="left", padx=(4, 14))
        tk.Label(r5, text="COOL-DOWN (m):", bg=CRT_CARD, fg=CRT_GREEN, font=("Consolas", 9)).pack(side="left")
        _entry(r5, self.brk_min_var).pack(side="left", padx=(6, 4))
        tk.Label(r5, text="-", bg=CRT_CARD, fg=CRT_MID, font=("Consolas", 9)).pack(side="left")
        _entry(r5, self.brk_max_var).pack(side="left", padx=(4, 0))

        tk.Label(
            c_idle,
            text="Auto-remounts ALL protocols (SEQ-20 / TOWER / CALIBRATION / SUPPLY / ARCHIVE) after break.",
            bg=CRT_CARD, fg=CRT_MID, font=("Consolas", 8),
        ).pack(anchor="w", pady=(3, 0))

        c_cap = _card("CYCLE CAPS & DEEP COOL-DOWN", CRT_GREEN)
        r6 = tk.Frame(c_cap, bg=CRT_CARD)
        r6.pack(fill="x", pady=2)
        tk.Label(r6, text="HOURLY CYCLE CAP (0=OFF):", bg=CRT_CARD, fg=CRT_GREEN, font=("Consolas", 9)).pack(side="left")
        _entry(r6, self.hourly_cap_var).pack(side="left", padx=(6, 14))
        tk.Label(r6, text="CELLS PER WINDOW (0=OFF):", bg=CRT_CARD, fg=CRT_GREEN, font=("Consolas", 9)).pack(side="left")
        _entry(r6, self.refill_cap_var).pack(side="left", padx=(6, 0))

        r7 = tk.Frame(c_cap, bg=CRT_CARD)
        r7.pack(fill="x", pady=(5, 0))
        tk.Checkbutton(
            r7, text="LOW-PWR DEEP REST", variable=self.low_pwr_var, command=self._mark_custom,
            bg=CRT_CARD, fg=CRT_GREEN, selectcolor=CRT_ABYSS, activebackground=CRT_CARD,
            activeforeground=CRT_CORE, font=("Consolas", 9, "bold"), bd=0, highlightthickness=0,
        ).pack(side="left")
        tk.Label(r7, text="WINDOW (m):", bg=CRT_CARD, fg=CRT_GREEN, font=("Consolas", 9)).pack(side="left", padx=(10, 0))
        _entry(r7, self.rest_min_var).pack(side="left", padx=(6, 4))
        tk.Label(r7, text="-", bg=CRT_CARD, fg=CRT_MID, font=("Consolas", 9)).pack(side="left")
        _entry(r7, self.rest_max_var).pack(side="left", padx=(4, 0))

        r8 = tk.Frame(c_cap, bg=CRT_CARD)
        r8.pack(fill="x", pady=(5, 0))
        tk.Checkbutton(
            r8, text="OPTIONAL OFF-HOURS WINDOW (24H)", variable=self.sleep_en_var, command=self._mark_custom,
            bg=CRT_CARD, fg=CRT_AMBER, selectcolor=CRT_ABYSS, activebackground=CRT_CARD,
            activeforeground=CRT_AMBER, font=("Consolas", 9, "bold"), bd=0, highlightthickness=0,
        ).pack(side="left")
        tk.Label(r8, text="START (H):", bg=CRT_CARD, fg=CRT_GREEN, font=("Consolas", 9)).pack(side="left", padx=(8, 0))
        _entry(r8, self.sleep_start_var, w=4).pack(side="left", padx=(4, 3))
        tk.Label(r8, text="-", bg=CRT_CARD, fg=CRT_MID, font=("Consolas", 9)).pack(side="left")
        _entry(r8, self.sleep_end_var, w=4).pack(side="left", padx=(3, 8))
        tk.Label(r8, text="DRIFT (m):", bg=CRT_CARD, fg=CRT_GREEN, font=("Consolas", 9)).pack(side="left")
        _entry(r8, self.sleep_jitter_var, w=4).pack(side="left", padx=(4, 0))

        self._populate_from_cfg(cfg)

        btns = tk.Frame(self, bg=CRT_PANEL, padx=16, pady=10, highlightthickness=1, highlightbackground=CRT_DIM)
        btns.pack(fill="x", side="bottom")
        tk.Button(
            btns, text="RESET REALISTIC", bg=CRT_ABYSS, fg=CRT_MID, relief="flat", bd=0,
            highlightthickness=1, highlightbackground=CRT_DIM, font=("Consolas", 9, "bold"),
            padx=10, pady=4, cursor="hand2", command=self._reset_realistic,
        ).pack(side="left")
        tk.Button(
            btns, text="CANCEL", bg=CRT_ABYSS, fg=CRT_AMBER, relief="flat", bd=0,
            highlightthickness=1, highlightbackground=CRT_AMBER, font=("Consolas", 9, "bold"),
            padx=10, pady=4, cursor="hand2", command=self.destroy,
        ).pack(side="right", padx=(8, 0))
        tk.Button(
            btns, text="COMMIT GUARD", bg=CRT_WELL, fg=CRT_GREEN, relief="flat", bd=0,
            highlightthickness=1, highlightbackground=CRT_GREEN, font=("Consolas", 9, "bold"),
            padx=12, pady=4, cursor="hand2", command=self._save,
        ).pack(side="right")

    def _populate_from_cfg(self, cfg: dict):
        self._loading = True
        try:
            self.preset_var.set(cfg.get("preset", "REALISTIC"))
            self.hold_min_var.set(str(int(cfg.get("touch_hold_min_ms", 60))))
            self.hold_max_var.set(str(int(cfg.get("touch_hold_max_ms", 145))))
            self.jitter_var.set(f"{float(cfg.get('jitter_scale', 1.0)):.2f}")
            self.dtap_pct_var.set(str(int(round(float(cfg.get("double_tap_prob", 0.20)) * 100))))
            self.timing_var.set(f"{float(cfg.get('timing_scale', 1.0)):.2f}")
            self.hesit_pct_var.set(str(int(round(float(cfg.get("hesitation_prob", 0.08)) * 100))))
            self.breaks_var.set(bool(cfg.get("breaks_enabled", True)))
            self.act_min_var.set(str(int(cfg.get("active_min_m", 45))))
            self.act_max_var.set(str(int(cfg.get("active_max_m", 90))))
            self.brk_min_var.set(str(int(cfg.get("break_min_m", 15))))
            self.brk_max_var.set(str(int(cfg.get("break_max_m", 45))))
            self.close_proc_var.set(bool(cfg.get("close_game_on_break", True)))
            self.hourly_cap_var.set(str(int(cfg.get("hourly_run_cap", 0))))
            self.refill_cap_var.set(str(int(cfg.get("per_cycle_refill_cap", 0))))
            self.low_pwr_var.set(bool(cfg.get("low_stamina_rest", False)))
            self.rest_min_var.set(str(int(cfg.get("rest_min_m", 180))))
            self.rest_max_var.set(str(int(cfg.get("rest_max_m", 200))))
            self.sleep_en_var.set(bool(cfg.get("sleep_window_enabled", False)))
            self.sleep_start_var.set(str(int(cfg.get("sleep_start_hour", 1))))
            self.sleep_end_var.set(str(int(cfg.get("sleep_end_hour", 8))))
            self.sleep_jitter_var.set(str(int(cfg.get("sleep_jitter_m", 25))))
        finally:
            self._loading = False

    def _mark_custom(self):
        if not self._loading and self.preset_var.get() != "CUSTOM":
            self.preset_var.set("CUSTOM")

    def _on_preset_selected(self, _evt=None):
        chosen = self.preset_var.get()
        if chosen in BlazingBotEngine.HUMANIZER_PRESETS:
            self._populate_from_cfg(BlazingBotEngine.normalize_humanizer_config({"preset": chosen}))

    def _reset_realistic(self):
        self._populate_from_cfg(BlazingBotEngine.normalize_humanizer_config({"preset": "REALISTIC"}))

    def _collect_raw_cfg(self) -> dict:
        preset = self.preset_var.get()
        if preset in BlazingBotEngine.HUMANIZER_PRESETS:
            return {"preset": preset}
        try:
            dtap = float(self.dtap_pct_var.get() or 0) / 100.0
        except ValueError:
            dtap = 0.20
        try:
            hesit = float(self.hesit_pct_var.get() or 0) / 100.0
        except ValueError:
            hesit = 0.08
        return {
            "preset": "CUSTOM",
            "touch_hold_min_ms": self.hold_min_var.get(),
            "touch_hold_max_ms": self.hold_max_var.get(),
            "jitter_scale": self.jitter_var.get(),
            "double_tap_prob": dtap,
            "timing_scale": self.timing_var.get(),
            "hesitation_prob": hesit,
            "breaks_enabled": bool(self.breaks_var.get()),
            "active_min_m": self.act_min_var.get(),
            "active_max_m": self.act_max_var.get(),
            "break_min_m": self.brk_min_var.get(),
            "break_max_m": self.brk_max_var.get(),
            "close_game_on_break": bool(self.close_proc_var.get()),
            "hourly_run_cap": self.hourly_cap_var.get(),
            "low_stamina_rest": bool(self.low_pwr_var.get()),
            "rest_min_m": self.rest_min_var.get(),
            "rest_max_m": self.rest_max_var.get(),
            "per_cycle_refill_cap": self.refill_cap_var.get(),
            "sleep_window_enabled": bool(self.sleep_en_var.get()),
            "sleep_start_hour": self.sleep_start_var.get(),
            "sleep_end_hour": self.sleep_end_var.get(),
            "sleep_jitter_m": self.sleep_jitter_var.get(),
        }

    def _save(self):
        clean = save_humanizer_config(self._collect_raw_cfg())
        if self.on_save:
            self.on_save(clean)
        self.destroy()


# ==================== ENCRYPTED TERMLINK GLOSSARY (POST-AUTH ONLY) ====================
class GlossaryDialog(tk.Toplevel):
    """Post-authentication viewer for the encrypted vault glossary payload."""

    def __init__(self, parent, art_factory):
        super().__init__(parent)
        self.art = art_factory
        if ASSET_VAULT.using_pack and not ASSET_VAULT.unlocked:
            self.destroy()
            return
        self.title("iykyk // DECODER KEY")
        self.geometry("780x620")
        self.minsize(640, 480)
        self.configure(bg=CRT_ABYSS)
        self.transient(parent)

        raw = ASSET_VAULT.get_bytes("templates/termlink_glossary.txt")
        self._full_text = raw.decode("utf-8", errors="replace") if raw else "[VAULT ERR] Decoder payload missing."

        tk.Frame(self, bg=CRT_AMBER, height=2).pack(fill="x")

        hdr = tk.Frame(self, bg=CRT_ABYSS, padx=16, pady=10)
        hdr.pack(fill="x")
        title_img = self.art.render_phosphor_text("TERMLINK // DECODER KEY", font_size=17, bg_rgb=CRT_ABYSS_RGB)
        tk.Label(hdr, image=title_img, bg=CRT_ABYSS, bd=0).pack(side="left")

        close_btn = PipButton(hdr, self.art, "CLOSE [X]", self.destroy, width=106, height=30, palette="amber", font_size=9, bg_color=CRT_ABYSS)
        close_btn.pack(side="right")
        copy_btn = PipButton(hdr, self.art, "COPY", self._copy_text, width=82, height=30, palette="green", font_size=9, bg_color=CRT_ABYSS)
        copy_btn.pack(side="right", padx=(0, 8))

        filter_row = tk.Frame(self, bg=CRT_ABYSS)
        filter_row.pack(fill="x", padx=16, pady=(0, 8))
        tk.Label(filter_row, text="FILTER:", bg=CRT_ABYSS, fg=CRT_AMBER, font=("Consolas", 9, "bold")).pack(side="left", padx=(0, 8))
        self.search_var = tk.StringVar()
        self.search_entry = tk.Entry(
            filter_row, textvariable=self.search_var, bg=CRT_PANEL, fg=CRT_CORE,
            insertbackground=CRT_AMBER, relief="flat", highlightthickness=1,
            highlightbackground=CRT_DIM, font=("Consolas", 10),
        )
        self.search_entry.pack(side="left", fill="x", expand=True, ipady=3)
        self.search_var.trace_add("write", lambda *_a: self._render_filtered())

        body_frame = PipPanel(self, title="VAULT // PAYLOAD REFERENCE", bg_outer=CRT_ABYSS, bg_inner=CRT_PANEL, pad_x=10, pad_y=10)
        body_frame.pack(fill="both", expand=True, padx=16, pady=(0, 14))
        inner = body_frame.inner

        self.txt = tk.Text(
            inner, bg=CRT_PANEL, fg=CRT_GREEN, font=("Consolas", 9),
            relief="flat", bd=0, padx=12, pady=10, spacing1=2, spacing3=2,
            wrap="word", state="normal",
        )
        scroll = ttk.Scrollbar(inner, orient="vertical", command=self.txt.yview, style="Pip.Vertical.TScrollbar")
        self.txt.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y", padx=(0, 2), pady=2)
        self.txt.pack(side="left", fill="both", expand=True)

        self.txt.tag_configure("hdr_line", foreground=CRT_AMBER, font=("Consolas", 10, "bold"))
        self.txt.tag_configure("sep_line", foreground=CRT_DIM, font=("Consolas", 9))
        self.txt.tag_configure("arrow_line", foreground=CRT_CORE, font=("Consolas", 9, "bold"))
        self.txt.tag_configure("body_line", foreground=CRT_GREEN, font=("Consolas", 9))

        self._render_filtered()

    def _copy_text(self):
        content = self.txt.get("1.0", "end").strip()
        if content:
            self.clipboard_clear()
            self.clipboard_append(content)

    def _render_filtered(self):
        q = (self.search_var.get() or "").strip().lower()
        lines = self._full_text.splitlines()
        if q:
            lines = [ln for ln in lines if q in ln.lower()]
        self.txt.configure(state="normal")
        self.txt.delete("1.0", "end")
        if not lines:
            self.txt.insert("end", "[NO MATCHING ENTRIES]\n", "hdr_line")
        else:
            for ln in lines:
                st = ln.strip()
                if st.startswith(("===", "---")):
                    tag = "sep_line"
                elif re.match(r"^\d+\.\s", st):
                    tag = "hdr_line"
                elif "->" in ln:
                    tag = "arrow_line"
                else:
                    tag = "body_line"
                self.txt.insert("end", ln + "\n", tag)
        self.txt.configure(state="disabled")


# ==================== PIP-BOY CRT COCKPIT GUI ====================
SESSION_GOAL_OPTIONS = (
    ("∞ UNLIMITED", ("NONE", 0)),
    ("10 CYCLES", ("RUNS", 10)),
    ("25 CYCLES", ("RUNS", 25)),
    ("50 CYCLES", ("RUNS", 50)),
    ("100 CYCLES", ("RUNS", 100)),
    ("30 MINUTES", ("MINS", 30)),
    ("1 HOUR", ("MINS", 60)),
    ("2 HOURS", ("MINS", 120)),
    ("4 HOURS", ("MINS", 240)),
)


class BotGUI:
    MODE_PLACEHOLDER = "-- SELECT PROTOCOL --"
    MODE_OPTIONS = [
        ("SEQ-20 + TOWER (DUAL)", "DUAL_MODE"),
        ("SEQ-20 LOOP ONLY", "NINJA_ROAD_ONLY"),
        ("TOWER OPS ONLY", "PHANTOM_CASTLE_ONLY"),
        ("CALIBRATION NODE (TRIAL)", "TRIAL_MISSION_ONLY"),
        ("SUPPLY NODE (STANDARD)", "RAMEN_MISSION_ONLY"),
    ]

    BG_BLACK = CRT_ABYSS
    BG_BLACK_RGB = CRT_ABYSS_RGB
    PANEL_BG = CRT_PANEL
    PANEL_RGB = CRT_PANEL_RGB
    GOLD_ACCENT = CRT_GREEN
    TEXT_LIGHT = CRT_CORE
    TEXT_MUTED = CRT_MID

    _SECURITY_POLL_INTERVAL_SEC = 20.0
    _MAX_HEARTBEAT_FAILURES = 3
    _AFK_KILL_EXIT_DELAY_SEC = 15.0
    _WEBHOOK_EVERY_N_TICKS = 15
    _UPDATE_CHECK_EVERY_N_TICKS = 45

    def __init__(self, root, art_factory=None, half_stamina_default=False, phantom_castle_default=True, auto_resume=None):
        self.root = root
        self._visual_tag = UserIdentity.get_visual_tag()
        self._active_ver = HotPatchManager.get_active_version()
        self.root.title(f"iykyk v{self._active_ver} // {self._visual_tag}")
        self.root.geometry("1280x940")
        self.root.minsize(1180, 820)
        self.root.configure(bg=CRT_ABYSS)

        self.art = art_factory if art_factory is not None else PipArtFactory()
        self.art.apply_window_icon(self.root)
        self.ui_family = self.art.get_mono_font(self.root)
        self.half_stamina_default = bool(half_stamina_default)
        self.phantom_castle_default = bool(phantom_castle_default)
        self.pc_available_var = tk.BooleanVar(value=self.phantom_castle_default)
        self.log_queue = queue.Queue()
        self.ui_queue = queue.Queue()
        self.device_queue = queue.Queue()
        self.instances_queue = queue.Queue()
        self.loading_queue = queue.Queue()
        self.worker_thread = None
        self._header_bg_photo = None
        self._last_banner_size = (0, 0)
        self._guide_win = None
        self._strategy_win = None
        self._guard_win = None
        self._glossary_win = None
        self._was_on_break = False
        self._user_initiated_stop = False
        self._pending_hotpatch_restart = False
        self._hotpatch_downloading = False
        self._last_stop_reason = ""
        self._last_issue_ping_sig = ""
        self._last_ping_sent_at = 0.0
        self._executed_remote_cmd_ids = set()
        self.nr_strategy = load_nr_strategy()
        self.humanizer_cfg = load_humanizer_config()
        self._active_difficulty_entries = []
        self._last_ui_running = None
        self.adb_badge_label = None
        self._instance_entries = []
        self._instance_label_map = {}
        saved_inst = load_selected_instance()
        self._saved_instance_serial = saved_inst.get("serial", "")
        self._saved_instance_name = saved_inst.get("name", "")
        self._goal_chime_enabled = True
        self._presets = self._load_presets_disk()
        self._preset_load_btns = {}
        self._last_hud_tick = 0.0
        self._last_pc_cap_tick = 0.0
        self._cached_pc_cap_txt = f"0/{MAX_PC_HOURLY} HR // 0/{MAX_PC_DAILY} DAY"
        self._run_splits = []
        self._spark_bars = []
        self._spark_hover_idx = None
        self._last_total_runs = 0
        self._last_wipes = 0
        self._last_split_work_sec = 0.0
        self._raw_log_history = deque(maxlen=MAX_LOG_LINES)
        self._log_filter = "ALL"
        self._auto_scroll_log = True
        self._filter_btns = {}
        self._cursor_visible = True

        self.active_work_seconds = 0.0
        self.last_tick_time = time.monotonic()
        self._last_webhook_sync_mono = 0.0
        self._active_run_label = "STANDBY"
        self._run_start_unix = int(time.time())
        self._session_total_uptime_sec = 0.0
        self._session_total_work_sec = 0.0
        self._session_cooldown_sec = 0.0
        self._session_opened_unix = int(time.time())
        self._last_webhook_signal = "STANDBY"
        self._cum_stats = {"nr_c": 0, "nr_r": 0, "nr_w": 0, "pc_w": 0, "pc_l": 0, "sup": 0}
        self._run_stats_committed = True
        self._last_webhook_stats_sig = None
        self._public_next_sync_mono = time.monotonic() + random.uniform(55.0, 80.0)

        self.engine = BlazingBotEngine(
            log_callback=self.enqueue_log,
            state_callback=self.enqueue_state,
            loading_callback=self.enqueue_loading,
            device_callback=self.enqueue_device,
        )
        if self._saved_instance_serial:
            self.engine.set_preferred_device(self._saved_instance_serial, self._saved_instance_name)
        self.engine.humanizer = dict(self.humanizer_cfg)
        self.loading_overlay = PipLoadingOverlay(
            self.root,
            art_factory=self.art,
            on_cancel=self.stop_bot_now,
        )
        self.updater = GitHubAutoUpdater(
            self.root,
            self.enqueue_log,
            on_before_forced_update=self._prepare_for_forced_update,
        )

        if os.environ.get("IYKYK_HOTPATCH_ACTIVE") and not RemoteSecurityManager.webhook_url:
            try:
                if GIST_PASSWORD_RAW_URL.startswith("http"):
                    sep = "&" if "?" in GIST_PASSWORD_RAW_URL else "?"
                    req = urllib.request.Request(
                        f"{GIST_PASSWORD_RAW_URL}{sep}t={int(time.time())}",
                        headers={"User-Agent": f"iykyk/{CURRENT_VERSION}", "Cache-Control": "no-cache"},
                    )
                    with open_url_safe(req, timeout=6.0) as resp:
                        RemoteSecurityManager.parse_server_config(resp.read().decode("utf-8"))
            except Exception:
                pass

        self._build_ui()
        self._configure_log_tags()
        self._setup_hotkeys()
        self._start_header_cursor_blink()
        if self.half_stamina_default:
            self.enqueue_log("[CFG] 0.5x PWR modifier synced from remote manifest.")
        self._closing = False
        self._poll_queues()
        self._start_security_heartbeat()
        self._sync_public_telemetry(leaving=False, sync=False)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.updater.check_async(manual=False)
        threading.Thread(target=self._precheck_device_async, daemon=True).start()
        threading.Thread(target=self.engine.warm_all_templates, daemon=True).start()
        if os.environ.get("IYKYK_HOTPATCH_ACTIVE"):
            self.enqueue_log(f"[HOTPATCH] Live hot-patch v{self._active_ver} active in memory.")
        res_state = auto_resume if isinstance(auto_resume, dict) else HotPatchManager.pop_resume_state()
        if isinstance(res_state, dict):
            self._apply_resume_state(res_state)

    def _build_ui(self):
        panel_bg = CRT_PANEL
        f_fam = self.ui_family

        # Style dropdown listboxes globally to Pip-Boy CRT theme
        self.root.option_add("*TCombobox*Listbox.background", CRT_BG)
        self.root.option_add("*TCombobox*Listbox.foreground", CRT_GREEN)
        self.root.option_add("*TCombobox*Listbox.selectBackground", CRT_GREEN)
        self.root.option_add("*TCombobox*Listbox.selectForeground", "#010501")
        self.root.option_add("*TCombobox*Listbox.font", (f_fam, 9, "bold"))

        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Pip.TCombobox",
            fieldbackground=CRT_BG,
            background=CRT_PANEL,
            foreground=CRT_GREEN,
            arrowcolor=CRT_GREEN,
            bordercolor=CRT_DIM,
            darkcolor=CRT_ABYSS,
            lightcolor=CRT_MID,
            selectbackground=CRT_GREEN,
            selectforeground="#010501",
            padding=3,
        )
        style.map(
            "Pip.TCombobox",
            fieldbackground=[("disabled", "#020702"), ("readonly", CRT_BG)],
            foreground=[("disabled", "#114518"), ("readonly", CRT_GREEN)],
            bordercolor=[("focus", CRT_GREEN), ("readonly", CRT_MID)],
        )
        style.configure(
            "Pip.TSpinbox",
            fieldbackground=CRT_BG,
            background=CRT_PANEL,
            foreground=CRT_CORE,
            arrowcolor=CRT_GREEN,
            bordercolor=CRT_DIM,
        )
        style.configure(
            "Pip.Vertical.TScrollbar",
            background=CRT_WELL,
            troughcolor=CRT_ABYSS,
            bordercolor=CRT_DIM,
            arrowcolor=CRT_GREEN,
            darkcolor=CRT_ABYSS,
            lightcolor=CRT_MID,
        )
        style.map(
            "Pip.Vertical.TScrollbar",
            background=[("disabled", CRT_PANEL), ("pressed", CRT_GREEN), ("active", CRT_MID), ("!disabled", CRT_WELL)],
            arrowcolor=[("disabled", CRT_DIM), ("!disabled", CRT_GREEN)],
            bordercolor=[("disabled", CRT_DIM), ("!disabled", CRT_DIM)],
        )
        style.map(
            "Pip.TSpinbox",
            fieldbackground=[("disabled", "#020702"), ("!disabled", CRT_BG)],
            background=[("disabled", CRT_ABYSS), ("active", CRT_WELL), ("!disabled", CRT_PANEL)],
            foreground=[("disabled", "#114518"), ("!disabled", CRT_CORE)],
        )

        # Top phosphor border rails
        tk.Frame(self.root, bg=CRT_GREEN, height=2).pack(fill="x")
        tk.Frame(self.root, bg=CRT_DIM, height=1).pack(fill="x")

        # ==================== PIP-BOY TERMLINK HEADER BAR ====================
        header_wrap = tk.Frame(self.root, bg=CRT_ABYSS)
        header_wrap.pack(fill="x", pady=(0, 6))

        self.header_canvas = tk.Canvas(
            header_wrap, height=62, bg=CRT_ABYSS, bd=0, highlightthickness=0,
        )
        self.header_canvas.pack(fill="x")

        self._hdr_bg_item = self.header_canvas.create_image(0, 0, anchor="nw")
        self.radar_emblem = PipRadarEmblem(self.header_canvas, size=46, bg_color=CRT_ABYSS)
        self._hdr_logo_item = self.header_canvas.create_window(16, 31, anchor="w", window=self.radar_emblem)

        self._hdr_title_photo = self.art.render_phosphor_text(
            ">_ iykyk", font_size=20, color_rgb=(27, 255, 60), core_rgb=(180, 255, 195), bg_rgb=CRT_ABYSS_RGB,
        )
        self._hdr_title_item = self.header_canvas.create_image(72, 31, anchor="w", image=self._hdr_title_photo)

        # Badges & Instance Selector Row
        hdr_badges = tk.Frame(self.header_canvas, bg=CRT_ABYSS)
        self._cursor_lbl = tk.Label(
            hdr_badges, text="█", bg=CRT_ABYSS, fg=CRT_GREEN, font=(f_fam, 11, "bold"),
        )
        self._cursor_lbl.pack(side="left", padx=(0, 8))

        tk.Label(
            hdr_badges,
            text=f"v{self._active_ver} // {self._visual_tag}",
            bg=CRT_PANEL, fg=CRT_GREEN, font=(f_fam, 8, "bold"),
            padx=7, pady=2, highlightthickness=1, highlightbackground=CRT_MID,
        ).pack(side="left", padx=(0, 6))

        self.device_var = tk.StringVar(value="AUTO [SCANNING...]")
        self.device_combo = ttk.Combobox(
            hdr_badges,
            textvariable=self.device_var,
            values=("AUTO [FIRST FREE]",),
            state="readonly",
            width=18,
            style="Pip.TCombobox",
            font=(f_fam, 8, "bold"),
        )
        self.device_combo.pack(side="left", padx=(0, 3))
        self.device_combo.bind("<<ComboboxSelected>>", self._on_device_selected)

        self.device_refresh_btn = tk.Button(
            hdr_badges, text="↻", bg=CRT_PANEL, fg=CRT_GREEN,
            activebackground=CRT_GREEN, activeforeground="#010501",
            relief="flat", bd=0, padx=6, pady=1, highlightthickness=1, highlightbackground=CRT_MID,
            font=(f_fam, 8, "bold"), cursor="hand2", command=self._refresh_devices_clicked,
        )
        self.device_refresh_btn.pack(side="left", padx=(0, 6))

        self.cap_badge_var = tk.StringVar(value="PIPE // READY")
        self.cap_badge_lbl = tk.Label(
            hdr_badges, textvariable=self.cap_badge_var,
            bg=CRT_PANEL, fg=CRT_CORE, font=(f_fam, 8, "bold"),
            padx=7, pady=2, highlightthickness=1, highlightbackground=CRT_DIM,
        )
        self.cap_badge_lbl.pack(side="left")
        badge_x = 74 + self._hdr_title_photo.width() + 6
        self._hdr_badges_win = self.header_canvas.create_window(badge_x, 31, anchor="w", window=hdr_badges)

        hdr_right = tk.Frame(self.header_canvas, bg=CRT_ABYSS)
        self.total_timer_var = tk.StringVar(value="TOTAL: 00h 00m 00s")
        self.total_timer_lbl = tk.Label(
            hdr_right, textvariable=self.total_timer_var,
            bg=panel_bg, fg=CRT_CORE, font=(f_fam, 8, "bold"),
            padx=5, pady=3, highlightthickness=1, highlightbackground=CRT_MID,
        )
        self.total_timer_lbl.pack(side="left", padx=(0, 4))

        self.shift_timer_var = tk.StringVar(value="MODE: 00h 00m 00s")
        self.shift_timer_lbl = tk.Label(
            hdr_right, textvariable=self.shift_timer_var,
            bg=panel_bg, fg=CRT_MID, font=(f_fam, 8, "bold"),
            padx=5, pady=3, highlightthickness=1, highlightbackground=CRT_DIM,
        )
        self.shift_timer_lbl.pack(side="left", padx=(0, 4))

        self.cooldown_timer_var = tk.StringVar(value="COOL: 00h 00m 00s")
        self.cooldown_timer_lbl = tk.Label(
            hdr_right, textvariable=self.cooldown_timer_var,
            bg=panel_bg, fg=CRT_MID, font=(f_fam, 8, "bold"),
            padx=5, pady=3, highlightthickness=1, highlightbackground=CRT_DIM,
        )
        self.cooldown_timer_lbl.pack(side="left", padx=(0, 4))

        self.status_var = tk.StringVar(value="● STANDBY")
        self.status_lbl = tk.Label(
            hdr_right, textvariable=self.status_var,
            bg=panel_bg, fg=CRT_GREEN, font=(f_fam, 8, "bold"),
            padx=7, pady=3, highlightthickness=1, highlightbackground=CRT_GREEN,
        )
        self.status_lbl.pack(side="left")
        self._hdr_status_win = self.header_canvas.create_window(1180, 31, anchor="e", window=hdr_right)

        self.osc_emblem = PipOscilloscope(self.header_canvas, width=68, height=40, bg_color=CRT_ABYSS)
        self._hdr_sprite_win = self.header_canvas.create_window(1264, 31, anchor="e", window=self.osc_emblem)
        self.header_canvas.bind("<Configure>", self._on_header_resize)

        # ==================== TOP 4 PIP-BOY STAT CARDS ====================
        cards_row = tk.Frame(self.root, bg=CRT_ABYSS)
        cards_row.pack(fill="x", padx=16, pady=(0, 6))
        for i in range(4):
            cards_row.columnconfigure(i, weight=1, uniform="stat_card")

        self.nr_title_var = tk.StringVar(value="SEQ-20 LOOP")
        self.nr_main_var = tk.StringVar(value="AVG NODE 0.0/20")
        self.nr_sub_var = tk.StringVar(value="0 CYC (0C // 0R // 0F)")

        self.pc_title_var = tk.StringVar(value="TWR OPS")
        self.pc_main_var = tk.StringVar(value="0W // 0L")
        self.pc_sub_var = tk.StringVar(value="0 CYC")

        self.mission_title_var = tk.StringVar(value="SUPPLY // CAL NODE")
        self.mission_main_var = tk.StringVar(value="0 CYC")
        self.mission_card_sub_var = tk.StringVar(value="0 CELLS // 0 CORES")

        self.reset_title_var = tk.StringVar(value="SYS-SYNC")
        self.reset_main_var = tk.StringVar(value="0 SYNCS // 0 DUMPS")
        self.reset_sub_var = tk.StringVar(value="0 FAULT RECOVERIES")

        self.nr_cd_var = tk.StringVar(value="")
        self.pc_cd_var = tk.StringVar(value="")
        self.mission_cd_var = tk.StringVar(value="")
        self._card_cd_widgets = {}

        card_specs = [
            ("radar", self.nr_title_var, self.nr_main_var, self.nr_sub_var, "NR", self.nr_cd_var),
            ("tower", self.pc_title_var, self.pc_main_var, self.pc_sub_var, "PC", self.pc_cd_var),
            ("supply", self.mission_title_var, self.mission_main_var, self.mission_card_sub_var, "MISSION", self.mission_cd_var),
            ("sync", self.reset_title_var, self.reset_main_var, self.reset_sub_var, None, None),
        ]
        for col, (icon_key, title_var, main_var, sub_var, cd_key, cd_var) in enumerate(card_specs):
            card = PipPanel(cards_row, bg_outer=CRT_ABYSS, bg_inner=panel_bg, pad_x=10, pad_y=6, height=74)
            card.grid(row=0, column=col, sticky="nsew", padx=(0 if col == 0 else 6, 0))
            inner = card.inner
            icon_photo = self.art.make_stat_icon(icon_key, size=28)
            tk.Label(inner, image=icon_photo, bg=panel_bg, bd=0).pack(side="left", padx=(2, 10))
            txt_col = tk.Frame(inner, bg=panel_bg)
            txt_col.pack(side="left", fill="both", expand=True)

            hdr_line = tk.Frame(txt_col, bg=panel_bg)
            hdr_line.pack(fill="x")
            tk.Label(hdr_line, textvariable=title_var, bg=panel_bg, fg=CRT_MID, font=(f_fam, 8, "bold")).pack(side="left")
            if cd_key and cd_var is not None:
                cd_lbl = tk.Label(
                    hdr_line, textvariable=cd_var, bg=panel_bg, fg=CRT_AMBER,
                    font=(f_fam, 7, "bold"), padx=5, pady=0, highlightthickness=1, highlightbackground=panel_bg,
                )
                cd_lbl.pack(side="right")
                self._card_cd_widgets[cd_key] = (cd_var, cd_lbl)

            tk.Label(txt_col, textvariable=main_var, bg=panel_bg, fg=CRT_CORE, font=(f_fam, 10, "bold"), anchor="w").pack(anchor="w")
            tk.Label(txt_col, textvariable=sub_var, bg=panel_bg, fg=CRT_MID, font=(f_fam, 8), anchor="w").pack(anchor="w")

        # ==================== FULL-WIDTH 20-NODE SECTOR RADAR ====================
        self.nr_tracker = SectorRadar(self.root, art_factory=self.art, bg_outer=CRT_ABYSS, bg_inner=panel_bg)
        self.nr_tracker.pack(fill="x", padx=16, pady=(0, 6))

        # ==================== SPLIT-COCKPIT WORKSPACE ====================
        workspace = tk.Frame(self.root, bg=CRT_ABYSS)
        workspace.pack(fill="both", expand=True, padx=16, pady=(0, 12))

        left_col = tk.Frame(workspace, bg=CRT_ABYSS, width=468)
        left_col.pack(side="left", fill="y", padx=(0, 12))
        left_col.pack_propagate(False)

        right_col = tk.Frame(workspace, bg=CRT_ABYSS)
        right_col.pack(side="left", fill="both", expand=True)

        # -------------------- LEFT TOP: OPS CONTROL --------------------
        controls_frame = PipPanel(left_col, title="OPS CONTROL", bg_outer=CRT_ABYSS, bg_inner=panel_bg, pad_x=12, pad_y=8, height=306)
        controls_frame.pack(side="top", fill="x", pady=(0, 8))
        controls_panel = controls_frame.inner

        card_bg = CRT_CARD
        card_border = CRT_DIM

        left_card = tk.Frame(controls_panel, bg=card_bg, highlightthickness=1, highlightbackground=card_border, padx=8, pady=6)
        left_card.pack(fill="x", pady=(0, 6))

        m_row1 = tk.Frame(left_card, bg=card_bg)
        m_row1.pack(fill="x")
        tk.Label(m_row1, text="PROTOCOL:", bg=card_bg, fg=CRT_GREEN, font=(f_fam, 9, "bold")).pack(side="left", padx=(0, 6))

        self.mode_var = tk.StringVar(value=self.MODE_PLACEHOLDER)
        self.mode_combo = ttk.Combobox(
            m_row1, textvariable=self.mode_var, values=tuple(lbl for lbl, _ in self.MODE_OPTIONS),
            state="readonly", width=26, style="Pip.TCombobox", font=(f_fam, 9, "bold"),
        )
        self.mode_combo.pack(side="left", fill="x", expand=True, padx=(0, 4))
        self.mode_combo.bind("<<ComboboxSelected>>", self._on_mode_changed)

        self.pc_closed_wrap = tk.Frame(m_row1, bg=card_bg)
        tk.Label(
            self.pc_closed_wrap, text="TWR LOCKED", bg="#1f0606", fg=CRT_RED,
            font=(f_fam, 7, "bold"), padx=4, pady=1, highlightthickness=1, highlightbackground=CRT_RED,
        ).pack(side="left", padx=(0, 4))
        self.pc_override_chk = tk.Checkbutton(
            self.pc_closed_wrap, text="OVR", variable=self.pc_available_var,
            bg=card_bg, fg=CRT_AMBER, selectcolor=CRT_ABYSS, activebackground=card_bg, activeforeground=CRT_AMBER,
            font=(f_fam, 8, "bold"), cursor="hand2", command=self._on_pc_override_toggled,
        )
        self.pc_override_chk.pack(side="left")

        self.m_row2 = tk.Frame(left_card, bg=card_bg)
        self.m_row2.pack(fill="x", pady=(6, 0))

        self.nr_retreat_wrap = tk.Frame(self.m_row2, bg=card_bg)
        nr_retreat_top = tk.Frame(self.nr_retreat_wrap, bg=card_bg)
        nr_retreat_top.pack(fill="x")
        tk.Label(nr_retreat_top, text="ABORT GATE:", bg=card_bg, fg=CRT_MID, font=(f_fam, 8, "bold")).pack(side="left", padx=(0, 6))
        self.nr_retreat_var = tk.StringVar(value=NR_RETREAT_OPTIONS[0][0])
        self.nr_retreat_combo = ttk.Combobox(
            nr_retreat_top, textvariable=self.nr_retreat_var, values=tuple(lbl for lbl, _ in NR_RETREAT_OPTIONS),
            state="readonly", width=25, style="Pip.TCombobox", font=(f_fam, 8, "bold"),
        )
        self.nr_retreat_combo.pack(side="left", fill="x", expand=True)
        self.nr_retreat_combo.bind("<<ComboboxSelected>>", self._on_retreat_changed)

        nr_retreat_bottom = tk.Frame(self.nr_retreat_wrap, bg=card_bg)
        nr_retreat_bottom.pack(fill="x", pady=(4, 0))
        self.auto_friend_summon_var = tk.BooleanVar(value=False)
        self.auto_friend_summon_chk = tk.Checkbutton(
            nr_retreat_bottom, text="AUTO-DUMP (20K CRED)", variable=self.auto_friend_summon_var,
            bg=card_bg, fg=CRT_GREEN, selectcolor=CRT_ABYSS, activebackground=card_bg, activeforeground=CRT_CORE,
            font=(f_fam, 8, "bold"), cursor="hand2", bd=0, highlightthickness=0,
        )
        self.auto_friend_summon_chk.pack(side="left")

        self.nr_strategy_btn = tk.Button(
            nr_retreat_bottom, text="SEQ MATRIX", bg=CRT_WELL, fg=CRT_AMBER,
            activebackground=CRT_AMBER, activeforeground="#010501", relief="flat", bd=0, padx=8, pady=2,
            highlightthickness=1, highlightbackground=CRT_MID, font=(f_fam, 8, "bold"), cursor="hand2",
            command=self.open_nr_strategy,
        )
        self.nr_strategy_btn.pack(side="right")
        self._refresh_strategy_btn_label()

        self.mission_sub_wrap = tk.Frame(self.m_row2, bg=card_bg)
        tk.Label(self.mission_sub_wrap, text="CLASS:", bg=card_bg, fg=CRT_MID, font=(f_fam, 8, "bold")).pack(side="left", padx=(0, 4))
        self.mission_sub_var = tk.StringVar(value="MAT-R")
        self.mission_sub_combo = ttk.Combobox(
            self.mission_sub_wrap, textvariable=self.mission_sub_var, values=tuple(STANDARD_MISSION_DATA.keys()),
            state="readonly", width=10, style="Pip.TCombobox", font=(f_fam, 8, "bold"),
        )
        self.mission_sub_combo.pack(side="left", padx=(0, 6))
        self.mission_sub_combo.bind("<<ComboboxSelected>>", self._on_mission_subtype_changed)

        self.difficulty_wrap = tk.Frame(self.m_row2, bg=card_bg)
        tk.Label(self.difficulty_wrap, text="TIER:", bg=card_bg, fg=CRT_MID, font=(f_fam, 8, "bold")).pack(side="left", padx=(0, 4))
        self.difficulty_var = tk.StringVar()
        self.difficulty_combo = ttk.Combobox(
            self.difficulty_wrap, textvariable=self.difficulty_var, values=(),
            state="readonly", width=18, style="Pip.TCombobox", font=(f_fam, 8, "bold"),
        )
        self.difficulty_combo.pack(side="left")
        self.difficulty_combo.bind("<<ComboboxSelected>>", lambda _e: self._update_stamina_badge())

        # Card 2: Recharge Cells & Limits
        right_card = tk.Frame(controls_panel, bg=card_bg, highlightthickness=1, highlightbackground=card_border, padx=8, pady=6)
        right_card.pack(fill="x", pady=(0, 6))

        s_row1 = tk.Frame(right_card, bg=card_bg)
        s_row1.pack(fill="x")
        tk.Label(s_row1, text="RECHARGE:", bg=card_bg, fg=CRT_GREEN, font=(f_fam, 8, "bold")).pack(side="left", padx=(0, 6))
        self.refill_var = tk.StringVar(value=REFILL_OPTIONS[0][0])
        self.refill_combo = ttk.Combobox(
            s_row1, textvariable=self.refill_var, values=tuple(lbl for lbl, _ in REFILL_OPTIONS),
            state="readonly", width=20, style="Pip.TCombobox", font=(f_fam, 8, "bold"),
        )
        self.refill_combo.pack(side="left", fill="x", expand=True)
        self.refill_combo.bind("<<ComboboxSelected>>", self._on_refill_changed)

        self.half_stamina_var = tk.BooleanVar(value=self.half_stamina_default)
        self.half_stamina_chk = tk.Checkbutton(
            s_row1, text="0.5x PWR", variable=self.half_stamina_var,
            bg=card_bg, fg=CRT_AMBER, selectcolor=CRT_ABYSS, activebackground=card_bg, activeforeground=CRT_AMBER,
            font=(f_fam, 8, "bold"), cursor="hand2", command=self._on_half_stamina_toggled,
        )
        self.half_stamina_chk.pack(side="right", padx=(6, 0))

        s_row2 = tk.Frame(right_card, bg=card_bg)
        s_row2.pack(fill="x", pady=(5, 0))

        self.unlimited_var = tk.BooleanVar(value=False)
        self.unlimited_chk = tk.Checkbutton(
            s_row2, text="UNLIM", variable=self.unlimited_var,
            bg=card_bg, fg=CRT_CORE, selectcolor=CRT_ABYSS, activebackground=card_bg, activeforeground=CRT_GREEN,
            font=(f_fam, 8, "bold"), cursor="hand2", state="disabled", command=self._on_unlimited_toggled,
        )
        self.unlimited_chk.pack(side="left", padx=(0, 6))

        self.max_refills_wrap = tk.Frame(s_row2, bg=card_bg)
        self.max_refills_wrap.pack(side="left")
        self.max_refills_lbl = tk.Label(self.max_refills_wrap, text="MAX:", bg=card_bg, fg=CRT_MID, font=(f_fam, 8, "bold"))
        self.max_refills_lbl.pack(side="left", padx=(0, 3))

        self.max_refills_var = tk.StringVar(value="5")
        self.max_refills_spin = ttk.Spinbox(
            self.max_refills_wrap, from_=0, to=999, textvariable=self.max_refills_var,
            width=4, style="Pip.TSpinbox", font=(f_fam, 8, "bold"),
        )
        self.max_refills_spin.pack(side="left")

        self.refill_counter_var = tk.StringVar(value="0 / 5")
        self.refill_counter_lbl = tk.Label(
            self.max_refills_wrap, textvariable=self.refill_counter_var,
            bg=CRT_ABYSS, fg=CRT_GREEN, font=(f_fam, 8, "bold"), padx=6, pady=1,
            highlightthickness=1, highlightbackground=CRT_DIM,
        )

        self.fallback_wrap = tk.Frame(s_row2, bg=card_bg)
        tk.Label(self.fallback_wrap, text="EMPTY:", bg=card_bg, fg=CRT_AMBER, font=(f_fam, 8, "bold")).pack(side="left", padx=(0, 3))
        self.fallback_var = tk.StringVar(value="WAIT REGEN")
        self.fallback_combo = ttk.Combobox(
            self.fallback_wrap, textvariable=self.fallback_var, values=("WAIT REGEN",),
            state="readonly", width=13, style="Pip.TCombobox", font=(f_fam, 8, "bold"),
        )
        self.fallback_combo.pack(side="left")

        self.stamina_badge_var = tk.StringVar(value="")
        self.stamina_badge_lbl = tk.Label(
            s_row2, textvariable=self.stamina_badge_var, bg=CRT_ABYSS, fg=CRT_AMBER,
            font=(f_fam, 8, "bold"), padx=6, pady=1, highlightthickness=1, highlightbackground=CRT_DIM,
        )

        # Row 3: Session Goal + Cycle Guard + Audio Toggle
        s_row3 = tk.Frame(right_card, bg=card_bg)
        s_row3.pack(fill="x", pady=(5, 0))
        tk.Label(s_row3, text="LIMIT:", bg=card_bg, fg=CRT_GREEN, font=(f_fam, 8, "bold")).pack(side="left", padx=(0, 4))
        self.goal_var = tk.StringVar(value=SESSION_GOAL_OPTIONS[0][0])
        self.goal_combo = ttk.Combobox(
            s_row3, textvariable=self.goal_var, values=tuple(lbl for lbl, _ in SESSION_GOAL_OPTIONS),
            state="readonly", width=10, style="Pip.TCombobox", font=(f_fam, 8, "bold"),
        )
        self.goal_combo.pack(side="left", padx=(0, 4))
        self.goal_combo.bind("<<ComboboxSelected>>", self._on_goal_changed)

        self.guard_btn = tk.Button(
            s_row3, text="GUARD:REAL", bg=CRT_WELL, fg=CRT_AMBER,
            activebackground=CRT_AMBER, activeforeground="#010501", relief="flat", bd=0, padx=6, pady=1,
            highlightthickness=1, highlightbackground=CRT_MID, font=(f_fam, 8, "bold"), cursor="hand2",
            command=self.open_cycle_guard,
        )
        self.guard_btn.pack(side="left", padx=(0, 4))
        self._refresh_guard_btn_label()

        self.goal_status_var = tk.StringVar(value="∞ ACTIVE")
        tk.Label(
            s_row3, textvariable=self.goal_status_var, bg=CRT_ABYSS, fg=CRT_CORE,
            font=(f_fam, 8, "bold"), padx=6, pady=1, highlightthickness=1, highlightbackground=CRT_DIM,
        ).pack(side="left")

        self.goal_chime_lbl = tk.Label(
            s_row3, text="BEEP:ON", bg=CRT_WELL, fg=CRT_GREEN,
            font=(f_fam, 8, "bold"), padx=6, pady=1, highlightthickness=1, highlightbackground=CRT_MID, cursor="hand2",
        )
        self.goal_chime_lbl.pack(side="right")
        self.goal_chime_lbl.bind("<Button-1>", lambda _e: self._toggle_goal_chime())

        # 2x2 Command Button Matrix
        btn_cluster = tk.Frame(controls_panel, bg=panel_bg)
        btn_cluster.pack(fill="x")
        btn_cluster.columnconfigure(0, weight=1)
        btn_cluster.columnconfigure(1, weight=1)

        bw, bh = 212, 36
        self.start_btn = PipButton(btn_cluster, self.art, "▶ EXECUTE", self.start_bot, width=bw, height=bh, palette="green", font_size=10)
        self.start_btn.set_state("disabled")
        self.start_btn.grid(row=0, column=0, padx=(0, 6), pady=(0, 5))

        self.pause_btn = PipButton(btn_cluster, self.art, "⏸ HOLD [F3]", self.toggle_pause, width=bw, height=bh, palette="amber", font_size=10)
        self.pause_btn.set_state("disabled")
        self.pause_btn.grid(row=0, column=1, pady=(0, 5))

        self.graceful_btn = PipButton(btn_cluster, self.art, "⏹ DRAIN [F4]", self.request_graceful_stop, width=bw, height=bh, palette="dim", font_size=10)
        self.graceful_btn.set_state("disabled")
        self.graceful_btn.grid(row=1, column=0, padx=(0, 6))

        self.stop_btn = PipButton(btn_cluster, self.art, "✕ ABORT NOW", self.stop_bot_now, width=bw, height=bh, palette="red", font_size=10)
        self.stop_btn.set_state("disabled")
        self.stop_btn.grid(row=1, column=1)

        # -------------------- LEFT BOTTOM: SYS TELEMETRY & PROFILES --------------------
        hud_panel = PipPanel(left_col, title=f"SYS TELEMETRY // {self._visual_tag}", bg_outer=CRT_ABYSS, bg_inner=panel_bg, pad_x=12, pad_y=10)
        hud_panel.pack(side="top", fill="both", expand=True)
        hud_inner = hud_panel.inner

        # 1. Quick Profile Slots
        presets_box = tk.Frame(hud_inner, bg=card_bg, highlightthickness=1, highlightbackground=card_border, padx=8, pady=5)
        presets_box.pack(fill="x", pady=(0, 5))
        p_hdr = tk.Frame(presets_box, bg=card_bg)
        p_hdr.pack(fill="x", pady=(0, 4))
        tk.Label(p_hdr, text="> PROFILE SLOTS", bg=card_bg, fg=CRT_GREEN, font=(f_fam, 8, "bold")).pack(side="left")
        tk.Label(p_hdr, text="[LOAD] // [SAVE]", bg=card_bg, fg=CRT_MID, font=(f_fam, 7)).pack(side="right")

        p_row = tk.Frame(presets_box, bg=card_bg)
        p_row.pack(fill="x")
        for col_i in range(3):
            p_row.columnconfigure(col_i, weight=1, uniform="pslot")
            slot_key = str(col_i + 1)
            slot_wrap = tk.Frame(p_row, bg=card_bg)
            slot_wrap.grid(row=0, column=col_i, sticky="ew", padx=(0, 4 if col_i < 2 else 0))
            slot_data = self._presets.get(slot_key)
            lbl_txt = f"{slot_key}:{slot_data['name']}" if isinstance(slot_data, dict) and slot_data.get("name") else f"{slot_key}:EMPTY"
            load_btn = tk.Button(
                slot_wrap, text=lbl_txt,
                bg=CRT_WELL if slot_data else CRT_BG, fg=CRT_CORE if slot_data else "#146e24",
                activebackground=CRT_GREEN, activeforeground="#010501",
                relief="flat", bd=0, pady=2, font=(f_fam, 7, "bold"),
                highlightthickness=1, highlightbackground=CRT_MID if slot_data else CRT_DIM,
                cursor="hand2", command=lambda s=slot_key: self._apply_preset_slot(s),
            )
            load_btn.pack(side="left", fill="x", expand=True)
            self._preset_load_btns[slot_key] = load_btn
            tk.Button(
                slot_wrap, text="SV", bg="#06220a", fg=CRT_GREEN,
                activebackground=CRT_GREEN, activeforeground="#010501",
                relief="flat", bd=0, padx=4, pady=2, font=(f_fam, 7, "bold"),
                highlightthickness=1, highlightbackground=CRT_DIM, cursor="hand2",
                command=lambda s=slot_key: self._save_preset_slot(s),
            ).pack(side="right", padx=(2, 0))

        # 2. Segmented 20-Tick Pip-Boy Credit Buffer Meter
        fp_box = tk.Frame(hud_inner, bg=card_bg, highlightthickness=1, highlightbackground=card_border, padx=8, pady=5)
        fp_box.pack(fill="x", pady=(0, 5))
        fp_top = tk.Frame(fp_box, bg=card_bg)
        fp_top.pack(fill="x", pady=(0, 3))
        tk.Label(fp_top, text="CRED BUFFER:", bg=card_bg, fg=CRT_MID, font=(f_fam, 7, "bold")).pack(side="left")
        self.fp_bank_var = tk.StringVar(value="0 / 20,000 CRED (0%)")
        tk.Label(fp_top, textvariable=self.fp_bank_var, bg=card_bg, fg=CRT_GREEN, font=(f_fam, 8, "bold")).pack(side="right")

        self.fp_bar_canvas = tk.Canvas(fp_box, height=11, bg=CRT_ABYSS, bd=0, highlightthickness=1, highlightbackground=CRT_DIM)
        self.fp_bar_canvas.pack(fill="x")
        self.fp_bar_canvas.bind("<Configure>", lambda _e: self._draw_fp_segments(0))

        # 3. 2x3 Live Metrics Grid
        metrics_box = tk.Frame(hud_inner, bg=card_bg, highlightthickness=1, highlightbackground=card_border, padx=8, pady=5)
        metrics_box.pack(fill="x", pady=(0, 5))

        m_grid = tk.Frame(metrics_box, bg=card_bg)
        m_grid.pack(fill="x")
        m_grid.columnconfigure(0, weight=1, uniform="mgrid")
        m_grid.columnconfigure(1, weight=1, uniform="mgrid")

        self.hud_pace_var = tk.StringVar(value="0.0 cyc/hr")
        self.hud_eta_var = tk.StringVar(value="∞ UNLIMITED")
        self.hud_last_best_var = tk.StringVar(value="-- / --")
        self.hud_avg_run_var = tk.StringVar(value="--")
        self.hud_pc_cap_var = tk.StringVar(value=self._cached_pc_cap_txt)
        self.hud_watchdog_var = tk.StringVar(value="DELTA 0s")
        self.hud_action_var = tk.StringVar(value="IDLE")

        grid_items = [
            (0, 0, "RATE", self.hud_pace_var, CRT_CORE),
            (0, 1, "ETA", self.hud_eta_var, CRT_GREEN),
            (1, 0, "LAST/BEST", self.hud_last_best_var, CRT_GREEN),
            (1, 1, "AVG CYC", self.hud_avg_run_var, CRT_AMBER),
            (2, 0, "WATCHDOG", self.hud_watchdog_var, CRT_CORE),
            (2, 1, "TWR QUOTA", self.hud_pc_cap_var, CRT_MID),
        ]
        for r_i, c_i, k_txt, v_var, v_col in grid_items:
            cell = tk.Frame(m_grid, bg=card_bg)
            cell.grid(row=r_i, column=c_i, sticky="ew", padx=(0, 6 if c_i == 0 else 0), pady=(0, 2))
            tk.Label(cell, text=f"{k_txt}:", bg=card_bg, fg=CRT_MID, font=(f_fam, 7, "bold"), width=10, anchor="w").pack(side="left")
            tk.Label(cell, textvariable=v_var, bg=card_bg, fg=v_col, font=(f_fam, 8, "bold"), anchor="w").pack(side="left", fill="x", expand=True)

        act_row = tk.Frame(metrics_box, bg=card_bg)
        act_row.pack(fill="x", pady=(2, 0))
        tk.Label(act_row, text="LAST SIG:", bg=card_bg, fg=CRT_MID, font=(f_fam, 7, "bold"), width=10, anchor="w").pack(side="left")
        tk.Label(act_row, textvariable=self.hud_action_var, bg=card_bg, fg=CRT_GREEN, font=(f_fam, 7, "bold"), anchor="w").pack(side="left", fill="x", expand=True)

        # 4. Interactive 20-Cycle CRT Latency Graph
        spark_box = tk.Frame(hud_inner, bg=card_bg, highlightthickness=1, highlightbackground=card_border, padx=8, pady=5)
        spark_box.pack(fill="both", expand=True)
        spark_top = tk.Frame(spark_box, bg=card_bg)
        spark_top.pack(fill="x", pady=(0, 3))
        tk.Label(spark_top, text="> CYCLE LATENCY [LAST 20]", bg=card_bg, fg=CRT_GREEN, font=(f_fam, 7, "bold")).pack(side="left")
        self.split_summary_var = tk.StringVar(value="LAST: -- // AVG: --")
        tk.Label(spark_top, textvariable=self.split_summary_var, bg=card_bg, fg=CRT_CORE, font=(f_fam, 7, "bold")).pack(side="right")

        self.spark_canvas = tk.Canvas(spark_box, height=58, bg=CRT_ABYSS, bd=0, highlightthickness=1, highlightbackground=CRT_DIM)
        self.spark_canvas.pack(fill="both", expand=True)
        self.spark_canvas.bind("<Configure>", lambda _e: self._redraw_sparkline())
        self.spark_canvas.bind("<Motion>", self._on_spark_hover)
        self.spark_canvas.bind("<Leave>", lambda _e: self._on_spark_leave())
        self._redraw_sparkline()

        # -------------------- RIGHT COLUMN: FULL-HEIGHT CRT TERMINAL --------------------
        log_header = tk.Frame(right_col, bg=CRT_ABYSS)
        self.log_header = log_header
        log_header.pack(fill="x", pady=(0, 6))

        log_hdr_r1 = tk.Frame(log_header, bg=CRT_ABYSS)
        log_hdr_r1.pack(fill="x", pady=(0, 4))

        log_title_img = self.art.render_phosphor_text("TERMLINK // STDOUT", font_size=16, bg_rgb=CRT_ABYSS_RGB)
        tk.Label(log_hdr_r1, image=log_title_img, bg=CRT_ABYSS, bd=0).pack(side="left", padx=(0, 6))

        self.clear_btn = PipButton(log_hdr_r1, self.art, "CLS", self.clear_log, width=64, height=26, palette="dim", font_size=9, bg_color=CRT_ABYSS)
        self.clear_btn.pack(side="right")

        self.copy_btn = PipButton(log_hdr_r1, self.art, "COPY", self.copy_log, width=74, height=26, palette="dim", font_size=9, bg_color=CRT_ABYSS)
        self.copy_btn.pack(side="right", padx=(0, 4))

        self.update_btn = PipButton(log_hdr_r1, self.art, "SYNC", lambda: self.updater.check_async(manual=True), width=74, height=26, palette="dim", font_size=9, bg_color=CRT_ABYSS)
        self.update_btn.pack(side="right", padx=(0, 4))

        self.guide_btn = PipButton(log_hdr_r1, self.art, "MAN", self.open_how_to_use, width=68, height=26, palette="green", font_size=9, bg_color=CRT_ABYSS)
        self.guide_btn.pack(side="right", padx=(0, 4))

        self.glossary_btn = PipButton(log_hdr_r1, self.art, "KEY", self.open_glossary, width=56, height=26, palette="amber", font_size=9, bg_color=CRT_ABYSS)
        self.glossary_btn.pack(side="right", padx=(0, 4))

        log_hdr_r2 = tk.Frame(log_header, bg=CRT_ABYSS)
        log_hdr_r2.pack(fill="x")

        self.bg_toggle_btn = tk.Button(
            log_hdr_r2, text="[CRT: ON]", bg=CRT_PANEL, fg=CRT_GREEN,
            activebackground=CRT_GREEN, activeforeground="#010501", relief="flat", bd=0, padx=8, pady=2,
            highlightthickness=1, highlightbackground=CRT_MID, font=(f_fam, 8, "bold"), cursor="hand2",
            command=self._toggle_terminal_bg,
        )
        self.bg_toggle_btn.pack(side="left")

        for f_code, f_lbl in (("ALL", "ALL"), ("TAPS", "IO"), ("RUNS", "OPS"), ("WARN", "ERR")):
            is_def = (f_code == "ALL")
            fb = tk.Button(
                log_hdr_r2, text=f_lbl,
                bg=CRT_GREEN if is_def else CRT_ABYSS,
                fg="#010501" if is_def else CRT_MID,
                activebackground=CRT_GREEN, activeforeground="#010501",
                relief="flat", bd=0, padx=9, pady=2,
                highlightthickness=1, highlightbackground=CRT_GREEN if is_def else CRT_DIM,
                font=(f_fam, 8, "bold"), cursor="hand2",
                command=lambda fc=f_code: self._set_log_filter(fc),
            )
            fb.pack(side="left", padx=(4, 0))
            self._filter_btns[f_code] = fb

        self.autoscroll_btn = tk.Button(
            log_hdr_r2, text="LOCK:ON", bg=CRT_PANEL, fg=CRT_GREEN,
            activebackground=CRT_GREEN, activeforeground="#010501", relief="flat", bd=0, padx=8, pady=2,
            highlightthickness=1, highlightbackground=CRT_MID, font=(f_fam, 8, "bold"), cursor="hand2",
            command=self._toggle_autoscroll,
        )
        self.autoscroll_btn.pack(side="right")

        self.bus_tag_lbl = tk.Label(
            log_hdr_r2, text=f"BUS:{self._visual_tag}", bg=CRT_PANEL, fg=CRT_MID,
            font=(f_fam, 8, "bold"), padx=7, pady=2, highlightthickness=1, highlightbackground=CRT_DIM,
        )
        self.bus_tag_lbl.pack(side="right", padx=(0, 6))

        log_container = PipPanel(right_col, bg_outer=CRT_ABYSS, bg_inner=CRT_ABYSS, pad_x=8, pad_y=8)
        log_container.pack(fill="both", expand=True)
        log_inner = log_container.inner

        log_scroll = ttk.Scrollbar(log_inner, orient="vertical", style="Pip.Vertical.TScrollbar")
        log_scroll.pack(side="right", fill="y", padx=(2, 0))

        self.log_box = CrtTerminal(log_inner, self.art, font=(f_fam, 9), bg=CRT_ABYSS)
        self.log_box.pack(side="left", fill="both", expand=True)
        self.log_box.set_yscrollcommand(log_scroll.set)
        log_scroll.configure(command=self.log_box.yview)

        self.log_box.bind_view("<Control-c>", lambda _e: self.copy_log())
        self.log_box.bind_view("<Control-C>", lambda _e: self.copy_log())
        self._toggle_terminal_bg_init()

    def _start_header_cursor_blink(self):
        def _tick():
            try:
                if not self.root.winfo_exists():
                    return
            except tk.TclError:
                return
            self._cursor_visible = not self._cursor_visible
            self._cursor_lbl.configure(fg=CRT_GREEN if self._cursor_visible else CRT_ABYSS)
            self.root.after(550, _tick)
        self.root.after(550, _tick)

    def _toggle_terminal_bg_init(self):
        self.enqueue_log(f"ROBCO-SPEC // iykyk v{CURRENT_VERSION} initialized.")
        self.enqueue_log("Select target protocol under [ OPS CONTROL ] and trigger EXECUTE.")

    def _draw_fp_segments(self, fp: int):
        c = self.fp_bar_canvas
        c.delete("all")
        w = max(40, c.winfo_width())
        segs = 20
        lit = min(segs, int(round((fp / 20000.0) * segs)))
        fill_col = CRT_AMBER if fp >= 20000 else CRT_GREEN
        sw = (w - 4) / segs
        for i in range(segs):
            x1 = 2 + i * sw + 1
            x2 = 2 + (i + 1) * sw - 2
            c.create_rectangle(x1, 2, x2, 9, fill=fill_col if i < lit else "#071a0a", outline="")

    def _refresh_strategy_btn_label(self):
        cnt = sum(1 for r in (self.nr_strategy or {}).values() if is_nr_rule_active(r))
        self.nr_strategy_btn.configure(text=f"SEQ MATRIX ({cnt})" if cnt else "SEQ MATRIX")

    def _load_presets_disk(self):
        data = {}
        try:
            if os.path.isfile(PRESETS_FILE):
                with open(PRESETS_FILE, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                if isinstance(loaded, dict):
                    data = loaded
        except Exception:
            pass
        return data

    def _save_presets_disk(self):
        try:
            with open(PRESETS_FILE, "w", encoding="utf-8") as f:
                json.dump(self._presets, f, indent=2)
        except OSError as e:
            self.enqueue_log(f"[PROFILE WARN] Save failed: {e}")

    def _build_preset_short_name(self, mode_lbl: str) -> str:
        code = next((c for lbl, c in self.MODE_OPTIONS if lbl == mode_lbl), "")
        if code == "NINJA_ROAD_ONLY":
            ret = self._get_current_retreat_target()
            return f"SEC20-R{ret - 1}" if ret > 0 else "SEC20"
        if code == "TRIAL_MISSION_ONLY":
            rk, _ = self._get_selected_difficulty_info()
            return f"CAL-{rk}"
        if code == "RAMEN_MISSION_ONLY":
            sub = self.mission_sub_var.get() or "MAT-R"
            rk, _ = self._get_selected_difficulty_info()
            return f"{sub}-{rk}"
        return "PROF"

    def _save_preset_slot(self, slot_key: str):
        mode_lbl = self.mode_combo.get() or self.mode_var.get()
        if not self._is_valid_mode_selected():
            messagebox.showinfo("Select Protocol", "Choose an active Protocol before saving a profile.")
            return
        name = self._build_preset_short_name(mode_lbl)
        self._presets[slot_key] = {
            "name": name,
            "mode_code": next((c for lbl, c in self.MODE_OPTIONS if lbl == mode_lbl), "DUAL_MODE"),
            "retreat_label": self.nr_retreat_var.get(),
            "auto_fs": bool(self.auto_friend_summon_var.get()),
            "subtype": self.mission_sub_var.get(),
            "difficulty": self.difficulty_var.get(),
            "refill": self.refill_var.get(),
            "half_stamina": bool(self.half_stamina_var.get()),
            "unlimited": bool(self.unlimited_var.get()),
            "max_refills": self.max_refills_var.get(),
            "fallback": self.fallback_var.get(),
            "goal": self.goal_var.get(),
            "cycle_guard": dict(self.humanizer_cfg),
        }
        self._save_presets_disk()
        btn = self._preset_load_btns.get(slot_key)
        if btn is not None:
            btn.configure(text=f"{slot_key}:{name}", bg=CRT_WELL, fg=CRT_CORE, highlightbackground=CRT_MID)
        self.enqueue_log(f"[PROFILE] Slot {slot_key} committed -> {name}.")

    def _apply_preset_slot(self, slot_key: str):
        if self.engine.running:
            self.enqueue_log("[PROFILE] Halt execution before switching profiles.")
            return
        data = self._presets.get(slot_key)
        if not isinstance(data, dict):
            self.enqueue_log(f"[PROFILE] Slot {slot_key} empty — click SV to store current matrix.")
            return
        mode_code = data.get("mode_code")
        mode_lbl = next((lbl for lbl, c in self.MODE_OPTIONS if c == mode_code), None)
        if not mode_lbl:
            return
        self.mode_var.set(mode_lbl)
        self.mode_combo.set(mode_lbl)
        if "half_stamina" in data:
            self.half_stamina_var.set(bool(data["half_stamina"]))
        if "subtype" in data and data["subtype"]:
            self.mission_sub_var.set(data["subtype"])
            self.mission_sub_combo.set(data["subtype"])
        self._on_mode_changed()

        if "retreat_label" in data:
            self.nr_retreat_var.set(data["retreat_label"])
            self.nr_retreat_combo.set(data["retreat_label"])
            self._on_retreat_changed()
        if "auto_fs" in data:
            self.auto_friend_summon_var.set(bool(data["auto_fs"]))
        if "subtype" in data and data["subtype"]:
            self.mission_sub_var.set(data["subtype"])
            self.mission_sub_combo.set(data["subtype"])
            self._on_mission_subtype_changed()
        if "difficulty" in data and data["difficulty"]:
            vals = self.difficulty_combo.cget("values")
            if data["difficulty"] in vals:
                self.difficulty_var.set(data["difficulty"])
                self.difficulty_combo.set(data["difficulty"])
        self._update_stamina_badge()
        if "refill" in data and data["refill"]:
            self.refill_var.set(data["refill"])
            self.refill_combo.set(data["refill"])
            self._on_refill_changed()
        if "unlimited" in data:
            self.unlimited_var.set(bool(data["unlimited"]))
            self._on_unlimited_toggled()
        if "max_refills" in data:
            self.max_refills_var.set(str(data["max_refills"]))
        if "fallback" in data and data["fallback"]:
            self.fallback_var.set(data["fallback"])
            self.fallback_combo.set(data["fallback"])
        if "goal" in data and data["goal"]:
            self.goal_var.set(data["goal"])
            self.goal_combo.set(data["goal"])
            self._on_goal_changed()
        if isinstance(data.get("cycle_guard"), dict):
            clean_h = save_humanizer_config(data["cycle_guard"])
            self._apply_humanizer_cfg(clean_h)
        self.start_btn.set_state("normal")
        self.enqueue_log(f"[PROFILE] Slot {slot_key} mounted ({data.get('name', mode_lbl)}).")

    def _toggle_goal_chime(self):
        self._goal_chime_enabled = not self._goal_chime_enabled
        if self._goal_chime_enabled:
            self.goal_chime_lbl.configure(text="BEEP:ON", fg=CRT_GREEN, highlightbackground=CRT_MID)
        else:
            self.goal_chime_lbl.configure(text="BEEP:OFF", fg=CRT_DIM, highlightbackground=CRT_DIM)

    def _get_session_goal(self):
        lbl = self.goal_combo.get() or self.goal_var.get()
        return next((val for g_lbl, val in SESSION_GOAL_OPTIONS if g_lbl == lbl), ("NONE", 0))

    def _on_goal_changed(self, _event=None):
        g_type, g_val = self._get_session_goal()
        if g_type == "NONE":
            self.goal_status_var.set("∞ ACTIVE")
        elif g_type == "RUNS":
            self.goal_status_var.set(f"0/{g_val} CYC")
        else:
            self.goal_status_var.set(f"0m/{g_val}m")

    def _on_spark_hover(self, event):
        for x1, x2, dur, kind, seq in getattr(self, "_spark_bars", []):
            if x1 <= event.x <= x2:
                tag = "OK" if kind == "clear" else "FLT"
                self.split_summary_var.set(f"#{seq}: {format_short_duration(dur)} [{tag}]")
                return
        self._on_spark_leave()

    def _on_spark_leave(self):
        if self._run_splits:
            durs = [d for d, _k, _n in self._run_splits]
            self.split_summary_var.set(f"LAST: {format_short_duration(durs[-1])} // AVG: {format_short_duration(sum(durs) / len(durs))}")
        else:
            self.split_summary_var.set("LAST: -- // AVG: --")

    def _redraw_sparkline(self):
        c = self.spark_canvas
        c.delete("all")
        self._spark_bars = []
        w = max(60, c.winfo_width())
        h = max(36, c.winfo_height())
        # Oscilloscope grid
        c.create_line(0, h // 2, w, h // 2, fill="#09240d", dash=(3, 4))
        c.create_line(0, h // 4, w, h // 4, fill="#051708")
        c.create_line(0, (h * 3) // 4, w, (h * 3) // 4, fill="#051708")

        if not self._run_splits:
            c.create_text(w // 2, h // 2, text="NO CYCLE DATA STREAMED YET", fill="#146e24", font=(self.ui_family, 8, "bold"))
            return
        bars = self._run_splits[-20:]
        max_d = max(d for d, _k, _n in bars) or 1.0
        n = len(bars)
        pad_x = 6
        avail = w - pad_x * 2
        slot_w = avail / max(n, 20)
        bar_w = max(4, slot_w - 3)
        for idx, (dur, kind, seq) in enumerate(bars):
            x1 = pad_x + idx * slot_w
            x2 = x1 + bar_w
            bh = max(5, int(((dur / max_d) * (h - 10))))
            y1 = h - 4 - bh
            y2 = h - 4
            col = CRT_RED if kind == "wipe" else (CRT_AMBER if dur > (sum(d for d, _, _ in bars) / len(bars)) * 1.12 else CRT_GREEN)
            c.create_rectangle(x1, y1, x2, y2, fill=col, outline="")
            c.create_line(x1, y1, x2, y1, fill=CRT_CORE if kind != "wipe" else "#ff8a80", width=1.5)
            self._spark_bars.append((x1, x2, dur, kind, seq))
        self._on_spark_leave()

    def _set_log_filter(self, filter_code: str):
        self._log_filter = filter_code
        for fc, btn in self._filter_btns.items():
            if fc == filter_code:
                btn.configure(bg=CRT_GREEN, fg="#010501", highlightbackground=CRT_CORE)
            else:
                btn.configure(bg=CRT_ABYSS, fg=CRT_MID, highlightbackground=CRT_DIM)
        self.log_box.delete("1.0", "end")
        matching = [m for m in self._raw_log_history if self._line_matches_filter(m)]
        if matching:
            self._render_log_lines(matching)

    def _toggle_autoscroll(self):
        self._auto_scroll_log = not self._auto_scroll_log
        if self._auto_scroll_log:
            self.autoscroll_btn.configure(text="LOCK:ON", fg=CRT_GREEN, highlightbackground=CRT_MID)
            self.log_box.see("end")
        else:
            self.autoscroll_btn.configure(text="LOCK:OFF", fg=CRT_DIM, highlightbackground=CRT_DIM)

    def _line_matches_filter(self, msg: str) -> bool:
        f = getattr(self, "_log_filter", "ALL")
        if f == "ALL":
            return True
        low = msg.lower()
        if f == "TAPS":
            return "-> tap" in low or "swipe" in low
        if f == "RUNS":
            return any(k in low for k in ("starting", "node ", "cycle", "stats", "retreat", "abort gate", "victory", "tower", "sync"))
        if f == "WARN":
            return any(k in low for k in ("warn", "err", "fail", "fault", "pause", "hold", "watchdog", "revoked", "loss", "lost"))
        return True

    def _refresh_telemetry_hud(self, now):
        if (now - self._last_hud_tick) < 0.5:
            return
        self._last_hud_tick = now

        if self.engine.last_capture_ms > 0:
            tier = self.engine.last_capture_tier
            ms = self.engine.last_capture_ms
            col = CRT_CORE if tier == "IPC" else (CRT_GREEN if tier == "RAW" else CRT_AMBER)
            self.cap_badge_var.set(f"{tier} // {ms:.0f}ms")
            self.cap_badge_lbl.configure(fg=col)
        else:
            self.cap_badge_var.set("PIPE // READY")

        fp = int(getattr(self.engine, "live_fp_bank", 0))
        fp_pct = min(100, int(round((fp / 20000.0) * 100.0)))
        self.fp_bank_var.set(f"{fp:,} / 20,000 CRED ({fp_pct}%)")
        self._draw_fp_segments(fp)

        act_lbl = sanitize_stealth_text(self.engine.last_action_label or "IDLE")
        last_act = getattr(self.engine, "last_executable_action", None)
        if isinstance(last_act, dict) and "x" in last_act and "y" in last_act:
            self.hud_action_var.set(f"{act_lbl} ({last_act['x']},{last_act['y']})")
        else:
            self.hud_action_var.set(act_lbl)

        if self._run_splits:
            durs = [d for d, _k, _n in self._run_splits]
            self.hud_last_best_var.set(f"{format_short_duration(durs[-1])} / {format_short_duration(min(durs))}")
            self.hud_avg_run_var.set(format_short_duration(sum(durs) / len(durs)))
        else:
            self.hud_last_best_var.set("-- / --")
            self.hud_avg_run_var.set("--")

        g_type, g_val = self._get_session_goal()
        if self.engine.running:
            idle_s = max(0.0, now - self.engine.last_screen_change)
            self.hud_watchdog_var.set(f"Δ {format_short_duration(idle_s)}")
            total_runs = len(self.engine.stats["all_run_final_stages"]) + self.engine.stats["mission_runs"] + self.engine.stats["pc_battles"]
            if self.active_work_seconds > 15.0:
                rph = total_runs / (self.active_work_seconds / 3600.0)
                self.hud_pace_var.set(f"{rph:.1f} cyc/hr")
            else:
                self.hud_pace_var.set("WARMING...")

            if g_type == "NONE":
                self.hud_eta_var.set("∞ UNLIMITED")
            elif g_type == "RUNS":
                rem_runs = max(0, g_val - total_runs)
                if self._run_splits:
                    avg_d = sum(d for d, _k, _n in self._run_splits) / len(self._run_splits)
                    self.hud_eta_var.set(f"~{format_short_duration(rem_runs * avg_d)}")
                else:
                    self.hud_eta_var.set(f"{rem_runs} CYC")
            else:
                rem_s = max(0.0, g_val * 60.0 - self.active_work_seconds)
                self.hud_eta_var.set(f"{format_short_duration(rem_s)}")
        else:
            self.hud_watchdog_var.set("DELTA 0s")
            self.hud_pace_var.set("0.0 cyc/hr")
            self.hud_eta_var.set("∞ UNLIMITED" if g_type == "NONE" else (f"{g_val} CYC" if g_type == "RUNS" else format_short_duration(g_val * 60)))

        if (now - self._last_pc_cap_tick) >= 5.0:
            self._last_pc_cap_tick = now
            try:
                hourly_dq, daily_cnt, _ = self.engine.load_pc_limits()
                self._cached_pc_cap_txt = f"{len(hourly_dq)}/{MAX_PC_HOURLY} // {daily_cnt}/{MAX_PC_DAILY}"
                self.hud_pc_cap_var.set(self._cached_pc_cap_txt)
            except Exception:
                pass

        now_wall = time.time()
        sel = getattr(self.engine, "selected_mode", "")

        def _update_cd_badge(key, active, next_at):
            pair = getattr(self, "_card_cd_widgets", {}).get(key)
            if not pair:
                return
            var, lbl = pair
            if not self.engine.running or not active:
                var.set("")
                lbl.configure(bg=CRT_PANEL, highlightbackground=CRT_PANEL)
            elif next_at > now_wall:
                var.set(f"T-{format_short_duration(next_at - now_wall)}")
                lbl.configure(bg="#1f1300", fg=CRT_AMBER, highlightbackground=CRT_AMBER)
            else:
                var.set("[READY]")
                lbl.configure(bg="#06280c", fg=CRT_GREEN, highlightbackground=CRT_GREEN)

        _update_cd_badge("NR", sel in ("NINJA_ROAD_ONLY", "DUAL_MODE"), getattr(self.engine, "live_nr_next_at", 0.0))
        _update_cd_badge("PC", sel in ("PHANTOM_CASTLE_ONLY", "DUAL_MODE"), getattr(self.engine, "live_pc_next_at", 0.0))
        _update_cd_badge("MISSION", sel in ("RAMEN_MISSION_ONLY", "TRIAL_MISSION_ONLY"), getattr(self.engine, "live_mission_next_at", 0.0))

    def _on_header_resize(self, event):
        w, h = int(event.width), int(event.height)
        if w < 100 or h < 40:
            return
        if (w, h) != self._last_banner_size:
            self._pending_banner_size = (w, h)
            job = getattr(self, "_hdr_bg_job", None)
            if job is not None:
                try:
                    self.root.after_cancel(job)
                except tk.TclError:
                    pass
            self._hdr_bg_job = self.root.after(90, self._rebuild_header_bg)
        cy = h // 2
        self.header_canvas.coords(self._hdr_logo_item, 16, cy)
        self.header_canvas.coords(self._hdr_title_item, 72, cy)
        if hasattr(self, "_hdr_badges_win"):
            self.header_canvas.coords(self._hdr_badges_win, 74 + self._hdr_title_photo.width() + 6, cy)
        self.header_canvas.coords(self._hdr_status_win, w - 84, cy)
        if hasattr(self, "_hdr_sprite_win"):
            self.header_canvas.coords(self._hdr_sprite_win, w - 12, cy)
            self.header_canvas.itemconfigure(self._hdr_sprite_win, anchor="e")

    def _rebuild_header_bg(self):
        self._hdr_bg_job = None
        w, h = getattr(self, "_pending_banner_size", (0, 0))
        if w < 100 or h < 40 or (w, h) == self._last_banner_size:
            return
        self._last_banner_size = (w, h)
        pil = self.art.build_crt_bg_pil(w, h, scanline_strength=0.35, radial_glow=0.05, top_rgb=CRT_ABYSS_RGB)
        self._header_bg_photo = ImageTk.PhotoImage(pil)
        self.header_canvas.itemconfigure(self._hdr_bg_item, image=self._header_bg_photo)

    def _is_valid_mode_selected(self):
        selected_label = self.mode_combo.get() or self.mode_var.get()
        return any(label == selected_label for label, _ in self.MODE_OPTIONS)

    def _populate_difficulties(self, raw_pairs, preserve_rank=True):
        prev_rank = self._get_selected_difficulty_info()[0] if preserve_rank else None
        is_half = bool(self.half_stamina_var.get())
        entries = []
        for rank, normal_stam in raw_pairs:
            shown_stam = max(1, normal_stam // 2) if is_half else normal_stam
            label = f"TIER-{rank} ({shown_stam} PWR)"
            entries.append((rank, normal_stam, label))

        self._active_difficulty_entries = entries
        labels = tuple(e[2] for e in entries)
        self.difficulty_combo.configure(values=labels)

        chosen = next((e[2] for e in entries if e[0] == prev_rank), labels[0] if labels else "")
        self.difficulty_var.set(chosen)
        self.difficulty_combo.set(chosen)
        self._update_stamina_badge()

    def _get_selected_difficulty_info(self):
        selected_label = self.mode_combo.get() or self.mode_var.get()
        mode_code = next((code for label, code in self.MODE_OPTIONS if label == selected_label), None)
        current_label = self.difficulty_combo.get() or self.difficulty_var.get()
        for rank, normal_stam, label in self._active_difficulty_entries:
            if label == current_label:
                return rank, normal_stam
        if self._active_difficulty_entries:
            return self._active_difficulty_entries[0][0], self._active_difficulty_entries[0][1]
        if mode_code == "STORY_GRINDER":
            return "N", 20
        return "S", DEFAULT_MISSION_STAMINA

    def _update_stamina_badge(self):
        selected_label = self.mode_combo.get() or self.mode_var.get()
        mode_code = next((code for label, code in self.MODE_OPTIONS if label == selected_label), None)
        is_half = bool(self.half_stamina_var.get())

        if mode_code in ("RAMEN_MISSION_ONLY", "TRIAL_MISSION_ONLY") and self._active_difficulty_entries:
            rank, normal_stam = self._get_selected_difficulty_info()
            eff_stam = max(1, normal_stam // 2) if is_half else normal_stam
            tag = " [0.5x]" if is_half else ""
            self.stamina_badge_var.set(f"{eff_stam} PWR // {eff_stam}m{tag}")
            if not self.stamina_badge_lbl.winfo_ismapped():
                self.stamina_badge_lbl.pack(side="right")
        elif mode_code == "NINJA_ROAD_ONLY":
            nr_wait = 10 if is_half else 20
            tag = " [0.5x]" if is_half else ""
            self.stamina_badge_var.set(f"S20: {nr_wait} PWR // {nr_wait}m{tag}")
            if not self.stamina_badge_lbl.winfo_ismapped():
                self.stamina_badge_lbl.pack(side="right")
        else:
            if self.stamina_badge_lbl.winfo_ismapped():
                self.stamina_badge_lbl.pack_forget()

    def _on_half_stamina_toggled(self):
        selected_label = self.mode_combo.get() or self.mode_var.get()
        mode_code = next((code for label, code in self.MODE_OPTIONS if label == selected_label), None)
        if mode_code == "RAMEN_MISSION_ONLY":
            subtype = self.mission_sub_combo.get() or self.mission_sub_var.get()
            self._populate_difficulties(
                STANDARD_MISSION_DATA.get(subtype, STANDARD_MISSION_DATA["MAT-R"]),
                preserve_rank=True,
            )
        elif mode_code == "TRIAL_MISSION_ONLY":
            self._populate_difficulties(TRIAL_MISSION_DATA, preserve_rank=True)
        elif mode_code == "STORY_GRINDER":
            sub_idx = self.mission_sub_combo.get() or self.mission_sub_var.get()
            self._populate_difficulties(
                STORY_DIFFICULTY_DATA.get(sub_idx, STORY_DIFFICULTY_DATA["SUB-A"]),
                preserve_rank=True,
            )
        else:
            self._update_stamina_badge()

    def _on_refill_changed(self, _event=None):
        refill_label = self.refill_combo.get() or self.refill_var.get()
        refill_code = next((code for label, code in REFILL_OPTIONS if label == refill_label), "NONE")

        if refill_code == "NONE":
            self.unlimited_chk.configure(state="disabled")
            if self.unlimited_var.get():
                self.unlimited_var.set(False)
                self._on_unlimited_toggled()
        else:
            if not self.engine.running:
                self.unlimited_chk.configure(state="normal")

        fallback_opts = DEPLETION_FALLBACK_OPTIONS.get(refill_code, DEPLETION_FALLBACK_OPTIONS["NONE"])
        labels = tuple(lbl for lbl, _ in fallback_opts)
        self.fallback_combo.configure(values=labels)
        if self.fallback_var.get() not in labels:
            self.fallback_var.set(labels[0])

    def _on_unlimited_toggled(self):
        is_unlimited = bool(self.unlimited_var.get())
        if is_unlimited:
            if self.max_refills_wrap.winfo_manager():
                self.max_refills_wrap.pack_forget()
            if not self.fallback_wrap.winfo_manager():
                self.fallback_wrap.pack(side="left")
        else:
            if self.fallback_wrap.winfo_manager():
                self.fallback_wrap.pack_forget()
            if not self.max_refills_wrap.winfo_manager():
                self.max_refills_wrap.pack(side="left")

    def _on_mission_subtype_changed(self, _event=None):
        selected_label = self.mode_combo.get() or self.mode_var.get()
        mode_code = next((code for label, code in self.MODE_OPTIONS if label == selected_label), None)
        if mode_code == "STORY_GRINDER":
            sub_idx = self.mission_sub_combo.get() or self.mission_sub_var.get()
            if sub_idx not in ("SUB-A", "SUB-B"):
                sub_idx = "SUB-A"
            self.mission_sub_var.set(sub_idx)
            self._populate_difficulties(
                STORY_DIFFICULTY_DATA.get(sub_idx, STORY_DIFFICULTY_DATA["SUB-A"]),
                preserve_rank=True,
            )
            return
        if mode_code == "TRIAL_MISSION_ONLY":
            el = self.mission_sub_combo.get() or self.mission_sub_var.get()
            if el not in TRIAL_ELEMENT_CHOICES:
                el = TRIAL_ELEMENT_CHOICES[0]
            self.mission_sub_var.set(el)
            self._update_stamina_badge()
            return

        subtype = self.mission_sub_combo.get() or self.mission_sub_var.get()
        if subtype not in STANDARD_MISSION_DATA:
            subtype = "MAT-R"
        self.mission_sub_var.set(subtype)
        self.mission_title_var.set(f"SUPPLY // {subtype}")
        self._populate_difficulties(STANDARD_MISSION_DATA[subtype], preserve_rank=False)

    def _on_mode_changed(self, _event=None):
        selected_label = self.mode_combo.get() or self.mode_var.get()
        mode_code = next((code for label, code in self.MODE_OPTIONS if label == selected_label), None)

        for widget in (self.nr_retreat_wrap, self.mission_sub_wrap, self.difficulty_wrap, getattr(self, "pc_closed_wrap", None)):
            if widget is not None and (widget.winfo_ismapped() or bool(widget.winfo_manager())):
                widget.pack_forget()

        if mode_code == "DUAL_MODE":
            self.mission_title_var.set("SUPPLY / CAL NODE")
            self.mission_main_var.set(f"{self.engine.stats.get('mission_runs', 0)} CYC")
            self.mission_card_sub_var.set(f"{self.engine.stats.get('pills_spent', 0)} CELLS // {self.engine.stats.get('pearls_spent', 0)} CORES")
            self._active_difficulty_entries = []
            self.difficulty_combo.configure(values=())
            self.difficulty_var.set("")
            self.nr_retreat_wrap.pack(side="left")
            if not self.pc_available_var.get():
                self.pc_closed_wrap.pack(side="left", padx=(6, 0))
        elif mode_code == "PHANTOM_CASTLE_ONLY":
            self.mission_title_var.set("TOWER OPS")
            self.mission_main_var.set(f"{self.engine.stats.get('pc_battles', 0)} CYC")
            self.mission_card_sub_var.set(f"{self.engine.stats.get('pc_victories', 0)}W // {self.engine.stats.get('pc_losses', 0)}L")
            self._active_difficulty_entries = []
            self.difficulty_combo.configure(values=())
            self.difficulty_var.set("")
            if not self.pc_available_var.get():
                self.pc_closed_wrap.pack(side="left", padx=(6, 0))
        elif mode_code == "NINJA_ROAD_ONLY":
            self.mission_title_var.set("SUPPLY / CAL NODE")
            self.mission_main_var.set(f"{self.engine.stats.get('mission_runs', 0)} CYC")
            self.mission_card_sub_var.set(f"{self.engine.stats.get('pills_spent', 0)} CELLS // {self.engine.stats.get('pearls_spent', 0)} CORES")
            self._active_difficulty_entries = []
            self.difficulty_combo.configure(values=())
            self.difficulty_var.set("")
            self.nr_retreat_wrap.pack(side="left")
        elif mode_code == "RAMEN_MISSION_ONLY":
            self.mission_sub_combo.configure(values=tuple(STANDARD_MISSION_DATA.keys()))
            subtype = self.mission_sub_combo.get() or self.mission_sub_var.get()
            if subtype not in STANDARD_MISSION_DATA:
                subtype = "MAT-R"
                self.mission_sub_var.set(subtype)
                self.mission_sub_combo.set(subtype)
            self.mission_title_var.set(f"SUPPLY // {subtype}")
            self.mission_main_var.set(f"{self.engine.stats.get('mission_runs', 0)} CYC")
            self.mission_card_sub_var.set(f"{self.engine.stats.get('pills_spent', 0)} CELLS // {self.engine.stats.get('pearls_spent', 0)} CORES")
            self.mission_sub_wrap.pack(side="left", padx=(0, 10))
            self.difficulty_wrap.pack(side="left")
            self._populate_difficulties(STANDARD_MISSION_DATA[subtype], preserve_rank=False)
        elif mode_code == "TRIAL_MISSION_ONLY":
            self.mission_title_var.set("CALIBRATION NODE")
            self.mission_main_var.set(f"{self.engine.stats.get('mission_runs', 0)} CYC")
            self.mission_card_sub_var.set(f"{self.engine.stats.get('pills_spent', 0)} CELLS // {self.engine.stats.get('pearls_spent', 0)} CORES")
            self.mission_sub_combo.configure(values=TRIAL_ELEMENT_CHOICES)
            el = self.mission_sub_combo.get() or self.mission_sub_var.get()
            if el not in TRIAL_ELEMENT_CHOICES:
                el = TRIAL_ELEMENT_CHOICES[0]
                self.mission_sub_var.set(el)
                self.mission_sub_combo.set(el)
            self.mission_sub_wrap.pack(side="left", padx=(0, 10))
            self.difficulty_wrap.pack(side="left")
            self._populate_difficulties(TRIAL_MISSION_DATA, preserve_rank=False)
        else:
            self.mission_title_var.set("SUPPLY / CAL NODE")
            self.mission_main_var.set(f"{self.engine.stats.get('mission_runs', 0)} CYC")
            self.mission_card_sub_var.set(f"{self.engine.stats.get('pills_spent', 0)} CELLS // {self.engine.stats.get('pearls_spent', 0)} CORES")
            self._active_difficulty_entries = []
            self.difficulty_combo.configure(values=())
            self.difficulty_var.set("")

        self._update_stamina_badge()
        self._refresh_start_availability()

    def _on_pc_override_toggled(self):
        if not self.engine.running:
            self._refresh_start_availability()

    def _refresh_start_availability(self):
        if self.engine.running:
            return
        selected_label = self.mode_combo.get() or self.mode_var.get()
        mode_code = next((code for label, code in self.MODE_OPTIONS if label == selected_label), None)
        if not mode_code:
            self.start_btn.set_state("disabled")
            return
        self.start_btn.set_state("normal")

    def _toggle_terminal_bg(self):
        is_on = self.log_box.toggle_bg()
        if is_on:
            self.bg_toggle_btn.configure(text="[CRT: ON]", fg=CRT_GREEN, highlightbackground=CRT_MID)
        else:
            self.bg_toggle_btn.configure(text="[CRT: OFF]", fg=CRT_DIM, highlightbackground=CRT_DIM)

    def _get_current_retreat_target(self):
        retreat_label = self.nr_retreat_combo.get() or self.nr_retreat_var.get()
        return next((val for label, val in NR_RETREAT_OPTIONS if label == retreat_label), 0)

    def _on_retreat_changed(self, _event=None):
        if hasattr(self, "nr_tracker"):
            target = self._get_current_retreat_target()
            self.nr_tracker.update_retreat(target)

    def get_line_style(self, body):
        lower = body.lower()
        if any(k in lower for k in ("[warn", "[err", "fault", "revoked", "failed", "abort", "loss", "crash")):
            return "[!]", "error"
        if any(k in lower for k in ("===", "---", "***", "audit summary")):
            return ">", "banner"
        if "-> tap" in lower or "swipe" in lower:
            return "$", "tap"
        if "match:" in lower or "ready" in lower or "sync" in lower:
            return "*", "match"
        return ">", "body"

    def _configure_log_tags(self):
        f_fam = self.ui_family
        self.log_box.tag_configure("timestamp", foreground="#116b22", font=(f_fam, 9))
        self.log_box.tag_configure("body", foreground=CRT_GREEN, font=(f_fam, 9))
        self.log_box.tag_configure("tap", foreground="#5eff8a", font=(f_fam, 9, "bold"))
        self.log_box.tag_configure("match", foreground=CRT_CORE, font=(f_fam, 9, "bold"))
        self.log_box.tag_configure("banner", foreground=CRT_AMBER, font=(f_fam, 9, "bold"))
        self.log_box.tag_configure("hotkey", foreground=CRT_AMBER, font=(f_fam, 9, "bold"))
        self.log_box.tag_configure("recovery", foreground=CRT_CORE, font=(f_fam, 9, "bold"))
        self.log_box.tag_configure("system", foreground=CRT_MID, font=(f_fam, 9, "bold"))
        self.log_box.tag_configure("error", foreground=CRT_RED, font=(f_fam, 9, "bold"))

    def _setup_hotkeys(self):
        self.root.bind("<F3>", lambda _e: self.toggle_pause())
        self.root.bind("<F4>", lambda _e: self.request_graceful_stop())
        if os.name == "nt":
            self._poll_global_hotkeys()

    def _poll_global_hotkeys(self):
        if getattr(self, "_closing", False):
            return
        try:
            user32 = ctypes.windll.user32
            focus_ok = (self.root.focus_displayof() is not None)
            f3_down = bool(user32.GetAsyncKeyState(0x72) & 0x8000)
            f4_down = bool(user32.GetAsyncKeyState(0x73) & 0x8000)
            if f3_down and not getattr(self, "_f3_was_down", False) and focus_ok and self.engine.running:
                self.toggle_pause()
            if f4_down and not getattr(self, "_f4_was_down", False) and focus_ok and self.engine.running:
                self.request_graceful_stop()
            self._f3_was_down = f3_down
            self._f4_was_down = f4_down
        except Exception:
            pass
        self.root.after(120, self._poll_global_hotkeys)

    def _update_radar_from_log(self, msg):
        if not hasattr(self, "nr_tracker"):
            return
        m_stage = re.search(r"\[(?:NODE|Map)\s*(\d+)/20\b", msg, re.IGNORECASE)
        if m_stage:
            self.nr_tracker.update_stage(int(m_stage.group(1)), self._get_current_retreat_target())
        elif any(k in msg for k in ("CYCLE COMPLETE", "UNIT FAULT", "ABORT GATE TRIGGERED")):
            self.nr_tracker.update_stage(0, self._get_current_retreat_target())
        elif any(k in msg for k in ("STOPPED", "ABORT NOW")):
            self.nr_tracker.update_stage(0, self._get_current_retreat_target())

    def _render_log_lines(self, msgs):
        self.log_box.configure(state="normal")
        for msg in msgs:
            self._update_radar_from_log(msg)
            m_ts = re.match(r"^(\[\d{2}:\d{2}:\d{2}\])\s*(.*)$", msg)
            if m_ts:
                ts, body = m_ts.group(1), m_ts.group(2)
            else:
                ts, body = "", msg

            runs = []
            if ts:
                runs.append((ts + " ", "timestamp"))

            prefix, def_tag = self.get_line_style(body)
            stripped = body.strip()
            if stripped.startswith(("===", "---", "***")) or "AUDIT SUMMARY" in stripped:
                runs.append((body, "banner"))
            elif "[SYNC]" in body or "[ADB]" in body or "[PROFILE]" in body or "[CFG]" in body or "[CAPTURE]" in body.upper():
                runs.append((f"{prefix} {body}", "system"))
            else:
                runs.append((f"{prefix} ", def_tag))
                m_tap = re.search(r"\(Match:\s*[0-9.]+\)|\->\s*Tap\s*\([^)]+\)|Tap\s*\([^)]+\)", body)
                if m_tap:
                    runs.append((body[:m_tap.start()], def_tag))
                    seg_txt = m_tap.group(0)
                    runs.append((seg_txt, "match" if "Match:" in seg_txt else "tap"))
                    rest = body[m_tap.end():]
                    m_tap2 = re.search(r"(Tap\s*\([^)]+\))", rest)
                    if m_tap2:
                        runs.append((rest[:m_tap2.start()], def_tag))
                        runs.append((m_tap2.group(1), "tap"))
                        runs.append((rest[m_tap2.end():], def_tag))
                    else:
                        runs.append((rest, def_tag))
                else:
                    runs.append((body, def_tag))

            runs.append(("\n", "body"))
            self.log_box.insert_runs(runs)
        if getattr(self, "_auto_scroll_log", True):
            self.log_box.see("end")
        self.log_box.configure(state="disabled")

    def _append_styled_log(self, msgs):
        visible_batch = []
        for raw_msg in msgs:
            msg = sanitize_stealth_text(raw_msg)
            self._raw_log_history.append(msg)
            low_m = msg.lower()
            is_stats_row = (
                "proc fault recoveries" in low_m
                or "fault recoveries" in low_m
                or (raw_msg.startswith("  ") and " : " in msg)
            )
            if (not is_stats_row) and any(k in low_m for k in (
                "[sys-check]", "target expired", "no adb device", "no emulator",
                "[error]", "[fatal]", "fatal", "unable to connect", "cannot connect",
                "device offline", "disconnected", "hold //", "cells depleted",
                "proc fault", "frame stall", "stop bot", "connection lost",
                "exhausted", "halted",
            )):
                self._last_stop_reason = msg[:220]
            if self._line_matches_filter(msg):
                visible_batch.append(msg)
        if visible_batch:
            self._render_log_lines(visible_batch)

    def enqueue_log(self, msg):
        self.log_queue.put(sanitize_stealth_text(msg))

    def enqueue_state(self, status_text, stats, running, paused):
        st = sanitize_stealth_text(status_text) if status_text else status_text
        self.ui_queue.put((st, stats, running, paused))

    def enqueue_loading(self, progress, text):
        self.loading_queue.put((progress, sanitize_stealth_text(text)))

    def enqueue_device(self, serial):
        self.device_queue.put(serial)

    def _on_device_assigned(self, serial):
        if not serial:
            return
        matched = next((e for e in getattr(self, "_instance_entries", []) if e.get("serial") == serial), None)
        if matched and matched.get("name") and matched.get("mumu_index") is not None:
            self.root.title(f"iykyk v{CURRENT_VERSION} // [{matched['name']} @ {serial}] // {self._visual_tag}")
        else:
            self.root.title(f"iykyk v{CURRENT_VERSION} // [{serial}] // {self._visual_tag}")

    def _apply_discovered_instances(self, entries):
        self._instance_entries = list(entries or [])
        self._instance_label_map = {}
        values = ["AUTO [FIRST FREE]"]
        for entry in self._instance_entries:
            lbl = entry["label"]
            self._instance_label_map[lbl] = entry
            values.append(lbl)
        if getattr(self, "device_combo", None) is None:
            return
        self.device_combo.configure(values=tuple(values))
        pref_serial = getattr(self.engine, "preferred_serial", "")
        if pref_serial:
            matched = next((e for e in self._instance_entries if e.get("serial") == pref_serial), None)
            if matched:
                self.device_var.set(matched["label"])
            else:
                pref_name = getattr(self.engine, "preferred_label", "")
                self.device_var.set(f"{pref_name or pref_serial} [OFFLINE]")
        else:
            self.device_var.set("AUTO [FIRST FREE]")

    def _refresh_devices_clicked(self):
        if self.engine.running:
            return
        self.device_var.set("SCANNING VMs...")
        threading.Thread(target=self._precheck_device_async, args=(True,), daemon=True).start()

    def _on_device_selected(self, _event=None):
        if self.engine.running:
            return
        selected = self.device_combo.get() or self.device_var.get()
        entry = self._instance_label_map.get(selected)
        if entry is None:
            serial, name = "", ""
        else:
            serial, name = entry["serial"], entry.get("name", "")
        save_selected_instance(serial, name)
        self.engine.set_preferred_device(serial, name)
        threading.Thread(target=self._switch_device_async, args=(serial, name), daemon=True).start()

    def _switch_device_async(self, serial: str, name: str):
        try:
            entries = discover_emulator_instances(self.engine.adb)
            self.instances_queue.put(entries)
            target_serial = serial
            if not target_serial:
                free_entry = next((e for e in entries if not e.get("claimed")), None)
                if free_entry:
                    target_serial = free_entry["serial"]

            devs = self.engine.adb.device_list()
            chosen = next((d for d in devs if d.serial == target_serial), None) if target_serial else None
            if chosen is not None:
                c_res = get_adb_device_resolution(chosen, timeout=2.0)
                if not is_expected_resolution(c_res):
                    res_txt = f"{c_res[0]}x{c_res[1]}" if c_res else "unknown"
                    self.enqueue_log(
                        f"[ADB WARN] {chosen.serial} {res_txt} != {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}; skipped."
                    )
                    return
                is_claimed, owner_pid = is_device_claimed_by_other(chosen.serial)
                if is_claimed:
                    self.enqueue_log(f"[ADB WARN] {chosen.serial} busy (PID {owner_pid}).")
                    return
                chosen.shell("echo ping", timeout=2.0)
                if self.engine.device is not None and self.engine.device.serial != chosen.serial:
                    self.engine.release_current_device()
                if claim_device(chosen.serial):
                    self.engine._ipc_capture.disconnect()
                    self.engine._ipc_retry_after = 0.0
                    self.engine.device = chosen
                    self.engine._raw_screencap_supported = True
                    self.engine._raw_fail_streak = 0
                    self.engine.active_game_package = None
                    self.engine._detect_foreground_package()
                    self.enqueue_device(chosen.serial)
                    desc = f"{name} ({chosen.serial})" if name and name != chosen.serial else chosen.serial
                    self.enqueue_log(f"[ADB] Endpoint pinned -> {desc}." if serial else f"[ADB] Auto bound -> {desc}.")
            elif serial:
                self.enqueue_log(f"[ADB WARN] Target {name or serial} ({serial}) offline.")
        except Exception as e:
            self.enqueue_log(f"[ADB ERR] Switch failed: {e}")

    def _precheck_device_async(self, manual_refresh=False):
        try:
            entries = discover_emulator_instances(self.engine.adb)
            pref_serial = getattr(self.engine, "preferred_serial", "")
            pref_name = getattr(self.engine, "preferred_label", "")
            if pref_serial and not any(e.get("serial") == pref_serial for e in entries) and pref_name:
                by_name = next((e for e in entries if e.get("name") == pref_name), None)
                if by_name is not None:
                    pref_serial = by_name["serial"]
                    save_selected_instance(pref_serial, pref_name)
                    self.engine.set_preferred_device(pref_serial, pref_name)

            self.instances_queue.put(entries)
            if manual_refresh:
                if entries:
                    summary = ", ".join(e["label"] for e in entries)
                    self.enqueue_log(f"[ADB] Discovered {len(entries)} {EXPECTED_WIDTH}x{EXPECTED_HEIGHT} endpoint(s): {summary}")
                else:
                    self.enqueue_log(f"[ADB WARN] No active {EXPECTED_WIDTH}x{EXPECTED_HEIGHT} endpoints discovered.")

            devs = self.engine.adb.device_list()
            if not devs:
                return

            if pref_serial:
                chosen = next((d for d in devs if d.serial == pref_serial), None)
                if chosen is not None:
                    claimed, _ = is_device_claimed_by_other(chosen.serial)
                    if not claimed and is_expected_resolution(get_adb_device_resolution(chosen, timeout=2.0)):
                        try:
                            chosen.shell("echo ping", timeout=2.0)
                            if self.engine.device is not None and self.engine.device.serial != chosen.serial:
                                self.engine.release_current_device()
                            if claim_device(chosen.serial):
                                self.engine._ipc_capture.disconnect()
                                self.engine._ipc_retry_after = 0.0
                                self.engine.device = chosen
                                self.engine._raw_screencap_supported = True
                                self.engine._raw_fail_streak = 0
                                self.engine.active_game_package = None
                                self.engine._detect_foreground_package()
                                self.enqueue_device(chosen.serial)
                        except Exception:
                            pass
                return

            ordered_serials = [e["serial"] for e in entries if not e.get("claimed")]

            for serial in ordered_serials:
                d = next((dev for dev in devs if dev.serial == serial), None)
                if d is None:
                    continue
                claimed, _ = is_device_claimed_by_other(d.serial)
                if not claimed:
                    try:
                        d.shell("echo ping", timeout=2.0)
                        if self.engine.device is not None and self.engine.device.serial != d.serial:
                            self.engine.release_current_device()
                        if claim_device(d.serial):
                            self.engine._ipc_capture.disconnect()
                            self.engine._ipc_retry_after = 0.0
                            self.engine.device = d
                            self.engine._raw_screencap_supported = True
                            self.engine._raw_fail_streak = 0
                            self.engine.active_game_package = None
                            self.engine._detect_foreground_package()
                            self.enqueue_device(d.serial)
                            break
                    except Exception:
                        continue
        except Exception:
            pass

    def _poll_queues(self):
        try:
            self._poll_queues_inner()
        except Exception as exc:
            try:
                self._raw_log_history.append(f"[UI Poll Warn] {exc}")
            except Exception:
                pass
        finally:
            try:
                self.root.after(100, self._poll_queues)
            except Exception:
                pass

    def _poll_queues_inner(self):
        now = time.monotonic()
        dt = now - self.last_tick_time
        self.last_tick_time = now
        self._refresh_telemetry_hud(now)

        while not self.device_queue.empty():
            dev_serial = self.device_queue.get_nowait()
            self._on_device_assigned(dev_serial)

        latest_instances = None
        while not self.instances_queue.empty():
            latest_instances = self.instances_queue.get_nowait()
        if latest_instances is not None:
            self._apply_discovered_instances(latest_instances)

        while not self.loading_queue.empty():
            prog, text = self.loading_queue.get_nowait()
            if hasattr(self, "loading_overlay"):
                if prog < 0:
                    self.loading_overlay.show_error(text)
                elif prog >= 1.0:
                    self.loading_overlay.update_progress(1.0, text)
                else:
                    if not self.loading_overlay.active:
                        self.loading_overlay.show(text)
                    self.loading_overlay.update_progress(prog, text)

        self._session_total_uptime_sec += dt
        self._session_total_work_sec = self._session_total_uptime_sec
        PublicNetworkTelemetry.set_uptime(self._session_total_uptime_sec)
        self.total_timer_var.set(f"TOTAL: {format_duration(self._session_total_uptime_sec)}")

        on_break = bool(self.engine.running and getattr(self.engine, "is_on_scheduled_break", False))
        if on_break:
            self._session_cooldown_sec += dt
            self.cooldown_timer_var.set(f"COOL: {format_duration(self._session_cooldown_sec)} [IN COOLDOWN]")
            self.cooldown_timer_lbl.configure(fg=CRT_AMBER, highlightbackground=CRT_AMBER)
            self.shift_timer_var.set(
                f"MODE [HOLD]: {format_duration(self.active_work_seconds)}"
                if self.engine.paused
                else f"MODE [COOL]: {format_duration(self.active_work_seconds)}"
            )
            if (not self._was_on_break) or (now - self._last_webhook_sync_mono) >= 30.0:
                self._last_webhook_sync_mono = now
                self._last_webhook_stats_sig = self._get_cumulative_webhook_stats()
                self._push_webhook_telemetry("HOLD // COOL-DOWN", color=0xFFB833)
        elif self.engine.running and not self.engine.paused:
            self.active_work_seconds += dt
            self.shift_timer_var.set(f"MODE: {format_duration(self.active_work_seconds)}")
            self.cooldown_timer_var.set(f"COOL: {format_duration(self._session_cooldown_sec)}")
            self.cooldown_timer_lbl.configure(fg=CRT_MID, highlightbackground=CRT_DIM)
            cur_sig = self._get_cumulative_webhook_stats()
            stats_changed = (cur_sig != self._last_webhook_stats_sig and (now - self._last_webhook_sync_mono) >= 3.0)
            if self._was_on_break or stats_changed or (now - self._last_webhook_sync_mono) >= 30.0:
                self._last_webhook_sync_mono = now
                self._last_webhook_stats_sig = cur_sig
                self._push_webhook_telemetry("EXECUTING", color=0x1BFF3C)
        elif self.engine.running and self.engine.paused:
            self.shift_timer_var.set(f"MODE [HOLD]: {format_duration(self.active_work_seconds)}")
            self.cooldown_timer_var.set(f"COOL: {format_duration(self._session_cooldown_sec)}")
            self.cooldown_timer_lbl.configure(fg=CRT_MID, highlightbackground=CRT_DIM)
            if (now - self._last_webhook_sync_mono) >= 45.0:
                self._last_webhook_sync_mono = now
                self._last_webhook_stats_sig = self._get_cumulative_webhook_stats()
                self._push_webhook_telemetry("HOLDING [F3]", color=0xFFB833)
        else:
            self.cooldown_timer_var.set(f"COOL: {format_duration(self._session_cooldown_sec)}")
            self.cooldown_timer_lbl.configure(fg=CRT_MID, highlightbackground=CRT_DIM)
            if (now - self._last_webhook_sync_mono) >= 45.0:
                self._last_webhook_sync_mono = now
                idle_sig = getattr(self, "_last_webhook_signal", "STANDBY")
                idle_sig = "STOPPED" if idle_sig == "STOPPED" else "STANDBY"
                idle_col = 0xFF453A if idle_sig == "STOPPED" else 0x18B832
                self._push_webhook_telemetry(idle_sig, color=idle_col)
        self._was_on_break = on_break

        if RemoteSecurityManager.public_webhook_url and now >= self._public_next_sync_mono:
            self._public_next_sync_mono = now + random.uniform(55.0, 80.0)
            self._sync_public_telemetry(leaving=False, sync=False)

        batch_msgs = []
        while not self.log_queue.empty():
            batch_msgs.append(self.log_queue.get_nowait())
        if batch_msgs:
            self._append_styled_log(batch_msgs)

        latest_ui = None
        while not self.ui_queue.empty():
            latest_ui = self.ui_queue.get_nowait()
        if latest_ui is not None:
            status_text, stats, running, paused = latest_ui
            if status_text:
                self.status_var.set(f"● {status_text.upper()}")
                st_lower = status_text.lower()
                if (
                    running
                    and hasattr(self, "loading_overlay")
                    and getattr(self.loading_overlay, "active", False)
                    and "connect" not in st_lower
                    and "init" not in st_lower
                ):
                    self.loading_overlay.hide()
                if "running" in st_lower or "active" in st_lower or "executing" in st_lower:
                    self.status_lbl.configure(fg=CRT_GREEN, highlightbackground=CRT_GREEN)
                    self.radar_emblem.set_state("running")
                    self.osc_emblem.set_state("running")
                elif "hold" in st_lower or "paused" in st_lower or "waiting" in st_lower or "cooldown" in st_lower:
                    self.status_lbl.configure(fg=CRT_AMBER, highlightbackground=CRT_AMBER)
                    self.radar_emblem.set_state("resting")
                    self.osc_emblem.set_state("resting")
                    if paused and any(k in st_lower for k in ("human check", "frame stall", "proc fault", "cells depleted")):
                        self._send_user_ping_alert(
                            f"ISSUE DETECTED: {status_text.upper()}",
                            self._last_stop_reason or status_text,
                            color=0xFFB833,
                            sync=False,
                        )
                elif "fault" in st_lower or "abort" in st_lower:
                    self.status_lbl.configure(fg=CRT_RED, highlightbackground=CRT_RED)
                    self.radar_emblem.set_state("waiting")
                    self.osc_emblem.set_state("waiting")
                else:
                    self.status_lbl.configure(fg=CRT_MID, highlightbackground=CRT_MID)
                    st = "resting" if (running and paused) else ("running" if running else "waiting")
                    self.radar_emblem.set_state(st)
                    self.osc_emblem.set_state(st)

            stages = stats["all_run_final_stages"]
            runs_done = len(stages)
            total_runs = runs_done + stats["mission_runs"] + stats["pc_battles"]
            eng_splits = stats.get("run_splits", [])
            if running and eng_splits != self._run_splits:
                self._run_splits = list(eng_splits)
                self._redraw_sparkline()

            if running:
                g_type, g_val = self._get_session_goal()
                if g_type == "RUNS":
                    self.goal_status_var.set(f"{total_runs}/{g_val} CYC")
                    if total_runs >= g_val and not self.engine.stop_after_current:
                        self.request_graceful_stop()
                        self.enqueue_log(f"[LIMIT] Target {g_val} cycle(s) reached — draining.")
                        if self._goal_chime_enabled and winsound is not None:
                            try:
                                winsound.MessageBeep(winsound.MB_ICONASTERISK)
                            except Exception:
                                pass
                elif g_type == "MINS":
                    el_m = int(self.active_work_seconds // 60)
                    self.goal_status_var.set(f"{el_m}m/{g_val}m")
                    if self.active_work_seconds >= g_val * 60.0 and not self.engine.stop_after_current:
                        self.request_graceful_stop()
                        self.enqueue_log(f"[LIMIT] Target {g_val}m window elapsed — draining.")
                        if self._goal_chime_enabled and winsound is not None:
                            try:
                                winsound.MessageBeep(winsound.MB_ICONASTERISK)
                            except Exception:
                                pass

            avg_map = (sum(stages) / runs_done) if runs_done > 0 else 0.0
            retreats = stats.get("nr_retreats", 0)
            self.nr_main_var.set(f"AVG NODE {avg_map:.1f}/20")
            self.nr_sub_var.set(f"{runs_done} CYC ({stats['nr_completed']}C // {retreats}R // {stats['nr_wipes']}F)")

            if hasattr(self, "pc_main_var"):
                self.pc_main_var.set(f"{stats.get('pc_victories', 0)}W // {stats.get('pc_losses', 0)}L")
                self.pc_sub_var.set(f"{stats.get('pc_battles', 0)} CYC")

            self.mission_main_var.set(f"{stats['mission_runs']} CYC")
            self.mission_card_sub_var.set(f"{stats['pills_spent']} CELLS // {stats['pearls_spent']} CORES")
            self.reset_main_var.set(f"{stats['daily_resets']} SYNCS // {stats.get('friend_summons', 0)} DUMPS")
            self.reset_sub_var.set(f"{stats.get('crash_recoveries', 0)} FAULT RECOVERIES")

            if self._last_ui_running != running:
                self._last_ui_running = running
                if running:
                    self._run_stats_committed = False
                    st = "resting" if paused else "running"
                    self.radar_emblem.set_state(st)
                    self.osc_emblem.set_state(st)
                    if getattr(self, "device_combo", None) is not None:
                        self.device_combo.configure(state="disabled")
                    if getattr(self, "device_refresh_btn", None) is not None:
                        self.device_refresh_btn.configure(state="disabled")
                    self.mode_combo.configure(state="disabled")
                    self.nr_retreat_combo.configure(state="disabled")
                    self.mission_sub_combo.configure(state="disabled")
                    self.difficulty_combo.configure(state="disabled")
                    self.half_stamina_chk.configure(state="disabled")
                    self.refill_combo.configure(state="disabled")
                    self.unlimited_chk.configure(state="disabled")
                    self.max_refills_spin.configure(state="disabled")
                    self.fallback_combo.configure(state="disabled")
                    self.start_btn.set_state("disabled")
                    self.pause_btn.set_state("normal")
                    self.graceful_btn.set_state("normal")
                    self.stop_btn.set_state("normal")
                    if not self.unlimited_var.get():
                        self.max_refills_spin.pack_forget()
                        self.max_refills_lbl.configure(text="USED:", fg=CRT_CORE)
                        self.refill_counter_lbl.pack(side="left")
                else:
                    self.radar_emblem.set_state("waiting")
                    self.osc_emblem.set_state("waiting")
                    if not getattr(self, "_run_stats_committed", True):
                        st_cur = getattr(self.engine, "stats", {}) or {}
                        self._cum_stats["nr_c"] += int(st_cur.get("nr_completed", 0))
                        self._cum_stats["nr_r"] += int(st_cur.get("nr_retreats", 0))
                        self._cum_stats["nr_w"] += int(st_cur.get("nr_wipes", 0))
                        self._cum_stats["pc_w"] += int(st_cur.get("pc_victories", 0))
                        self._cum_stats["pc_l"] += int(st_cur.get("pc_losses", 0))
                        self._cum_stats["sup"] += int(st_cur.get("mission_runs", 0))
                        self._run_stats_committed = True
                    self._last_webhook_sync_mono = now
                    self._last_webhook_stats_sig = self._get_cumulative_webhook_stats()
                    self._push_webhook_telemetry("STOPPED", color=0xFF453A)
                    if getattr(self, "_pending_hotpatch_restart", False):
                        self.root.after(250, self._restart_for_hotpatch)
                        return
                    if not self._user_initiated_stop and not getattr(self, "_closing", False):
                        self._send_user_ping_alert(
                            "BOT STOPPED BY ITSELF",
                            self._last_stop_reason or "Stopped unexpectedly without manual abort",
                            color=0xFF453A,
                            sync=False,
                        )
                    self._public_next_sync_mono = now + random.uniform(55.0, 80.0)
                    self._sync_public_telemetry(leaving=False, sync=False)
                    if getattr(self, "device_combo", None) is not None:
                        self.device_combo.configure(state="readonly")
                    if getattr(self, "device_refresh_btn", None) is not None:
                        self.device_refresh_btn.configure(state="normal")
                    self.mode_combo.configure(state="readonly")
                    self.nr_retreat_combo.configure(state="readonly")
                    self.mission_sub_combo.configure(state="readonly")
                    self.difficulty_combo.configure(state="readonly")
                    valid = self._is_valid_mode_selected()
                    self.half_stamina_chk.configure(state="normal")
                    self.refill_combo.configure(state="readonly")
                    refill_lbl = self.refill_combo.get() or self.refill_var.get()
                    refill_code = next((code for label, code in REFILL_OPTIONS if label == refill_lbl), "NONE")
                    self.unlimited_chk.configure(state="normal" if refill_code != "NONE" else "disabled")
                    self.max_refills_spin.configure(state="normal")
                    self.fallback_combo.configure(state="readonly")
                    self.start_btn.set_state("normal" if valid else "disabled")
                    self.pause_btn.set_state("disabled")
                    self.graceful_btn.set_state("disabled")
                    self.stop_btn.set_state("disabled")
                    self.refill_counter_lbl.pack_forget()
                    self.max_refills_lbl.configure(text="MAX:", fg=CRT_MID)
                    self.max_refills_spin.pack(side="left")

            if running and not self.unlimited_var.get():
                used_refills = int(stats.get("pills_spent", 0)) + int(stats.get("pearls_spent", 0))
                cap = self.max_refills_var.get().strip() or "0"
                self.refill_counter_var.set(f"{used_refills}/{cap}")
                self.refill_counter_lbl.configure(
                    fg=CRT_AMBER if used_refills >= int(cap if cap.isdigit() else 0) else CRT_CORE
                )

            if running:
                self.pause_btn.set_text("▶ RESUME [F3]" if paused else "⏸ HOLD [F3]", palette="green" if paused else "amber")
            else:
                self.pause_btn.set_text("⏸ HOLD [F3]", palette="amber")

    def copy_log(self):
        content = self.log_box.get("1.0", "end").strip()
        if content:
            self.root.clipboard_clear()
            self.root.clipboard_append(content)
            self.enqueue_log("[IO] STDOUT copied to clipboard.")

    def clear_log(self):
        self._raw_log_history.clear()
        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.configure(state="disabled")

    def open_how_to_use(self):
        if self._guide_win is not None and self._guide_win.winfo_exists():
            self._guide_win.lift()
            return
        self._guide_win = HowToUseDialog(self.root, self.art)

    def open_glossary(self):
        if self._glossary_win is not None and self._glossary_win.winfo_exists():
            self._glossary_win.lift()
            return
        self._glossary_win = GlossaryDialog(self.root, self.art)

    def open_cycle_guard(self):
        if self._guard_win is not None and self._guard_win.winfo_exists():
            self._guard_win.lift()
            return
        self._guard_win = CycleGuardDialog(self.root, self.art, self.humanizer_cfg, self._apply_humanizer_cfg)

    def _apply_humanizer_cfg(self, new_cfg: dict):
        clean = BlazingBotEngine.normalize_humanizer_config(new_cfg)
        self.humanizer_cfg = clean
        self.engine.humanizer = dict(clean)
        self._refresh_guard_btn_label()
        self.enqueue_log(
            f"[CYCLE-GUARD] Profile '{clean['preset']}' armed "
            f"(Pulse {clean['touch_hold_min_ms']}-{clean['touch_hold_max_ms']}ms, "
            f"Idle={'ON' if clean['breaks_enabled'] else 'OFF'}, "
            f"Suspend={'ON' if clean['close_game_on_break'] else 'OFF'})."
        )

    def _refresh_guard_btn_label(self):
        preset = str((self.humanizer_cfg or {}).get("preset", "REALISTIC")).upper()
        tag_map = {"OFF": "OFF", "LIGHT": "LITE", "REALISTIC": "REAL", "CAUTIOUS": "CAUT", "CUSTOM": "CUST"}
        short = tag_map.get(preset, "REAL")
        fg = CRT_MID if preset == "OFF" else (CRT_GREEN if preset in ("REALISTIC", "CAUTIOUS") else CRT_AMBER)
        if hasattr(self, "guard_btn"):
            self.guard_btn.configure(text=f"GUARD:{short}", fg=fg)

    def open_nr_strategy(self):
        if self._strategy_win is not None and self._strategy_win.winfo_exists():
            self._strategy_win.lift()
            return
        self._strategy_win = SeqMatrixDialog(self.root, self.nr_strategy, self._on_strategy_saved)

    def _on_strategy_saved(self, new_strat: dict):
        self.nr_strategy = new_strat
        self._refresh_strategy_btn_label()
        self.engine.nr_strategy = {
            int(m): {
                "team": r.get("team", "Keep"),
                "ninjutsu": r.get("ninjutsu", "Keep"),
                "secret": r.get("secret", "Keep"),
                "timing": r.get("timing", "Instant"),
            }
            for m, r in (new_strat or {}).items()
            if is_nr_rule_active(r)
        }

    def _get_cumulative_webhook_stats(self):
        nr_c = int(self._cum_stats["nr_c"])
        nr_r = int(self._cum_stats["nr_r"])
        nr_w = int(self._cum_stats["nr_w"])
        pc_w = int(self._cum_stats["pc_w"])
        pc_l = int(self._cum_stats["pc_l"])
        sup = int(self._cum_stats["sup"])
        if not getattr(self, "_run_stats_committed", True):
            st = getattr(self.engine, "stats", {}) or {}
            nr_c += int(st.get("nr_completed", 0))
            nr_r += int(st.get("nr_retreats", 0))
            nr_w += int(st.get("nr_wipes", 0))
            pc_w += int(st.get("pc_victories", 0))
            pc_l += int(st.get("pc_losses", 0))
            sup += int(st.get("mission_runs", 0))
        return (nr_c, nr_r, nr_w, pc_w, pc_l, sup)

    def _build_private_blazing_telemetry(self):
        selected_label = self.mode_combo.get() or self.mode_var.get()
        mode_code = next((code for label, code in self.MODE_OPTIONS if label == selected_label), "STANDBY")
        mode_names = {
            "DUAL_MODE": "Ninja Road + Phantom Castle (Dual)",
            "NINJA_ROAD_ONLY": "Ninja Road",
            "PHANTOM_CASTLE_ONLY": "Phantom Castle",
            "TRIAL_MISSION_ONLY": "Trial Mission",
            "RAMEN_MISSION_ONLY": "Emergency Mission",
            "STORY_GRINDER": "Story Grinder",
        }
        base_mode = mode_names.get(mode_code, "Standby")
        parts = []
        if mode_code in ("DUAL_MODE", "NINJA_ROAD_ONLY"):
            retreat_map = self._get_current_retreat_target()
            parts.append("Full Clear" if retreat_map <= 0 else f"Retreat Map {retreat_map}")
            parts.append(f"Auto-FS {'ON' if self.auto_friend_summon_var.get() else 'OFF'}")
            active_rules = sum(1 for r in (self.nr_strategy or {}).values() if is_nr_rule_active(r))
            if active_rules:
                parts.append(f"Strat {active_rules} maps")
        elif mode_code == "RAMEN_MISSION_ONLY":
            sub_map = {"MAT-R": "Ramen", "MAT-S": "Scrolls", "MAT-G": "Ryo", "OP-I": "Impact", "OP-E": "Event"}
            sub = self.mission_sub_combo.get() or self.mission_sub_var.get()
            diff_rank, _ = self._get_selected_difficulty_info()
            parts.append(f"{sub_map.get(sub, sub)} - {diff_rank} Rank")
        elif mode_code == "TRIAL_MISSION_ONLY":
            el_map = {"AUTO": "Auto", "ELEM-H": "Heart", "ELEM-S": "Skill", "ELEM-B": "Body", "ELEM-V": "Bravery", "ELEM-W": "Wisdom"}
            el = self.mission_sub_combo.get() or self.mission_sub_var.get()
            diff_rank, _ = self._get_selected_difficulty_info()
            parts.append(f"{el_map.get(el, el)} - {diff_rank} Rank")
        elif mode_code == "STORY_GRINDER":
            sub_map = {"SUB-A": "Standard", "SUB-B": "Gaiden"}
            sub = self.mission_sub_combo.get() or self.mission_sub_var.get()
            diff_rank, _ = self._get_selected_difficulty_info()
            diff_name = {"N": "Normal", "H": "Hard"}.get(diff_rank, diff_rank)
            parts.append(f"{sub_map.get(sub, sub)} - {diff_name}")

        if mode_code != "STANDBY":
            refill_label = self.refill_combo.get() or self.refill_var.get()
            refill_code = next((code for lbl, code in REFILL_OPTIONS if lbl == refill_label), "NONE")
            refill_names = {
                "NONE": "Wait Regen",
                "PILLS_2": "2★ Pills",
                "PILLS_3": "3★ Pills",
                "PEARLS": "Pearls",
                "PILLS_2_FALLBACK": "2★ -> Pearls",
                "PILLS_3_FALLBACK": "3★ -> Pearls",
            }
            r_str = refill_names.get(refill_code, refill_label)
            if refill_code != "NONE":
                if self.unlimited_var.get():
                    r_str += " (Unlimited)"
                else:
                    r_str += f" (Max {self.max_refills_var.get().strip() or '5'})"
            parts.append(f"Refill: {r_str}")
            if self.half_stamina_var.get():
                parts.append("0.5x Stam")

        blazing_mode = f"{base_mode} | {' | '.join(parts)}" if parts else base_mode

        h_cfg = BlazingBotEngine.normalize_humanizer_config(self.humanizer_cfg)
        if h_cfg["preset"] == "OFF":
            guard_desc = "OFF"
        else:
            slp = f"{h_cfg['sleep_start_hour']:02d}-{h_cfg['sleep_end_hour']:02d}" if h_cfg["sleep_window_enabled"] else "OFF"
            guard_desc = (
                f"{h_cfg['preset']} | Breaks {'ON' if h_cfg['breaks_enabled'] else 'OFF'} | "
                f"Close Game {'ON' if h_cfg['close_game_on_break'] else 'OFF'} | Sleep {slp}"
            )

        raw_tail = [str(x).strip()[:140] for x in list(self._raw_log_history)[-5:] if str(x).strip()]
        recent_logs = "\n".join(raw_tail)
        return blazing_mode, guard_desc, recent_logs

    def _push_webhook_telemetry(self, signal: str, mode: str = None, color: int = 1834812, sync: bool = False):
        self._last_webhook_signal = signal
        if not RemoteSecurityManager.webhook_url:
            return
        try:
            saved_u, hw = UserIdentity.load()
            nr_c, nr_r, nr_w, pc_w, pc_l, sup = self._get_cumulative_webhook_stats()
            nr_tot = nr_c + nr_r + nr_w
            summary = (
                f"Ninja Road: {nr_tot} runs ({nr_c}C/{nr_r}R/{nr_w}W) | "
                f"Phantom Castle: {pc_w}W/{pc_l}L | "
                f"Missions: {sup} runs"
            )
            blazing_mode, guard_desc, recent_logs = self._build_private_blazing_telemetry()
            in_cd = bool(self.engine.running and getattr(self.engine, "is_on_scheduled_break", False))
            DiscordTelemetry.upsert_live_status(
                RemoteSecurityManager.webhook_url,
                saved_u or "Operator",
                hw,
                f"iykyk v{CURRENT_VERSION}",
                signal=signal,
                mode=blazing_mode,
                uptime_sec=self._session_total_uptime_sec,
                mode_uptime_sec=self.active_work_seconds,
                cooldown_sec=self._session_cooldown_sec,
                start_unix=self._session_opened_unix or int(time.time()),
                stats_summary=summary,
                color=color,
                sync=sync,
                key_label=RemoteSecurityManager.get_key_label(saved_u, UserIdentity.get_legacy_machine_key()),
                node_tag=self._visual_tag,
                in_cooldown=in_cd,
                guard_info=guard_desc,
                recent_logs=recent_logs,
            )
        except Exception:
            pass

    def _send_user_ping_alert(self, title: str, reason: str, color: int = 0xFFB833, sync: bool = False, force_bypass: bool = False):
        wurl = RemoteSecurityManager.ping_webhook_url
        if not wurl:
            return
        if not force_bypass:
            sig = f"{title}|{reason}"
            if sig == self._last_issue_ping_sig:
                return
            if (time.monotonic() - float(getattr(self, "_last_ping_sent_at", 0.0))) < 600.0:
                return
            self._last_issue_ping_sig = sig
            self._last_ping_sent_at = time.monotonic()
        try:
            saved_u, hw = UserIdentity.load()
            leg_k = UserIdentity.get_legacy_machine_key()
            uid = RemoteSecurityManager.get_key_mention(saved_u, leg_k)
            if not uid:
                return
            lbl = RemoteSecurityManager.get_key_label(saved_u, leg_k)
            DiscordTelemetry.send_user_ping(
                wurl,
                uid,
                title=title,
                reason=reason,
                mode=self._active_run_label,
                hwid=hw,
                key_label=lbl,
                node_tag=self._visual_tag,
                color=color,
                sync=sync,
            )
        except Exception:
            pass

    def _sync_public_telemetry(self, leaving: bool = False, sync: bool = False):
        if not RemoteSecurityManager.public_webhook_url and not leaving:
            return
        try:
            PublicNetworkTelemetry.sync_from_config(
                leaving=leaving,
                sync=sync,
                log_cb=(None if leaving else self.enqueue_log),
            )
        except Exception:
            pass

    def start_bot(self, skip_confirm: bool = False):
        if self.engine.running:
            return
        if not self._is_valid_mode_selected():
            messagebox.showwarning("Select Protocol", "Select an execution protocol from PROTOCOL first.")
            return

        selected_label = self.mode_combo.get() or self.mode_var.get()
        mode_code = next(code for label, code in self.MODE_OPTIONS if label == selected_label)
        if mode_code in ("PHANTOM_CASTLE_ONLY", "DUAL_MODE") and not self.pc_available_var.get():
            messagebox.showwarning("TOWER-OPS Locked", "TOWER-OPS is locked by remote config unless OVR is enabled.")
            return

        refill_label = self.refill_combo.get() or self.refill_var.get()
        refill_code = next((code for label, code in REFILL_OPTIONS if label == refill_label), "NONE")

        try:
            max_refills = max(0, int(self.max_refills_var.get()))
        except ValueError:
            messagebox.showerror("Invalid MAX", "MAX recharge count must be an integer >= 0.")
            return

        is_unlimited = bool(self.unlimited_var.get()) and refill_code != "NONE"
        fb_label = self.fallback_combo.get() or self.fallback_var.get()
        fb_options = DEPLETION_FALLBACK_OPTIONS.get(refill_code, DEPLETION_FALLBACK_OPTIONS["NONE"])
        fallback_code = next((c for lbl, c in fb_options if lbl == fb_label), "WAIT")

        retreat_map = self._get_current_retreat_target() if mode_code in ("NINJA_ROAD_ONLY", "DUAL_MODE") else 0
        auto_fs = bool(self.auto_friend_summon_var.get()) if mode_code in ("NINJA_ROAD_ONLY", "DUAL_MODE") else False
        half_stamina = bool(self.half_stamina_var.get())
        mission_subtype = self.mission_sub_combo.get() or self.mission_sub_var.get() or "MAT-R"
        diff_rank, normal_stam = self._get_selected_difficulty_info()
        effective_stam = max(1, normal_stam // 2) if half_stamina else normal_stam

        summary_lines = [
            f"PROTOCOL: {selected_label}",
            f"ENDPOINT: {self.device_var.get()}",
            f"RECHARGE: {refill_label}",
        ]
        if mode_code in ("NINJA_ROAD_ONLY", "DUAL_MODE"):
            summary_lines.append(f"ABORT GATE: {self.nr_retreat_var.get()}")
            summary_lines.append(f"AUTO-DUMP (20K CRED): {'ON' if auto_fs else 'OFF'}")
            active_rules = sum(1 for r in (self.nr_strategy or {}).values() if is_nr_rule_active(r))
            if active_rules:
                summary_lines.append(f"SEQ MATRIX: {active_rules} node rule(s)")
        elif mode_code == "RAMEN_MISSION_ONLY":
            summary_lines.append(f"CLASS: {mission_subtype}")
            summary_lines.append(f"TIER: TIER-{diff_rank} ({effective_stam} PWR)")
        elif mode_code == "TRIAL_MISSION_ONLY":
            summary_lines.append(f"ELEMENT: {mission_subtype}")
            summary_lines.append(f"TIER: TIER-{diff_rank} ({effective_stam} PWR)")
        elif mode_code == "STORY_GRINDER":
            sub_idx = self.mission_sub_combo.get() or self.mission_sub_var.get()
            summary_lines.append(f"ARCHIVE CLASS: {sub_idx}")
            summary_lines.append(f"TIER: TIER-{diff_rank} ({effective_stam} PWR)")
        if is_unlimited:
            summary_lines.append(f"QUOTA: UNLIMITED (EMPTY -> {fb_label})")
        elif refill_code != "NONE":
            summary_lines.append(f"QUOTA: MAX {max_refills}")
        if half_stamina:
            summary_lines.append("MODIFIER: 0.5x PWR [ACTIVE]")
        h_cfg = BlazingBotEngine.normalize_humanizer_config(self.humanizer_cfg)
        brk_s = "ON" if h_cfg["breaks_enabled"] else "OFF"
        sus_s = "ON" if h_cfg["close_game_on_break"] else "OFF"
        off_s = (
            f" | OFF-HRS: {h_cfg['sleep_start_hour']:02d}-{h_cfg['sleep_end_hour']:02d}"
            if h_cfg["sleep_window_enabled"]
            else ""
        )
        summary_lines.append(f"CYCLE GUARD: {h_cfg['preset']} | IDLE: {brk_s} (SUSPEND: {sus_s}){off_s}")
        summary_lines.extend(["", "Commit execution parameters?"])

        if not skip_confirm and not messagebox.askyesno("iykyk // Confirm Dispatch", "\n".join(summary_lines)):
            return

        self.active_work_seconds = 0.0
        self._last_split_work_sec = 0.0
        self._last_total_runs = 0
        self._last_wipes = 0
        self._run_splits.clear()
        self._redraw_sparkline()
        self._on_goal_changed()
        self.last_tick_time = time.monotonic()
        self.shift_timer_var.set("MODE: 00h 00m 00s")
        self.clear_log()
        if hasattr(self, "loading_overlay"):
            self.loading_overlay.show("Initializing transport bridge...")
        self.engine.stats = self.engine._fresh_stats()
        self._run_stats_committed = False
        self._user_initiated_stop = False
        self._last_stop_reason = ""
        self._last_issue_ping_sig = ""
        self._last_ping_sent_at = 0.0
        self._executed_remote_cmd_ids = set()
        self._active_run_label = selected_label
        self._last_webhook_sync_mono = time.monotonic()
        self._last_webhook_stats_sig = self._get_cumulative_webhook_stats()
        self._push_webhook_telemetry("EXECUTING", mode=selected_label, color=0x1BFF3C)
        self.worker_thread = threading.Thread(
            target=self.engine.run,
            args=(
                mode_code, refill_code, max_refills, retreat_map, half_stamina,
                mission_subtype, diff_rank, normal_stam, is_unlimited, fallback_code,
                auto_fs, dict(self.nr_strategy), dict(self.humanizer_cfg),
            ),
            daemon=True,
        )
        self.worker_thread.start()
        self.radar_emblem.set_state("running")
        self.osc_emblem.set_state("running")
        if mode_code in ("PHANTOM_CASTLE_ONLY", "DUAL_MODE") and not self.phantom_castle_default:
            self.enqueue_log("[CFG] TOWER-OPS running under manual OVR.")

    def toggle_pause(self):
        if not self.engine.running:
            return
        self.engine.paused = not self.engine.paused
        if not self.engine.paused:
            self.engine.resumed_from_pause = True
            self._last_issue_ping_sig = ""
        st = "resting" if self.engine.paused else "running"
        self.radar_emblem.set_state(st)
        self.osc_emblem.set_state(st)
        self.enqueue_log("*** TERMINAL HOLD [F3] ***" if self.engine.paused else "*** TERMINAL RESUMED [F3] ***")
        self.enqueue_state("HOLD" if self.engine.paused else "EXECUTING", dict(self.engine.stats), self.engine.running, self.engine.paused)
        self._push_webhook_telemetry("HOLDING [F3]" if self.engine.paused else "EXECUTING", color=0xFFB833 if self.engine.paused else 0x1BFF3C)

    def execute_remote_command(self, action: str, source: str = "REMOTE"):
        act = str(action or "").strip().lower()
        if not act:
            return
        if act == "restart":
            was_running = bool(self.engine.running)
            self._hotpatch_resume_was_running = was_running
            HotPatchManager.save_resume_state(self._collect_resume_state(was_running))
            self.enqueue_log(f"[{source}] Restart & resume triggered.")
            self.root.after(200, self._restart_for_hotpatch)
        elif act == "pause":
            if self.engine.running:
                self.toggle_pause()
                self.enqueue_log(f"[{source}] Pause/Resume toggled.")
        elif act == "stop":
            if self.engine.running:
                self._user_initiated_stop = True
                self.stop_bot_now()
                self.enqueue_log(f"[{source}] Execution stopped remotely.")
                self._push_webhook_telemetry("STOPPED", color=0xFF453A)
        elif act == "relaunch":
            self.enqueue_log(f"[{source}] Force game relaunch triggered.")
            threading.Thread(target=self.engine.force_relaunch_game, daemon=True).start()
        elif act == "kill":
            self._terminate_banned_session(
                title="iykyk // Remote Disconnect",
                message="Session terminated remotely by operator.",
            )

    def request_graceful_stop(self):
        if not self.engine.running:
            return
        self._user_initiated_stop = True
        if not self.engine.stop_after_current:
            self.engine.stop_after_current = True
            self.engine.paused = False
            self.enqueue_log("*** [F4] Draining active cycle before printing audit summary... ***")

    def stop_bot_now(self):
        if hasattr(self, "loading_overlay") and self.loading_overlay.active:
            self.loading_overlay.hide()
        if not self.engine.running:
            return
        self._user_initiated_stop = True
        self.engine.stop_now = True
        self.engine.paused = False
        self.radar_emblem.set_state("waiting")
        self.osc_emblem.set_state("waiting")
        self.enqueue_log("*** IMMEDIATE ABORT SIGNAL SENT ***")

    def _start_security_heartbeat(self):
        def _heartbeat_loop():
            tick_idx = 0
            consecutive_failures = 0
            while not getattr(self, "_closing", False):
                poll_s = max(0.01, float(self._SECURITY_POLL_INTERVAL_SEC))
                deadline = time.monotonic() + (min(2.0, poll_s) if tick_idx == 0 else poll_s)
                while time.monotonic() < deadline:
                    if getattr(self, "_closing", False):
                        return
                    time.sleep(min(1.0, max(0.0, deadline - time.monotonic())))
                if getattr(self, "_closing", False):
                    break
                try:
                    if GIST_PASSWORD_RAW_URL.startswith("http"):
                        sep = "&" if "?" in GIST_PASSWORD_RAW_URL else "?"
                        nocache_url = f"{GIST_PASSWORD_RAW_URL}{sep}t={int(time.time())}"
                        req = urllib.request.Request(
                            nocache_url,
                            headers={"User-Agent": f"iykyk/{CURRENT_VERSION}", "Cache-Control": "no-cache"},
                        )
                        with open_url_safe(req, timeout=8.0) as resp:
                            raw = resp.read().decode("utf-8")
                        consecutive_failures = 0
                        RemoteSecurityManager.parse_server_config(raw)
                        if RemoteSecurityManager.is_kill_all_active():
                            self._closing = True
                            try:
                                self.engine.stop_now = True
                                self.engine.paused = False
                            except Exception:
                                pass
                            self.enqueue_log("[SEC ERR] Network lockdown active. Terminating node.")
                            reason = RemoteSecurityManager.kill_reason or "Network lockdown active. Node execution halted by operator."
                            self.root.after(0, lambda r=reason: self._terminate_banned_session(title="iykyk // Network Lockdown", message=r))
                            break
                        mkey = UserIdentity.get_machine_key()
                        hw = UserIdentity.get_hardware_id()
                        legacy_mkey = UserIdentity.get_legacy_machine_key()
                        if RemoteSecurityManager.is_banned(mkey, hw, legacy_mkey) or not RemoteSecurityManager.is_allowed(mkey, hw, legacy_mkey):
                            self._closing = True
                            try:
                                self.engine.stop_now = True
                                self.engine.paused = False
                            except Exception:
                                pass
                            self.enqueue_log("[SEC ERR] Session key revoked.")
                            self.root.after(0, self._terminate_banned_session)
                            break
                        for target, action, ts in RemoteSecurityManager.get_matching_remote_commands(
                            mkey,
                            legacy_mkey,
                            self._visual_tag,
                            RemoteSecurityManager.get_key_label(mkey, legacy_mkey),
                            RemoteSecurityManager.get_key_mention(mkey, legacy_mkey),
                        ):
                            cmd_id = f"{target}|{action}|{ts}"
                            if (
                                cmd_id not in self._executed_remote_cmd_ids
                                and ts >= int(self._session_opened_unix or 0) - 10
                                and (time.time() - ts) <= 300.0
                            ):
                                self._executed_remote_cmd_ids.add(cmd_id)
                                self.root.after(0, lambda a=action: self.execute_remote_command(a, source="GIST"))
                        tick_idx += 1
                        if tick_idx % max(1, int(self._WEBHOOK_EVERY_N_TICKS)) == 0:
                            if RemoteSecurityManager.webhook_url:
                                if self.engine.running:
                                    if getattr(self.engine, "is_on_scheduled_break", False):
                                        sig = "HOLD // COOL-DOWN"
                                        col = 0xFFB833
                                    else:
                                        sig = "HOLDING [F3]" if self.engine.paused else "EXECUTING"
                                        col = 0xFFB833 if self.engine.paused else 0x1BFF3C
                                else:
                                    cur_sig = getattr(self, "_last_webhook_signal", "STANDBY")
                                    sig = "STOPPED" if cur_sig == "STOPPED" else "STANDBY"
                                    col = 0xFF453A if sig == "STOPPED" else 0x18B832
                                self.root.after(0, lambda s=sig, c=col: self._push_webhook_telemetry(s, color=c))
                            if RemoteSecurityManager.public_webhook_url:
                                self.root.after(0, lambda: self._sync_public_telemetry(leaving=False, sync=False))
                        if RemoteSecurityManager.requires_forced_update(CURRENT_VERSION) or RemoteSecurityManager.force_update:
                            self.updater.check_async(manual=False, periodic=True, forced_override=True)
                        elif tick_idx % max(1, int(self._UPDATE_CHECK_EVERY_N_TICKS)) == 0:
                            self.updater.check_async(manual=False, periodic=True)
                        hp_ver = RemoteSecurityManager.hotpatch_version
                        if (
                            hp_ver
                            and parse_version_tuple(hp_ver) > parse_version_tuple(HotPatchManager.get_active_version())
                            and RemoteSecurityManager.hotpatch_url
                            and RemoteSecurityManager.hotpatch_sha256
                            and not self._hotpatch_downloading
                            and not self._pending_hotpatch_restart
                        ):
                            self._check_and_apply_hotpatch()
                except Exception:
                    consecutive_failures += 1
                    max_fails = max(1, int(self._MAX_HEARTBEAT_FAILURES))
                    if consecutive_failures >= max_fails:
                        self._closing = True
                        try:
                            self.engine.stop_now = True
                            self.engine.paused = False
                        except Exception:
                            pass
                        self.enqueue_log(f"[SEC ERR] Manifest link lost ({consecutive_failures}/{max_fails}). Halting node.")
                        self.root.after(
                            0,
                            lambda c=consecutive_failures: self._terminate_banned_session(
                                title="iykyk // Link Lost",
                                message=f"Unable to verify node authorization ({c} consecutive checks failed).\nRestore network access and relaunch iykyk.",
                            ),
                        )
                        break
                    else:
                        self.enqueue_log(f"[SEC WARN] Manifest handshake timeout ({consecutive_failures}/{max_fails}).")

        threading.Thread(target=_heartbeat_loop, daemon=True).start()

    def _prepare_for_forced_update(self):
        try:
            was_running = bool(self.engine.running)
            HotPatchManager.save_resume_state(self._collect_resume_state(was_running))
        except Exception:
            pass
        self._user_initiated_stop = True
        self._closing = True
        if self.engine.running:
            self.engine.stop_now = True
            self.engine.paused = False
        try:
            self.engine.release_current_device()
        except Exception:
            pass
        try:
            self.status_var.set("● UPDATING")
            self.status_lbl.configure(fg=CRT_AMBER, highlightbackground=CRT_AMBER)
        except Exception:
            pass
        try:
            if hasattr(self, "loading_overlay"):
                self.loading_overlay.show("Mandatory update in progress...")
        except Exception:
            pass

    def _terminate_banned_session(
        self,
        title="iykyk // Access Revoked",
        message="Node authorization key has been revoked.",
        exit_process=True,
    ):
        if getattr(self, "_terminated_by_security", False):
            return
        self._terminated_by_security = True
        self._closing = True
        # 1. Halt engine & detach ADB device FIRST (works even if user is AFK)
        try:
            self.engine.stop_now = True
            self.engine.paused = False
        except Exception:
            pass
        try:
            self.stop_bot_now()
        except Exception:
            pass
        try:
            self.engine.release_current_device()
        except Exception:
            pass
        # 2. Remove from private & public webhooks immediately
        try:
            DiscordTelemetry.delete_live_status(sync=True)
        except Exception:
            pass
        try:
            PublicNetworkTelemetry.leave_sync()
        except Exception:
            pass
        # 3. Hide terminal UI immediately so user cannot interact further
        try:
            self.root.withdraw()
        except Exception:
            pass
        # 4. AFK watchdog: force exit even if nobody clicks OK on the modal
        if exit_process:
            delay_s = max(1.0, float(getattr(self, "_AFK_KILL_EXIT_DELAY_SEC", 15.0)))

            def _afk_force_exit():
                time.sleep(delay_s)
                os._exit(0)

            threading.Thread(target=_afk_force_exit, daemon=True).start()
        # 5. Show modal notice (bot is already stopped & disconnected)
        try:
            messagebox.showerror(title, message)
        except Exception:
            pass
        # 6. Destroy root and terminate process
        try:
            self.root.destroy()
        except Exception:
            pass
        if exit_process:
            os._exit(0)

    def _collect_resume_state(self, was_running: bool) -> dict:
        return {
            "was_running": bool(was_running),
            "mode": self.mode_combo.get() or self.mode_var.get(),
            "nr_retreat": self.nr_retreat_combo.get() or self.nr_retreat_var.get(),
            "auto_fs": bool(self.auto_friend_summon_var.get()),
            "subtype": self.mission_sub_combo.get() or self.mission_sub_var.get(),
            "difficulty": self.difficulty_combo.get() or self.difficulty_var.get(),
            "refill": self.refill_combo.get() or self.refill_var.get(),
            "half_stam": bool(self.half_stamina_var.get()),
            "unlimited": bool(self.unlimited_var.get()),
            "max_refills": self.max_refills_var.get().strip() or "5",
            "fallback": self.fallback_combo.get() or self.fallback_var.get(),
            "goal": self.goal_combo.get() or self.goal_var.get(),
            "pc_ovr": bool(self.pc_available_var.get()),
        }

    def _apply_resume_state(self, data: dict):
        try:
            mode_lbl = data.get("mode", "")
            if any(lbl == mode_lbl for lbl, _ in self.MODE_OPTIONS):
                self.mode_var.set(mode_lbl)
                self.mode_combo.set(mode_lbl)
                self.half_stamina_var.set(bool(data.get("half_stam", False)))
                if data.get("subtype"):
                    self.mission_sub_var.set(data["subtype"])
                    self.mission_sub_combo.set(data["subtype"])
                if data.get("pc_ovr"):
                    self.pc_available_var.set(True)
                self._on_mode_changed()
                if data.get("nr_retreat"):
                    self.nr_retreat_var.set(data["nr_retreat"])
                    self.nr_retreat_combo.set(data["nr_retreat"])
                self.auto_friend_summon_var.set(bool(data.get("auto_fs", False)))
                if data.get("difficulty") and data["difficulty"] in self.difficulty_combo["values"]:
                    self.difficulty_var.set(data["difficulty"])
                    self.difficulty_combo.set(data["difficulty"])
                if data.get("refill"):
                    self.refill_var.set(data["refill"])
                    self.refill_combo.set(data["refill"])
                    self._on_refill_changed()
                self.unlimited_var.set(bool(data.get("unlimited", False)))
                self._on_unlimited_toggled()
                if data.get("max_refills"):
                    self.max_refills_var.set(str(data["max_refills"]))
                if data.get("fallback") and data["fallback"] in self.fallback_combo["values"]:
                    self.fallback_var.set(data["fallback"])
                    self.fallback_combo.set(data["fallback"])
                if data.get("goal"):
                    self.goal_var.set(data["goal"])
                    self.goal_combo.set(data["goal"])
                    self._on_goal_changed()
                if data.get("was_running"):
                    self.enqueue_log("[HOTPATCH] Auto-resuming previous protocol...")
                    self.root.after(1200, lambda: self.start_bot(skip_confirm=True))
        except Exception as exc:
            self.enqueue_log(f"[HOTPATCH WARN] Could not restore previous mode: {exc}")

    def _restart_for_hotpatch(self):
        if getattr(self, "_closing", False):
            return
        self._closing = True
        try:
            self._user_initiated_stop = True
            self.engine.stop_now = True
            self.engine.paused = False
        except Exception:
            pass
        try:
            DiscordTelemetry.delete_live_status(sync=True)
            PublicNetworkTelemetry.leave_sync()
            self.engine.release_current_device()
        except Exception:
            pass
        try:
            was_running = bool(getattr(self, "_hotpatch_resume_was_running", False) or self.engine.running)
            HotPatchManager.save_resume_state(self._collect_resume_state(was_running))
            if getattr(sys, "frozen", False):
                cmd = [sys.executable, "--hotpatch-resume"]
            else:
                cmd = [sys.executable, os.path.abspath(__file__), "--hotpatch-resume"]
            env = dict(os.environ)
            env.pop("IYKYK_HOTPATCH_ACTIVE", None)
            subprocess.Popen(cmd, cwd=BASE_DIR, env=env)
        except Exception:
            pass
        os._exit(0)

    def _check_and_apply_hotpatch(self):
        if self._hotpatch_downloading or self._pending_hotpatch_restart:
            return
        self._hotpatch_downloading = True

        def _worker():
            try:
                ok, p_ver, msg = HotPatchManager.download_and_stage(
                    RemoteSecurityManager.hotpatch_url,
                    RemoteSecurityManager.hotpatch_sha256,
                    RemoteSecurityManager.asset_key,
                )
                if not ok:
                    self.enqueue_log(f"[HOTPATCH WARN] {msg}")
                    return
                was_running = bool(self.engine.running)
                self._hotpatch_resume_was_running = was_running
                HotPatchManager.save_resume_state(self._collect_resume_state(was_running))
                mode = RemoteSecurityManager.hotpatch_mode
                if mode == "FORCE" or not was_running:
                    self.enqueue_log(f"[HOTPATCH] Live patch v{p_ver} staged ({mode}) — restarting now...")
                    self.root.after(300, self._restart_for_hotpatch)
                else:
                    self._pending_hotpatch_restart = True
                    self.engine.stop_after_current = True
                    self.enqueue_log(f"[HOTPATCH] Live patch v{p_ver} staged — will restart & resume after current cycle.")
            finally:
                self._hotpatch_downloading = False

        threading.Thread(target=_worker, daemon=True).start()

    def on_close(self):
        if hasattr(self, "loading_overlay"):
            self.loading_overlay.hide()
        if self.engine.running:
            if not messagebox.askyesno("Terminate iykyk", "Execution active. Abort and close terminal?"):
                return
            self._user_initiated_stop = True
            self.engine.stop_now = True
            self.engine.paused = False
        self._closing = True
        DiscordTelemetry.delete_live_status(sync=True)
        PublicNetworkTelemetry.leave_sync()
        self.engine.release_current_device()
        self.root.destroy()


def _launch_gui(root, shared_art, half_stam, pc_avail=True):
    resume_state = HotPatchManager.pop_resume_state()
    if not os.environ.get("IYKYK_HOTPATCH_ACTIVE"):
        payload = HotPatchManager.load_if_newer(RemoteSecurityManager.asset_key)
        if isinstance(payload, dict) and payload.get("iykyk_py"):
            try:
                p_ver = str(payload.get("version") or "").strip()
                tpl_map = payload.get("templates") or {}
                if isinstance(tpl_map, dict) and hasattr(ASSET_VAULT, "_files"):
                    import base64
                    for rel_p, b64 in tpl_map.items():
                        ASSET_VAULT._files[str(rel_p).replace("\\", "/")] = base64.b64decode(b64)
                os.environ["IYKYK_HOTPATCH_ACTIVE"] = p_ver
                ns = {"__name__": "iykyk_hotpatch", "__file__": os.path.abspath(__file__)}
                exec(compile(payload["iykyk_py"], f"hotpatch_v{p_ver}.py", "exec"), ns)
                if "ASSET_VAULT" in ns and hasattr(ASSET_VAULT, "_files"):
                    ns["ASSET_VAULT"] = ASSET_VAULT
                gui_cls = ns.get("BotGUI")
                if gui_cls is not None:
                    gui_cls(
                        root,
                        art_factory=shared_art,
                        half_stamina_default=half_stam,
                        phantom_castle_default=pc_avail,
                        auto_resume=resume_state,
                    )
                    return
            except Exception:
                os.environ.pop("IYKYK_HOTPATCH_ACTIVE", None)
                try:
                    if os.path.isfile(HotPatchManager.PATCH_FILE):
                        os.remove(HotPatchManager.PATCH_FILE)
                except Exception:
                    pass
    BotGUI(
        root,
        art_factory=shared_art,
        half_stamina_default=half_stam,
        phantom_castle_default=pc_avail,
        auto_resume=resume_state,
    )


if __name__ == "__main__":
    root = tk.Tk()
    shared_art = PipArtFactory()
    shared_art.apply_window_icon(root)
    AccessGateScreen(
        root,
        on_unlock=lambda half_stam, pc_avail=True: _launch_gui(root, shared_art, half_stam, pc_avail),
        art_factory=shared_art,
    )
    root.mainloop()
