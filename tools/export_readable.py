"""Export the binary model files to open, human- and machine-readable formats.

Writes into models/readable/:
  label_encoder.csv / .json      class index -> Urdu word, romanisation, English meaning
                                 (same content as models/label_encoder.pkl)
  model_3_architecture.json      layer-by-layer architecture of models/model_3.keras
  model_3_metadata.json          Keras version and save date of models/model_3.keras
  model_3_weights.json           every trained weight of models/model_3.keras, by layer
  model_3_weights_summary.csv    one row per weight tensor: layer, shape, parameter count

Needs only numpy, scikit-learn and h5py (no TensorFlow).
Run from the repository root:  python tools/export_readable.py
"""
import csv
import io
import json
import os
import pickle
import unicodedata
import zipfile

import h5py
import numpy as np

OUT = os.path.join("models", "readable")

# Romanisation and English meaning for each of the 33 recognised classes.
MEANINGS = {
    "انتہائی": ("intehai", "extreme"), "اچھا": ("acha", "good"), "اہم": ("ahem", "important"),
    "بھاری": ("bhari", "heavy"), "تیار": ("tayyar", "ready"), "تیز": ("tez", "fast"),
    "جلدی": ("jaldi", "quickly"), "خبردار": ("khabardar", "beware"),
    "خطرناک": ("khatarnak", "dangerous"), "خوفناک": ("khofnak", "frightening"),
    "دلچسپ": ("dilchasp", "interesting"), "دور": ("door", "far"), "دیر سے": ("der se", "late"),
    "ذہین": ("zaheen", "intelligent"), "سستا": ("sasta", "cheap"), "سمارٹ": ("smart", "smart"),
    "شور": ("shor", "noise"), "صحت مند": ("sehatmand", "healthy"),
    "غیر ملکی": ("ghair mulki", "foreign"), "لاجواب": ("lajawab", "excellent"),
    "محتاط": ("mohtat", "careful"), "محفوظ": ("mehfooz", "safe"),
    "مضحکہ خیز": ("mazhaka khez", "funny"), "مہذب": ("mohazzab", "polite"),
    "نہیں": ("nahin", "no"), "نیا": ("naya", "new"), "پاگل": ("pagal", "crazy"),
    "پرامن": ("pur-aman", "peaceful"), "پرجوش": ("pur-josh", "excited"), "کم": ("kam", "less"),
    "گونگا": ("goonga", "mute"), "ہاں": ("haan", "yes"), "ہوشیار": ("hoshiyar", "clever"),
}

MEANINGS_NFC = {unicodedata.normalize("NFC", k): v for k, v in MEANINGS.items()}


def export_labels():
    with open(os.path.join("models", "label_encoder.pkl"), "rb") as f:
        encoder = pickle.load(f)
    rows = []
    for index, word in enumerate(encoder.classes_):
        # The pickle stores some letters in decomposed Unicode form, so compare in NFC.
        roman, english = MEANINGS_NFC[unicodedata.normalize("NFC", str(word))]
        rows.append({"index": index, "label_urdu": str(word),
                     "label_roman": roman, "meaning_en": english})
    with open(os.path.join(OUT, "label_encoder.csv"), "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    with open(os.path.join(OUT, "label_encoder.json"), "w", encoding="utf-8") as f:
        json.dump({"num_classes": len(rows), "classes": rows}, f, ensure_ascii=False, indent=1)


def export_model():
    archive = zipfile.ZipFile(os.path.join("models", "model_3.keras"))
    for name, target in (("config.json", "model_3_architecture.json"),
                         ("metadata.json", "model_3_metadata.json")):
        data = json.loads(archive.read(name))
        with open(os.path.join(OUT, target), "w", encoding="utf-8") as f:
            json.dump(data, f, indent=1)

    weights, summary = {}, []
    h5 = h5py.File(io.BytesIO(archive.read("model.weights.h5")), "r")

    def visit(name, obj):
        # Only the trained layer weights; optimizer state is not needed for inference.
        if isinstance(obj, h5py.Dataset) and name.startswith("layers/"):
            values = np.asarray(obj, dtype=np.float32)
            weights[name] = {"shape": list(values.shape),
                             "values": np.round(values, 6).tolist()}
            summary.append({"tensor": name, "shape": "x".join(map(str, values.shape)),
                            "parameters": int(values.size)})

    h5.visititems(visit)
    with open(os.path.join(OUT, "model_3_weights.json"), "w", encoding="utf-8") as f:
        json.dump({"dtype": "float32", "tensors": weights}, f, separators=(",", ":"))
    with open(os.path.join(OUT, "model_3_weights_summary.csv"), "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["tensor", "shape", "parameters"])
        writer.writeheader()
        writer.writerows(summary)
        writer.writerow({"tensor": "TOTAL", "shape": "",
                         "parameters": sum(r["parameters"] for r in summary)})


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    export_labels()
    export_model()
    print("Readable files written to", OUT)
