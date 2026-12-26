import hashlib
import hmac
import json
import os
import struct
import sys
import zlib

MAGIC = b"BBVAULT2"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")
KEY_CACHE_FILE = os.path.join(BASE_DIR, ".asset_key")

# Only pre-auth CRT app icon is readable before terminal authentication
PUBLIC_GATE_FILES = {
    "templates/ui_elements/app_icon.png",
}


def _derive_keys(key_str: str, salt: bytes):
    master = hashlib.pbkdf2_hmac("sha256", key_str.encode("utf-8"), salt, 120_000, dklen=64)
    return master[:32], master[32:]


def _xor_ctr_stream(data: bytes, enc_key: bytes, nonce: bytes) -> bytes:
    out = bytearray(len(data))
    block_idx = 0
    pos = 0
    total = len(data)
    while pos < total:
        keystream = hashlib.sha256(enc_key + nonce + struct.pack(">I", block_idx)).digest()
        chunk_len = min(32, total - pos)
        for i in range(chunk_len):
            out[pos + i] = data[pos + i] ^ keystream[i]
        pos += chunk_len
        block_idx += 1
    return bytes(out)


def _build_archive(entries: dict) -> bytes:
    index = {}
    blob_parts = []
    offset = 0
    for rel_path in sorted(entries.keys()):
        raw = entries[rel_path]
        index[rel_path] = [offset, len(raw)]
        blob_parts.append(raw)
        offset += len(raw)
    header_json = json.dumps(index, separators=(",", ":")).encode("utf-8")
    raw_archive = struct.pack(">I", len(header_json)) + header_json + b"".join(blob_parts)
    return zlib.compress(raw_archive, level=6)


def pack_assets(output_path: str, key_str: str):
    if not os.path.isdir(TEMPLATES_DIR):
        raise FileNotFoundError(f"Templates folder not found: {TEMPLATES_DIR}")

    public_entries = {}
    secret_entries = {}

    for root_dir, _dirs, files in os.walk(TEMPLATES_DIR):
        for fname in files:
            full_path = os.path.join(root_dir, fname)
            rel_path = os.path.relpath(full_path, BASE_DIR).replace("\\", "/")
            if rel_path.lower().endswith(".ttf"):
                continue
            with open(full_path, "rb") as f:
                data = f.read()
            if rel_path.lower() in PUBLIC_GATE_FILES:
                public_entries[rel_path] = data
            else:
                secret_entries[rel_path] = data

    if not secret_entries:
        raise RuntimeError("No template files found to pack.")

    pub_compressed = _build_archive(public_entries)
    sec_compressed = _build_archive(secret_entries)

    salt = os.urandom(16)
    nonce = os.urandom(16)
    enc_key, mac_key = _derive_keys(key_str, salt)
    ciphertext = _xor_ctr_stream(sec_compressed, enc_key, nonce)
    tag = hmac.new(mac_key, MAGIC + salt + nonce + ciphertext, hashlib.sha256).digest()

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, "wb") as out_f:
        out_f.write(MAGIC)
        out_f.write(struct.pack(">I", len(pub_compressed)))
        out_f.write(pub_compressed)
        out_f.write(salt + nonce + tag + ciphertext)

    print(
        f"[TERMLINK Vault] Packed {len(public_entries)} public icon + "
        f"{len(secret_entries)} encrypted payloads -> {output_path}"
    )


if __name__ == "__main__":
    out_file = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE_DIR, "dist", "iykyk", "assets.dat")
    key = os.environ.get("BLAZING_ASSET_KEY", "").strip()

    if not key and os.path.isfile(KEY_CACHE_FILE):
        with open(KEY_CACHE_FILE, "r", encoding="utf-8") as kf:
            key = kf.read().strip()

    if not key:
        key = input("Enter Gist ASSET_KEY: ").strip()
        if not key:
            print("[Error] ASSET_KEY cannot be empty.")
            sys.exit(1)
        with open(KEY_CACHE_FILE, "w", encoding="utf-8") as kf:
            kf.write(key)

    pack_assets(out_file, key)
