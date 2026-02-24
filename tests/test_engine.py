import random
import pytest
from engine.core import Core

@pytest.fixture
def game():
    return Core()


# test _initialize_game
#
def test_initialize_game_success(game):
    game._initialize_game()
    center = game.board_size // 2
    assert game.snake[0] == (center, center)
    assert game.snake[1] == (center - 1, center)
    assert game.direction == "right"
    assert game.game_over is False
    assert game.score == 0
    assert game.food is not None
    assert game.name == "noname"

def test_initialize_game_for_minimum_size_board(game):
    game.board_size = 5
    game.new_game()
    center = game.board_size // 2
    assert game.snake[0] == (center, center)
    assert game.snake[1] == (center - 1, center)
    for x, y in game.snake:
        assert 0 <= x < 5 and 0 <= y < 5


# test new_game
#
def test_new_game_success(game):
    game.score = 10
    game.game_over = True
    game.new_game()
    assert game.score == 0
    assert game.game_over == False

def test_new_game_for_after_snake_move(game):
    game.snake = [(1, 1)]
    game.direction = "left"
    game.new_game()
    center = game.board_size // 2
    assert game.snake[0] == (center, center)
    assert game.direction == "right"


# test move_object
#
def test_move_object_all_directions(game):
    assert game.move_object((5, 5), "up") == (5, 6)
    assert game.move_object((5, 5), "down") == (5, 4)
    assert game.move_object((5, 5), "left") == (4, 5)
    assert game.move_object((5, 5), "right") == (6, 5)

def test_move_object_for_invalid_direction(game):
    assert game.move_object((5, 5), "invalid") == (5, 5)


# test check_collison
#
def test_check_collision_for_positions_are_the_same(game):
    assert game.check_collision((3, 4), (3, 4)) == True

def test_check_collision_for_positions_are_different(game):
    assert game.check_collision((1, 2), (3, 4)) == False


# test is_in_bounds
#
def test_is_in_bounds_success(game):
    assert game.is_in_bounds((5, 5)) is True
    assert game.is_in_bounds((10, 10)) is False

def test_is_in_bounds_for_out_of_bounds(game):
    assert game.is_in_bounds((-1, 5)) is False
    assert game.is_in_bounds((5, 11)) is False


# test spawn_food
#
@pytest.fixture
def mocked_random():
    random.seed(42)
    return random

def test_spawn_food_success(game, mocked_random):
    food = game.spawn_food()
    assert isinstance(food, tuple)
    assert len(food) == 2
    x, y = food
    assert 0 <= x < game.board_size
    assert 0 <= y < game.board_size
    assert food not in game.snake

def test_spawn_food_for_nearly_full_board(game, mocked_random):
    game.board_size = 5
    game.snake = [
        (0, 0), (0, 1), (0, 2), (0, 3), (0, 4),
        (1, 0), (1, 1), (1, 2), (1, 3), (1, 4),
        (2, 0), (2, 1), (2, 2), (2, 3), (2, 4),
        (3, 0), (3, 1), (3, 2), (3, 3), (3, 4),
        (4, 0), (4, 1), (4, 2), (4, 3)
    ]
    food = game.spawn_food()
    assert food == (4, 4)


# test move_snake
#
def test_move_snake_success(game):
    initial_head = game.snake[0]
    game.move_snake()
    assert game.snake[0] == game.move_object(initial_head, game.direction)
    assert len(game.snake) == 2

def test_move_snake_for_out_of_bounds(game):
    game.snake = [(0, 5), (1, 5)]
    game.direction = "left"
    game.move_snake()
    assert game.game_over == True

def test_move_snake_for_self_collision(game):
    game.snake = [(5, 5), (6, 5), (6, 6), (5, 6)]
    game.direction = "up"
    game.move_snake()
    assert game.game_over == True


# test change_direction
#
def test_change_direction_success(game):
    game.change_direction("up")
    assert game.direction == "up"
    game.change_direction("left")
    assert game.direction == "left"

def test_change_direction_for_blocks_reverse_move(game):
    game.direction = "right"
    game.change_direction("left")
    assert game.direction == "right"
    game.change_direction("up")
    assert game.direction == "up"

