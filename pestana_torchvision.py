import tkinter as tk
from tkinter import ttk, filedialog
from PIL import Image, ImageTk
import torchvision.transforms.v2 as v2

# Heredamos de ttk.Frame para que este archivo sea literalmente "la pestaña"
class PestanaTorchvision(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        
        # Aquí guardaremos la imagen que el usuario abra
        self.imagen_original_pil = None
        
        # 1. Crear el diseño de la pestaña
        self.crear_interfaz()

    def crear_interfaz(self):
        # --- Columna Izquierda ---
        frame_izquierda = tk.Frame(self, bg="#f0f0f0", width=250)
        frame_izquierda.pack(side="left", fill="y", padx=10, pady=10)
        frame_izquierda.pack_propagate(False)

        # Botón Abrir
        btn_abrir = tk.Button(frame_izquierda, text="Abrir Imagen", font=("Arial", 12, "bold"), bg="lightblue", command=self.abrir_imagen)
        btn_abrir.pack(pady=10, fill="x")

        # Bucle para crear los 10 botones
        for i in range(1, 11):
            btn = tk.Button(
                frame_izquierda, 
                text=f"Botón E{i}", 
                command=lambda num=i: self.ejecutar_transformacion(num)
            )
            btn.pack(pady=3, fill="x")

        # --- Columna Derecha (Paneles) ---
        frame_derecha = tk.Frame(self)
        frame_derecha.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        self.lbl_pb1 = tk.Label(frame_derecha, text="PB1 (Imagen Original)", bg="gray", fg="white", relief="sunken")
        self.lbl_pb1.pack(side="top", fill="both", expand=True, pady=(0, 10))

        self.lbl_pb2 = tk.Label(frame_derecha, text="PB2 (Imagen Transformada)", bg="gray", fg="white", relief="sunken")
        self.lbl_pb2.pack(side="bottom", fill="both", expand=True, pady=(10, 0))

    # --- LÓGICA DE LOS BOTONES ---
    
    def abrir_imagen(self):
        ruta = filedialog.askopenfilename(
            title="Seleccionar imagen",
            filetypes=[("Archivos de Imagen", "*.png *.jpg *.jpeg *.bmp")]
        )
        if ruta:
            self.imagen_original_pil = Image.open(ruta)
            self.mostrar_imagen(self.imagen_original_pil, self.lbl_pb1)
            self.lbl_pb2.config(image="", text="PB2 (Imagen Transformada)")

    def ejecutar_transformacion(self, numero):
        if self.imagen_original_pil is None:
            print("Primero debes abrir una imagen.")
            return
        
        img = self.imagen_original_pil
        resultado = img

        # Aplicamos la transformación de torchvision según el botón
        try:
            if numero == 1: resultado = v2.Grayscale()(img)
            elif numero == 2: resultado = v2.RandomHorizontalFlip(p=1.0)(img)
            elif numero == 3: resultado = v2.RandomRotation(degrees=(45, 45))(img)
            elif numero == 4: resultado = v2.GaussianBlur(kernel_size=(7, 7))(img)
            elif numero == 5: resultado = v2.ColorJitter(brightness=0.5, contrast=0.5)(img)
            elif numero == 6: resultado = v2.functional.invert(img)
            elif numero == 7: resultado = v2.RandomPosterize(bits=2, p=1.0)(img)
            elif numero == 8: resultado = v2.RandomAdjustSharpness(sharpness_factor=5, p=1.0)(img)
            elif numero == 9:
                ancho, alto = img.size
                resultado = v2.CenterCrop(size=(alto // 2, ancho // 2))(img)
            elif numero == 10: resultado = v2.RandomSolarize(threshold=128, p=1.0)(img)
            
            # Mostrar en PB2
            self.mostrar_imagen(resultado, self.lbl_pb2)
            
        except Exception as e:
            print(f"Error en la transformación {numero}: {e}")

    def mostrar_imagen(self, imagen_pil, label):
        img_copia = imagen_pil.copy()
        img_copia.thumbnail((450, 280))
        foto = ImageTk.PhotoImage(img_copia)
        label.config(image=foto, text="")
        label.image = foto # Mantener referencia para que no se borre