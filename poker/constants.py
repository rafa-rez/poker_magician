# poker/constants.py

# Dicionário que define a força de cada tipo de mão para comparações
HAND_STRENGTH = {
    "Carta Alta": 1,
    "Par": 2,
    "Dois Pares": 3,
    "Trinca": 4,
    "Straight": 5,
    "Flush": 6,
    "Full House": 7,
    "Quadra": 8,
    "Straight Flush": 9
}

# Folha de estilos (CSS) para a aplicação PyQt6
POKER_STYLE_SHEET = """
QWidget { background-color: #1c1c1c; color: #f0f0f0; font-family: 'Roboto', Arial; }
QGroupBox {
    font-size: 16px;
    font-weight: bold;
    border: 1px solid #444;
    border-radius: 8px;
    margin-top: 1ex;
    background-color: #2b2b2b;
    padding-top: 15px;
}
QGroupBox::title { subcontrol-origin: margin; subcontrol-position: top center; padding: 0 5px; }
QLineEdit { background-color: #3f3f3f; border: 1px solid #555; border-radius: 4px; padding: 6px; font-size: 14px; }
QPushButton { background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #d32f2f, stop:1 #c43a3a); color: white; border: 1px solid #a02a2a; border-radius: 4px; padding: 8px 12px; font-size: 14px; font-weight: bold; }
QPushButton:hover { background-color: #e53935; }
QPushButton#clearButton { background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #555, stop:1 #333); border: 1px solid #555; }
QPushButton#clearButton:hover { background-color: #666; }
QPushButton:disabled { background-color: #444; border: 1px solid #555; color: #888; }
QLabel#titleLabel { font-size: 28px; font-weight: bold; color: #c43a3a; font-family: 'Cinzel', Arial; }
QLabel#resultLabel { font-size: 16px; font-weight: bold; padding: 8px; border: 1px solid #c43a3a; border-radius: 5px; background-color: #2b2b2b; }
QProgressBar { border: 1px solid #555; border-radius: 5px; text-align: center; background-color: #3f3f3f; color: #f0f0f0; }
QProgressBar::chunk { background-color: #c43a3a; border-radius: 4px; }
QLabel#prefixLabel { font-size: 18px; color: #c43a3a; }
"""