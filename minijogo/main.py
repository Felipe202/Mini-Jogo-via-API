import uvicorn
import random
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict

# --- Configurações e Banco de Dados em Memória ---

app = FastAPI(
    title="Jogo da Forca API",
    description="API REST para um jogo de forca simples.",
    version="1.0.0"
)

# Lista de palavras para o jogo
WORD_LIST = ["PYTHON", "FASTAPI", "COMPUTADOR", "DESENVOLVEDOR", "ALGORITMO", "API", "SERVIDOR"]

# Bancos de dados simulados (em memória)
# Estrutura: {player_id: {"name": str, "id": int}}
players_db: Dict[int, dict] = {}

# Estrutura: {game_id: { ...dados do jogo... }}
games_db: Dict[int, dict] = {}

# Contadores para gerar IDs
player_id_counter = 1
game_id_counter = 1


# --- Modelos Pydantic (Request/Response) ---

class PlayerCreate(BaseModel):
    name: str


class PlayerResponse(BaseModel):
    player_id: int
    name: str


class GameStartRequest(BaseModel):
    player_id: int


class GameStateResponse(BaseModel):
    game_id: int
    masked_word: str
    attempts_left: int
    status: str  # IN_PROGRESS, WIN, LOSE
    message: Optional[str] = None


class GuessRequest(BaseModel):
    game_id: int
    letter: str


class GuessResponse(BaseModel):
    game_id: int
    masked_word: str
    attempts_left: int
    hit: bool
    status: str
    message: str


# --- Funções Auxiliares ---

def get_masked_word(secret_word: str, guessed_letters: set) -> str:
    """Retorna a palavra mascarada (ex: P _ T _ O N)"""
    return " ".join([letter if letter in guessed_letters else "_" for letter in secret_word])


# --- Endpoints da API ---

@app.get("/")
def index():
    return {"message": "Bem-vindo ao Jogo da Forca API! Consulte /docs para ver os endpoints."}


# 1. POST /players - Cria um jogador
@app.post("/players", response_model=PlayerResponse, status_code=201)
def create_player(player: PlayerCreate):
    global player_id_counter

    new_player = {
        "player_id": player_id_counter,
        "name": player.name
    }

    players_db[player_id_counter] = new_player
    player_id_counter += 1

    return new_player


# 2. POST /hangman/start - Inicia uma partida
@app.post("/hangman/start", response_model=GameStateResponse)
def start_game(data: GameStartRequest):
    global game_id_counter

    # Verifica se jogador existe
    if data.player_id not in players_db:
        raise HTTPException(status_code=404, detail="Jogador não encontrado.")

    secret_word = random.choice(WORD_LIST)

    new_game = {
        "game_id": game_id_counter,
        "player_id": data.player_id,
        "secret_word": secret_word,
        "guessed_letters": set(),  # Usamos set para não repetir letras
        "max_attempts": 6,
        "wrong_attempts": 0,
        "status": "IN_PROGRESS"
    }

    games_db[game_id_counter] = new_game
    game_id_counter += 1

    return {
        "game_id": new_game["game_id"],
        "masked_word": get_masked_word(secret_word, new_game["guessed_letters"]),
        "attempts_left": new_game["max_attempts"],
        "status": "IN_PROGRESS",
        "message": "Jogo iniciado! Boa sorte."
    }


# 3. POST /hangman/guess - Realiza um palpite
@app.post("/hangman/guess", response_model=GuessResponse)
def make_guess(data: GuessRequest):
    game = games_db.get(data.game_id)

    # Validações básicas
    if not game:
        raise HTTPException(status_code=404, detail="Jogo não encontrado.")

    if game["status"] != "IN_PROGRESS":
        return {
            "game_id": game["game_id"],
            "masked_word": get_masked_word(game["secret_word"], game["guessed_letters"]),
            "attempts_left": game["max_attempts"] - game["wrong_attempts"],
            "hit": False,
            "status": game["status"],
            "message": f"Este jogo já acabou. Status: {game['status']}"
        }

    # Normaliza a letra (Maiúscula e pega só a primeira caso mandem mais)
    letter = data.letter.upper()[0]

    if not letter.isalpha():
        raise HTTPException(status_code=400, detail="Envie apenas letras.")

    if letter in game["guessed_letters"]:
        return {
            "game_id": game["game_id"],
            "masked_word": get_masked_word(game["secret_word"], game["guessed_letters"]),
            "attempts_left": game["max_attempts"] - game["wrong_attempts"],
            "hit": False,
            "status": "IN_PROGRESS",
            "message": f"Você já tentou a letra '{letter}'."
        }

    # Processa a jogada
    game["guessed_letters"].add(letter)
    hit = letter in game["secret_word"]

    if not hit:
        game["wrong_attempts"] += 1

    # Atualiza Status
    attempts_left = game["max_attempts"] - game["wrong_attempts"]
    masked_word = get_masked_word(game["secret_word"], game["guessed_letters"])

    # Verifica Vitória (não há mais '_' na palavra mascarada)
    if "_" not in masked_word:
        game["status"] = "WIN"
        message = "Parabéns! Você venceu!"
    # Verifica Derrota
    elif attempts_left <= 0:
        game["status"] = "LOSE"
        message = f"Fim de jogo! A palavra era {game['secret_word']}."
        masked_word = game['secret_word']  # Revela a palavra no final
    else:
        message = "Boa! Continue assim." if hit else "Errou! Tente novamente."

    return {
        "game_id": game["game_id"],
        "masked_word": masked_word,
        "attempts_left": attempts_left,
        "hit": hit,
        "status": game["status"],
        "message": message
    }


# 4. GET /hangman/status/{game_id} - Consulta status
@app.get("/hangman/status/{game_id}", response_model=GameStateResponse)
def get_status(game_id: int):
    game = games_db.get(game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Jogo não encontrado.")

    attempts_left = game["max_attempts"] - game["wrong_attempts"]
    masked_word = get_masked_word(game["secret_word"], game["guessed_letters"])

    # Se perdeu, revela a palavra
    if game["status"] == "LOSE":
        masked_word = game["secret_word"]

    return {
        "game_id": game["game_id"],
        "masked_word": masked_word,
        "attempts_left": attempts_left,
        "status": game["status"],
        "message": f"Status atual: {game['status']}"
    }


# 5. GET /hangman/scoreboard - Placar
@app.get("/hangman/scoreboard")
def get_scoreboard():
    scoreboard = []

    for p_id, player in players_db.items():
        stats = {"player": player["name"], "wins": 0, "losses": 0, "total_games": 0}

        # Percorre todos os jogos para contar vitórias deste jogador
        for g_id, game in games_db.items():
            if game["player_id"] == p_id:
                stats["total_games"] += 1
                if game["status"] == "WIN":
                    stats["wins"] += 1
                elif game["status"] == "LOSE":
                    stats["losses"] += 1

        scoreboard.append(stats)

    # Ordena quem tem mais vitórias
    scoreboard.sort(key=lambda x: x["wins"], reverse=True)

    return scoreboard


if __name__ == "__main__":
    print()
    print("========================================================")
    print("   JOGO DA FORCA INICIADO COM SUCESSO! 🚀")
    print("========================================================")
    print("   Para jogar, acesse o link abaixo (Segure Ctrl + Clique):")
    print()
    print("   👉 http://localhost:8000/docs")
    print()
    print("========================================================")
    print()
    uvicorn.run(app, host="localhost", port=8000)