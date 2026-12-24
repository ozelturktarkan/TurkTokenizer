"""Preparation checks on invented spans. No pilot scoring or model loading."""
from .heads import guard


def check():
    prefix = "Örnek Soyad"
    for following, expected in [
        (" Üniversitesinde çalışıyor.", "Üniversitesinde"),
        (" ÜNİVERSİTESİNE gitti.", "ÜNİVERSİTESİNE"),
        (" Kültür Merkezi'nde", "Kültür Merkezi'nde"),
        (" Kültür Merkezinden", "Kültür Merkezinden"),
        (" Güzel Sanatlar Üniversitesi’yle", "Güzel Sanatlar Üniversitesi’yle"),
        (" Köprüsü’nün ayakları", "Köprüsü’nün"),
        (", Kültür Merkezi'nde konuştu.", None),
        (" ve Kültür Merkezi", None),
        (" Kültür, Merkezi", None),
        (" Kültür\nMerkezi", None),
        (" Kültür Merkezileşmesi", None),
        (" Üniversitesi’ndeX", None),
        (" Kültür Müdürü ile görüştü.", None),
        (" kültür merkezinde konuştu.", None),
        (" konuştu.", None),
    ]:
        text = prefix + following
        assert guard(True, text, len(prefix)) == (expected is None, expected), following
        assert guard(False, text, len(prefix)) == (False, None)
