<div style="display: flex; align-items: center;">
  <img src="assets/poker_icon.png" alt="Poker Magician Icon" width="42"/>
  <h1 style="margin-left: 15px;">Poker Magician ♠️♦️♣️♥️</h1>
</div>
<br>



Poker Magician é uma calculadora de equidade de poker para Texas Hold'em, construída com Python e PyQt6. Ela utiliza simulações de Monte Carlo paralelizadas para calcular rapidamente a probabilidade de vitória de uma mão contra um número de oponentes.

## ✨ Funcionalidades

* Interface gráfica intuitiva para selecionar suas cartas e as da mesa.
* Cálculo de equidade (chance de vitória) ultra-rápido usando `multiprocessing`.
* Recomendações de jogada (Fold, Call, Raise) baseadas em Pot Odds.
* Análise detalhada da probabilidade de formar cada tipo de mão final (Flush, Straight, etc.).
* Design customizado com tema escuro.

## 🚀 Como Executar

1.  **Clone o repositório:**
    ```bash
    git clone https://github.com/rafa-rez/poker-magician.git
    cd poker-magician
    ```

2.  **Crie um ambiente virtual (recomendado):**
    ```bash
    python -m venv venv
    source venv/bin/activate  # No Windows: venv\Scripts\activate
    ```

3.  **Instale as dependências:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Execute a aplicação:**
    ```bash
    python main.py
    ```

## 🛠️ Tecnologias Utilizadas

* **Python 3**
* **PyQt6:** Para a interface gráfica.
* **Multiprocessing:** Para paralelização dos cálculos de Monte Carlo.