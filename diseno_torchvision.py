import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk

# --- PALETA DE COLORES ---
FUENTE_PRINCIPAL = "Montserrat"

# Fondos principales
COLOR_FONDO_APP = "#1E1A2B"       # Ciruela Eclipse
COLOR_FONDO_VISORES = "#161320"   # Ciruela oscuro para fondo de paneles
COLOR_HEADER_BAR = "#D8D4CE"      # Seda Titanio
COLOR_PANEL_BG = "#F2F0EC"        # Marfil claro

# Acentos
COLOR_ACCENT = "#FF8C12"          # Destello Ámbar
COLOR_ACCENT_HOVER = "#E67A00"    # Ámbar más oscuro

# Botones
COLOR_BTN_INACTIVO = "#5A5262"    # Gris Topo / Ciruela apagado
COLOR_BTN_BORDER = "#746B7D"      # Borde sutil
COLOR_TEXTO_CLARO = "#FFFFFF"

class BotonCurvo(tk.Canvas):
    def __init__(self, master, texto, comando=None, ancho=200, alto=32, radio=10, activo=False, **kwargs):
        super().__init__(master, width=ancho, height=alto, bg=COLOR_FONDO_APP, highlightthickness=0, **kwargs)
        self.comando = comando
        
        # Si es el botón de "Abrir", es naranja por defecto. Si no, es gris.
        self.color_normal = COLOR_ACCENT if activo else COLOR_BTN_INACTIVO
        
        # El Hover SIEMPRE es naranja para que destaque al pasar el mouse
        self.color_hover = COLOR_ACCENT_HOVER 
        
        self.color_borde = "" if activo else COLOR_BTN_BORDER
        
        self.rect = self.crear_rectangulo_redondeado(2, 2, ancho-2, alto-2, radio, fill=self.color_normal, outline=self.color_borde, width=1)
        self.texto_id = self.create_text(ancho/2, alto/2, text=texto, fill=COLOR_TEXTO_CLARO, font=(FUENTE_PRINCIPAL, 9, "bold"))
        
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
        self.bind("<Button-1>", self.on_click)
        self.config(cursor="hand2")

    def crear_rectangulo_redondeado(self, x1, y1, x2, y2, r, **kwargs):
        points = [x1+r, y1, x1+r, y1, x2-r, y1, x2-r, y1, x2, y1, x2, y1+r, x2, y1+r, x2, y2-r, x2, y2-r, x2, y2, x2-r, y2, x2-r, y2, x1+r, y2, x1+r, y2, x1, y2, x1, y2-r, x1, y2-r, x1, y1+r, x1, y1+r, x1, y1]
        return self.create_polygon(points, **kwargs, smooth=True)

    def on_enter(self, e): self.itemconfig(self.rect, fill=self.color_hover)
    def on_leave(self, e): self.itemconfig(self.rect, fill=self.color_normal)
    def on_click(self, e): 
        if self.comando: self.comando()

