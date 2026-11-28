from tkinter import filedialog
from PIL import Image
import torchvision.transforms.v2 as v2
from diseno_torchvision import DisenoTorchvision

class PestanaTorchvision(DisenoTorchvision):
    def __init__(self, parent):
        super().__init__(parent)
        self.conectar_eventos()

    def conectar_eventos(self):
        # Conectar el botón de Abrir
        self.btn_abrir.comando = self.abrir_imagen
        
        # Conectar los 10 botones
        for id_btn, btn in self.botones.items():
            btn.comando = lambda num=id_btn: self.ejecutar_transformacion(num)

    def abrir_imagen(self):
        ruta = filedialog.askopenfilename(title="Seleccionar imagen", filetypes=[("Imágenes", "*.png *.jpg *.jpeg *.bmp")])
        if ruta:
            imagen = Image.open(ruta)
            self.set_imagen_original(imagen)

    def ejecutar_transformacion(self, numero):
        if self.img_original is None:
            return
        
        img = self.img_original
        resultado = img

        try:
            # 1. Escala de grises
            if numero == 1: 
                resultado = v2.Grayscale()(img)
                
            # 2. Invertir colores
            elif numero == 2: 
                resultado = v2.functional.invert(img)
                
            # 3. Brillo
            elif numero == 3: 
                resultado = v2.ColorJitter(brightness=float(self.parametros[3].get()))(img)
                
            # 4. Contraste
            elif numero == 4: 
                resultado = v2.ColorJitter(contrast=float(self.parametros[4].get()))(img)
                
            # 5. Nitidez
            elif numero == 5: 
                resultado = v2.RandomAdjustSharpness(sharpness_factor=float(self.parametros[5].get()), p=1.0)(img)
                
            # 6. Solarizar
            elif numero == 6: 
                resultado = v2.RandomSolarize(threshold=float(self.parametros[6].get()), p=1.0)(img)
                
            # 7. Desenfoque (Asegurando que el kernel sea impar)
            elif numero == 7: 
                kernel = int(float(self.parametros[7].get()))
                if kernel % 2 == 0: kernel += 1 
                resultado = v2.GaussianBlur(kernel_size=(kernel, kernel))(img)
                
            # 8. Posterizar
            elif numero == 8: 
                resultado = v2.RandomPosterize(bits=int(float(self.parametros[8].get())), p=1.0)(img)
                
            # 9. Rotación
            elif numero == 9: 
                grados = float(self.parametros[9].get())
                resultado = v2.RandomRotation(degrees=(grados, grados))(img)
                
            # 10. Recorte Central
            elif numero == 10:
                porcentaje = float(self.parametros[10].get()) / 100.0
                ancho_original, alto_original = img.size
                resultado = v2.CenterCrop(size=(int(alto_original * porcentaje), int(ancho_original * porcentaje)))(img)

            # Enviar la imagen resultante al diseño
            self.set_imagen_resultado(resultado)
            
            # Forzar actualización visual para evitar parpadeos
            self.update()
            
        except Exception as e:
            print(f"Error en transformación {numero}: {e}")