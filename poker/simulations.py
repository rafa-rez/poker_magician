# poker/simulation.py

import random
import multiprocessing
from functools import partial
from collections import Counter
from PyQt6.QtCore import QObject, pyqtSignal

from .logic import create_deck, get_best_hand, classify_hand
from .constants import HAND_STRENGTH

def _run_simulation_chunk(chunk_size, hand, board, remaining_deck, cards_to_come, num_opponents):
    """Executa um 'pedaço' de simulações em um único processo."""
    local_equity_points = 0.0
    local_draws_info = Counter()
    
    for _ in range(chunk_size):
        cards_needed = cards_to_come + (num_opponents * 2)
        if len(remaining_deck) < cards_needed:
            continue
            
        sample = random.sample(remaining_deck, k=cards_needed)
        board_sample = board + sample[:cards_to_come]
        opponents_hands = [sample[cards_to_come + j*2 : cards_to_come + j*2 + 2] for j in range(num_opponents)]

        player_score = get_best_hand(hand + board_sample)
        opponents_scores = [get_best_hand(opp_hand + board_sample) for opp_hand in opponents_hands]
        best_opponent_score = max(opponents_scores) if opponents_scores else (-1,)

        if player_score > best_opponent_score:
            local_equity_points += 1.0
        elif player_score == best_opponent_score:
            num_tied = 1 + sum(1 for score in opponents_scores if score == player_score)
            local_equity_points += 1.0 / num_tied

        local_draws_info[classify_hand(hand + board_sample)] += 1
        
    return local_equity_points, local_draws_info

class Worker(QObject):
    """
    Worker que executa as simulações em paralelo usando multiprocessing.
    Ele vive em uma QThread para não bloquear a UI enquanto gerencia os processos.
    """
    finished = pyqtSignal(tuple)
    progress = pyqtSignal(int)

    def __init__(self, hand, board, simulations, num_opponents):
        super().__init__()
        self.hand = hand
        self.board = board
        self.simulations = simulations
        self.num_opponents = num_opponents

    def run(self):
        all_cards = self.hand + self.board
        deck = create_deck()
        used_card_strs = {repr(c) for c in all_cards}
        remaining_deck = [c for c in deck if repr(c) not in used_card_strs]

        cards_to_come = max(0, 5 - len(self.board))
        total_iters = self.simulations

        # Configuração da paralelização
        num_processes = multiprocessing.cpu_count()
        chunk_size = total_iters // num_processes
        chunks = [chunk_size] * num_processes
        remainder = total_iters % num_processes
        for i in range(remainder):
            chunks[i] += 1
        
        chunks = [c for c in chunks if c > 0]
        if not chunks:
            self.finished.emit((0, classify_hand(self.hand + self.board), {}))
            return

        total_equity_points = 0.0
        total_draws_info = Counter()
        
        task_func = partial(_run_simulation_chunk, 
                              hand=self.hand, 
                              board=self.board, 
                              remaining_deck=remaining_deck, 
                              cards_to_come=cards_to_come, 
                              num_opponents=self.num_opponents)

        completed_sims = 0
        with multiprocessing.Pool(processes=num_processes) as pool:
            results = pool.imap_unordered(task_func, chunks)
            
            for i, (equity_points, draws_info) in enumerate(results):
                total_equity_points += equity_points
                total_draws_info.update(draws_info)
                
                # Atualiza a barra de progresso com base nos chunks concluídos
                # (uma aproximação, mas eficaz para a UI)
                progress_percent = int(((i + 1) / len(chunks)) * 100)
                self.progress.emit(progress_percent)

        self.progress.emit(100)

        equity = (total_equity_points / total_iters) * 100
        all_categories = list(HAND_STRENGTH.keys())
        draws_percent = {cat: total_draws_info.get(cat, 0) / total_iters * 100 for cat in all_categories}
        draws_percent = dict(sorted(draws_percent.items(), key=lambda x: HAND_STRENGTH[x[0]], reverse=True))
        current_hand_strength = classify_hand(self.hand + self.board)

        self.finished.emit((equity, current_hand_strength, draws_percent))