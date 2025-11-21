import tkinter as tk
import random


WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600

PADDLE_WIDTH = 100
PADDLE_HEIGHT = 15
PADDLE_Y_OFFSET = 40
PADDLE_SPEED = 15

BALL_SIZE = 16
BALL_SPEED = 6

BRICK_ROWS = 5
BRICK_COLUMNS = 10
BRICK_WIDTH = 70
BRICK_HEIGHT = 25
BRICK_PADDING_X = 10
BRICK_PADDING_Y = 8
BRICK_TOP_OFFSET = 60


class BreakoutGame:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Breakout на Tkinter")
        self.root.resizable(False, False)

        self.canvas = tk.Canvas(
            root,
            width=WINDOW_WIDTH,
            height=WINDOW_HEIGHT,
            bg="#111827",
            highlightthickness=0,
        )
        self.canvas.pack()

        self.score = 0
        self.lives = 3
        self.running = False

        self.score_text = self.canvas.create_text(
            10,
            10,
            anchor="nw",
            fill="#e5e7eb",
            font=("Arial", 14, "bold"),
            text=f"Счёт: {self.score}   Жизни: {self.lives}",
        )

        mid_x = WINDOW_WIDTH // 2
        paddle_y = WINDOW_HEIGHT - PADDLE_Y_OFFSET
        self.paddle = self.canvas.create_rectangle(
            mid_x - PADDLE_WIDTH // 2,
            paddle_y - PADDLE_HEIGHT // 2,
            mid_x + PADDLE_WIDTH // 2,
            paddle_y + PADDLE_HEIGHT // 2,
            fill="#22c55e",
            outline="",
        )

        self.ball = self.canvas.create_oval(
            mid_x - BALL_SIZE // 2,
            paddle_y - PADDLE_HEIGHT // 2 - BALL_SIZE,
            mid_x + BALL_SIZE // 2,
            paddle_y - PADDLE_HEIGHT // 2,
            fill="#f97316",
            outline="",
        )

        self.ball_dx = BALL_SPEED * random.choice([-1, 1])
        self.ball_dy = -BALL_SPEED

        self.bricks = []
        self._create_bricks()

        self.root.bind("<KeyPress-Left>", self._on_left)
        self.root.bind("<KeyPress-Right>", self._on_right)
        self.root.bind("<space>", self._on_space)

        self.info_text = self.canvas.create_text(
            WINDOW_WIDTH // 2,
            WINDOW_HEIGHT // 2,
            fill="#e5e7eb",
            font=("Arial", 18, "bold"),
            text="Нажми ПРОБЕЛ, чтобы начать",
        )

        self.game_loop()

    def _create_bricks(self):
        total_width = BRICK_COLUMNS * BRICK_WIDTH + (BRICK_COLUMNS - 1) * BRICK_PADDING_X
        start_x = (WINDOW_WIDTH - total_width) // 2

        colors = ["#f97316", "#e11d48", "#6366f1", "#22c55e", "#eab308"]

        for row in range(BRICK_ROWS):
            for col in range(BRICK_COLUMNS):
                x1 = start_x + col * (BRICK_WIDTH + BRICK_PADDING_X)
                y1 = BRICK_TOP_OFFSET + row * (BRICK_HEIGHT + BRICK_PADDING_Y)
                x2 = x1 + BRICK_WIDTH
                y2 = y1 + BRICK_HEIGHT
                color = colors[row % len(colors)]
                brick = self.canvas.create_rectangle(
                    x1, y1, x2, y2, fill=color, outline="#020617"
                )
                self.bricks.append(brick)

    def _on_left(self, _event=None):
        if not self.running:
            return
        self.move_paddle(-PADDLE_SPEED)

    def _on_right(self, _event=None):
        if not self.running:
            return
        self.move_paddle(PADDLE_SPEED)

    def _on_space(self, _event=None):
        if not self.running and self.lives > 0:
            self.running = True
            if self.info_text:
                self.canvas.delete(self.info_text)
                self.info_text = None
        elif self.lives == 0:
            self.reset_game()

    def move_paddle(self, dx: int):
        x1, _, x2, _ = self.canvas.coords(self.paddle)
        if x1 + dx < 0:
            dx = -x1
        if x2 + dx > WINDOW_WIDTH:
            dx = WINDOW_WIDTH - x2
        self.canvas.move(self.paddle, dx, 0)

    def game_loop(self):
        if self.running:
            self.update_ball()
            self.check_collisions()
        self.root.after(16, self.game_loop)

    def update_ball(self):
        self.canvas.move(self.ball, self.ball_dx, self.ball_dy)
        x1, y1, x2, y2 = self.canvas.coords(self.ball)

        if x1 <= 0 or x2 >= WINDOW_WIDTH:
            self.ball_dx = -self.ball_dx

        if y1 <= 0:
            self.ball_dy = -self.ball_dy

        if y2 >= WINDOW_HEIGHT:
            self.lose_life()

    def check_collisions(self):
        ball_coords = self.canvas.coords(self.ball)
        if not ball_coords:
            return
        bx1, by1, bx2, by2 = ball_coords

        paddle_coords = self.canvas.coords(self.paddle)
        px1, py1, px2, py2 = paddle_coords

        if by2 >= py1 and by1 <= py2 and bx2 >= px1 and bx1 <= px2 and self.ball_dy > 0:
            self.ball_dy = -self.ball_dy
            paddle_center = (px1 + px2) / 2
            ball_center = (bx1 + bx2) / 2
            offset = (ball_center - paddle_center) / (PADDLE_WIDTH / 2)
            self.ball_dx = BALL_SPEED * offset

        hit_brick = None
        for brick in self.bricks:
            bx1b, by1b, bx2b, by2b = self.canvas.coords(brick)
            if (
                bx2 >= bx1b
                and bx1 <= bx2b
                and by2 >= by1b
                and by1 <= by2b
            ):
                hit_brick = brick
                break

        if hit_brick is not None:
            self.bricks.remove(hit_brick)
            self.canvas.delete(hit_brick)
            self.score += 10
            self.update_hud()
            self.ball_dy = -self.ball_dy

            if not self.bricks:
                self.win_game()

    def lose_life(self):
        self.lives -= 1
        self.update_hud()
        self.running = False

        if self.lives <= 0:
            self.game_over()
        else:
            if self.info_text:
                self.canvas.delete(self.info_text)
            self.info_text = self.canvas.create_text(
                WINDOW_WIDTH // 2,
                WINDOW_HEIGHT // 2,
                fill="#e5e7eb",
                font=("Arial", 18, "bold"),
                text="Мяч потерян! Нажми ПРОБЕЛ, чтобы продолжить",
            )
            self.reset_ball()

    def reset_ball(self):
        mid_x = WINDOW_WIDTH // 2
        paddle_y = WINDOW_HEIGHT - PADDLE_Y_OFFSET
        self.canvas.coords(
            self.ball,
            mid_x - BALL_SIZE // 2,
            paddle_y - PADDLE_HEIGHT // 2 - BALL_SIZE,
            mid_x + BALL_SIZE // 2,
            paddle_y - PADDLE_HEIGHT // 2,
        )
        self.ball_dx = BALL_SPEED * random.choice([-1, 1])
        self.ball_dy = -BALL_SPEED

    def reset_game(self):
        self.score = 0
        self.lives = 3
        self.update_hud()

        for brick in self.bricks:
            self.canvas.delete(brick)
        self.bricks.clear()
        self._create_bricks()

        mid_x = WINDOW_WIDTH // 2
        paddle_y = WINDOW_HEIGHT - PADDLE_Y_OFFSET
        self.canvas.coords(
            self.paddle,
            mid_x - PADDLE_WIDTH // 2,
            paddle_y - PADDLE_HEIGHT // 2,
            mid_x + PADDLE_WIDTH // 2,
            paddle_y + PADDLE_HEIGHT // 2,
        )

        self.reset_ball()

        if self.info_text:
            self.canvas.delete(self.info_text)
        self.info_text = self.canvas.create_text(
            WINDOW_WIDTH // 2,
            WINDOW_HEIGHT // 2,
            fill="#e5e7eb",
            font=("Arial", 18, "bold"),
            text="Новая игра! Нажми ПРОБЕЛ, чтобы начать",
        )
        self.running = False

    def update_hud(self):
        self.canvas.itemconfig(
            self.score_text,
            text=f"Счёт: {self.score}   Жизни: {self.lives}",
        )

    def game_over(self):
        if self.info_text:
            self.canvas.delete(self.info_text)
        self.info_text = self.canvas.create_text(
            WINDOW_WIDTH // 2,
            WINDOW_HEIGHT // 2,
            fill="#f97316",
            font=("Arial", 22, "bold"),
            text="Игра окончена! Нажми ПРОБЕЛ, чтобы сыграть ещё раз",
        )

    def win_game(self):
        self.running = False
        if self.info_text:
            self.canvas.delete(self.info_text)
        self.info_text = self.canvas.create_text(
            WINDOW_WIDTH // 2,
            WINDOW_HEIGHT // 2,
            fill="#22c55e",
            font=("Arial", 22, "bold"),
            text=f"Победа! Счёт: {self.score}. Нажми ПРОБЕЛ, чтобы начать заново",
        )

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    root = tk.Tk()
    game = BreakoutGame(root)
    game.run()


