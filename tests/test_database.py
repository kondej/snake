from database.db import Database
from database.models import Player, Score

from dotenv import load_dotenv
load_dotenv()

DB = Database()

# test init
#
def test_init_database_variables_success():
    assert(DB.client is not None)
    assert(DB.db is not None)
    assert(DB.players is not None)
    assert(DB.scores is not None)

# test create_player
#
def test_create_player_success():
    player = Player(nickname="TestDummy", highscore=100)
    DB.create_player(player)
    result = DB.players.find_one({"nickname": "TestDummy"})
    assert(result is not None)
    assert(result["nickname"] == "TestDummy")
    assert(result["highscore"] == 100)

# test get_players
#
def test_get_players_success():
    players = DB.get_players()
    assert(players is not None)
    player = next((p for p in players if p["nickname"] == "TestDummy"), None)
    assert(player is not None)
    assert(player["nickname"] == "TestDummy")
    assert(player["highscore"] == 100)

# test update_player_nickname
#
def test_update_player_nickname_success():
    player = DB.players.find_one({"nickname": "TestDummy"})
    assert(player is not None)
    DB.update_player_nickname(player["_id"], "ChangedDummy")
    result = DB.players.find_one({"nickname": "ChangedDummy"})
    assert(result is not None)
    assert(result["nickname"] == "ChangedDummy")
    assert(result["highscore"] == 100)

# test update_player_score
#
def test_update_player_score_success():
    player = DB.players.find_one({"nickname": "ChangedDummy"})
    assert(player is not None)
    DB.update_player_score(player["_id"], 101)
    result = DB.players.find_one({"nickname": "ChangedDummy"})
    assert(result is not None)
    assert(result["nickname"] == "ChangedDummy")
    assert(result["highscore"] == 101)

# test create_score
#
def test_create_score_success():
    player = DB.players.find_one({"nickname": "ChangedDummy"})
    assert(player is not None)
    DB.create_score(player["nickname"], 200, 25, 500, "10-10-2010")
    score = DB.scores.find_one({"player_id": player["_id"]})
    assert(score is not None)
    assert(player["highscore"] == 101)
    assert(score["player_id"] == player["_id"])
    assert(score["score"] == 200)
    assert(score["map_size"] == 25)
    assert(score["duration"] == 500)
    assert(score["date"] == "10-10-2010")


# test get_scores
#
def test_get_scores_success():
    player = DB.players.find_one({"nickname": "ChangedDummy"})
    assert(player is not None)
    scores = DB.get_scores()
    assert(scores is not None)
    score = next((s for s in scores if s["player_id"] == player["_id"]), None)
    assert(score is not None)
    assert(score["player_id"] == player["_id"])
    assert(score["score"] == 200)
    assert(score["map_size"] == 25)
    assert(score["duration"] == 500)
    assert(score["date"] == "10-10-2010")


# test update_score
#
def test_update_score_success():
    player = DB.players.find_one({"nickname": "ChangedDummy"})
    assert (player is not None)
    score = DB.scores.find_one({"player_id": player["_id"]})
    assert (score is not None)
    DB.update_score(score["_id"], Score(player["_id"], 300, 25, 1000, "11-11-2011"))
    score = DB.scores.find_one({"player_id": player["_id"]})
    assert(score is not None)
    assert(score["player_id"] == player["_id"])
    assert(score["score"] == 300)
    assert(score["map_size"] == 25)
    assert(score["duration"] == 1000)
    assert(score["date"] == "11-11-2011")

# test delete_score
#
def test_delete_score_success():
    player = DB.players.find_one({"nickname": "ChangedDummy"})
    assert(player is not None)
    DB.create_score(player["nickname"], 200, 25, 500, "10-10-2010")
    score = DB.scores.find_one({"player_id": player["_id"], "score": 200, "map_size": 25, "duration": 500, "date": "10-10-2010"})
    print(score)
    assert(score is not None)
    DB.delete_score(score["_id"])
    score = DB.scores.find_one({"_id": score["_id"]})
    assert(score is None)

# test update_player_highscore
#
def test_update_player_highscore_success():
    player = DB.players.find_one({"nickname": "ChangedDummy"})
    assert(player is not None)
    DB.update_player_highscore("ChangedDummy")
    player = DB.players.find_one({"nickname": "ChangedDummy"})
    assert (player is not None)
    assert(player["highscore"] == 300)

# test delete_player
#
def test_delete_player_success():
    player = DB.players.find_one({"nickname": "ChangedDummy"})
    assert(player) is not None
    DB.delete_player(player["_id"])
    player_deleted = DB.players.find_one({"nickname": "ChangedDummy"})
    assert(player_deleted is None)
    score = DB.players.find_one({"player_id": player["_id"]})
    assert(score is None)