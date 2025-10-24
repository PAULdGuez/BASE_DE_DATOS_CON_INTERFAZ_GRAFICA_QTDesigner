import sys, os
from PyQt5 import QtWidgets, uic
from PyQt5.QtWidgets import QStackedWidget, QWidget, QTableWidgetItem
import pymysql, re
from PyQt5.QtCore import Qt
from datetime import datetime



def recurso_relativo(ruta):
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, ruta)
    return ruta


class ConexionBD:
    def __init__(self, USUARIO, CONTRASENIA):
        # Conexión inicial como root
        #global USUARIO, CONTRASENIA
        # TRY POR SI SE EQUIVOCAN DE CONTRASEÑ
        self.root_conexion = pymysql.connect(
            host="localhost",
            #user="root",
            #password="angelpaul10."
            user=USUARIO,
            passwd=CONTRASENIA
        )
        self.root_cursor = self.root_conexion.cursor()
        self.configurar_base()
    
    def configurar_base(self):
        self.root_cursor.execute("CREATE DATABASE IF NOT EXISTS REGISTRO")
        self.root_cursor.execute("USE REGISTRO")
        self.root_cursor.execute("""
        CREATE TABLE IF NOT EXISTS data_frutas (
            ID INT AUTO_INCREMENT PRIMARY KEY,
            NOMBRE VARCHAR(100),
            FECHA_DE_INGRESO VARCHAR(100),
            FECHA_DE_VENTA VARCHAR(100),
            UNIDADES VARCHAR(100),
            CANTIDAD VARCHAR(100)
        )
        """)
        self.root_cursor.execute("""
        CREATE TABLE IF NOT EXISTS ids_frutas (
            ID INT AUTO_INCREMENT PRIMARY KEY,
            ID_REGISTRO VARCHAR(100)
        )
        """)
        self.root_cursor.execute("""
        CREATE TABLE IF NOT EXISTS DATA_CLIENTES (
            ID INT AUTO_INCREMENT PRIMARY KEY,
            NOMBRE VARCHAR(100),
            FECHA_DE_ALTA VARCHAR(100),
            UBICACION VARCHAR(100)
        )
        """)
        self.root_cursor.execute("""
        CREATE TABLE IF NOT EXISTS IDS_CLIENTES (
            ID INT AUTO_INCREMENT PRIMARY KEY,
            ID_REGISTRO VARCHAR(100)
        )
        """)
        self.root_cursor.execute("""
        CREATE TABLE IF NOT EXISTS DATA_VENTAS (
            ID INT AUTO_INCREMENT PRIMARY KEY,
            CLIENTE VARCHAR(100),
            CANTIDAD VARCHAR(100),
            UNIDADES VARCHAR(100),
            UBICACION_DE_ENTREGA VARCHAR(100)
        )
        """)
        self.root_cursor.execute("""
        CREATE TABLE IF NOT EXISTS IDS_VENTAS (
            ID INT AUTO_INCREMENT PRIMARY KEY,
            ID_REGISTRO VARCHAR(100)
        )
        """)
        self.root_cursor.execute("""
        CREATE TABLE IF NOT EXISTS DATA_ALMACEN (
            ID INT AUTO_INCREMENT PRIMARY KEY,
            TIPO_DE_FRUTA VARCHAR(100),
            FRUTA VARCHAR(100),
            CANTIDAD VARCHAR(100),
            UNIDADES VARCHAR(100)
        )
        """)
        self.root_cursor.execute("""
        CREATE TABLE IF NOT EXISTS IDS_ALMACEN (
            ID INT AUTO_INCREMENT PRIMARY KEY,
            ID_REGISTRO VARCHAR(100)
        )
        """)
    
    def nuevo_usuario(self, usuario, contrasenia):
        try:
            self.root_cursor.execute(f"CREATE USER IF NOT EXISTS '{usuario}'@'localhost' IDENTIFIED BY '{contrasenia}'")
            self.root_cursor.execute(f"GRANT ALL PRIVILEGES ON REGISTRO.* TO '{usuario}'@'localhost' WITH GRANT OPTION")
            self.root_cursor.execute("FLUSH PRIVILEGES")
            print(f"✅ EL USUARIO '{usuario}' HA SIDO CREADO.")
        except Exception as e:
            print(f"NO SE PUDO CREAR EL NUEVO USUARIO: {e}")
        
        try:
            self.conexion = pymysql.connect(
                host="localhost",
                user=usuario,
                password=contrasenia,
                database="REGISTRO"
            )
            self.cursor = self.conexion.cursor()
            print(f"CONECTADO CON EL USUARIO NUEVO '{usuario}'.")
        except Exception as e:
            print(f"NO SE PUDO CONECTAR CON EL NUEVO USUARIO: {e}")

