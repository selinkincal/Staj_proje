import requests
import base64
import json
import glob
import os


def deepseek_ocr_to_json(image_paths, output_json="ocr_output.json"):
    """
    DeepSeek OCR modelinden JSON çıktısı alır.
    """

    url = "https://nubufi--deepseek-ocr-deepseekocr-ocr.modal.run"

    # resimleri base64'e çevir
    images_b64 = []
    for path in image_paths:
        with open(path, "rb") as f:
            images_b64.append(base64.b64encode(f.read()).decode())

    # OCR'ye gönderilecek prompt
    prompt = """
    Extract all text and tables in structured JSON.
    Format:
    {
        "full_text": "...",
        "tables": [
            {
                "rows": [...]
            }
        ]
    }
    """

    payload = {"images": images_b64, "prompt": prompt, "merge": "vertical"}

    print("DeepSeek OCR'ye gönderiliyor...")
    response = requests.post(url, json=payload)
    response.raise_for_status()

    result = response.json()

    # ÇIKAN METİN TAM JSON İÇİNDEYSE AYNI ŞEKİLDE KAYDEDERİZ
    text_raw = result["text"]

    # Eğer model JSON döndüyse direkt kaydediyoruz
    try:
        parsed_json = json.loads(text_raw)
    except:
        # JSON değilse text olarak kaydedilir
        parsed_json = {"raw_text": text_raw}

    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(parsed_json, f, ensure_ascii=False, indent=4)

    print(f"📄 JSON kaydedildi: {output_json}")
    return parsed_json


if __name__ == "__main__":
    # images klasöründeki tüm PNG resimlerini al
    image_folder = r"C:\Users\Dell\Desktop\Masaüstü\Staj_proje\images"
    image_paths = glob.glob(os.path.join(image_folder, "*.png"))

    print("Bulunan PNG dosyaları:", image_paths)

    deepseek_ocr_to_json(image_paths)
