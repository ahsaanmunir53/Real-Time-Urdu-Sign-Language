# Self-curated Urdu Sign Language (USL) dataset

Public Urdu Sign Language data for isolated words is very limited, so we recorded our own
dataset for this study. This repository contains a **sample of 15 clips** (one clip each
from 15 different signs) so that reviewers can see the format and quality of the data.
**The complete dataset is published on Zenodo: [10.5281/zenodo.24916763](https://doi.org/10.5281/zenodo.24916763).**

## Overview

| Item | Value |
|---|---|
| Type | Isolated-word sign videos (RGB), self-recorded |
| Language | Urdu Sign Language (Pakistan) |
| Classes | 33 Urdu words (list below) |
| Clips | 1,795 in total (median 58 clips per class) |
| Signers | 13 volunteers |
| Format | One video per clip, one folder per word |
| Consent | All signers gave informed consent for their recordings to be used for this research |
| Release | Full raw videos are not public (privacy of the signers); the complete dataset is public as de-identified keypoints |

## How the data was collected

1. **Vocabulary.** We chose 33 commonly used Urdu words: descriptive words (e.g. *achha*
   "good", *khatarnak* "dangerous") and the responses *haan* "yes" and *nahin* "no".
   The list includes groups of words with related meanings, such as speed
   (*tez*, *jaldi*, *der se*) and cleverness (*zaheen*, *smart*, *hoshiyar*). These groups
   are deliberately hard to tell apart.
2. **Recording.** Volunteer signers performed each word in front of a standard RGB camera.
   Each clip contains exactly one sign.
3. **Organisation.** Clips are stored as `Videos/<word>/<clip>.mp4`, and each clip is renamed
   to `<word>_NN.mp4`.
4. **Keypoint extraction** (`training/extract_keypoints.py`).
   - Each clip is processed with MediaPipe Holistic.
   - 30 frames are sampled evenly across the clip.
   - Each frame gives 258 values: 33 pose landmarks × (x, y, z, visibility), plus 21 landmarks per hand × (x, y, z).
   - Each video produces exactly one sequence, and frames are never mixed between clips.
5. **Pre-processing** (`training/features.py`).
   - Landmarks are centred on the mid-shoulder point and scaled by shoulder width.
   - The legs and the z coordinate are dropped.
   - Frame-to-frame velocity is added, together with three distances: wrist to wrist, and each wrist to the nose.
   - The result is 271 features per frame.
6. **Split.** A stratified 80/20 split with seed 42 gives 1,436 training clips and 359 test clips.
   No clip appears in both sets. Augmentation (mirroring, small rotation, scale, shift and noise)
   is applied only to the training set.

## Sample in this repository (`dataset_sample/`)

```
dataset_sample/
├── metadata.csv         one row per sample: label (Urdu, Roman, English), files, notes
├── videos/              S01_acha.mp4 ... S15_ghair_mulki.mp4   (original RGB clips, shared with the signers' permission)
└── keypoints/           S01_acha.csv ... S15_ghair_mulki.csv   (30 rows x 258 columns)
```

Each keypoint CSV has one row per sampled frame. Its columns are named after the landmarks:
`pose_0_x, pose_0_y, pose_0_z, pose_0_v, …, lh_20_z, rh_0_x, …, rh_20_z`. A hand that is not
visible in a frame is stored as zeros.

| ID | Urdu | Roman | English | Why it is included |
|---|---|---|---|---|
| S01 | اچھا | acha | good | common everyday word |
| S02 | ہاں | haan | yes | yes / no pair |
| S03 | نہیں | nahin | no | yes / no pair |
| S04 | خطرناک | khatarnak | dangerous | warning word |
| S05 | جلدی | jaldi | quickly | speed group (often confused with *tez* / *der se*) |
| S06 | دیر سے | der se | late | speed group, two-word sign |
| S07 | ذہین | zaheen | intelligent | cleverness group (often confused with *smart* / *hoshiyar*) |
| S08 | بھاری | bhari | heavy | descriptive word |
| S09 | سستا | sasta | cheap | descriptive word |
| S10 | نیا | naya | new | descriptive word |
| S11 | دور | door | far | descriptive word |
| S12 | صحت مند | sehatmand | healthy | two-word sign |
| S13 | پرامن | pur-aman | peaceful | descriptive word |
| S14 | لاجواب | lajawab | excellent | descriptive word |
| S15 | غیر ملکی | ghair mulki | foreign | two-word sign |

## All 33 classes

انتہائی (extreme) · اچھا (good) · اہم (important) · بھاری (heavy) · تیار (ready) ·
تیز (fast) · جلدی (quickly) · خبردار (beware) · خطرناک (dangerous) · خوفناک (frightening) ·
دلچسپ (interesting) · دور (far) · دیر سے (late) · ذہین (intelligent) · سستا (cheap) ·
سمارٹ (smart) · شور (noise) · صحت مند (healthy) · غیر ملکی (foreign) · لاجواب (excellent) ·
محتاط (careful) · محفوظ (safe) · مضحکہ خیز (funny) · مہذب (polite) · نہیں (no) · نیا (new) ·
پاگل (crazy) · پرامن (peaceful) · پرجوش (excited) · کم (less) · گونگا (mute) · ہاں (yes) ·
ہوشیار (clever)

The same list with class indices is in
[`models/readable/label_encoder.csv`](models/readable/label_encoder.csv) and
[`label_encoder.json`](models/readable/label_encoder.json), readable copies of `models/label_encoder.pkl`.

## Access to the full dataset

The keypoints of all 1,795 clips are published on Zenodo as CSV:
[10.5281/zenodo.24916763](https://doi.org/10.5281/zenodo.24916763).

- `metadata.csv`: one row per clip (clip ID, Urdu label, Roman transliteration, English meaning,
  keypoint file, original file name).
- `keypoints/<word>/<word>_NNNN.csv`: one clip, 30 rows x 258 columns, same layout as the sample above.

All clips were recorded by the authors for this study; no third-party data is included.

### Why the full raw videos are not public

The raw videos show each signer's face and body, so they identify the person. The volunteers,
who include both men and women, agreed to take part in the research but not to have their
recordings published openly, and keeping their identity private is part of that agreement.
For this reason the complete set of 1,795 videos is not released. Instead, the full dataset is
shared in de-identified form: the MediaPipe keypoints of every clip, which contain body and hand
coordinates but no images or faces. These keypoints are exactly the input the models were trained
and evaluated on, so every result in the paper can be reproduced from them. The 15 sample videos
in `dataset_sample/` are included only to show the recording setup and are shared with the
permission of the signers who appear in them.
The notebook [`tools/export_dataset_csv.ipynb`](tools/export_dataset_csv.ipynb) produced these files.

## License

The sample data is released under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Please cite the paper if you use it.
