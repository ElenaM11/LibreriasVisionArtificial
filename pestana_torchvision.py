from tkinter import filedialog, messagebox
from PIL import Image
import torchvision.transforms.v2 as v2
from diseno_torchvision import DisenoTorchvision

# Rangos permitidos por cada control: número
RANGOS = {
    3:  ("Brillo", 0.1, 2.0, False),
    4:  ("Contraste", 0.1, 2.0, False),
    5:  ("Nitidez", 0.0, 5.0, False),
    6:  ("Solarizar (umbral)", 0, 255, False),
    7:  ("Desenfoque (kernel)", 3, 15, True),
    8:  ("Posterizar (bits)", 1, 8, True),
    9:  ("Rotación (grados)", 0, 180, False),
    10: ("Recorte Central (%)", 10, 90, False),
}


class PestanaTorchvision(DisenoTorchvision):
    def __init__(self, parent):
        super().__init__(parent)

        # Cada número de botón apunta a su función de transformación
        self.transformaciones = {
            1: self.escala_grises,
            2: self.invertir_colores,
            3: self.brillo,
            4: self.contraste,
            5: self.nitidez,
            6: self.solarizar,
            7: self.desenfoque,
            8: self.posterizar,
            9: self.rotacion,
            10: self.recorte_central,
        }
        self.conectar_eventos()

    def conectar_eventos(self):
        # Conectar el botón de Abrir
        self.btn_abrir.comando = self.abrir_imagen

        # Conectar los 10 botones: cada uno llama a ejecutar_transformacion con su número
        for id_btn, btn in self.botones.items():
            btn.comando = lambda num=id_btn: self.ejecutar_transformacion(num)

    def abrir_imagen(self):
        ruta = filedialog.askopenfilename(title="Seleccionar imagen", filetypes=[("Imágenes", "*.png *.jpg *.jpeg *.bmp")])
        if not ruta:
            return
        try:
            # convert("RGB") evita errores con PNG transparentes o imágenes de paleta
            imagen = Image.open(ruta).convert("RGB")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir la imagen:\n{e}")
            return
        self.set_imagen_original(imagen)

    def ejecutar_transformacion(self, numero):
        if self.img_original is None:
            messagebox.showwarning("Sin imagen", "Primero abre una imagen.")
            return

        try:
            # Busca la función del botón y la aplica a la imagen original
            resultado = self.transformaciones[numero](self.img_original)

            # Enviar la imagen resultante al diseño
            self.set_imagen_resultado(resultado)

            # Forzar actualización visual para evitar parpadeos
            self.update()

        except ValueError as e:
            # Valor fuera de rango o inválido
            messagebox.showwarning("Valor no válido", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"Error en transformación {numero}:\n{e}")

    def obtener_valor(self, numero):
        nombre, minimo, maximo, entero = RANGOS[numero]
        crudo = str(self.parametros[numero].get()).strip().replace(",", ".")

        try:
            valor = float(crudo)
        except ValueError:
            raise ValueError(f"{nombre}: '{crudo}' no es un número válido.")

        if not (minimo <= valor <= maximo):
            raise ValueError(f"{nombre}: el valor debe estar entre {minimo} y {maximo}.")

        if entero:
            if valor != int(valor):
                raise ValueError(f"{nombre}: debe ser un número entero.")
            valor = int(valor)

        return valor

    # Transformaciones (una por botón)

    # 1. Escala de grises
    def escala_grises(self, img):
        return v2.Grayscale(num_output_channels=3)(img)

    # 2. Invertir colores
    def invertir_colores(self, img):
        return v2.functional.invert(img)

    # 3. Brillo
    def brillo(self, img):
        factor = self.obtener_valor(3)
        return v2.functional.adjust_brightness(img, factor)

    # 4. Contraste
    def contraste(self, img):
        factor = self.obtener_valor(4)
        return v2.functional.adjust_contrast(img, factor)

    # 5. Nitidez
    def nitidez(self, img):
        factor = self.obtener_valor(5)
        return v2.RandomAdjustSharpness(sharpness_factor=factor, p=1.0)(img)

    # 6. Solarizar
    def solarizar(self, img):
        umbral = self.obtener_valor(6)
        return v2.RandomSolarize(threshold=umbral, p=1.0)(img)

    # 7. Desenfoque (kernel impar y menor que la imagen)
    def desenfoque(self, img):
        kernel = self.obtener_valor(7)
        if kernel % 2 == 0:
            kernel += 1
        if kernel > min(img.size):
            raise ValueError("Desenfoque: el kernel es más grande que la imagen.")
        return v2.GaussianBlur(kernel_size=(kernel, kernel))(img)

    # 8. Posterizar
    def posterizar(self, img):
        bits = self.obtener_valor(8)
        return v2.RandomPosterize(bits=bits, p=1.0)(img)

    # 9. Rotación
    def rotacion(self, img):
        grados = self.obtener_valor(9)
        return v2.RandomRotation(degrees=(grados, grados))(img)

    # 10. Recorte Central
    def recorte_central(self, img):
        porcentaje = self.obtener_valor(10) / 100.0
        ancho_original, alto_original = img.size
        nuevo_alto = max(1, int(alto_original * porcentaje))
        nuevo_ancho = max(1, int(ancho_original * porcentaje))
        return v2.CenterCrop(size=(nuevo_alto, nuevo_ancho))(img)