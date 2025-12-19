# Lab 2 (Expanded, explainable, practical UI)
# Agent + Environment + Percepts/Actions + Performance + Run/Step
# Implements: Simple Reflex Agent (rule-based, no memory)
# 

import random
import tkinter as tk


# ----------------------------
# Environment (Grid Vacuum World)
# ----------------------------
class GridVacuumEnvironment:
    """
    Grid world with dirt.
    - Grid size: rows x cols
    - Each cell: Clean / Dirty
    - Agent has a position (r, c)
    - Percept: (is_dirty_here, valid_moves)
    - Actions: 'Suck', 'Up', 'Down', 'Left', 'Right', 'NoOp'
    - Performance:
        +1 for cleaning a dirty cell
        -0.01 for moving (small cost)
        -0.005 for NoOp (small cost)
    - Episode ends when:
        all cells are clean OR max_steps reached
    """

    def __init__(self, rows=5, cols=7, dirt_prob=0.35, max_steps=200):
        self.rows = rows
        self.cols = cols
        self.dirt_prob = dirt_prob
        self.max_steps = max_steps
        self.reset()

    def reset(self):
        self.grid = [
            ["Dirty" if random.random() < self.dirt_prob else "Clean" for _ in range(self.cols)]
            for _ in range(self.rows)
        ]
        # Put agent somewhere
        self.agent_r = random.randrange(self.rows)
        self.agent_c = random.randrange(self.cols)
        self.steps = 0

    def all_clean(self):
        for r in range(self.rows):
            for c in range(self.cols):
                if self.grid[r][c] == "Dirty":
                    return False
        return True

    def valid_moves(self):
        moves = []
        if self.agent_r > 0:
            moves.append("Up")
        if self.agent_r < self.rows - 1:
            moves.append("Down")
        if self.agent_c > 0:
            moves.append("Left")
        if self.agent_c < self.cols - 1:
            moves.append("Right")
        return moves

    def percept(self):
        is_dirty = (self.grid[self.agent_r][self.agent_c] == "Dirty")
        return (is_dirty, tuple(self.valid_moves()))

    def apply(self, agent, action):
        """Execute an action and update agent.performance."""
        self.steps += 1

        if action == "Suck":
            if self.grid[self.agent_r][self.agent_c] == "Dirty":
                self.grid[self.agent_r][self.agent_c] = "Clean"
                agent.performance += 1.0
            else:
                # sucking on clean tile does nothing (no reward/penalty)
                pass
            return

        if action == "NoOp":
            agent.performance -= 0.005
            return

        # Movement actions
        moved = False
        if action == "Up" and self.agent_r > 0:
            self.agent_r -= 1
            moved = True
        elif action == "Down" and self.agent_r < self.rows - 1:
            self.agent_r += 1
            moved = True
        elif action == "Left" and self.agent_c > 0:
            self.agent_c -= 1
            moved = True
        elif action == "Right" and self.agent_c < self.cols - 1:
            self.agent_c += 1
            moved = True

        if moved:
            agent.performance -= 0.01
        else:
            # invalid move becomes a small penalty
            agent.performance -= 0.02


# ----------------------------
# Agent (Simple Reflex)
# ----------------------------
class SimpleReflexVacuumAgent:
    """
    Simple reflex rules (no memory):
      1) If current cell is dirty -> Suck
      2) Else move in a deterministic pattern to cover the grid:
         Prefer Right, then Down, then Left, then Up; otherwise NoOp.
    """

    def __init__(self):
        self.performance = 0.0

    def act(self, percept):
        is_dirty, valid_moves = percept

        if is_dirty:
            return "Suck"

        # Cover-grid style movement (simple, explainable)
        for move in ("Right", "Down", "Left", "Up"):
            if move in valid_moves:
                return move

        return "NoOp"


# ----------------------------
# UI (Tkinter)
# ----------------------------
class VacuumApp:
    def __init__(self, root):
        self.root = root
        root.title("Lab 2 - Grid Vacuum World (Simple Reflex Agent)")

        # Model
        self.env = GridVacuumEnvironment(rows=5, cols=7, dirt_prob=0.35, max_steps=200)
        self.agent = SimpleReflexVacuumAgent()

        # Running state
        self.running = False
        self.after_id = None

        # Top info
        self.info = tk.Label(root, text="", font=("Arial", 12))
        self.info.pack(padx=10, pady=6)

        # Grid view
        self.grid_frame = tk.Frame(root)
        self.grid_frame.pack(padx=10, pady=6)

        self.cells = []
        for r in range(self.env.rows):
            row = []
            for c in range(self.env.cols):
                lbl = tk.Label(self.grid_frame, width=8, height=3, relief="solid", bd=1)
                lbl.grid(row=r, column=c, padx=2, pady=2)
                row.append(lbl)
            self.cells.append(row)

        # Log
        self.log = tk.Label(root, text="", justify="left", anchor="w")
        self.log.pack(fill="x", padx=10, pady=6)

        # Controls
        controls = tk.Frame(root)
        controls.pack(padx=10, pady=10)

        tk.Button(controls, text="Step", width=10, command=self.step_once).grid(row=0, column=0, padx=6)
        tk.Button(controls, text="Run", width=10, command=self.start).grid(row=0, column=1, padx=6)
        tk.Button(controls, text="Stop", width=10, command=self.stop).grid(row=0, column=2, padx=6)
        tk.Button(controls, text="Reset", width=10, command=self.reset).grid(row=0, column=3, padx=6)

        # Speed slider
        self.speed_ms = tk.IntVar(value=250)
        tk.Label(controls, text="Speed (ms):").grid(row=1, column=0, sticky="e", padx=6)
        tk.Scale(controls, from_=50, to=1000, orient="horizontal", variable=self.speed_ms, length=300)\
            .grid(row=1, column=1, columnspan=3, sticky="w", padx=6)

        self.render("Ready. Use Step or Run.")

    def render(self, message):
        # Update grid cells
        for r in range(self.env.rows):
            for c in range(self.env.cols):
                status = self.env.grid[r][c]
                text = "Dirty" if status == "Dirty" else "Clean"

                bg = "SystemButtonFace"
                if (r, c) == (self.env.agent_r, self.env.agent_c):
                    bg = "lightyellow"
                elif status == "Dirty":
                    bg = "mistyrose"

                self.cells[r][c].config(text=text, bg=bg)

        # Update info
        self.info.config(
            text=f"Steps: {self.env.steps}/{self.env.max_steps} | "
                 f"Performance: {self.agent.performance:.3f} | "
                 f"All clean: {self.env.all_clean()}"
        )
        self.log.config(text=message)

    def is_done(self):
        return self.env.all_clean() or (self.env.steps >= self.env.max_steps)

    def step_once(self):
        if self.is_done():
            self.render("Done (all clean or max steps). Press Reset to start again.")
            return

        percept = self.env.percept()
        action = self.agent.act(percept)
        self.env.apply(self.agent, action)

        is_dirty, valid_moves = percept
        self.render(
            f"Percept: (dirty_here={is_dirty}, valid_moves={list(valid_moves)})\n"
            f"Action: {action}"
        )

    def tick(self):
        if not self.running:
            return

        if self.is_done():
            self.running = False
            self.render("Done (all clean or max steps).")
            return

        self.step_once()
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
        self.agent = SimpleReflexVacuumAgent()
        self.render("Reset. Use Step or Run.")


if __name__ == "__main__":
    root = tk.Tk()
    VacuumApp(root)
    root.mainloop()
