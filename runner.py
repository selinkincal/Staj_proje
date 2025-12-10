# runner.py
import os
import time
import json
from typing import List

from ocr_engine import call_modal_ocr_single, save_ocr_result
from schema import get_schema, save_schema


# -- AYARLAR --
IMAGES_DIR = "images"
IMAGES = [
    "staj_belgesi_sayfa_1.png",
    "staj_belgesi_sayfa_2.png",
    "staj_belgesi_sayfa_3.png",
]
OCR_PROMPT_DEFAULT = "Extract all text and tables. Keep table structure using '|' characters. Preserve all data."
OCR_OUT_DIR = "ocr_results"
PROMPTS_DIR = "prompts"
STRUCTURED_DIR = "structured_json"
SUMMARY_FILE = "run_summary.json"

os.makedirs(OCR_OUT_DIR, exist_ok=True)
os.makedirs(PROMPTS_DIR, exist_ok=True)
os.makedirs(STRUCTURED_DIR, exist_ok=True)

# Basit tablo çıkarıcı (aynı proje'de bulunan versiyonla uyumlu)
def extract_tables_from_text(text: str):
    tables = []
    lines = text.splitlines()
    current = []
    in_table = False
    for ln in lines:
        line = ln.strip()
        is_row = '|' in line and line.count('|') >= 2
        is_sep = line.replace('-', '').replace(' ', '').replace('|', '') == ''
        if is_row and not is_sep:
            if not in_table:
                in_table = True
                current = []
            current.append(line)
        else:
            if in_table and len(current) >= 2:
                t = process_table(current)
                if t:
                    tables.append(t)
            current = []
            in_table = False
    if in_table and len(current) >= 2:
        t = process_table(current)
        if t:
            tables.append(t)
    return tables

def process_table(lines):
    cleaned = []
    for l in lines:
        l2 = l.strip()
        if l2.replace('-', '').replace(' ', '').replace('|', '') == '':
            continue
        cleaned.append(l2)
    if len(cleaned) < 2:
        return None
    headers = [c.strip() for c in cleaned[0].split('|') if c.strip()]
    rows = []
    for r in cleaned[1:]:
        cells = [c.strip() for c in r.split('|') if c.strip()]
        if cells:
            rows.append(cells)
    if not headers or not rows:
        return None
    return {"headers": headers, "rows": rows, "total_rows": len(rows), "total_columns": len(headers)}

# Prompt üretici (schema'yı prompt içine gömer)
def create_structured_prompt(ocr_text: str, page_number: int, schema: dict) -> str:
    schema_text = json.dumps(schema, indent=2, ensure_ascii=False)
    prompt = f"""
Aşağıdaki OCR metnini SIKICA (STRICT) JSON formatına dönüştür.
Sadece JSON döndür, ek açıklama yazma.

SAYFA: {page_number}

OCR METNİ:
\"\"\"{ocr_text}\"\"\"

KURALLAR:
1) Çıktı WordDocumentData JSON Schema'sına birebir uyacak.
2) Eksik alanlar null olsun.
3) Tarihler GG.AA.YYYY formatında olsun.
4) Yüzde değerlerinden % kaldır (85% -> 85).
5) Tablolar 'projeler', 'egitim_istatistikleri' veya 'egitim_dagilimlari' içinde yapılandırılsın.
6) Sadece OCR içindeki veriyi kullan; tahmin etme.

JSON SCHEMA:
{schema_text}

Şimdi bu şemaya uyan tek bir JSON nesnesi üret. SADECE JSON döndür.
"""
    return prompt

def save_prompt(text: str, filename: str):
    path = os.path.join(PROMPTS_DIR, filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return path

def run_once_for_image(image_filename: str, ocr_prompt_text: str):
    image_path = os.path.join(IMAGES_DIR, image_filename)
    if not os.path.exists(image_path):
        print(f"[WARN] Resim bulunamadı: {image_path}")
        return None

    results = []
    for deneme in (1, 2):
        print(f"\n==> {image_filename} - deneme {deneme}")
        r = call_modal_ocr_single(image_path, ocr_prompt_text)
        saved = save_ocr_result(image_path, deneme, r, out_dir=OCR_OUT_DIR)
        print(f"   • Kaydedildi: {saved} (süre: {r.get('duration'):.2f}s, status: {r.get('status_code')})")
        results.append({
            "deneme": deneme,
            "duration": r.get("duration"),
            "status_code": r.get("status_code"),
            "saved_file": saved
        })
        if deneme == 1:
            # 2. denemeden önce kısa bekleme
            time.sleep(3)
    return results

def main():
    # 1) Schema oluştur ve kaydet
    schema = get_schema()
    schema_path = save_schema()
    print(f"Schema kaydedildi: {schema_path}")

    summary = {"run_started": time.strftime("%Y-%m-%d %H:%M:%S"), "images": []}

    for img in IMAGES:
        print("\n" + "="*40)
        print("İŞLENİYOR:", img)
        deneme_results = run_once_for_image(img, OCR_PROMPT_DEFAULT)
        if not deneme_results:
            continue

        # OCR'dan ilk denemenin dosyasını oku ve tablolara bak
        first_file = deneme_results[0]["saved_file"]
        with open(first_file, "r", encoding="utf-8") as f:
            d = json.load(f)
            ocr_text = d.get("text") or ""

        tables = []
        if ocr_text:
            tables = extract_tables_from_text(ocr_text)
            print(f"   • Tablolar: {len(tables)} bulundu")

        page_no = IMAGES.index(img) + 1
        prompt_text = create_structured_prompt(ocr_text, page_no, schema)
        prompt_file = save_prompt(prompt_text, f"{os.path.splitext(img)[0]}_prompt.txt")
        print(f"   • Prompt kaydedildi: {prompt_file}")

        summary["images"].append({
            "image": img,
            "page_no": page_no,
            "denemeler": deneme_results,
            "first_ocr_file": first_file,
            "table_count_first": len(tables),
            "prompt_file": prompt_file
        })

    # kaydet özet
    with open(SUMMARY_FILE, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    print(f"\nTamamlandı. Özet kaydedildi: {SUMMARY_FILE}")

if __name__ == "__main__":
    main()
