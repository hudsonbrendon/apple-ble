"""Constants for the Apple Continuity proximity-pairing protocol."""

# Apple's Bluetooth company identifier (0x004C).
APPLE_MANUFACTURER_ID: int = 76

# Continuity message type for AirPods battery/proximity pairing.
MSG_TYPE_PROXIMITY_PAIRING: int = 0x07

# A proximity-pairing payload (after the company id) is 27 bytes = 54 hex chars.
PROXIMITY_PAIRING_HEX_LEN: int = 54

# Nibble indices into the 54-char hex string of manufacturer_data[76].
# These mirror the well-tested AirStatus layout.
IDX_MODEL: int = 7
IDX_FLIP: int = 10
IDX_LEFT_NOFLIP: int = 13
IDX_RIGHT_NOFLIP: int = 12
IDX_CHARGE: int = 14
IDX_CASE: int = 15

# Battery nibble value 0x0F means "not present / unknown".
NIBBLE_UNKNOWN: int = 0x0F

# Full 16-bit Apple Bluetooth product IDs (little-endian bytes 3..4 of the
# proximity-pairing payload, e.g. 0x27 0x20 -> 0x2027 = AirPods Pro 3).
# Sources: AppleDB (Device1,<decimal PID>, e.g. Device1,8217 = 0x2019,
# Device1,8219 = 0x201B, Device1,8223 = 0x201F, Device1,8228 = 0x2024,
# Device1,8231 = 0x2027, Device1,8237 = 0x202D, Device1,8240 = 0x2030,
# Device1,8246 = 0x2036) and t4t5/podpower (BLE model byte table).
MODEL_BY_ID: dict[int, str] = {
    0x2002: "AirPods (1st gen)",
    0x200F: "AirPods (2nd gen)",
    0x2013: "AirPods (3rd gen)",
    0x2019: "AirPods 4",
    0x201B: "AirPods 4 (ANC)",
    0x2036: "AirPods 5",
    0x2030: "AirPods 5",          # Wireless Charging Case
    0x200E: "AirPods Pro",
    0x2014: "AirPods Pro 2",      # Lightning
    0x2024: "AirPods Pro 2",      # USB-C
    0x2027: "AirPods Pro 3",
    0x200A: "AirPods Max",        # Lightning
    0x201F: "AirPods Max",        # USB-C
    0x202D: "AirPods Max 2",
}

# Legacy single-nibble lookup at IDX_MODEL — the low nibble of the device-model
# byte (e.g. 0x0E -> "e" = AirPods Pro, 0x14 -> "4" = Pro 2, 0x27 -> "7" = Pro 3).
# Prefer MODEL_BY_ID to avoid low-nibble collisions across models.
MODEL_BY_CHAR: dict[str, str] = {
    "2": "AirPods (1st gen)",
    "f": "AirPods (2nd gen)",
    "3": "AirPods (3rd gen)",
    "e": "AirPods Pro",
    "4": "AirPods Pro 2",
    "7": "AirPods Pro 3",
    "a": "AirPods Max",
}
