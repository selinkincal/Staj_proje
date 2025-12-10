# prompt_builder.py
import json
from typing import Dict

def create_structured_prompt_with_schema(ocr_text: str, page_number: int, schema: Dict) -> str:
    schema_text = json.dumps(schema, indent=2, ensure_ascii=False)
    # Make prompt concise but strict
    prompt = f"""
Aşağıdaki OCR metnini SIKICA (STRICT) bir JSON formatına dönüştür.
ÇIKTI sadece JSON olacak. Ek açıklama veya metin kesinlikle ekleme.

SAYFA: {page_number}

OCR METNİ:
\"\"\"
{ocr_text}
\"\"\"

KURALLAR:
1) Çıktı JSON WordDocumentData şemasına tamamen uymalı (aşağıda).
2) Eksik bir alan varsa null yaz.
3) Tarihler GG.AA.YYYY formatında olmalı.
4) Yüzde değerlerinde % işareti olmayacak (85% → 85).
5) Tablo verileri 'projeler', 'egitim_istatistikleri' ve 'egitim_dagilimlari' listelerine girsin.
6) Sadece OCR içindeki bilgileri kullan; tahmin etme.

JSON SCHEMA:
{schema_text}

Şimdi bu şemaya uyan tek bir JSON nesnesi üret. SADECE JSON döndür.
"""
    return prompt

def save_prompt_to_file(prompt: str, out_path: str):
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(prompt)
    return out_path
