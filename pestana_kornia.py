import numpy as np
import kornia
from tkinter import filedialog
from PIL import Image

from diseno_kornia import DisenoKornia

PI = 3.14159265


class PestanaKornia(DisenoKornia):
    MAX_LADO = 720   # lado máximo de la imagen de trabajo (para que sea fluido)

    def __init__(self, parent):
        self.imagen_original_pil = None
        self.imagen_trabajo = None
        self.op_actual = None
        super().__init__(parent)

    # ABRIR IMAGEN
    def abrir_imagen(self):
        ruta = filedialog.askopenfilename(
            title="Seleccionar imagen",
            filetypes=[("Archivos de imagen", "*.png *.jpg *.jpeg *.bmp")]
        )
        if ruta:
            self.imagen_original_pil = Image.open(ruta).convert("RGB")
            trabajo = self.imagen_original_pil.copy()
            trabajo.thumbnail((self.MAX_LADO, self.MAX_LADO))
            self.imagen_trabajo = trabajo
            self.mostrar("pb1", self.imagen_original_pil)
            self.limpiar_pb("pb2")
            if self.op_actual:
                self.aplicar()

    # SELECCIONAR OPERACIÓN (botones 1..10)
    def seleccionar_operacion(self, numero):
        self.op_actual = numero
        self.construir_parametros(numero)
        self.aplicar()

    # APLICAR EFECTO CON KORNIA
    def aplicar(self):
        self._job_aplicar = None
        if self.op_actual is None:
            return
        if self.imagen_trabajo is None:
            self.mostrar_mensaje("Primero abre una imagen (botón azul).")
            return

        n = self.op_actual
        self._avisos = []
        try:
            # PIL -> tensor de Kornia (1, 3, H, W) con valores entre 0 y 1
            x = kornia.utils.image_to_tensor(np.array(self.imagen_trabajo)).float()
            x = x.unsqueeze(0) / 255.0
            H, W = x.shape[-2:]

            if n in (1, 2):
                grid = kornia.utils.create_meshgrid(H, W, normAalized_coordinates=True,
                                                    device=x.device, dtype=x.dtype)
                gx, gy = grid[..., 0], grid[..., 1]          # (1, H, W)

            if n == 1:      # REMOLINO
                m = max(H, W)
                sx, sy = W / m, H / m                        # corrige la proporción
                px, py = gx * sx, gy * sy
                r = (px ** 2 + py ** 2).sqrt()
                theta = float(self.v("fuerza")) * (1 - r / float(self.v("radio"))).clamp(min=0)
                qx = px * theta.cos() - py * theta.sin()
                qy = px * theta.sin() + py * theta.cos()
                resultado = kornia.geometry.transform.remap(
                    x, qx / sx, qy / sy, mode="bilinear", padding_mode="border",
                    align_corners=True, normalized_coordinates=True)

            elif n == 2:    # ONDAS
                a, f, fase = float(self.v("amp")), float(self.v("frec")), float(self.v("fase"))
                mx = gx + a * (f * PI * gy + fase).sin()
                my = gy + a * (f * PI * gx + fase).sin()
                resultado = kornia.geometry.transform.remap(
                    x, mx, my, mode="bilinear", padding_mode="border",
                    align_corners=True, normalized_coordinates=True)

            elif n == 3:    # DISTORSIÓN ELÁSTICA
                k, s, al = int(self.v("kernel")), float(self.v("sigma")), float(self.v("alpha"))
                resultado = kornia.augmentation.RandomElasticTransform(
                    kernel_size=(k, k), sigma=(s, s), alpha=(al, al), p=1.0)(x)

            elif n == 4:    # ESPEJO DE FERIA (Thin Plate Spline)
                resultado = kornia.augmentation.RandomThinPlateSpline(
                    scale=float(self.v("escala")), p=1.0)(x)

            elif n == 5:    # NEÓN
                bajo, alto = float(self.v("bajo")), float(self.v("alto"))
                if alto <= bajo:
                    alto = bajo + 0.01
                    self._avisos.append("Umbral alto debe ser mayor que el bajo (ajustado)")
                gris = kornia.color.rgb_to_grayscale(x)
                bordes = kornia.filters.canny(gris, low_threshold=bajo, high_threshold=alto)[1]
                g = float(self.v("glow"))
                k = int(g * 4) + 1
                if k % 2 == 0:
                    k += 1
                k = max(k, 3)
                halo = kornia.filters.gaussian_blur2d(bordes, (k, k), (g, g))
                luz = (bordes + 1.5 * halo).clamp(0, 1)
                color = x.new_tensor(self.v("color")).view(1, 3, 1, 1)
                resultado = (x * float(self.v("fondo")) * 0.6 + luz * color).clamp(0, 1)

            elif n == 6:    # CARICATURA
                suave = kornia.filters.bilateral_blur(
                    x, (7, 7), float(self.v("scolor")), (4.0, 4.0))
                niv = int(self.v("niveles"))
                cuant = (suave * niv).round() / niv
                um = float(self.v("bordes"))
                gris = kornia.color.rgb_to_grayscale(x)
                bordes = kornia.filters.canny(gris, low_threshold=um, high_threshold=um + 0.1)[1]
                resultado = cuant * (1 - bordes)

            elif n == 7:    # PIXEL ART
                p, niv = int(self.v("pixel")), int(self.v("niveles"))
                peq = kornia.geometry.transform.resize(
                    x, (max(1, H // p), max(1, W // p)), interpolation="area")
                peq = (peq * niv).round() / niv
                resultado = kornia.geometry.transform.resize(
                    peq, (H, W), interpolation="nearest")

            elif n == 8:    # GLITCH RGB
                t = x.new_tensor([[float(self.v("dx")), float(self.v("dy"))]])
                resultado = x.clone()
                resultado[:, 0:1] = kornia.geometry.transform.translate(
                    x[:, 0:1], t, padding_mode="border")
                resultado[:, 2:3] = kornia.geometry.transform.translate(
                    x[:, 2:3], -t, padding_mode="border")

            elif n == 9:    # SOMBRAS DE PLASMA
                r, i, c = float(self.v("rug")), float(self.v("inten")), float(self.v("cant"))
                resultado = kornia.augmentation.RandomPlasmaShadow(
                    roughness=(r, r), shade_intensity=(-i, -i),
                    shade_quantity=(c, c), p=1.0)(x)

            else:           # ESQUINAS HARRIS
                gris = kornia.color.rgb_to_grayscale(x)
                resp = kornia.feature.harris_response(gris, k=float(self.v("k")))
                resp = resp / resp.max().clamp(min=1e-8)
                mascara = (resp > float(self.v("umbral"))).float()
                t = int(self.v("punto"))
                mascara = kornia.morphology.dilation(mascara, x.new_ones(t, t))
                color = x.new_tensor(self.v("color")).view(1, 3, 1, 1)
                resultado = x * (1 - mascara) + mascara * color

            self.mostrar("pb2", self.a_pil(resultado))
            self.actualizar_estado()

        except Exception as e:
            print(f"Error en la operación {n}: {e}")
            self.actualizar_estado(error=str(e))

    # CONVERSIÓN TENSOR -> PIL

    @staticmethod
    def a_pil(x):
        x = x.detach().cpu().clamp(0, 1)
        if x.dim() == 4:
            x = x.squeeze(0)
        arr = kornia.utils.tensor_to_image(x)   
        return Image.fromarray((arr * 255).astype("uint8"))