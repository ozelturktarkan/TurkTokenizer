"""Lexical name readings with explicit provenance and restricted quote layout.

Capitalization licenses a candidate, never an acceptance decision. Both the
original common-word reading and its dictionary provenance remain available.
No unknown word is added, and no source annotation is read by the analyzer.
"""
from dataclasses import replace
from pathlib import Path
import hashlib

from grammar_p10 import Analyzer as BaseAnalyzer
from surface_search_p11 import PathIdentitySearchMixin
from r5.engine import fingerprint

VERSION = 'P11-NAME-AND-QUOTE-GRAMMAR-1'


class Analyzer(PathIdentitySearchMixin, BaseAnalyzer):
    def __init__(self):
        super().__init__()
        self.name_readings = {}
        # Ordinary noun/adjective roots can name people, places or UI items.
        # Two physical readings separate intact quoted names from inflected
        # titles whose common root can still voice before the quote (Kulübü).
        for entry in list(self.lexicon.entries):
            if entry.pos not in {'NOUN', 'ADJ'}:
                continue
            if entry.secondary in {'Abbrv'} or 'Ext' in entry.attrs:
                continue
            for kind in ('ROOT_NAME', 'INFLECTED_TITLE'):
                attrs = entry.attrs | {'P11NameReading'}
                if kind == 'ROOT_NAME':
                    attrs = (attrs - {'Voicing', 'LastVowelDrop', 'Doubling'}) | {'NoVoicing'}
                alias = replace(entry, id='P11NAME:' + kind + ':' + entry.id,
                                pos='PROPN', secondary='Prop', attrs=attrs)
                self.name_readings[alias.id] = {
                    'kind': kind, 'source_lexeme_id': entry.id,
                    'source_lemma': entry.lemma, 'source_stem': entry.stem,
                    'source_root_pos': entry.pos, 'source_line': entry.source_line,
                    'capitalization_is_candidate_evidence_only': True,
                    'requires_quote_after_inflection': kind == 'INFLECTED_TITLE',
                    'unknown_root_invented': False,
                }
                self.lexicon.entries.append(alias)
                self.lexicon.by_stem[alias.stem].append(alias)
                for seed in self.lexicon.seed_variants(alias):
                    self.lexicon.seed_index[seed].append(alias)
                if entry.id in self.pronunciation_sources:
                    self.pronunciation_sources[alias.id] = self.pronunciation_sources[entry.id]
                if entry.id in self.spelling_aliases:
                    self.spelling_aliases[alias.id] = self.spelling_aliases[entry.id]
        self.name_reading_sha256 = fingerprint(self.name_readings)
        self.lexicon.sha256 = fingerprint([self.lexicon.sha256, self.name_reading_sha256])

    def _entry_allowed(self, entry, raw, quote_at):
        if entry.pos == 'PROPN' and not raw[0].isupper():
            return False
        if quote_at >= 0 and entry.pos != 'PROPN':
            return False
        reading = self.name_readings.get(entry.id)
        if reading:
            if reading['kind'] == 'INFLECTED_TITLE':
                return quote_at >= 0
            if quote_at >= 0:
                return quote_at == len(entry.stem)
        return True

    def manifest(self):
        old = super().manifest()
        paths = [Path(__file__), Path(__file__).with_name('surface_search_p11.py')]
        hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
        return {**old, 'P11_grammar': VERSION, 'P11_source_sha256': hashes,
                'P11_name_reading_count': len(self.name_readings),
                'P11_name_reading_sha256': self.name_reading_sha256,
                'grammar_sha256': fingerprint([old['grammar_sha256'], hashes])}
