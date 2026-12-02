[11/27/2026 11:34 PM] 𝗦𝗜𝗡𝗔: import customtkinter
import random


# ================= GAME VARIABLES =================

computer_number = random.randint(100, 999)
computer_digits = [int(digit) for digit in str(computer_number)]

attempts = 5
time_left = 60

won = False
game_over = False
game_started = False

timer_job = None


# ================= GAME LOGIC =================

def check_guess(user_digits, computer_digits):

    colors = ["", "", ""]
    remaining_digits = computer_digits.copy()

    # Check green digits
    for i in range(3):

        if user_digits[i] == computer_digits[i]:
            colors[i] = "green"
            remaining_digits.remove(user_digits[i])

    # Check yellow and red digits
    for i in range(3):

        if colors[i] == "green":
            continue

        elif user_digits[i] in remaining_digits:
            colors[i] = "yellow"
            remaining_digits.remove(user_digits[i])

        else:
            colors[i] = "red"

    return colors


# ================= INPUT CONTROL =================

def check_input(event, entry, next_entry):

    value = entry.get()

    if len(value) > 1 or (value != "" and not value.isdigit()):

        entry.delete(0, "end")

        entry.insert(
            0,
            value[-1] if value[-1].isdigit() else ""
        )

    if entry.get().isdigit():
        next_entry.focus()


# ================= RESULT UPDATE =================

def update_results(user_digits, colors):

    color_map = {
        "green": "#16C784",
        "yellow": "#F5C542",
        "red": "#F04452"
    }

    result1.configure(
        text=str(user_digits[0]),
        fg_color=color_map[colors[0]]
    )

    result2.configure(
        text=str(user_digits[1]),
        fg_color=color_map[colors[1]]
    )

    result3.configure(
        text=str(user_digits[2]),
        fg_color=color_map[colors[2]]
    )


# ================= DISABLE GAME =================

def disable_game():

    entry1.configure(state="disabled")
    entry2.configure(state="disabled")
    entry3.configure(state="disabled")

    guess_button.configure(state="disabled")


# ================= TIMER =================

def start_game():

    global game_started

    if game_started or game_over:
        return

    game_started = True

    start_button.pack_forget()

    input_frame.pack(pady=35)
    guess_button.pack(pady=10)
    result_frame.pack(pady=10)
    attempts_label.pack(pady=8)
    timer_label.pack(pady=5)
    status_label.pack(pady=5)
    restart_button.pack(pady=8)

    entry1.focus()

    update_timer()


def update_timer():

    global time_left, timer_job, game_over

    timer_label.configure(
        text=f"Time Left: {time_left} seconds"
    )

    if time_left <= 0:

        game_over = True

        status_label.configure(
            text=f"TIME'S UP! Secret Number: {computer_number}",
            text_color="#F04452"
        )

        disable_game()
        timer_job = None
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

    global attempts, won, game_over

    if not game_started or game_over:
        return

    digit1 = entry1.get()
    digit2 = entry2.get()
    digit3 = entry3.get()

    if digit1 == "" or digit2 == "" or digit3 == "":

        status_label.configure(
            text="Enter all three digits!",
            text_color="#F04452"
        )

        return

    user_digits = [
        int(digit1),
        int(digit2),
        int(digit3)
    ]

    user_number = int(digit1 + digit2 + digit3)

    colors = check_guess(user_digits, computer_digits)

    update_results(user_digits, colors)

    attempts -= 1

    attempts_label.configure(
        text=f"Attempts Left: {attempts}"
    )

    print("Your guess:", user_number)
    print("Colors:", colors)

    # Check win
    if colors == ["green", "green", "green"]:

        won = True
        game_over = True
[11/27/2026 11:34 PM] 𝗦𝗜𝗡𝗔: stop_timer()

        status_label.configure(
            text="YOU WON! Congratulations!",
            text_color="#16C784"
        )

        disable_game()
        return

    # Check attempts
    if attempts == 0:

        game_over = True

        stop_timer()

        status_label.configure(
            text=f"GAME OVER! Secret Number: {computer_number}",
            text_color="#F04452"
        )

        disable_game()
        return

    status_label.configure(
        text="Wrong guess! Try again.",
        text_color="#FFFFFF"
    )


# ================= RESTART GAME =================

def restart_game():

    global computer_number, computer_digits
    global attempts, won, game_over
    global time_left, game_started

    stop_timer()

    computer_number = random.randint(100, 999)

    computer_digits = [
        int(digit) for digit in str(computer_number)
    ]

    attempts = 5
    won = False
    game_over = False
    game_started = False
    time_left = 60

    # Clear entries
    for entry in [entry1, entry2, entry3]:

        entry.configure(state="normal")
        entry.delete(0, "end")

    # Reset results
    for result in [result1, result2, result3]:

        result.configure(
            text="?",
            fg_color="#080F20"
        )

    # Reset labels
    attempts_label.configure(
        text="Attempts Left: 5"
    )

    timer_label.configure(
        text="Time Left: 60 seconds"
    )

    status_label.configure(
        text="Guess the secret number!",
        text_color="#FFFFFF"
    )

    guess_button.configure(state="normal")

    # Hide game elements
    input_frame.pack_forget()
    guess_button.pack_forget()
    result_frame.pack_forget()
    attempts_label.pack_forget()
    timer_label.pack_forget()
    status_label.pack_forget()
    restart_button.pack_forget()

    # Show start button
    start_button.pack(pady=150)


