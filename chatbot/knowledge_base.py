"""Pemuat knowledge base (JSON) dan utilitas dasar."""
import json
from .config import DATA_DIR


def _load(name):
    with open(DATA_DIR / name, encoding="utf-8") as f:
        return json.load(f)


def load_careers():
    """Mengembalikan (urutan_atribut, daftar_karier)."""
    data = _load("careers.json")
    return data["_meta"]["urutan_atribut"], data["careers"]


def load_intents():
    return _load("intents.json")


def load_questions():
    return _load("questions.json")


def load_keyword_map():
    return _load("keyword_attribute_map.json")["atribut"]


def load_differentiators():
    return _load("differentiators.json")["pasangan"]


def load_test_set():
    return _load("test_set.json")["samples"]


def load_attribute_labels():
    return _load("careers.json")["_meta"]["label_atribut"]
