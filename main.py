import tkinter as tk
from tkinter import ttk

# 1. IMPORTAMOS NUESTRA PESTAÑA PERSONALIZADA
from pestana_torchvision import PestanaTorchvision

# Configuración de la ventana principal
ventana = tk.Tk()
ventana.title("Proyecto Final - Librerías de Visión Artificial")
ventana.geometry("1100x700")

# Contenedor de pestañas
notebook = ttk.Notebook(ventana)
notebook.pack(fill='both', expand=True, padx=10, pady=10)

# Pestañas vacías para los compañeros
frame_kornia = ttk.Frame(notebook)
frame_pytorch = ttk.Frame(notebook)

# 2. CREAMOS LA PESTAÑA 3 LLAMANDO AL ARCHIVO
frame_torchvision = PestanaTorchvision(notebook)

# Agregamos las pestañas al contenedor
notebook.add(frame_kornia, text="1. Kornia")
notebook.add(frame_pytorch, text="2. PyTorch")
notebook.add(frame_torchvision, text="3. Torchvision") # Aquí se carga todo lo del otro archivo

# Iniciar la aplicación
ventana.mainloop()