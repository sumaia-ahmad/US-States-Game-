import pandas
import turtle
import time
import random
import os
import platform

class SoundManager:
    """Handle cross-platform sound effects"""

    def __init__(self):
        self.system = platform.system()
        self.sound_enabled = True

    def play_sound(self, sound_type):
        """Play different sound effects based on type"""
        if not self.sound_enabled:
            return

        try:
            if self.system == "Darwin":  # macOS
                self._play_mac_sound(sound_type)
            elif self.system == "Windows":
                self._play_windows_sound(sound_type)
            elif self.system == "Linux":
                self._play_linux_sound(sound_type)
        except Exception as e:
            print(f"Sound error: {e}")

    def _play_mac_sound(self, sound_type):
        """Play sounds on macOS using system sounds"""
        sounds = {
            "correct": "afplay /System/Library/Sounds/Glass.aiff",
            "wrong": "afplay /System/Library/Sounds/Sosumi.aiff",
            "hint": "afplay /System/Library/Sounds/Pop.aiff",
            "complete": "afplay /System/Library/Sounds/Tink.aiff",
            "victory": "say 'Congratulations! You completed the game!'"
        }
        if sound_type in sounds:
            os.system(f"{sounds[sound_type]} &")

    def _play_windows_sound(self, sound_type):
        """Play sounds on Windows"""
        import winsound
        sounds = {
            "correct": (800, 200),  # frequency, duration
            "wrong": (300, 500),
            "hint": (600, 150),
            "complete": (1000, 300),
            "victory": "SystemAsterisk"
        }
        if sound_type in sounds:
            if sound_type == "victory":
                winsound.PlaySound(sounds[sound_type], winsound.SND_ALIAS)
            else:
                freq, duration = sounds[sound_type]
                winsound.Beep(freq, duration)

    def _play_linux_sound(self, sound_type):
        """Play sounds on Linux using beep or aplay"""
        sounds = {
            "correct": "beep -f 800 -l 200",
            "wrong": "beep -f 300 -l 500",
            "hint": "beep -f 600 -l 150",
            "complete": "beep -f 1000 -l 300",
            "victory": "spd-say 'Congratulations!'"
        }
        if sound_type in sounds:
            os.system(f"{sounds[sound_type]} &")

    def toggle_sound(self):
        """Toggle sound on/off"""
        self.sound_enabled = not self.sound_enabled
        return self.sound_enabled

