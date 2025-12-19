# Lab 2 (Dog Agent) — Matrix Environment + Search Strategy + Score/Lives + UI
# Extends Lab 1 idea into an Environment class and grid-based search.
# - Rooms are a matrix
# - Dog searches for a BONE using BFS (search strategy)
# - Dog has lives, score can add/remove lives
# - UI shows the grid and step-by-step actions

import random
import tkinter as tk
from collections import deque

FEATURES = ["empty", "food", "bed", "toy", "bone"]


# -------------------------
# Environment
# -------------------------
class Environment:
    """
    Grid environment:
      - Each cell has a feature: empty/food/bed/toy/bone
      - Dog moves in 4 directions
      - After dog finishes exploring (or reaches bone), environment can randomize
    """

    def __init__(self, rows=6, cols=10, bone_count=2, seed=None):
        if seed is not None:
            random.seed(seed)
        self.rows = rows
        self.cols = cols
        self.bone_count = bone_count
        self.reset()

    def reset(self):
        self.grid = [[random.choice(FEATURES[:-1]) for _ in range(self.cols)] for _ in range(self.rows)]
        # Place bones
        placed = 0
        while placed < self.bone_count:
            r = random.randrange(self.rows)
            c = random.randrange(self.cols)
            if self.grid[r][c] != "bone":
                self.grid[r][c] = "bone"
                placed += 1

        # Dog starts top-left (simple, explainable)
        self.dog_r, self.dog_c = 0, 0

    def in_bounds(self, r, c):
        return 0 <= r < self.rows and 0 <= c < self.cols

    def neighbors(self, r, c):
        for dr, dc, act in [(-1, 0, "Up"), (1, 0, "Down"), (0, -1, "Left"), (0, 1, "Right")]:
            nr, nc = r + dr, c + dc
            if self.in_bounds(nr, nc):
                yield nr, nc, act

    def feature_at(self, r, c):
        return self.grid[r][c]

    def clear_cell(self, r, c):
        self.grid[r][c] = "empty"

    def move_dog(self, action):
        r, c = self.dog_r, self.dog_c
        if action == "Up" and self.in_bounds(r - 1, c):
            self.dog_r -= 1
        elif action == "Down" and self.in_bounds(r + 1, c):
            self.dog_r += 1
        elif action == "Left" and self.in_bounds(r, c - 1):
            self.dog_c -= 1
        elif action == "Right" and self.in_bounds(r, c + 1):
            self.dog_c += 1

    def dog_pos(self):
        return self.dog_r, self.dog_c


# -------------------------
# Dog Agent
# -------------------------
class DogAgent:
    """
    Rules from Lab 1:
      - If ate then sleep (bed) -> lose a life
      - If not eaten then play (toy) -> lose a life
      - If empty rooms happen consecutively (2 in a row) -> lose a life

    Extra:
      - Score system:
          bone: +2 score
          food: +1 score
          toy (when allowed): +1 score
          bed (when allowed): +0
          empty: 0
      - Every +5 score -> gain 1 life (once per threshold)
    """

    def __init__(self, lives=3):
        self.lives = lives
        self.score = 0

        self.ate = False
        self.empty_streak = 0

        self._life_bonus_counter = 0  # to award +life per 5 score

    def alive(self):
        return self.lives > 0

    def _apply_score_life_bonus(self):
        # gain 1 life each time score crosses multiples of 5
        bonus = self.score // 5
        if bonus > self._life_bonus_counter:
            gained = bonus - self._life_bonus_counter
            self.lives += gained
            self._life_bonus_counter = bonus

    def observe_and_apply_rules(self, feature):
        """
        Returns (message, died_now: bool).
        """
        # Empty streak rule
        if feature == "empty":
            self.empty_streak += 1
            if self.empty_streak >= 2:
                self.lives -= 1
                self.ate = False
                self.empty_streak = 0
                return "DIED: empty rooms consecutive (>=2). -1 life.", True
            return "Visited empty.", False

        # Non-empty resets empty streak
        self.empty_streak = 0

        # Food
        if feature == "food":
            self.ate = True
            self.score += 1
            self._apply_score_life_bonus()
            return "Ate food. +1 score.", False

        # Bed
        if feature == "bed":
            if self.ate:
                self.lives -= 1
                self.ate = False
                return "DIED: ate then slept (bed). -1 life.", True
            return "Rested (bed).", False

        # Toy
        if feature == "toy":
            if not self.ate:
                self.lives -= 1
                return "DIED: played (toy) without eating. -1 life.", True
            self.score += 1
            self._apply_score_life_bonus()
            return "Played (toy) after eating. +1 score.", False

        # Bone
        if feature == "bone":
            self.score += 2
            self._apply_score_life_bonus()
            return "Found BONE! +2 score.", False

        return f"Unknown feature: {feature}", False


