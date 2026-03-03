# Importaciones necesarias de PySide6 para construir la interfaz gráfica
from PySide6.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout,
    QMessageBox, QHBoxLayout
)
from PySide6.QtCore import Qt
import sys

# Importación de módulos personalizados
from renombrador import Renombrador
from regularizador import Regularizador
from buscador import Buscador

# Clase que representa la ventana de inicio de sesión
class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Inicio de Sesión")  # Título de la ventana
        self.setFixedSize(300, 200)  # Tamaño fijo de la ventana

        # Widgets para ingresar usuario y contraseña
        self.label_user = QLabel("Usuario:")
        self.input_user = QLineEdit()

        self.label_pass = QLabel("Contraseña:")
        self.input_pass = QLineEdit()
        self.input_pass.setEchoMode(QLineEdit.Password)  # Oculta el texto al escribir

        # Botón de inicio de sesión
        self.btn_login = QPushButton("Iniciar sesión")
        self.btn_login.clicked.connect(self.verificar_credenciales)  # Conexión al método de validación

        # Layout vertical para organizar los widgets
        layout = QVBoxLayout()
        layout.addWidget(self.label_user)
        layout.addWidget(self.input_user)
        layout.addWidget(self.label_pass)
        layout.addWidget(self.input_pass)
        layout.addWidget(self.btn_login)
        self.setLayout(layout)

        # Estilo CSS con paleta blanco/rojo
        self.setStyleSheet("""
            QWidget {
                background-color: #ffffff;
                color: #b71c1c;
                font-family: Segoe UI;
                font-size: 14px;
            }
            QLineEdit {
                background-color: #ffffff;
                color: #b71c1c;
                border: 1px solid #d32f2f;
                border-radius: 5px;
                padding: 5px;
            }
            QPushButton {
                background-color: #d32f2f;
                color: white;
                border-radius: 5px;
                padding: 8px;
            }
            QPushButton:hover {
                background-color: #b71c1c;
            }
            QLabel {
                margin-top: 5px;
            }
        """)

    # Verifica las credenciales del usuario
    def verificar_credenciales(self):
        usuario = self.input_user.text()
        contraseña = self.input_pass.text()

        # En este caso solo se permite el acceso si ambos campos están vacíos
        if usuario == "" and contraseña == "":
            self.abrir_menu()
        else:
            # Muestra un mensaje de advertencia si los datos no son correctos
            QMessageBox.warning(self, "Error", "Usuario o contraseña incorrectos.")

    # Abre la ventana del menú principal y cierra la ventana de login
    def abrir_menu(self):
        self.close()
        self.menu_window = MenuWindow()
        self.menu_window.show()


# Clase que representa el menú principal con tres opciones
class MenuWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Menú")
        self.setGeometry(200, 200, 300, 300)  # Posición y tamaño de la ventana

        # Layout vertical para colocar los botones
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignTop)

        # Botones para acceder a los diferentes módulos de la aplicación
        self.btn_renombrador = QPushButton("DOCUMENTAR ETAPAS\nCREAR EXPEDIENTE")
        self.btn_ordenador = QPushButton("PROYECTO CARPETA UNICA\nARCHIVO UNICO")
        self.btn_buscador = QPushButton("BUSCAR EXPEDIENTES")

        # Conexiones a métodos que abren las ventanas correspondientes
        self.btn_renombrador.clicked.connect(lambda: self.abrir_ventana(Renombrador))
        self.btn_ordenador.clicked.connect(lambda: self.abrir_ventana(Regularizador))
        self.btn_buscador.clicked.connect(lambda: self.abrir_ventana(Buscador))

        # Añade los botones al layout
        layout.addWidget(self.btn_renombrador)
        layout.addWidget(self.btn_ordenador)
        layout.addWidget(self.btn_buscador)
        layout.addStretch()  # Añade espacio adicional al final

        self.setLayout(layout)

        # Estilo CSS para los botones y la ventana
        self.setStyleSheet("""
            QWidget {
                background-color: #ffffff;
                color: #b71c1c;
                font-family: Segoe UI;
                font-size: 14px;
            }
            QPushButton {
                background-color: #d32f2f;
                color: white;
                border-radius: 8px;
                padding: 10px;
                margin: 5px;
            }
            QPushButton:hover {
                background-color: #b71c1c;
            }
        """)

    # Abre una nueva ventana de la clase proporcionada (Renombrador, Regularizador o Buscador)
    def abrir_ventana(self, ventana_clase):
        self.close()  # Cierra el menú principal
        self.ventana = ventana_clase()  # Crea una instancia de la clase seleccionada
        self.ventana.show()  # Muestra la nueva ventana


# Punto de entrada principal del programa
if __name__ == "__main__":
    app = QApplication(sys.argv)  # Crea la aplicación
    login = LoginWindow()  # Crea la ventana de login
    login.show()  # Muestra la ventana de login
    sys.exit(app.exec())  # Inicia el bucle de eventos
