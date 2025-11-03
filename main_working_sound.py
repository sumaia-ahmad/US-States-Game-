import pandas
import turtle
import time
import random
import os
import subprocess
import threading

class SimpleSoundManager:
    """Simple, reliable sound manager"""

    def __init__(self):
        self.sound_enabled = True

    def play_sound_async(self, command):
        """Play sound in background thread so it doesn't block the game"""
        if self.sound_enabled:
            try:
                # Use subprocess instead of os.system for better control
                subprocess.Popen(command, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except:
                pass  # Silent fail if sound doesn't work

    def correct_sound(self):
        """Play success sound"""
        self.play_sound_async("afplay /System/Library/Sounds/Glass.aiff")

    def wrong_sound(self):
        """Play error sound"""
        self.play_sound_async("afplay /System/Library/Sounds/Sosumi.aiff")

    def hint_sound(self):
        """Play hint sound"""
        self.play_sound_async("afplay /System/Library/Sounds/Pop.aiff")

    def complete_sound(self):
        """Play completion sound"""
        self.play_sound_async("afplay /System/Library/Sounds/Tink.aiff")

    def victory_sound(self):
        """Play victory message"""
        # جرب طرق متعددة للتأكد من عمل الصوت
        try:
            # الطريقة الأولى: استخدام echo مع say
            self.play_sound_async('echo "Congratulations! Perfect score!" | say')
        except:
            try:
                # الطريقة الثانية: تشغيل أصوات متعددة للاحتفال
                self.play_sound_async("afplay /System/Library/Sounds/Tink.aiff")
                self.play_sound_async("afplay /System/Library/Sounds/Glass.aiff")
            except:
                # الطريقة الثالثة: صوت بسيط
                self.play_sound_async("afplay /System/Library/Sounds/Hero.aiff")

    def toggle_sound(self):
        """Toggle sound on/off"""
        self.sound_enabled = not self.sound_enabled
        return self.sound_enabled

class USStatesGameWithWorkingSound:
    def __init__(self):
        # Initialize sound
        self.sound = SimpleSoundManager()

        # Game setup
        self.screen = turtle.Screen()
        self.screen.title("U.S. States Game - Working Sound Edition!")
        self.screen.bgcolor("lightblue")
        self.screen.setup(width=725, height=491)

        # Load map
        image = "blank_states_img.gif"
        self.screen.addshape(image)
        shape = turtle.Turtle()
        shape.shape(image)

        # Load data
        self.data = pandas.read_csv("50_states.csv")
        self.all_states = self.data.state.to_list()

        # Game state
        self.guessed_states = []
        self.wrong_attempts = 0
        self.start_time = time.time()
        self.hints_used = 0

        # UI setup
        self.setup_ui()
        self.update_displays()

    def setup_ui(self):
        """Setup UI elements"""
        # Score display
        self.score_display = turtle.Turtle()
        self.score_display.hideturtle()
        self.score_display.penup()
        self.score_display.goto(-350, 200)
        self.score_display.color("darkblue")

        # Message display
        self.message_display = turtle.Turtle()
        self.message_display.hideturtle()
        self.message_display.penup()
        self.message_display.goto(0, -200)
        self.message_display.color("red")

        # Sound status
        self.sound_status = turtle.Turtle()
        self.sound_status.hideturtle()
        self.sound_status.penup()
        self.sound_status.goto(250, 200)
        self.sound_status.color("purple")

    def update_displays(self):
        """Update all displays"""
        # Score
        self.score_display.clear()
        elapsed = int(time.time() - self.start_time)
        mins, secs = elapsed // 60, elapsed % 60

        stats = f"Score: {len(self.guessed_states)}/50\n"
        stats += f"Wrong: {self.wrong_attempts}\n"
        stats += f"Time: {mins:02d}:{secs:02d}\n"
        stats += f"Hints: {self.hints_used}"

        self.score_display.write(stats, align="left", font=("Arial", 14, "normal"))

        # Sound status
        self.sound_status.clear()
        sound_text = "🔊 ON" if self.sound.sound_enabled else "🔇 OFF"
        self.sound_status.write(f"Sound: {sound_text}", align="left", font=("Arial", 12, "normal"))

    def show_message(self, message, color="red", duration=2):
        """Show temporary message"""
        self.message_display.clear()
        self.message_display.color(color)
        self.message_display.write(message, align="center", font=("Arial", 16, "bold"))
        self.screen.ontimer(self.clear_message, duration * 1000)

    def clear_message(self):
        """Clear message"""
        self.message_display.clear()

    def get_hint(self):
        """Get a hint with sound"""
        if len(self.guessed_states) == 50:
            return "All states guessed!"

        remaining = [s for s in self.all_states if s not in self.guessed_states]
        hint_state = random.choice(remaining)

        hints = [
            f"Try a state starting with '{hint_state[0]}'",
            f"Try a state with {len(hint_state)} letters",
            f"Hint: {hint_state[:2]}{'*' * (len(hint_state) - 2)}"
        ]

        self.hints_used += 1
        self.sound.hint_sound()  # Play hint sound
        return random.choice(hints)

    def place_state(self, state_name):
        """Place state on map with sound"""
        state_data = self.data[self.data.state == state_name]
        x, y = state_data.x.item(), state_data.y.item()

        # Create state label
        state_turtle = turtle.Turtle()
        state_turtle.hideturtle()
        state_turtle.penup()
        state_turtle.color("darkgreen")
        state_turtle.goto(x, y)
        state_turtle.write(state_name, align="center", font=("Arial", 8, "normal"))

        # Play success sound
        self.sound.correct_sound()

    def save_progress(self):
        """Save unguessed states"""
        missing = [s for s in self.all_states if s not in self.guessed_states]
        if missing:
            df = pandas.DataFrame(missing, columns=["States to Learn"])
            df.to_csv("states_to_learn.csv", index=False)
            return len(missing)
        return 0

    def show_final_stats(self):
        """Show game completion stats"""
        elapsed = int(time.time() - self.start_time)
        mins, secs = elapsed // 60, elapsed % 60
        score_pct = (len(self.guessed_states) / 50) * 100

        message = f"GAME COMPLETE!\n\n"
        message += f"States: {len(self.guessed_states)}/50 ({score_pct:.1f}%)\n"
        message += f"Wrong: {self.wrong_attempts}\n"
        message += f"Time: {mins:02d}:{secs:02d}\n"
        message += f"Hints: {self.hints_used}\n\n"

        if score_pct == 100:
            message += "🏆 PERFECT SCORE! 🏆"
            self.sound.victory_sound()
        elif score_pct >= 90:
            message += "🌟 EXCELLENT! 🌟"
            self.sound.complete_sound()
        else:
            message += "👍 GOOD JOB! 👍"
            self.sound.complete_sound()

        self.show_message(message, "darkgreen", 8)

    def play_game(self):
        """Main game loop"""
        print("🎮 Game started! Make sure your volume is up!")

        while len(self.guessed_states) < 50:
            self.update_displays()

            prompt = "What's another state?\n(Type 'hint', 'sound', or 'exit')"
            answer = self.screen.textinput(
                title=f"{len(self.guessed_states)}/50 States",
                prompt=prompt
            )

            if not answer:  # Cancelled
                break

            answer = answer.title().strip()

            # Handle commands
            if answer.lower() == "exit":
                remaining = self.save_progress()
                self.show_message(f"Saved! {remaining} states to learn", "blue", 3)
                break
            elif answer.lower() == "hint":
                hint = self.get_hint()
                self.show_message(hint, "purple", 3)
                continue
            elif answer.lower() == "sound":
                enabled = self.sound.toggle_sound()
                msg = "Sound ON 🔊" if enabled else "Sound OFF 🔇"
                self.show_message(msg, "purple", 2)
                self.update_displays()
                continue

            # Check answer
            if answer in self.all_states:
                if answer in self.guessed_states:
                    self.show_message("Already guessed!", "orange", 1)
                    self.sound.wrong_sound()
                else:
                    self.guessed_states.append(answer)
                    self.place_state(answer)  # Plays success sound
                    self.show_message("Correct! ✓", "green", 1)
            else:
                self.wrong_attempts += 1
                self.show_message("Not a valid state! ✗", "red", 1)
                self.sound.wrong_sound()

        # Game over
        if len(self.guessed_states) == 50:
            self.show_final_stats()

        self.screen.ontimer(self.ask_restart, 4000)

    def ask_restart(self):
        """Ask to restart"""
        restart = self.screen.textinput("Game Over", "Play again? (yes/no)")
        if restart and restart.lower().startswith('y'):
            self.restart_game()
        else:
            self.screen.bye()

    def restart_game(self):
        """Restart the game"""
        self.screen.clear()
        self.screen.bgcolor("lightblue")
        self.__init__()
        self.play_game()

# Run the game
if __name__ == "__main__":
    print("🔊 Starting U.S. States Game with Working Sound!")
    print("💡 Commands: 'hint' for clues, 'sound' to toggle audio")
    print("🎵 Make sure your Mac volume is turned up!")

    game = USStatesGameWithWorkingSound()
    game.play_game()
    game.screen.exitonclick()