class VentanaAcceso(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.ajustes()
        
    
    def setup_ui(self):
        ruta_ui = recurso_relativo("VENTANA_ACCESO.ui")
        uic.loadUi(ruta_ui, self)

    def ajustes(self):  
        def datos():
            #global USUARIO, CONTRASENIA
            USUARIO = str(self.TE_USUARIO.toPlainText())
            CONTRASENIA = str(self.TE_CONTRASENIA.toPlainText())
            #print(self.TE_USUARIO.toPlainText())

            
            try: 
                self.principal = MiVentana(USUARIO, CONTRASENIA)
                self.principal.show()
            except Exception as e:
                #print("USUARIO O CONTRASEÑA INCORRECTA: ", e)
                QtWidgets.QMessageBox.critical(self, "Error de acceso", "Usuario o contraseña incorrectos.")
                self.TE_USUARIO.clear()
                self.TE_CONTRASENIA.clear()
                self.close()

            self.close()
        self.B_ACCEDER.clicked.connect(datos)
        

# Clase principal de la interfaz gráfica
class MiVentana(QtWidgets.QMainWindow):
    ITEM_GLOBAL_AF = ""
    CONTENIDO_GLOBAL = []
    
    def __init__(self, USUARIO, CONTRASENIA):
        super().__init__()
        self.setup_ui()
        self.configurar_menu()
        self.bd = ConexionBD(USUARIO, CONTRASENIA)  # Creamos conexión a BD
        self.bd.nuevo_usuario("USUARIO_NUEVO_BDD","1234")
        self.menu_frutas()
        self.ver_frutas()
        self.nueva_fruta()
        self.actualizar_fruta()

        self.menu_clientes()
        self.nuevo_cliente()
        self.ver_clientes()
        self.actualizar_cliente()

        self.menu_ventas()
        self.nueva_venta()
        self.ver_ventas()
        self.actualizar_ventas()

        self.menu_almacen()
        self.nuevo_almacen()
        self.ver_almacen()
        self.actualizar_almacen()

    def setup_ui(self):
        ruta_ui = recurso_relativo("B_D_D.ui")
        uic.loadUi(ruta_ui, self)
        self.SW.setCurrentIndex(0)

        # Widgets de páginas
        self.paginas = {
            "MODULO DE CLIENTES": self.findChild(QWidget, "MODULO_DE_CLIENTES"),
            "FRUTAS": self.findChild(QWidget, "FRUTAS"),
            "VENTAS": self.findChild(QWidget, "VENTAS"),
            "ALMACÉN": self.findChild(QWidget, "ALMACEN")
        }

        self.paginas_fruta = {
            "NUEVA FRUTA": self.findChild(QWidget, "NUEVA_FRUTA"),
            "VER FRUTA/ELIMINAR": self.findChild(QWidget, "VER_FRUTAS"),
            "ACTUALIZAR FRUTA": self.findChild(QWidget, "ACTUALIZAR_FRUTA")
        }

        self.paginas_clientes = {
            "NUEVO CLIENTE": self.findChild(QWidget, "NUEVO_CLIENTE"),
            "VER CLIENTES": self.findChild(QWidget, "VER_CLIENTES"),
            "ACTUZALIZAR CLIENTE": self.findChild(QWidget, "ACTUALIZAR_CLIENTE")
        }

        self.paginas_ventas = {
            "NUEVA VENTA": self.findChild(QWidget, "NUEVA_VENTA"),
            "VER VENTAS": self.findChild(QWidget, "VER_VENTAS"),
            "ACTUALIZAR VENTA": self.findChild(QWidget, "ACTUALIZAR_VENTAS")
        }

        self.paginas_almacen = {
            "NUEVO ALMACEN": self.findChild(QWidget, "NUEVO_ALMACEN"),
            "VER ALMACEN": self.findChild(QWidget, "VER_ALMACEN"),
            "ACTUALIZAR ALMACEN": self.findChild(QWidget, "ACTUALIZAR_ALMACEN")
        }
    
    def configurar_menu(self):
        def seleccionar_pantalla(item):
            texto = item.text()
            if texto == "SALIR":
                self.close()
            elif texto in self.paginas:
                self.SW.setCurrentWidget(self.paginas[texto])

        menu_items = list(self.paginas.keys()) + ["SALIR"]

        for nombre in menu_items:
            self.LISTA.addItem(nombre)

        self.LISTA.itemClicked.connect(seleccionar_pantalla)
    
    def menu_frutas(self):
        def seleccionar_pantalla(item):
            texto = item.text()
            if texto == "SALIR":
                self.SW.setCurrentIndex(0)
            elif texto in self.paginas_fruta:
                self.SW_FRUTAS.setCurrentWidget(self.paginas_fruta[texto])

        menu_items = list(self.paginas_fruta.keys()) + ["SALIR"]

        for nombre in menu_items:
            self.LISTA_3.addItem(nombre)

        self.LISTA_3.itemClicked.connect(seleccionar_pantalla)
    
    def ver_frutas(self):
        self.bd.cursor.execute("SELECT * FROM ids_frutas")
        REGISTROS = self.bd.cursor.fetchall()
        
        for ID in REGISTROS:
            self.LISTA_4.addItem(ID[1])
        
        # LEER REGISTRO CON DATOS DEL id SELECCIONADO
        def LEER_REGISTRO(item):
            self.L_INFORMACION.setText("")
            self.ITEM_GLOBAL_AF = item.text()
            ITEM = item.text()

            FECHA = re.search(r"\d{2}/\d{2}/\d{4}$", ITEM)
            FECHA_EXTRAIDA = FECHA.group(0)  # Obtener el valor de la fecha como cadena
            FECHA = datetime.strptime(FECHA_EXTRAIDA, "%d/%m/%Y").strftime("%d-%m-%Y") #-------------------------Usar esto como filtro al poner fechas en la tabla
            FECHA = FECHA.replace("-","/")
            ITEM = re.sub(r"\d{2}/\d{2}/\d{4}$", "", ITEM)
            try: 
                self.bd.cursor.execute("SELECT * FROM data_frutas WHERE NOMBRE = %s AND FECHA_DE_INGRESO = %s", (ITEM, FECHA))
            except Exception as e:
                print(f"PROBLEMA AL INTENTAR ABRIR EL REGISTRO CON NOMBRE: {ITEM}, ERROR: {e}")
                self.SW_FRUTAS.setCurrentIndex(0)
            
            # AGREGAR QUE TAMBIEN SE BUSQUE UNA FECHA ESPECIFICA CON: AND F_D_C = %s -------------------------------importante
            REGISTRO = self.bd.cursor.fetchall()
            self.CONTENIDO_GLOBAL = REGISTRO[0][1:6]

            for INFORMACION in REGISTRO:
                # RECORDAR QUE EL NOMBRE DE FRUTA NO SERA EL MISMO LARGO, POR LO QUE SE VERA DESALINEADO -------------------------------importante
                self.L_INFORMACION.setText(INFORMACION[1])
                self.L_INFORMACION_2.setText(INFORMACION[2])
                self.L_INFORMACION_3.setText(INFORMACION[3])
                self.L_INFORMACION_4.setText(INFORMACION[4])
                self.L_INFORMACION_5.setText(INFORMACION[5])


        def VF_LIMPIAR():
            self.L_INFORMACION.setText("")
            self.L_INFORMACION_2.setText("")
            self.L_INFORMACION_3.setText("")
            self.L_INFORMACION_4.setText("")
            self.L_INFORMACION_5.setText("")

        def VF_REGRESAR():
            VF_LIMPIAR()
            self.SW_FRUTAS.setCurrentIndex(0) 

        def VF_REGRESAR_MP():
            VF_REGRESAR()
            self.SW_FRUTAS.setCurrentIndex(0)
            self.SW.setCurrentIndex(0)

        def VF_ELIMINAR_REGISTRO():
            self.bd.cursor.execute("DELETE FROM data_frutas WHERE NOMBRE = %s AND FECHA_DE_INGRESO = %s", (self.CONTENIDO_GLOBAL[0], self.CONTENIDO_GLOBAL[1]))
            self.bd.conexion.commit()
            self.bd.cursor.execute("DELETE FROM IDS_FRUTAS WHERE ID_REGISTRO = %s", (self.ITEM_GLOBAL_AF,))
            self.bd.conexion.commit()

            # ACTUALIZAMOS LA LISTA PARA QUE YA NO APARESCA EL REGISTRO ELIMINADO 
            self.bd.cursor.execute("SELECT * FROM ids_frutas")
            REGISTROS = self.bd.cursor.fetchall()
            self.LISTA_4.clear()
            for ID in REGISTROS:
              self.LISTA_4.addItem(ID[1])
            # LIMPIAMOS LOS CUADROS 
            VF_LIMPIAR()
        
        # EVENTOS DE VER FRUTAS
        self.LISTA_4.itemClicked.connect(LEER_REGISTRO)
        self.B_VF_REGRESAR.clicked.connect(VF_REGRESAR)
        self.B_VF_ELIMINAR.clicked.connect(VF_ELIMINAR_REGISTRO)
        self.B_VF_MENU_PRINCIPAL.clicked.connect(VF_REGRESAR_MP)

    def nueva_fruta(self):
        self.bd.cursor.execute("""
        CREATE TABLE IF NOT EXISTS data_frutas (
            ID INT AUTO_INCREMENT PRIMARY KEY,
            NOMBRE VARCHAR(100),
            FECHA_DE_INGRESO VARCHAR(100),
            FECHA_DE_VENTA VARCHAR(100),
            UNIDADES VARCHAR(100),
            CANTIDAD VARCHAR(100)
        )
        """)
        self.bd.cursor.execute("""
        CREATE TABLE IF NOT EXISTS ids_frutas (
            ID INT AUTO_INCREMENT PRIMARY KEY,
            ID_REGISTRO VARCHAR(100)
        )
        """)

        self.TABLA_INFORMACION.setRowCount(5)
        self.TABLA_INFORMACION.setColumnCount(2)
        self.TABLA_INFORMACION.setColumnWidth(0, 150)
        self.TABLA_INFORMACION.setColumnWidth(1, 250)
        for i in range(5):
            self.TABLA_INFORMACION.setRowHeight(i, 30)

        self.TABLA_INFORMACION.setHorizontalHeaderLabels(["DATO", " INTRODUSCA"])
        # COLUMNA 1                    F,C
        HEADER = ["NOMBRE: ", "FDI: ", "FDV: ", "UNIDADES: ", "CANTIDAD: "]
        CONTADOR_C = 0
        CONTADOR_F = 0
        for CONTENIDO in HEADER:
            item = QTableWidgetItem(CONTENIDO)
            item.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
            self.TABLA_INFORMACION.setItem(CONTADOR_F, CONTADOR_C, QTableWidgetItem(item))
            CONTADOR_F = CONTADOR_F + 1

        def LIMPIAR():
            for i in range(5):
                self.TABLA_INFORMACION.setItem(i,1, QTableWidgetItem(""))

        def REGRESAR():
            LIMPIAR()
            self.SW_FRUTAS.setCurrentIndex(0) 

        def GUARDAR():
            # AGREGAR MAS DATOS PARA PODER CREAR EL id DEL REGISTRO Y PODER CONSULTARLO -------------------------------importante
            DATA = []
            for i in range(5):
                DATA.append(self.TABLA_INFORMACION.item(i,1).text())
            
            FLAGS = ["NOMBRE", "FECHA_DE_INGRESO", "FECHA_DE_VENTA", "UNIDADES", "CANTIDAD"]
            try:
                self.bd.cursor.execute(f"INSERT INTO data_frutas ({','.join(FLAGS)}) VALUES (%s,%s,%s,%s,%s)", DATA)
                self.bd.conexion.commit()
                self.bd.cursor.execute("INSERT INTO ids_frutas (ID_REGISTRO) VALUES (%s)", (str(''.join([DATA[0], DATA[1]])), ))
                self.bd.conexion.commit()
            except Exception as e:
                # CANCELAMOS LOS INTENTOS DE INSERT CON ROLLBACK
                self.bd.conexion.rollback()
                print(f"NO SE PUDO GUARDAR LOS DATOS EN DATA_FRUTAS: {e}")

            LIMPIAR()
            self.bd.cursor.execute("SELECT * FROM ids_frutas")
            REGISTROS = self.bd.cursor.fetchall()
            self.LISTA_AF.clear()
            self.LISTA_4.clear()
            for ID in REGISTROS:
              self.LISTA_4.addItem(ID[1])
              self.LISTA_AF.addItem(ID[1])

        def RETORNO_MENU_PRINCIPAL():
            LIMPIAR()
            self.SW_FRUTAS.setCurrentIndex(0)
            self.SW.setCurrentIndex(0)
        
        # VENTOS POSIBLES EN LA PAGINA NUEVA FRUTA
        self.B_REGRESAR.clicked.connect(REGRESAR)
        self.B_GUARDAR.clicked.connect(GUARDAR)
        self.B_M_PRINCIPAL.clicked.connect(RETORNO_MENU_PRINCIPAL)

    def actualizar_fruta(self):
        self.bd.cursor.execute("""
        CREATE TABLE IF NOT EXISTS data_frutas (
            ID INT AUTO_INCREMENT PRIMARY KEY,
            NOMBRE VARCHAR(100),
            FECHA_DE_INGRESO VARCHAR(100),
            FECHA_DE_VENTA VARCHAR(100),
            UNIDADES VARCHAR(100),
            CANTIDAD VARCHAR(100)
        )
        """)
        self.bd.cursor.execute("""
        CREATE TABLE IF NOT EXISTS ids_frutas (
            ID INT AUTO_INCREMENT PRIMARY KEY,
            ID_REGISTRO VARCHAR(100)
        )
        """)
        self.bd.cursor.execute("SELECT * FROM ids_frutas")
        self.LISTA_AF.clear()
        REGISTROS = self.bd.cursor.fetchall()
        for ID in REGISTROS:
            self.LISTA_AF.addItem(ID[1])

        self.TABLA_AF.setRowCount(5)
        self.TABLA_AF.setColumnCount(2)
        self.TABLA_AF.setColumnWidth(0, 150)
        self.TABLA_AF.setColumnWidth(1, 250)
        # DIMENCION DE LO ALTO 
        for i in range(5):
            self.TABLA_AF.setRowHeight(i, 30)

        self.TABLA_AF.setHorizontalHeaderLabels(["DATO", " INTRODUSCA"])

        # COLUMNA 1                    F,C
        HEADER = ["NOMBRE: ", "FDI: ", "FDV: ", "UNIDADES: ", "CANTIDAD: "]
        CONTADOR_C = 0
        CONTADOR_F = 0
        for CONTENIDO in HEADER:
            item = QTableWidgetItem(CONTENIDO)
            item.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
            self.TABLA_AF.setItem(CONTADOR_F, CONTADOR_C, QTableWidgetItem(item))
            CONTADOR_F = CONTADOR_F + 1
        
        # MOSTRAMOS LOS DATOS QUE TIENE EL REGISTRO SELECCIONADO
        
        def AF_LEER_REGISTRO(item):
            
            self.ITEM_GLOBAL_AF = item.text()
            ITEM = item.text()

            FECHA = re.search(r"\d{2}/\d{2}/\d{4}$", ITEM)
            FECHA_EXTRAIDA = FECHA.group(0)  # Obtener el valor de la fecha como cadena
            FECHA = datetime.strptime(FECHA_EXTRAIDA, "%d/%m/%Y").strftime("%d-%m-%Y") #--------------Usar esto como filtro al poner fechas en la tabla
            FECHA = FECHA.replace("-","/")
            ITEM = re.sub(r"\d{2}/\d{2}/\d{4}$", "", ITEM)
            self.bd.cursor.execute("SELECT * FROM data_frutas WHERE NOMBRE = %s AND FECHA_DE_INGRESO = %s", (ITEM, FECHA))
            # AGREGAR QUE TAMBIEN SE BUSQUE UNA FECHA ESPECIFICA CON: AND F_D_C = %s -------------------------------importante
            REGISTRO = self.bd.cursor.fetchall()
            CONTENIDO = REGISTRO[0][1:6]
            
            self.CONTENIDO_GLOBAL = CONTENIDO
            for i, fila in enumerate(CONTENIDO):
                item = QTableWidgetItem(str(fila))
                self.TABLA_AF.setItem(i, 1, item)

        def AF_ACTUALIZAR():
            # AGREGAR MAS DATOS PARA PODER CREAR EL id DEL REGISTRO Y PODER CONSULTARLO -------------------------------importante
            print(self.CONTENIDO_GLOBAL)
            print(self.ITEM_GLOBAL_AF)
            DATA = []
            for i in range(5):
                DATA.append(self.TABLA_AF.item(i,1).text())
            
            self.bd.cursor.execute("""
                UPDATE data_frutas
                SET NOMBRE = %s, FECHA_DE_INGRESO = %s, FECHA_DE_VENTA = %s, UNIDADES = %s, CANTIDAD = %s
                WHERE NOMBRE = %s AND FECHA_DE_INGRESO = %s AND FECHA_DE_VENTA = %s AND UNIDADES = %s AND CANTIDAD = %s
            """, (DATA[0], DATA[1], DATA[2], DATA[3], DATA[4], self.CONTENIDO_GLOBAL[0], self.CONTENIDO_GLOBAL[1], self.CONTENIDO_GLOBAL[2], self.CONTENIDO_GLOBAL[3], self.CONTENIDO_GLOBAL[4]))
            self.bd.conexion.commit()

            NUEVO_ID = str(''.join([DATA[0], DATA[1]]))
            self.bd.cursor.execute("""
                UPDATE ids_frutas
                SET ID_REGISTRO = %s
                WHERE ID_REGISTRO = %s
            """, (NUEVO_ID, self.ITEM_GLOBAL_AF))
            self.bd.conexion.commit()

            # ACTUALIZAMOS LA LISTA AF y LISTA 4
            self.LISTA_AF.clear()
            self.LISTA_4.clear()
            self.bd.cursor.execute("SELECT * FROM ids_frutas")
            REGISTROS = self.bd.cursor.fetchall()
            for ID in REGISTROS:
              self.LISTA_AF.addItem(ID[1])
              self.LISTA_4.addItem(ID[1])

        def RETORNO_MENU_PRINCIPAL():
            self.SW_FRUTAS.setCurrentIndex(0)
            self.SW.setCurrentIndex(0)
        
        # VENTOS POSIBLES EN LA PAGINA ACTUALIZAR FRUTA
        self.LISTA_AF.itemClicked.connect(AF_LEER_REGISTRO)
        self.B_AF_GUARDAR.clicked.connect(AF_ACTUALIZAR)
        self.B_AF_CANCELAR.clicked.connect(RETORNO_MENU_PRINCIPAL)
    

    def menu_clientes(self):
        def seleccionar_pantalla(item):
            texto = item.text()
            if texto == "SALIR":
                self.SW.setCurrentIndex(0)
            elif texto in self.paginas_clientes:
                self.SW_CLIENTES.setCurrentWidget(self.paginas_clientes[texto])

        # IMPORTANTE PARA QUE AL ELEGIR EL MENU DE CLIENTES, NO TENTRE DIRECTO A ALGUNA SUBPAGINA, CHECAR ESTO EN MENU_FRUTAS-------------- IMPORTANTE
        self.SW_CLIENTES.setCurrentIndex(0)
        menu_items = list(self.paginas_clientes.keys()) + ["SALIR"]

        for nombre in menu_items:
            self.LISTA_2.addItem(nombre)

        self.LISTA_2.itemClicked.connect(seleccionar_pantalla)

    def nuevo_cliente(self):
        self.bd.cursor.execute("""
        CREATE TABLE IF NOT EXISTS DATA_CLIENTES (
            ID INT AUTO_INCREMENT PRIMARY KEY,
            NOMBRE VARCHAR(100),
            FECHA_DE_ALTA VARCHAR(100),
            UBICACION VARCHAR(100)
        )
        """)
        self.bd.cursor.execute("""
        CREATE TABLE IF NOT EXISTS IDS_CLIENTES (
            ID INT AUTO_INCREMENT PRIMARY KEY,
            ID_REGISTRO VARCHAR(100)
        )
        """)

        self.TABLA_NC.setRowCount(3)
        self.TABLA_NC.setColumnCount(2)
        self.TABLA_NC.setColumnWidth(0, 150)
        self.TABLA_NC.setColumnWidth(1, 250)
        for i in range(3):
            self.TABLA_NC.setRowHeight(i, 30)

        self.TABLA_NC.setHorizontalHeaderLabels(["DATO", " INTRODUSCA"])
        # COLUMNA 1                    F,C
        HEADER = ["NOMBRE: ", "FDA: ", "UBICACION: "]
        CONTADOR_C = 0
        CONTADOR_F = 0
        for CONTENIDO in HEADER:
            item = QTableWidgetItem(CONTENIDO)
            item.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
            self.TABLA_NC.setItem(CONTADOR_F, CONTADOR_C, QTableWidgetItem(item))
            CONTADOR_F = CONTADOR_F + 1

        def LIMPIAR():
            for i in range(3):
                self.TABLA_NC.setItem(i,1, QTableWidgetItem(""))
        def REGRESAR():
            LIMPIAR()
            self.SW_CLIENTES.setCurrentIndex(0) 
        def GUARDAR():
            # AGREGAR MAS DATOS PARA PODER CREAR EL id DEL REGISTRO Y PODER CONSULTARLO -------------------------------importante
            DATA = []
            for i in range(3):
                DATA.append(self.TABLA_NC.item(i,1).text())
            
            FLAGS = ["NOMBRE", "FECHA_DE_ALTA", "UBICACION"]
            try:
                self.bd.cursor.execute(f"INSERT INTO DATA_CLIENTES ({','.join(FLAGS)}) VALUES (%s,%s,%s)", DATA)
                self.bd.conexion.commit()
                self.bd.cursor.execute("INSERT INTO IDS_CLIENTES (ID_REGISTRO) VALUES (%s)", (str(''.join([DATA[0], DATA[1]])), ))
                self.bd.conexion.commit()
            except Exception as e:
                self.bd.conexion.rollback()
                print(f"NO SE PUDIERON GUARDAR LOS DATOS EN DATA_CLIENTE: {e}")

            LIMPIAR()
            
            self.bd.cursor.execute("SELECT * FROM IDS_CLIENTES")
            REGISTROS = self.bd.cursor.fetchall()
            self.LISTA_AC.clear()
            self.LISTA_5.clear()
            for ID in REGISTROS:
              self.LISTA_5.addItem(ID[1])
              self.LISTA_AC.addItem(ID[1])
            
        def RETORNO_MENU_PRINCIPAL():
            LIMPIAR()
            self.SW_CLIENTES.setCurrentIndex(0)
            self.SW.setCurrentIndex(0)
        
        # VENTOS POSIBLES EN LA PAGINA NUEVA FRUTA
        self.B_NC_REGRESAR.clicked.connect(REGRESAR)
        self.B_NC_GUARDAR.clicked.connect(GUARDAR)
        self.B_NC_MP.clicked.connect(RETORNO_MENU_PRINCIPAL)

    def ver_clientes(self):
        self.bd.cursor.execute("SELECT * FROM IDS_CLIENTES")
        REGISTROS = self.bd.cursor.fetchall()
        
        for ID in REGISTROS:
            self.LISTA_5.addItem(ID[1])
        
        # LEER REGISTRO CON DATOS DEL id SELECCIONADO
        def LEER_REGISTRO(item):
            ITEM = item.text()
            self.ITEM_GLOBAL_AF = item.text()
            FECHA = re.search(r"\d{2}/\d{2}/\d{4}$", ITEM)
            FECHA_EXTRAIDA = FECHA.group(0)  # Obtener el valor de la fecha como cadena
            FECHA = datetime.strptime(FECHA_EXTRAIDA, "%d/%m/%Y").strftime("%d-%m-%Y") #-------------------------Usar esto como filtro al poner fechas en la tabla
            FECHA = FECHA.replace("-","/")
            ITEM = re.sub(r"\d{2}/\d{2}/\d{4}$", "", ITEM)

            try: 
                self.bd.cursor.execute("SELECT * FROM DATA_CLIENTES WHERE NOMBRE = %s AND FECHA_DE_ALTA = %s", (ITEM, FECHA))
            except Exception as e:
                print(f"PROBLEMA AL INTENTAR ABRIR EL REGISTRO CON NOMBRE: {ITEM}, ERROR: {e}")
                self.SW_CLIENTES.setCurrentIndex(0)

            # AGREGAR QUE TAMBIEN SE BUSQUE UNA FECHA ESPECIFICA CON: AND F_D_C = %s -------------------------------importante
            REGISTRO = self.bd.cursor.fetchall()
            self.CONTENIDO_GLOBAL = REGISTRO[0][1:4]
            print(self.CONTENIDO_GLOBAL)
            for INFORMACION in REGISTRO:
                # RECORDAR QUE EL NOMBRE DE FRUTA NO SERA EL MISMO LARGO, POR LO QUE SE VERA DESALINEADO -------------------------------importante
                self.L_VC_INFORMACION_1.setText(INFORMACION[1])
                self.L_VC_INFORMACION_2.setText(INFORMACION[2])
                self.L_VC_INFORMACION_3.setText(INFORMACION[3])
            
        def VC_LIMPIAR():
            self.L_VC_INFORMACION_1.setText("")
            self.L_VC_INFORMACION_2.setText("")
            self.L_VC_INFORMACION_3.setText("")

        def VC_REGRESAR():
            VC_LIMPIAR()
            self.SW_CLIENTES.setCurrentIndex(0) 

        def VC_REGRESAR_MP():
            VC_REGRESAR()
            self.SW_CLIENTES.setCurrentIndex(0)
            self.SW.setCurrentIndex(0)
        
        def VC_ELIMINAR_REGISTRO():
            self.bd.cursor.execute("DELETE FROM data_clientes WHERE NOMBRE = %s AND FECHA_DE_ALTA = %s", (self.CONTENIDO_GLOBAL[0], self.CONTENIDO_GLOBAL[1]))
            self.bd.conexion.commit()
            self.bd.cursor.execute("DELETE FROM IDS_CLIENTES WHERE ID_REGISTRO = %s", (self.ITEM_GLOBAL_AF,))
            self.bd.conexion.commit()

            # ACTUALIZAMOS LA LISTA PARA QUE YA NO APARESCA EL REGISTRO ELIMINADO 
            self.bd.cursor.execute("SELECT * FROM ids_clientes")
            REGISTROS = self.bd.cursor.fetchall()
            self.LISTA_5.clear()
            for ID in REGISTROS:
              self.LISTA_5.addItem(ID[1])
            # LIMPIAMOS LOS CUADROS 
            VC_LIMPIAR()
            
        # EVENTOS DE VER FRUTAS
        self.LISTA_5.itemClicked.connect(LEER_REGISTRO)
        self.B_VC_REGRESAR.clicked.connect(VC_REGRESAR)
        self.B_VC_ELIMINAR.clicked.connect(VC_ELIMINAR_REGISTRO)
        self.B_VC_MENU_PRINCIPAL.clicked.connect(VC_REGRESAR_MP)

    def actualizar_cliente(self):
        self.bd.cursor.execute("""
        CREATE TABLE IF NOT EXISTS data_clientes (
            ID INT AUTO_INCREMENT PRIMARY KEY,
            NOMBRE VARCHAR(100),
            FECHA_DE_ALTA VARCHAR(100),
            UBICACION VARCHAR(100)
        )
        """)
        self.bd.cursor.execute("""
        CREATE TABLE IF NOT EXISTS ids_clientes (
            ID INT AUTO_INCREMENT PRIMARY KEY,
            ID_REGISTRO VARCHAR(100)
        )
        """)
        self.bd.cursor.execute("SELECT * FROM ids_clientes")
        
        REGISTROS = self.bd.cursor.fetchall()
        for ID in REGISTROS:
            self.LISTA_AC.addItem(ID[1])

        self.TABLA_AC.setRowCount(3)
        self.TABLA_AC.setColumnCount(2)
        self.TABLA_AC.setColumnWidth(0, 150)
        self.TABLA_AC.setColumnWidth(1, 250)
        # DIMENCION DE LO ALTO 
        for i in range(3):
            self.TABLA_AC.setRowHeight(i, 30)

        self.TABLA_AC.setHorizontalHeaderLabels(["DATO", " INTRODUSCA"])

        # COLUMNA 1                    F,C
        HEADER = ["NOMBRE: ", "FDA: ", "UBICACION: "]
        CONTADOR_C = 0
        CONTADOR_F = 0
        for CONTENIDO in HEADER:
            item = QTableWidgetItem(CONTENIDO)
            item.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
            self.TABLA_AC.setItem(CONTADOR_F, CONTADOR_C, QTableWidgetItem(item))
            CONTADOR_F = CONTADOR_F + 1
        
        # MOSTRAMOS LOS DATOS QUE TIENE EL REGISTRO SELECCIONADO
        
        def AC_LEER_REGISTRO(item):
            
            self.ITEM_GLOBAL_AF = item.text()
            ITEM = item.text()

            FECHA = re.search(r"\d{2}/\d{2}/\d{4}$", ITEM)
            FECHA_EXTRAIDA = FECHA.group(0)  # Obtener el valor de la fecha como cadena
            FECHA = datetime.strptime(FECHA_EXTRAIDA, "%d/%m/%Y").strftime("%d-%m-%Y") #--------------Usar esto como filtro al poner fechas en la tabla
            FECHA = FECHA.replace("-","/")
            ITEM = re.sub(r"\d{2}/\d{2}/\d{4}$", "", ITEM)
            self.bd.cursor.execute("SELECT * FROM data_clientes WHERE NOMBRE = %s AND FECHA_DE_ALTA = %s", (ITEM, FECHA))
            # AGREGAR QUE TAMBIEN SE BUSQUE UNA FECHA ESPECIFICA CON: AND F_D_C = %s -------------------------------importante
            REGISTRO = self.bd.cursor.fetchall()
            CONTENIDO = REGISTRO[0][1:4]
            
            self.CONTENIDO_GLOBAL = CONTENIDO
            for i, fila in enumerate(CONTENIDO):
                item = QTableWidgetItem(str(fila))
                self.TABLA_AC.setItem(i, 1, item)

        def AC_ACTUALIZAR():
            # AGREGAR MAS DATOS PARA PODER CREAR EL id DEL REGISTRO Y PODER CONSULTARLO -------------------------------importante
            print(self.CONTENIDO_GLOBAL)
            print(self.ITEM_GLOBAL_AF)
            DATA = []
            for i in range(3):
                DATA.append(self.TABLA_AC.item(i,1).text())
            
            self.bd.cursor.execute("""
                UPDATE data_clientes
                SET NOMBRE = %s, FECHA_DE_ALTA = %s, UBICACION = %s
                WHERE NOMBRE = %s AND FECHA_DE_ALTA = %s AND UBICACION = %s
            """, (DATA[0], DATA[1], DATA[2], self.CONTENIDO_GLOBAL[0], self.CONTENIDO_GLOBAL[1], self.CONTENIDO_GLOBAL[2]))
            self.bd.conexion.commit()

            NUEVO_ID = str(''.join([DATA[0], DATA[1]]))
            self.bd.cursor.execute("""
                UPDATE ids_clientes
                SET ID_REGISTRO = %s
                WHERE ID_REGISTRO = %s
            """, (NUEVO_ID, self.ITEM_GLOBAL_AF))
            self.bd.conexion.commit()

            # ACTUALIZAMOS LA LISTA AF y LISTA 5
            self.LISTA_AC.clear()
            self.LISTA_5.clear()
            self.bd.cursor.execute("SELECT * FROM ids_clientes")
            REGISTROS = self.bd.cursor.fetchall()
            for ID in REGISTROS:
              self.LISTA_AC.addItem(ID[1])
              self.LISTA_5.addItem(ID[1])

        def RETORNO_MENU_PRINCIPAL():
            self.SW_CLIENTES.setCurrentIndex(0)
            self.SW.setCurrentIndex(0)
        
        # VENTOS POSIBLES EN LA PAGINA ACTUALIZAR FRUTA
        self.LISTA_AC.itemClicked.connect(AC_LEER_REGISTRO)
        self.B_AC_GUARDAR.clicked.connect(AC_ACTUALIZAR)
        self.B_AC_CANCELAR.clicked.connect(RETORNO_MENU_PRINCIPAL)
    
    
    def menu_ventas(self):
        def seleccionar_pantalla(item):
            texto = item.text()
            if texto == "SALIR":
                self.SW.setCurrentIndex(0)
            elif texto in self.paginas_ventas:
                self.SW_VENTAS.setCurrentWidget(self.paginas_ventas[texto])

        # IMPORTANTE PARA QUE AL ELEGIR EL MENU DE CLIENTES, NO TENTRE DIRECTO A ALGUNA SUBPAGINA, CHECAR ESTO EN MENU_FRUTAS-------------- IMPORTANTE
        self.SW_VENTAS.setCurrentIndex(0)
        menu_items = list(self.paginas_ventas.keys()) + ["SALIR"]

        for nombre in menu_items:
            self.LISTA_6.addItem(nombre)

        self.LISTA_6.itemClicked.connect(seleccionar_pantalla)

    def nueva_venta(self):
        self.bd.cursor.execute("""
        CREATE TABLE IF NOT EXISTS DATA_VENTAS (
            ID INT AUTO_INCREMENT PRIMARY KEY,
            CLIENTE VARCHAR(100),
            CANTIDAD VARCHAR(100),
            UNIDADES VARCHAR(100),
            UBICACION_DE_ENTREGA VARCHAR(100)
        )
        """)
        self.bd.cursor.execute("""
        CREATE TABLE IF NOT EXISTS IDS_VENTAS (
            ID INT AUTO_INCREMENT PRIMARY KEY,
            ID_REGISTRO VARCHAR(100)
        )
        """)

        self.TABLA_NV.setRowCount(4)
        self.TABLA_NV.setColumnCount(2)
        self.TABLA_NV.setColumnWidth(0, 150)
        self.TABLA_NV.setColumnWidth(1, 250)
        for i in range(4):
            self.TABLA_NV.setRowHeight(i, 30)

        self.TABLA_NV.setHorizontalHeaderLabels(["DATO", " INTRODUSCA"])
        # COLUMNA 1                    F,C
        HEADER = ["CLIENTE: ", "CANTIDAD: ", "UNIDADES: ", "UBICACION DE ENTREGA: "]
        CONTADOR_C = 0
        CONTADOR_F = 0
        for CONTENIDO in HEADER:
            item = QTableWidgetItem(CONTENIDO)
            item.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
            self.TABLA_NV.setItem(CONTADOR_F, CONTADOR_C, QTableWidgetItem(item))
            CONTADOR_F = CONTADOR_F + 1

        def LIMPIAR():
            for i in range(4):
                self.TABLA_NV.setItem(i,1, QTableWidgetItem(""))
        def REGRESAR():
            LIMPIAR()
            self.SW_VENTAS.setCurrentIndex(0) 
        def GUARDAR():
            # AGREGAR MAS DATOS PARA PODER CREAR EL id DEL REGISTRO Y PODER CONSULTARLO -------------------------------importante
            DATA = []
            for i in range(4):
                DATA.append(self.TABLA_NV.item(i,1).text())
            
            FLAGS = ["CLIENTE", "CANTIDAD", "UNIDADES", "UBICACION_DE_ENTREGA"]
            try:
                self.bd.cursor.execute(f"INSERT INTO DATA_VENTAS ({','.join(FLAGS)}) VALUES (%s,%s,%s,%s)", DATA)
                self.bd.conexion.commit()
                self.bd.cursor.execute("INSERT INTO IDS_VENTAS (ID_REGISTRO) VALUES (%s)", (str('_'.join([DATA[0], DATA[1],DATA[2],DATA[3]])), ))
                self.bd.conexion.commit()
            except Exception as e:
                self.bd.conexion.rollback()
                print(f"NO SE PUDIERON GUARDAR LOS DATOS EN DATA_VENTAS: {e}")
                
            LIMPIAR()
            
            
            self.bd.cursor.execute("SELECT * FROM IDS_VENTAS")
            REGISTROS = self.bd.cursor.fetchall()
            self.LISTA_AV.clear()
            self.LISTA_7.clear()
            for ID in REGISTROS:
              self.LISTA_7.addItem(ID[1])
              self.LISTA_AV.addItem(ID[1])
            
        

        def RETORNO_MENU_PRINCIPAL():
            LIMPIAR()
            self.SW_VENTAS.setCurrentIndex(0)
            self.SW.setCurrentIndex(0)
        
        # VENTOS POSIBLES EN LA PAGINA NUEVA FRUTA
        self.B_NV_REGRESAR.clicked.connect(REGRESAR)
        self.B_NV_GUARDAR.clicked.connect(GUARDAR)
        self.B_NV_MP.clicked.connect(RETORNO_MENU_PRINCIPAL)

    def ver_ventas(self):
        self.bd.cursor.execute("SELECT * FROM IDS_VENTAS")
        REGISTROS = self.bd.cursor.fetchall()
        
        for ID in REGISTROS:
            self.LISTA_7.addItem(ID[1])
        
        # LEER REGISTRO CON DATOS DEL id SELECCIONADO
        def LEER_REGISTRO(item):
            ITEM = item.text()
            self.ITEM_GLOBAL_AF = item.text()
            ITEMS = ITEM.split("_")

            try: 
                self.bd.cursor.execute("SELECT * FROM DATA_VENTAS WHERE CLIENTE = %s AND CANTIDAD = %s AND UNIDADES = %s AND UBICACION_DE_ENTREGA = %s", tuple(ITEMS))
            except Exception as e:
                print(f"PROBLEMA AL INTENTAR ABRIR EL REGISTRO CON NOMBRE: {ITEM}, ERROR: {e}")
                self.SW_VENTAS.setCurrentIndex(0)

            REGISTRO = self.bd.cursor.fetchall()
            self.CONTENIDO_GLOBAL = REGISTRO[0][1:5]
            #print(REGISTRO)
            
            for INFORMACION in REGISTRO:
                # RECORDAR QUE EL NOMBRE DE FRUTA NO SERA EL MISMO LARGO, POR LO QUE SE VERA DESALINEADO -------------------------------importante
                self.L_VV_INFORMACION_1.setText(INFORMACION[1])
                self.L_VV_INFORMACION_2.setText(INFORMACION[2])
                self.L_VV_INFORMACION_3.setText(INFORMACION[3])
                self.L_VV_INFORMACION_4.setText(INFORMACION[4])

        def VV_LIMPIAR():
            self.L_VV_INFORMACION_1.setText("")
            self.L_VV_INFORMACION_2.setText("")
            self.L_VV_INFORMACION_3.setText("")
            self.L_VV_INFORMACION_4.setText("")

        def VV_REGRESAR():
            VV_LIMPIAR()
            self.SW_VENTAS.setCurrentIndex(0) 

        def VV_REGRESAR_MP():
            VV_REGRESAR()
            self.SW_VENTAS.setCurrentIndex(0)
            self.SW.setCurrentIndex(0)
        
        def VV_ELIMINAR_REGISTRO():
            self.bd.cursor.execute("DELETE FROM data_ventas WHERE CLIENTE = %s AND CANTIDAD = %s AND UNIDADES = %s AND UBICACION_DE_ENTREGA = %s", (self.CONTENIDO_GLOBAL[0], self.CONTENIDO_GLOBAL[1],self.CONTENIDO_GLOBAL[2], self.CONTENIDO_GLOBAL[3]))
            self.bd.conexion.commit()
            self.bd.cursor.execute("DELETE FROM IDS_VENTAS WHERE ID_REGISTRO = %s", (self.ITEM_GLOBAL_AF,))
            self.bd.conexion.commit()

            # ACTUALIZAMOS LA LISTA PARA QUE YA NO APARESCA EL REGISTRO ELIMINADO 
            self.bd.cursor.execute("SELECT * FROM ids_ventas")
            REGISTROS = self.bd.cursor.fetchall()
            self.LISTA_7.clear()
            for ID in REGISTROS:
              self.LISTA_7.addItem(ID[1])
            # LIMPIAMOS LOS CUADROS 
            VV_LIMPIAR()
            
        # EVENTOS DE VER FRUTAS
        self.LISTA_7.itemClicked.connect(LEER_REGISTRO)
        self.B_VV_REGRESAR.clicked.connect(VV_REGRESAR)
        self.B_VV_ELIMINAR.clicked.connect(VV_ELIMINAR_REGISTRO)
        self.B_VV_MENU_PRINCIPAL.clicked.connect(VV_REGRESAR_MP)

    def actualizar_ventas(self):
        self.bd.cursor.execute("""
        CREATE TABLE IF NOT EXISTS DATA_VENTAS (
            ID INT AUTO_INCREMENT PRIMARY KEY,
            CLIENTE VARCHAR(100),
            CANTIDAD VARCHAR(100),
            UNIDADES VARCHAR(100),
            UBICACION_DE_ENTREGA VARCHAR(100)
        )
        """)
        self.bd.cursor.execute("""
        CREATE TABLE IF NOT EXISTS IDS_VENTAS (
            ID INT AUTO_INCREMENT PRIMARY KEY,
            ID_REGISTRO VARCHAR(100)
        )
        """)
        self.bd.cursor.execute("SELECT * FROM ids_ventas")
        
        REGISTROS = self.bd.cursor.fetchall()
        for ID in REGISTROS:
            self.LISTA_AV.addItem(ID[1])

        self.TABLA_AV.setRowCount(4)
        self.TABLA_AV.setColumnCount(2)
        self.TABLA_AV.setColumnWidth(0, 150)
        self.TABLA_AV.setColumnWidth(1, 250)
        # DIMENCION DE LO ALTO 
        for i in range(4):
            self.TABLA_AV.setRowHeight(i, 30)

        self.TABLA_AV.setHorizontalHeaderLabels(["DATO", " INTRODUSCA"])

        # COLUMNA 1                    F,C
        HEADER = ["CLIENTE: ", "CANTIDAD: ", "UNIDADES: ", "UBICACION DE ENTREGA: "]
        CONTADOR_C = 0
        CONTADOR_F = 0
        for CONTENIDO in HEADER:
            item = QTableWidgetItem(CONTENIDO)
            item.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
            self.TABLA_AV.setItem(CONTADOR_F, CONTADOR_C, QTableWidgetItem(item))
            CONTADOR_F = CONTADOR_F + 1
        
        # MOSTRAMOS LOS DATOS QUE TIENE EL REGISTRO SELECCIONADO
        
        def AV_LEER_REGISTRO(item):
            self.ITEM_GLOBAL_AF = item.text()
            ITEM = item.text()
            ITEMS = ITEM.split("_")
            self.bd.cursor.execute("SELECT * FROM DATA_VENTAS WHERE CLIENTE = %s AND CANTIDAD = %s AND UNIDADES = %s AND UBICACION_DE_ENTREGA = %s", tuple(ITEMS))
            REGISTRO = self.bd.cursor.fetchall()
            print(REGISTRO)
            CONTENIDO = REGISTRO[0][1:5]
            print(CONTENIDO)
            
            self.CONTENIDO_GLOBAL = CONTENIDO
            for i, fila in enumerate(CONTENIDO):
                item = QTableWidgetItem(str(fila))
                self.TABLA_AV.setItem(i, 1, item)

        def AV_ACTUALIZAR():
            # AGREGAR MAS DATOS PARA PODER CREAR EL id DEL REGISTRO Y PODER CONSULTARLO -------------------------------importante
            print(self.CONTENIDO_GLOBAL)
            print(self.ITEM_GLOBAL_AF)
            DATA = []
            for i in range(4):
                DATA.append(self.TABLA_AV.item(i,1).text())
            
            self.bd.cursor.execute("""
                UPDATE data_ventas
                SET CLIENTE = %s, CANTIDAD = %s, UNIDADES = %s, UBICACION_DE_ENTREGA = %s
                WHERE CLIENTE = %s AND CANTIDAD = %s AND UNIDADES = %s AND UBICACION_DE_ENTREGA = %s
            """, (DATA[0], DATA[1], DATA[2], DATA[3], self.CONTENIDO_GLOBAL[0], self.CONTENIDO_GLOBAL[1], self.CONTENIDO_GLOBAL[2], self.CONTENIDO_GLOBAL[3]))
            self.bd.conexion.commit()

            NUEVO_ID = str('_'.join([DATA[0], DATA[1], DATA[2], DATA[3]]))
            self.bd.cursor.execute("""
                UPDATE ids_ventas
                SET ID_REGISTRO = %s
                WHERE ID_REGISTRO = %s
            """, (NUEVO_ID, self.ITEM_GLOBAL_AF))
            self.bd.conexion.commit()

            # ACTUALIZAMOS LA LISTA AF y LISTA 5
            self.LISTA_AV.clear()
            self.LISTA_7.clear()
            self.bd.cursor.execute("SELECT * FROM ids_ventas")
            REGISTROS = self.bd.cursor.fetchall()
            for ID in REGISTROS:
              self.LISTA_AV.addItem(ID[1])
              self.LISTA_7.addItem(ID[1])

        def RETORNO_MENU_PRINCIPAL():
            self.SW_VENTAS.setCurrentIndex(0)
            self.SW.setCurrentIndex(0)
        
        # VENTOS POSIBLES EN LA PAGINA ACTUALIZAR FRUTA
        self.LISTA_AV.itemClicked.connect(AV_LEER_REGISTRO)
        self.B_AV_GUARDAR.clicked.connect(AV_ACTUALIZAR)
        self.B_AV_CANCELAR.clicked.connect(RETORNO_MENU_PRINCIPAL)
 

    def menu_almacen(self):
        def seleccionar_pantalla(item):
            texto = item.text()
            if texto == "SALIR":
                self.SW.setCurrentIndex(0)
            elif texto in self.paginas_almacen:
                self.SW_ALMACEN.setCurrentWidget(self.paginas_almacen[texto])

        # IMPORTANTE PARA QUE AL ELEGIR EL MENU DE CLIENTES, NO TENTRE DIRECTO A ALGUNA SUBPAGINA, CHECAR ESTO EN MENU_FRUTAS-------------- IMPORTANTE
        self.SW_ALMACEN.setCurrentIndex(0)
        menu_items = list(self.paginas_almacen.keys()) + ["SALIR"]

        for nombre in menu_items:
            self.LISTA_8.addItem(nombre)

        self.LISTA_8.itemClicked.connect(seleccionar_pantalla)

    def nuevo_almacen(self):
        self.bd.cursor.execute("""
        CREATE TABLE IF NOT EXISTS DATA_ALMACEN (
            ID INT AUTO_INCREMENT PRIMARY KEY,
            TIPO_DE_FRUTA VARCHAR(100),
            FRUTA VARCHAR(100),
            CANTIDAD VARCHAR(100),
            UNIDADES VARCHAR(100)
        )
        """)
        self.bd.cursor.execute("""
        CREATE TABLE IF NOT EXISTS IDS_ALMACEN (
            ID INT AUTO_INCREMENT PRIMARY KEY,
            ID_REGISTRO VARCHAR(100)
        )
        """)

        self.TABLA_NA.setRowCount(4)
        self.TABLA_NA.setColumnCount(2)
        self.TABLA_NA.setColumnWidth(0, 150)
        self.TABLA_NA.setColumnWidth(1, 250)
        for i in range(4):
            self.TABLA_NA.setRowHeight(i, 30)

        self.TABLA_NA.setHorizontalHeaderLabels(["DATO", " INTRODUSCA"])
        # COLUMNA 1                    F,C
        HEADER = ["TIPO DE FRUTA: ", "FRUTA: ", "CANTIDAD: ", "UNIDADES: "]
        CONTADOR_C = 0
        CONTADOR_F = 0
        for CONTENIDO in HEADER:
            item = QTableWidgetItem(CONTENIDO)
            item.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
            self.TABLA_NA.setItem(CONTADOR_F, CONTADOR_C, QTableWidgetItem(item))
            CONTADOR_F = CONTADOR_F + 1

        def LIMPIAR():
            for i in range(4):
                self.TABLA_NA.setItem(i,1, QTableWidgetItem(""))
        def REGRESAR():
            LIMPIAR()
            self.SW_ALMACEN.setCurrentIndex(0) 
        def GUARDAR():
            # AGREGAR MAS DATOS PARA PODER CREAR EL id DEL REGISTRO Y PODER CONSULTARLO -------------------------------importante
            DATA = []
            for i in range(4):
                DATA.append(self.TABLA_NA.item(i,1).text())
            
            FLAGS = ["TIPO_DE_FRUTA", "FRUTA", "CANTIDAD", "UNIDADES"]
            try:
                self.bd.cursor.execute(f"INSERT INTO DATA_ALMACEN ({','.join(FLAGS)}) VALUES (%s,%s,%s,%s)", DATA)
                self.bd.conexion.commit()
                self.bd.cursor.execute("INSERT INTO IDS_ALMACEN (ID_REGISTRO) VALUES (%s)", (str('_'.join([DATA[0], DATA[1],DATA[2],DATA[3]])), ))
                self.bd.conexion.commit()
            except Exception as e:
                self.bd.conexion.rollback()
                print(f"NO SE PUDIERON GUARDAR LOS DATOS EN DATA_ALMACEN: {e}")
                
            LIMPIAR()
            
            
            self.bd.cursor.execute("SELECT * FROM IDS_ALMACEN")
            REGISTROS = self.bd.cursor.fetchall()
            self.LISTA_AA.clear()
            self.LISTA_9.clear()
            for ID in REGISTROS:
              self.LISTA_9.addItem(ID[1])
              self.LISTA_AA.addItem(ID[1])

        def RETORNO_MENU_PRINCIPAL():
            LIMPIAR()
            self.SW_ALMACEN.setCurrentIndex(0)
            self.SW.setCurrentIndex(0)
        
        # VENTOS POSIBLES EN LA PAGINA NUEVA FRUTA
        self.B_NA_REGRESAR.clicked.connect(REGRESAR)
        self.B_NA_GUARDAR.clicked.connect(GUARDAR)
        self.B_NA_MP.clicked.connect(RETORNO_MENU_PRINCIPAL)

    def ver_almacen(self):
        self.bd.cursor.execute("SELECT * FROM IDS_ALMACEN")
        REGISTROS = self.bd.cursor.fetchall()
        
        for ID in REGISTROS:
            self.LISTA_9.addItem(ID[1])
        
        # LEER REGISTRO CON DATOS DEL id SELECCIONADO
        def LEER_REGISTRO(item):
            ITEM = item.text()
            ITEMS = ITEM.split("_")
            self.ITEM_GLOBAL_AF = item.text()
            
            try: 
                self.bd.cursor.execute("SELECT * FROM DATA_ALMACEN WHERE TIPO_DE_FRUTA = %s AND FRUTA = %s AND CANTIDAD = %s AND UNIDADES = %s", tuple(ITEMS))
            except Exception as e:
                print(f"PROBLEMA AL INTENTAR ABRIR EL REGISTRO CON NOMBRE: {ITEM}, ERROR: {e}")
                self.SW_ALMACEN.setCurrentIndex(0)

            REGISTRO = self.bd.cursor.fetchall()
            self.CONTENIDO_GLOBAL = REGISTRO[0][1:5]
            #print(REGISTRO)
            
            for INFORMACION in REGISTRO:
                # RECORDAR QUE EL NOMBRE DE FRUTA NO SERA EL MISMO LARGO, POR LO QUE SE VERA DESALINEADO -------------------------------importante
                self.L_VA_INFORMACION_1.setText(INFORMACION[1])
                self.L_VA_INFORMACION_2.setText(INFORMACION[2])
                self.L_VA_INFORMACION_3.setText(INFORMACION[3])
                self.L_VA_INFORMACION_4.setText(INFORMACION[4])

        def VA_LIMPIAR():
            self.L_VA_INFORMACION_1.setText("")
            self.L_VA_INFORMACION_2.setText("")
            self.L_VA_INFORMACION_3.setText("")
            self.L_VA_INFORMACION_4.setText("")

        def VA_REGRESAR():
            VA_LIMPIAR()
            self.SW_ALMACEN.setCurrentIndex(0) 

        def VA_REGRESAR_MP():
            VA_REGRESAR()
            self.SW_ALMACEN.setCurrentIndex(0)
            self.SW.setCurrentIndex(0)

        def VA_ELIMINAR_REGISTRO():
            self.bd.cursor.execute("DELETE FROM data_almacen WHERE TIPO_DE_FRUTA = %s AND FRUTA = %s AND CANTIDAD = %s AND UNIDADES = %s", (self.CONTENIDO_GLOBAL[0], self.CONTENIDO_GLOBAL[1],self.CONTENIDO_GLOBAL[2], self.CONTENIDO_GLOBAL[3]))
            self.bd.conexion.commit()
            self.bd.cursor.execute("DELETE FROM IDS_almacen WHERE ID_REGISTRO = %s", (self.ITEM_GLOBAL_AF,))
            self.bd.conexion.commit()

            # ACTUALIZAMOS LA LISTA PARA QUE YA NO APARESCA EL REGISTRO ELIMINADO 
            self.bd.cursor.execute("SELECT * FROM ids_almacen")
            REGISTROS = self.bd.cursor.fetchall()
            self.LISTA_9.clear()
            for ID in REGISTROS:
              self.LISTA_9.addItem(ID[1])
            # LIMPIAMOS LOS CUADROS 
            VA_LIMPIAR()


        # EVENTOS DE VER FRUTAS
        self.LISTA_9.itemClicked.connect(LEER_REGISTRO)
        self.B_VA_REGRESAR.clicked.connect(VA_REGRESAR)
        self.B_VA_ELIMINAR.clicked.connect(VA_ELIMINAR_REGISTRO)
        self.B_VA_MENU_PRINCIPAL.clicked.connect(VA_REGRESAR_MP)

    def actualizar_almacen(self):
        self.bd.cursor.execute("""
        CREATE TABLE IF NOT EXISTS DATA_ALMACEN (
            ID INT AUTO_INCREMENT PRIMARY KEY,
            TIPO_DE_FRUTA VARCHAR(100),
            FRUTA VARCHAR(100),
            CANTIDAD VARCHAR(100),
            UNIDADES VARCHAR(100)
        )
        """)
        self.bd.cursor.execute("""
        CREATE TABLE IF NOT EXISTS IDS_ALMACEN (
            ID INT AUTO_INCREMENT PRIMARY KEY,
            ID_REGISTRO VARCHAR(100)
        )
        """)
        self.bd.cursor.execute("SELECT * FROM ids_almacen")
        
        REGISTROS = self.bd.cursor.fetchall()
        for ID in REGISTROS:
            self.LISTA_AA.addItem(ID[1])

        self.TABLA_AA.setRowCount(4)
        self.TABLA_AA.setColumnCount(2)
        self.TABLA_AA.setColumnWidth(0, 150)
        self.TABLA_AA.setColumnWidth(1, 250)
        # DIMENCION DE LO ALTO 
        for i in range(4):
            self.TABLA_AA.setRowHeight(i, 30)

        self.TABLA_AA.setHorizontalHeaderLabels(["DATO", " INTRODUSCA"])

        # COLUMNA 1                    F,C
        HEADER = ["TIPO DE FRUTA: ", "FRUTA: ", "CANTIDAD: ", "UNIDADES: "]
        CONTADOR_C = 0
        CONTADOR_F = 0
        for CONTENIDO in HEADER:
            item = QTableWidgetItem(CONTENIDO)
            item.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
            self.TABLA_AA.setItem(CONTADOR_F, CONTADOR_C, QTableWidgetItem(item))
            CONTADOR_F = CONTADOR_F + 1
        
        # MOSTRAMOS LOS DATOS QUE TIENE EL REGISTRO SELECCIONADO
        
        def AA_LEER_REGISTRO(item):
            self.ITEM_GLOBAL_AF = item.text()
            ITEM = item.text()
            ITEMS = ITEM.split("_")
            self.bd.cursor.execute("SELECT * FROM DATA_ALMACEN WHERE TIPO_DE_FRUTA = %s AND FRUTA = %s AND CANTIDAD = %s AND UNIDADES = %s", tuple(ITEMS))
            REGISTRO = self.bd.cursor.fetchall()

            CONTENIDO = REGISTRO[0][1:5]
            print(CONTENIDO)
            
            self.CONTENIDO_GLOBAL = CONTENIDO
            for i, fila in enumerate(CONTENIDO):
                item = QTableWidgetItem(str(fila))
                self.TABLA_AA.setItem(i, 1, item)

        def AA_ACTUALIZAR():
            # AGREGAR MAS DATOS PARA PODER CREAR EL id DEL REGISTRO Y PODER CONSULTARLO -------------------------------importante
            print(self.CONTENIDO_GLOBAL)
            print(self.ITEM_GLOBAL_AF)
            DATA = []
            for i in range(4):
                DATA.append(self.TABLA_AA.item(i,1).text())
            
            self.bd.cursor.execute("""
                UPDATE data_almacen
                SET TIPO_DE_FRUTA = %s, FRUTA = %s, CANTIDAD = %s, UNIDADES = %s
                WHERE TIPO_DE_FRUTA = %s AND FRUTA = %s AND CANTIDAD = %s AND UNIDADES = %s
            """, (DATA[0], DATA[1], DATA[2], DATA[3], self.CONTENIDO_GLOBAL[0], self.CONTENIDO_GLOBAL[1], self.CONTENIDO_GLOBAL[2], self.CONTENIDO_GLOBAL[3]))
            self.bd.conexion.commit()

            NUEVO_ID = str('_'.join([DATA[0], DATA[1], DATA[2], DATA[3]]))
            self.bd.cursor.execute("""
                UPDATE ids_almacen
                SET ID_REGISTRO = %s
                WHERE ID_REGISTRO = %s
            """, (NUEVO_ID, self.ITEM_GLOBAL_AF))
            self.bd.conexion.commit()

            # ACTUALIZAMOS LA LISTA AF y LISTA 5
            self.LISTA_AA.clear()
            self.LISTA_9.clear()
            self.bd.cursor.execute("SELECT * FROM ids_almacen")
            REGISTROS = self.bd.cursor.fetchall()
            for ID in REGISTROS:
              self.LISTA_AA.addItem(ID[1])
              self.LISTA_9.addItem(ID[1])

        def RETORNO_MENU_PRINCIPAL():
            self.SW_ALMACEN.setCurrentIndex(0)
            self.SW.setCurrentIndex(0)
        
        # VENTOS POSIBLES EN LA PAGINA ACTUALIZAR FRUTA
        self.LISTA_AA.itemClicked.connect(AA_LEER_REGISTRO)
        self.B_AA_GUARDAR.clicked.connect(AA_ACTUALIZAR)
        self.B_AA_CANCELAR.clicked.connect(RETORNO_MENU_PRINCIPAL)
 

# MAIN
def main():
    
    app = QtWidgets.QApplication(sys.argv)
    ventana = VentanaAcceso()
    ventana.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()

