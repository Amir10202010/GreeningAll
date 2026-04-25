// ====== Элементы DOM ======
const analyzeBtn = document.getElementById("analyzeBtn");
const loading = document.getElementById("loading");
const classButtons = document.getElementById("classButtons");
const resultGallery = document.getElementById("resultGallery");
const resultMessage = document.getElementById("resultMessage");

let selectedCoords = {lat: 51.1694, lng: 71.4491}; // дефолт координаты

// ====== Клик по кнопке анализа ======
analyzeBtn.addEventListener('click', async () => {
    classButtons.innerHTML = "";
    resultGallery.innerHTML = "";
    resultMessage.textContent = "";
    loading.style.display = 'block';

    try {
        const response = await fetch("/analyze_square", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(selectedCoords)
        });

        const data = await response.json();
        loading.style.display = 'none';

        if (!data.success) {
            resultMessage.textContent = data.message || "Ошибка анализа участка.";
            return;
        }

        // ====== Добавляем картинки и кнопки ======
        data.results.forEach((imgPath, index) => {
            const parts = imgPath.split("/");
            const filename = parts[parts.length - 1];
            const className = index === 0 ? "Исходное фото" : filename.split(".")[0];

            // --- кнопка класса ---
            const btn = document.createElement("button");
            btn.textContent = className;
            btn.addEventListener("click", () => showClassImage(index));
            if (index === 0) btn.classList.add("active");
            classButtons.appendChild(btn);

            // --- изображение в галерее ---
            const img = document.createElement("img");
            img.src = imgPath;
            img.classList.add("result-image");
            img.dataset.classIndex = index;
            img.style.display = index === 0 ? "block" : "none";
            img.style.maxWidth = "100%";
            img.style.borderRadius = "8px";
            img.style.marginTop = "10px";
            resultGallery.appendChild(img);
        });

        resultMessage.textContent = "Участок проанализирован!";
    } catch (err) {
        loading.style.display = 'none';
        console.error(err);
        resultMessage.textContent = "Произошла ошибка при анализе участка.";
    }
});

// ====== Функция переключения изображений ======
function showClassImage(index) {
    const images = resultGallery.querySelectorAll("img");
    const buttons = classButtons.querySelectorAll("button");

    images.forEach(img => {
        img.style.display = img.dataset.classIndex == index ? "block" : "none";
    });

    buttons.forEach((btn, i) => {
        i == index ? btn.classList.add("active") : btn.classList.remove("active");
    });
}
