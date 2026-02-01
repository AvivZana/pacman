import arcade
import random
import math

WIDTH_WINDOW = 900
HEIGHT_WINDOW = 900
TITLE_WINDOW = "PacMan"
SIZE_TILE = 32
WINNING_SCORE = 1000

MAPS = [
    [
        "############################",
        "#........##................#",
        "#.######..##..#########....#",
        "#.#....#......#.......#....#",
        "#.#.##.########.#.###...#..#",
        "#....#.........#.#...#.#.#.#",
        "###.##########.#.###...#.#.#",
        "#......#..............#..  #",
        "#.#######.#############.#..#",
        "#...............P.....G....#",
        "#.#######.#############.#..G",
        "#......#............###..#.#",
        "###.##########.#.###.#.#.#.#",
        "#....#.........#...........#",
        "#.#.##.#########..###.#....#",
        "#.#....#......##......#.##.#",
        "#.######..##..#########..#.#",
        "#........##..............#G#",
        "############################"
    ],
    [
        "############################",
        "#P.............##.........G#",
        "#.######.#####.##.######...#",
        "#........#........#........#",
        "#######.###.#########.######",
        "#.......###.........#......#",
        "#.#####.###.#######.###.####",
        "#.....#.................#..#",
        "#.###.#################.##.#",
        "#...#..............G.......#",
        "#.#.########################",
        "#.#...............#........#",
        "#.###############.#.######.#",
        "#.................#........#",
        "#####.#############.########",
        "#.....#....................#",
        "#.#####.##################.#",
        "#.................G........#",
        "############################"
    ]
]

class Pacman(arcade.Sprite):
    def __init__(self, x, y):
        texture = arcade.make_circle_texture(SIZE_TILE, arcade.color.YELLOW)
        super().__init__(texture)
        self.center_x = x
        self.center_y = y
        self.change_x = 0
        self.change_y = 0
        self.scale = 0.7

class Ghost(arcade.Sprite):
    def __init__(self, x, y):
        texture = arcade.make_circle_texture(SIZE_TILE, arcade.color.PINK)
        super().__init__(texture)
        self.center_x = x
        self.center_y = y
        self.scale = 0.7
        self.speed = 2
        self.cur_dir = None

