# ocr_engine.py
import requests
import base64
import time
import json
import os
from typing import Dict, Any, Optional

# <-- ABININ MODEL URL'SI (modal run)
OCR_URL = "https://nubufi--deepseek-ocr-deepseekocr-ocr.modal.run"

def call_modal_ocr_single(image_path: str, prompt: str, timeout: int = 300) -> Dict[str, Any]:
    """
    Tek bir resmi modal OCR endpoint'ine gönderir. Süre ölçümü yapar ve json döner.
    """
    with open(image_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()

    payload = {"images": [b64], "prompt": prompt}
    start = time.time()
    resp = requests.post(OCR_URL, json=payload, timeout=timeout)
    duration = time.time() - start

    res: Dict[str, Any] = {
        "status_code": resp.status_code,
        "ok": resp.ok,
        "duration": duration,
        "response_text": resp.text[:1000]
    }

    try:
        j = resp.json()
        # Normalize: ensure there's a 'text' field if possible
        j_text = j.get("text") or j.get("output") or j.get("raw_text") or ""
        if not j_text:
            # nested check
            raw = j.get("raw_response") or j.get("result") or {}
            if isinstance(raw, dict):
                j_text = raw.get("text") or raw.get("output") or ""
        j["text"] = j_text
        res["json"] = j
    except Exception as e:
        res["json"] = None
        res["json_error"] = str(e)

    return res

def save_ocr_result(image_path: str, deneme: int, ocr_result: Dict[str, Any], out_dir: str = "ocr_results") -> str:
    """
    OCR sonucunu temiz bir JSON dosyası olarak kaydeder.
    Dosya adı: <image_basename>_deneme<deneme>.json
    """
    os.makedirs(out_dir, exist_ok=True)
    base = os.path.splitext(os.path.basename(image_path))[0]
    fname = f"{base}_deneme{deneme}.json"
    path = os.path.join(out_dir, fname)

    save_obj = {
        "image": image_path,
        "deneme": deneme,
        "duration": ocr_result.get("duration"),
        "status_code": ocr_result.get("status_code"),
        "ok": ocr_result.get("ok"),
        "text": None,
        "raw_json": ocr_result.get("json"),
    }

    j = ocr_result.get("json")
    if j:
        if isinstance(j, dict):
            text = j.get("text") or j.get("output") or j.get("raw_text") or ""
            # some services put text under nested keys
            if not text:
                raw = j.get("raw_response") or j.get("result") or {}
                if isinstance(raw, dict):
                    text = raw.get("text") or raw.get("output") or ""
            save_obj["text"] = text
        else:
            # if json is not dict, try to stringify
            try:
                save_obj["text"] = str(j)
            except Exception:
                save_obj["text"] = None

    with open(path, "w", encoding="utf-8") as f:
        json.dump(save_obj, f, indent=2, ensure_ascii=False)

    return path

