import unittest
from unittest.mock import Mock, patch

from player_reader import PlayerReader

with patch.object(PlayerReader, "get_players", return_value=[]):
    import mcp_server

from player import Player


class MCPServerTests(unittest.TestCase):
    def setUp(self):
        self.players = [
            Player("Alex", "PHI", 5, 12),
            Player("Sam", "EDM", 20, 40),
        ]
        player_source = Mock()
        player_source.get_players.return_value = self.players
        mcp_server.stats = mcp_server.Statistics(player_source)

    def test_team_players_returns_matching_players_as_strings(self):
        result = mcp_server.team_players("PHI")

        self.assertEqual([str(self.players[0])], result)

    def test_query_players_returns_players_matching_query_as_strings(self):
        result = mcp_server.query_players("team = EDM and points >= 50")

        self.assertEqual([str(self.players[1])], result)

    def test_query_players_propagates_invalid_query(self):
        with self.assertRaises(ValueError):
            mcp_server.query_players("goals == 10")


if __name__ == "__main__":
    unittest.main()
