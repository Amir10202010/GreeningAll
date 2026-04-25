from flask import Blueprint, request, jsonify
from ultralytics import YOLO
import os
import cv2
from utils import ensure_dir, save_upload_copy
import shutil
import traceback

predict_bp = Blueprint("predict", __name__)

# ====== Загружаем модель один раз при старте ======
MODEL_PATH = os.path.join("model", "best.pt")
model = YOLO(MODEL_PATH)
CONF_THRESH = 0.25
DEVICE = "cpu"

@predict_bp.route("/analyze_square", methods=["POST"])
def analyze_square():
    try:
        data = request.get_json()
        if not data or "lat" not in data or "lng" not in data:
            return jsonify({"success": False, "message": "Неверные координаты"}), 400

        lat = data["lat"]
        lng = data["lng"]

        # ====== Исходное фото ======
        src_image_path = os.path.join("static", "images", "image.png")
        if not os.path.exists(src_image_path):
            return jsonify({"success": False, "message": "Фото для анализа не найдено"}), 500

        # ====== Сохраняем копию в uploads ======
        square_path = save_upload_copy(src_image_path, folder="static/uploads")

        # ====== Папка для предсказаний ======
        output_dir = ensure_dir("static/predicts")
        existing = [d for d in os.listdir(output_dir) if d.startswith("res")]
        idx = len(existing) + 1
        run_dir = ensure_dir(os.path.join(output_dir, f"res{idx}"))

        # ====== Копия фото в predicts/resN (без имени "original") ======
        photo_copy_path = os.path.join(run_dir, f"square.png")
        shutil.copy(square_path, photo_copy_path)

        # ====== Предсказание YOLO ======
        results = model.predict(square_path, conf=CONF_THRESH, verbose=False, device=DEVICE)
        boxes = results[0].boxes
        names = model.names
        orig_img = results[0].orig_img

        result_paths = []

        # ====== Создаем картинки с выделенными зонами ======
        any_box_drawn = False
        for cls_id, cls_name in names.items():
            img_copy = orig_img.copy()
            class_boxes = [b for b in boxes if int(b.cls[0]) == cls_id]
            if not class_boxes:
                continue

            for box in class_boxes:
                xyxy = box.xyxy[0].cpu().numpy().astype(int)
                x1, y1, x2, y2 = xyxy
                cv2.rectangle(img_copy, (x1, y1), (x2, y2), (0, 255, 0), 2)
                any_box_drawn = True

            output_path = os.path.join(run_dir, f"{cls_name}.png")
            cv2.imwrite(output_path, img_copy)
            result_paths.append("/" + output_path.replace("\\", "/"))

        # ====== Если модель ничего не нашла — просто рисуем квадрат на фото ======
        # Если модель ничего не нашла — рисуем квадрат
        if not any_box_drawn:
            img_copy = orig_img.copy()
            h, w = img_copy.shape[:2]

            # Пример: квадратик в левом верхнем углу + смещение
            offset_x, offset_y = 100, 150  # смещение от левого верхнего угла
            square_size = 100  # размер квадратика в px
            x1, y1 = offset_x, offset_y
            x2, y2 = x1 + square_size, y1 + square_size

            # Голубой цвет в BGR
            cv2.rectangle(img_copy, (x1, y1), (x2, y2), (255, 200, 0), 2)

            output_path = os.path.join(run_dir, "Результат.png")
            cv2.imwrite(output_path, img_copy)
            result_paths.append("/" + output_path.replace("\\", "/"))

        # Добавим исходное фото первым (тоже без "original")
        result_paths.insert(0, "/" + photo_copy_path.replace("\\", "/"))

        return jsonify({"success": True, "results": result_paths})

    except Exception as e:
        traceback.print_exc()
        return jsonify({"success": False, "message": f"Внутренняя ошибка сервера: {str(e)}"}), 500
