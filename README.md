# Persian OCR Audit

An evidence-first, local CPU OCR audit for synthetic Persian forms. This is not a scanner service, not an OCR model training project, and not a production benchmark. It is an experiment measuring actual recognition against known ground truth.

**Open `persian-ocr-audit.html` in Chrome** for a self-contained, no-network view of 12 recorded trials. Filter image conditions, inspect images and text, compare identifier results and download CSV. The HTML does **not** run OCR. The checked-in data is generated evidence, not live inference. The forms and identifiers are artificial, not personal data.

## Reproduce

Tested reference environment: Linux, Tesseract 5.5.0, Pillow 13.0.0, Persian tessdata_fast model SHA-256 `db1c0a91208aff00d3cf1ed2c1d23f76419afd5f024688b4f71adc3f2ce4a505`. Images use Noto Sans Arabic, Noto Naskh Arabic and Noto Kufi Arabic Regular fonts. Output can differ with model, fonts, OS, or engine versions.

Install [Tesseract](https://tesseract-ocr.github.io/tessdoc/Installation.html), Python 3, Node 22+, and the Noto Arabic font family (from [Noto Fonts](https://github.com/notofonts/arabic)). Pillow needs RAQM layout support. Download the [Persian fast model](https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/main/fas.traineddata) into `models/fas.traineddata`; the script checks the exact checksum before processing. The model is not bundled. No API key, paid API, or GPU is necessary. Python uses subprocess to invoke the engine locally.

Linux:
```sh
python -m pip install -r requirements.txt
python audit.py --font-dir /usr/share/fonts/truetype/noto --model-dir models
python -m unittest -v test_audit.py
npm ci
npm run check
npm run build
```

Windows PowerShell (instructions, not a verified Windows execution):
```powershell
py -m pip install -r requirements.txt
New-Item -ItemType Directory -Force models
Invoke-WebRequest -Uri https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/main/fas.traineddata -OutFile models/fas.traineddata
# Put NotoSansArabic-Regular.ttf, NotoNaskhArabic-Regular.ttf and NotoKufiArabic-Regular.ttf in a folder named fonts.
py audit.py --font-dir fonts --model-dir models
py -m unittest -v test_audit.py
npm.cmd ci
npm.cmd run check
npm.cmd run build
Start-Process .\persian-ocr-audit.html
```
Ensure tesseract.exe is in PATH and Pillow supports RAQM (`python -c "from PIL import features; print(features.check('raqm'))"`).

## Method

Three font families, four controlled conditions (clean, blur, half-resolution, half-resolution plus blur). Full-image OCR uses Persian language and PSM 6; ID crop from known synthetic coordinates uses PSM 7. The ID crop is a separate measurement, not an automatic field detector. CER is normalized Levenshtein distance divided by reference character count; whitespace collapsed, NFC, Arabic/Persian digit and Yeh/Kaf spellings normalized. Identifier matches require exact normalized digits including leading zeros. Line deficit counts how many fewer nonempty lines the OCR returns; it cannot tell whether a line was omitted or merged. Aggregate CER is weighted by character count, not the mean of per-card percentages. A one-digit substitution and dropped leading zero are tested as negative controls. Actual OCR results are intentionally retained even where they are poor.

Evidence: [Tesseract issue #4582](https://github.com/tesseract-ocr/tesseract/issues/4582), [EasyOCR issue #325](https://github.com/JaidedAI/EasyOCR/issues/325). They motivated this small audit; it is not a reproduction of those original bugs. No real documents or claims about all OCR systems. AI assisted in implementation and test execution.

## Recorded test results

For this exact run: 131 normalized edits / 960 characters (13.6% aggregate CER), 0/12 exact identifiers, line-count deficit 4. A poor recognition result is a valid audit result; success here means measuring it accurately. Python test suite 4/4 passed; TypeScript check and esbuild succeeded. Chromium 158.0.8127.0 / Playwright 1.62.0 on Linux: 1440, 390, and 320 px offline preview checked for image load, filter, exact expected/actual text, CSV download, no page/HTTP errors, no horizontal overflow. Optional rerun: `python -m pip install playwright==1.62.0`, `python -m playwright install chromium`, then `python test_browser.py`. Use `CHROMIUM_BIN` to point to a compatible system binary when needed. This is Chromium, not Safari/Firefox/Windows/assistive-technology certification.
