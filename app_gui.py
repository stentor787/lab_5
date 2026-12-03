import sys
import json
import os
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QComboBox, QPushButton,
    QTableWidget, QTableWidgetItem, QMessageBox, QHeaderView
)
from PyQt5.QtCore import Qt

FILE_NAME = "parking.json"

class ParkingApp(QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()
        self.load_data_to_table()

    def initUI(self):
        self.setWindowTitle("Система управления парковкой (PyQt5) — Лабораторная №4")
        self.resize(750, 500)

        # Главный вертикальный layout
        main_layout = QVBoxLayout()

        # 1. Заголовок и общая информация
        self.title_label = QLabel("Парковка автомобилей")
        self.title_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #1B365D;")
        self.info_label = QLabel("Загрузка данных...")
        
        main_layout.addWidget(self.title_label)
        main_layout.addWidget(self.info_label)

        # 2. Таблица для отображения автомобилей (Read)
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["ID", "Госномер", "Категория"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        main_layout.addWidget(self.table)

        # 3. Форма для ввода данных (Create / Update)
        form_layout = QHBoxLayout()

        self.plate_input = QLineEdit()
        self.plate_input.setPlaceholderText("Госномер (например, 777XYZ02)")

        self.category_combo = QComboBox()
        self.category_combo.addItems(["легковой", "грузовой", "спецтранспорт"])

        form_layout.addWidget(QLabel("Госномер:"))
        form_layout.addWidget(self.plate_input)
        form_layout.addWidget(QLabel("Категория:"))
        form_layout.addWidget(self.category_combo)

        main_layout.addLayout(form_layout)

        # 4. Панель кнопок управления (CRUD)
        btn_layout = QHBoxLayout()

        self.btn_refresh = QPushButton("🔄 Обновить данные")
        self.btn_add = QPushButton("➕ Добавить авто")
        self.btn_edit = QPushButton("✏️ Изменить категорию")
        self.btn_delete = QPushButton("❌ Удалить авто")

        # Стилизация кнопок
        self.btn_add.setStyleSheet("background-color: #28a745; color: white; font-weight: bold;")
        self.btn_delete.setStyleSheet("background-color: #dc3545; color: white; font-weight: bold;")
        self.btn_edit.setStyleSheet("background-color: #ffc107; color: black; font-weight: bold;")

        btn_layout.addWidget(self.btn_refresh)
        btn_layout.addWidget(self.btn_add)
        btn_layout.addWidget(self.btn_edit)
        btn_layout.addWidget(self.btn_delete)

        main_layout.addLayout(btn_layout)

        self.setLayout(main_layout)

        # 5. Привязка функций к кнопкам
        self.btn_refresh.clicked.connect(self.load_data_to_table)
        self.btn_add.clicked.connect(self.add_vehicle)
        self.btn_edit.clicked.connect(self.edit_vehicle)
        self.btn_delete.clicked.connect(self.delete_vehicle)

    # --- РАБОТА С JSON И ЛОГИКА (CRUD) ---

    def read_json(self):
        if not os.path.exists(FILE_NAME):
            QMessageBox.critical(self, "Ошибка", f"Файл {FILE_NAME} не найден!")
            return None
        try:
            with open(FILE_NAME, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось прочитать JSON: {e}")
            return None

    def save_json(self, data):
        try:
            with open(FILE_NAME, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить данные: {e}")

    def load_data_to_table(self):
        """Чтение данных (Read) и заполнение таблицы."""
        data = self.read_json()
        if data is None:
            return

        # Обновляем инфо
        parking_info = data.get("parking", {})
        self.title_label.setText(f"🚗 {parking_info.get('name', 'Парковка')}")
        self.info_label.setText(
            f"Адрес: {parking_info.get('address', '-')} | "
            f"Всего мест: {parking_info.get('totalPlaces', 0)}"
        )

        # Заполняем таблицу
        vehicles = data.get("vehicles", [])
        self.table.setRowCount(len(vehicles))

        for row, veh in enumerate(vehicles):
            self.table.setItem(row, 0, QTableWidgetItem(str(veh.get("id"))))
            self.table.setItem(row, 1, QTableWidgetItem(str(veh.get("licensePlate"))))
            self.table.setItem(row, 2, QTableWidgetItem(str(veh.get("category"))))

    def add_vehicle(self):
        """Добавление автомобиля (Create)."""
        plate = self.plate_input.text().strip()
        category = self.category_combo.currentText()

        if not plate:
            QMessageBox.warning(self, "Предупреждение", "Введите госномер автомобиля!")
            return

        data = self.read_json()
        if data is None:
            return

        # Генерация нового ID
        vehicles = data.get("vehicles", [])
        new_id = max([v["id"] for v in vehicles], default=0) + 1

        new_vehicle = {
            "id": new_id,
            "licensePlate": plate,
            "category": category
        }

        vehicles.append(new_vehicle)
        self.save_json(data)

        self.plate_input.clear()
        self.load_data_to_table()
        QMessageBox.information(self, "Успех", f"Автомобиль {plate} успешно добавлен!")

    def edit_vehicle(self):
        """Редактирование категории выбранного авто (Update)."""
        selected_row = self.table.currentRow()
        if selected_row == -1:
            QMessageBox.warning(self, "Предупреждение", "Выберите автомобиль из таблицы!")
            return

        vehicle_id = int(self.table.item(selected_row, 0).text())
        new_category = self.category_combo.currentText()

        data = self.read_json()
        if data is None:
            return

        for veh in data.get("vehicles", []):
            if veh["id"] == vehicle_id:
                veh["category"] = new_category
                break

        self.save_json(data)
        self.load_data_to_table()
        QMessageBox.information(self, "Успех", f"Категория авто ID={vehicle_id} изменена на '{new_category}'!")

    def delete_vehicle(self):
        """Удаление автомобиля (Delete) с проверкой активных сессий."""
        selected_row = self.table.currentRow()
        if selected_row == -1:
            QMessageBox.warning(self, "Предупреждение", "Выберите автомобиль для удаления!")
            return

        vehicle_id = int(self.table.item(selected_row, 0).text())

        data = self.read_json()
        if data is None:
            return

        # Проверка целостности: нельзя удалить авто с активной сессией
        active_session = any(
            session["vehicleId"] == vehicle_id and session["exitTime"] is None
            for session in data.get("sessions", [])
        )

        if active_session:
            QMessageBox.critical(
                self, "Ошибка удаления",
                f"Нельзя удалить автомобиль ID={vehicle_id}: у него есть незавершенная парковочная сессия!"
            )
            return

        # Подтверждение удаления через QMessageBox
        reply = QMessageBox.question(
            self, "Подтверждение",
            f"Вы уверены, что хотите удалить автомобиль ID={vehicle_id}?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            data["vehicles"] = [v for v in data.get("vehicles", []) if v["id"] != vehicle_id]
            self.save_json(data)
            self.load_data_to_table()
            QMessageBox.information(self, "Успех", "Автомобиль успешно удален!")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ParkingApp()
    window.show()
    sys.exit(app.exec_())