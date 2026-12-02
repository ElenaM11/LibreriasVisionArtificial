# Proyecto Final: Librerías de Visión Artificial con Python

## Descripción

Aplicación de escritorio desarrollada en Python que permite aplicar y visualizar diferentes transformaciones y efectos digitales sobre imágenes utilizando tres librerías de visión artificial: **PyTorch, Torchvision y Kornia**.

El sistema cuenta con una interfaz gráfica desarrollada con Tkinter, organizada en tres pestañas independientes, una para cada librería. Permite cargar imágenes, seleccionar operaciones, modificar parámetros y comparar la imagen original con el resultado obtenido.

## Tecnologías utilizadas

- Python
- Tkinter y ttk
- PyTorch
- Torchvision
- Kornia
- Pillow (PIL)
- NumPy

## Instalación

### 1. Clonar o descargar el proyecto

Descargar el repositorio y abrir la carpeta desde una terminal.

### 2. Crear un entorno virtual

```bash
python -m venv venv
```

### 3. Activar el entorno virtual

**Windows (PowerShell):**

```powershell
venv\Scripts\Activate.ps1
```

**Windows (CMD):**

```cmd
venv\Scripts\activate
```

### 4. Instalar las dependencias

```bash
pip install torch torchvision pillow numpy kornia
```

### 5. Ejecutar la aplicación

```bash
python main.py
```

## Librerías utilizadas

| Librería | Función dentro del proyecto |
|---|---|
| PyTorch | Procesamiento de imágenes mediante tensores, convoluciones y operaciones matemáticas. |
| Torchvision | Aplicación de transformaciones y aumentos de imágenes. |
| Kornia | Procesamiento de imágenes y transformaciones diferenciables mediante tensores. |
| Pillow | Apertura, conversión y visualización de imágenes. |
| NumPy | Manipulación de matrices y conversión de imágenes. |
| Tkinter | Desarrollo de la interfaz gráfica. |

## Funcionalidades

### 1. PyTorch

Implementa diez operaciones de procesamiento de imágenes:

1. Bordes Sobel.
2. Relieve.
3. Viñeta.
4. Pixelado fuerte.
5. Remolino fuerte.
6. Filtro pasa altas.
7. Ecualización de histograma.
8. Mapa de calor.
9. Efecto sepia.
10. Balance de blancos.

Permite modificar parámetros como intensidad del relieve, viñeta, tamaño del pixelado, fuerza del remolino, frecuencia y mezcla sepia.

### 2. Torchvision

Implementa diez transformaciones:

1. Escala de grises.
2. Invertir colores.
3. Brillo.
4. Contraste.
5. Nitidez.
6. Solarización.
7. Desenfoque gaussiano.
8. Posterización.
9. Rotación.
10. Recorte central.

Incluye controles numéricos para ajustar los valores de cada transformación, con validación de rangos permitidos.

### 3. Kornia

Implementa diez efectos de procesamiento:

1. Remolino.
2. Ondas.
3. Distorsión elástica.
4. Espejo de feria.
5. Neón.
6. Caricatura.
7. Pixel art.
8. Glitch RGB.
9. Sombras de plasma.
10. Detección de esquinas Harris.

Permite ajustar parámetros como fuerza, radio, amplitud, frecuencia, sigma, alpha, umbrales, colores y tamaños de píxel.

## Estructura del proyecto

```text
PROYECTO/
│
├── main.py
│
├── pestana_pytorch.py
├── diseno_pytorch.py
│
├── pestana_torchvision.py
├── diseno_torchvision.py
│
├── pestana_kornia.py
├── diseno_kornia.py
│
├── requirements.txt
│
└── README.md
```

## Formatos de imagen compatibles

- PNG
- JPG
- JPEG
- BMP

Las imágenes se convierten al formato RGB para facilitar su procesamiento.

## Interfaz gráfica

La aplicación presenta tres pestañas:

- **Kornia:** efectos geométricos, filtros y detección de características.
- **PyTorch:** operaciones matemáticas, convoluciones y procesamiento mediante tensores.
- **Torchvision:** transformaciones y ajustes de imágenes.

Cada pestaña permite visualizar la imagen original y la imagen transformada.

## Dependencias

Las dependencias del proyecto se encuentran en `requirements.txt`:

```text
torch
torchvision
pillow
numpy
kornia
```

Instalación:

```bash
pip install -r requirements.txt
```

## Autoras

- **CECILIA BELEN PARY TARIFA**
- **ARACELY NOELIA GOMEZ VALDIVIA**
- **MANAMI ELENA HERRERA QUISBERT**

Proyecto académico final - Procesamiento Digital de Imágenes– Librerías de Visión Artificial.

---

**Nota:** Se recomienda utilizar un entorno virtual para mantener organizadas las dependencias del proyecto.
