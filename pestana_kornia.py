import tkinter as tk
from tkinter import ttk, filedialog
import numpy as np
import kornia
from PIL import Image, ImageTk


class PestanaKornia(ttk.Frame):
    NOMBRES = [
        "Bordes Canny", "Laplaciano", "Desenfoque de movimiento",
        "Rotar 45°", "Ecualización CLAHE", "Corrección gamma",
        "Saturación alta", "Máscara de enfoque", "Perspectiva aleatoria",
        "Dilatación morfológica"
    ]

    def __init__(self, parent):
        super().__init__(parent)
        self.imagen_original_pil = None
        self.crear_interfaz()

    def crear_interfaz(self):
        # COL IZQUIERDA (botones)
        izquierda = tk.Frame(self, bg="#f0f0f0", width=250)
        izquierda.pack(side="left", fill="y", padx=10, pady=10)
        izquierda.pack_propagate(False)

        tk.Button(izquierda, text="Abrir Imagen", font=("Arial", 12, "bold"),
                  bg="lightblue", command=self.abrir_imagen).pack(pady=10, fill="x")

        for numero, nombre in enumerate(self.NOMBRES, 1):
            tk.Button(izquierda, text=f"{numero}. {nombre}",
                      command=lambda n=numero: self.ejecutar_transformacion(n)
                      ).pack(pady=3, fill="x")

        # COL DERECHA (PB1 y PB2)
        derecha = tk.Frame(self)
        derecha.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        self.lbl_pb1 = tk.Label(derecha, text="PB1 (Imagen Original)",
                                bg="gray", fg="white", relief="sunken")
        self.lbl_pb1.pack(side="top", fill="both", expand=True, pady=(0, 10))

        self.lbl_pb2 = tk.Label(derecha, text="PB2 (Imagen Transformada)",
                                bg="gray", fg="white", relief="sunken")
        self.lbl_pb2.pack(side="bottom", fill="both", expand=True, pady=(10, 0))

    # Abrir imagen y mostrarla en PB1
    def abrir_imagen(self):
        ruta = filedialog.askopenfilename(
            title="Seleccionar imagen",
            filetypes=[("Archivos de imagen", "*.png *.jpg *.jpeg *.bmp")]
        )
        if ruta:
            self.imagen_original_pil = Image.open(ruta).convert("RGB")
            self.mostrar_imagen(self.imagen_original_pil, self.lbl_pb1)
            self.lbl_pb2.config(image="", text="PB2 (Imagen Transformada)")

    def ejecutar_transformacion(self, numero):
        if self.imagen_original_pil is None:
            print("Primero debes abrir una imagen.")
            return

        try:
            # PIL -> Tensor de Kornia
            x = kornia.utils.image_to_tensor(np.array(self.imagen_original_pil)).float()
            x = x.unsqueeze(0) / 255.0

            if numero == 1:
                resultado = kornia.filters.canny(kornia.color.rgb_to_grayscale(x))[0]
            elif numero == 2:
                resultado = kornia.filters.laplacian(kornia.color.rgb_to_grayscale(x), 5)
                resultado = resultado.abs() * 3
            elif numero == 3:
                resultado = kornia.filters.motion_blur(x, 21, 45.0, 0.0)
            elif numero == 4:
                resultado = kornia.augmentation.RandomRotation(degrees=(45.0, 45.0), p=1.0)(x)
            elif numero == 5:
                resultado = kornia.enhance.equalize_clahe(x, clip_limit=4.0, grid_size=(8, 8))
            elif numero == 6:
                resultado = kornia.enhance.adjust_gamma(x, gamma=0.5)
            elif numero == 7:
                resultado = kornia.enhance.adjust_saturation(x, 2.5)
            elif numero == 8:
                resultado = kornia.filters.unsharp_mask(x, (9, 9), (2.5, 2.5))
            elif numero == 9:
                resultado = kornia.augmentation.RandomPerspective(0.5, p=1.0)(x)
            else:
                resultado = kornia.morphology.dilation(x, x.new_ones(5, 5))

            self.mostrar_imagen(self.a_pil(resultado), self.lbl_pb2)

        except Exception as e:
            print(f"Error en la transformación {numero}: {e}")

    @staticmethod
    def a_pil(x):
        # Tensor de Kornia -> imagen PIL
        x = x.detach().cpu().clamp(0, 1)
        if x.dim() == 4:
            x = x.squeeze(0)
        arr = kornia.utils.tensor_to_image(x)   # numpy (H, W, 3) o (H, W)
        return Image.fromarray((arr * 255).astype("uint8"))

    @staticmethod
    def mostrar_imagen(imagen, etiqueta):
        copia = imagen.copy()
        copia.thumbnail((450, 280))
        foto = ImageTk.PhotoImage(copia)
        etiqueta.config(image=foto, text="")
        etiqueta.image = foto  