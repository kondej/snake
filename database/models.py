from dataclasses import dataclass

from bson import ObjectId


@dataclass
class Player:
    nickname: str
    highscore: int = 0

@dataclass
class Score:
    player_id: ObjectId
    score: int
    map_size: int
    duration: int
    date: str

