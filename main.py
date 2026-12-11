import os
import random
import tkinter as tk
from tkinter import messagebox

from PIL import Image, ImageTk

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LEAVES_DIR = os.path.join(BASE_DIR, "leaves")
EXTENSIONS = (".jpg", ".jpeg")

QUESTIONS_PER_GAME = 7  
OPTIONS_COUNT = 4        
IMAGE_SIZE = (400, 400) 

def load_dataset():

    data = {}
    if not os.path.isdir(LEAVES_DIR):
        return data
    for species in sorted(os.listdir(LEAVES_DIR)):
        folder = os.path.join(LEAVES_DIR, species)
        if not os.path.isdir(folder):
            continue
        photos = [
            os.path.join(folder, name)
            for name in os.listdir(folder)
            if name.lower().endswith(EXTENSIONS)
        ]
        if photos:
            data[species] = photos
    return data


class QuizApp:
    def __init__(self, root, data):
        self.root = root
        self.data = data
        self.species_list = list(data.keys())

        root.title("Ботаем листья")
        root.geometry("560x700")
        root.resizable(False, False)

        self.title_label = tk.Label(root, text="Какому дереву принадлежит этот листочек?",
                                    font=("Arial", 15, "bold"))
        self.title_label.pack(pady=(15, 5))

        self.progress_label = tk.Label(root, text="", font=("Arial", 12))
        self.progress_label.pack()

        self.image_label = tk.Label(root)
        self.image_label.pack(pady=10)

        self.buttons_frame = tk.Frame(root)
        self.buttons_frame.pack(pady=5)
        self.buttons = []
        for _ in range(OPTIONS_COUNT):
            btn = tk.Button(self.buttons_frame, text="", width=30, font=("Arial", 12))
            btn.pack(pady=3)
            self.buttons.append(btn)
        self.default_bg = self.buttons[0].cget("bg")

        self.feedback_label = tk.Label(root, text="", font=("Arial", 13, "bold"))
        self.feedback_label.pack(pady=8)

        self.next_button = tk.Button(root, text="Дальше", font=("Arial", 12),
                                     command=self.next_question)
        

        self.start_game()

    # ---------- игровая логика ----------
    def start_game(self):
        all_photos = [(sp, p) for sp, photos in self.data.items() for p in photos]
        random.shuffle(all_photos)
        self.questions = all_photos[:QUESTIONS_PER_GAME]
        self.score = 0
        self.index = 0
        self.next_question()

    def next_question(self):
        if self.index >= len(self.questions):
            self.finish_game()
            return

        self.correct, photo_path = self.questions[self.index]
        self.index += 1

        img = Image.open(photo_path)
        img.thumbnail(IMAGE_SIZE)
        self.photo = ImageTk.PhotoImage(img)  
        self.image_label.config(image=self.photo)


        wrong = [s for s in self.species_list if s != self.correct]
        options = random.sample(wrong, OPTIONS_COUNT - 1) + [self.correct]
        random.shuffle(options)

        for btn, name in zip(self.buttons, options):
            btn.config(text=name, state="normal", bg=self.default_bg,
                       command=lambda n=name: self.check_answer(n))

        self.progress_label.config(
            text=f"Вопрос {self.index} из {len(self.questions)}   |   Очки: {self.score}")
        self.feedback_label.config(text="")
        self.next_button.place_forget()


    def check_answer(self, chosen):
        for btn in self.buttons:
            btn.config(state="disabled")
            if btn["text"] == self.correct:
                btn.config(bg="#8fd18f")
            elif btn["text"] == chosen:
                btn.config(bg="#f08080")

        if chosen == self.correct:
            self.score += 1
            self.feedback_label.config(text="Ай хорошо!", fg="green")
        else:
            self.feedback_label.config(text=f"Неверно. Это же {self.correct}", fg="red")

        self.progress_label.config(
            text=f"Вопрос {self.index} из {len(self.questions)}   |   Очки: {self.score}")
        self.next_button.place(relx=0.5, rely=0.88, anchor='center')

    def finish_game(self):
        total = len(self.questions)
        again = messagebox.askyesno(
            "Игра окончена",
            f"Твой результат: {self.score} из {total}.\n\nСыграть ещё раз?")
        if again:
            self.start_game()
        else:
            self.root.destroy()


def main():
    data = load_dataset()
    root = tk.Tk()

    if len(data) < OPTIONS_COUNT:
        messagebox.showerror(
            "Нет фотографий",
            f"Нужна папка 'leaves' рядом с main.py минимум с {OPTIONS_COUNT} "
            "подпапками (по одной на каждый вид дерева), в которых лежат фото листьев.")
        root.destroy()
        return

    QuizApp(root, data)
    root.attributes('-topmost', True)
    root.after(500, lambda: root.attributes('-topmost', False))
    root.mainloop()


if __name__ == "__main__":
    main()