class USStatesGameWithSound:
    def __init__(self):
        # Initialize sound manager
        self.sound = SoundManager()

        # Game setup
        self.screen = turtle.Screen()
        self.screen.title("U.S. States Game - Enhanced Edition with Sound!")
        self.screen.bgcolor("lightblue")
        self.screen.setup(width=725, height=491)

        # Load map image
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

        # UI elements
        self.score_display = turtle.Turtle()
        self.score_display.hideturtle()
        self.score_display.penup()
        self.score_display.goto(-350, 200)
        self.score_display.color("darkblue")

        self.message_display = turtle.Turtle()
        self.message_display.hideturtle()
        self.message_display.penup()
        self.message_display.goto(0, -200)
        self.message_display.color("red")

        # Sound toggle display
        self.sound_status = turtle.Turtle()
        self.sound_status.hideturtle()
        self.sound_status.penup()
        self.sound_status.goto(250, 200)
        self.sound_status.color("purple")

        self.update_displays()

    def update_displays(self):
        """Update score and sound status displays"""
        # Update score display
        self.score_display.clear()
        elapsed_time = int(time.time() - self.start_time)
        minutes = elapsed_time // 60
        seconds = elapsed_time % 60

        stats = f"Score: {len(self.guessed_states)}/50\n"
        stats += f"Wrong: {self.wrong_attempts}\n"
        stats += f"Time: {minutes:02d}:{seconds:02d}\n"
        stats += f"Hints: {self.hints_used}"

        self.score_display.write(stats, align="left", font=("Arial", 14, "normal"))

        # Update sound status
        self.sound_status.clear()
        sound_text = "🔊 Sound ON" if self.sound.sound_enabled else "🔇 Sound OFF"
        self.sound_status.write(sound_text, align="left", font=("Arial", 12, "normal"))

    def show_message(self, message, color="red", duration=2):
        """Display a temporary message"""
        self.message_display.clear()
        self.message_display.color(color)
        self.message_display.write(message, align="center", font=("Arial", 16, "bold"))
        self.screen.ontimer(self.clear_message, duration * 1000)

    def clear_message(self):
        """Clear the message display"""
        self.message_display.clear()

    def get_hint(self):
        """Provide a hint for unguessed states"""
        if len(self.guessed_states) == 50:
            return "You've guessed all states!"

        remaining_states = [state for state in self.all_states if state not in self.guessed_states]
        hint_state = random.choice(remaining_states)

        # Different types of hints
        hint_types = [
            f"Try a state starting with '{hint_state[0]}'",
            f"Try a state with {len(hint_state)} letters",
            f"Hint: {hint_state[:2]}{'*' * (len(hint_state) - 2)}"
        ]

        self.hints_used += 1
        self.sound.play_sound("hint")  # Play hint sound
        return random.choice(hint_types)

    def place_state_name(self, state_name):
        """Place the state name on the map with animation"""
        state_data = self.data[self.data.state == state_name]
        x, y = state_data.x.item(), state_data.y.item()

        # Create turtle for state name
        state_turtle = turtle.Turtle()
        state_turtle.hideturtle()
        state_turtle.penup()
        state_turtle.speed(0)
        state_turtle.color("darkgreen")

        # Animate placement with sound
        state_turtle.goto(x, y + 20)
        state_turtle.goto(x, y)
        state_turtle.write(state_name, align="center", font=("Arial", 8, "normal"))

        # Play success sound
        self.sound.play_sound("correct")

    def save_progress(self):
        """Save remaining states to learn"""
        missing_states = [state for state in self.all_states if state not in self.guessed_states]
        if missing_states:
            new_data = pandas.DataFrame(missing_states, columns=["States to Learn"])
            new_data.to_csv("states_to_learn.csv", index=False)
            return len(missing_states)
        return 0

    def show_final_stats(self):
        """Display final game statistics with victory sound"""
        elapsed_time = int(time.time() - self.start_time)
        minutes = elapsed_time // 60
        seconds = elapsed_time % 60

        score_percentage = (len(self.guessed_states) / 50) * 100

        final_message = f"GAME COMPLETE!\n\n"
        final_message += f"States Guessed: {len(self.guessed_states)}/50 ({score_percentage:.1f}%)\n"
        final_message += f"Wrong Attempts: {self.wrong_attempts}\n"
        final_message += f"Total Time: {minutes:02d}:{seconds:02d}\n"
        final_message += f"Hints Used: {self.hints_used}\n\n"

        if score_percentage == 100:
            final_message += "🏆 PERFECT SCORE! 🏆"
            self.sound.play_sound("victory")  # Special victory sound
        elif score_percentage >= 90:
            final_message += "🌟 EXCELLENT! 🌟"
            self.sound.play_sound("complete")
        elif score_percentage >= 75:
            final_message += "👏 GREAT JOB! 👏"
            self.sound.play_sound("complete")
        elif score_percentage >= 50:
            final_message += "👍 GOOD EFFORT! 👍"
            self.sound.play_sound("complete")
        else:
            final_message += "📚 KEEP STUDYING! 📚"

        self.show_message(final_message, "darkgreen", 10)

    def play_game(self):
        """Main game loop with sound effects"""
        while len(self.guessed_states) < 50:
            self.update_displays()

            # Create prompt with options
            prompt_text = "What's another state's name?\n"
            prompt_text += "(Type 'hint' for clue, 'sound' to toggle audio, 'exit' to quit)"

            answer = self.screen.textinput(
                title=f"{len(self.guessed_states)}/50 States Correct",
                prompt=prompt_text
            )

            if answer is None:  # User clicked cancel
                break

            answer = answer.title().strip()

            # Handle special commands
            if answer.lower() == "exit":
                remaining = self.save_progress()
                self.show_message(f"Game saved! {remaining} states left to learn.", "blue", 3)
                break
            elif answer.lower() == "hint":
                hint = self.get_hint()
                self.show_message(hint, "purple", 3)
                continue
            elif answer.lower() == "sound":
                sound_status = self.sound.toggle_sound()
                status_msg = "Sound ON 🔊" if sound_status else "Sound OFF 🔇"
                self.show_message(status_msg, "purple", 2)
                self.update_displays()
                continue

            # Check if state is correct
            if answer in self.all_states:
                if answer in self.guessed_states:
                    self.show_message("Already guessed!", "orange", 1)
                    self.sound.play_sound("wrong")  # Play error sound for duplicate
                else:
                    self.guessed_states.append(answer)
                    self.place_state_name(answer)  # This will play success sound
                    self.show_message("Correct! ✓", "green", 1)
            else:
                self.wrong_attempts += 1
                self.show_message("Not a valid state! ✗", "red", 1)
                self.sound.play_sound("wrong")  # Play error sound

        # Game completed
        if len(self.guessed_states) == 50:
            self.show_final_stats()

        # Add restart option
        self.screen.ontimer(self.show_restart_option, 3000)

    def show_restart_option(self):
        """Show option to restart the game"""
        restart = self.screen.textinput("Game Over", "Play again? (yes/no)")
        if restart and restart.lower().startswith('y'):
            self.restart_game()
        else:
            self.screen.bye()

    def restart_game(self):
        """Restart the game"""
        # Clear the screen
        self.screen.clear()
        self.screen.bgcolor("lightblue")

        # Reinitialize the game
        self.__init__()
        self.play_game()

# Create and run the game
if __name__ == "__main__":
    print("🎮 Starting U.S. States Game with Sound Effects!")
    print("🔊 Sound commands: Type 'sound' during game to toggle audio")
    print("💡 Tip: Make sure your volume is on to hear the effects!")

    game = USStatesGameWithSound()
    game.play_game()

    # Keep window open
    game.screen.exitonclick()