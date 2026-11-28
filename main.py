import tkinter as tk
from tkinter import ttk

from pestana_kornia import PestanaKornia             
from pestana_torchvision import PestanaTorchvision
from pestana_pytorch import PestanaPytorch

ventana = tk.Tk()
ventana.title("Proyecto Final - Librerias de Vision Artificial")
ventana.geometry("1100x700")

notebook = ttk.Notebook(ventana)
notebook.pack(fill="both", expand=True, padx=10, pady=10)

frame_kornia = PestanaKornia(notebook)                
frame_pytorch = PestanaPytorch(notebook)
frame_torchvision = PestanaTorchvision(notebook)

notebook.add(frame_kornia, text="1. Kornia")
notebook.add(frame_pytorch, text="2. PyTorch")
notebook.add(frame_torchvision, text="3. Torchvision")

ventana.mainloop()