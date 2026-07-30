<div align="center">

# GreeningAll

**A prototype web app for planning urban greening from aerial imagery — pick a city block on a map, run object detection, and get the result back as annotated images.**

The idea is to help city planners spot areas that lack vegetation. This repository is the early demo that was built to explore that idea, not a working greening tool — see [Status](#status) before you judge the output.

![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?style=flat&logo=flask&logoColor=white)
![Ultralytics YOLO](https://img.shields.io/badge/Ultralytics-YOLOv8-0B2E4F?style=flat)
![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?style=flat&logo=opencv&logoColor=white)
![Leaflet](https://img.shields.io/badge/Leaflet-199900?style=flat&logo=leaflet&logoColor=white)

</div>

> The user interface is in Russian. This README is in English.

## What it does

- Renders a Leaflet map (OpenStreetMap tiles, centred on Astana) where clicking anywhere draws a ~100×100 m selection square.
- Sends the selected `{lat, lng}` to `POST /analyze_square`, which runs a YOLO model and draws bounding boxes with OpenCV.
- Returns one annotated PNG **per detected class**, which the page shows as a gallery with a button per class to switch between them.
- Also ships a landing page with feature and pricing sections, and a `GET /health` endpoint that returns `{"success": true, "status": "ok"}`.

## How it works

A request goes: map click → `POST /analyze_square` with `{lat, lng}` → the server copies the bundled sample image into `static/uploads/` → `YOLO.predict` at confidence 0.25 on CPU → one `cv2.imwrite` per class that had at least one box → a fresh `static/predicts/resN/` directory → JSON list of image paths back to the browser. If no class matched, the server instead draws a single fixed placeholder square and returns that.

```
app/
├── main.py              # Flask app factory, registers blueprints, serves / on port 8000
├── utils.py             # ensure_dir + save_upload_copy (timestamped copy into uploads/)
├── routes/
│   ├── predict.py       # POST /analyze_square — loads model/best.pt once at import, runs detection
│   └── health.py        # GET /health
├── model/best.pt        # bundled YOLOv8m checkpoint (~52 MB) — see Status
├── templates/index.html # the whole UI, including the map + fetch logic in an inline <script>
└── static/
    ├── css/style.css
    ├── js/script.js     # older copy of the inline script; not referenced by index.html
    ├── images/image.png # the fixed aerial photo every analysis actually runs on
    ├── uploads/         # generated: timestamped copy per request
    └── predicts/resN/   # generated: annotated output per request
```

## Running locally

Every path in the code is relative, so the server must be started **from inside `app/`**.

```bash
git clone https://github.com/Amir10202010/GreeningAll.git
cd GreeningAll

python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cd app
python main.py
```

Then open <http://localhost:8000>. Running `python app/main.py` from the repository root fails at import with `FileNotFoundError: model/best.pt`, because the model path is resolved against the working directory. Set `PORT` to serve on a different port.

## Status

This is an early prototype. Three things are worth knowing before you run it:

1. **The map selection is not connected to any imagery.** `analyze_square` receives `lat` and `lng`, validates that they exist, and then ignores them — every request analyses the same bundled photo at `static/images/image.png`. Clicking a different block does not change the input.
2. **The bundled model is from a different problem domain.** `model/best.pt` is a YOLOv8m checkpoint whose class list is dental (`Кариес`, `Коронка`, `Имплант`, …) — it was trained on dental radiographs, not aerial photography. On an aerial photo it detects nothing, so in practice the placeholder-square branch is what renders. The vegetation model this app is designed around has not been trained yet.
3. **Debug mode is on** (`app.run(debug=True)` on `0.0.0.0`), which is fine locally and unsafe to expose.

Making it real needs two pieces: a tile or imagery source that takes the chosen `lat`/`lng` and returns the actual overhead image for that square, and a detection model trained on vegetation and land cover to replace `best.pt`. The Flask plumbing, the map, the per-class rendering and the response format are already in place and would not need to change much.

---

Built by [Amirkhan Sagyndyk](https://github.com/Amir10202010).
