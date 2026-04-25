from flask import Flask, render_template
from routes.predict import predict_bp
from routes.health import health_bp
import os

# Инициализация Flask-приложения
app = Flask(
    __name__,
    template_folder="templates",
    static_folder="static"
)

# Регистрация Blueprint-ов
app.register_blueprint(predict_bp)
app.register_blueprint(health_bp)

# Главная страница
@app.route("/")
def home():
    return render_template("index.html")

# Запуск сервера
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    app.run(host="0.0.0.0", port=port, debug=True)
