from PySide6.QtWidgets import(QFrame, QWidget, QVBoxLayout, QLabel, QPushButton, 
                               QGridLayout, QFileDialog,QLineEdit,QScrollArea,QHBoxLayout)
from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QSizePolicy
from pathlib import Path
import os

class Buscador(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Buscador")
        self.layout = QGridLayout()
        self.settings = QSettings("MiEmpresa", "MiAplicacion")

        self.entry_buscador = QLineEdit()
        self.btn_buscar = QPushButton("Buscar")
        self.btn_buscar.clicked.connect(self.buscar_exp)

        self.scroll_busqueda = QScrollArea()
        self.scroll_busqueda.setWidgetResizable(True)

        self.frame_busqueda = QFrame()
        self.layout_frame_busqueda = QGridLayout(self.frame_busqueda)
        self.scroll_busqueda.setWidget(self.frame_busqueda)

        self.scroll_historial = QScrollArea()
        self.scroll_historial.setWidgetResizable(True)

        self.frame_historial= QFrame()
        self.frame_historial.setMaximumWidth(150)
        self.layout_frame_historial = QGridLayout(self.frame_historial)
        self.scroll_historial.setMaximumWidth(150)
        self.scroll_historial.setWidget(self.frame_historial)

        self.btn_ruta = QPushButton("Cambiar ruta")
        self.btn_ruta.clicked.connect(self.cambiar_ruta_exp)
        self.layout_frame_historial.addWidget(self.btn_ruta,0,0)

        self.layout.addWidget(self.entry_buscador,0,0)
        self.layout.addWidget(self.btn_buscar,0,1)

        self.layout.addWidget(self.scroll_busqueda,1,0,2,2)
        self.layout.addWidget(self.scroll_historial,0,3,3,1)
        self.setLayout(self.layout)

        self.expedientes = []
        self.frames = {}

        self.generar_array_exp()

    def generar_array_exp(self):
        self.ruta_exp = self.settings.value("expedientes", defaultValue=".", type=str)
        self.array_exp=[]
        self.array_resultado=[]

        for archivo in os.listdir(self.ruta_exp):
            ruta_carpeta = os.path.join(self.ruta_exp ,archivo )
            if os.path.isdir(ruta_carpeta):
                self.array_exp.append(ruta_carpeta)
        self.array_resultado=self.array_exp
        self.generar_botones()

    def generar_botones(self):
        while self.layout_frame_busqueda.count():
            item = self.layout_frame_busqueda.takeAt(0)
            widget = item.widget()
            if widget:
                widget.setParent(None)

        self.expedientes.clear()
        self.frames.clear()

        fila = 0
        for i, ruta in enumerate(self.array_resultado):
            ruta_exp = Path(ruta)
            ruta_exp_name = ruta_exp.name

            # Botón principal
            btn_exp = QPushButton(ruta_exp_name)
            btn_exp.clicked.connect(lambda checked, index=i: self.toggle_frame(index))
            self.expedientes.append(btn_exp)
            self.layout_frame_busqueda.addWidget(btn_exp, fila, 0)
            fila += 1

            # Frame contenedor
            frame = QFrame()
            frame.setFrameShape(QFrame.StyledPanel)
            frame.setStyleSheet("background-color: lightgray;")
            frame_layout = QVBoxLayout(frame)

            frame_layout.addWidget(QLabel(f"Contenido del {ruta_exp_name}"))

            # Buscador interno
            layout_buscador = QHBoxLayout()
            entry_filtro = QLineEdit()
            btn_filtrar = QPushButton("Filtrar")
            layout_buscador.addWidget(entry_filtro)
            layout_buscador.addWidget(btn_filtrar)
            frame_layout.addLayout(layout_buscador)

            # Contenedor de archivos con scroll opcional
            contenedor_archivos = QWidget()
            layout_archivos = QVBoxLayout(contenedor_archivos)
            layout_archivos.setContentsMargins(0, 0, 0, 0)
            layout_archivos.setSpacing(5)

            EXTENSIONES_VALIDAS = {".pdf", ".doc", ".docx", ".jpg", ".jpeg", ".png"}
            archivos_validos = list(Path(ruta).rglob("*"))
            archivos_validos = [a for a in archivos_validos if a.is_file() and a.suffix.lower() in EXTENSIONES_VALIDAS]

            botones_archivos = []
            for archivo in archivos_validos:
                btn_archivo = QPushButton(archivo.name)
                btn_archivo.setToolTip(str(archivo))
                layout_archivos.addWidget(btn_archivo)
                botones_archivos.append((archivo.name.lower(), btn_archivo))

            if not botones_archivos:
                layout_archivos.addWidget(QLabel("No hay archivos válidos"))

            layout_archivos.addStretch(0)

            # Agrega contenedor con tamaño controlado
            contenedor_archivos.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Maximum)
            frame_layout.addWidget(contenedor_archivos)

            # Función de filtro
            def crear_filtro(entry, botones):
                def aplicar():
                    texto = entry.text().lower()
                    for nombre, boton in botones:
                        boton.setVisible(texto in nombre)
                return aplicar

            btn_filtrar.clicked.connect(crear_filtro(entry_filtro, botones_archivos))

            frame.setVisible(False)
            self.frames[i] = frame
            self.layout_frame_busqueda.addWidget(frame, fila, 0)
            fila += 1

    def toggle_frame(self, index):
        for i, frame in self.frames.items():
            if i == index:
                # Mostrar solo si está oculto
                frame.setVisible(not frame.isVisible())
            else:
                frame.setVisible(False)

    def insertar_frame(self,index):
        if index in self.frames:
            frame=self.frames[index]
            frame.setVisible(not frame.isVisible())
        else:
            frame=QFrame()
            frame.setFrameShape(QFrame.StyledPanel)
            frame.setStyleSheet("background-color: lightgray;")
            frame_layout = QGridLayout()
            frame_layout.addWidget(QLabel(f"Contenido del {self.array_resultado[index]}"))
            frame.setLayout(frame_layout)

            self.frames[index] = frame
        self.generar_botones()

    def _es_frame_existente(self, widget):
        # Verifica si el widget está entre los frames activos
        return widget in self.frames.values()

    def cambiar_ruta_exp(self):
        ultima_ruta = self.settings.value("expedientes", defaultValue=".", type=str)
        self.carpeta = QFileDialog.getExistingDirectory(
            self,
            "Selecciona una carpeta",
            ultima_ruta,
            QFileDialog.ShowDirsOnly | QFileDialog.DontResolveSymlinks
        )
        if self.carpeta:
            carpeta=Path(self.carpeta)
            self.settings.setValue("expedientes", str(carpeta))
        self.generar_array_exp()
    
    def buscar_exp(self):
        busqueda=self.entry_buscador.text().lower()
        self.array_resultado=[]
        for i, ruta_exp in enumerate(self.array_exp):
            ruta_exp=Path(ruta_exp)
            nom_ruta_exp=ruta_exp.name
            print(ruta_exp)
            if busqueda in nom_ruta_exp.lower():
                self.array_resultado.append(ruta_exp)
        self.generar_botones()