import customtkinter
import tkinter as tk
import random

customtkinter.set_appearance_mode("dark")
customtkinter.set_default_color_theme("dark-blue")


class Workout:
    def __init__(self, name, exercises):
        self.name = name
        self.exercises = exercises


class InteractiveApp(customtkinter.CTk):
    def __init__(self):
        super().__init__()
        self.title("ATHLETIXCORE")
        self.geometry("480x680")
        self.resizable(False, False)

        self.sections = [
            "Workout Builder",
            "Settings/Fatigue/Workout Streak",
            "Workout",
        ]
        self.current_index = 0
        self.workout_active = False
        self.settings_page = 1

        self.workout_placeholder = "Choose a workout!"
        self.workout_examples = [
            self.workout_placeholder,
            "Chest, Triceps, & Shoulder",
            "Back, Biceps, & Traps",
            "Legs/Lower",
            "Upper Split (1/2)",
            "Upper Split (2/2)",
        ]

        self.workout_exercises = {
            "Chest, Triceps, & Shoulder": [
                "Incline Barbell Bench",
                "Machine Chest Fly",
                "Overhead Tricep Extension",
                "Cable Tricep Pushdown",
                "Shoulder Dumbell Press",
                "Lateral Dumbell Raise",
            ],
            "Back, Biceps, & Traps": [
                "Machine Rows",
                "Cable Lat Pulldown",
                "Preacher EZ Bar Curls",
                "Zottman Dumbbell Curls",
                "Dumbbell Shrugs",
                "Palm-Up Wrist Curls",
            ],
            "Legs/Lower": [
                "Hamstring Machine Curl",
                "Barbell Squats",
                "Leg Extensions",
                "Romanian Deadlift",
                "Leg Press",
                "Calf Raises",
            ],
            "Upper Split (1/2)": [
                "Flat Barbell Bench",
                "Machine Chest Fly",
                "Overhead Tricep Extension",
                "Shoulder Dumbbell Press",
                "Dumbbell One-Arm Rows",
                "Cable Straight Bar Curls",
            ],
            "Upper Split (2/2)": [
                "Machine Rows",
                "One-Arm Kneeling Lat Pull",
                "Zottman Dumbbell Curls",
                "Farmer's Carry",
                "Incline Barbell Bench",
                "Lateral Cable Raise",
            ],
        }

        self.tracker = {}

        self.tracker["Chest, Triceps, & Shoulder"] = Workout(
            "Chest, Triceps, & Shoulder",
            exercises=[
                "Incline Barbell Bench",
                "Machine Chest Fly",
                "Overhead Tricep Extension",
                "Cable Tricep Pushdown",
                "Shoulder Dumbell Press",
                "Lateral Dumbell Raise",
            ],
        )

        self.tracker["Back, Biceps, & Traps"] = Workout(
            "Back, Biceps, & Traps",
            exercises=[
                "Machine Rows",
                "Cable Lat Pulldown",
                "Preacher EZ Bar Curls",
                "Zottman Dumbbell Curls",
                "Dumbbell Shrugs",
                "Palm-Up Wrist Curls",
            ],
        )

        self.tracker["Legs/Lower"] = Workout(
            "Legs/Lower",
            exercises=[
                "Hamstring Machine Curl",
                "Barbell Squats",
                "Leg Extensions",
                "Romanian Deadlift",
                "Leg Press",
                "Calf Raises",
            ],
        )

        self.tracker["Upper Split (1/2)"] = Workout(
            "Upper Split (1/2)",
            exercises=[
                "Flat Barbell Bench",
                "Machine Chest Fly",
                "Overhead Tricep Extension",
                "Shoulder Dumbbell Press",
                "Dumbbell One-Arm Rows",
                "Cable Straight Bar Curls",
            ],
        )

        self.tracker["Upper Split (2/2)"] = Workout(
            "Upper Split (2/2)",
            exercises=[
                "Machine Rows",
                "One-Arm Kneeling Lat Pull",
                "Zottman Dumbbell Curls",
                "Farmer's Carry",
                "Incline Barbell Bench",
                "Lateral Cable Raise",
            ],
        )

        # Set visual streak count to 7
        self.streak_value = 7
        self.is_animating = True  # enable animation for streak visualization

        self.streak_value = 0
        self.animation_job = None
        self.streak_text_job = None
        self.is_animating = False
        self.counting_streak_displayed = 0
        self.tick_delay = 400

        self.workout_exercises_list = []
        self.current_exercise_index = 0
        self.workout_log = {}
        self.past_workouts = []

        self.left_frame = customtkinter.CTkFrame(self, width=40)
        self.left_frame.pack(side="left", fill="y")

        self.right_frame = customtkinter.CTkFrame(self, width=40)
        self.right_frame.pack(side="right", fill="y")

        self.main_frame = customtkinter.CTkFrame(self)
        self.main_frame.pack(expand=True, fill="both", side="left")

        self.left_button = customtkinter.CTkButton(
            self.left_frame, text="←", width=30, height=400, command=self.prev_section
        )
        self.left_button.pack(pady=119, fill="y")

        self.right_button = customtkinter.CTkButton(
            self.right_frame, text="→", width=30, height=400, command=self.next_section
        )
        self.right_button.pack(pady=119, fill="y")

        self.section_label = customtkinter.CTkLabel(
            self.main_frame,
            text="",
            font=("Arial", 20, "bold", "italic"),  # Athletix Text and workout label
        )
        self.section_label.pack(pady=15)

        self.section_widgets_frame = customtkinter.CTkFrame(self.main_frame)
        self.section_widgets_frame.pack(expand=True, fill="both", padx=20, pady=10)

        self.load_section()

    def stop_animation(self):
        self.is_animating = False
        if self.animation_job is not None:
            self.after_cancel(self.animation_job)
            self.animation_job = None
        if self.streak_text_job is not None:
            self.after_cancel(self.streak_text_job)
            self.streak_text_job = None
        self.counting_streak_displayed = 0

    def build_workout_builder(self):
        label = customtkinter.CTkLabel(
            self.section_widgets_frame, text="Overview of current workouts:"
        )
        label.pack(pady=5)

        # Create buttons for the first 5 workouts in tracker
        for workout_name in list(self.tracker.keys())[:5]:

            def make_callback(name=workout_name):
                return lambda: self.show_workout_exercises_in_place(name)

            button = customtkinter.CTkButton(
                self.section_widgets_frame, text=workout_name, command=make_callback()
            )
            button.pack(pady=5, fill="x")

        # Disabled "Custom" button
        custom_button = customtkinter.CTkButton(
            self.section_widgets_frame,
            text="Custom",
            state="disabled",
        )
        custom_button.pack(pady=5, fill="x")

    def show_workout_exercises_in_place(self, workout_name):
        # Clear current contents of section_widgets_frame
        for widget in self.section_widgets_frame.winfo_children():
            widget.destroy()

        workout = self.tracker.get(workout_name, None)
        if not workout:
            error_label = customtkinter.CTkLabel(
                self.section_widgets_frame, text=f"Workout '{workout_name}' not found."
            )
            error_label.pack(pady=10)
            return

        title_label = customtkinter.CTkLabel(
            self.section_widgets_frame,
            text=f"Exercises in {workout_name}:",
            font=("Arial", 16),
        )
        title_label.pack(pady=10)

        for ex in workout.exercises:
            ex_label = customtkinter.CTkLabel(self.section_widgets_frame, text=ex)
            ex_label.pack(anchor="w", padx=20, pady=2)

        # Back button to restore workout builder overview
        back_button = customtkinter.CTkButton(
            self.section_widgets_frame,
            text="Back",
            command=self.back_to_workout_builder,
        )

        back_button.pack(pady=10)

    def back_to_workout_builder(self):
        self.current_index = self.sections.index("Workout Builder")
        self.load_section()

    def build_settings_section(self):
        if self.settings_page == 0:
            label = customtkinter.CTkLabel(
                self.section_widgets_frame, text="Theme Settings:"
            )
            label.pack(pady=10)

            self.settings_dropdown = customtkinter.CTkOptionMenu(
                self.section_widgets_frame,
                values=["Dark", "Light", "System"],
                command=self.change_theme,
            )
            current_mode = customtkinter.get_appearance_mode()
            self.settings_dropdown.set(current_mode.title())
            self.settings_dropdown.pack(pady=10)

            simulate_button = customtkinter.CTkButton(
                self.section_widgets_frame,
                text="Simulate Day Passing (Add to Streak)",
                command=self.increment_streak,
            )
            simulate_button.pack(pady=20)

            switch_button = customtkinter.CTkButton(
                self.section_widgets_frame,
                text="Go to Streak Visualization",
                command=lambda: self.switch_settings_page(1),
            )
            switch_button.place(relx=0.5, rely=0.35, anchor="s")

        else:
            label = customtkinter.CTkLabel(
                self.section_widgets_frame,
                text=f"Workout Streak Visualization:",
            )
            label.pack(pady=10)

            # Remove reassignment of self.section_widgets_frame here!
            # # self.section_widgets_frame = customtkinter.CTkFrame(self.main_frame)
            # # self.section_widgets_frame.pack(expand=True, fill="both", padx=20, pady=10)

            # Streak text label
            self.streak_text_label = customtkinter.CTkLabel(
                self.section_widgets_frame,
                text=f"Workout Streak: 0 days",
                text_color="white",
                font=(
                    "Verdana",
                    28,
                ),
            )
            self.streak_text_label.pack(pady=100)

            self.is_animating = True
            self.counting_streak_displayed = 0  # reset before starting

            # Start text animation
            self.streak_text_job = self.after(self.tick_delay, self.update_streak_text)

            switch_button = customtkinter.CTkButton(
                self.section_widgets_frame,
                text="Go to Theme Settings",
                command=lambda: self.switch_settings_page(0),
            )
            switch_button.place(relx=0.5, rely=0.5, anchor="n")

    def update_streak_text(self):
        if (
            not hasattr(self, "streak_text_label")
            or not self.streak_text_label.winfo_exists()
        ):
            self.streak_text_job = None
            return

        if self.counting_streak_displayed < self.streak_value:
            self.counting_streak_displayed += 1
            self.streak_text_label.configure(
                text=f"Workout Streak: {self.counting_streak_displayed} days",
                text_color="white",
            )
            self.streak_text_job = self.after(self.tick_delay, self.update_streak_text)
        elif (self.streak_value) > 0:
            self.streak_text_label.configure(
                text=f"Workout Streak: {self.streak_value} days",
                text_color="red",
            )
            self.streak_text_job = None

    def show_workout_exercise_page(self):
        exercise_name = self.workout_exercises_list[self.current_exercise_index]
        self.section_label.configure(
            text=f"Exercise {self.current_exercise_index + 1} of {len(self.workout_exercises_list)}: {exercise_name}"
        )

        label = customtkinter.CTkLabel(
            self.section_widgets_frame, text=exercise_name, font=("Arial", 16)
        )
        label.pack(pady=10)

        reps_label = customtkinter.CTkLabel(self.section_widgets_frame, text="Reps:")
        reps_label.pack(pady=1)
        self.reps_entry = customtkinter.CTkEntry(self.section_widgets_frame)
        self.reps_entry.pack(pady=5)
        self.reps_entry.insert(0, "")

        weight_label = customtkinter.CTkLabel(
            self.section_widgets_frame, text="Weight (lbs):"
        )
        weight_label.pack(pady=1)
        self.weight_entry = customtkinter.CTkEntry(self.section_widgets_frame)
        self.weight_entry.pack(pady=5)
        self.weight_entry.insert(0, "")

        self.sets_frame = customtkinter.CTkScrollableFrame(
            self.section_widgets_frame, height=120
        )
        self.sets_frame.pack(pady=10, fill="x")

        sets = self.workout_log.get(exercise_name, [])
        self.update_sets_display(sets)

        add_set_button = customtkinter.CTkButton(
            self.section_widgets_frame, text="Add Set", command=self.add_current_set
        )
        add_set_button.pack(pady=5)

        navigation_frame = customtkinter.CTkFrame(self.section_widgets_frame)
        navigation_frame.pack(pady=10, fill="x")

        prev_button = customtkinter.CTkButton(
            navigation_frame, text="Previous", command=self.workout_prev_exercise
        )
        prev_button.pack(side="left", padx=10)

        next_button_text = (
            "Next"
            if self.current_exercise_index < len(self.workout_exercises_list) - 1
            else "Finish"
        )
        next_button = customtkinter.CTkButton(
            navigation_frame, text=next_button_text, command=self.workout_next_exercise
        )
        next_button.pack(side="right", padx=10)

    def add_current_set(self):
        exercise_name = self.workout_exercises_list[self.current_exercise_index]
        try:
            reps = int(self.reps_entry.get())
        except ValueError:
            reps = 0
        try:
            weight = float(self.weight_entry.get())
        except ValueError:
            weight = 0.0

        if reps <= 0:
            return

        if exercise_name not in self.workout_log:
            self.workout_log[exercise_name] = []
        self.workout_log[exercise_name].append({"reps": reps, "weight": weight})

        self.update_sets_display(self.workout_log[exercise_name])

        self.reps_entry.delete(0, "end")
        self.weight_entry.delete(0, "end")

    def update_sets_display(self, sets):
        for widget in self.sets_frame.winfo_children():
            widget.destroy()
        for idx, s in enumerate(sets, start=1):
            s_label = customtkinter.CTkLabel(
                self.sets_frame, text=f"Set {idx}: {s['reps']} reps - {s['weight']} lbs"
            )
            s_label.pack(anchor="w", padx=5, pady=2)

    def workout_prev_exercise(self):
        self.save_current_exercise_log()
        if self.current_exercise_index > 0:
            self.current_exercise_index -= 1
            self.load_section()

    def workout_next_exercise(self):
        self.save_current_exercise_log()
        if self.current_exercise_index < len(self.workout_exercises_list) - 1:
            self.current_exercise_index += 1
            self.load_section()
        else:
            self.show_workout_summary()

    def save_current_exercise_log(self):
        pass  # sets saved by add_current_set only

    def show_workout_summary(self):
        self.section_label.configure(text="Workout Summary")
        for widget in self.section_widgets_frame.winfo_children():
            widget.destroy()

        total_reps = 0
        total_weight = 0.0
        for sets in self.workout_log.values():
            for s in sets:
                total_reps += s.get("reps", 0)
                total_weight += s.get("reps", 0) * s.get("weight", 0.0)

        summary_label = customtkinter.CTkLabel(
            self.section_widgets_frame, text=f"Total reps performed: {total_reps}"
        )
        summary_label.pack(pady=5)

        weight_label = customtkinter.CTkLabel(
            self.section_widgets_frame,
            text=f"Total weight lifted: {total_weight:.2f} lbs",
        )
        weight_label.pack(pady=5)

        end_button = customtkinter.CTkButton(
            self.section_widgets_frame,
            text="End Workout",
            fg_color="red",
            command=self.end_workout_clicked,
        )
        end_button.pack(pady=20)

    def build_workout_section(self):
        self.section_label.configure(text="ATHLETIXCORE")
        label = customtkinter.CTkLabel(
            self.section_widgets_frame, text="Select a workout to start:"
        )
        label.pack(pady=10)

        self.workout_dropdown = customtkinter.CTkOptionMenu(
            self.section_widgets_frame, values=self.workout_examples
        )
        self.workout_dropdown.set(self.workout_placeholder)
        self.workout_dropdown.pack(pady=10)

        buttons_frame = customtkinter.CTkFrame(
            self.section_widgets_frame, fg_color="#292929"
        )
        buttons_frame.pack(pady=5, fill="x")

        start_button = customtkinter.CTkButton(
            buttons_frame, text="Start Workout", command=self.start_workout_clicked
        )
        start_button.pack(side="left", padx=10, pady=30)

        history_button = customtkinter.CTkButton(
            buttons_frame, text="History", command=self.goto_history_page
        )
        history_button.pack(side="right", padx=10, pady=30)

    def goto_history_page(self):
        self.stop_animation()
        for widget in self.section_widgets_frame.winfo_children():
            widget.destroy()
        self.show_workout_history_page()

    def show_workout_history_page(self):
        self.section_label.configure(text="Workout History")

        for widget in self.section_widgets_frame.winfo_children():
            widget.destroy()

        if not self.past_workouts:
            no_history_label = customtkinter.CTkLabel(
                self.section_widgets_frame, text="No previous workouts recorded."
            )
            no_history_label.pack(pady=20)
        else:
            for i, workout in enumerate(self.past_workouts, start=1):
                header = customtkinter.CTkLabel(
                    self.section_widgets_frame,
                    text=f"Workout #{i}",
                    font=("Arial", 24, "bold"),
                )
                header.pack(pady=(10, 0))
                for exercise, sets in workout.items():
                    total_reps = sum(s.get("reps", 0) for s in sets)
                    total_weight = sum(
                        s.get("reps", 0) * s.get("weight", 0.0) for s in sets
                    )
                    ex_label = customtkinter.CTkLabel(
                        self.section_widgets_frame,
                        text=f"{exercise}: {total_reps} reps, {total_weight:.2f} lbs",
                    )
                    ex_label.pack(anchor="w", padx=20)

        # Grayed out box for future feature "Graphs coming soon"
        gray_box = customtkinter.CTkFrame(
            self.section_widgets_frame,
            fg_color="#444444",  # medium dark gray background
            height=100,
            corner_radius=10,
        )
        gray_box.pack(fill="x", padx=20, pady=30)

        graphs_label = customtkinter.CTkLabel(
            gray_box,
            text="Graphs coming soon",
            font=("Arial", 18, "italic"),
            text_color="#AAAAAA",  # light gray text
        )
        graphs_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        back_button = customtkinter.CTkButton(
            self.section_widgets_frame,
            text="Back to Workout Selection",
            command=self.goto_workout_selection,
        )
        back_button.pack(pady=20)

    def goto_workout_selection(self):
        self.current_index = self.sections.index("Workout")
        self.workout_active = False
        self.workout_exercises_list = []
        self.current_exercise_index = 0
        self.workout_log = {}
        self.load_section()

    def start_workout_clicked(self):
        selected_workout = self.workout_dropdown.get()
        if selected_workout == self.workout_placeholder:
            print("Please select a valid workout")
            return
        self.workout_exercises_list = self.workout_exercises.get(selected_workout, [])
        self.workout_active = True
        self.current_exercise_index = 0
        self.workout_log = {}
        self.load_section()

    def end_workout_clicked(self):
        if self.workout_log:
            self.past_workouts.append(self.workout_log.copy())
        self.workout_active = False
        self.workout_exercises_list = []
        self.current_exercise_index = 0
        self.workout_log = {}
        self.load_section()

    def load_section(self):
        self.stop_animation()
        for widget in self.section_widgets_frame.winfo_children():
            widget.destroy()

        if self.workout_active and self.sections[self.current_index] == "Workout":
            self.show_workout_exercise_page()

        elif self.sections[self.current_index] == "Settings/Fatigue/Workout Streak":
            # Default to streak visualization page on opening settings tab
            if self.settings_page not in [0, 1]:
                self.settings_page = 1
            self.build_settings_section()

        else:
            if self.workout_active and self.sections[self.current_index] != "Workout":
                self.workout_active = False
                self.workout_exercises_list = []
                self.current_exercise_index = 0
                self.workout_log = {}

            section_name = self.sections[self.current_index]
            self.section_label.configure(text="ATHLETIXCORE")

            if section_name == "Workout Builder":
                self.build_workout_builder()
            elif section_name == "Workout":
                self.build_workout_section()

        state = "disabled" if self.workout_active else "normal"
        self.left_button.configure(state=state)
        self.right_button.configure(state=state)

    def next_section(self):
        if not self.workout_active:
            self.current_index = (self.current_index + 1) % len(self.sections)
            if self.sections[self.current_index] == "Settings/Fatigue/Workout Streak":
                self.settings_page = 1  # streak page default
            self.load_section()

    def prev_section(self):
        if not self.workout_active:
            self.current_index = (self.current_index - 1) % len(self.sections)
            if self.sections[self.current_index] == "Settings/Fatigue/Workout Streak":
                self.settings_page = 1  # streak page default
            self.load_section()

    def switch_settings_page(self, page):
        if self.settings_page == 1 and page != 1:
            self.stop_animation()
        self.settings_page = page
        self.load_section()

    def change_theme(self, choice):
        if choice == "Dark":
            customtkinter.set_appearance_mode("dark")
        elif choice == "Light":
            customtkinter.set_appearance_mode("light")
        elif choice == "System":
            customtkinter.set_appearance_mode("system")

    def increment_streak(self):
        self.streak_value += 1
        self.load_section()


if __name__ == "__main__":
    app = InteractiveApp()
    app.mainloop()
