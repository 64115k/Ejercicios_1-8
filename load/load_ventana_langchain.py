import os, json
from dotenv import load_dotenv
from PyQt5 import QtWidgets,uic
from PyQt5 import QtCore
from PyQt5.QtCore import QPropertyAnimation
import logging
from PyQt5.QtWidgets import QFileDialog

from langchain_groq import ChatGroq
#from langchain.chains import LLMChain
from langchain_core.prompts import PromptTemplate
from langchain_core.prompts import ChatPromptTemplate
#from langchain_google_genai import ChatGoogleGenerativeAI

from langchain_core.output_parsers import StrOutputParser
#from langchain.memory import ConversationBufferMemory
from langchain_core.messages import HumanMessage, AIMessage
from langchain_community.chat_message_histories import ChatMessageHistory
#from langchain.memory import ConversationBufferMemory

from langchain_core.messages import HumanMessage, AIMessage
from langchain_community.embeddings import GPT4AllEmbeddings

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import GPT4AllEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.runnables import RunnablePassthrough


from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.runnables import RunnablePassthrough


class Load_ventana_langchain(QtWidgets.QDialog):
    def __init__(self):
        super().__init__()
        #cargar la interfaz UI
        uic.loadUi("interfaces/ventana_langchain.ui",self)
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

        #INICIA
        logging.getLogger("absl").setLevel(logging.ERROR)
        logging.getLogger("grpc").setLevel(logging.ERROR)
        
        load_dotenv()
        os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY")

        # llama-3.1-8b-instant
        self.llm = ChatGroq(
            model="llama-3.1-8b-instant",  
            temperature=0.7
        )
        
        self.boton_ejemplo1.clicked.connect(lambda: self.stackedWidget.setCurrentIndex(0))
        self.boton_ejemplo2.clicked.connect(lambda: self.stackedWidget.setCurrentIndex(1))
        self.boton_ejemplo3.clicked.connect(lambda: self.stackedWidget.setCurrentIndex(2))
        self.boton_ejemplo4.clicked.connect(lambda: self.stackedWidget.setCurrentIndex(3))
        self.boton_ejemplo5.clicked.connect(lambda: self.stackedWidget.setCurrentIndex(4))
        self.boton_ejemplo6.clicked.connect(lambda: self.stackedWidget.setCurrentIndex(5))
        self.boton_ejemplo7.clicked.connect(lambda: self.stackedWidget.setCurrentIndex(6))
        self.boton_ejemplo8.clicked.connect(lambda: self.stackedWidget.setCurrentIndex(7))


        self.boton_ejercicio1.clicked.connect(self.ejercicio1)
        self.boton_ejercicio2.clicked.connect(self.ejercicio2)
        self.boton_ejercicio3.clicked.connect(self.ejercicio3)
        self.boton_ejercicio4.clicked.connect(self.ejercicio4)
        self.boton_ejercicio5.clicked.connect(self.ejercicio5)
        self.boton_ejercicio6.clicked.connect(self.ejercicio6)
        self.boton_ejercicio7.clicked.connect(self.ejercicio7)
        self.boton_ejercicio8.clicked.connect(self.ejercicio8)
        self.boton_pdf.clicked.connect(self.seleccionar_pdf)

#-------------------------------------------------------------------------

#E J E R C I C I O  1
    def ejercicio1(self):
        tema = self.lineEdit.text()
        prompt = PromptTemplate(
            input_variables=["tema"],
            template="Explíca el tema de manera clara: {tema}"
        )
        chain = prompt | self.llm

        respuesta = chain.invoke({"tema": tema})
        self.textEdit.setText(respuesta.content)
        self.lineEdit.clear()


       
#E J E R C I C I O  2
    def ejercicio2(self):
        tema = self.lineEdit_3.text()

        prompt_resumen = PromptTemplate.from_template("Resume el siguiente texto: {input}")
        prompt_traduccion = PromptTemplate.from_template("Tradúcelo a " + self.lineEdit_Idi1.text() + ": {input}")

        chain_resumen = prompt_resumen | self.llm
        chain_traduccion = prompt_traduccion | self.llm

        chain_final = chain_resumen | chain_traduccion

        resultado = chain_final.invoke(tema)
        texto_final = resultado.content if hasattr(resultado, "content") else str(resultado)

        self.textEdit_3.setText(texto_final.strip())
        
    

