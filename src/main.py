# src/main.py

import sys
import os
import tkinter as tk
from ui.app import JsonEditorApp
import customtkinter as ctk

# Adiciona o diretório 'src' ao path para permitir importações relativas
# Isso é útil se você executar o script de outro diretório
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


if __name__ == "__main__":
    root = ctk.CTk()
    app = JsonEditorApp(root)
    root.mainloop()


# TODO colocar listagem de arquivo emitidos no projeto
# Se for dar erro esta na append_to_doc na fonte

# VIBECODE
