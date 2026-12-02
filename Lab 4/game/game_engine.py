import pygame
import random
import json
import os

from game.player import Player, LANE_W
from game.traffic import Car, make_car


# ============================================================
# SETTINGS
# ============================================================

LANES = 8
WIDTH = LANES * LANE_W
HEIGHT = 600
FPS = 60

# Water/raft lane
WATER_Y = 300
WATER_HEIGHT = 80

# Day/night cycle
CYCLE_TIME = 30000

# High score file
HIGH_SCORE_FILE = "high_scores.json"


class Log:

    def __init__(self, x, y, width, speed):

        self.rect = pygame.Rect(
            x,
            y,
            width,
            55
        )

        self.speed = speed

    def update(self):

        self.rect.x += self.speed

        # Wrap around screen
        if self.rect.left > WIDTH:
            self.rect.right = 0

        if self.rect.right < 0:
            self.rect.left = WIDTH

    def draw(self, screen):

        # Main log
        pygame.draw.rect(
            screen,
            (130, 75, 30),
            self.rect,
            border_radius=12
        )

        # Log outline
        pygame.draw.rect(
            screen,
            (80, 40, 15),
            self.rect,
            3,
            border_radius=12
        )

        # Wood lines
        for x in range(
            self.rect.left + 25,
            self.rect.right - 10,
            30
        ):

            pygame.draw.line(
                screen,
                (80, 40, 15),
                (x, self.rect.top + 8),
                (x, self.rect.bottom - 8),
                3
            )


