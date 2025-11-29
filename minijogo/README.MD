Jogo da Forca API (Hangman Game API)

Este projeto implementa o clássico Jogo da Forca (Secret Word Game) como uma API RESTful simples, atendendo aos requisitos da atividade final.

🎲 Opção Escolhida

Opção 1: Jogo de Forca (Palavra Secreta)

🛠️ Tecnologias e Frameworks Utilizados

Linguagem: Python 3.x

Framework Web: FastAPI (com Uvicorn como servidor ASGI)

Validação de Dados: Pydantic

🚀 Como Rodar o Projeto

1. Pré-requisitos

Certifique-se de ter o Python 3 instalado em seu ambiente.

2. Instalação das Dependências

Utilize o pip para instalar os pacotes necessários:

pip install fastapi uvicorn pydantic


3. Execução do Servidor

Execute o arquivo main.py para iniciar o servidor:

python main.py


Ao iniciar, o terminal exibirá o endereço de acesso à documentação interativa:

========================================================
   JOGO DA FORCA INICIADO COM SUCESSO! 🚀
========================================================
   Para jogar, acesse o link abaixo (Segure Ctrl + Clique):
   
   👉 http://localhost:8000/docs
   
========================================================


O servidor estará rodando em http://localhost:8000.

🎮 Endpoints da API

O jogo é "jogado" inteiramente através de requisições HTTP (utilize Postman, Insomnia, cURL, ou a interface /docs).

1. Criar um Jogador

Cria um novo registro de jogador para o placar.

Endpoint: POST /players

Corpo da Requisição (Request Body):

{
  "name": "Maria"
}


Resposta (Response):

{
  "player_id": 1,
  "name": "Maria"
}


2. Iniciar uma Nova Partida

Inicia um jogo de forca, sorteando uma palavra da lista interna e definindo 6 tentativas.

Endpoint: POST /hangman/start

Corpo da Requisição (Request Body): (Utilize o player_id obtido no passo anterior)

{
  "player_id": 1
}


Resposta (Response):

{
  "game_id": 10,
  "masked_word": "_ _ _ _ _ _ _ _",
  "attempts_left": 6,
  "status": "IN_PROGRESS",
  "message": "Jogo iniciado! Boa sorte."
}


3. Realizar um Palpite

Tenta adivinhar uma letra na palavra secreta.

Endpoint: POST /hangman/guess

Corpo da Requisição (Request Body):

{
  "game_id": 10,
  "letter": "A"
}


Resposta de Acerto (Response - Hit):

{
  "game_id": 10,
  "masked_word": "_ A _ _ _ _ _ _",
  "attempts_left": 6,
  "hit": true,
  "status": "IN_PROGRESS",
  "message": "Boa! Continue assim."
}


Resposta de Erro (Response - Miss):

{
  "game_id": 10,
  "masked_word": "_ A _ _ _ _ _ _",
  "attempts_left": 5,
  "hit": false,
  "status": "IN_PROGRESS",
  "message": "Errou! Tente novamente."
}


4. Consultar Status da Partida

Retorna o estado atual (palavra, tentativas, status).

Endpoint: GET /hangman/status/{game_id}

Exemplo: GET /hangman/status/10

Resposta (Response): (O mesmo formato do GameStateResponse)

{
  "game_id": 10,
  "masked_word": "_ A _ _ _ _ _ _",
  "attempts_left": 5,
  "status": "IN_PROGRESS",
  "message": "Status atual: IN_PROGRESS"
}


5. Placar (Scoreboard)

Retorna o histórico agregado de vitórias e derrotas por jogador, ordenado por número de vitórias.

Endpoint: GET /hangman/scoreboard

Resposta (Response):

[
  {
    "player": "Maria",
    "wins": 1,
    "losses": 0,
    "total_games": 1
  },
  {
    "player": "João",
    "wins": 0,
    "losses": 2,
    "total_games": 2
  }
]