# -------------------------
# Search Strategy (BFS to nearest bone)
# -------------------------
def bfs_next_step_to_nearest_bone(env: Environment):
    """
    Returns the first action to move toward the nearest 'bone' using BFS.
    If no bone exists, returns None.
    """
    start = env.dog_pos()

    q = deque([start])
    parent = {start: None}
    parent_action = {start: None}

    target = None
    while q:
        r, c = q.popleft()
        if env.feature_at(r, c) == "bone":
            target = (r, c)
            break
        for nr, nc, act in env.neighbors(r, c):
            if (nr, nc) not in parent:
                parent[(nr, nc)] = (r, c)
                parent_action[(nr, nc)] = act
                q.append((nr, nc))

    if target is None:
        return None

    # If already on a bone cell, no move needed
    if target == start:
        return None

    # Reconstruct first move from start -> target
    cur = target
    while parent[cur] != start:
        cur = parent[cur]
    return parent_action[cur]


# -------------------------
# UI
# -------------------------
class DogApp:
    def __init__(self, root):
        self.root = root
        root.title("Lab 2 - Dog Agent (Matrix + BFS + Score/Lives)")

        self.env = Environment(rows=6, cols=10, bone_count=2)
        self.dog = DogAgent(lives=3)

        self.running = False
        self.after_id = None

        self.info = tk.Label(root, text="", font=("Arial", 12))
        self.info.pack(padx=10, pady=6)

        self.grid_frame = tk.Frame(root)
        self.grid_frame.pack(padx=10, pady=6)

        self.cells = []
        for r in range(self.env.rows):
            row = []
            for c in range(self.env.cols):
                lbl = tk.Label(self.grid_frame, width=8, height=2, relief="solid", bd=1)
                lbl.grid(row=r, column=c, padx=2, pady=2)
                row.append(lbl)
            self.cells.append(row)

        self.log = tk.Label(root, text="", justify="left", anchor="w")
        self.log.pack(fill="x", padx=10, pady=6)

        controls = tk.Frame(root)
        controls.pack(padx=10, pady=10)

        tk.Button(controls, text="Step", width=10, command=self.step_once).grid(row=0, column=0, padx=6)
        tk.Button(controls, text="Run", width=10, command=self.start).grid(row=0, column=1, padx=6)
        tk.Button(controls, text="Stop", width=10, command=self.stop).grid(row=0, column=2, padx=6)
        tk.Button(controls, text="Reset", width=10, command=self.reset).grid(row=0, column=3, padx=6)

        self.speed_ms = tk.IntVar(value=300)
        tk.Label(controls, text="Speed (ms):").grid(row=1, column=0, sticky="e", padx=6)
        tk.Scale(controls, from_=80, to=1000, orient="horizontal", variable=self.speed_ms, length=300)\
            .grid(row=1, column=1, columnspan=3, sticky="w", padx=6)

        self.render("Ready. Press Step or Run.")

    def render(self, message):
        dr, dc = self.env.dog_pos()

        for r in range(self.env.rows):
            for c in range(self.env.cols):
                f = self.env.feature_at(r, c)

                # text
                txt = f
                if (r, c) == (dr, dc):
                    txt = "DOG\n" + f

                # background
                bg = "SystemButtonFace"
                if (r, c) == (dr, dc):
                    bg = "lightyellow"
                elif f == "bone":
                    bg = "lightcyan"
                elif f == "food":
                    bg = "honeydew"
                elif f == "toy":
                    bg = "lavender"
                elif f == "bed":
                    bg = "old lace"

                self.cells[r][c].config(text=txt, bg=bg)

        self.info.config(
            text=f"Lives: {self.dog.lives} | Score: {self.dog.score} | Ate: {self.dog.ate} | Empty streak: {self.dog.empty_streak}"
        )
        self.log.config(text=message)

    def step_once(self):
        if not self.dog.alive():
            self.render("Game over (lives = 0). Press Reset.")
            return

        # If standing on a cell, apply its feature rules
        r, c = self.env.dog_pos()
        feature = self.env.feature_at(r, c)

        msg, died = self.dog.observe_and_apply_rules(feature)

        # If bone/food/toy was consumed, clear the cell (keeps it simple to explain)
        if feature in ("bone", "food"):
            self.env.clear_cell(r, c)

        if died and not self.dog.alive():
            self.render(msg + "\nLives reached 0. GAME OVER.")
            return

        # Choose next move by BFS toward nearest bone
        action = bfs_next_step_to_nearest_bone(self.env)

        if action is None:
            # No bones found -> randomize environment (matches “change states randomly” idea)
            self.env.reset()
            self.dog.ate = False
            self.dog.empty_streak = 0
            self.render(msg + "\nNo bone found. Environment randomized and dog reset to start.")
            return

        # Move dog one step
        self.env.move_dog(action)

        self.render(
            f"{msg}\n"
            f"Percept: dog at ({r},{c}) saw '{feature}'\n"
            f"Search (BFS): action='{action}' toward nearest bone"
        )

    def tick(self):
        if not self.running:
            return
        self.step_once()
        if self.dog.alive():
            self.after_id = self.root.after(self.speed_ms.get(), self.tick)

    def start(self):
        if self.running:
            return
        self.running = True
        self.tick()

    def stop(self):
        self.running = False
        if self.after_id is not None:
            try:
                self.root.after_cancel(self.after_id)
            except Exception:
                pass
            self.after_id = None
        self.render("Stopped.")

    def reset(self):
        self.stop()
        self.env.reset()
        self.dog = DogAgent(lives=3)
        self.render("Reset. Press Step or Run.")


if __name__ == "__main__":
    root = tk.Tk()
    DogApp(root)
    root.mainloop()
