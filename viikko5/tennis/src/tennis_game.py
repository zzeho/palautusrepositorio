class TennisGame:
    scores = ["Love", "Fifteen", "Thirty", "Forty"]

    def __init__(self, player1_name, player2_name):
        self.player1_name = player1_name
        self.player2_name = player2_name
        self.m_score1 = 0
        self.m_score2 = 0

    def won_point(self, player_name):
        if player_name == "player1":
            self.m_score1 = self.m_score1 + 1
        else:
            self.m_score2 = self.m_score2 + 1

    def get_score(self):
        if self.m_score1 == self.m_score2:
            return self.equal_score()
        elif self.m_score1 >= 4 or self.m_score2 >= 4:
            return self.endgame()
        else:
            return self.normal_score()

    def equal_score(self):
        if self.m_score1 == self.m_score2:
            if self.m_score1 < 3:
                return f"{self.scores[self.m_score1]}-All"
            else:
                return self.endgame()

    def endgame(self):
        if self.m_score1 == self.m_score2:
            return "Deuce"
        if abs(self.m_score1 - self.m_score2) == 1:
            if self.m_score1 > self.m_score2:
                return "Advantage player1"
            else:
                return "Advantage player2"
        if abs(self.m_score1 - self.m_score2) >= 2:
            if self.m_score1 > self.m_score2:
                return "Win for player1"
            else:
                return "Win for player2"

    def normal_score(self):
        player1 = self.scores[self.m_score1]
        player2 = self.scores[self.m_score2]
        return f"{player1}-{player2}"

