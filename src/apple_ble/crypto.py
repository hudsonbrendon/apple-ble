"""AirPods proximity-pairing keys: RPA resolution (IRK) and payload decryption (EncKey).

Both keys are per-AirPods 16-byte values that Apple shares with every paired
host. On a Mac they live in the login keychain item ``MobileBluetooth`` /
``<AirPods classic address>`` (XML plist, ``MagicAccIRK`` / ``MagicAccEncKey``,
written as ``"FE-47-…"``). Use them exactly as stored there; the byte-order
quirks below are handled here.
"""

from __future__ import annotations

from dataclasses import dataclass

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

from .parser import ENCRYPTED_SLICE, parse_proximity_pairing


def parse_key(text: str) -> bytes:
    """Accept ``FE-47-…``, ``fe:47:…``, ``fe 47 …`` or plain hex; return 16 bytes."""
    raw = bytes.fromhex("".join(c for c in text if c not in "-: \t").removeprefix("0x"))
    if len(raw) != 16:
        raise ValueError("key must be 16 bytes")
    return raw


def _aes_ecb(key: bytes, block: bytes, *, decrypt: bool = False) -> bytes:
    cipher = Cipher(algorithms.AES(key), modes.ECB())  # noqa: S305 - Apple's format
    ctx = cipher.decryptor() if decrypt else cipher.encryptor()
    return ctx.update(block) + ctx.finalize()


def resolve_rpa(address: str, irk: bytes) -> bool:
    """True if the random BLE ``address`` (``AA:BB:…``) was generated from ``irk``.

    Bluetooth Core ah(): hash = AES(IRK, 0^13 || prand)[-3:]. The keychain
    stores the IRK little-endian, so it is reversed before use.
    """
    addr = bytes.fromhex(address.replace(":", ""))
    if len(addr) != 6 or addr[0] >> 6 != 0b01:  # resolvable private address only
        return False
    return _aes_ecb(irk[::-1], bytes(13) + addr[:3])[-3:] == addr[3:]


@dataclass(frozen=True, slots=True)
class DecryptedStatus:
    """Fields from the AES-encrypted half of a proximity-pairing advert.

    Battery values are exact percentages (0-100) or None (0xFF / not present).
    ``host_suffix`` is the last 3 bytes of the BT address of the host the
    AirPods are connected to (e.g. ``"BC:CF:27"``), or None when not connected.
    ``device_suffix`` is the last 3 bytes of the AirPods' own classic BT
    address (populated in-case on AirPods Pro 3), or None when absent/zero.
    """

    left_battery: int | None
    right_battery: int | None
    case_battery: int | None
    left_charging: bool
    right_charging: bool
    case_charging: bool
    host_suffix: str | None
    raw: bytes
    device_suffix: str | None = None


def _pct(b: int) -> tuple[int | None, bool]:
    # bit7 = charging, low 7 bits = percent; 0x7F/0xFF = absent (hardware-verified).
    value = b & 0x7F
    return (value if value <= 100 else None), bool(b & 0x80) and value <= 100


def _suffix(raw: bytes) -> str | None:
    return None if raw in (b"\x00\x00\x00", b"\xff\xff\xff") else raw.hex(":").upper()


def _matches_clear(
    data: bytes,
    *,
    flipped: bool,
    left: tuple[int | None, bool],
    right: tuple[int | None, bool],
    case: tuple[int | None, bool],
    dec_bytes: tuple[int, int, int],
) -> bool:
    """Verify decrypted battery/charging bytes agree with the clear advert header.

    On AirPods Pro 3 in-case adverts, ``dec[7:10]`` carries the AirPods' own BT
    address suffix instead of ``00:00:00``. Cross-checking against the clear
    deciles (floored 10% steps) and charging bits catches wrong-key noise.
    """
    clear = parse_proximity_pairing(data)
    if clear is None or clear.flipped != flipped:
        return False
    pairs = (
        (left, (clear.left_battery, clear.left_charging), dec_bytes[0]),
        (right, (clear.right_battery, clear.right_charging), dec_bytes[1]),
        (case, (clear.case_battery, clear.case_charging), dec_bytes[2]),
    )
    for (pct, chg), (clear_pct, clear_chg), raw_b in pairs:
        if clear_pct is None:
            if raw_b not in (0x7F, 0xFF):
                return False
        else:
            if pct is None or (pct // 10) * 10 != clear_pct or chg != clear_chg:
                return False
    return True


def decrypt_status(data: bytes, enc_key: bytes, *, flipped: bool) -> DecryptedStatus | None:
    """Decrypt bytes 11..26 of ``manufacturer_data[76]`` with the AirPods EncKey.

    ``flipped`` must come from the clear part (``AirPodsData.flipped``): it
    swaps which byte is the left pod, exactly like the battery nibbles.
    Returns None when the payload is too short or the key is wrong.
    """
    block = data[ENCRYPTED_SLICE]
    if len(block) != 16:
        return None
    dec = _aes_ecb(enc_key, block, decrypt=True)
    first, second = _pct(dec[1]), _pct(dec[2])
    (left, lc), (right, rc) = (second, first) if flipped else (first, second)
    case, cc = _pct(dec[3])
    left_b, right_b = (dec[2], dec[1]) if flipped else (dec[1], dec[2])
    # A wrong key yields noise; accept either the zero padding seen out-of-case
    # (and on older models) or a strict match against the clear header (needed
    # for AirPods Pro 3 in-case adverts where dec[7:10] is the device suffix).
    if dec[7:10] != b"\x00\x00\x00" and not _matches_clear(
        data,
        flipped=flipped,
        left=(left, lc),
        right=(right, rc),
        case=(case, cc),
        dec_bytes=(left_b, right_b, dec[3]),
    ):
        return None
    return DecryptedStatus(
        left_battery=left,
        right_battery=right,
        case_battery=case,
        left_charging=lc,
        right_charging=rc,
        case_charging=cc,
        host_suffix=_suffix(dec[4:7]),
        raw=dec,
        device_suffix=_suffix(dec[7:10]),
    )
