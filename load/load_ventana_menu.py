from PyQt5 import QtWidgets,uic
from load.load_ventana_modelos_basicos import Load_ventana_modelos_basicos
from load.load_ventana_langchain import Load_ventana_langchain

class Load_ventana_menu(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        #cargar la interfaz UI
        uic.loadUi("interfaces/ventana_menu.ui",self)
        #maximizar la ventana
        self.showMaximized()

        #crear las conexiones para los eventos del menu
        self.actionBasicos.triggered.connect(self.abrirVentanaBasicos)
        self.actionLangChain.triggered.connect(self.abrirVentanaLangchain)
        self.actionSalir.triggered.connect(self.cerrarVentana)

    def abrirVentanaBasicos(self):
        self.basicos=Load_ventana_modelos_basicos()
        self.basicos.exec_()

    def abrirVentanaLangchain(self):
        self.lang=Load_ventana_langchain()
        self.lang.exec_()

    def cerrarVentana(self):
        self.close()