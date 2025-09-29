# poker/logic.py

from collections import Counter
from itertools import combinations
from .utils import resource_path
from .constants import HAND_STRENGTH

class Card:
    def __init__(self, value, suit_letter):
        self.value_map = {'2':2,'3':3,'4':4,'5':5,'6':6,'7':7,'8':8,'9':9,'T':10,'J':11,'Q':12,'K':13,'A':14}
        self.value_name_map = {'A': 'ace', 'K': 'king', 'Q': 'queen', 'J': 'jack', 'T': '10', '9':'9', '8':'8', '7':'7', '6':'6', '5':'5', '4':'4', '3':'3', '2':'2'}
        self.suit_map = {'C': 'clubs', 'O': 'diamonds', 'P': 'spades', 'E': 'hearts'}
        self.value = value.upper()
        self.suit_letter = suit_letter.upper()
    def get_rank(self): return self.value_map[self.value]
    def get_suit_name(self): return self.suit_map[self.suit_letter]
    def get_value_name(self): return self.value_name_map[self.value]
    def get_image_path(self):
        value_name = self.get_value_name()
        suit_name = self.get_suit_name()
        
        file_name = f'{value_name}_of_{suit_name}.svg'
        if value_name == '10':
            file_name = f'10_of_{suit_name}.svg'
        
        path_fragment = f'cards/{file_name}'
        return resource_path(path_fragment)
    def __repr__(self): return f'{self.value}{self.suit_letter}'

def create_deck():
    values = ['2','3','4','5','6','7','8','9','T','J','Q','K','A']
    suits = ['C','O','E','P'] # Copas, Ouros, Espadas, Paus
    return [Card(v,s) for v in values for s in suits]

def classify_hand(cards):
    if not cards: return "Nenhuma"
    counts = Counter(c.value for c in cards)
    values_count = sorted(counts.values(), reverse=True)
    suits = [c.suit_letter for c in cards]
    flush = max(Counter(suits).values()) >= 5
    unique_ranks = sorted(list(set(c.get_rank() for c in cards)), reverse=True)
    straight = False
    if len(unique_ranks) >= 5:
        for i in range(len(unique_ranks) - 4):
            if unique_ranks[i] - unique_ranks[i+4] == 4:
                straight = True
                break
        if set(r.get_rank() for r in cards).issuperset({14, 2, 3, 4, 5}): # A-5 Straight (Wheel)
            straight = True
    if flush and straight: return "Straight Flush"
    if values_count[0] == 4: return "Quadra"
    if values_count[0] == 3 and values_count[1] >= 2: return "Full House"
    if flush: return "Flush"
    if straight: return "Straight"
    if values_count[0] == 3: return "Trinca"
    if values_count[0] == 2 and values_count[1] == 2: return "Dois Pares"
    if values_count[0] == 2: return "Par"
    return "Carta Alta"

def evaluate_five_card_hand(hand):
    ranks = sorted([c.get_rank() for c in hand], reverse=True)
    suits = {c.suit_letter for c in hand}
    counts = Counter(ranks)
    is_flush = len(suits) == 1
    is_straight = (ranks[0] - ranks[4] == 4 and len(set(ranks)) == 5) or (ranks == [14, 5, 4, 3, 2])
    
    if is_straight and is_flush: return (HAND_STRENGTH["Straight Flush"], ranks[0] if ranks != [14, 5, 4, 3, 2] else 5)
    
    vals_by_count = sorted(counts.keys(), key=lambda k: (counts[k], k), reverse=True)
    if counts[vals_by_count[0]] == 4: return (HAND_STRENGTH["Quadra"], vals_by_count[0], vals_by_count[1])
    if counts[vals_by_count[0]] == 3 and counts[vals_by_count[1]] == 2: return (HAND_STRENGTH["Full House"], vals_by_count[0], vals_by_count[1])
    if is_flush: return (HAND_STRENGTH["Flush"],) + tuple(ranks)
    if is_straight: return (HAND_STRENGTH["Straight"], ranks[0] if ranks != [14, 5, 4, 3, 2] else 5)
    if counts[vals_by_count[0]] == 3: return (HAND_STRENGTH["Trinca"], vals_by_count[0]) + tuple(k for k in ranks if k != vals_by_count[0])
    if counts[vals_by_count[0]] == 2 and counts[vals_by_count[1]] == 2: return (HAND_STRENGTH["Dois Pares"], vals_by_count[0], vals_by_count[1]) + tuple(k for k in ranks if k not in vals_by_count[:2])
    if counts[vals_by_count[0]] == 2: return (HAND_STRENGTH["Par"], vals_by_count[0]) + tuple(k for k in ranks if k != vals_by_count[0])
    
    return (HAND_STRENGTH["Carta Alta"],) + tuple(ranks)

def get_best_hand(cards):
    best_score = (-1,)
    for combo in combinations(cards, 5):
        score = evaluate_five_card_hand(list(combo))
        if score > best_score:
            best_score = score
    return best_score

def get_recommendation(equity, pot_size, to_call):
    win_chance = equity
    if to_call == 0:
        return f"Apostar ou Checar (Chance de vitória: {win_chance:.1f}%)"
    
    required_equity = (to_call / (pot_size + to_call)) * 100
    if equity > required_equity + 15:
        return f"Aumentar | Agressivo (Chance de vitória: {win_chance:.1f}%)"
    if equity > required_equity + 5:
        return f"Pagar ou Aumentar | Favorável (Chance de vitória: {win_chance:.1f}%)"
    if equity >= required_equity:
        return f"Pagar | Decisão Marginal (Chance de vitória: {win_chance:.1f}%)"
    
    return f"Desistir | Não lucrativo (Chance de vitória: {win_chance:.1f}%)"