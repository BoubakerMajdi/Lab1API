import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLabel, QLineEdit,
    QPushButton, QTextEdit, QMessageBox
)
from sqlalchemy.orm import Session
from models import SessionLocal, Product


class InventoryGUI(QWidget):
    def __init__(self):
        super().__init__()
        self.session: Session = SessionLocal()
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Monolithic Inventory - DataMart")
        layout = QVBoxLayout()

        # Inputs
        self.lbl_id = QLabel("Product ID:")
        self.input_id = QLineEdit()
        self.lbl_name = QLabel("Name:")
        self.input_name = QLineEdit()
        self.lbl_qty = QLabel("Quantity:")
        self.input_qty = QLineEdit()
        self.lbl_price = QLabel("Price:")
        self.input_price = QLineEdit()

        layout.addWidget(self.lbl_id)
        layout.addWidget(self.input_id)
        layout.addWidget(self.lbl_name)
        layout.addWidget(self.input_name)
        layout.addWidget(self.lbl_qty)
        layout.addWidget(self.input_qty)
        layout.addWidget(self.lbl_price)
        layout.addWidget(self.input_price)

        # Buttons
        btn_create = QPushButton("Create")
        btn_read = QPushButton("Show All Products")
        btn_update = QPushButton("Update")
        btn_delete = QPushButton("Delete")

        btn_create.clicked.connect(self.create_product)
        btn_read.clicked.connect(self.show_all)
        btn_update.clicked.connect(self.update_product)
        btn_delete.clicked.connect(self.delete_product)

        layout.addWidget(btn_create)
        layout.addWidget(btn_read)
        layout.addWidget(btn_update)
        layout.addWidget(btn_delete)

        self.result_area = QTextEdit()
        self.result_area.setReadOnly(True)
        layout.addWidget(QLabel("Result / Products:"))
        layout.addWidget(self.result_area)

        self.setLayout(layout)

    def validate(self, quantity: str, price: str, id_str: str = None):
        try:
            q = int(quantity)
            p = float(price)
            if q < 0 or p < 0:
                raise ValueError("Quantity and price must be non-negative.")
            if id_str:
                int(id_str)
        except ValueError as e:
            QMessageBox.warning(self, "Validation Error", str(e))
            return False
        return True

    def create_product(self):
        id_text = self.input_id.text().strip()
        name = self.input_name.text().strip()
        qty = self.input_qty.text().strip()
        price = self.input_price.text().strip()

        if not all([id_text, name, qty, price]):
            QMessageBox.warning(self, "Error", "All fields are required.")
            return

        if not self.validate(qty, price, id_text):
            return

        try:
            product = Product(
                id=int(id_text),
                name=name,
                quantity=int(qty),
                price=float(price)
            )
            self.session.add(product)
            self.session.commit()
            QMessageBox.information(self, "Success", "Product created.")
            self.clear_inputs()
        except Exception as e:
            self.session.rollback()
            QMessageBox.critical(self, "Database Error", str(e))

    def show_all(self):
        products = self.session.query(Product).all()
        if not products:
            self.result_area.setText("No products found.")
            return

        text = ""
        for p in products:
            text += f"ID: {p.id} | {p.name} | Qty: {p.quantity} | Price: {p.price:.2f}\n"
        self.result_area.setText(text)

    def update_product(self):
        id_text = self.input_id.text().strip()
        if not id_text:
            QMessageBox.warning(self, "Error", "Product ID is required.")
            return

        product = self.session.query(Product).filter(Product.id == int(id_text)).first()
        if not product:
            QMessageBox.warning(self, "Not Found", "Product not found.")
            return

        name = self.input_name.text().strip()
        qty = self.input_qty.text().strip()
        price = self.input_price.text().strip()

        if name:
            product.name = name
        if qty:
            if not self.validate(qty, "0"):
                return
            product.quantity = int(qty)
        if price:
            if not self.validate("0", price):
                return
            product.price = float(price)

        try:
            self.session.commit()
            QMessageBox.information(self, "Success", "Product updated.")
            self.clear_inputs()
        except Exception as e:
            self.session.rollback()
            QMessageBox.critical(self, "Error", str(e))

    def delete_product(self):
        id_text = self.input_id.text().strip()
        if not id_text:
            QMessageBox.warning(self, "Error", "Product ID is required.")
            return

        product = self.session.query(Product).filter(Product.id == int(id_text)).first()
        if not product:
            QMessageBox.warning(self, "Not Found", "Product not found.")
            return

        try:
            self.session.delete(product)
            self.session.commit()
            QMessageBox.information(self, "Success", "Product deleted.")
            self.clear_inputs()
        except Exception as e:
            self.session.rollback()
            QMessageBox.critical(self, "Error", str(e))

    def clear_inputs(self):
        self.input_id.clear()
        self.input_name.clear()
        self.input_qty.clear()
        self.input_price.clear()

    def closeEvent(self, event):
        self.session.close()
        super().closeEvent(event)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = InventoryGUI()
    window.show()
    sys.exit(app.exec_())