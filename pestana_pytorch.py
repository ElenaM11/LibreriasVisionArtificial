import tkinter as tk
from tkinter import ttk, filedialog
import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image, ImageTk


class PestanaPytorch(ttk.Frame):
    NOMBRES = [
        "Bordes Sobel", "Relieve", "Viñeta", "Pixelado fuerte",
        "Remolino fuerte", "Pasa altas", "Ecualizar histograma",
        "Mapa de calor", "Sepia", "Balance de blancos"
    ]

    def __init__(self, parent):
        super().__init__(parent)
        self.imagen_original_pil = None
        self.crear_interfaz()

    def crear_interfaz(self):
        izquierda = tk.Frame(self, bg="#f0f0f0", width=250)
        izquierda.pack(side="left", fill="y", padx=10, pady=10)
        izquierda.pack_propagate(False)
        tk.Button(izquierda, text="Abrir Imagen", font=("Arial", 12, "bold"),
                  bg="lightblue", command=self.abrir_imagen).pack(pady=10, fill="x")
        for numero, nombre in enumerate(self.NOMBRES, 1):
            tk.Button(izquierda, text=f"{numero}. {nombre}",
                      command=lambda n=numero: self.ejecutar_transformacion(n)
                      ).pack(pady=3, fill="x")

        derecha = tk.Frame(self)
        derecha.pack(side="right", fill="both", expand=True, padx=10, pady=10)
        self.lbl_pb1 = tk.Label(derecha, text="PB1 (Imagen Original)", bg="gray", fg="white")
        self.lbl_pb1.pack(side="top", fill="both", expand=True, pady=(0, 10))
        self.lbl_pb2 = tk.Label(derecha, text="PB2 (Imagen Transformada)", bg="gray", fg="white")
        self.lbl_pb2.pack(side="bottom", fill="both", expand=True, pady=(10, 0))

    def abrir_imagen(self):
        ruta = filedialog.askopenfilename(
            title="Seleccionar imagen",
            filetypes=[("Archivos de imagen", "*.png *.jpg *.jpeg *.bmp")]
        )
        if ruta:
            self.imagen_original_pil = Image.open(ruta).convert("RGB")
            self.mostrar_imagen(self.imagen_original_pil, self.lbl_pb1)

    def ejecutar_transformacion(self, numero):
        if self.imagen_original_pil is None:
            print("Primero debes abrir una imagen.")
            return

        x = torch.from_numpy(np.asarray(self.imagen_original_pil).copy()).float()
        x = x.div(255).permute(2, 0, 1).unsqueeze(0)

        if numero == 1:
            gx = self.conv(x, [[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]])
            gy = self.conv(x, [[-1, -2, -1], [0, 0, 0], [1, 2, 1]])
            resultado = (gx.square() + gy.square()).sqrt()
        elif numero == 2:
            resultado = self.conv(x, [[-1, -1, 0], [-1, 0, 1], [0, 1, 1]]) + getattr(self, "param_relieve", 0.5)
        elif numero == 3:
            resultado = self.vineta(x, getattr(self, "param_vineta", 0.65))
        elif numero == 4:
            reducido = F.avg_pool2d(x, kernel_size=getattr(self, "param_pixelado", 16), stride=getattr(self, "param_pixelado", 16))
            resultado = F.interpolate(reducido, size=x.shape[-2:], mode="nearest")
        elif numero == 5:
            resultado = self.remolino(x, getattr(self, "param_remolino", 5.0))
        elif numero == 6:
            resultado = self.frecuencia(x, getattr(self, "param_pasa_altas", 0.08))
        elif numero == 7:
            resultado = self.ecualizar(x)
        elif numero == 8:
            resultado = self.mapa_calor(x)
        elif numero == 9:
            matriz = torch.tensor([
                [0.393, 0.769, 0.189],
                [0.349, 0.686, 0.168],
                [0.272, 0.534, 0.131]
            ])
            sepia = torch.einsum("ij,bjhw->bihw", matriz, x)
            mezcla = getattr(self, "param_sepia", 1.0)
            resultado = x * (1 - mezcla) + sepia * mezcla
        else:
            resultado = self.balance_blancos(x)

        self.mostrar_imagen(self.a_pil(resultado), self.lbl_pb2)

    @staticmethod
    def conv(x, kernel):
        kernel = torch.tensor(kernel, dtype=x.dtype).view(1, 1, 3, 3)
        gris = x.mean(1, keepdim=True)
        return F.conv2d(gris, kernel, padding=1).repeat(1, 3, 1, 1)

    @staticmethod
    def vineta(x, intensidad=0.65):
        alto, ancho = x.shape[-2:]
        yy, xx = torch.meshgrid(
            torch.linspace(-1, 1, alto),
            torch.linspace(-1, 1, ancho),
            indexing="ij"
        )
        mascara = (1 - intensidad * (xx.square() + yy.square())).clamp(0.15, 1)
        return x * mascara

    @staticmethod
    def remolino(x, intensidad=5.0):
        alto, ancho = x.shape[-2:]
        yy, xx = torch.meshgrid(
            torch.linspace(-1, 1, alto),
            torch.linspace(-1, 1, ancho),
            indexing="ij"
        )
        radio = (xx.square() + yy.square()).sqrt()
        angulo = intensidad * (1 - radio).clamp(min=0)
        grid = torch.stack((
            xx * torch.cos(angulo) - yy * torch.sin(angulo),
            xx * torch.sin(angulo) + yy * torch.cos(angulo)
        ), -1).unsqueeze(0)
        return F.grid_sample(x, grid, align_corners=True, padding_mode="border")

    @staticmethod
    def frecuencia(x, radio_centro=0.08):
        espectro = torch.fft.fftshift(torch.fft.fft2(x))
        alto, ancho = x.shape[-2:]
        yy, xx = torch.meshgrid(torch.arange(alto), torch.arange(ancho), indexing="ij")
        radio = (yy - alto // 2).square() + (xx - ancho // 2).square()
        espectro[:, :, radio < (min(alto, ancho) * radio_centro) ** 2] = 0
        return torch.fft.ifft2(torch.fft.ifftshift(espectro)).real.abs()

    @staticmethod
    def ecualizar(x):
        gris = x.mean(1, keepdim=True)
        histograma = torch.bincount(
            (gris * 255).long().flatten(), minlength=256
        ).float()
        cdf = histograma.cumsum(0) / histograma.sum()
        indices = (gris * 255).long().clamp(0, 255)
        return cdf[indices].repeat(1, 3, 1, 1)

    @staticmethod
    def mapa_calor(x):
        gris = x.mean(1, keepdim=True).clamp(0, 1)
        rojo = (gris * 3).clamp(0, 1)
        verde = (1 - (gris - 0.5).abs() * 2).clamp(0, 1)
        azul = (1 - gris * 3).clamp(0, 1)
        return torch.cat((rojo, verde, azul), dim=1)

    @staticmethod
    def balance_blancos(x):
        medias = x.mean((2, 3), keepdim=True)
        objetivo = medias.mean(1, keepdim=True)
        return (x * objetivo / (medias + 1e-6)).clamp(0, 1)

    @staticmethod
    def a_pil(x):
        datos = x.detach().cpu().squeeze(0).clamp(0, 1)
        datos = datos.permute(1, 2, 0).mul(255).byte().numpy()
        return Image.fromarray(datos)

    @staticmethod
    def mostrar_imagen(imagen, etiqueta):
        copia = imagen.copy()
        copia.thumbnail((450, 280))
        foto = ImageTk.PhotoImage(copia)
        etiqueta.config(image=foto, text="")
        etiqueta.image = foto





