import base64
import binascii
import json
import random
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad

MODULUS = (
    "00e0b509f6259df8642dbc35662901477df22677ec152b5ff68ace615bb7b725"
    "152b3ab17a876aea8a5aa76d2e417629ec4ee341f56135fccf695280104e0312"
    "ecbda92557c93870114af6c9d05c4f7f0c3685b7a46bee255932575cce10b424"
    "d813cfe4875d3e82047b97ddef52741d546b8e289dc6935b3ece0462db0a22b8e7"
)
PUBKEY = "010001"
NONCE = "0CoJUm6Qyw8W8jud"
IV = "0102030405060708"
SECRET_CHARS = "fZj4S5P5K6wH8L9M7N3Q2R1T0Y6U8I9O0P1A2S3D4F5G6H7J8K9L0Z1X2C3V4B5N6M7"


def _aes_encrypt(text: str, key: str) -> str:
    cipher = AES.new(key.encode("utf-8"), AES.MODE_CBC, IV.encode("utf-8"))
    padded = pad(text.encode("utf-8"), AES.block_size)
    return base64.b64encode(cipher.encrypt(padded)).decode("utf-8")


def _rsa_encrypt(text: str, pubkey: str = PUBKEY, modulus: str = MODULUS) -> str:
    reversed_text = text[::-1]
    hex_text = binascii.b2a_hex(reversed_text.encode("utf-8")).decode("utf-8")
    text_int = int(hex_text, 16)
    key_int = int(pubkey, 16)
    modulus_int = int(modulus, 16)
    result = pow(text_int, key_int, modulus_int)
    return format(result, "x").zfill(256)


def encrypt(data: dict) -> dict[str, str]:
    text = json.dumps(data)
    secret_key = "".join(random.choice(SECRET_CHARS) for _ in range(16))
    params = _aes_encrypt(_aes_encrypt(text, NONCE), secret_key)
    enc_sec_key = _rsa_encrypt(secret_key)
    return {"params": params, "encSecKey": enc_sec_key}
