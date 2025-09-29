# poker/ui.py

from PyQt6.QtWidgets import (QApplication, QWidget, QLabel, QPushButton, QVBoxLayout,
                             QHBoxLayout, QDialog, QGridLayout, QGroupBox, QLineEdit,
                             QProgressBar)
from PyQt6.QtGui import QIcon, QPixmap, QFont, QIntValidator, QDoubleValidator
from PyQt6.QtCore import Qt, pyqtSignal, QSize, QThread

from .logic import Card, get_recommendation
from .simulation import Worker
from .utils import resource_path

class CardSelectorDialog(QDialog):
    card_selected = pyqtSignal(Card)
    def __init__(self, used_cards_repr, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Selecione uma Carta")
        self.used_cards_repr = used_cards_repr
        self.layout = QGridLayout(self)
        self.setFixedSize(520, 240)
        
        suits = ['E','P','O','C'] # Ordem visual: Copas, Espadas, Ouros, Paus
        values = ['A','K','Q','J','T','9','8','7','6','5','4','3','2']
        
        for row, suit in enumerate(suits):
            for col, value in enumerate(values):
                card = Card(value, suit)
                button = QPushButton()
                button.setIcon(QIcon(card.get_image_path()))
                button.setIconSize(QSize(35, 50))
                button.setFixedSize(40, 60)
                if repr(card) in self.used_cards_repr:
                    button.setEnabled(False)
                button.clicked.connect(lambda _, c=card: self.on_card_click(c))
                self.layout.addWidget(button, row, col)

    def on_card_click(self, card):
        self.card_selected.emit(card)
        self.accept()

class ClickableCardDisplay(QLabel):
    clicked = pyqtSignal()
    rightClicked = pyqtSignal()
    def __init__(self, placeholder_text, parent=None):
        super().__init__(parent)
        self.placeholder_text = placeholder_text
        self.card = None
        self.setFixedSize(80, 115)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setFont(QFont("Arial", 10))
        self.clear_card()
        
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
        elif event.button() == Qt.MouseButton.RightButton:
            if self.card:
                self.rightClicked.emit()

    def set_card(self, card):
        self.card = card
        pixmap = QPixmap(card.get_image_path())
        self.setPixmap(pixmap.scaled(self.size(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        self.setText("")
        self.setStyleSheet("border: none; border-radius: 0px;")

    def clear_card(self):
        self.card = None
        self.setPixmap(QPixmap())
        self.setText(self.placeholder_text)
        self.setStyleSheet("border: 2px dashed #777; border-radius: 5px;")

class PokerAppQt(QWidget):
    def __init__(self):
        super().__init__()
        self.hand_cards = [None, None]
        self.board_cards = [None, None, None, None, None]
        self.thread = None
        self.worker = None
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle("Poker Magician")
        self.setMinimumSize(800, 600)
        main_layout = QHBoxLayout(self)
        left_layout = QVBoxLayout()
        right_layout = QVBoxLayout()
        
        # Minha Mão
        hand_group = QGroupBox("Minha Mão")
        hand_group.setToolTip("Clique esquerdo em um espaço para adicionar uma carta.\nClique direito em uma carta para removê-la.")
        hand_layout = QHBoxLayout()
        self.hand_displays = [ClickableCardDisplay("Carta 1"), ClickableCardDisplay("Carta 2")]
        hand_layout.addWidget(self.hand_displays[0]); hand_layout.addWidget(self.hand_displays[1])
        hand_group.setLayout(hand_layout)
        
        # Cartas da Mesa
        board_group = QGroupBox("Cartas da Mesa")
        board_group.setToolTip("Clique esquerdo em um espaço para adicionar uma carta.\nClique direito em uma carta para removê-la.")
        board_layout = QHBoxLayout()
        placeholders = ["Flop 1", "Flop 2", "Flop 3", "Turn", "River"]
        self.board_displays = [ClickableCardDisplay(p) for p in placeholders]
        for display in self.board_displays: board_layout.addWidget(display)
        board_group.setLayout(board_layout)

        # Conexões dos slots
        for i, slot in enumerate(self.hand_displays):
            slot.clicked.connect(lambda _, index=i: self.on_slot_clicked(index, 'hand'))
            slot.rightClicked.connect(lambda _, index=i: self.on_slot_right_clicked(index, 'hand'))
        for i, slot in enumerate(self.board_displays):
            slot.clicked.connect(lambda _, index=i: self.on_slot_clicked(index, 'board'))
            slot.rightClicked.connect(lambda _, index=i: self.on_slot_right_clicked(index, 'board'))
        
        # Pote e Oponentes
        pot_group = QGroupBox("Pote e Oponentes")
        pot_v_layout = QVBoxLayout()
        pot_h_layout = QHBoxLayout(); pot_prefix = QLabel("   $   "); pot_prefix.setObjectName("prefixLabel"); self.pot_entry = QLineEdit(); self.pot_entry.setPlaceholderText("Pote Total")
        self.pot_entry.setValidator(QDoubleValidator(0.0, 99999999.0, 2)); pot_h_layout.addWidget(pot_prefix); pot_h_layout.addWidget(self.pot_entry)
        call_h_layout = QHBoxLayout(); call_prefix = QLabel("   $   "); call_prefix.setObjectName("prefixLabel"); self.call_entry = QLineEdit(); self.call_entry.setPlaceholderText("Valor a Pagar")
        self.call_entry.setValidator(QDoubleValidator(0.0, 99999999.0, 2)); call_h_layout.addWidget(call_prefix); call_h_layout.addWidget(self.call_entry)
        opp_h_layout = QHBoxLayout(); opp_prefix = QLabel(" 👤 "); opp_prefix.setObjectName("prefixLabel"); self.opponents_entry = QLineEdit(); self.opponents_entry.setPlaceholderText("Oponentes")
        self.opponents_entry.setValidator(QIntValidator(1, 10)); opp_h_layout.addWidget(opp_prefix); opp_h_layout.addWidget(self.opponents_entry)
        pot_v_layout.addLayout(pot_h_layout); pot_v_layout.addLayout(call_h_layout); pot_v_layout.addLayout(opp_h_layout); pot_group.setLayout(pot_v_layout)

        # Botões e Barra de Progresso
        clear_button = QPushButton("Limpar Tudo"); clear_button.setObjectName("clearButton"); clear_button.clicked.connect(self.clear_all)
        self.calc_btn = QPushButton("Analisar Mão"); self.calc_btn.setFixedHeight(40); self.calc_btn.clicked.connect(self.run_calculation)
        self.progress_bar = QProgressBar(); self.progress_bar.setVisible(False)

        # Layout da Esquerda
        left_layout.addWidget(hand_group); left_layout.addWidget(board_group); left_layout.addWidget(pot_group); left_layout.addStretch(); left_layout.addWidget(clear_button); left_layout.addWidget(self.calc_btn); left_layout.addWidget(self.progress_bar)
        
        # Layout da Direita (Resultados)
        title_label = QLabel("Poker Magician"); title_label.setObjectName("titleLabel"); title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.result_label = QLabel("Selecione as cartas e analise a mão."); self.result_label.setObjectName("resultLabel"); self.result_label.setWordWrap(True); self.result_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.analysis_label = QLabel(); self.analysis_label.setWordWrap(True)
        right_layout.addWidget(title_label); right_layout.addWidget(self.result_label); right_layout.addWidget(QLabel("<b>Análise Detalhada:</b>")); right_layout.addWidget(self.analysis_label); right_layout.addStretch()

        # Layout Principal
        main_layout.addLayout(left_layout, 1); main_layout.addLayout(right_layout, 1)

    def on_slot_clicked(self, index, slot_type):
        all_cards = self.hand_cards + self.board_cards
        used_cards_repr = [repr(c) for c in all_cards if c]
        selector = CardSelectorDialog(used_cards_repr, self)
        selector.card_selected.connect(lambda card, idx=index, s_type=slot_type: self.set_card_in_slot(card, idx, s_type))
        selector.exec()

    def set_card_in_slot(self, card, index, slot_type):
        if slot_type == 'hand':
            self.hand_cards[index] = card
            self.hand_displays[index].set_card(card)
        else:
            self.board_cards[index] = card
            self.board_displays[index].set_card(card)

    def on_slot_right_clicked(self, index, slot_type):
        if slot_type == 'hand':
            self.hand_cards[index] = None
            self.hand_displays[index].clear_card()
        else:
            self.board_cards[index] = None
            self.board_displays[index].clear_card()

    def clear_all(self):
        self.hand_cards = [None, None]
        self.board_cards = [None, None, None, None, None]
        for slot in self.hand_displays + self.board_displays:
            slot.clear_card()
        self.result_label.setText("Seleção limpa. Escolha novas cartas.")
        self.analysis_label.setText("")
        self.pot_entry.clear(); self.call_entry.clear(); self.opponents_entry.clear()

    def run_calculation(self):
        final_hand = [c for c in self.hand_cards if c]
        final_board = [c for c in self.board_cards if c]
        if len(final_hand) != 2:
            self.result_label.setText("Erro: Selecione 2 cartas para a sua mão.")
            return
        if not self.opponents_entry.text():
            self.result_label.setText("Erro: Preencha o número de oponentes.")
            return
        
        try:
            simulations = 50000
            pot_size = float(self.pot_entry.text() or 0)
            to_call = float(self.call_entry.text() or 0)
            num_opponents = int(self.opponents_entry.text())
            
            self.thread = QThread()
            self.worker = Worker(final_hand, final_board, simulations, num_opponents)
            self.worker.moveToThread(self.thread)
            
            self.thread.started.connect(self.worker.run)
            self.worker.finished.connect(self.handle_results)
            self.worker.finished.connect(self.thread.quit)
            self.worker.finished.connect(self.worker.deleteLater)
            self.thread.finished.connect(self.thread.deleteLater)
            self.worker.progress.connect(self.progress_bar.setValue)
            
            self.calc_btn.setEnabled(False)
            self.progress_bar.setValue(0)
            self.progress_bar.setVisible(True)
            self.result_label.setText("Calculando equidade...")
            self.analysis_label.setText("")
            self.thread.start()
        except Exception as e:
            self.result_label.setText(f"Erro na configuração: {e}")
            self.calc_btn.setEnabled(True)

    def handle_results(self, result):
        equity, strength, draws = result
        pot_size = float(self.pot_entry.text() or 0)
        to_call = float(self.call_entry.text() or 0)
        
        recommendation = get_recommendation(equity, pot_size, to_call)
        self.result_label.setText(recommendation)
        
        required_equity = (to_call / (pot_size + to_call)) * 100 if (pot_size + to_call) > 0 else 0
        
        analysis_text = (f"<b>Chance de Vitória (Equidade):</b> {equity:.1f}%<br>"
                         f"<b>Equidade Mínima para Pagar:</b> {required_equity:.1f}%<br>"
                         f"<b>Mão Atual:</b> {strength}<br><br>"
                         f"Sua chance de ganhar o pote é de <b>{equity:.1f}%</b>. A aposta atual exige no mínimo <b>{required_equity:.1f}%</b> de chance para ser lucrativa.<br><br>"
                         "<b>Probabilidade de Mãos Finais:</b><br>")
        
        for h, pct in draws.items():
            if pct > 0.5:
                analysis_text += f"- {h}: {pct:.1f}%<br>"
                
        self.analysis_label.setText(analysis_text)
        self.calc_btn.setEnabled(True)
        self.progress_bar.setVisible(False)