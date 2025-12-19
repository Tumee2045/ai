import random
import tkinter as tk

FEATURES = ["food", "bed", "toy", "empty"]

def random_rooms_1d(n: int):
    return [random.choice(FEATURES) for _ in range(n)]

class DogGameUI:
    def __init__(self, root, n=10, k=3, seed=None):
        if seed is not None:
            random.seed(seed)

        self.root = root
        self.n = n
        self.k = k
        self.lives = k

        self.rooms = random_rooms_1d(n)
        self.idx = 0

        self.ate = False
        self.empty_streak = 0
        self.game_over = False

        # UI
        root.title("Lab 1 - Dog Agent (1D)")

        self.info = tk.Label(root, text="", font=("Arial", 12))
        self.info.pack(padx=10, pady=6)

        self.rooms_frame = tk.Frame(root)
        self.rooms_frame.pack(padx=10, pady=6)

        self.room_labels = []
        for i in range(n):
            lbl = tk.Label(self.rooms_frame, text=self.rooms[i], width=8, relief="solid", padx=6, pady=6)
            lbl.grid(row=0, column=i, padx=2, pady=2)
            self.room_labels.append(lbl)

        self.status = tk.Label(root, text="", font=("Arial", 11), justify="left", anchor="w")
        self.status.pack(fill="x", padx=10, pady=6)

        btns = tk.Frame(root)
        btns.pack(padx=10, pady=10)

        self.step_btn = tk.Button(btns, text="Step", command=self.step, width=10)
        self.step_btn.grid(row=0, column=0, padx=5)

        self.reset_btn = tk.Button(btns, text="Reset", command=self.reset, width=10)
        self.reset_btn.grid(row=0, column=1, padx=5)

        self.update_ui("Ready. Press Step.")

    def update_ui(self, msg):
        self.info.config(text=f"Lives: {self.lives} | Ate: {self.ate} | Empty streak: {self.empty_streak} | Index: {self.idx}")
        for i, lbl in enumerate(self.room_labels):
            lbl.config(text=self.rooms[i])
            if i == self.idx and not self.game_over:
                lbl.config(bg="lightyellow")
            else:
                lbl.config(bg="SystemButtonFace")
        self.status.config(text=msg)

    def apply_rules(self, feat):
        # rules:
        # - after eating, cannot sleep (bed) => die
        # - if not eaten, cannot play (toy) => die
        # - consecutive empty rooms => die
        if feat == "food":
            self.ate = True
            self.empty_streak = 0
            return None

        if feat == "bed":
            self.empty_streak = 0
            if self.ate:
                return "DIED: ate then slept (bed)."
            return None

        if feat == "toy":
            self.empty_streak = 0
            if not self.ate:
                return "DIED: played (toy) without eating."
            return None

        # empty
        self.empty_streak += 1
        if self.empty_streak >= 2:
            return "DIED: empty room repeated."
        return None

    def randomize_rooms(self):
        self.rooms = random_rooms_1d(self.n)
        for i in range(self.n):
            self.room_labels[i].config(text=self.rooms[i])

    def step(self):
        if self.game_over:
            self.update_ui("Game over. Press Reset.")
            return

        feat = self.rooms[self.idx]
        died_reason = self.apply_rules(feat)

        if died_reason:
            self.lives -= 1
            if self.lives <= 0:
                self.game_over = True
                self.update_ui(died_reason + "\nLives = 0. GAME OVER.")
                return

            # new round after death (minimal handling)
            self.idx = 0
            self.ate = False
            self.empty_streak = 0
            self.randomize_rooms()
            self.update_ui(died_reason + f"\nLives left: {self.lives}. Rooms randomized. Restarting from index 0.")
            return

        # move to next room
        self.idx += 1

        # finished all rooms => randomize rooms and restart traversal
        if self.idx >= self.n:
            self.idx = 0
            self.ate = False
            self.empty_streak = 0
            self.randomize_rooms()
            self.update_ui("Finished all rooms. Rooms randomized. Restarting from index 0.")
            return

        self.update_ui(f"OK: visited room {self.idx - 1} ({feat}).")

    def reset(self):
        self.lives = self.k
        self.rooms = random_rooms_1d(self.n)
        self.idx = 0
        self.ate = False
        self.empty_streak = 0
        self.game_over = False
        self.update_ui("Reset. Press Step.")

if __name__ == "__main__":
    root = tk.Tk()
    app = DogGameUI(root, n=10, k=3, seed=1)
    root.mainloop()