#E J E R C I C I O  3
    def ejercicio3(self):
        input_texto = self.lineEdit_2.text()
        idioma = self.lineEdit_Idi2.text()

        prompt_resumen = PromptTemplate.from_template("Resume el siguiente texto: {input}")
        prompt_traduccion = PromptTemplate.from_template(f"Tradúcelo al {idioma}: {{input}}")

        chain = prompt_resumen | self.llm | prompt_traduccion | self.llm

        resultado = chain.invoke(input_texto)
        texto_final = resultado.content if hasattr(resultado, "content") else str(resultado)

        self.textEdit_2.setText(texto_final.strip())
      


#E J E R C I C I O  4
    def ejercicio4(self):
        input_texto = self.lineEdit_4.text()

        prompt = PromptTemplate.from_template(
            "Resume el siguiente texto en una oración clara y concisa:\n\n{input}"
        )

        parser = StrOutputParser()

        chain = prompt | self.llm | parser

        resultado = chain.invoke(input_texto)

        self.textEdit_4.setText(resultado)
        


#E J E R C I C I O  5
    def ejercicio5(self):
        tema = self.lineEdit_5.text()
        idioma = self.lineEdit_Idi3.text()

        prompt_resumen = PromptTemplate.from_template("Resume el siguiente texto: {input}")
        prompt_traduccion = PromptTemplate.from_template(f"Tradúcelo a {idioma}: {{input}}")

        chain = prompt_resumen | self.llm | prompt_traduccion | self.llm | StrOutputParser()

        resultado = chain.invoke(tema)

        self.textEdit_5.setText(resultado)

#E J E R C I C I O  6
    def ejercicio6(self):
        if not hasattr(self, "historial_6"):
            self.historial_6 = [("system", "Eres un asistente útil y recuerdas toda la conversación.")]

        texto = self.lineEdit_6.text().strip()
        if not texto:
            return

        self.historial_6.append(("human", texto))

        messages = []
        for tipo, contenido in self.historial_6:
            if tipo in ["system", "human", "ai"]:
                messages.append((tipo, contenido))

        response = self.llm.invoke(messages)
        respuesta = response.content
        self.historial_6.append(("ai", respuesta))

        self.textEdit_6.setText(respuesta)
        self.lineEdit_6.clear()