# ================= APPEARANCE =================

customtkinter.set_appearance_mode("dark")
customtkinter.set_default_color_theme("blue")


# ================= MAIN WINDOW =================

app = customtkinter.CTk()

app.title("NumGuess")
app.geometry("900x650")
app.resizable(False, False)

app.configure(fg_color="#080F20")


# ================= TITLE =================

title = customtkinter.CTkLabel(
    app,
    text="NUMGUESS",
    font=("Arial", 30, "bold"),
    text_color="#FFFFFF"
)

title.pack(pady=20)


# ================= GAME FRAME =================

game_frame = customtkinter.CTkFrame(
    app,
    width=750,
    height=500,
    fg_color="#101B30",
    border_width=2,
    border_color="#287BFF",
    corner_radius=18
)

game_frame.pack(pady=10)
game_frame.pack_propagate(False)


# ================= INPUT FRAME =================

input_frame = customtkinter.CTkFrame(
    game_frame,
    fg_color="transparent"
)


# ================= ENTRY BOXES =================

entry1 = customtkinter.CTkEntry(
    input_frame,
    width=80,
    height=80,
    font=("Arial", 30, "bold"),
    justify="center",
    border_width=2,
    border_color="#287BFF",
    fg_color="#080F20",
    text_color="white",
    corner_radius=12
)

entry2 = customtkinter.CTkEntry(
    input_frame,
    width=80,
    height=80,
    font=("Arial", 30, "bold"),
    justify="center",
    border_width=2,
    border_color="#287BFF",
    fg_color="#080F20",
    text_color="white",
    corner_radius=12
)

entry3 = customtkinter.CTkEntry(
    input_frame,
    width=80,
    height=80,
    font=("Arial", 30, "bold"),
    justify="center",
    border_width=2,
    border_color="#287BFF",
    fg_color="#080F20",
    text_color="white",
    corner_radius=12
)

entry1.pack(side="left", padx=12)
entry2.pack(side="left", padx=12)
entry3.pack(side="left", padx=12)


# ================= AUTO FOCUS =================

entry1.bind(
    "<KeyRelease>",
    lambda event: check_input(event, entry1, entry2)
)

entry2.bind(
    "<KeyRelease>",
    lambda event: check_input(event, entry2, entry3)
)

entry3.bind(
    "<KeyRelease>",
    lambda event: check_input(event, entry3, entry3)
)
[11/27/2026 11:34 PM] 𝗦𝗜𝗡𝗔: # ================= GUESS BUTTON =================

guess_button = customtkinter.CTkButton(
    game_frame,
    text="GUESS",
    width=180,
    height=50,
    font=("Arial", 18, "bold"),
    fg_color="#244883",
    hover_color="#1455B8",
    text_color="white",
    corner_radius=12,
    command=get_guess
)


# ================= RESULT BOXES =================

result_frame = customtkinter.CTkFrame(
    game_frame,
    fg_color="transparent"
)

result1 = customtkinter.CTkLabel(
    result_frame,
    text="?",
    width=80,
    height=60,
    font=("Arial", 25, "bold"),
    fg_color="#080F20",
    text_color="white",
    corner_radius=12
)

result2 = customtkinter.CTkLabel(
    result_frame,
    text="?",
    width=80,
    height=60,
    font=("Arial", 25, "bold"),
    fg_color="#080F20",
    text_color="white",
    corner_radius=12
)

result3 = customtkinter.CTkLabel(
    result_frame,
    text="?",
    width=80,
    height=60,
    font=("Arial", 25, "bold"),
    fg_color="#080F20",
    text_color="white",
    corner_radius=12
)

result1.pack(side="left", padx=12)
result2.pack(side="left", padx=12)
result3.pack(side="left", padx=12)


# ================= ATTEMPTS LABEL =================

attempts_label = customtkinter.CTkLabel(
    game_frame,
    text="Attempts Left: 5",
    font=("Arial", 18, "bold"),
    text_color="#FFFFFF"
)


# ================= TIMER LABEL =================

timer_label = customtkinter.CTkLabel(
    game_frame,
    text="Time Left: 60 seconds",
    font=("Arial", 18, "bold"),
    text_color="#16C784"
)


# ================= STATUS LABEL =================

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


# ================= START BUTTON =================

start_button = customtkinter.CTkButton(
    game_frame,
    text="START",
    width=200,
    height=60,
    font=("Arial", 22, "bold"),
    fg_color="#244883",
    hover_color="#1455B8",
    text_color="white",
    corner_radius=15,
    command=start_game
)

start_button.pack(pady=150)


# ================= START APPLICATION =================

app.mainloop()