class Coin(arcade.Sprite):
    def __init__(self, x, y):
        texture = arcade.make_circle_texture(SIZE_TILE // 3, arcade.color.RED)
        super().__init__(texture)
        self.center_x = x
        self.center_y = y

class Wall(arcade.Sprite):
    def __init__(self, x, y):
        texture = arcade.make_soft_square_texture(SIZE_TILE, arcade.color.CYAN, 255)
        super().__init__(texture)
        self.center_x = x
        self.center_y = y

class PacmanGame(arcade.View):
    def __init__(self):
        super().__init__()
        self.list_wall = arcade.SpriteList()
        self.list_coin = arcade.SpriteList()
        self.list_player = arcade.SpriteList()
        self.list_ghost = arcade.SpriteList()
        self.player = None
        self.score = 0
        self.game_over = False
        self.win = False
        self.map_index = 0
        self.background_color = arcade.color.BLACK

    def setup(self):
        self.list_wall = arcade.SpriteList()
        self.list_coin = arcade.SpriteList()
        self.list_player = arcade.SpriteList()
        self.list_ghost = arcade.SpriteList()
        self.score = 0
        self.game_over = False
        self.win = False

        current_map = MAPS[self.map_index]
        rows = len(current_map)
        for row_idx, row in enumerate(current_map):
            for col_idx, cell in enumerate(row):
                x = col_idx * SIZE_TILE + SIZE_TILE / 2
                y = (rows - row_idx - 1) * SIZE_TILE + SIZE_TILE / 2
                if cell == "#":
                    self.list_wall.append(Wall(x, y))
                elif cell == ".":
                    self.list_coin.append(Coin(x, y))
                elif cell == "P":
                    self.player = Pacman(x, y)
                    self.list_player.append(self.player)
                elif cell == "G":
                    self.list_ghost.append(Ghost(x, y))

    def on_draw(self):
        self.clear()
        self.list_wall.draw()
        self.list_coin.draw()
        self.list_player.draw()
        self.list_ghost.draw()
        arcade.draw_text(f"Score: {self.score} / {WINNING_SCORE}", 20, HEIGHT_WINDOW - 40, arcade.color.WHITE, 18)

        if self.game_over:
            msg = "YOU WIN!" if self.win else "GAME OVER"
            color = arcade.color.GREEN if self.win else arcade.color.RED
            arcade.draw_text(msg, WIDTH_WINDOW / 2, HEIGHT_WINDOW / 2 + 20, color, 50, anchor_x="center")
            arcade.draw_text("Press 'R' to Play Again", WIDTH_WINDOW / 2, HEIGHT_WINDOW / 2 - 40, arcade.color.WHITE, 20, anchor_x="center")

    def on_key_press(self, key, modifiers):
        if self.game_over:
            if key == arcade.key.R:
                # מעבר למפה הבאה (או חזרה לראשונה אם הגענו לסוף)
                self.map_index = (self.map_index + 1) % len(MAPS)
                self.setup()
            return

        speed = 2.5
        if key == arcade.key.W: self.player.change_y = speed
        elif key == arcade.key.S: self.player.change_y = -speed
        elif key == arcade.key.A: self.player.change_x = -speed
        elif key == arcade.key.D: self.player.change_x = speed

    def on_key_release(self, key, modifiers):
        if key in [arcade.key.W, arcade.key.S]: self.player.change_y = 0
        elif key in [arcade.key.A, arcade.key.D]: self.player.change_x = 0

    def is_wall_at(self, x, y):
        return len(arcade.get_sprites_at_point((x, y), self.list_wall)) > 0

    def move_ghost(self, ghost):
        grid_x = int(ghost.center_x / SIZE_TILE)
        grid_y = int(ghost.center_y / SIZE_TILE)
        target_x = grid_x * SIZE_TILE + SIZE_TILE / 2
        target_y = grid_y * SIZE_TILE + SIZE_TILE / 2

        dist = math.sqrt((ghost.center_x - target_x) ** 2 + (ghost.center_y - target_y) ** 2)

        if dist < ghost.speed or (ghost.change_x == 0 and ghost.change_y == 0):
            ghost.center_x, ghost.center_y = target_x, target_y
            moves = [(0, ghost.speed, "up", "down"), (0, -ghost.speed, "down", "up"),
                     (-ghost.speed, 0, "left", "right"), (ghost.speed, 0, "right", "left")]
            valid_moves = []
            for dx, dy, name, opp in moves:
                if not self.is_wall_at(target_x + (dx / ghost.speed * SIZE_TILE),
                                       target_y + (dy / ghost.speed * SIZE_TILE)):
                    valid_moves.append((dx, dy, name, opp))
            if valid_moves:
                options = [m for m in valid_moves if m[3] != ghost.cur_dir]
                if not options: options = valid_moves
                best_move = None
                min_dist = float('inf')
                for dx, dy, name, opp in options:
                    d = (ghost.center_x + dx - self.player.center_x) ** 2 + (
                            ghost.center_y + dy - self.player.center_y) ** 2
                    if d < min_dist:
                        min_dist = d
                        best_move = (dx, dy, name)
                if best_move:
                    ghost.change_x, ghost.change_y, ghost.cur_dir = best_move

        ghost.center_x += ghost.change_x
        ghost.center_y += ghost.change_y

    def on_update(self, delta_time):
        if self.game_over: return

        self.player.center_x += self.player.change_x
        for wall in arcade.check_for_collision_with_list(self.player, self.list_wall):
            if self.player.change_x > 0: self.player.right = wall.left
            elif self.player.change_x < 0: self.player.left = wall.right
        self.player.center_y += self.player.change_y
        for wall in arcade.check_for_collision_with_list(self.player, self.list_wall):
            if self.player.change_y > 0: self.player.top = wall.bottom
            elif self.player.change_y < 0: self.player.bottom = wall.top

        coins_hit = arcade.check_for_collision_with_list(self.player, self.list_coin)
        for coin in coins_hit:
            coin.remove_from_sprite_lists()
            self.score += 10

        if self.score >= WINNING_SCORE:
            self.game_over = True
            self.win = True

        for ghost in self.list_ghost:
            self.move_ghost(ghost)

        if arcade.check_for_collision_with_list(self.player, self.list_ghost):
            self.game_over = True
            self.win = False

window = arcade.Window(WIDTH_WINDOW, HEIGHT_WINDOW, TITLE_WINDOW)
game = PacmanGame()
game.setup()
window.show_view(game)
arcade.run()