import os
import shutil
from datetime import datetime

def ensure_dir(path):
    if not os.path.exists(path):
        os.makedirs(path)
    return path

def save_upload_copy(src_path, folder="static/uploads"):
    ensure_dir(folder)
    filename = f"upload_{datetime.now().strftime('%Y%m%d%H%M%S')}.png"
    dest_path = os.path.join(folder, filename)
    shutil.copy(src_path, dest_path)
    return dest_path