class DisenoTorchvision(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.configure(style="TFrame")
        
        # Configurar Estilos de Pestañas
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TNotebook", background=COLOR_FONDO_APP, borderwidth=0)
        style.configure("TNotebook.Tab", font=(FUENTE_PRINCIPAL, 10, "bold"), padding=[15, 5], background=COLOR_BTN_INACTIVO, foreground=COLOR_TEXTO_CLARO)
        style.map("TNotebook.Tab", background=[("selected", COLOR_ACCENT)], foreground=[("selected", COLOR_TEXTO_CLARO)])
        
        self.img_original = None
        self.img_resultado = None
        self.botones = {}      
        self.parametros = {}   
        self.tamano_anterior_pb1 = (0, 0)
        self.tamano_anterior_pb2 = (0, 0)
        
        self.crear_interfaz()

    def crear_interfaz(self):
        # --- COLUMNA IZQUIERDA (Controles) ---
        self.frame_izquierda = tk.Frame(self, bg=COLOR_FONDO_APP, width=420)
        self.frame_izquierda.pack(side="left", fill="y")
        self.frame_izquierda.pack_propagate(False)

        tk.Label(self.frame_izquierda, text="Controles Torchvision", font=(FUENTE_PRINCIPAL, 14, "bold"), bg=COLOR_FONDO_APP, fg=COLOR_TEXTO_CLARO).pack(pady=(20, 15))
        
        # Botón Abrir (Activo = Naranja por defecto)
        self.btn_abrir = BotonCurvo(self.frame_izquierda, texto="Abrir Imagen", ancho=300, alto=38, activo=True)
        self.btn_abrir.pack(pady=(0, 15))
        
        ttk.Separator(self.frame_izquierda, orient='horizontal').pack(fill='x', padx=20, pady=5)

        self.frame_botones = tk.Frame(self.frame_izquierda, bg=COLOR_FONDO_APP)
        self.frame_botones.pack(fill="both", expand=True, padx=10, pady=5)

        controles_config = [
            (1, "1. Escala de grises", "none", None, None, None),
            (2, "2. Invertir colores", "none", None, None, None),
            (3, "3. Brillo", "slider", 0.1, 2.0, None),
            (4, "4. Contraste", "slider", 0.1, 2.0, None),
            (5, "5. Nitidez", "slider", 0.0, 5.0, None),
            (6, "6. Solarizar", "slider", 0, 255, None),
            (7, "7. Desenfoque", "spinbox", 3, 15, 2),
            (8, "8. Posterizar", "spinbox", 1, 8, 1),
            (9, "9. Rotación", "slider", 0, 180, None),
            (10, "10. Recorte Central", "slider", 10, 90, None)
        ]

        for config in controles_config:
            self.crear_fila_control(config)

        # --- COLUMNA DERECHA (Visualizador) ---
        self.frame_derecha = tk.Frame(self, bg=COLOR_FONDO_VISORES)
        self.frame_derecha.pack(side="right", fill="both", expand=True, padx=20, pady=20)

        # Barra de título superior
        header = tk.Frame(self.frame_derecha, bg=COLOR_HEADER_BAR, height=40)
        header.pack(fill="x", pady=(0, 15))
        header.pack_propagate(False)
        tk.Label(header, text="Visualizador Torchvision", font=(FUENTE_PRINCIPAL, 14, "bold"), bg=COLOR_HEADER_BAR, fg="#1E1A2B").pack(expand=True)

        # Contenedor Grid para forzar 50/50
        self.frame_paneles = tk.Frame(self.frame_derecha, bg=COLOR_FONDO_VISORES)
        self.frame_paneles.pack(fill="both", expand=True)
        self.frame_paneles.rowconfigure(0, weight=1)
        self.frame_paneles.rowconfigure(1, weight=1)
        self.frame_paneles.columnconfigure(0, weight=1)

        # Contenedor PB1 (Evita que la imagen deforme la ventana)
        self.cont_pb1 = tk.Frame(self.frame_paneles, bg=COLOR_PANEL_BG)
        self.cont_pb1.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        self.cont_pb1.pack_propagate(False) 
        
        self.lbl_pb1 = tk.Label(self.cont_pb1, text="PB1 (Imagen Original)", bg=COLOR_PANEL_BG, fg=COLOR_BTN_INACTIVO, font=(FUENTE_PRINCIPAL, 12, "bold"))
        self.lbl_pb1.pack(fill="both", expand=True)

        # Contenedor PB2
        self.cont_pb2 = tk.Frame(self.frame_paneles, bg=COLOR_PANEL_BG)
        self.cont_pb2.grid(row=1, column=0, sticky="nsew", pady=(10, 0))
        self.cont_pb2.pack_propagate(False)
        
        self.lbl_pb2 = tk.Label(self.cont_pb2, text="PB2 (Resultado Torchvision)", bg=COLOR_PANEL_BG, fg=COLOR_BTN_INACTIVO, font=(FUENTE_PRINCIPAL, 12, "bold"))
        self.lbl_pb2.pack(fill="both", expand=True)

        # Eventos ligados a los contenedores
        self.cont_pb1.bind("<Configure>", self.ajustar_imagenes)
        self.cont_pb2.bind("<Configure>", self.ajustar_imagenes)

    def crear_fila_control(self, config):
        id_btn, texto, tipo, v_min, v_max, v_inc = config
        
        fila = tk.Frame(self.frame_botones, bg=COLOR_FONDO_APP)
        fila.pack(fill="x", pady=4)

        # Al no pasarle activo=True, el botón es gris por defecto
        btn = BotonCurvo(fila, texto=texto, ancho=190, alto=32)
        btn.pack(side="left", padx=(0, 10))
        self.botones[id_btn] = btn

        if tipo == "slider":
            slider = tk.Scale(fila, from_=v_min, to=v_max, orient="horizontal", 
                              bg=COLOR_FONDO_APP, fg=COLOR_TEXTO_CLARO, highlightthickness=0, 
                              troughcolor="#2C243A", sliderrelief="flat", length=150,
                              resolution=0.1 if isinstance(v_min, float) else 1, font=(FUENTE_PRINCIPAL, 8))
            slider.pack(side="left", expand=True)
            slider.set((v_min + v_max) / 2)
            self.parametros[id_btn] = slider
            
        elif tipo == "spinbox":
            spinbox = tk.Spinbox(fila, from_=v_min, to=v_max, increment=v_inc, width=5,
                                 font=(FUENTE_PRINCIPAL, 10), justify="center")
            spinbox.pack(side="left", padx=10)
            spinbox.delete(0, "end")
            spinbox.insert(0, v_min)
            self.parametros[id_btn] = spinbox

    def set_imagen_original(self, img_pil):
        self.img_original = img_pil
        self.img_resultado = None
        self.tamano_anterior_pb1 = (0, 0)
        self.tamano_anterior_pb2 = (0, 0)
        self.ajustar_imagenes()

    def set_imagen_resultado(self, img_pil):
        self.img_resultado = img_pil
        self.tamano_anterior_pb2 = (0, 0)
        self.ajustar_imagenes()

    def ajustar_imagenes(self, event=None):
        ancho1, alto1 = self.cont_pb1.winfo_width(), self.cont_pb1.winfo_height()
        ancho2, alto2 = self.cont_pb2.winfo_width(), self.cont_pb2.winfo_height()
        
        def escalar(img_pil, label, texto_vacio, tam_ant, ancho, alto):
            if img_pil is None: 
                label.config(image="", text=texto_vacio)
                return tam_ant
            if ancho < 20 or alto < 20: return tam_ant
            if tam_ant == (ancho, alto): return tam_ant

            img_copia = img_pil.copy()
            img_copia.thumbnail((ancho - 20, alto - 20), Image.Resampling.LANCZOS)
            foto = ImageTk.PhotoImage(img_copia)
            label.config(image=foto, text="")
            label.image = foto
            return (ancho, alto)

        self.tamano_anterior_pb1 = escalar(self.img_original, self.lbl_pb1, "PB1 (Imagen Original)", self.tamano_anterior_pb1, ancho1, alto1)
        self.tamano_anterior_pb2 = escalar(self.img_resultado, self.lbl_pb2, "PB2 (Resultado Torchvision)", self.tamano_anterior_pb2, ancho2, alto2)