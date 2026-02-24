import tkinter
from datetime import datetime
from tkinter import messagebox
from tkinter import ttk

import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "1"
import pygame

from pymongo.errors import DuplicateKeyError

from database.db import Database
from database.models import Player
from engine import Core

class GameUI:
    def __init__(self):
        self.WHITE = pygame.Color("#ffffff")
        self.LIME = pygame.Color("#aad751")
        self.LIGHT_GREEN = pygame.Color("#a2d149")
        self.GREEN = pygame.Color("#578a34")
        self.DARK_GREEN = pygame.Color("#4a752c")
        self.RED = pygame.Color("#e7471d")
        self.BLUE = pygame.Color("#4c7af3")
        self.LIGHT_GRAY = pygame.Color("#8b93af")
        self.DARK_GRAY = pygame.Color("#4a5462")

        pygame.init()
        pygame.display.set_caption("Snake")

        self.WINDOW_SIZE = 1024
        self.SCREEN = pygame.display.set_mode((self.WINDOW_SIZE, self.WINDOW_SIZE))
        self.CLOCK = pygame.time.Clock()
        self.FPS = 60
        self.MOVE_INTERVAL = 1000

        self.TK_ROOT = tkinter.Tk()
        self.TK_ROOT.withdraw()
        self.DB = Database()

        self.core = Core()
        self.running = True
        self.in_menu = True
        self.paused = True
        self.last_move_time = pygame.time.get_ticks()
        self._calculate_offset()
        self.popup = None

    def _calculate_offset(self):
        self.cell_size = (self.WINDOW_SIZE - 128) // self.core.board_size
        self.offset_x = (self.WINDOW_SIZE - self.core.board_size * self.cell_size) // 2
        self.offset_y = (self.WINDOW_SIZE + 96 - self.core.board_size * self.cell_size) // 2

    def draw_floor(self):
        for x in range(self.core.board_size):
            for y in range(self.core.board_size):
                color = self.LIME if (x + y) % 2 == 0 else self.LIGHT_GREEN
                pygame.draw.rect(self.SCREEN, color, (
                    x * self.cell_size + self.offset_x,
                    (self.core.board_size - 1 - y) * self.cell_size + self.offset_y,
                    self.cell_size,
                    self.cell_size
                ))

    def draw_snake(self):
        for x, y in self.core.snake:
            pygame.draw.rect(self.SCREEN, self.BLUE, (
                x * self.cell_size + self.offset_x,
                (self.core.board_size - 1 - y) * self.cell_size + self.offset_y,
                self.cell_size,
                self.cell_size
            ))

    def draw_food(self):
        fx, fy = self.core.food
        pygame.draw.rect(self.SCREEN, self.RED, (
            fx * self.cell_size + self.offset_x,
            (self.core.board_size - 1 - fy) * self.cell_size + self.offset_y,
            self.cell_size,
            self.cell_size))

    def draw_ui(self):
        pygame.draw.rect(self.SCREEN, self.DARK_GREEN, (0, 0, self.WINDOW_SIZE, 96))
        score_rect = pygame.Rect((64, 32, 32, 32))
        pygame.draw.rect(self.SCREEN, self.RED, score_rect)
        font = pygame.font.SysFont(None, 36)
        score_text = font.render(str(self.core.score), True, self.WHITE)
        self.SCREEN.blit(score_text, score_text.get_rect(midleft=(score_rect.right + 16, score_rect.centery)))

        if self.paused:
            font = pygame.font.SysFont(None, 36)
            keyboard_info_text = font.render("Press an arrow key to begin moving", True, self.WHITE)
            self.SCREEN.blit(keyboard_info_text, keyboard_info_text.get_rect(center=(self.WINDOW_SIZE // 2, score_rect.centery)))

    def center_window(self, popup, width, height):
        window_x =  (self.TK_ROOT.winfo_screenwidth() - self.WINDOW_SIZE) // 2 + (self.WINDOW_SIZE - width) // 2
        window_y = (self.TK_ROOT.winfo_screenheight() - self.WINDOW_SIZE) // 2 + (self.WINDOW_SIZE - height) // 2
        popup.geometry(f"{width}x{height}+{window_x}+{window_y}")

    def create_window(self, title, width, height):
        popup = tkinter.Toplevel()
        popup.title(title)
        popup.protocol("WM_DELETE_WINDOW", self.exit_game)
        self.center_window(popup, width, height)
        self.popup = popup

    def start_game(self, size, name):
        self.core.board_size = size
        self._calculate_offset()
        self.core.new_game()
        self.core.name = name
        self.in_menu = False
        self.paused = True
        self.popup = None

    def exit_game(self):
        if self.popup is not None:
            self.popup.destroy()
            self.popup = None
        self.running = False

    def show_main_menu(self):
        self.SCREEN.fill(self.GREEN)
        self.draw_floor()
        pygame.display.flip()

        self.create_window("Snake", 300, 400)

        tkinter.Label(self.popup, text="Welcome to Snake!", font=("Helvetica", 16)).pack(pady=20)

        tkinter.Button(self.popup, text="Start Game", command=lambda: (self.popup.destroy(), self.show_start_menu()), width=15, height=2).pack(pady=15)
        tkinter.Button(self.popup, text="Players",command=lambda: (self.popup.destroy(), self.show_players_menu()), width=15, height=2).pack(pady=15)
        tkinter.Button(self.popup, text="Scores", command=lambda: (self.popup.destroy(), self.show_scores_list()), width=15, height=2).pack(pady=15)
        tkinter.Button(self.popup, text="Exit", command=lambda: (self.popup.destroy(), self.exit_game()), width=15, height=2).pack(pady=5)

    def show_start_menu(self):
        self.create_window("Start", 300, 300)

        tkinter.Label(self.popup, text="Enter board size (5-25):", font=("Helvetica", 12)).pack(pady=10)
        size_entry = tkinter.Entry(self.popup, width=5)
        size_entry.pack(pady=2)

        tkinter.Label(self.popup, text="Enter your name:", font=("Helvetica", 12)).pack(pady=10)
        name_entry = tkinter.Entry(self.popup, width=24)
        name_entry.pack(pady=2)

        tkinter.Button(self.popup, text="Start Game", command=lambda: self.validate_input(size_entry.get(), name_entry.get(), self.popup), width=15, height=2).pack(pady=15)
        tkinter.Button(self.popup, text="Back", command=lambda: (self.popup.destroy(), self.show_main_menu()), width=15, height=2).pack(pady=15)

    def show_players_menu(self):
        self.create_window("Players", 300, 300)

        tkinter.Button(self.popup, text="Add Player", command=lambda: (self.popup.destroy(), self.show_add_player()), width=15, height=2).pack(pady=15)
        tkinter.Button(self.popup, text="Remove Player", command=lambda: (self.popup.destroy(), self.show_remove_player()), width=15, height=2).pack(pady=15)
        tkinter.Button(self.popup, text="List Players", command=lambda: (self.popup.destroy(), self.show_players_list()), width=15, height=2).pack(pady=15)
        tkinter.Button(self.popup, text="Back", command=lambda: (self.popup.destroy(), self.show_main_menu()), width=15, height=2).pack(pady=15)

    def show_add_player(self):
        self.create_window("Add Player", 300, 230)

        tkinter.Label(self.popup, text="Enter nickname:", font=("Helvetica", 12)).pack(pady=10)
        nickname_entry = tkinter.Entry(self.popup, width=24)
        nickname_entry.pack(pady=2)

        tkinter.Button(self.popup, text="Add", command=lambda: self.add_player(nickname_entry.get()), width=15, height=2).pack(pady=15)
        tkinter.Button(self.popup, text="Back", command=lambda: (self.popup.destroy(), self.show_players_menu()), width=15, height=2).pack(pady=15)

    def show_remove_player(self):
        self.create_window("Remove Player", 300, 230)

        tkinter.Label(self.popup, text="Enter nickname:", font=("Helvetica", 12)).pack(pady=10)
        nickname_entry = tkinter.Entry(self.popup, width=24)
        nickname_entry.pack(pady=2)

        tkinter.Button(self.popup, text="Remove", command=lambda: self.remove_player(nickname_entry.get()), width=15, height=2).pack(pady=15)
        tkinter.Button(self.popup, text="Back", command=lambda: (self.popup.destroy(), self.show_players_menu()), width=15, height=2).pack(pady=15)

    def add_player(self, nickname):
        try:
            self.DB.create_player(Player(nickname))
            messagebox.showinfo("Success", f"Player '{nickname}' added successfully.")
        except DuplicateKeyError:
            messagebox.showerror("Player Exists", f"A player with the name '{nickname}' already exists.")
        except Exception as e:
            messagebox.showerror("Database Error", str(e))

    def remove_player(self, nickname):
        try:
            player = self.DB.players.find_one({"nickname": nickname})
            if player:
                self.DB.delete_player(player["_id"])
                messagebox.showinfo("Success", f"Player '{nickname}' removed successfully.")
            else:
                messagebox.showinfo("Not Found", f"No player named '{nickname}' found.")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def show_players_list(self):
        self.create_window("Players", 400, 450)
        players = sorted(self.DB.get_players(), key=lambda p: (-p["highscore"], p["nickname"]))

        tree = ttk.Treeview(self.popup, columns=("nickname", "highscore"), show="headings")
        tree.heading("nickname", text="Nickname", anchor="center")
        tree.heading("highscore", text="High Score", anchor="center")
        tree.column("nickname", anchor="center", width=150)
        tree.column("highscore", anchor="center", width=100)
        tree.pack(fill="both", expand=True)

        for player in players:
            tree.insert("", "end", values=(player.get("nickname"), player.get("highscore")))

        tkinter.Button(self.popup, text="Back", command=lambda: (self.popup.destroy(), self.show_players_menu()), width=15, height=2).pack(pady=15)

    def show_scores_list(self):
        self.create_window("Scores", 800, 450)
        scores = sorted(self.DB.get_scores(), key=lambda s: (-s["map_size"], -s["score"]))

        tree = ttk.Treeview(self.popup, columns=("nickname", "score", "map_size", "duration", "date"), show="headings")
        tree.heading("nickname", text="Nickname", anchor="center")
        tree.heading("score", text="Score", anchor="center")
        tree.heading("map_size", text="Map Size", anchor="center")
        tree.heading("duration", text="Duration", anchor="center")
        tree.heading("date", text="Date", anchor="center")
        tree.column("nickname", anchor="center", width=100)
        tree.column("score", anchor="center", width=100)
        tree.column("map_size", anchor="center", width=100)
        tree.column("duration", anchor="center", width=100)
        tree.column("date", anchor="center", width=100)
        tree.pack(fill="both", expand=True)

        for score in scores:
            player = self.DB.players.find_one({"_id": score["player_id"]})
            tree.insert("", "end", values=(
                player["nickname"],
                score.get("score"),
                score.get("map_size"),
                score.get("duration"),
                score.get("date")
            ))

        tkinter.Button(self.popup, text="Back", command=lambda: (self.popup.destroy(), self.show_main_menu()), width=15, height=2).pack(pady=15)

    def add_score(self, nickname, score, map_size, duration, date):
        try:
            self.DB.create_score(nickname, score, map_size, duration, date)
            self.DB.update_player_highscore(nickname)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def validate_input(self, size, name, popup):
        try:
            size = int(size)

            try:
                if not size:
                    raise ValueError("Board size cannot be empty.")

                if not (5 <= size <= 25):
                    raise ValueError("Invalid board! Size must be between 5 and 25.")

                if not name:
                    raise ValueError("Name cannot be empty.")

                if len(name) > 24:
                    raise ValueError("Name is too long (max 24 characters)!")

                try:
                    player = self.DB.players.find_one({"nickname": name})
                    if player is None:
                        self.DB.create_player(Player(name))
                        messagebox.showinfo("Success", f"Player '{name}' added successfully.")
                except Exception as e:
                    messagebox.showerror("Error", str(e))

                popup.destroy()
                self.start_game(size, name)

            except ValueError as e:
                messagebox.showerror("Error", str(e))
        except ValueError:
            messagebox.showerror("Error", "Board size must be a whole number (e.g. 10)!")

    def run(self):
        move_dir = "right"
        duration = 0
        self.show_main_menu()

        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.exit_game()
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        move_dir = "up"
                        self.paused = False
                    elif event.key == pygame.K_DOWN:
                        move_dir = "down"
                        self.paused = False
                    elif event.key == pygame.K_LEFT:
                        move_dir = "left"
                        self.paused = False
                    elif event.key == pygame.K_RIGHT:
                        move_dir = "right"
                        self.paused = False

            if self.popup is not None:
                try:
                    self.popup.update()
                except tkinter.TclError:
                    self.popup = None

            self.SCREEN.fill(self.GREEN)

            self.draw_floor()

            if not self.in_menu:
                self.draw_snake()
                self.draw_food()
                self.draw_ui()

            current_time = pygame.time.get_ticks()

            if not self.core.game_over and not self.paused and not self.in_menu:
                if current_time - self.last_move_time >= self.MOVE_INTERVAL:
                    self.core.change_direction(move_dir)
                    self.core.move_snake()
                    self.last_move_time = current_time
                    duration += 1

            if self.core.game_over:
                messagebox.showinfo("Game Over!", f"Score: {self.core.score}")
                self.add_score(self.core.name, self.core.score, self.core.board_size, duration, datetime.now().strftime("%d-%m-%Y"))
                self.paused = True
                self.in_menu = True
                self.core.game_over = False
                duration = 0
                self.show_main_menu()

            self.CLOCK.tick(self.FPS)
            pygame.display.flip()

        self.TK_ROOT.destroy()
        pygame.quit()
        raise SystemExit