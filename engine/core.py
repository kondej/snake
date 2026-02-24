import random

class Core:
    def __init__(self):
        self.game_over = None
        self.food = None
        self.direction = None
        self.board_size = 10
        self._initialize_game()

    def _initialize_game(self):
        center_x, center_y = self.board_size // 2, self.board_size // 2
        self.snake = [
            (center_x, center_y),
            (center_x - 1, center_y),
        ]
        self.direction = "right"
        self.food = self.spawn_food()
        self.game_over = False
        self.score = 0
        self.name = "noname"

    def new_game(self):
        self._initialize_game()

    def move_object(self, pos, dir):
        x, y = pos

        if dir == "up":
            return (x, y + 1)
        elif dir == "down":
            return (x, y - 1)
        elif dir == "left":
            return (x - 1, y)
        elif dir == "right":
            return (x + 1, y)
        else:
            print("Invalid direction")
            return pos

    def check_collision(self, pos1, pos2):
        return pos1 == pos2

    def is_in_bounds(self, pos):
        x, y = pos
        return 0 <= x < self.board_size and 0 <= y < self.board_size

    def spawn_food(self):
        while True:
            food_pos = (random.randint(0, self.board_size - 1), random.randint(0, self.board_size - 1))
            if food_pos not in self.snake:
                return food_pos

    def move_snake(self):
        head = self.snake[0]
        new_head = self.move_object(head, self.direction)

        if not self.is_in_bounds(new_head):
            self.game_over = True
            return

        for segment in self.snake[1:]:
            if self.check_collision(new_head, segment):
                self.game_over = True
                return

        self.snake.insert(0, new_head)

        if self.check_collision(new_head, self.food):
            self.score += 1
            self.food = self.spawn_food()
        else:
            self.snake.pop()

    def change_direction(self, new_dir):
        opposites = {"up": "down", "down": "up", "left": "right", "right": "left"}
        if new_dir in ["up", "down", "left", "right"] and new_dir != opposites.get(self.direction):
            self.direction = new_dir
