import os
from bson import ObjectId
from pymongo import MongoClient
from database.models import Player, Score

class Database:
    def __init__(self):
        username = os.environ.get('DB_USERNAME')
        password = os.environ.get('DB_PASSWORD')
        cluster = os.environ.get('DB_CLUSTER')

        if not all([username, password, cluster]):
            raise EnvironmentError("Brak wymaganych zmiennych środowiskowych: DB_USERNAME, DB_PASSWORD, DB_CLUSTER")

        uri = (
            f"mongodb+srv://{username}:{password}"
            f"@{cluster}/?retryWrites=true&w=majority&appName=Snake"
        )
        try:
            self.client = MongoClient(uri)
            self.db = self.client['Snake']
            self.players = self.db['Players']
            self.scores = self.db['Scores']
        except Exception as e:
            print(f"DB Error: {e}")


    # CRUD Players
    def create_player(self, player: Player):
        self.players.insert_one(player.__dict__)

    def get_players(self):
        return list(self.players.find())

    def update_player_nickname(self, player_id: ObjectId, nickname: str):
        self.players.update_one({"_id": player_id}, {"$set": {"nickname": nickname}})

    def update_player_score(self, player_id: ObjectId, score: int):
        self.players.update_one({"_id": player_id}, {"$set": {"highscore": score}})

    def update_player_highscore(self, nickname: str):
        player = self.players.find_one({"nickname": nickname})

        if player is None:
            print(f"No player found with nickname: {nickname}")
            return

        player_id = player["_id"]

        max_score = self.scores.find_one(
            {"player_id": player_id},
            sort=[("score", -1)]
        )

        if max_score is None:
            self.update_player_score(player_id, 0)
            return

        self.update_player_score(player_id, max_score["score"])

    def delete_player(self, player_id: ObjectId):
        self.players.delete_one({"_id": player_id})
        self.scores.delete_many({"player_id": player_id})


     # CRUD Scores
    def create_score(self, nickname, score: int, map_size: int, duration: int, date: str):
        player = self.players.find_one({"nickname": nickname})

        if not player:
            print(f"No player found with nickname: {nickname}")
            return None

        player_id = player["_id"]

        score_insert = Score(player_id, score, map_size, duration, date)
        self.scores.insert_one(score_insert.__dict__)

    def get_scores(self):
        return list(self.scores.find())

    def update_score(self, score_id: ObjectId, score: Score):
        self.scores.update_one({"_id": score_id}, {"$set":
                                                       {"player_id": score.player_id,
                                                        "score": score.score,
                                                        "map_size": score.map_size,
                                                        "duration": score.duration,
                                                        "date": score.date}})

    def delete_score(self, score_id: ObjectId):
        self.scores.delete_one({"_id": score_id})