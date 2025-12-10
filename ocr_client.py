# ocr_client.py
import requests
import base64
import time
import json
import os
from typing import List, Dict, Any, Optional

OCR_URL = "https://nubufi--deepseek-ocr-deepseekocr-ocr.modal.run"

def call_ocr_single_image(image_path: str, prompt: str, timeout: int = 300) -> Dict[str, Any]:
    """Tek bir resmi OCR servisine gönderir, süreyi ölçer ve cevap döner."""
    with open(image_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()

    payload = {"images": [b64], "prompt": prompt}
    start = time.time()
    resp = requests.post(OCR_URL, json=payload, timeout=timeout)
    duration = time.time() - start

    result = {
        "status_code": resp.status_code,
        "duration": duration,
        "ok": resp.ok,
        "response_text": resp.text[:1000]
    }

    try:
        j = resp.json()
        # normalize: put full text under "text" key if available
        text = j.get("text") or j.get("raw_text") or j.get("output") or ""
        # sometimes the service returns nested raw_response
        if not text:
            text = j.get("raw_response", {}).get("text", "") or ""
        j["text"] = text
        result["json"] = j
    except Exception:
        result["json"] = None

    return result

def call_ocr_multi_images(image_paths: List[str], prompt: str, merge: Optional[str] = None, timeout: int = 300) -> Dict[str, Any]:
    """Birden fazla resmi bir çağrıda gönderir (opsiyonel merge) — ihtiyaca göre."""
    images_b64 = []
    for p in image_paths:
        with open(p, "rb") as f:
            images_b64.append(base64.b64encode(f.read()).decode())

    payload = {"images": images_b64, "prompt": prompt}
    if merge:
        payload["merge"] = merge

    start = time.time()
    resp = requests.post(OCR_URL, json=payload, timeout=timeout)
    duration = time.time() - start

    result = {
        "status_code": resp.status_code,
        "duration": duration,
        "ok": resp.ok,
        "response_text": resp.text[:1000]
    }
    try:
        j = resp.json()
        # some services return combined text under "text"
        j["text"] = j.get("text") or j.get("raw_response", {}).get("text", "")
        result["json"] = j
    except Exception:
        result["json"] = None

    return result

def save_ocr_result_to_file(image_path: str, deneme: int, ocr_result: Dict[str, Any], out_dir: str = ".") -> str:
    """OCR sonucunu temiz bir JSON dosyası olarak kaydeder (tam text + raw)."""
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
        "raw_json": ocr_result.get("json")
    }

    # Prefer full text field if present
    if ocr_result.get("json"):
        j = ocr_result["json"]
        if "text" in j and j["text"]:
            save_obj["text"] = j["text"]
        else:
            # try other keys
            for k in ("raw_text", "output", "raw_response"):
                if k in j:
                    save_obj["text"] = j[k] if isinstance(j[k], str) else j[k].get("text", "")
                    if save_obj["text"]:
                        break

    with open(path, "w", encoding="utf-8") as f:
        json.dump(save_obj, f, indent=2, ensure_ascii=False)

    return path
