import re, tkinter as tk
from tkinter import ttk, font as tkfont
from PIL import Image, ImageTk, ImageDraw

AZUL_OSCURO, AZUL, CELESTE = "#0B3C7D", "#1565C0", "#4FC3F7"
CELESTE_SUAVE, FONDO, BLANCO = "#D6F0FF", "#EEF8FF", "#FFFFFF"
GRIS, VERDE, NARANJA, ROJO = "#5B7083", "#1B8A5A", "#C05600", "#C62828"


def fuente(tam, peso="bold"):
    fams = set(tkfont.families())
    for n in ("Segoe UI", "Trebuchet MS", "Verdana", "DejaVu Sans"):
        if n in fams:
            return (n, tam, peso)
    return ("Arial", tam, peso)


def pastilla(ancho, alto, color, borde=None):
    k = 4
    img = Image.new("RGBA", (ancho*k, alto*k), (0, 0, 0, 0))
    ImageDraw.Draw(img).rounded_rectangle((0, 0, ancho*k-1, alto*k-1),
        radius=alto*k//2, fill=color, outline=borde, width=2*k if borde else 0)
    return ImageTk.PhotoImage(img.resize((ancho, alto), Image.LANCZOS))


def boton_redondo(padre, texto, imagen, color_texto, tam, comando):
    f = padre.cget("bg")
    return tk.Button(padre, text=texto, image=imagen, compound="center",
        font=fuente(tam), fg=color_texto, activeforeground=color_texto, bg=f,
        activebackground=f, relief="flat", bd=0, highlightthickness=0,
        padx=0, pady=0, cursor="hand2", command=comando)


class ControlNumerico(tk.Frame):
    def __init__(self, padre, etiqueta, desde, hasta, paso, inicial, al_cambiar, impar=False):
        super().__init__(padre, bg="#EAF6FF", padx=12, pady=8,
            highlightbackground="#B9E3FA", highlightthickness=1)
        self.desde, self.hasta, self.paso, self.impar = desde, hasta, paso, impar
        self.al_cambiar, self.silencio = al_cambiar, True
        self.decimales = len(str(paso).split(".")[1]) if "." in str(paso) else 0
        self.var = tk.StringVar()
        tk.Label(self, text=etiqueta.upper(), bg="#EAF6FF", fg=AZUL_OSCURO,
            font=fuente(10)).pack(anchor="w")
        fila = tk.Frame(self, bg="#EAF6FF"); fila.pack(fill="x", pady=(4, 0))
        self.escala = tk.Scale(self, from_=desde, to=hasta, resolution=paso,
            orient="horizontal", showvalue=0, length=180, width=12, bg="#EAF6FF",
            troughcolor="#B9E3FA", activebackground=CELESTE, highlightthickness=0,
            bd=0, sliderrelief="flat", command=self._mover)
        self.escala.pack(fill="x")
        self.spin = tk.Spinbox(fila, from_=desde, to=hasta, increment=paso,
            textvariable=self.var, width=8, justify="center", font=fuente(11),
            fg=AZUL_OSCURO, bg=BLANCO, relief="flat",
            buttonbackground=CELESTE_SUAVE, command=self._validar)
        self.spin.pack(side="right", ipady=3)
        tk.Label(self, text=f"{self._fmt(desde)}  —  {self._fmt(hasta)}",
            bg="#EAF6FF", fg=GRIS, font=fuente(8, "normal")).pack(anchor="w")
        self.spin.bind("<Return>", self._validar)
        self.spin.bind("<FocusOut>", self._validar)
        self.escala.set(inicial); self.var.set(self._fmt(inicial))
        self.silencio = False

    def _fmt(self, valor):
        return f"{valor:.{self.decimales}f}"

    def _mover(self, valor):
        self.var.set(self._fmt(float(valor)))
        if not self.silencio:
            self.al_cambiar()

    def _validar(self, evento=None):
        try:
            valor = float(self.var.get().strip().replace(",", "."))
        except ValueError:
            return self.var.set(self._fmt(float(self.escala.get())))
        valor = min(max(valor, self.desde), self.hasta)
        valor = self.desde + round((valor - self.desde) / self.paso) * self.paso
        if self.impar and int(round(valor)) % 2 == 0:
            valor += 1 if valor + 1 <= self.hasta else -1
        valor = min(max(valor, self.desde), self.hasta)
        self.silencio = True
        self.escala.set(valor); self.var.set(self._fmt(valor))
        self.silencio = False
        self.al_cambiar()

    def valor(self):
        valor = float(self.escala.get())
        return int(round(valor)) if self.decimales == 0 else valor


class ControlColor(tk.Frame):
    PATRON = re.compile(r"^#[0-9A-Fa-f]{6}$")

    def __init__(self, padre, etiqueta, inicial, al_cambiar):
        super().__init__(padre, bg="#EAF6FF", padx=12, pady=8,
            highlightbackground="#B9E3FA", highlightthickness=1)
        self.al_cambiar, self.actual = al_cambiar, inicial
        self.var = tk.StringVar(value=inicial)
        tk.Label(self, text=etiqueta.upper(), font=fuente(10), bg="#EAF6FF",
            fg=AZUL_OSCURO).grid(row=0, column=0, columnspan=2, sticky="w")
        self.entrada = tk.Entry(self, textvariable=self.var, width=10,
            font=fuente(11), fg=AZUL_OSCURO, bg=BLANCO, relief="flat")
        self.entrada.grid(row=1, column=0, sticky="w", ipady=2)
        self.muestra = tk.Label(self, width=5, bg=inicial)
        self.muestra.grid(row=1, column=1, padx=8)
        self.entrada.bind("<Return>", self._validar)
        self.entrada.bind("<FocusOut>", self._validar)
        self.aviso = tk.Label(self, text="Formato: #RRGGBB y Enter",
            font=fuente(9, "normal"), bg="#EAF6FF", fg=GRIS, anchor="w")
        self.aviso.grid(row=2, column=0, columnspan=2, sticky="w")

    def _validar(self, evento=None):
        texto = self.var.get().strip()
        if self.PATRON.match(texto):
            self.actual = texto
            self.muestra.config(bg=texto)
            self.aviso.config(text="Color válido", fg=VERDE)
            self.al_cambiar()
        else:
            self.aviso.config(text="Formato inválido. Ej: #00FFFF", fg=ROJO)
            self.var.set(self.actual)

    def valor(self):
        h = self.actual
        return (int(h[1:3], 16)/255, int(h[3:5], 16)/255, int(h[5:7], 16)/255)


class DisenoKornia(ttk.Frame):
    NOMBRE_AUTOR = "CECILIA BELEN\nPARY TARIFA"
    NOMBRES = ["Remolino", "Ondas", "Distorsión elástica", "Espejo de feria",
        "Neón", "Caricatura", "Pixel art", "Glitch RGB",
        "Sombras de plasma", "Esquinas Harris"]
    ALEATORIAS = {3, 4, 9}
    PARAMETROS = {
        1: [("num", "fuerza", "Fuerza", -12, 12, 0.5, 5, False),
            ("num", "radio", "Radio", 0.2, 1.5, 0.05, 1.0, False)],
        2: [("num", "amp", "Amplitud", 0.0, 0.15, 0.005, 0.04, False),
            ("num", "frec", "Frecuencia", 1, 20, 0.5, 6, False),
            ("num", "fase", "Fase", 0.0, 6.28, 0.1, 0.0, False)],
        3: [("num", "kernel", "Kernel", 3, 101, 2, 63, True),
            ("num", "sigma", "Sigma", 1, 64, 1, 32, False),
            ("num", "alpha", "Alpha", 0.1, 6.0, 0.1, 1.0, False)],
        4: [("num", "escala", "Escala", 0.01, 0.6, 0.01, 0.2, False)],
        5: [("num", "bajo", "Umbral bajo", 0.01, 0.5, 0.01, 0.10, False),
            ("num", "alto", "Umbral alto", 0.02, 0.9, 0.01, 0.25, False),
            ("num", "glow", "Brillo (sigma)", 0.5, 15, 0.5, 4, False),
            ("num", "fondo", "Fondo original", 0.0, 1.0, 0.05, 0.15, False),
            ("hex", "color", "Color", "#00FFFF")],
        6: [("num", "niveles", "Niveles de color", 2, 16, 1, 6, False),
            ("num", "scolor", "Sigma de color", 0.05, 1.0, 0.05, 0.3, False),
            ("num", "bordes", "Umbral de bordes", 0.05, 0.6, 0.01, 0.15, False)],
        7: [("num", "pixel", "Tamaño del píxel", 2, 40, 1, 8, False),
            ("num", "niveles", "Niveles de color", 2, 16, 1, 8, False)],
        8: [("num", "dx", "Desplazamiento X", -40, 40, 1, 12, False),
            ("num", "dy", "Desplazamiento Y", -40, 40, 1, 0, False)],
        9: [("num", "rug", "Rugosidad", 0.1, 0.9, 0.05, 0.4, False),
            ("num", "inten", "Intensidad de sombra", 0.0, 1.0, 0.05, 0.6, False),
            ("num", "cant", "Cantidad", 0.0, 1.0, 0.05, 0.6, False)],
        10: [("num", "k", "Constante k", 0.01, 0.15, 0.01, 0.04, False),
             ("num", "umbral", "Umbral", 0.005, 0.5, 0.005, 0.05, False),
             ("num", "punto", "Tamaño del punto", 3, 15, 2, 5, True),
             ("hex", "color", "Color", "#FF0000")],
    }

    def __init__(self, parent):
        super().__init__(parent)
        self.controles, self.pb, self.botones = {}, {}, {}
        self._job_aplicar, self._jobs_pb, self._avisos = None, {}, []
        self.img_normal = pastilla(250, 40, BLANCO, CELESTE)
        self.img_encima = pastilla(250, 40, CELESTE)
        self.img_activo = pastilla(250, 40, AZUL)
        self.img_abrir = pastilla(250, 52, AZUL_OSCURO)
        self.img_regen = pastilla(150, 32, AZUL)
        self.crear_interfaz()

    def abrir_imagen(self): raise NotImplementedError
    def seleccionar_operacion(self, numero): raise NotImplementedError
    def aplicar(self): raise NotImplementedError

    def crear_interfaz(self):
        base = tk.Frame(self, bg=FONDO); base.pack(fill="both", expand=True)
        cabecera = tk.Canvas(base, height=70, highlightthickness=0, bd=0, bg=AZUL_OSCURO)
        cabecera.pack(side="top", fill="x")
        cabecera.bind("<Configure>", lambda e: self._pintar_cabecera(cabecera, e.width))
        tk.Frame(base, bg=CELESTE, height=4).pack(side="top", fill="x")

        izquierda = tk.Frame(base, bg=CELESTE_SUAVE, width=280)
        izquierda.pack(side="left", fill="y"); izquierda.pack_propagate(False)
        tk.Label(izquierda, text=self.NOMBRE_AUTOR, font=fuente(13),
            bg=AZUL, fg=BLANCO, pady=8).pack(side="bottom", fill="x")
        boton_redondo(izquierda, "Abrir Imagen", self.img_abrir, BLANCO, 15,
            self.abrir_imagen).pack(pady=(12, 10))
        for numero, nombre in enumerate(self.NOMBRES, 1):
            b = boton_redondo(izquierda, nombre, self.img_normal, AZUL_OSCURO,
                12, lambda n=numero: self._elegir(n))
            b.pack(pady=2)
            b.bind("<Enter>", lambda e, n=numero: self._resaltar(n, True))
            b.bind("<Leave>", lambda e, n=numero: self._resaltar(n, False))
            self.botones[numero] = b
        self.activo = None

        derecha = tk.Frame(base, bg=FONDO)
        derecha.pack(side="right", fill="both", expand=True, padx=12, pady=12)
        self.panel = tk.LabelFrame(derecha, text=" Parámetros ", height=250,
            bg=BLANCO, fg=AZUL, font=fuente(14), bd=0, highlightthickness=2,
            highlightbackground=CELESTE)
        self.panel.pack(side="bottom", fill="x", pady=(10, 0))
        self.panel.pack_propagate(False)
        barra = tk.Frame(self.panel, bg=BLANCO)
        barra.pack(side="bottom", fill="x", padx=10, pady=4)
        self.btn_regen = boton_redondo(barra, "Regenerar", self.img_regen,
            BLANCO, 11, self.aplicar)
        self.lbl_estado = tk.Label(barra, text="", anchor="w",
            font=fuente(10, "normal"), bg=BLANCO, fg=GRIS)
        self.lbl_estado.pack(side="left", fill="x", expand=True)
        self.zona = tk.Frame(self.panel, bg=BLANCO)
        self.zona.pack(side="top", fill="both", expand=True, padx=8)

        imagenes = tk.Frame(derecha, bg=FONDO)
        imagenes.pack(side="top", fill="both", expand=True)
        imagenes.rowconfigure(0, weight=1)
        for col, (clave, titulo, texto) in enumerate([
                ("pb1", "Imagen original", "Pulsa \"Abrir Imagen\" para empezar"),
                ("pb2", "Imagen transformada", "Aquí verás el resultado")]):
            imagenes.columnconfigure(col, weight=1, uniform="img")
            self.pb[clave] = self._crear_pb(imagenes, clave, titulo, texto, col)
        self.lbl_pb1, self.lbl_pb2 = self.pb["pb1"]["label"], self.pb["pb2"]["label"]

    def _crear_pb(self, padre, clave, titulo, texto, columna):
        tarjeta = tk.Frame(padre, bg=BLANCO, highlightthickness=2,
            highlightbackground=CELESTE)
        tarjeta.grid(row=0, column=columna, sticky="nsew",
            padx=(0, 5) if columna == 0 else (5, 0))
        tk.Label(tarjeta, text=titulo, font=fuente(13), bg=CELESTE,
            fg=AZUL_OSCURO, pady=4).pack(side="top", fill="x")
        cont = tk.Frame(tarjeta, bg=FONDO)
        cont.pack(fill="both", expand=True, padx=6, pady=6)
        label = tk.Label(cont, text=texto, bg=FONDO, fg=GRIS,
            font=fuente(12), wraplength=280)
        label.place(relx=0, rely=0, relwidth=1, relheight=1)
        cont.bind("<Configure>", lambda e, c=clave: self._redibujar_diferido(c))
        return {"cont": cont, "label": label, "pil": None, "texto": texto}

    def _pintar_cabecera(self, lienzo, ancho):
        lienzo.delete("all")
        a, b = (11, 60, 125), (30, 150, 225)
        for x in range(0, ancho, 4):
            t = x / max(1, ancho)
            color = "#%02x%02x%02x" % tuple(int(a[i] + (b[i]-a[i])*t) for i in range(3))
            lienzo.create_rectangle(x, 0, x+4, 70, fill=color, outline=color)
        for cx, cy, r in ((ancho-60, 5, 55), (ancho-170, 65, 32), (ancho-260, 15, 14)):
            lienzo.create_oval(cx-r, cy-r, cx+r, cy+r, outline=CELESTE, width=2)
        lienzo.create_text(20, 35, text="Estudio de Efectos Kornia", anchor="w",
            font=fuente(26), fill=BLANCO)

    def _pintar(self, numero, imagen, texto):
        self.botones[numero].config(image=imagen, fg=texto, activeforeground=texto)

    def _resaltar(self, numero, encima):
        if numero != self.activo:
            self._pintar(numero, self.img_encima if encima else self.img_normal,
                AZUL_OSCURO)

    def _elegir(self, numero):
        if self.activo:
            self._pintar(self.activo, self.img_normal, AZUL_OSCURO)
        self.activo = numero
        self._pintar(numero, self.img_activo, BLANCO)
        self.seleccionar_operacion(numero)

    def mostrar(self, clave, pil):
        self.pb[clave]["pil"] = pil; self._dibujar(clave)

    def limpiar_pb(self, clave):
        d = self.pb[clave]
        d["pil"] = None
        d["label"].config(image="", text=d["texto"]); d["label"].image = None

    def _redibujar_diferido(self, clave):
        if clave in self._jobs_pb:
            self.after_cancel(self._jobs_pb[clave])
        self._jobs_pb[clave] = self.after(60, lambda: self._dibujar(clave))

    def _dibujar(self, clave):
        d = self.pb[clave]; pil = d["pil"]
        w, h = d["cont"].winfo_width()-6, d["cont"].winfo_height()-6
        if pil is None or w < 20 or h < 20:
            return
        escala = min(w/pil.width, h/pil.height)
        foto = ImageTk.PhotoImage(pil.resize(
            (max(1, int(pil.width*escala)), max(1, int(pil.height*escala))),
            Image.LANCZOS))
        d["label"].config(image=foto, text=""); d["label"].image = foto

    def construir_parametros(self, numero):
        for w in self.zona.winfo_children(): w.destroy()
        self.controles = {}
        self.panel.config(text=f"  AJUSTES  ·  {self.NOMBRES[numero-1].upper()}  ")
        for i, spec in enumerate(self.PARAMETROS[numero]):
            if spec[0] == "num":
                _, clave, etiqueta, desde, hasta, paso, inicial, impar = spec
                c = ControlNumerico(self.zona, etiqueta, desde, hasta, paso,
                    inicial, self.programar, impar)
            else:
                _, clave, etiqueta, inicial = spec
                c = ControlColor(self.zona, etiqueta, inicial, self.programar)
            c.grid(row=i//3, column=i%3, padx=7, pady=6, sticky="nsew")
            self.controles[clave] = c
        for columna in range(3):
            self.zona.columnconfigure(columna, weight=1)
        self.lbl_estado.config(text="")
        if numero in self.ALEATORIAS:
            self.btn_regen.pack(side="right", before=self.lbl_estado)
        else:
            self.btn_regen.pack_forget()

    def v(self, clave):
        return self.controles[clave].valor()

    def programar(self):
        if self._job_aplicar:
            self.after_cancel(self._job_aplicar)
        self._job_aplicar = self.after(120, self.aplicar)

    def mostrar_mensaje(self, texto, color=NARANJA):
        self.lbl_estado.config(text=texto, fg=color)

    def actualizar_estado(self, error=None):
        if error:
            self.lbl_estado.config(text=f"Error: {error}", fg=ROJO)
        else:
            self.lbl_estado.config(text=" | ".join(self._avisos), fg=NARANJA)