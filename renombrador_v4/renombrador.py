from PySide6.QtWidgets import (QFrame, QWidget, QVBoxLayout, QLabel, QPushButton, 
                               QGridLayout, QFileDialog, QScrollArea, QComboBox,
                               QDialog, QHBoxLayout, QMessageBox,QCheckBox,
                               QMenu,QLineEdit)
from PySide6.QtGui import QPixmap, QImage
from PySide6.QtCore import Qt
from PySide6.QtCore import QSettings
from PySide6.QtGui import QImageReader
from PySide6.QtWidgets import QSizePolicy

from pathlib import Path
import os
import fitz 
import re

class Renombrador(QWidget):
    def __init__(self):
        super().__init__()
        
        # Configuración para guardar valores persistentes como la última ruta usada
        self.settings = QSettings("MiEmpresa", "MiAplicacion")

        # Diccionario para rastrear el estado de los checkboxes (marcados o no)
        self.estado_checkboxes = {}
        self.ultima_etapa = 1  # Etapa inicial por defecto

        # Layout principal
        self.layout = QGridLayout()

        # Botón para cargar archivos
        self.btn_cargar = QPushButton("Cargar")
        self.btn_cargar.clicked.connect(self.cargar_archivos)

        # Etiqueta para mostrar la ruta seleccionada
        self.lbl_ruta = QLabel("Ruta aun no cargada")

        # Botón para guardar cambios (inicialmente desactivado)
        self.btn_guardar = QPushButton("Guardar Cambios")
        self.btn_guardar.setDisabled(True)
        self.btn_guardar.clicked.connect(self.guardar_archivos)

        # Botón para generar PDF consolidado
        self.btn_consolidado = QPushButton("Crear Expediente Unico")
        self.btn_consolidado.clicked.connect(self.fusionar_archivos)

        # Botón para generar PDF para notificación
        self.btn_consolidado_especial = QPushButton("Crear Consolidado para Notificacion")
        self.btn_consolidado_especial.clicked.connect(self.fusionar_archivos_especial)

        # Scroll para visualizar los archivos principales
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.frame_archivo = QFrame()
        self.layout_frame = QGridLayout(self.frame_archivo)
        self.scroll_area.setWidget(self.frame_archivo)

        # Scroll lateral para los semáforos (indicadores)
        self.frame_semaforo = QFrame()
        self.frame_semaforo.setMaximumWidth(150)
        self.layout_semaforo = QGridLayout(self.frame_semaforo)

        # Scroll lateral derecho para el consolidado de notificaciones
        self.scroll_area2 = QScrollArea()
        self.scroll_area2.setWidgetResizable(True)
        self.scroll_area2.setMaximumWidth(150)
        self.frame_lista = QFrame()
        self.layout_lista = QGridLayout(self.frame_lista)
        lbl_consolidado = QLabel("Consolidado para \nNotificacion:")
        self.layout_lista.addWidget(lbl_consolidado, 0, 0)
        self.scroll_area2.setWidget(self.frame_lista)

        # Desactivar botones de consolidado hasta que se cargue una ruta válida
        self.btn_consolidado.setDisabled(True)
        self.btn_consolidado_especial.setDisabled(True)

        # Mensajes adicionales
        lbl_alert = QLabel("Recuerda siempre guardar tus cambios antes de compilar")
        self.lbl_contador = QLabel("??")
        self.btn_back = QPushButton("atras")
        self.btn_back.clicked.connect(self.regresar)

        # Botón para abrir ventana de división de PDFs
        self.btn_descompilar = QPushButton("Dividir PDF")
        self.btn_descompilar.clicked.connect(self.ventana_descompilar)

        # Agregar widgets al layout principal
        self.layout.addWidget(self.btn_cargar, 0, 0)
        self.layout.addWidget(self.lbl_ruta, 0, 1)
        self.layout.addWidget(self.btn_guardar, 0, 2)
        self.layout.addWidget(lbl_alert, 3, 0, 1, 3)
        self.layout.addWidget(self.btn_consolidado, 4, 0)
        self.layout.addWidget(self.btn_consolidado_especial, 4, 1)
        self.layout.addWidget(self.scroll_area, 1, 0, 2, 2)
        self.layout.addWidget(self.frame_semaforo, 1, 2)
        self.layout.addWidget(self.scroll_area2, 2, 2)
        self.layout.addWidget(self.lbl_contador, 5, 0, 1, 2)
        self.layout.addWidget(self.btn_back, 5, 2)
        self.layout.addWidget(self.btn_descompilar, 4, 2)

        self.setLayout(self.layout)

        # Estilos CSS personalizados (rojo/blanco)
        self.setStyleSheet("""
        QWidget {
            background-color: #ffffff;
            font-family: Arial;
            font-size: 14px;
            color: #660000;
        }
        QPushButton {
            background-color: #cc0000;
            color: white;
            border: 1px solid #990000;
            padding: 6px;
            border-radius: 4px;
        }
        QPushButton:disabled {
            background-color: #f2aaaa;
            color: #ffffff;
            border: 1px solid #cc6666;
        }
        QPushButton:hover {
            background-color: #e60000;
        }
        QLabel {
            color: #660000;
        }
        QScrollArea {
            background-color: #fffafa;
            border: 1px solid #ffcccc;
        }
        QFrame {
            background-color: #fffafa;
            border: none;
        }
    """)

    def ventana_descompilar(self):
        # Abre ventana modal para dividir PDF
        ventana = VentanaDescompiladora()
        ventana.exec()

    def regresar(self):
        # Vuelve al menú principal
        from main import MenuWindow
        self.close()
        self.ventana = MenuWindow()
        self.ventana.show()

    def cargar_archivos(self):
        # Selecciona carpeta de trabajo y procesa archivos
        ultima_ruta = self.settings.value("ultima_ruta", defaultValue=".", type=str)
        self.ruta_archivo = QFileDialog.getExistingDirectory(
            self,
            "Seleccionar carpeta",
            ultima_ruta
        )
        if self.ruta_archivo:
            carpeta = Path(self.ruta_archivo).parent
            self.settings.setValue("ultima_ruta", str(carpeta))
            self.lbl_ruta.setText(self.ruta_archivo)
            self.generar_array_archivador()
            self.generar_lista()
            self.contador_archivos()
            self.detecta_todo()
        else:
            self.lbl_ruta.setText("Error al seleccionar ruta")

    def generar_array_archivador(self):
        # Busca y clasifica los archivos válidos en la carpeta seleccionada
        extensiones_validas = {'.pdf', '.doc', '.docx', '.jpg',
                               '.jpeg', '.png', '.gif', '.bmp',
                               '.tiff', '.webp', 'jiff'}
        nombres_a_excluir = ['consolidado', 'consolidado_para_notificacion']
        self.archivos_encontrados = {}
        self.archivos_carpeta = {}
        self.archivos_secundarios = {}
        self.archivos_especiales = []

        for archivo in os.listdir(self.ruta_archivo):
            _, extension = os.path.splitext(archivo)
            nombre_archivo = archivo.lower()
            ruta_carpeta = os.path.join(self.ruta_archivo, archivo)
            if (extension.lower() in extensiones_validas and
                not any(palabra in nombre_archivo for palabra in nombres_a_excluir)):
                archivo_adaptado = self.buscador(archivo)
                self.archivos_encontrados[archivo_adaptado] = archivo
            elif os.path.isdir(ruta_carpeta):
                self.generar_array_carpetas(ruta_carpeta)

    def generar_array_carpetas(self, ruta_carpeta):
        # Busca archivos válidos dentro de subcarpetas
        sub_ruta = Path(ruta_carpeta)
        EXTENSIONES_VALIDAS = {".pdf", ".doc", ".docx", ".jpg", ".jpeg",
                               ".png", ".gif", ".bmp", ".tiff", ".webp"}
        i = 0
        for ruta in sub_ruta.rglob("*"):
            if ruta.is_file() and ruta.suffix.lower() in EXTENSIONES_VALIDAS:
                self.archivos_secundarios[ruta] = ruta
                i += 1
        self.archivos_carpeta[str(Path(ruta_carpeta).resolve())] = i

    def buscador(self, archivo):
        # Clasifica los archivos según patrones en su nombre
        archivo_final = archivo
        if len(archivo) < 3 or not archivo[0].isdigit() or archivo[1] != '-' or not archivo[2].isdigit():
            caso2_1 = ["ficha-campo", "fichacampo", "fc "]
            patron2_1 = r"|".join(caso2_1)

            caso2_2 = ["Informe_tecnico_multidiciplinario", "itm ", "Informe tecnico multidiciplinario"]
            patron2_2 = r"|".join(caso2_2)

            caso2_3 = ["Informe_medico_multidiciplinario", "imm ", "Informe medico multidiciplinario"]
            patron2_3 = r"|".join(caso2_3)

            caso3_1 = ["informe_legal", "il  ", "informe legal"]
            patron3_1 = r"|".join(caso3_1)

            caso3_2 = ["resolucion_directorial", " rd ", "resolucion directorial"]
            patron3_2 = r"|".join(caso3_2)

            caso8_1 = ["Expediente ", "exp ", " exp."]
            patron8_1 = r"|".join(caso8_1)

            # Aplicar clasificación
            if re.search(patron2_1, archivo_final, re.IGNORECASE):
                archivo_final = "2-1 " + archivo
            elif re.search(patron2_2, archivo, re.IGNORECASE):
                archivo_final = "2-2 " + archivo
            elif re.search(patron2_3, archivo, re.IGNORECASE):
                archivo_final = "2-3 " + archivo
            elif re.search(patron3_1, archivo, re.IGNORECASE):
                archivo_final = "3-1 " + archivo
            elif re.search(patron3_2, archivo, re.IGNORECASE):
                archivo_final = "3-2 " + archivo
            elif re.search(patron8_1, archivo, re.IGNORECASE):
                archivo_final = "8-1 " + archivo

        return archivo_final
    
    def generar_lista(self):
        # Activa el botón "Guardar Cambios"
        self.btn_guardar.setDisabled(False)
        self.indices = []

        print(self.ultima_etapa)  # Imprime la última etapa usada (para debug)

        i = 0

        # Guarda el estado actual de los checkboxes antes de limpiar la vista
        for i in range(self.layout_frame.count()):
            item = self.layout_frame.itemAt(i)
            widget = item.widget()
            if isinstance(widget, QCheckBox):
                archivo = widget.property("archivo")
                if archivo:
                    self.estado_checkboxes[archivo] = widget.isChecked()

        # Elimina todos los widgets actuales del layout para recargar la lista
        while self.layout_frame.count():
            widget = self.layout_frame.takeAt(0).widget()
            if widget is not None:
                widget.setParent(None)

        # Ordena alfabéticamente los archivos encontrados
        archivo_ordenados = {clave: self.archivos_encontrados[clave] for clave in sorted(self.archivos_encontrados)}
        self.archivos_encontrados = archivo_ordenados

        if self.archivos_encontrados:
            for archivo in self.archivos_encontrados:
                # Evita mostrar archivos Word que empiecen con '3'
                if not (archivo.lower().endswith(('.doc', '.docx')) and archivo.startswith('3')):

                    # Checkbox para incluir el archivo en el consolidado
                    checkbox = QCheckBox("Añadir")
                    checkbox.setProperty("archivo", archivo)
                    checkbox.setChecked(self.estado_checkboxes.get(archivo, False))
                    checkbox.setMaximumWidth(80)
                    checkbox.stateChanged.connect(lambda state, archivo=archivo, var=checkbox: self.apartar(archivo, var))

                    # Determina si el archivo está correctamente indexado (ej: "2-1 algo.pdf")
                    if re.match(r"^\d+-\d+", archivo):
                        lbl_check = QLabel("☑")  # Ícono visual de verificación
                        self.indices.append(int(archivo[0]))
                        lbl_check.setStyleSheet("QLabel { color: green; }")
                    else:
                        lbl_check = QLabel("☒")  # Ícono visual de advertencia
                        lbl_check.setStyleSheet("QLabel { color: red; }")
                        checkbox.setDisabled(True)  # Desactiva el checkbox si no tiene índice válido

                    lbl_check.setMaximumWidth(20)

                    # Recorta el nombre del archivo si es muy largo
                    max_caracteres = 50
                    nombre_recortado = archivo
                    if len(nombre_recortado) > max_caracteres:
                        nombre_recortado = nombre_recortado[:max_caracteres - 3] + "..."

                    # ComboBox para seleccionar etapa del documento
                    combo = QComboBox()
                    for e in range(1, 9):
                        combo.addItem(str(e))
                    combo.addItem("Eliminar")
                    combo.setMaximumWidth(80)

                    # Se crea el QLabel o QPushButton según tipo de archivo
                    if archivo.lower().endswith(('doc', 'docx')):
                        lbl_archivo = QLabel(nombre_recortado)
                        lbl_archivo.setToolTip(archivo)
                        combo.setCurrentIndex(2)
                        checkbox.setDisabled(True)

                    elif archivo.lower().endswith(('.jpeg', '.png', '.webp')):
                        # Botón con menú contextual para imágenes
                        lbl_archivo = QPushButton(nombre_recortado)
                        menu = QMenu()
                        opcion1 = menu.addAction("Visualizar")
                        opcion1.triggered.connect(lambda _, archivo=archivo: self.archivoImg(archivo))
                        opcion2 = menu.addAction("Usar Etapa anterior")
                        opcion2.triggered.connect(lambda _, archivo=archivo, combo=combo: self.redireccion(archivo, combo))
                        lbl_archivo.clicked.connect(lambda _, menu=menu, boton=lbl_archivo: self.mostrar_menu(menu, boton))
                        lbl_archivo.setToolTip(archivo)

                    else:
                        # Botón con menú contextual para PDF u otros
                        menu = QMenu()
                        opcion1 = menu.addAction("Visualizar")
                        opcion1.triggered.connect(lambda _, archivo=archivo: self.archivoPdf(archivo))
                        opcion2 = menu.addAction("Usar Etapa anterior")
                        opcion2.triggered.connect(lambda _, archivo=archivo, combo=combo: self.redireccion(archivo, combo))
                        lbl_archivo = QPushButton(nombre_recortado)
                        lbl_archivo.clicked.connect(lambda _, menu=menu, boton=lbl_archivo: self.mostrar_menu(menu, boton))
                        lbl_archivo.setToolTip(archivo)

                    # Asigna automáticamente el índice correcto en el combo si el nombre empieza con "x-y"
                    if archivo[0].isdigit() or archivo[1] == '-' or archivo[2].isdigit():
                        index = int(archivo[0]) - 1
                        combo.setCurrentIndex(index if 0 <= index < 8 else 0)

                    # Botón que aplica el índice seleccionado en el combo
                    btn_cambiar = QPushButton("Aceptar")
                    btn_cambiar.clicked.connect(lambda _, combo=combo, archivo=archivo: self.cambiar_indice(combo, archivo))
                    btn_cambiar.setMaximumWidth(70)

                    # Añade los widgets a la interfaz
                    self.layout_frame.addWidget(lbl_check, i, 0)
                    self.layout_frame.addWidget(lbl_archivo, i, 1)
                    self.layout_frame.addWidget(combo, i, 2)
                    self.layout_frame.addWidget(btn_cambiar, i, 3)
                    self.layout_frame.addWidget(checkbox, i, 4)
                    i += 1

            # Muestra archivos secundarios si existen
            self.archi_secundarios(i)
            # Muestra semáforo u otra validación
            self.semaforo()

    def mostrar_menu(self, menu, boton):
        # Posiciona y muestra el menú contextual en el botón
        menu.exec(boton.mapToGlobal(boton.rect().bottomLeft()))

    def redireccion(self, archivo, combo):
        # Asigna la etapa anterior automáticamente
        ultima_etapa = self.ultima_etapa - 1
        combo.setCurrentIndex(ultima_etapa)
        self.cambiar_indice(combo, archivo)

    def contador_archivos(self):
        # Cuenta tipos de archivos principales y secundarios

        pdf_archi = word_archi = img_archi = 0
        pdf_sec = word_sec = img_sec = 0

        ext_pdf = {'.pdf'}
        ext_word = {'.doc', '.docx'}
        ext_img = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff'}

        cant_archi = len(self.archivos_encontrados)
        cant_archi_sec = len(self.archivos_secundarios)

        # Conteo de archivos principales
        for archivo in self.archivos_encontrados:
            ruta = Path(archivo)
            ext = ruta.suffix.lower()
            if ext in ext_pdf:
                pdf_archi += 1
            elif ext in ext_word:
                word_archi += 1
            elif ext in ext_img:
                img_archi += 1

        # Conteo de archivos en subcarpetas
        for archi_sec in self.archivos_secundarios:
            ruta = Path(archi_sec)
            ext = ruta.suffix.lower()
            if ext in ext_pdf:
                pdf_sec += 1
            elif ext in ext_word:
                word_sec += 1
            elif ext in ext_img:
                img_sec += 1

        # Actualiza la etiqueta de conteo
        self.lbl_contador.setText(
            f"Archivos Principales: {cant_archi} PDF: {pdf_archi} WORDs: {word_archi} IMGs: {img_archi}\n"
            f"Archivos subCarpetas: {cant_archi_sec} PDF: {pdf_sec} WORDs: {word_sec} IMGs: {img_sec}"
        )

    def archi_secundarios(self, i):
        # Agrega archivos dentro de subcarpetas a la interfaz
        if self.archivos_secundarios and self.archivos_carpeta:
            indice = 0
            for carpeta, num_archi in self.archivos_carpeta.items():
                carpeta = Path(carpeta)

                # Nombre de la subcarpeta
                lbl_subtitle = QLabel(carpeta.name)
                self.layout_frame.addWidget(lbl_subtitle, i, 1)

                # Combo y botón de acción para todos los archivos de esa carpeta
                combo = QComboBox()
                for e in range(1, 9):
                    combo.addItem(str(e))
                combo.addItem("Eliminar")
                combo.setMaximumWidth(80)
                self.layout_frame.addWidget(combo, i, 2)

                btn_cambiar = QPushButton("Aceptar")
                btn_cambiar.clicked.connect(lambda _, combo=combo, archivo=carpeta: self.cambiar_indice_carpeta(combo, archivo))
                self.layout_frame.addWidget(btn_cambiar, i, 3)
                i += 1

                # Lista individual de archivos dentro de la subcarpeta
                for a in range(int(num_archi)):
                    lbl_check = QLabel("☑")
                    lbl_check.setStyleSheet("QLabel { color: green; }")
                    self.layout_frame.addWidget(lbl_check, i, 0)

                    ruta = list(self.archivos_secundarios.keys())[indice]
                    indice += 1
                    sub_ruta = Path(ruta)
                    name = sub_ruta.name
                    lbl_secudario = QLabel(name)
                    self.layout_frame.addWidget(lbl_secudario, i, 1, 1, 3)
                    i += 1
    
    def cambiar_indice_carpeta(self, combo, archivo):
        """
        Cambia el índice de etapa de una carpeta según la opción seleccionada en un QComboBox.

        Parámetros:
        - combo: QComboBox que contiene la etapa seleccionada.
        - archivo: Ruta de la carpeta a modificar.

        Este método renombra la carpeta para que tenga el índice de etapa correspondiente (por ejemplo: "3-NombreCarpeta")
        y luego actualiza la estructura interna `archivos_carpeta` y `archivos_secundarios` con los nuevos nombres.
        """
        etapa = combo.currentText()
        archivo = Path(archivo).resolve()
        carpeta_original = archivo
        carpeta_madre = archivo.parent
        carpeta_nombre = archivo.name

        # Verificar si la etapa es distinta de "Eliminar"
        if etapa != "Eliminar":
            if carpeta_nombre[0].isdigit() and carpeta_nombre[1] == "-":
                if carpeta_nombre[0] == etapa:
                    carpeta_nueva = carpeta_original
                else:
                    archivo_original_recortado = carpeta_nombre[2:]
                    carpeta_recortada = f"{etapa}-{archivo_original_recortado}"
                    carpeta_nueva = os.path.join(carpeta_madre, carpeta_recortada)
            else:
                carpeta_recortada = f"{etapa}-{carpeta_nombre}"
                carpeta_nueva = os.path.join(carpeta_madre, carpeta_recortada)
        else:
            # Si se elige "Eliminar", recorta el prefijo si lo tiene
            if carpeta_nombre[0].isdigit() and carpeta_nombre[1] == "-":
                archivo_original_recortado = carpeta_nombre[2:]
                carpeta_recortada = f"{etapa}-{archivo_original_recortado}"
                carpeta_nueva = os.path.join(carpeta_madre, carpeta_recortada)
            else:
                carpeta_nueva = carpeta_original

        carpeta_nueva = str(Path(carpeta_nueva).resolve())
        carpeta_original = str(Path(carpeta_original).resolve())

        # Renombrar la carpeta
        os.rename(carpeta_original, carpeta_nueva)
        self.archivos_carpeta[carpeta_nueva] = self.archivos_carpeta.pop(carpeta_original)

        # Reinicializar estructuras
        EXTENSIONES_VALIDAS = {".pdf", ".doc", ".docx", ".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".webp"}
        self.archivos_secundarios = {}
        self.archivos_carpeta = {}

        # Recorrer las carpetas y actualizar rutas internas
        for archivo in os.listdir(self.ruta_archivo):
            e = 0
            ruta_carpeta = os.path.join(self.ruta_archivo, archivo)

            if os.path.isdir(ruta_carpeta):
                sub_ruta = Path(ruta_carpeta)
                i = 1
                for ruta in sub_ruta.rglob("*"):
                    if ruta.is_file() and ruta.suffix.lower() in EXTENSIONES_VALIDAS:
                        nom_carpeta = sub_ruta.name
                        ruta_parent = ruta.parent
                        etapa = nom_carpeta[0]
                        nom_ruta = ruta.name

                        # Normalizar nombres de archivo
                        if nom_carpeta[0].isdigit() and nom_carpeta[1] == "-":
                            if nom_ruta[0].isdigit() and nom_ruta[1] == "-" and nom_ruta[2].isdigit():
                                if nom_ruta[0] != etapa:
                                    nom_ruta_recorte = nom_ruta[4:]
                                    new_nom_ruta = f"{etapa}-{i}-{nom_ruta_recorte}"
                                else:
                                    new_nom_ruta = nom_ruta
                            else:
                                new_nom_ruta = f"{etapa}-{i}-{nom_ruta}"
                        else:
                            if nom_ruta[0].isdigit() and nom_ruta[1] == "-" and nom_ruta[2].isdigit():
                                new_nom_ruta = nom_ruta[4:]
                            else:
                                new_nom_ruta = nom_ruta

                        i += 1
                        e += 1
                        new_ruta = os.path.join(ruta_parent, new_nom_ruta)
                        self.archivos_secundarios[new_ruta] = ruta

                self.archivos_carpeta[str(Path(ruta_carpeta).resolve())] = e

        self.generar_lista()

    def semaforo(self):
        """
        Genera visualmente un semáforo de etapas para indicar cuáles etapas están presentes
        en los nombres de las carpetas cargadas. Si una etapa está presente, el color cambia a verde.
        """
        # Limpiar widgets anteriores del layout
        while self.layout_semaforo.count():
            widget = self.layout_semaforo.takeAt(0).widget()
            if widget is not None:
                widget.setParent(None)

        # Detectar las etapas presentes
        for car in self.archivos_carpeta:
            car = Path(car)
            nom_car = car.name
            if nom_car[0].isdigit() and nom_car[1] == "-":
                self.indices.append(int(nom_car[0]))

        lbl_etapa = QLabel("Etapas")
        self.layout_semaforo.addWidget(lbl_etapa, 0, 0, 1, 2)

        # Crear etiquetas por etapa
        etiquetas = []
        for e in range(1, 9):
            lbl_nom_etp = QLabel(f"Etapa:{e}")
            self.layout_semaforo.addWidget(lbl_nom_etp, e, 0)

            lbl_etp = QLabel("false")
            lbl_etp.setStyleSheet("QLabel { color: red; background-color: red; }")
            self.layout_semaforo.addWidget(lbl_etp, e, 1)
            etiquetas.append(lbl_etp)

        # Colorear en verde las etapas presentes
        for indice in self.indices:
            if 1 <= indice <= 8:
                etiquetas[indice - 1].setStyleSheet("QLabel { color: green; background-color: green; }")

    def cambiar_indice(self, combo, archivo):
        """
        Cambia el índice de etapa en un archivo específico (no carpeta),
        ajustando su nombre con un nuevo prefijo basado en la etapa seleccionada.

        Parámetros:
        - combo: QComboBox con la etapa seleccionada.
        - archivo: nombre del archivo a modificar.
        """
        etapa = combo.currentText()
        orden_etapa = 1
        archivo_original = archivo

        if etapa != "Eliminar":
            self.ultima_etapa = int(etapa)

            # Determinar el número de orden de la etapa para renombrado
            for nom_archivo in self.archivos_encontrados.keys():
                if nom_archivo[0].isdigit():
                    if int(nom_archivo[0]) == int(etapa):
                        orden_etapa += 1

            if archivo_original[0].isdigit():
                archivo_original = archivo_original.strip()
                if archivo_original[0] == etapa:
                    nuevo_nombre = archivo_original
                else:
                    archivo_original_recortado = archivo_original[4:]
                    nuevo_nombre = f"{etapa}-{orden_etapa} {archivo_original_recortado}"
                    self.retornador(archivo)
            else:
                nuevo_nombre = f"{etapa}-{orden_etapa} {archivo_original}"
        else:
            # Eliminar prefijo si ya tiene formato tipo "3-1 Archivo.pdf"
            if archivo[0].isdigit() and archivo[2].isdigit() and archivo[1] == "-":
                nuevo_nombre = archivo_original[4:]
                self.retornador(archivo)
            else:
                print("no se puede recortar")
                nuevo_nombre = archivo

        # Actualizar el diccionario con el nuevo nombre
        self.archivos_encontrados[nuevo_nombre] = self.archivos_encontrados.pop(archivo)
        self.generar_lista()

    # Reorganiza los nombres de los archivos cuando uno ha sido eliminado
    def retornador(self, archivo):
        archivo_cambiado = archivo.strip()

        # Validación del formato: debe empezar con "x-y " donde x e y son dígitos
        if len(archivo_cambiado) < 3 or not archivo_cambiado[0].isdigit() or archivo_cambiado[1] != '-' or not archivo_cambiado[2].isdigit():
            print(f"Formato incorrecto en el archivo {archivo_cambiado}")
            return

        try:
            etapa = int(archivo_cambiado[0])         # Extrae la etapa
            num_archivo = int(archivo_cambiado[2])   # Extrae el número del archivo
        except ValueError:
            print(f"Error al convertir el nombre del archivo a números: {archivo_cambiado}")
            return

        cambios = []  # Lista de tuplas con (nombre_actual, nombre_nuevo)
        nuevos_nombres = set(self.archivos_encontrados.keys())  # Conjunto de nombres actuales

        # Recorre todos los archivos encontrados
        for archivo_existente in list(self.archivos_encontrados.keys()):
            if len(archivo_existente) < 3 or not archivo_existente[0].isdigit() or archivo_existente[1] != '-' or not archivo_existente[2].isdigit():
                print(f"Formato incorrecto en el archivo {archivo_existente}")
                continue

            try:
                # Verifica si pertenece a la misma etapa y su número es mayor
                if (
                    int(archivo_existente[0]) == etapa and
                    archivo_existente[1] == "-" and
                    int(archivo_existente[2]) > num_archivo
                ):
                    archivo_recortado = archivo_existente[4:]  # Quita "x-y " del inicio
                    etapa_recortado = archivo_existente[0]
                    num_archivo_recortado = str(int(archivo_existente[2]) - 1)  # Decrementa el número

                    nuevo_nombre = f"{etapa_recortado}-{num_archivo_recortado} {archivo_recortado}"

                    # Evita conflictos por nombres duplicados
                    if nuevo_nombre in nuevos_nombres:
                        print(f"⚠️ Conflicto: '{archivo_existente}' no se puede renombrar a '{nuevo_nombre}' (ya existe o será creado).")
                        continue

                    cambios.append((archivo_existente, nuevo_nombre))
                    nuevos_nombres.discard(archivo_existente)
                    nuevos_nombres.add(nuevo_nombre)

            except Exception as e:
                print(f"Error al procesar el archivo {archivo_existente}: {e}")

        # Aplica los cambios de renombre
        for original, nuevo in cambios:
            self.archivos_encontrados[nuevo] = self.archivos_encontrados.pop(original)

    # Abre una ventana para visualizar un archivo PDF
    def archivoPdf(self, archivo):
        rutaS = self.ruta_archivo
        nomArchivo = self.archivos_encontrados[archivo]
        rutaPDF = os.path.join(rutaS, nomArchivo)

        self.ventanaPDF = VisualizadorPDF(rutaPDF, self)
        self.ventanaPDF.exec()

    # Abre una ventana para visualizar una imagen
    def archivoImg(self, archivo):
        rutaS = self.ruta_archivo
        nomArchivo = self.archivos_encontrados[archivo]
        rutaImg = os.path.join(rutaS, nomArchivo)

        self.ventanaPDF = ventanaImagen(rutaImg, self)
        self.ventanaPDF.exec()

    # Guarda los cambios hechos a los nombres de los archivos
    def guardar_archivos(self):
        if self.archivos_encontrados:
            for clave, valor in self.archivos_encontrados.items():
                if clave != valor:  # Si el nombre ha cambiado
                    rutaPdf = self.ruta_archivo
                    ruta_actual = os.path.join(rutaPdf, valor)
                    ruta_nueva = os.path.join(rutaPdf, clave)

                    try:
                        os.rename(ruta_actual, ruta_nueva)
                    except FileNotFoundError:
                        print(f"Error: El archivo '{valor}' no existe.")

            # Renombra archivos secundarios, actualiza lista y detecta nuevamente
            self.renombrar_archivos_secundarios()
            self.generar_array_archivador()
            self.detecta_todo()
            print("Cambios Finalizados")

    # Renombra los archivos que están dentro de subcarpetas
    def renombrar_archivos_secundarios(self):
        if self.archivos_secundarios and self.archivos_carpeta:
            indice = 0
            for carpeta, num_archi in self.archivos_carpeta.items():
                carpeta = Path(carpeta)
                for a in range(int(num_archi)):
                    new_ruta = list(self.archivos_secundarios.keys())[indice]
                    ruta = self.archivos_secundarios[new_ruta]
                    print(new_ruta)
                    print(ruta)
                    indice += 1
                    new_ruta = Path(new_ruta)
                    ruta = Path(ruta)
                    try:
                        ruta.rename(new_ruta)
                    except Exception as e:
                        print(f"Error al renombrar archivo: {e}")
                        return

    # Fusiona archivos PDF e imágenes en un solo PDF con índice
    def fusionar_archivos(self):
        if not self.archivos_encontrados:
            return

        pdf_salida = fitz.open()
        indice = []
        pagina_actual = 2  # La página 1 será para el índice
        formatos_imagen = [f".{fmt.data().decode().lower()}" for fmt in QImageReader.supportedImageFormats()]
        array_expediente = []

        # Agrega archivos válidos (no etapa 7 ni 8)
        for archivo in self.archivos_encontrados.values():
            if not ((archivo[0] == '7' or archivo[0] == '8') and archivo[1] == '-'):
                rutaPDF = os.path.join(self.ruta_archivo, archivo)
                array_expediente.append(rutaPDF)
            else:
                print("No permitido")

        # Agrega rutas de archivos secundarios
        for ruta in self.archivos_secundarios:
            sub_ruta = Path(ruta)
            array_expediente.append(sub_ruta)

        # Procesa cada archivo: si es PDF lo inserta, si es imagen la convierte
        for archivo in array_expediente:
            ruta = Path(archivo)
            name = ruta.name

            if name.endswith('.pdf'):
                pdf = fitz.open(ruta)
                total_paginas = len(pdf)
                indice.append(f"{name} ......... pág. {pagina_actual}")
                pdf_salida.insert_pdf(pdf)
                pagina_actual += total_paginas
                pdf.close()

            elif any(name.lower().endswith(ext) for ext in formatos_imagen):
                print("imagen")
                img_doc = fitz.open()
                img_rect = fitz.Rect(0, 0, 595, 842)  # Tamaño A4
                img_page = img_doc.new_page(width=img_rect.width, height=img_rect.height)
                img_page.insert_image(img_rect, filename=ruta)

                indice.append(f"{name} ......... pág. {pagina_actual}")
                pdf_salida.insert_pdf(img_doc)
                pagina_actual += 1
                img_doc.close()

        # Crea una página de índice al principio
        indice_texto = "ÍNDICE\n\n" + "\n".join(indice)
        pagina_indice = pdf_salida.new_page(pno=0)
        pagina_indice.insert_text((72, 72), indice_texto, fontsize=12, fontname="helv")

        # Guarda el archivo fusionado
        ruta_salida = os.path.join(self.ruta_archivo, "Consolidado.pdf")
        pdf_salida.save(ruta_salida)
        pdf_salida.close()

        # Muestra mensaje de éxito
        QMessageBox.information(self, "Completado", "PDFs e imágenes fusionados con índice.")

    def apartar(self, archivo, checkbox):
        i = 1  # Contador para numerar los archivos especiales

        # Si el checkbox está marcado, añade el archivo a la lista especial si aún no está
        if checkbox.isChecked():
            if archivo not in self.archivos_especiales:
                self.archivos_especiales.append(archivo)
        else:
            # Si se desmarca el checkbox y el archivo estaba en la lista, lo elimina
            if archivo in self.archivos_especiales:
                self.archivos_especiales.remove(archivo)

        # Limpia todos los widgets actuales del layout (para evitar duplicados visuales)
        while self.layout_lista.count():
            item = self.layout_lista.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.setParent(None)
                widget.deleteLater()  # Elimina completamente el widget de memoria

        # Añade una etiqueta fija al inicio del layout como título
        lbl_consolidado = QLabel("Consolidado para \nNotificaciones:")
        self.layout_lista.addWidget(lbl_consolidado, 0, 0)

        # Añade al layout una etiqueta por cada archivo especial seleccionado
        for archivo in self.archivos_especiales:
            lbl_archivo = QLabel(f"{i}. {archivo}")
            self.layout_lista.addWidget(lbl_archivo, i, 0)
            i += 1

        # Fuerza que el layout se actualice visualmente
        self.layout_lista.update()
            
    def fusionar_archivos_especial(self):
        # Verifica si hay archivos especiales seleccionados
        if not self.archivos_especiales:
            return

        pdf_salida = fitz.open()  # Documento PDF de salida
        indice = []  # Lista para crear el índice de páginas
        pagina_actual = 1  # Comienza desde la página 1 (la 0 será el índice)
        
        # Lista de formatos de imagen compatibles
        formatos_imagen = [f".{fmt.data().decode().lower()}" for fmt in QImageReader.supportedImageFormats()]

        # Itera sobre todos los archivos especiales seleccionados
        for archivo in self.archivos_especiales:
            rutaPDF = os.path.join(self.ruta_archivo, archivo)

            if archivo.endswith('.pdf'):
                # Si es PDF, lo abre e inserta sus páginas
                pdf = fitz.open(rutaPDF)
                total_paginas = len(pdf)
                indice.append(f"{archivo} ......... pág. {pagina_actual + 1}")
                pdf_salida.insert_pdf(pdf)
                pagina_actual += total_paginas
                pdf.close()

            elif any(archivo.lower().endswith(ext) for ext in formatos_imagen):
                # Si es una imagen compatible, la inserta como una página
                print("imagen")
                img_doc = fitz.open()
                img_rect = fitz.Rect(0, 0, 595, 842)  # Tamaño A4
                img_page = img_doc.new_page(width=img_rect.width, height=img_rect.height)
                img_page.insert_image(img_rect, filename=rutaPDF)

                indice.append(f"{archivo} ......... pág. {pagina_actual + 1}")
                pdf_salida.insert_pdf(img_doc)
                pagina_actual += 1
                img_doc.close()

        # Crea una nueva página al inicio con el índice de contenido
        indice_texto = "ÍNDICE\n\n" + "\n".join(indice)
        pagina_indice = pdf_salida.new_page(pno=0)  # Inserta la página como primera
        pagina_indice.insert_text((72, 72), indice_texto, fontsize=12, fontname="helv")

        # Guarda el archivo de salida con un nombre especial
        ruta_salida = os.path.join(self.ruta_archivo, "Consolidado_para_Notificacion.pdf")
        pdf_salida.save(ruta_salida)
        pdf_salida.close()

        # Informa al usuario que el proceso terminó
        QMessageBox.information(self, "Completado", "PDFs e imágenes fusionados con índice.")

    def detecta_todo(self):
        # Verifica si todos los archivos tienen formato válido (ej: "1-2 ...") o son los PDF de consolidado
        if all(
            (archivo[0].isdigit() and archivo[2].isdigit() and archivo[1] == "-")
            or archivo == "consolidado.pdf"
            or archivo == "Consolidado_para_Notificacion.pdf"
            for archivo in self.archivos_encontrados.values()
        ):
            # Habilita los botones si todos los archivos son válidos
            self.btn_consolidado.setDisabled(False)
            self.btn_consolidado_especial.setDisabled(False)
        else:
            # Deshabilita los botones si hay archivos mal formateados
            self.btn_consolidado.setDisabled(True)
            self.btn_consolidado_especial.setDisabled(True)

class VentanaDescompiladora(QDialog):
    def __init__(self):
        super().__init__()
        
        # Configuración general
        self.settings = QSettings("MiEmpresa", "MiAplicacion")
        self.setWindowTitle("Herramienta descompiladora")
        self.layout = QGridLayout()
        
        # Variables de estado
        self.archivo_pdf = ""
        self.doc = None
        self.pagina_actual = 0
        self.total_paginas = 0
        self.pdf_crear = {}          # Diccionario para guardar los PDF a crear
        self.filas_despdf = []       # Lista de elementos descompilados

        # Mostrar última ruta usada como etiqueta
        ultima_ruta = self.settings.value("ultima_ruta", defaultValue=".", type=str)
        if ultima_ruta:
            ultima_ruta = Path(ultima_ruta)
            ultima_ruta_nom = ultima_ruta.name
        else:
            ultima_ruta_nom = "Sin ruta"
        self.ruta_objetivo = QLabel(ultima_ruta_nom)

        # Botón para cerrar la ventana
        self.btn_atras = QPushButton("Atrás")
        self.btn_atras.clicked.connect(self.close)

        # Botón para cargar archivo PDF
        self.btn_cargar = QPushButton("Cargar")
        self.btn_cargar.clicked.connect(self.cargar_archivo)

        # Frame principal del visor PDF
        self.frame_pdf = QFrame()
        self.layout_frame_pdf = QGridLayout(self.frame_pdf)

        # Controles de navegación
        self.btn_down = QPushButton("<<")
        self.btn_down.clicked.connect(self.pagina_anterior)

        self.lbl_indice = QLabel("0/0")  # Muestra la página actual

        self.btn_up = QPushButton(">>")
        self.btn_up.clicked.connect(self.pagina_siguiente)

        self.zoom_factor = 0.5  # Nivel inicial de zoom (75%)

        # Botones para zoom
        self.btn_zoom_in = QPushButton("+")
        self.btn_zoom_in.setToolTip("Acercar")
        self.btn_zoom_in.clicked.connect(self.zoom_in)

        self.btn_zoom_out = QPushButton("-")
        self.btn_zoom_out.setToolTip("Alejar")
        self.btn_zoom_out.clicked.connect(self.zoom_out)

        # Etiqueta para mostrar la imagen de la página del PDF
        self.lbl_pdf = QLabel()
        self.lbl_pdf.setAlignment(Qt.AlignCenter)
        self.lbl_pdf.setStyleSheet("background-color: white")
        self.lbl_pdf.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        # Área con scroll para el PDF
        self.scroll_pdf = QScrollArea()
        self.scroll_pdf.setWidgetResizable(True)
        self.scroll_pdf.setWidget(self.lbl_pdf)
        self.scroll_pdf.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.scroll_pdf.setMinimumHeight(400)
        self.scroll_pdf.setMinimumWidth(400)

        # Añadir widgets al layout del visor PDF
        self.layout_frame_pdf.addWidget(self.scroll_pdf, 1, 0, 1, 3)
        self.layout_frame_pdf.addWidget(self.btn_down, 0, 0)
        self.layout_frame_pdf.addWidget(self.lbl_indice, 0, 1)
        self.layout_frame_pdf.addWidget(self.btn_up, 0, 2)
        self.layout_frame_pdf.addWidget(self.btn_zoom_out, 2, 0)
        self.layout_frame_pdf.addWidget(self.btn_zoom_in, 2, 2)

        # Entrada para nombre de carpeta
        self.nom_carp = QLabel("Nom.Carpeta")
        self.entry_carpNom = QLineEdit()

        # Etiqueta y botón para seleccionar ruta de destino
        self.ruta_objetivo = QLabel(ultima_ruta_nom)
        self.btn_rutaObj = QPushButton("Ruta Objetivo")
        self.btn_rutaObj.clicked.connect(self.cargar_rutaObj)

        # Área con scroll para los elementos descompilados
        self.scroll_area_despdf = QScrollArea()
        self.scroll_area_despdf.setWidgetResizable(True)

        self.frame_despdf = QFrame()
        self.layout_frame_despdf = QGridLayout(self.frame_despdf)
        self.scroll_area_despdf.setWidget(self.frame_despdf)

        # Botón para guardar archivos descompilados
        self.btn_guardar = QPushButton("Guardar archivos")
        self.btn_guardar.clicked.connect(self.guardar_archivos)

        # Añadir widgets al layout general
        self.layout.setRowStretch(1, 4)
        self.layout.setRowStretch(2, 1)
        self.layout.setRowStretch(3, 1)
        self.layout.addWidget(self.btn_atras, 0, 0)
        self.layout.addWidget(self.btn_cargar, 0, 1)
        self.layout.addWidget(self.frame_pdf, 1, 0, 3, 2)
        self.layout.addWidget(self.nom_carp, 0, 2)
        self.layout.addWidget(self.entry_carpNom, 0, 3)
        self.layout.addWidget(self.ruta_objetivo, 1, 2)
        self.layout.addWidget(self.btn_rutaObj, 1, 3)
        self.layout.addWidget(self.scroll_area_despdf, 2, 2, 1, 2)
        self.layout.addWidget(self.btn_guardar, 3, 2, 1, 2)

        self.setLayout(self.layout)

        # Estilo CSS rojo y blanco
        self.setStyleSheet("""
        QWidget {
            background-color: #ffffff;
            font-family: Arial;
            font-size: 14px;
            color: #660000;
        }
        QPushButton {
            background-color: #cc0000;
            color: white;
            border: 1px solid #990000;
            padding: 5px;
            border-radius: 4px;
        }
        QPushButton:hover {
            background-color: #e60000;
        }
        QPushButton:disabled {
            background-color: #f2aaaa;
            color: #ffffff;
            border: 1px solid #cc6666;
        }
        QLabel {
            color: #660000;
            font-weight: bold;
        }
        QLineEdit {
            background-color: #fffafa;
            border: 1px solid #ffcccc;
            padding: 4px;
            border-radius: 3px;
            color: #660000;
        }
        QScrollArea {
            background-color: #fffafa;
            border: 1px solid #ffcccc;
        }
        QFrame {
            background-color: #fffafa;
            border: none;
        }
        """)

    def cargar_archivo(self):
        """Abre un diálogo para seleccionar un archivo PDF y lo carga."""
        ultima_ruta = self.settings.value("ultima_ruta", defaultValue=".", type=str)
        self.archivo_pdf, _ = QFileDialog.getOpenFileName(
            self,
            "Seleccionar archivo PDF",
            ultima_ruta,
            "Archivos PDF (*.pdf)"
        )
        if self.archivo_pdf:
            self.settings.setValue("ultima_ruta", str(Path(self.archivo_pdf).parent))
            self.cargar_pdf()
            self.cargar_descompilador()
        else:
            print("Error al cargar archivo")

    def cargar_pdf(self):
        """Carga el documento PDF y muestra la primera página."""
        self.doc = fitz.open(self.archivo_pdf)
        self.total_paginas = self.doc.page_count
        self.pagina_actual = 0
        self.mostrar_pagina(self.pagina_actual)

    def mostrar_pagina(self, numero_pagina):
        """Muestra una página específica del PDF con el zoom actual."""
        if not self.doc or numero_pagina < 0 or numero_pagina >= self.total_paginas:
            return

        pagina = self.doc.load_page(numero_pagina)
        zoom_matrix = fitz.Matrix(self.zoom_factor * 1.5, self.zoom_factor * 1.5)
        pix = pagina.get_pixmap(matrix=zoom_matrix)

        if pix.alpha:
            img = QImage(pix.samples, pix.width, pix.height, pix.stride, QImage.Format_RGBA8888)
        else:
            img = QImage(pix.samples, pix.width, pix.height, pix.stride, QImage.Format_RGB888)

        pixmap = QPixmap.fromImage(img)
        self.lbl_pdf.setPixmap(pixmap)
        self.lbl_pdf.resize(pixmap.size())
        self.lbl_indice.setText(f"{numero_pagina + 1}/{self.total_paginas}")

    def pagina_siguiente(self):
        """Avanza una página en el visor PDF."""
        if self.pagina_actual < self.total_paginas - 1:
            self.pagina_actual += 1
            self.mostrar_pagina(self.pagina_actual)

    def pagina_anterior(self):
        """Retrocede una página en el visor PDF."""
        if self.pagina_actual > 0:
            self.pagina_actual -= 1
            self.mostrar_pagina(self.pagina_actual)

    def zoom_in(self):
        """Aumenta el nivel de zoom."""
        if self.zoom_factor < 5.0:
            self.zoom_factor += 0.25
            self.mostrar_pagina(self.pagina_actual)

    def zoom_out(self):
        """Disminuye el nivel de zoom."""
        if self.zoom_factor > 0.25:
            self.zoom_factor -= 0.25
            self.mostrar_pagina(self.pagina_actual)
    
    def cargar_descompilador(self):
        # Limpiar todos los widgets anteriores del layout dinámico
        while self.layout_frame_despdf.count():
            item = self.layout_frame_despdf.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.setParent(None)
                widget.deleteLater()

        i = 0
        cant_pag_actuales = 1  # Página inicial para el primer archivo a crear

        # Mostrar cantidad total de páginas del PDF cargado
        lbl_Cant_hojas = QLabel(f"Cantidad de Hojas: {self.total_paginas}")
        self.layout_frame_despdf.addWidget(lbl_Cant_hojas, i, 0)
        i += 1

        # Si no hay entradas en pdf_crear, imprimir advertencia
        if not self.pdf_crear:
            print("0")
        else:
            # Crear visualización para cada archivo a generar
            for nom_pdf, numeroPaginas in self.pdf_crear.items():
                lbl_pdf = QLabel(nom_pdf)
                lbl_firstpag = QLabel(f"{cant_pag_actuales} /")  # Página inicial
                ultima_pag = cant_pag_actuales + numeroPaginas - 1
                lbl_lastpag = QLabel(f"{ultima_pag}")  # Página final
                btn_editar = QPushButton("✎")  # Botón para editar nombre
                btn_editar.setFixedWidth(30)
                btn_editar.setToolTip("Editar nombre")

                # Conectar evento de edición con la función correspondiente
                btn_editar.clicked.connect(lambda _, fila=i, nombre=nom_pdf, label=lbl_pdf: self.editar_nombre_pdf(fila, nombre, label))

                # Añadir los widgets a la grilla
                self.layout_frame_despdf.addWidget(lbl_pdf, i, 0)
                self.layout_frame_despdf.addWidget(lbl_firstpag, i, 1)
                self.layout_frame_despdf.addWidget(lbl_lastpag, i, 2)
                self.layout_frame_despdf.addWidget(btn_editar, i, 3)

                # Actualizar página inicial para el próximo archivo
                cant_pag_actuales = ultima_pag + 1
                i += 1

        # Botones para añadir o quitar segmentos
        self.btn_añadir = QPushButton("Añadir")
        self.btn_añadir.clicked.connect(lambda _, fila=i: self.añadir_pdf(fila))

        self.btn_quitar = QPushButton("Quitar")
        self.btn_quitar.clicked.connect(self.quitar_ultima_fila)

        # Añadir botones al layout
        i += 1
        self.layout_frame_despdf.addWidget(self.btn_añadir, i, 0)
        self.layout_frame_despdf.addWidget(self.btn_quitar, i, 1, 1, 3)

        self.cant_pag = cant_pag_actuales  # Página siguiente disponible

        # Desactivar botón si no hay más páginas disponibles
        if self.cant_pag > self.total_paginas:
            self.btn_añadir.setDisabled(True)
        else:
            self.btn_añadir.setEnabled(True)


    def añadir_pdf(self, i):
        # Si ya hay una fila activa para añadir, no crear otra
        if self.filas_despdf:
            return

        # Entrada para el nombre del nuevo archivo
        entry_nom = QLineEdit()
        lbl_firstpag = QLabel(f"{self.cant_pag} /")  # Página inicial

        # ComboBox para elegir la última página del nuevo archivo
        combo = QComboBox()
        numeros = list(range(self.cant_pag, self.total_paginas + 1))
        for numero in numeros:
            combo.addItem(str(numero))

        # Botón para guardar el nuevo archivo
        btn_guardar = QPushButton("Guardar")
        btn_guardar.clicked.connect(lambda: self.guardar_pdf(entry_nom, combo))

        # Añadir widgets al layout
        self.layout_frame_despdf.addWidget(entry_nom, i, 0)
        self.layout_frame_despdf.addWidget(lbl_firstpag, i, 1)
        self.layout_frame_despdf.addWidget(combo, i, 2)
        self.layout_frame_despdf.addWidget(btn_guardar, i, 3)

        # Guardar referencia a la fila para poder eliminarla si es necesario
        self.filas_despdf.append([entry_nom, lbl_firstpag, combo, btn_guardar])
        self.btn_añadir.setDisabled(True)  # Desactivar para evitar múltiples adiciones simultáneas


    def quitar_ultima_fila(self):
        # Si hay una fila activa, eliminarla del layout y de la lista
        if self.filas_despdf:
            ultima_fila = self.filas_despdf.pop()
            for widget in ultima_fila:
                widget.setParent(None)
                widget.deleteLater()
            self.btn_añadir.setEnabled(True)  # Habilitar nuevamente el botón añadir


    def guardar_pdf(self, entry_nom, combo):
        # Validar nombre del archivo
        nom = entry_nom.text()
        if not nom.strip():
            print("Nombre vacío")
            return

        # Validar selección de página
        try:
            cantPag = int(combo.currentText())
        except ValueError:
            print("Valor no válido")
            return

        # Calcular cantidad de páginas para ese archivo
        cantidad_paginas = (cantPag - self.cant_pag) + 1
        self.pdf_crear[nom] = cantidad_paginas
        print(self.pdf_crear)

        # Limpiar la fila agregada
        if self.filas_despdf:
            ultima_fila = self.filas_despdf.pop()
            for widget in ultima_fila:
                widget.setParent(None)
                widget.deleteLater()
            self.btn_añadir.setEnabled(True)

        # Recargar la interfaz para reflejar el cambio
        self.cargar_descompilador()

        # Desactivar el botón si no hay más páginas disponibles
        if self.cant_pag > self.total_paginas:
            self.btn_añadir.setDisabled(True)


    def guardar_archivos(self):
        # Verificar que hay un PDF cargado
        if not self.doc:
            print("No hay PDF cargado.")
            return

        # Obtener ruta de destino desde los ajustes guardados
        ruta_base = self.settings.value("ultima_ruta", defaultValue=".", type=str)
        ruta_destino = Path(ruta_base)

        if not ruta_destino.exists():
            print("Ruta de destino no válida.")
            return

        # Obtener nombre de carpeta desde el campo de entrada
        nombre_carpeta = self.entry_carpNom.text().strip()
        if not nombre_carpeta:
            nombre_carpeta = "nueva carpeta"

        # Crear carpeta destino si no existe
        ruta_carpeta_final = ruta_destino / nombre_carpeta
        ruta_carpeta_final.mkdir(parents=True, exist_ok=True)

        # Exportar cada fragmento como un nuevo PDF
        pagina_inicio = 0
        contador_archivos = 0
        for nombre_pdf, cantidad_paginas in self.pdf_crear.items():
            nuevo_doc = fitz.open()
            for i in range(cantidad_paginas):
                pagina = self.doc.load_page(pagina_inicio + i)
                nuevo_doc.insert_pdf(self.doc, from_page=pagina.number, to_page=pagina.number)

            nombre_archivo = f"{nombre_pdf}.pdf"
            ruta_archivo = ruta_carpeta_final / nombre_archivo
            nuevo_doc.save(str(ruta_archivo))
            nuevo_doc.close()

            print(f"Guardado en: {ruta_archivo}")
            pagina_inicio += cantidad_paginas
            contador_archivos += 1

        # Mostrar mensaje final
        msg = QMessageBox(self)
        msg.setWindowTitle("Proceso completado")
        msg.setText(f"Los {contador_archivos} archivos PDF se guardaron correctamente en:\n{ruta_destino}")
        msg.exec()


    def cargar_rutaObj(self):
        # Mostrar diálogo para seleccionar carpeta de destino
        ruta = QFileDialog.getExistingDirectory(
            self,
            "Seleccionar carpeta de destino",
            self.settings.value("ultima_ruta", ".", type=str)
        )
        if ruta:
            self.settings.setValue("ultima_ruta", ruta)
            ruta_nom = Path(ruta).name
            self.ruta_objetivo.setText(ruta_nom)


    def editar_nombre_pdf(self, fila, nombre_antiguo, label_widget):
        # Crear entrada de texto para modificar el nombre
        entry_nuevo = QLineEdit()
        entry_nuevo.setText(nombre_antiguo)

        # Botón para guardar el nuevo nombre
        btn_guardar = QPushButton("✔")
        btn_guardar.setFixedWidth(30)
        btn_guardar.setToolTip("Guardar nombre")
        btn_guardar.clicked.connect(lambda: self.guardar_nombre_editado(fila, nombre_antiguo, entry_nuevo, label_widget, btn_guardar))

        # Añadir entrada y botón al layout, ocultar el nombre actual
        self.layout_frame_despdf.addWidget(entry_nuevo, fila, 0)
        self.layout_frame_despdf.addWidget(btn_guardar, fila, 5)
        label_widget.hide()

    def guardar_nombre_editado(self, fila, nombre_antiguo, entry_nuevo, label_widget, btn_guardar):
        # Obtener nuevo nombre
        nuevo_nombre = entry_nuevo.text().strip()
        if not nuevo_nombre:
            print("Nombre vacío")
            return

        # Verificar duplicado
        if nuevo_nombre in self.pdf_crear:
            QMessageBox.warning(self, "Nombre duplicado", "Ya existe un archivo con ese nombre.")
            return

        # Reemplazar nombre en el diccionario
        self.pdf_crear[nuevo_nombre] = self.pdf_crear.pop(nombre_antiguo)

        # Actualizar visualmente
        label_widget.setText(nuevo_nombre)
        label_widget.show()
        entry_nuevo.deleteLater()
        btn_guardar.deleteLater()

# Clase para visualizar un archivo PDF con opciones de navegación y zoom
class VisualizadorPDF(QDialog):
    def __init__(self, pdfRuta, parent=None):
        super().__init__(parent)  # Inicializa la clase base QDialog
        self.setWindowTitle("Visor PDF")
        self.resize(700, 650)  # Tamaño inicial de la ventana

        self.pdfRuta = pdfRuta  # Ruta del PDF a mostrar
        self.doc = None  # Documento PDF cargado
        self.Npaginas = 0  # Número total de páginas
        self.zoom = 1.0  # Nivel de zoom inicial

        # QLabel para mostrar la imagen renderizada de la página PDF
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setStyleSheet("background-color: white;")

        # Área con scroll para visualizar la imagen del PDF
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setWidget(self.image_label)

        # Botones de navegación entre páginas
        self.btn_prev = QPushButton("Anterior")
        self.btn_next = QPushButton("Siguiente")
        self.btn_prev.clicked.connect(self.show_prev_page)
        self.btn_next.clicked.connect(self.show_next_page)

        # Botones de zoom
        self.btn_zoom_in = QPushButton("Zoom +")
        self.btn_zoom_out = QPushButton("Zoom -")
        self.btn_zoom_in.clicked.connect(self.zoom_in)
        self.btn_zoom_out.clicked.connect(self.zoom_out)

        # Layout horizontal para botones de navegación y zoom
        nav_layout = QHBoxLayout()
        nav_layout.addWidget(self.btn_prev)
        nav_layout.addWidget(self.btn_next)
        nav_layout.addWidget(self.btn_zoom_out)
        nav_layout.addWidget(self.btn_zoom_in)

        # Layout principal vertical
        layout = QVBoxLayout()
        layout.addWidget(self.scroll_area)
        layout.addLayout(nav_layout)
        self.setLayout(layout)

        # Carga inicial del documento PDF
        self.load_pdf(self.pdfRuta)

        # Estilos visuales (rojo/blanco)
        self.setStyleSheet("""
        QWidget {
            background-color: #fffafa;
            font-family: Arial;
            font-size: 14px;
            color: #660000;
        }

        QPushButton {
            background-color: #cc0000;
            color: white;
            border: 1px solid #990000;
            padding: 5px;
            border-radius: 4px;
        }

        QPushButton:hover {
            background-color: #e60000;
        }

        QPushButton:disabled {
            background-color: #f2aaaa;
            color: #ffffff;
            border: 1px solid #cc6666;
        }

        QLabel {
            background-color: white;
            border: 1px solid #ffcccc;
        }

        QScrollArea {
            background-color: #fffafa;
            border: 1px solid #ffcccc;
        }
    """)

    # Carga el documento PDF y muestra la primera página
    def load_pdf(self, path):
        self.doc = fitz.open(path)
        self.Npaginas = len(self.doc)
        self.paginaActual = 0
        self.setWindowTitle(f"{path} - {self.Npaginas} páginas")
        self.show_page(self.paginaActual)

    # Muestra una página específica del PDF
    def show_page(self, page_num):
        if self.doc:
            page = self.doc.load_page(page_num)

            # Aplica zoom mediante matriz de transformación
            mat = fitz.Matrix(self.zoom, self.zoom)
            pix = page.get_pixmap(matrix=mat)

            # Convierte la imagen en bytes y luego en QPixmap
            img_bytes = pix.tobytes("png")
            pixmap = QPixmap()
            pixmap.loadFromData(img_bytes)

            # Escala la imagen al ancho disponible y según el zoom
            ancho_disponible = self.scroll_area.viewport().width()
            ancho_objetivo = int(ancho_disponible * self.zoom)
            scaled_pixmap = pixmap.scaledToWidth(ancho_objetivo, Qt.SmoothTransformation)

            self.image_label.setPixmap(scaled_pixmap)

            # Actualiza el título y botones
            self.setWindowTitle(f"Página {page_num + 1} de {self.Npaginas} | Zoom: {self.zoom:.1f}x")
            self.actualizar_botones()

    # Muestra la página siguiente
    def show_next_page(self):
        if self.doc and self.paginaActual + 1 < self.Npaginas:
            self.paginaActual += 1
            self.show_page(self.paginaActual)

    # Muestra la página anterior
    def show_prev_page(self):
        if self.doc and self.paginaActual > 0:
            self.paginaActual -= 1
            self.show_page(self.paginaActual)

    # Aumenta el nivel de zoom y refresca la página
    def zoom_in(self):
        self.zoom += 0.2
        self.show_page(self.paginaActual)

    # Disminuye el nivel de zoom y refresca la página
    def zoom_out(self):
        if self.zoom > 0.4:
            self.zoom -= 0.2
            self.show_page(self.paginaActual)

    # Habilita o deshabilita botones según la página actual
    def actualizar_botones(self):
        self.btn_prev.setEnabled(self.paginaActual > 0)
        self.btn_next.setEnabled(self.paginaActual < self.Npaginas - 1)

    # Al cerrar la ventana, se libera el documento PDF
    def closeEvent(self, event):
        if self.doc:
            self.doc.close()
        event.accept()

    # Redibuja la página al redimensionar la ventana
    def resizeEvent(self, event):
        self.show_page(self.paginaActual)
        super().resizeEvent(event)

# Clase que muestra una imagen en una nueva ventana
class ventanaImagen(QWidget):
    def __init__(self, ruta_imagen):
        super().__init__()  # Llama al constructor de la clase base QWidget
        self.setWindowTitle("Imagen")  # Establece el título de la ventana

        layout = QVBoxLayout()  # Crea un layout vertical para organizar los widgets

        imagen = QLabel()  # Crea un QLabel que contendrá la imagen
        pixmap = QPixmap(ruta_imagen)  # Carga la imagen desde la ruta proporcionada
        imagen.setPixmap(pixmap)  # Asigna el pixmap al QLabel
        imagen.setScaledContents(True)  # Escala el contenido para ajustarse al tamaño del QLabel

        layout.addWidget(imagen)  # Agrega el QLabel con la imagen al layout
        self.setLayout(layout)  # Establece el layout como el layout principal del widget

        self.resize(pixmap.width(), pixmap.height())  # Ajusta el tamaño de la ventana al tamaño original de la imagen