class GameEngine:

    def __init__(self):

        pygame.init()

        self.screen = pygame.display.set_mode(
            (WIDTH, HEIGHT)
        )

        pygame.display.set_caption(
            "Traffic Escape"
        )

        self.clock = pygame.time.Clock()

        self.font = pygame.font.SysFont(
            "monospace",
            18,
            bold=True
        )

        self.big_font = pygame.font.SysFont(
            "monospace",
            42,
            bold=True
        )

        self.small_font = pygame.font.SysFont(
            "monospace",
            20,
            bold=True
        )

        self.reset()

    # ========================================================
    # HIGH SCORES
    # ========================================================

    def load_scores(self):

        if not os.path.exists(
            HIGH_SCORE_FILE
        ):
            return []

        try:

            with open(
                HIGH_SCORE_FILE,
                "r"
            ) as file:

                scores = json.load(file)

            if isinstance(scores, list):

                return sorted(
                    scores,
                    reverse=True
                )[:5]

        except:

            pass

        return []

    def save_score(self):

        if self.score_saved:
            return

        score = self.score // 10

        scores = self.load_scores()

        scores.append(score)

        scores.sort(
            reverse=True
        )

        scores = scores[:5]

        try:

            with open(
                HIGH_SCORE_FILE,
                "w"
            ) as file:

                json.dump(
                    scores,
                    file,
                    indent=4
                )

        except:

            pass

        self.high_scores = scores
        self.score_saved = True

    # ========================================================
    # RESET
    # ========================================================

    def reset(self):

        self.player = Player(
            WIDTH // 2,
            HEIGHT - 80
        )

        # Cars
        self.cars = []

        # Moving log
        self.logs = [
            Log(
                -200,
                WATER_Y + 12,
                400,
                2
            )
        ]

        # Traffic
        self.timer = 0
        self.spawn_interval = 50
        self.speed = 3

        # Score
        self.score = 0

        # Lives
        self.lives = 3

        # Game state
        self.game_over = False
        self.won = False

        # High scores
        self.score_saved = False
        self.high_scores = self.load_scores()

        # Day/night
        self.is_night = False
        self.cycle_start = pygame.time.get_ticks()

    # ========================================================
    # RESET PLAYER
    # ========================================================

    def reset_player(self):

        self.player.rect.centerx = WIDTH // 2
        self.player.rect.bottom = HEIGHT - 50

    # ========================================================
    # LOSE LIFE
    # ========================================================

    def lose_life(self):

        self.lives -= 1

        self.reset_player()

        if self.lives <= 0:

            self.lives = 0

            self.game_over = True

            self.save_score()

    # ========================================================
    # EVENTS
    # ========================================================

    def handle_events(self):

        for event in pygame.event.get():

            if event.type == pygame.QUIT:

                return False

            if (
                event.type == pygame.KEYDOWN
                and event.key == pygame.K_r
            ):

                self.reset()

        return True

    # ========================================================
    # DAY/NIGHT
    # ========================================================

    def update_day_night(self):

        current_time = pygame.time.get_ticks()

        if (
            current_time - self.cycle_start
            >= CYCLE_TIME
        ):

            self.is_night = not self.is_night

            self.cycle_start = current_time

    # ========================================================
    # UPDATE
    # ========================================================

    def update(self):

        if self.game_over or self.won:

            return

        # Day/night
        self.update_day_night()

        # Player
        keys = pygame.key.get_pressed()

        self.player.move(
            keys,
            0,
            WIDTH
        )

        # ----------------------------------------------------
        # LOG
        # ----------------------------------------------------

        for log in self.logs:

            log.update()

        # ----------------------------------------------------
        # CARS
        # ----------------------------------------------------

        self.timer += 1

        if self.timer >= self.spawn_interval:

            # Reserve the water lane.
            # Water is lane 4.

            possible_lanes = [
                0,
                1,
                2,
                3,
                5,
                6,
                7
            ]

            lane = random.choice(
                possible_lanes
            )

            self.cars.append(
                make_car(
                    lane,
                    HEIGHT,
                    self.speed
                )
            )

            self.timer = 0

            self.spawn_interval = max(
                22,
                self.spawn_interval - 0.2
            )

        # ----------------------------------------------------
        # CAR COLLISION
        # ----------------------------------------------------

        for car in self.cars:

            car.update()

            if car.rect.colliderect(
                self.player.rect
            ):

                self.lose_life()

                if car in self.cars:

                    self.cars.remove(
                        car
                    )

                break

        # Remove cars outside screen

        self.cars = [
            car
            for car in self.cars
            if not car.off_screen(
                HEIGHT
            )
        ]

        # ----------------------------------------------------
        # WATER + LOG
        # ----------------------------------------------------

        player_center = (
            self.player.rect.centery
        )

        in_water = (
            WATER_Y
            <= player_center
            <= WATER_Y + WATER_HEIGHT
        )

        if in_water:

            on_log = False

            for log in self.logs:

                # Bigger collision area makes
                # the raft easy to land on.

                collision_rect = (
                    log.rect.inflate(
                        0,
                        30
                    )
                )

                if self.player.rect.colliderect(
                    collision_rect
                ):

                    on_log = True

                    # Move player with log
                    self.player.rect.x += (
                        log.speed
                    )

                    # Keep player inside screen
                    self.player.rect.x = max(
                        0,
                        min(
                            WIDTH
                            - self.player.rect.width,
                            self.player.rect.x
                        )
                    )

                    break

            # Water without log
            if not on_log:

                self.lose_life()

        # ----------------------------------------------------
        # SCORE
        # ----------------------------------------------------

        self.score += 1

        if self.score % 300 == 0:

            self.speed = min(
                10,
                self.speed + 0.5
            )

        # ----------------------------------------------------
        # WIN
        # ----------------------------------------------------

        if self.player.rect.top <= 35:

            self.won = True

            self.save_score()

    # ========================================================
    # DRAW BACKGROUND
    # ========================================================

    def draw_background(self):

        # Day
        if not self.is_night:

            self.screen.fill(
                (65, 65, 65)
            )

        # Night
        else:

            self.screen.fill(
                (15, 20, 40)
            )

        # Road lines

        for i in range(
            LANES + 1
        ):

            pygame.draw.line(
                self.screen,
                (100, 100, 100),
                (i * LANE_W, 0),
                (i * LANE_W, HEIGHT),
                2
            )

        # Road markings

        for y in range(
            0,
            HEIGHT,
            60
        ):

            for i in range(
                LANES
            ):

                # Skip water area

                if (
                    WATER_Y <= y
                    <= WATER_Y + WATER_HEIGHT
                ):

                    continue

                pygame.draw.rect(
                    self.screen,
                    (200, 200, 100),
                    pygame.Rect(
                        i * LANE_W
                        + LANE_W // 2
                        - 3,
                        y,
                        6,
                        30
                    )
                )

        # Sidewalks

        sidewalk = (
            (150, 130, 110)
            if not self.is_night
            else
            (65, 60, 60)
        )

        pygame.draw.rect(
            self.screen,
            sidewalk,
            pygame.Rect(
                0,
                HEIGHT - 50,
                WIDTH,
                50
            )
        )

        pygame.draw.rect(
            self.screen,
            sidewalk,
            pygame.Rect(
                0,
                0,
                WIDTH,
                30
            )
        )

    # ========================================================
    # DRAW WATER
    # ========================================================

    def draw_water(self):

        pygame.draw.rect(
            self.screen,
            (25, 105, 175),
            pygame.Rect(
                0,
                WATER_Y,
                WIDTH,
                WATER_HEIGHT
            )
        )

        # Waves

        for x in range(
            0,
            WIDTH,
            40
        ):

            pygame.draw.line(
                self.screen,
                (90, 190, 230),
                (x, WATER_Y + 20),
                (x + 20, WATER_Y + 20),
                2
            )

            pygame.draw.line(
                self.screen,
                (90, 190, 230),
                (x + 10, WATER_Y + 55),
                (x + 30, WATER_Y + 55),
                2
            )

    # ========================================================
    # DRAW HUD
    # ========================================================

    def draw_hud(self):

        pygame.draw.rect(
            self.screen,
            (15, 15, 15),
            pygame.Rect(
                0,
                0,
                WIDTH,
                32
            )
        )

        mode = (
            "NIGHT"
            if self.is_night
            else
            "DAY"
        )

        text = (
            f"Score: {self.score // 10}  "
            f"Lives: {self.lives}  "
            f"{mode}  "
            f"R=Restart"
        )

        rendered = self.font.render(
            text,
            True,
            (230, 230, 230)
        )

        self.screen.blit(
            rendered,
            (5, 7)
        )

    # ========================================================
    # HIGH SCORE TABLE
    # ========================================================

    def draw_high_scores(self):

        width = 400
        height = 260

        x = WIDTH // 2 - width // 2
        y = HEIGHT // 2 - height // 2 + 50

        pygame.draw.rect(
            self.screen,
            (20, 20, 20),
            pygame.Rect(
                x,
                y,
                width,
                height
            ),
            border_radius=12
        )

        pygame.draw.rect(
            self.screen,
            (180, 180, 180),
            pygame.Rect(
                x,
                y,
                width,
                height
            ),
            2,
            border_radius=12
        )

        title = self.small_font.render(
            "TOP 5 HIGH SCORES",
            True,
            (240, 220, 80)
        )

        self.screen.blit(
            title,
            (
                WIDTH // 2
                - title.get_width() // 2,
                y + 15
            )
        )

        for index, score in enumerate(
            self.high_scores[:5]
        ):

            row = self.small_font.render(
                f"{index + 1}.    {score}",
                True,
                (230, 230, 230)
            )

            self.screen.blit(
                row,
                (
                    x + 100,
                    y + 55 + index * 32
                )
            )

        instruction = self.font.render(
            "Press R to restart",
            True,
            (180, 180, 180)
        )

        self.screen.blit(
            instruction,
            (
                WIDTH // 2
                - instruction.get_width() // 2,
                y + height - 28
            )
        )

    # ========================================================
    # END SCREEN
    # ========================================================

    def draw_end_screen(self):

        overlay = pygame.Surface(
            (WIDTH, HEIGHT),
            pygame.SRCALPHA
        )

        overlay.fill(
            (0, 0, 0, 175)
        )

        self.screen.blit(
            overlay,
            (0, 0)
        )

        if self.game_over:

            title = self.big_font.render(
                "GAME OVER!",
                True,
                (230, 70, 70)
            )

        else:

            title = self.big_font.render(
                "YOU MADE IT!",
                True,
                (80, 230, 100)
            )

        self.screen.blit(
            title,
            (
                WIDTH // 2
                - title.get_width() // 2,
                50
            )
        )

        score_text = self.small_font.render(
            f"Final Score: {self.score // 10}",
            True,
            (230, 230, 230)
        )

        self.screen.blit(
            score_text,
            (
                WIDTH // 2
                - score_text.get_width() // 2,
                105
            )
        )

        self.draw_high_scores()

    # ========================================================
    # DRAW
    # ========================================================

    def draw(self):

        self.draw_background()

        self.draw_water()

        # Log

        for log in self.logs:

            log.draw(
                self.screen
            )

        # Cars

        for car in self.cars:

            # IMPORTANT:
            # Current traffic.py must accept
            # the second argument.

            car.draw(
                self.screen,
                self.is_night
            )

        # Player

        self.player.draw(
            self.screen
        )

        # HUD

        self.draw_hud()

        # End screen

        if (
            self.game_over
            or
            self.won
        ):

            self.draw_end_screen()

        pygame.display.flip()

    # ========================================================
    # RUN
    # ========================================================

    def run(self):

        running = True

        while running:

            running = self.handle_events()

            self.update()

            self.draw()

            self.clock.tick(
                FPS
            )

        pygame.quit()