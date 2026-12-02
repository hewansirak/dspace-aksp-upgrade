"""Turns one old AKB record into a clean AKSP record. Used by make_sample.py (Day 2) and the full copy (Day 3)."""
import csv, re, unicodedata, collections
from datetime import datetime
from lists import COUNTRY, REGIONS, LANGS, TYPES

SUBJECTS = [r['subject'] for r in csv.DictReader(open('D:/AKSP/metadata-test/subject-list.csv', encoding='utf-8-sig'))]


def plain(s):
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'\s+', ' ', s.replace('’', "'").replace('‐', '-').replace('‘', "'")).lower().strip()


def clean(s):
    s = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', s).replace('\xa0', ' ')
    s = re.sub(r"(?<=[A-Za-z])\ufffd(?=s\b|s? )", '’', s)
    s = re.sub(r'(?<= )[\ufffd?](?= )', '–', s)
    s = s.replace('Lom\ufffd', 'Lomé').replace('\ufffdOur Africa, Our Future\ufffd', '“Our Africa, Our Future”')
    return re.sub(r'[ \t\r\n]+', ' ', s).strip().rstrip(';').strip()


