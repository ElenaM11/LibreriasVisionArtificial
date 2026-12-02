import tkinter as tk
from tkinter import ttk
from PIL import ImageTk

from pestana_pytorch import PestanaPytorch


class PestanaPytorchDiseno(PestanaPytorch):
    """Interfaz visual de la pestaña PyTorch."""

    # Paleta de colores
    FONDO = "#FFF5F5"
    ROSA_CLARO = "#F7D6D0"
    ROSA = "#E2B4BD"
    OSCURO = "#4A4A4A"
    BLANCO = "#FFFFFF"

    def crear_interfaz(self):
        self.crear_parametros()

        contenedor = tk.Frame(self, bg=self.FONDO)
        contenedor.pack(fill="both", expand=True, padx=18, pady=8)

        self.crear_encabezado(contenedor)
        self.crear_trackbars(contenedor)

        contenido = tk.Frame(contenedor, bg=self.FONDO)
        contenido.pack(fill="both", expand=True)

        self.crear_panel_filtros(contenido)
        self.crear_paneles_imagen(contenido)

    # ---------- Parámetros de los filtros ----------

    def crear_parametros(self):
        self.parametros = {
            "relieve": tk.DoubleVar(value=0.5),
            "vineta": tk.DoubleVar(value=0.65),
            "pixelado": tk.IntVar(value=16),
            "remolino": tk.DoubleVar(value=5.0),
            "pasa_altas": tk.DoubleVar(value=0.08),
            "sepia": tk.DoubleVar(value=1.0),
        }

    def crear_trackbars(self, parent):
        ajustes = tk.Frame(parent, bg=self.ROSA_CLARO)
        ajustes.pack(fill="x", pady=(0, 8))

        configuraciones = [
            ("Relieve", "relieve", 0.0, 1.0, 0.05),
            ("Viñeta", "vineta", 0.1, 1.0, 0.05),
            ("Pixelado", "pixelado", 4, 32, 4),
            ("Remolino", "remolino", 1.0, 10.0, 0.5),
            ("Pasa altas", "pasa_altas", 0.01, 0.25, 0.01),
            ("Sepia", "sepia", 0.0, 1.0, 0.05),
        ]

        for columna, configuracion in enumerate(configuraciones):
            texto, clave, minimo, maximo, paso = configuracion
            bloque = tk.Frame(ajustes, bg=self.ROSA_CLARO)
            bloque.grid(row=0, column=columna, sticky="ew", padx=5, pady=4)
            ajustes.grid_columnconfigure(columna, weight=1)

            tk.Label(
                bloque, text=texto, bg=self.ROSA_CLARO, fg=self.OSCURO,
                font=("Segoe UI", 8, "bold")
            ).pack()

            tk.Scale(
                bloque, from_=minimo, to=maximo, resolution=paso,
                orient="horizontal", variable=self.parametros[clave],
                showvalue=True, length=115, bg=self.ROSA_CLARO,
                fg=self.OSCURO, troughcolor=self.FONDO,
                activebackground=self.OSCURO, highlightthickness=1,
                highlightbackground=self.ROSA, highlightcolor=self.OSCURO,
                bd=1, relief="solid", sliderrelief="raised"
            ).pack()

    # ---------- Encabezado y botones ----------

    def crear_encabezado(self, parent):
        encabezado = tk.Frame(parent, bg=self.FONDO)
        encabezado.pack(fill="x", pady=(0, 5))

        tk.Label(
            encabezado, text="PyTorch", bg=self.FONDO, fg=self.OSCURO,
            font=("Segoe UI", 14, "bold")
        ).pack(anchor="w")

    def crear_panel_filtros(self, parent):
        controles = tk.Frame(parent, bg=self.ROSA_CLARO, width=245)
        controles.pack(side="left", fill="y", padx=(0, 16))
        controles.pack_propagate(False)

        tk.Label(
            controles, text="FILTROS", bg=self.ROSA_CLARO, fg=self.OSCURO,
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", padx=15, pady=(17, 10))

        tk.Button(
            controles, text="＋  Abrir imagen", command=self.abrir_imagen,
            bg=self.OSCURO, fg=self.BLANCO,
            activebackground=self.OSCURO, activeforeground=self.BLANCO,
            relief="flat", cursor="hand2", font=("Segoe UI", 10, "bold"),
            padx=8, pady=8
        ).pack(fill="x", padx=12, pady=(0, 5))

        for numero, nombre in enumerate(self.NOMBRES, 1):
            tk.Button(
                controles, text=f"{numero:02d}   {nombre}",
                command=lambda n=numero: self.ejecutar_transformacion(n),
                bg=self.BLANCO, fg=self.OSCURO,
                activebackground=self.ROSA, activeforeground=self.OSCURO,
                relief="flat", anchor="w", cursor="hand2",
                font=("Segoe UI", 9), padx=10, pady=6
            ).pack(fill="x", padx=12, pady=2)

    # ---------- Paneles de imagen ----------

    def crear_paneles_imagen(self, parent):
        visual = tk.Frame(parent, bg=self.FONDO)
        visual.pack(side="right", fill="both", expand=True)

        panel_original, self.lbl_pb1 = self.crear_panel(visual, "")
        panel_original.pack(side="left", fill="both", expand=True, padx=(0, 6))

        panel_resultado, self.lbl_pb2 = self.crear_panel(visual, "")
        panel_resultado.pack(side="right", fill="both", expand=True, padx=(6, 0))

    def crear_panel(self, parent, mensaje):
        panel = tk.Frame(
            parent, bg=self.BLANCO,
            highlightbackground=self.ROSA, highlightthickness=1
        )
        etiqueta = tk.Label(
            panel, text=mensaje, bg=self.BLANCO, fg=self.OSCURO,
            font=("Segoe UI", 11), relief="flat"
        )
        etiqueta.pack(fill="both", expand=True, padx=6, pady=6)
        return panel, etiqueta

    # ---------- Aplicación de parámetros ----------

    def ejecutar_transformacion(self, numero):
        self.param_pixelado = int(self.parametros["pixelado"].get())
        self.param_remolino = self.parametros["remolino"].get()
        self.param_vineta = self.parametros["vineta"].get()
        self.param_relieve = self.parametros["relieve"].get()
        self.param_pasa_altas = self.parametros["pasa_altas"].get()
        self.param_sepia = self.parametros["sepia"].get()
        super().ejecutar_transformacion(numero)

    @staticmethod
    def mostrar_imagen(imagen, etiqueta):
        copia = imagen.copy()
        copia.thumbnail((700, 360))
        foto = ImageTk.PhotoImage(copia)
        etiqueta.config(image=foto, text="")
        etiqueta.image = foto


