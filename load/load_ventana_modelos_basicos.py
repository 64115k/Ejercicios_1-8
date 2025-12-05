from PyQt5 import QtWidgets,uic
from PyQt5 import QtCore
from PyQt5.QtCore import QPropertyAnimation
import os
from groq import Groq
from dotenv import load_dotenv
import google.generativeai as genai

class Load_ventana_modelos_basicos(QtWidgets.QDialog):
    def __init__(self):
        super().__init__()
        #cargar la interfaz UI
        uic.loadUi("interfaces/ventana_modelos_basicos.ui",self)
        self.show()

        #
        #3.- Configurar contenedores
        #
        #eliminar barra y de titulo - opacidad
        self.setWindowFlag(QtCore.Qt.FramelessWindowHint)
        self.setWindowOpacity(1)
        #Cerrar ventana
        self.boton_salir.clicked.connect(lambda: self.close())
        # mover ventana
        self.frame_superior.mouseMoveEvent = self.mover_ventana
        #menu lateral
        self.boton_menu.clicked.connect(self.mover_menu)

        #Botones para cambiar de página
        self.boton_basico.clicked.connect(lambda: self.stackedWidget.setCurrentWidget(self.page_basicos))
        self.boton_historial.clicked.connect(lambda: self.stackedWidget.setCurrentWidget(self.page_historial))
        self.boton_chat.clicked.connect(lambda: self.stackedWidget.setCurrentWidget(self.page_chat))

        load_dotenv()

        #Ejercicio básico
        genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
        self.modelo_basico = genai.GenerativeModel("gemini-flash-latest")

        #Ejercicio historial los 5 promts
        self.modelo_historial = Groq(api_key = os.getenv("GROQ_API_KEY"))
        self.historial=[]

        #Ejercicio Chat 
        self.modelo_chat = genai.GenerativeModel("gemini-2.5-flash").start_chat(history=[])

        self.pushButton_6.clicked.connect(self.ejercicio_basico)
        self.pushButton_7.clicked.connect(self.ejercicio_historial)
        self.pushButton_8.clicked.connect(self.ejercicio_chat)
    

    def ejercicio_basico(self):
        pregunta = self.lineEdit.text().strip()
        if not pregunta:
            return
        
        self.textEdit.append(f"\nUsuario: {pregunta}")
        resp = self.modelo_basico.generate_content(pregunta).text

        self.textEdit.append(f"Gemini: {resp}")
        self.lineEdit.clear()

    def ejercicio_historial(self):
        prompts = 5
        pregunta = self.lineEdit_2.text().strip()
        if not pregunta:
            return
        
        self.textEdit_2.append(f"\nUsuario: {pregunta}")
        self.historial.append({"role": "user", "content": pregunta})

        resp = self.modelo_historial.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=self.historial
        ).choices[0].message.content
        
        self.textEdit_2.setText(f"Gemini: {resp}")
        self.historial.append({"role": "assistant", "content": resp})
        

        num_user_prompts = len([msg for msg in self.historial if msg["role"] == "user"])
        if num_user_prompts >= prompts:
            self.textEdit_2.append("\nLímite de prompts 5: La conversación se reiniciará.\n")
            self.historial = []

        self.lineEdit_2.clear()

    def ejercicio_chat(self):
        pregunta = self.lineEdit_3.text().strip()
        if not pregunta:
            return
        
        self.textEdit_3.append(f"\nUsuario: {pregunta}")
        self.textEdit_3.append(f"Gemini: {self.modelo_chat.send_message(pregunta).text}")
        self.lineEdit_3.clear()

        # 6.- mover ventana
    def mousePressEvent(self, event):
        self.clickPosition = event.globalPos()
    def mover_ventana(self, event):
        if self.isMaximized() == False:			
            if event.buttons() == QtCore.Qt.LeftButton:
                self.move(self.pos() + event.globalPos() - self.clickPosition)
                self.clickPosition = event.globalPos()
                event.accept()

        if event.globalPos().y() <=20:
            self.showMaximized()
        else:
            self.showNormal()

    #7.- Mover menú
    def mover_menu(self):
        if True:			
            width = self.frame_lateral.width()
            widthb = self.boton_menu.width()
            normal = 0
            if width==0:
                extender = 200
                self.boton_menu.setText("Menú")
            else:
                extender = normal
                self.boton_menu.setText("")
                
            self.animacion = QPropertyAnimation(self.frame_lateral, b'minimumWidth')
            self.animacion.setDuration(300)
            self.animacion.setStartValue(width)
            self.animacion.setEndValue(extender)
            self.animacion.setEasingCurve(QtCore.QEasingCurve.InOutQuart)
            self.animacion.start()
            
            self.animacionb = QPropertyAnimation(self.boton_menu, b'minimumWidth')
            self.animacionb.setStartValue(width)
            self.animacionb.setEndValue(extender)
            self.animacionb.setEasingCurve(QtCore.QEasingCurve.InOutQuart)
            self.animacionb.start()