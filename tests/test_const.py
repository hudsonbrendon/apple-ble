from apple_ble import const


def test_apple_manufacturer_id_is_76():
    assert const.APPLE_MANUFACTURER_ID == 76


def test_proximity_pairing_type_is_0x07():
    assert const.MSG_TYPE_PROXIMITY_PAIRING == 0x07


def test_model_map_covers_known_airpods():
    assert const.MODEL_BY_CHAR["e"] == "AirPods Pro"
    assert const.MODEL_BY_CHAR["4"] == "AirPods Pro 2"
    assert const.MODEL_BY_CHAR["7"] == "AirPods Pro 3"
    assert const.MODEL_BY_CHAR["a"] == "AirPods Max"
    assert const.MODEL_BY_CHAR["2"] == "AirPods (1st gen)"


def test_model_by_id_covers_known_airpods():
    assert const.MODEL_BY_ID[0x2002] == "AirPods (1st gen)"
    assert const.MODEL_BY_ID[0x200F] == "AirPods (2nd gen)"
    assert const.MODEL_BY_ID[0x2013] == "AirPods (3rd gen)"
    assert const.MODEL_BY_ID[0x2019] == "AirPods 4"
    assert const.MODEL_BY_ID[0x201B] == "AirPods 4 (ANC)"
    assert const.MODEL_BY_ID[0x2036] == "AirPods 5"
    assert const.MODEL_BY_ID[0x2030] == "AirPods 5"
    assert const.MODEL_BY_ID[0x200E] == "AirPods Pro"
    assert const.MODEL_BY_ID[0x2014] == "AirPods Pro 2"
    assert const.MODEL_BY_ID[0x2024] == "AirPods Pro 2"
    assert const.MODEL_BY_ID[0x2027] == "AirPods Pro 3"
    assert const.MODEL_BY_ID[0x200A] == "AirPods Max"
    assert const.MODEL_BY_ID[0x201F] == "AirPods Max"
    assert const.MODEL_BY_ID[0x202D] == "AirPods Max 2"


def test_nibble_indices():
    assert const.IDX_MODEL == 7
    assert const.IDX_FLIP == 10
    assert const.IDX_LEFT_NOFLIP == 13
    assert const.IDX_RIGHT_NOFLIP == 12
    assert const.IDX_CHARGE == 14
    assert const.IDX_CASE == 15