#E J E R C I C I O  7
    def ejercicio7(self):
        MEMORY_FILE = "memoria_ejemplo7.json"

        if not hasattr(self, "historial_7"):
            self.historial_7 = [("system", "Eres un asistente amable que recuerda todo lo dicho.")]
            self.cargar_memoria_7(MEMORY_FILE)

        texto = self.lineEdit_7.text().strip()
        if not texto:
            return

        self.historial_7.append(("human", texto))
        messages = [(t, c) for t, c in self.historial_7]

        response = self.llm.invoke(messages)
        respuesta = response.content
        self.historial_7.append(("ai", respuesta))

        self.textEdit_7.setText(respuesta)
        self.guardar_memoria_7(MEMORY_FILE)
        self.lineEdit_7.clear()

    def guardar_memoria_7(self, archivo):
        try:
            datos = [{"tipo": t, "texto": c} for t, c in self.historial_7 if t != "system"]
            with open(archivo, "w", encoding="utf-8") as f:
                json.dump(datos, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print("Error guardando memoria:", e)

    def cargar_memoria_7(self, archivo):
        if os.path.exists(archivo):
            try:
                with open(archivo, "r", encoding="utf-8") as f:
                    datos = json.load(f)
                    for item in datos:
                        if item["tipo"] in ["human", "ai"]:
                            self.historial_7.append((item["tipo"], item["texto"]))
            except Exception as e:
                print("Error cargando memoria:", e)

#E J E R C I C I O  8
    def ejercicio8(self):
            pregunta = self.lineEdit_8.text().strip()
            if not pregunta:
                self.textEdit_8.setPlainText("Escribe una pregunta...")
                return

            if not hasattr(self, 'rag_chain_ej8'):
                self.textEdit_8.setPlainText("Primero selecciona un PDF usando el botón 'Seleccionar PDF'.")
                return

            try:
                self.textEdit_8.setPlainText("Buscando en el documento...")
                QtWidgets.QApplication.processEvents()

                respuesta = self.rag_chain_ej8.invoke(pregunta)
                self.textEdit_8.setPlainText(respuesta)

                scrollbar = self.textEdit_8.verticalScrollBar()
                scrollbar.setValue(scrollbar.maximum())

            except Exception as e:
                self.textEdit_8.setPlainText(f"Error: {str(e)}")
            
            self.lineEdit_8.clear()

        
    def seleccionar_pdf(self):
        opciones = QtWidgets.QFileDialog.Options()
        archivo, _ = QtWidgets.QFileDialog.getOpenFileName(
            self,
            "Seleccionar PDF",
            "",
            "Archivos PDF (.pdf);;Todos los archivos ()",
            options=opciones
        )

        if not archivo:
            return  

        pdf_path = archivo
        nombre_archivo = os.path.basename(pdf_path).replace(".pdf", "").replace(" ", "_")
        index_path = f"faiss_index_{nombre_archivo}"

        
        self.textEdit_8.setPlainText(
            "Cargando PDF y generando embeddings locales...\n"
            "La primera vez descarga ~45 MB (rápido, 10-20 seg)."
        )
        self.textEdit_8.setText(f"PDF: {os.path.basename(pdf_path)}")
        QtWidgets.QApplication.processEvents()

        try:
            
            loader = PyPDFLoader(pdf_path)
            pages = loader.load()

            
            splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
            docs = splitter.split_documents(pages)

            
            embeddings = GPT4AllEmbeddings(
                model_name="all-MiniLM-L6-v2.gguf2.f16.gguf",  
                gpt4all_kwargs={'allow_download': 'True'}       
            )

            
            if os.path.exists(index_path):
                vectorstore = FAISS.load_local(
                    index_path, 
                    embeddings, 
                    allow_dangerous_deserialization=True
                )
                print(f"Índice FAISS cargado desde: {index_path}")
            else:
                vectorstore = FAISS.from_documents(docs, embeddings)
                vectorstore.save_local(index_path)
                print(f"Índice FAISS creado y guardado en: {index_path}")

            retriever = vectorstore.as_retriever(search_kwargs={"k": 4})

            template = """
            Eres un asistente experto que responde SOLO con base en el contenido del documento.
            Si no encuentras la información, responde exactamente: "No encontré esa información en el documento."

            Contexto relevante:
            {context}

            Pregunta del usuario:
            {question}

            Respuesta clara y precisa:"""

            prompt = ChatPromptTemplate.from_messages([("human", template)])

            self.rag_chain_ej8 = (
                {"context": retriever, "question": RunnablePassthrough()}
                | prompt
                | self.llm
                | StrOutputParser()
            )

            
            self.textEdit_8.setPlainText(
                f"¡PDF cargado correctamente! \n\n"
                f"Documento: {os.path.basename(pdf_path)}\n"
                f"Páginas: {len(pages)} | Fragmentos: {len(docs)}\n"
                f"Modelo: all-MiniLM-L6-v2.gguf2.f16.gguf (local)\n\n"
                f"¡Ya puedes hacer preguntas!"
            )

        except Exception as e:
            import traceback
            error_msg = traceback.format_exc()
            self.textEdit_8.setPlainText(
                f"Error al procesar el PDF:\n{str(e)}\n\nDetalle:\n{error_msg[:500]}..."  
            )
            self.textEdit_8.setText("Error al cargar")
            print(error_msg)
        




#---------------------------------------------------------------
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