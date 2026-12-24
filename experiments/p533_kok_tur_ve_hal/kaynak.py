"""Sadece hazırlık ve kapatılmış kararların ölçümü için P532 farkları."""
import json

REASONS={"kök ve eksiz yol":"Kaynak kökü farklı, kaynak yolu eksiz",
         "kök ve ekli yol":"Kaynak kökü farklı, kaynak yolu ekli",
         "tür":"Aynı kökte başlangıç ya da bitiş türü farklı",
         "ek zinciri":"Kök ve türler aynı, ek zinciri farklı"}


def family(row):
    key,=json.loads(row["ek32"])
    choice,ref=json.loads(key),json.loads(row["gold"])
    if choice[0]!=ref[0]:
        return "kök ve ekli yol" if ref[2] else "kök ve eksiz yol"
    if choice[1]!=ref[1] or choice[3]!=ref[3]:
        return "tür"
    if choice[2]==ref[2]:
        raise ValueError("Özdeş yollar fark grubuna giremez")
    return "ek zinciri"
