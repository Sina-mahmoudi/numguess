import customtkinter
import random
import json
import os
from datetime import datetime
from tkinter import messagebox


# ================= SETTINGS =================

DIFFICULTIES = {
    "Easy":   {"digits": 3, "attempts": 5,  "time": 60},
    "Normal": {"digits": 4, "attempts": 7,  "time": 60},
    "Hard":   {"digits": 5, "attempts": 10, "time": 60},
}

RECORDS_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "records.json"
)

COLOR_MAP = {
    "green": "#16C784",
    "yellow": "#F5C542",
    "red": "#F04452"
}


# ================= GAME VARIABLES =================

current_difficulty = "Easy"
digits_count = 3
max_attempts = 5
time_limit = 60

computer_number = 0
computer_digits = []

attempts = 5
time_left = 60

won = False
game_over = False
game_started = False
paused = False

timer_job = None

entries = []
results = []


# ================= RECORDS =================

def load_records():
    try:
        with open(RECORDS_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
            return data if isinstance(data, list) else []
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return []


def save_record(result):
    if result == "Time up":
        time_used = time_limit
    else:
        time_used = min(time_limit, max(0, time_limit - (time_left + 1)))

    records = load_records()
    records.append({
        "difficulty": current_difficulty,
        "result": result,
        "attempts_used": max_attempts - attempts,
        "time_used": time_used,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M")
    })

    try:
        with open(RECORDS_FILE, "w", encoding="utf-8") as file:
            json.dump(records, file, indent=2)
    except OSError:
        pass


# ================= GAME LOGIC =================

def check_guess(user_digits, computer_digits):
    count = len(computer_digits)
    colors = [""] * count
    remaining_digits = computer_digits.copy()

    # Check green digits
    for i in range(count):
        if user_digits[i] == computer_digits[i]:
            colors[i] = "green"
            remaining_digits.remove(user_digits[i])

    # Check yellow and red digits
    for i in range(count):
        if colors[i] == "green":
            continue
        elif user_digits[i] in remaining_digits:
            colors[i] = "yellow"
            remaining_digits.remove(user_digits[i])
        else:
            colors[i] = "red"

    return colors


# ================= INPUT BOXES =================

def build_boxes(count):
    global entries, results

    for widget in entries + results:
        widget.destroy()

    entries = []
    results = []

    for i in range(count):
        entry = customtkinter.CTkEntry(
            input_frame,
            width=80,
            height=80,
            font=("Arial", 30, "bold"),
            justify="center",
            border_width=2,
            border_color="#E8A067",
            fg_color="#080F20",
            text_color="white",
            corner_radius=12
        )
        entry.pack(side="left", padx=8)
        entry.bind("<KeyRelease>", lambda event, idx=i: on_key(event, idx))
        entries.append(entry)

        result = customtkinter.CTkLabel(
            result_frame,
            text="?",
            width=80,
            height=60,
            font=("Arial", 25, "bold"),
            fg_color="#080F20",
            text_color="white",
            corner_radius=12
        )
        result.pack(side="left", padx=8)
        results.append(result)


def on_key(event, index):
    entry = entries[index]
    value = entry.get()

    if len(value) > 1 or (value != "" and not value.isdigit()):
        entry.delete(0, "end")
        entry.insert(0, value[-1] if value[-1].isdigit() else "")

    if entry.get().isdigit():
        if index < len(entries) - 1:
            entries[index + 1].focus()
    elif event.keysym == "BackSpace" and index > 0:
        entries[index - 1].focus()


# ================= RESULT UPDATE =================

def update_results(user_digits, colors):
    for i in range(len(user_digits)):
        results[i].configure(
            text=str(user_digits[i]),
            fg_color=COLOR_MAP[colors[i]]
        )


# ================= ENABLE / DISABLE =================

def disable_game():
    for entry in entries:
        entry.configure(state="disabled")
    guess_button.configure(state="disabled")


def enable_game():
    for entry in entries:
        entry.configure(state="normal")
    guess_button.configure(state="normal")


# ================= END GAME =================

def end_game(result, message, color):
    global game_over, won

    game_over = True
    won = (result == "Won")
    stop_timer()

    status_label.configure(text=message, text_color=color)
    disable_game()
    start_button.configure(state="disabled")

    save_record(result)


# ================= START / PAUSE =================

def toggle_start():
    if game_over:
        return

    if not game_started:
        begin_round()
    elif paused:
        resume_game()
    else:
        pause_game()


def begin_round():
    global game_started, paused
    global current_difficulty, digits_count, max_attempts, time_limit
    global computer_number, computer_digits, attempts, time_left

    config = DIFFICULTIES[difficulty_box.get()]
    current_difficulty = difficulty_box.get()
    digits_count = config["digits"]
    max_attempts = config["attempts"]
    time_limit = config["time"]

    computer_number = random.randint(10 ** (digits_count - 1), 10 ** digits_count - 1)
    computer_digits = [int(digit) for digit in str(computer_number)]

    attempts = max_attempts
    time_left = time_limit

    build_boxes(digits_count)

    game_started = True
    paused = False

    # Hide difficulty selector and turn START into PAUSE
    difficulty_box.pack_forget()
    difficulty_info.pack_forget()

    start_button.configure(
        text="PAUSE", width=140, height=40, font=("Arial", 16, "bold")
    )
    start_button.pack_configure(pady=(10, 0))

    attempts_label.configure(text=f"Attempts Left: {attempts}")
    timer_label.configure(text=f"Time Left: {time_left} seconds")
    status_label.configure(text="Guess the secret number!", text_color="#FFFFFF")

    input_frame.pack(pady=(15, 0))
    guess_button.pack(pady=10)
    result_frame.pack(pady=10)
    attempts_label.pack(pady=8)
    timer_label.pack(pady=5)
    status_label.pack(pady=5)
    restart_button.pack(pady=8)

    enable_game()
    entries[0].focus()
    update_timer()


def pause_game():
    global paused

    paused = True
    stop_timer()
    disable_game()

    start_button.configure(text="START")
    status_label.configure(text="Game paused", text_color="#FFFFFF")


def resume_game():
    global paused

    paused = False
    enable_game()

    start_button.configure(text="PAUSE")
    status_label.configure(text="Guess the secret number!", text_color="#FFFFFF")

    entries[0].focus()
    update_timer()


# ================= TIMER =================

def update_timer():
    global time_left, timer_job

    timer_label.configure(text=f"Time Left: {time_left} seconds")

    if time_left <= 0:
        timer_job = None
        end_game(
            "Time up",
            f"TIME'S UP! Secret Number: {computer_number}",
            "#F04452"
        )
        return

    time_left -= 1
    timer_job = app.after(1000, update_timer)


def stop_timer():
    global timer_job

    if timer_job is not None:
        app.after_cancel(timer_job)
        timer_job = None


# ================= GUESS FUNCTION =================

def get_guess():
    global attempts

    if not game_started or game_over or paused:
        return

    digits = [entry.get() for entry in entries]

    if "" in digits:
        status_label.configure(
            text=f"Enter all {digits_count} digits!",
            text_color="#F04452"
        )
        return

    user_digits = [int(digit) for digit in digits]

    colors = check_guess(user_digits, computer_digits)
    update_results(user_digits, colors)

    attempts -= 1
    attempts_label.configure(text=f"Attempts Left: {attempts}")

    # Check win
    if all(color == "green" for color in colors):
        end_game("Won", "YOU WON! Congratulations!", "#16C784")
        return

    # Check attempts
    if attempts == 0:
        end_game(
            "Lost",
            f"GAME OVER! Secret Number: {computer_number}",
            "#F04452"
        )
        return

    status_label.configure(text="Wrong guess! Try again.", text_color="#FFFFFF")


# ================= RESTART GAME =================

def restart_game():
    global attempts, won, game_over, game_started, paused, time_left

    stop_timer()

    won = False
    game_over = False
    game_started = False
    paused = False

    input_frame.pack_forget()
    guess_button.pack_forget()
    result_frame.pack_forget()
    attempts_label.pack_forget()
    timer_label.pack_forget()
    status_label.pack_forget()
    restart_button.pack_forget()

    start_button.configure(
        text="START",
        width=200,
        height=60,
        font=("Arial", 22, "bold"),
        state="normal"
    )
    start_button.pack_configure(pady=(100, 10))

    difficulty_box.pack(pady=10)
    difficulty_info.pack(pady=5)


# ================= MENU ACTIONS =================

def open_popup(title, width, height):
    window = customtkinter.CTkToplevel(app)
    window.title(title)
    window.geometry(f"{width}x{height}")
    window.resizable(False, False)
    window.transient(app)
    window.after(150, window.focus)
    return window


def show_rules():
    window = open_popup("Rules", 560, 470)

    rules_text = (
        "HOW TO PLAY\n\n"
        "Guess the secret number before you run out of attempts "
        "or time.\n\n"
        "COLORS\n"
        "  Green  - right digit, right place\n"
        "  Yellow - digit is in the number, wrong place\n"
        "  Red    - digit is not in the number\n\n"
        "DIFFICULTY\n"
        "  Easy   - 3 digits, 5 attempts\n"
        "  Normal - 4 digits, 7 attempts\n"
        "  Hard   - 5 digits, 10 attempts\n\n"
        "TIME\n"
        "  Every mode gives you 1 minute.\n"
        "  Press PAUSE to stop the clock, START to continue."
    )

    box = customtkinter.CTkTextbox(window, font=("Arial", 15), wrap="word")
    box.pack(fill="both", expand=True, padx=15, pady=15)
    box.insert("1.0", rules_text)
    box.configure(state="disabled")


def show_records():
    window = open_popup("Records", 680, 520)
    records = load_records()

    lines = ["BEST RECORDS (wins)", ""]

    for name in DIFFICULTIES:
        wins = [r for r in records
                if r.get("difficulty") == name and r.get("result") == "Won"]
        if wins:
            best = min(wins, key=lambda r: (r["attempts_used"], r["time_used"]))
            lines.append(
                f"  {name:<8} {best['attempts_used']} attempts, "
                f"{best['time_used']}s"
            )
        else:
            lines.append(f"  {name:<8} no wins yet")

    total = len(records)
    total_wins = len([r for r in records if r.get("result") == "Won"])
    lines += ["", f"Games played: {total}   Wins: {total_wins}", "",
              "LAST 10 GAMES", ""]

    if not records:
        lines.append("  No games played yet.")
    for r in reversed(records[-10:]):
        lines.append(
            f"  {r['date']}  {r['difficulty']:<7} {r['result']:<8} "
            f"{r['attempts_used']} att  {r['time_used']}s"
        )

    box = customtkinter.CTkTextbox(window, font=("Courier New", 14), wrap="none")
    box.pack(fill="both", expand=True, padx=15, pady=15)
    box.insert("1.0", "\n".join(lines))
    box.configure(state="disabled")


def quit_game():
    in_progress = game_started and not game_over

    if in_progress:
        was_running = not paused
        if was_running:
            stop_timer()

        if messagebox.askyesno("Quit", "Do you want to give up this game?"):
            end_game(
                "Gave up",
                f"YOU GAVE UP! Secret Number: {computer_number}",
                "#F04452"
            )
        elif was_running:
            update_timer()
    else:
        if messagebox.askyesno("Quit", "Do you want to close the game?"):
            stop_timer()
            app.destroy()


def update_difficulty_info(choice=None):
    config = DIFFICULTIES[difficulty_box.get()]
    difficulty_info.configure(
        text=f"{config['digits']} digits  |  {config['attempts']} attempts  |  "
             f"{config['time']} seconds"
    )


# ================= APPEARANCE =================

customtkinter.set_appearance_mode("dark")
customtkinter.set_default_color_theme("blue")


# ================= MAIN WINDOW =================

app = customtkinter.CTk()
app.title("NumGuess")
app.geometry("900x700")
app.resizable(False, False)
app.configure(fg_color="#D2693C")


# ================= MENU BAR =================

menu_bar = customtkinter.CTkFrame(
    app,
    height=40,
    corner_radius=0,
    fg_color="#8B3F1A"
)
menu_bar.pack(fill="x")

for label, action in [("Rules", show_rules),
                      ("Records", show_records),
                      ("Quit", quit_game)]:
    customtkinter.CTkButton(
        menu_bar,
        text=label,
        width=90,
        height=32,
        font=("Arial", 15, "bold"),
        fg_color="transparent",
        hover_color="#B5532A",
        text_color="white",
        corner_radius=8,
        command=action
    ).pack(side="left", padx=(10, 0), pady=4)


# ================= TITLE =================

title = customtkinter.CTkLabel(
    app,
    text="NUMGUESS",
    font=("Arial", 50, "bold"),
    text_color="#FFFFFF"
)
title.pack(pady=(12, 5))


# ================= GAME FRAME =================

game_frame = customtkinter.CTkFrame(
    app,
    width=750,
    height=500,
    fg_color="#E8A067",
    border_width=2,
    border_color="#D2693C",
    corner_radius=18
)
game_frame.pack(pady=10)
game_frame.pack_propagate(False)


# ================= INPUT / RESULT FRAMES =================

input_frame = customtkinter.CTkFrame(game_frame, fg_color="transparent")
result_frame = customtkinter.CTkFrame(game_frame, fg_color="transparent")


# ================= GUESS BUTTON =================

guess_button = customtkinter.CTkButton(
    game_frame,
    text="GUESS",
    width=180,
    height=50,
    font=("Arial", 18, "bold"),
    fg_color="#641111",
    hover_color="#B81414",
    text_color="white",
    corner_radius=12,
    command=get_guess
)


# ================= LABELS =================

attempts_label = customtkinter.CTkLabel(
    game_frame,
    text="Attempts Left: 5",
    font=("Arial", 18, "bold"),
    text_color="#FFFFFF"
)

timer_label = customtkinter.CTkLabel(
    game_frame,
    text="Time Left: 60 seconds",
    font=("Arial", 18, "bold"),
    text_color="#16C784"
)

status_label = customtkinter.CTkLabel(
    game_frame,
    text="Guess the secret number!",
    font=("Arial", 16, "bold"),
    text_color="#FFFFFF"
)


# ================= RESTART BUTTON =================

restart_button = customtkinter.CTkButton(
    game_frame,
    text="PLAY AGAIN",
    width=150,
    height=40,
    font=("Arial", 15, "bold"),
    fg_color="#16A36B",
    hover_color="#117A50",
    text_color="white",
    corner_radius=10,
    command=restart_game
)


# ================= START / PAUSE BUTTON =================

start_button = customtkinter.CTkButton(
    game_frame,
    text="START",
    width=200,
    height=60,
    font=("Arial", 22, "bold"),
    fg_color="#E27D34",
    hover_color="#8B4903",
    text_color="white",
    corner_radius=15,
    command=toggle_start
)
start_button.pack(pady=(100, 10))


# ================= DIFFICULTY COMBOBOX =================

difficulty_box = customtkinter.CTkComboBox(
    game_frame,
    values=list(DIFFICULTIES.keys()),
    width=200,
    height=40,
    font=("Arial", 16, "bold"),
    dropdown_font=("Arial", 15),
    state="readonly",
    justify="center",
    fg_color="#080F20",
    border_color="#D2693C",
    button_color="#D2693C",
    button_hover_color="#8B4903",
    text_color="white",
    corner_radius=10,
    command=update_difficulty_info
)
difficulty_box.set("Easy")
difficulty_box.pack(pady=10)

difficulty_info = customtkinter.CTkLabel(
    game_frame,
    text="",
    font=("Arial", 14, "bold"),
    text_color="#FFFFFF"
)
difficulty_info.pack(pady=5)
update_difficulty_info()


# ================= START APPLICATION =================

app.mainloop()
