# model_schema.py
from pydantic import BaseModel
from typing import List, Optional
import json
import os

class Proje(BaseModel):
    proje_id: Optional[str]
    proje_adi: Optional[str]
    proje_takim_lideri: Optional[str]
    baslangic_tarihi: Optional[str]
    son_teslim_tarihi: Optional[str]
    durum: Optional[str]
    aciklama: Optional[str]

class EgitimIstatistik(BaseModel):
    egitim_modulu_adi: Optional[str]
    katilimci_sayisi: Optional[int]
    tamamlama_orani: Optional[int]
    ortalama_basari_puani: Optional[int]

class EgitimDagilimi(BaseModel):
    egitim_modulu_adi: Optional[str]
    online_katilimci: Optional[int]
    yuz_yuze_katilimci: Optional[int]

class WordDocumentData(BaseModel):
    baslik: Optional[str]
    yapay_zeka_aciklama: Optional[str]
    proje_sayisi: Optional[int]
    toplam_kisi: Optional[int]
    ortalama_puan: Optional[float]

    projeler: List[Proje] = []
    egitim_istatistikleri: List[EgitimIstatistik] = []
    egitim_dagilimlari: List[EgitimDagilimi] = []
    metin_icerik: Optional[str]

def get_schema() -> dict:
    """Pydantic modelinden JSON Schema döndür."""
    return WordDocumentData.model_json_schema()

def save_schema(path: str = "word_document_schema.json") -> str:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    s = get_schema()
    with open(path, "w", encoding="utf-8") as f:
        json.dump(s, f, indent=2, ensure_ascii=False)
    return path
