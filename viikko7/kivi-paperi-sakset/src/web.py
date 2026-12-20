import os
import secrets

from flask import Flask, abort, redirect, render_template, request, session, url_for

from tekoaly import Tekoaly
from tekoaly_parannettu import TekoalyParannettu
from tuomari import Tuomari


CHOICES = {
    "k": "Rock",
    "p": "Paper",
    "s": "Scissors",
}
GAME_MODES = {
    "a": "Player vs Player",
    "b": "Player vs AI",
    "c": "Player vs Improved AI",
}
INITIAL_SCORE = {"player1": 0, "player2": 0, "draws": 0}
WINNING_SCORE = 3

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", secrets.token_hex(32))


@app.get("/")
def home():
    return render_template("index.html")


@app.post("/start")
def start_game():
    mode = request.form.get("mode")
    if mode not in GAME_MODES:
        abort(400, description="Choose a valid game mode.")

    session.clear()
    session["mode"] = mode
    session["score"] = INITIAL_SCORE.copy()
    session["player_moves"] = []
    session["recent_moves"] = []
    return redirect(url_for("game"))


@app.get("/game")
def game():
    mode = session.get("mode")
    if mode not in GAME_MODES:
        return redirect(url_for("home"))

    second_player = "Player 2" if mode == "a" else "Computer"
    score = session.get("score", INITIAL_SCORE)
    game_over = (
        max(score["player1"], score["player2"]) >= WINNING_SCORE
            and abs(score["player1"] - score["player2"]) >= 2
    )
    winner = None
    if game_over:
        winner = "Player 1" if score["player1"] >= WINNING_SCORE else second_player

    return render_template(
        "game.html",
        mode=mode,
        mode_name=GAME_MODES[mode],
        second_player=second_player,
        score=score,
        last_round=session.get("last_round"),
        recent_moves=session.get("recent_moves", []),
        game_over=game_over,
        winner=winner,
        winning_score=WINNING_SCORE,
        choices=CHOICES,
    )


@app.post("/play")
def play_round():
    mode = session.get("mode")
    if mode not in GAME_MODES:
        return redirect(url_for("home"))

    first_choice = request.form.get(
        "player1_choice" if mode == "a" else "choice"
    )
    if first_choice not in CHOICES:
        abort(400, description="Choose rock, paper, or scissors.")

    player_moves = session.get("player_moves", [])
    if not isinstance(player_moves, list) or any(
        not isinstance(move, str) or move not in CHOICES for move in player_moves
    ):
        abort(400, description="Invalid game history. Start a new session.")

    score = session.get("score", INITIAL_SCORE)
    if not isinstance(score, dict) or any(
        type(score.get(key)) is not int for key in INITIAL_SCORE
    ):
        abort(400, description="Invalid game score. Start a new session.")
    if (
        max(score["player1"], score["player2"]) >= WINNING_SCORE
            and abs(score["player1"] - score["player2"]) >= 2
    ):
        return redirect(url_for("game"))

    if mode == "a":
        second_choice = request.form.get("player2_choice")
        if second_choice not in CHOICES:
            abort(400, description="Player 2 must choose rock, paper, or scissors.")
    elif mode == "b":
        computer = Tekoaly()
        for _ in range(sum(score.values())):
            computer.anna_siirto()
        second_choice = computer.anna_siirto()
    else:
        computer = TekoalyParannettu(10)
        for previous_move in player_moves:
            computer.anna_siirto()
            computer.aseta_siirto(previous_move)
        second_choice = computer.anna_siirto()
        computer.aseta_siirto(first_choice)

    referee = Tuomari()
    referee.ekan_pisteet = score["player1"]
    referee.tokan_pisteet = score["player2"]
    referee.tasapelit = score["draws"]
    referee.kirjaa_siirto(first_choice, second_choice)

    if first_choice == second_choice:
        result = "It is a draw!"
    elif referee.ekan_pisteet > score["player1"]:
        result = "Player 1 wins this round!"
    else:
        result = f"{'Player 2' if mode == 'a' else 'Computer'} wins this round!"

    if mode == "c":
        session["player_moves"] = (player_moves + [first_choice])[-10:]
    session["score"] = {
        "player1": referee.ekan_pisteet,
        "player2": referee.tokan_pisteet,
        "draws": referee.tasapelit,
    }
    session["last_round"] = {
        "player1": CHOICES[first_choice],
        "player2": CHOICES[second_choice],
        "message": result,
    }
    session["recent_moves"] = (
        session.get("recent_moves", [])
        + [{"player1": CHOICES[first_choice], "player2": CHOICES[second_choice]}]
    )[-5:]

    return redirect(url_for("game"))


if __name__ == "__main__":
    app.run(port=5001)
