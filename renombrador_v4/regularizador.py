from PySide6.QtWidgets import(QFrame, QWidget, QVBoxLayout, QLabel, QPushButton, 
                               QGridLayout, QFileDialog, QLineEdit, QComboBox,
                               QScrollArea, QMessageBox)
from openpyxl import load_workbook
from PySide6.QtCore import QSettings
import pytz
import os
import shutil
from pathlib import Path
from datetime import datetime

class Regularizador(QWidget):
    def __init__(self):
        super().__init__()

        # Guarda configuraciones persistentes de la aplicación
        self.settings = QSettings("MiEmpresa", "MiAplicacion")

        # Crea el layout principal en forma de grilla
        self.layout = QGridLayout()

        # Título principal
        self.lbl_titulo = QLabel("Generar Carpeta")

        # Botón para cargar archivo Excel
        self.btn_excel = QPushButton("Cargar Excel")
        self.btn_excel.clicked.connect(self.cargar_excel)

        # Campo para mostrar la ruta de la carpeta seleccionada
        self.entry_carpeta = QLineEdit()

        # Botón para seleccionar carpeta (deshabilitado inicialmente)
        self.btn_carpeta = QPushButton("Seleccionar carpeta")
        self.btn_carpeta.setEnabled(False)
        self.btn_carpeta.clicked.connect(self.selecciona_carpeta)

        # Botón para limpiar los datos (deshabilitado inicialmente)
        self.btn_limpiar = QPushButton("Limpiar Datos")
        self.btn_limpiar.setEnabled(False)
        self.btn_limpiar.clicked.connect(self.limpiar)

        # Área scrollable para mostrar archivos disponibles
        self.scroll_2 = QScrollArea()
        self.scroll_2.setWidgetResizable(True)

        # Frame para contener los archivos cargados
        self.frame_archivos = QFrame()
        self.layout_frame_archi = QGridLayout(self.frame_archivos)
        self.scroll_2.setWidget(self.frame_archivos)

        # Etiqueta sobre archivos disponibles
        self.lbl_archi = QLabel("Archivo Disponible")

        # Área scrollable para el formulario de ingreso de datos
        self.scroll_1 = QScrollArea()
        self.scroll_1.setWidgetResizable(True)

        # Frame que contiene el formulario de datos
        self.frame_formulario = QFrame()
        self.layout_frame = QGridLayout(self.frame_formulario)
        self.scroll_1.setWidget(self.frame_formulario)

        # Campos del formulario
        self.lbl_Ncaso = QLabel("N° de Caso")
        self.entry_Ncaso = QLineEdit()

        self.lbl_Nexp = QLabel("N° de expediente")
        self.entry_Nexp = QLineEdit()

        self.lbl_simi = QLabel("SIMI o SGD")
        self.combo_simi = QComboBox()
        self.combo_simi.addItems(["SIMI", "SGD"])

        self.lbl_dni = QLabel("Documento de identidad")
        self.entry_dni = QLineEdit()

        self.lbl_Apa = QLabel("Apellido Paterno")
        self.entry_Apa = QLineEdit()

        self.lbl_Ama = QLabel("Apellido Materno")
        self.entry_Ama = QLineEdit()

        self.lbl_Pno = QLabel("Primer Nombre")
        self.entry_Pno = QLineEdit()

        self.lbl_Sno = QLabel("Segundo Nombre")
        self.entry_Sno = QLineEdit()

        # Lista de meses en español y obtención de fecha actual
        meses_espanol = [
            "enero", "febrero", "marzo", "abril", "mayo", "junio",
            "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"
        ]
        zona_peru = pytz.timezone("America/Lima")
        ahora = datetime.now(zona_peru)
        Mact = ahora.month - 1  # índice del mes actual
        Aact = ahora.year       # año actual

        self.lbl_Aexp = QLabel("Año del Expediente")
        self.entry_Aexp = QLineEdit()
        self.entry_Aexp.setText(str(Aact))  # valor por defecto: año actual

        self.lbl_Mes = QLabel("Mes")
        self.combo_Mes = QComboBox()
        self.combo_Mes.addItems(meses_espanol)
        self.combo_Mes.setCurrentIndex(Mact)  # mes actual

        self.lbl_Nfi = QLabel("N° de Fila")
        self.entry_Nfi = QLineEdit()

        self.lbl_hoj = QLabel("Hoja")
        self.combo_hoj = QComboBox()  # probablemente se llenará dinámicamente

        # Botón para añadir nueva fila (deshabilitado inicialmente)
        self.btn_nuevo = QPushButton("Añadir Nuevo")
        self.btn_nuevo.setEnabled(False)
        self.btn_nuevo.clicked.connect(self.añadir_nuevo_fila)

        # Botón para completar datos buscando por usuario (deshabilitado inicialmente)
        self.btn_completar = QPushButton("Buscar Usuario")
        self.btn_completar.setEnabled(False)
        self.btn_completar.clicked.connect(self.buscar_fila)

        # Campos para mostrar datos de expediente y carpeta generada
        self.lbl_exp = QLabel("Expediente :")
        self.entry_exp = QLineEdit()

        self.lbl_car = QLabel("Carpeta :")
        self.entry_car = QLineEdit()

        # Botón para crear carpeta (deshabilitado inicialmente)
        self.btn_car = QPushButton("Crear Carpeta")
        self.btn_car.clicked.connect(self.crear_carpeta)
        self.btn_car.setEnabled(False)

        # Botón para ordenar archivos (deshabilitado inicialmente)
        self.btn_ord = QPushButton("Ordenar Archivos")
        self.btn_ord.clicked.connect(self.ordenar_archivo)
        self.btn_ord.setEnabled(False)

        # Botón para regresar o salir
        self.btn_back = QPushButton("atras")
        self.btn_back.clicked.connect(self.regresar)

        # Organización de los widgets dentro del layout principal
        self.layout.addWidget(self.lbl_titulo, 0, 0)
        self.layout.addWidget(self.btn_excel, 0, 1)
        self.layout.addWidget(self.entry_carpeta, 0, 2, 1, 2)
        self.layout.addWidget(self.btn_carpeta, 1, 2)
        self.layout.addWidget(self.btn_limpiar, 1, 3)

        self.layout.addWidget(self.scroll_1, 1, 0, 2, 2)
        self.layout.addWidget(self.scroll_2, 2, 2, 1, 2)

        self.layout.addWidget(self.btn_back, 3, 3)

        # Organización del formulario en su propio layout
        self.layout_frame.addWidget(self.lbl_Ncaso, 1, 0)
        self.layout_frame.addWidget(self.entry_Ncaso, 2, 0)

        self.layout_frame.addWidget(self.lbl_Nexp, 1, 1)
        self.layout_frame.addWidget(self.entry_Nexp, 2, 1)

        self.layout_frame.addWidget(self.lbl_simi, 3, 0)
        self.layout_frame.addWidget(self.combo_simi, 4, 0)

        self.layout_frame.addWidget(self.lbl_dni, 3, 1)
        self.layout_frame.addWidget(self.entry_dni, 4, 1)

        self.layout_frame.addWidget(self.lbl_Apa, 5, 0)
        self.layout_frame.addWidget(self.entry_Apa, 6, 0)

        self.layout_frame.addWidget(self.lbl_Ama, 5, 1)
        self.layout_frame.addWidget(self.entry_Ama, 6, 1)

        self.layout_frame.addWidget(self.lbl_Pno, 7, 0)
        self.layout_frame.addWidget(self.entry_Pno, 8, 0)

        self.layout_frame.addWidget(self.lbl_Sno, 7, 1)
        self.layout_frame.addWidget(self.entry_Sno, 8, 1)

        self.layout_frame.addWidget(self.lbl_Aexp, 9, 0)
        self.layout_frame.addWidget(self.entry_Aexp, 10, 0)

        self.layout_frame.addWidget(self.lbl_Mes, 9, 1)
        self.layout_frame.addWidget(self.combo_Mes, 10, 1)

        self.layout_frame.addWidget(self.lbl_Nfi, 11, 0)
        self.layout_frame.addWidget(self.entry_Nfi, 12, 0)

        self.layout_frame.addWidget(self.lbl_hoj, 11, 1)
        self.layout_frame.addWidget(self.combo_hoj, 12, 1)

        self.layout_frame.addWidget(self.btn_nuevo, 13, 0)
        self.layout_frame.addWidget(self.btn_completar, 13, 1)

        self.layout_frame.addWidget(self.lbl_exp, 14, 0)
        self.layout_frame.addWidget(self.entry_exp, 14, 1)

        self.layout_frame.addWidget(self.lbl_car, 15, 0)
        self.layout_frame.addWidget(self.entry_car, 15, 1)

        self.layout_frame.addWidget(self.btn_car, 16, 0)
        self.layout_frame.addWidget(self.btn_ord, 16, 1)

        # Se aplica el layout principal a la ventana
        self.setLayout(self.layout)

        # Estilo general en colores rojo y blanco
        self.setStyleSheet("""
            QWidget {
                background-color: #fffafa;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 14px;
                color: #660000;
            }

            QLabel {
                color: #660000;
                font-weight: bold;
            }

            QLineEdit, QComboBox {
                background-color: white;
                border: 1px solid #cc0000;
                border-radius: 4px;
                padding: 4px;
            }

            QPushButton {
                background-color: #cc0000;
                color: white;
                border: 1px solid #990000;
                border-radius: 4px;
                padding: 5px;
            }

            QPushButton:hover {
                background-color: #e60000;
            }

            QPushButton:disabled {
                background-color: #f2aaaa;
                color: #ffffff;
                border: 1px solid #cc6666;
            }

            QScrollArea {
                border: 1px solid #ffcccc;
                background-color: #fffafa;
            }

            QFrame {
                background-color: #ffffff;
                border: 1px solid #ffdddd;
                border-radius: 5px;
            }
        """)
    
    # Método que cierra la ventana actual y abre el menú principal
    def regresar(self):
        from main import MenuWindow  # Importa la clase de la ventana principal
        self.close()  # Cierra la ventana actual
        self.ventana = MenuWindow()  # Crea una instancia del menú
        self.ventana.show()  # Muestra el menú

    # Método para cargar un archivo de Excel
    def cargar_excel(self):
        # Recupera la última ruta usada desde los ajustes
        ultimo_excel = self.settings.value("ultimo_excel", defaultValue=".", type=str)
        
        # Abre un diálogo para seleccionar un archivo Excel
        self.archi_excel, _ = QFileDialog.getOpenFileName(
            self, "Seleccionar Excel", ultimo_excel, "Archivos Excel (*.xlsx)"
        )

        # Carga el archivo Excel seleccionado
        self.wb = load_workbook(self.archi_excel)
        hojas = self.wb.sheetnames  # Obtiene las hojas disponibles en el archivo
        
        self.combo_hoj.addItems(hojas)  # Llena el combo con los nombres de las hojas

        if self.archi_excel != "":
            # Guarda la carpeta del archivo en los ajustes para futuras cargas
            carpeta = Path(self.archi_excel).parent
            self.settings.setValue("ultimo_excel", str(carpeta))

            # Habilita botones dependientes del archivo Excel
            self.btn_carpeta.setEnabled(True)
            self.btn_nuevo.setEnabled(True)
            self.btn_completar.setEnabled(True)

    # Método para añadir una nueva fila al Excel cargado
    def añadir_nuevo_fila(self):
        nueva_linea = []  # Lista para almacenar los datos
        hoja = self.combo_hoj.currentText()  # Obtiene la hoja seleccionada

        # Verifica que los campos obligatorios estén llenos
        if (
            self.entry_Ncaso.text() != "" and
            self.entry_Nexp.text() != "" and
            self.entry_dni.text() != "" and
            self.entry_Apa.text() != "" and
            self.entry_Ama.text() != "" and
            self.entry_Pno.text() != ""
        ):
            # Construcción de los datos a insertar
            nueva_linea.append(self.entry_Ncaso.text())
            nueva_linea.append(self.entry_Nexp.text())
            nueva_linea.append(self.combo_simi.currentText())
            nueva_linea.append(self.entry_Apa.text())
            nueva_linea.append(self.entry_Ama.text())
            nueva_linea.append(self.entry_Pno.text())
            nueva_linea.append(self.entry_Sno.text())
            nueva_linea.append(self.entry_dni.text())
            nueva_linea.append(self.entry_Aexp.text())
            nueva_linea.append(self.combo_Mes.currentText())

            # Generación del nombre del expediente
            exp = (
                "EXP_" +
                str(nueva_linea[0]) + "_" +  # N° de caso
                str(nueva_linea[8]) + "_" +  # Año
                str(nueva_linea[3]) +        # Apellido Paterno
                str(nueva_linea[4]) +        # Apellido Materno
                str(nueva_linea[5]) +        # Primer nombre
                str(nueva_linea[6]) + "_" +  # Segundo nombre
                str(nueva_linea[7])          # DNI
            )
            
            # Generación del nombre de la carpeta
            car = (
                str(nueva_linea[0]) + "_" +
                str(nueva_linea[8]) + "_" +
                str(nueva_linea[3]) +
                str(nueva_linea[4]) +
                str(nueva_linea[5]) +
                str(nueva_linea[6]) + "_" +
                str(nueva_linea[7])
            )

            nueva_linea.append(exp.upper())  # Agrega el expediente a la fila
            nueva_linea.append(car.upper())  # Agrega la carpeta a la fila

            # Verificación de duplicado: busca si ya existe N° de caso o DNI
            excel_hoja = self.wb[hoja]
            duplicado = False
            for fila in excel_hoja.iter_rows(min_row=2, values_only=True):
                if fila[0] == nueva_linea[0] or fila[7] == nueva_linea[7]:
                    duplicado = True
                    break

            if duplicado:
                # Muestra advertencia si ya existe
                QMessageBox.warning(self, "Duplicado", "Ya existe una fila con ese N° de caso o DNI.")
                return

            # Agrega la nueva fila al archivo
            excel_hoja.append(nueva_linea)
            self.wb.save(self.archi_excel)  # Guarda los cambios

            # Busca el número de fila donde se insertó
            for fila in excel_hoja.iter_rows(min_row=1, max_col=1, values_only=False):
                celda = fila[0]
                if celda.value == nueva_linea[0]:
                    Nfil = celda.row
                    break

            # Actualiza los campos en la interfaz con los nuevos valores generados
            self.entry_Nfi.setText(str(Nfil))
            self.entry_exp.setText(str(exp.upper()))
            self.entry_car.setText(str(car.upper()))
        else:
            # Muestra un mensaje de error si faltan datos
            QMessageBox.information(self, "Error", "No se completaron los datos")

    def buscar_fila(self):
        hoja = self.combo_hoj.currentText()  # Obtiene la hoja de Excel seleccionada

        # Verifica si se ingresó el número de caso o el número de fila
        if self.entry_Ncaso.text().strip() != "" or self.entry_Nfi.text().strip() != "":
            ncaso = self.entry_Ncaso.text().strip()
            nfila = self.entry_Nfi.text().strip()
            excel_hoja = self.wb[hoja]  # Carga la hoja del Excel

            fila_encontrada = None

            # Buscar por número de caso si fue ingresado
            if ncaso != "":
                for fila in excel_hoja.iter_rows(min_row=1, max_col=1, values_only=False):
                    celda = fila[0]
                    if str(celda.value).strip() == ncaso:
                        nfila = celda.row  # Almacena el número de fila encontrado
                        fila_encontrada = excel_hoja[nfila]  # Recupera la fila completa
                        break
                if fila_encontrada is None:
                    QMessageBox.information(self, "Error", "No se encontró el Número de Caso.")
                    return

            # Si se ingresó número de fila directamente
            elif nfila != "":
                try:
                    nfila = int(nfila)
                    fila_encontrada = excel_hoja[nfila]
                except Exception:
                    QMessageBox.information(self, "Error", "Número de fila inválido.")
                    return

            # Construcción de nombres EXP_ y CAR_
            exp = (
                "EXP_" + str(fila_encontrada[0].value) + "_" +
                str(fila_encontrada[8].value) +
                "_" + str(fila_encontrada[3].value) +
                str(fila_encontrada[4].value) +
                str(fila_encontrada[5].value) +
                str(fila_encontrada[6].value) + "_" +
                str(fila_encontrada[7].value)
            )
            car = (
                str(fila_encontrada[0].value) + "_" +
                str(fila_encontrada[8].value) + "_" +
                str(fila_encontrada[3].value) +
                str(fila_encontrada[4].value) +
                str(fila_encontrada[5].value) +
                str(fila_encontrada[6].value) + "_" +
                str(fila_encontrada[7].value)
            )

            # Llenado de los campos en la interfaz
            self.entry_Ncaso.setText(str(fila_encontrada[0].value))
            self.entry_Nexp.setText(str(fila_encontrada[1].value))

            index = self.combo_simi.findText(str(fila_encontrada[2].value))
            if index != -1:
                self.combo_simi.setCurrentIndex(index)

            self.entry_Apa.setText(str(fila_encontrada[3].value))
            self.entry_Ama.setText(str(fila_encontrada[4].value))
            self.entry_Pno.setText(str(fila_encontrada[5].value))
            self.entry_Sno.setText(str(fila_encontrada[6].value))
            self.entry_dni.setText(str(fila_encontrada[7].value))
            self.entry_Aexp.setText(str(fila_encontrada[8].value))

            mes = self.combo_simi.findText(str(fila_encontrada[9].value))
            if mes != -1:
                self.combo_simi.setCurrentIndex(mes)

            # Actualización de campos adicionales
            self.entry_Nfi.setText(str(nfila))
            self.entry_exp.setText(str(exp.upper()))
            self.entry_car.setText(str(car.upper()))

        else:
            QMessageBox.information(self, "Aviso", "Ingrese N° de Caso o N° de Fila para buscar.")

    def selecciona_carpeta(self):
        # Recupera la última ruta usada desde QSettings
        ultima_ruta = self.settings.value("ultima_ruta", defaultValue=".", type=str)

        # Abre un diálogo para seleccionar una carpeta
        self.carpeta = QFileDialog.getExistingDirectory(
            self, "Selecciona una carpeta", ultima_ruta,
            QFileDialog.ShowDirsOnly | QFileDialog.DontResolveSymlinks
        )

        if self.carpeta:
            # Actualiza la configuración con la carpeta seleccionada
            carpeta = Path(self.carpeta).parent
            self.settings.setValue("ultima_ruta", str(carpeta))

            # Muestra la ruta en la interfaz
            self.entry_carpeta.setText(self.carpeta)
            self.btn_car.setEnabled(True)
            self.btn_limpiar.setEnabled(True)

            # Llama a funciones que procesan los archivos y carpetas
            self.listar_archivos()
            self.generar_lista()

    def listar_archivos(self):
        # Extensiones válidas de archivos
        extensiones_validas = {
            '.pdf', '.doc', '.docx', '.jpg', '.jpeg', '.png', '.gif',
            '.bmp', '.tiff', '.webp', 'jiff'
        }

        # Inicialización de variables
        self.archivos_secundarios = []
        self.array_carpetas_secundarias = {}
        self.archivos_encontrados = []
        self.array_nombres_carpeta = ["REC", "IDE", "EMI", "ARC", "APE", "SEG", "AGR", "CON"]

        # Recorre los elementos en la carpeta seleccionada
        for archivo in os.listdir(self.carpeta):
            _, extension = os.path.splitext(archivo)
            ruta_carpeta = os.path.join(self.carpeta, archivo)

            # Si es archivo válido, lo agrega
            if extension.lower() in extensiones_validas:
                self.archivos_encontrados.append(archivo)
            # Si es carpeta no generada por el sistema, procesa su contenido
            elif os.path.isdir(ruta_carpeta):
                if archivo[0].isdigit() and archivo[1] == "_":
                    print("carpeta ya fue creada")
                else:
                    self.generar_array_carpetas(ruta_carpeta)

    def generar_array_carpetas(self, ruta_carpeta):
        sub_ruta = Path(ruta_carpeta)
        EXTENSIONES_VALIDAS = {
            ".pdf", ".doc", ".docx", ".jpg", ".jpeg",
            ".png", ".gif", ".bmp", ".tiff", ".webp"
        }

        i = 0  # Contador de archivos válidos

        # Recorre recursivamente los archivos en la subcarpeta
        for ruta in sub_ruta.rglob("*"):
            if ruta.is_file() and ruta.suffix.lower() in EXTENSIONES_VALIDAS:
                self.archivos_secundarios.append(ruta)
                i += 1

        # Almacena la cantidad de archivos encontrados en esa carpeta
        self.array_carpetas_secundarias[ruta_carpeta] = i

    def generar_lista(self):
        i = 0

        # Limpia los widgets previos del layout
        while self.layout_frame_archi.count():
            widget = self.layout_frame_archi.takeAt(0).widget()
            if widget is not None:
                widget.setParent(None)

        # Si se encontraron archivos válidos, los muestra con un check
        if self.archivos_encontrados:
            for archivo in self.archivos_encontrados:
                lbl_archi = QLabel(archivo)  # Nombre del archivo
                lbl_check = QLabel("☑")  # Check verde
                lbl_check.setStyleSheet("""
                    QLabel {
                        color: green;
                    }
                """)
                self.layout_frame_archi.addWidget(lbl_check, i, 0)
                self.layout_frame_archi.addWidget(lbl_archi, i, 1)
                i += 1

        # Genera lista secundaria (archivos en carpetas)
        self.generar_lista_secundaria(i)

    def generar_lista_secundaria(self, i):
        # Verifica si hay archivos en subcarpetas
        if self.archivos_secundarios:
            # Agrega título de sección
            lbl_subtitle = QLabel("Subcarpetas")
            self.layout_frame_archi.addWidget(lbl_subtitle, i, 0)
            i += 1
            indice = 0

            # Recorre el diccionario de carpetas y sus respectivos conteos de archivos
            for ruta_carpeta, num_archi in self.array_carpetas_secundarias.items():
                ruta_carpeta = Path(ruta_carpeta)
                ruta_carpeta_nom = ruta_carpeta.name
                lbl_archi = QLabel(ruta_carpeta_nom.upper())  # Etiqueta con nombre de subcarpeta
                self.layout_frame_archi.addWidget(lbl_archi, i, 0)
                i += 1

                # Agrega cada archivo contenido en esa subcarpeta
                for a in range(int(num_archi)):
                    ruta = self.archivos_secundarios[indice]
                    indice += 1
                    sub_ruta = Path(ruta)
                    archivo = sub_ruta.name

                    lbl_archi = QLabel(archivo)
                    lbl_check = QLabel("☑")
                    lbl_check.setStyleSheet("QLabel { color: green; }")  # Estilo de verificación

                    self.layout_frame_archi.addWidget(lbl_check, i, 0)
                    self.layout_frame_archi.addWidget(lbl_archi, i, 1)
                    i += 1

    def crear_carpeta(self):
        # Verifica si se cargó un archivo Excel
        if self.archi_excel:
            # Asegura que se haya escrito un nombre de carpeta
            if self.entry_car.text() != "":
                carpeta_actual = self.carpeta
                nombre_carpeta = self.entry_car.text()

                # Determina ruta nueva y guarda configuración
                ruta_base = os.path.dirname(self.carpeta)
                carpeta_nueva = os.path.join(ruta_base, nombre_carpeta)
                self.carpeta = carpeta_nueva
                carpeta = Path(self.carpeta).parent
                self.settings.setValue("ultima_ruta", str(carpeta))

                try:
                    # Renombra carpeta original con nuevo nombre
                    os.rename(carpeta_actual, carpeta_nueva)
                    self.crear_carpetas_secundarias()
                except Exception as e:
                    QMessageBox.information(self, "Error", f"Error al renombrar la carpeta: {e}")
            else:
                # Si no hay nombre de carpeta
                QMessageBox.information(self, "Error", "Aun falta rellenar el campo de Carpeta")
        else:
            # Si no hay Excel cargado
            QMessageBox.information(self, "Error", "Seleccione un archivo excel valido")

    def crear_carpetas_secundarias(self):
        # Verifica si la carpeta principal existe
        if os.path.exists(self.carpeta):
            i = 1
            # Crea subcarpetas numeradas según el array predefinido
            for nom_carp in self.array_nombres_carpeta:
                nom_compuesto = f"{i}_{nom_carp}_{self.entry_dni.text()}"
                subcarpeta = os.path.join(self.carpeta, nom_compuesto)

                # Crea subcarpeta si no existe
                if not os.path.exists(subcarpeta):
                    os.makedirs(subcarpeta)
                i += 1

            # Habilita botón de ordenamiento
            self.btn_ord.setEnabled(True)

    def ordenar_archivo(self):
        # Si no hay archivos principales, salir
        if not self.archivos_encontrados:
            return

        # Recorre archivos encontrados
        for archivo in self.archivos_encontrados:
            primer_caracter = archivo[0]

            # Verifica que comience con número
            if primer_caracter.isdigit():
                num_carpeta = int(primer_caracter)

                # Asegura que esté entre 1 y 8
                if 1 <= num_carpeta <= 8:
                    indice = num_carpeta - 1
                    nombre_carpeta = f"{num_carpeta}_{self.array_nombres_carpeta[indice]}_{self.entry_dni.text()}"
                    subcarpeta = os.path.join(self.carpeta, nombre_carpeta)

                    # Determina origen y destino del archivo
                    ruta_archivo_origen = os.path.join(self.carpeta, archivo)
                    ruta_archivo_destino = os.path.join(subcarpeta, archivo)

                    # Mueve archivo si no existe ya en destino
                    if not os.path.exists(ruta_archivo_destino):
                        shutil.move(ruta_archivo_origen, ruta_archivo_destino)
                else:
                    QMessageBox.information(self, "Error", f"Archivo {archivo} no pertenece a una categoría válida (1-8).")
            else:
                QMessageBox.information(self, "Error", f"Archivo {archivo} no comienza con un número.")

        # Recorre carpetas secundarias encontradas
        for ruta_carpeta in self.array_carpetas_secundarias:
            ruta_carpeta = Path(ruta_carpeta)
            ruta_carpeta_nom = ruta_carpeta.name
            primer_caracter = ruta_carpeta_nom[0]

            # Si comienza con número válido, mover carpeta
            if primer_caracter.isdigit():
                num_carpeta = int(primer_caracter)
                if 1 <= num_carpeta <= 8:
                    indice = num_carpeta - 1
                    nombre_carpeta = f"{num_carpeta}_{self.array_nombres_carpeta[indice]}_{self.entry_dni.text()}"

                    # Construye rutas de origen y destino
                    ruta_origen = os.path.join(self.carpeta, ruta_carpeta_nom)
                    ruta_nueva = Path(self.carpeta) / nombre_carpeta
                    ruta_destino = ruta_nueva / ruta_carpeta_nom

                    # Mueve la carpeta si no existe ya en destino
                    if not os.path.exists(ruta_destino):
                        shutil.move(ruta_origen, ruta_destino)

        # Renombrar el archivo "Consolidado.pdf" al formato del expediente
        consolidado_origen = os.path.join(self.carpeta, "Consolidado.pdf")
        new_name = f"{self.entry_exp.text()}.pdf"
        consolidado_nuevo = os.path.join(self.carpeta, new_name)

        try:
            os.rename(consolidado_origen, consolidado_nuevo)
        except Exception as e:
            QMessageBox.information(self, "Error", f"Error al renombrar el consolidado: {e}")

    def limpiar(self):
        # Limpia el campo de texto de la carpeta principal
        self.entry_carpeta.setText("")

        # Reinicia las listas que almacenan subcarpetas y archivos
        self.array_carpetas_secundarias = []
        self.archivos_encontrados = []
        self.archivos_secundarios = []

        # Elimina todos los widgets que fueron agregados dinámicamente al layout de archivos
        while self.layout_frame_archi.count():
            widget = self.layout_frame_archi.takeAt(0).widget()
            if widget is not None:
                widget.setParent(None)  # Remueve el widget de la interfaz visualmente y del layout
