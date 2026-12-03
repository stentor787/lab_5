import json
import pytest
import app_gui
from PyQt5.QtWidgets import QMessageBox


# Фикстура — подготовка приложения перед каждым тестом
@pytest.fixture
def window(qtbot, tmp_path, monkeypatch):
    # Исходные данные для тестирования
    data = {
        "parking": {
            "name": "Парковка автомобилей",
            "address": "г. Караганда",
            "totalPlaces": 5
        },
        "vehicles": [
            {"id": 1, "licensePlate": "123ABC01", "category": "легковой"},
            {"id": 3, "licensePlate": "43434343", "category": "легковой"}
        ],
        "sessions": [
            {"vehicleId": 1, "exitTime": None}
        ]
    }

    # Создаём временный JSON-файл, чтобы не изменять основной
    file = tmp_path / "parking.json"
    file.write_text(json.dumps(data), encoding="utf-8")
    monkeypatch.setattr(app_gui, "FILE_NAME", str(file))

    # Отключаем всплывающие окна, чтобы тесты не требовали действий пользователя
    monkeypatch.setattr(QMessageBox, "information", lambda *args: None)
    monkeypatch.setattr(QMessageBox, "warning", lambda *args: None)
    monkeypatch.setattr(QMessageBox, "critical", lambda *args: None)

    # Автоматически подтверждаем удаление автомобиля
    monkeypatch.setattr(QMessageBox, "question", lambda *args: QMessageBox.Yes)

    # Создаём экземпляр тестируемого приложения
    app = app_gui.ParkingApp()
    qtbot.addWidget(app)
    return app


# Тест 1. Чтение и отображение данных
def test_read(window):
    data = window.read_json()

    # Проверяем количество автомобилей в JSON и таблице
    assert len(data["vehicles"]) == 2
    assert window.table.rowCount() == 2
    assert window.table.item(0, 1).text() == "123ABC01"


# Тест 2. Сохранение данных
def test_save(window):
    data = window.read_json()
    data["parking"]["totalPlaces"] = 10
    window.save_json(data)

    # Повторно читаем файл и проверяем сохранённое значение
    assert window.read_json()["parking"]["totalPlaces"] == 10


# Тест 3. Добавление автомобиля
def test_add(window):
    # Заполняем поля и нажимаем кнопку добавления
    window.plate_input.setText("777XYZ02")
    window.category_combo.setCurrentText("грузовой")
    window.btn_add.click()

    data = window.read_json()

    # Проверяем добавление автомобиля в JSON и таблицу
    assert len(data["vehicles"]) == 3
    assert data["vehicles"][-1]["licensePlate"] == "777XYZ02"
    assert data["vehicles"][-1]["category"] == "грузовой"
    assert window.table.rowCount() == 3


# Тест 4. Изменение категории
def test_edit(window):
    # Выбираем второй автомобиль и меняем его категорию
    window.table.setCurrentCell(1, 0)
    window.category_combo.setCurrentText("спецтранспорт")
    window.btn_edit.click()

    assert window.read_json()["vehicles"][1]["category"] == "спецтранспорт"


# Тест 5. Удаление автомобиля
def test_delete(window):
    # Выбираем второй автомобиль и нажимаем кнопку удаления
    window.table.setCurrentCell(1, 0)
    window.btn_delete.click()

    # Проверяем, что остался только автомобиль с ID = 1
    assert len(window.read_json()["vehicles"]) == 1
    assert window.table.rowCount() == 1
    assert window.read_json()["vehicles"][0]["id"] == 1


# Тест 6. Добавление без госномера
def test_empty_plate(window):
    window.plate_input.setText("")
    window.btn_add.click()

    # Автомобиль не должен добавиться
    assert len(window.read_json()["vehicles"]) == 2


# Тест 7. Удаление автомобиля с активной сессией
def test_active_session(window):
    # Пытаемся удалить первый автомобиль с незавершённой сессией
    window.table.setCurrentCell(0, 0)
    window.btn_delete.click()

    # Удаление запрещено, количество автомобилей не изменилось
    assert len(window.read_json()["vehicles"]) == 2