# main.py

import sys
import os
import multiprocessing
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QFontDatabase, QIcon

# Importa os componentes necessários do nosso pacote 'poker'
from poker.ui import PokerAppQt
from poker.utils import resource_path
from poker.constants import POKER_STYLE_SHEET

def main():
    """ Ponto de entrada principal da aplicação. """
    # Essencial para empacotamento (PyInstaller) em Windows/macOS
    multiprocessing.freeze_support()

    app = QApplication(sys.argv)

    # --- Verificações e Carregamento de Recursos ---
    
    # Verifica a pasta de cartas
    cards_assets_path = resource_path('cards')
    if not os.path.isdir(cards_assets_path):
        print(f"ERRO: Pasta 'cards' não encontrada dentro de 'assets'. Verifique a estrutura do projeto.")
        # Idealmente, mostrar um QMessageBox aqui, mas print é suficiente para depuração.
        sys.exit(1)

    # Carregamento de fontes (se existirem)
    cinzel_path = resource_path("Cinzel-Bold.ttf")
    if os.path.exists(cinzel_path):
        QFontDatabase.addApplicationFont(cinzel_path)
    
    roboto_path = resource_path("Roboto-Regular.ttf")
    if os.path.exists(roboto_path):
        QFontDatabase.addApplicationFont(roboto_path)

    # Carregamento do ícone da janela (se existir)
    poker_icon_path = resource_path('poker_icon.png')
    if os.path.exists(poker_icon_path):
        app.setWindowIcon(QIcon(poker_icon_path))

    # Aplica a folha de estilos
    app.setStyleSheet(POKER_STYLE_SHEET)
    
    # Cria e exibe a janela principal
    window = PokerAppQt()
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()