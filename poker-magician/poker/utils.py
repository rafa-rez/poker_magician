# poker/utils.py

import sys
import os

def resource_path(relative_path: str) -> str:
    """ 
    Obtém o caminho absoluto para o recurso, funciona para desenvolvimento
    e para o executável criado pelo PyInstaller.
    """
    try:
        # PyInstaller cria uma pasta temporária e armazena o caminho em _MEIPASS
        base_path = sys._MEIPASS
    except AttributeError:
        # Se não estiver empacotado, o base_path é o diretório raiz do projeto
        base_path = os.path.abspath(".")
    
    # Constrói o caminho para a pasta 'assets' e depois para o recurso
    return os.path.join(base_path, 'assets', relative_path)