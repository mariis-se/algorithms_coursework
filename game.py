import tkinter as tk
from tkinter import messagebox
import numpy as np
import time


def build_matrix(N):  # влияние нажатия
    size = N * N
    a = np.zeros((size, size), dtype=int)

    def index(r, c):
        return r * N + c

    for r in range(N):
        for c in range(N):
            i = index(r, c)
            a[i][i] = 1
            if r > 0:  #сосед верх
                a[i][index(r - 1, c)] = 1
            if r < N - 1:  #с низ
                a[i][index(r + 1, c)] = 1
            if c > 0:  # с слева
                a[i][index(r, c - 1)] = 1
            if c < N - 1:  # с справва
                a[i][index(r, c + 1)] = 1
    return a


def solvegauss(a, b):
    a = a.copy()
    b = b.copy()  # вектор
    n = len(b)

    row = 0
    for col in range(n):
        pivot = None

        for r in range(row, n):
            #поиск строки с 1
            if a[r][col] == 1:
                pivot = r
                break

        if pivot is None:
            continue

        if pivot != row:
            a[[row, pivot]] = a[[pivot, row]]
            b[row], b[pivot] = b[pivot], b[row]

        for r in range(n):  # исключаем ост такие строки
            if r != row and a[r][col] == 1:
                a[r] = a[r] ^ a[row]
                b[r] = b[r] ^ b[row]

        row += 1

    return b


class LightsOut:
    def __init__(self, root):
        self.N = None
        self.board = None  #матрица состояния
        self.frame = None
        self.buttons = None  #м-ца кнопок
        self.control_frame = None  #управление
        self.root = root
        self.root.title("Lights Out")

        self.menu_frame = tk.Frame(root)
        self.menu_frame.pack(pady=20)

        tk.Label(self.menu_frame, text="Выберите размер поля:", font=("Arial", 14)).pack(pady=10)

        for size in [3, 5, 7, 9]:
            tk.Button(self.menu_frame, text=f"{size} x {size}", font=("Arial", 12),
                      command=lambda s=size: self.start_game(s)).pack(pady=5)
        # tk.Button(self.control_frame, text="Выход", font=("Arial", 12),
        #           command=self.exit_game, bg="red").pack(side=tk.LEFT, padx=5)
        tk.Button(self.menu_frame, text="Выход", font=("Arial", 12),
                  command=self.exit_game, bg="red").pack(pady=10)

    def start_game(self, N):
        self.N = N
        self.board = np.random.randint(0, 2, (self.N, self.N))
        self.menu_frame.pack_forget()  #убираем меню
        self.frame = tk.Frame(self.root)
        self.frame.pack()

        self.buttons = []
        for r in range(self.N):
            row = []  #список кнопок тек строки
            for c in range(self.N):
                btn = tk.Button(self.frame, width=4, height=2, command=lambda x=r, y=c: self.click(x, y))
                btn.grid(row=r, column=c)
                row.append(btn)
            self.buttons.append(row)

        self.control_frame = tk.Frame(self.root)
        self.control_frame.pack(pady=10)

        tk.Button(self.control_frame, text="Решить", font=("Arial", 12), command=self.solve).pack(side=tk.LEFT, padx=5)
        tk.Button(self.control_frame, text="Подсказка", font=("Arial", 12),
                  command=self.hint).pack(side=tk.LEFT, padx=5)
        tk.Button(self.control_frame, text="Меню", font=("Arial", 12),
                  command=self.back_to_menu).pack(side=tk.LEFT, padx=5)
        tk.Button(self.control_frame, text="Выход", font=("Arial", 12),
                  command=self.exit_game, bg="red").pack(side=tk.LEFT, padx=5)

        self.update_board()

    def toggle(self, r, c):
        for (x, y) in [(r, c), (r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)]:
            if 0 <= x < self.N and 0 <= y < self.N:
                self.board[x][y] ^= 1  #искл или

    def click(self, r, c):
        self.toggle(r, c)
        self.update_board()  #цвет обнов
        self.check_win()

    def update_board(self):
        for r in range(self.N):
            for c in range(self.N):
                color = "yellow" if self.board[r][c] else "black"
                self.buttons[r][c].configure(bg=color)

    def solve(self):
        original_board = self.board.copy()
        a = build_matrix(self.N)
        b = self.board.flatten()  #матрица в вектор
        sol = solvegauss(a, b).reshape((self.N, self.N))  #реш обратно в матрицу

        moves = []
        for r in range(self.N):
            for c in range(self.N):
                if sol[r][c] == 1:
                    moves.append((r, c))

        for r, c in moves:
            self.toggle(r, c)
            self.buttons[r][c].configure(bg="red")
            self.root.update()  # окно
            time.sleep(0.2)
            self.update_board()  #цвета
            self.root.update()
            time.sleep(0.2)

        final_board = self.board.copy()
        if np.any(final_board == 1):
            messagebox.showinfo("Результат",
                                f"Найдено {len(moves)} ходов\nОсталось горящих клеток: {np.sum(final_board)}")
        else:
            messagebox.showinfo("Успех:)", "Все клетки погашены!")

    def hint(self):
        a = build_matrix(self.N)
        b = self.board.flatten()
        sol = solvegauss(a, b).reshape((self.N, self.N))

        for r in range(self.N):
            for c in range(self.N):
                if sol[r][c] == 1:
                    self.buttons[r][c].configure(bg="lime green")
                    self.root.update()
                    time.sleep(1)
                    self.update_board()
                    return

        if np.all(self.board == 0):
            messagebox.showinfo("Готово", "Поле уже решено!")

    def check_win(self):
        if np.all(self.board == 0):
            messagebox.showinfo("Поздравляем!", "Игра пройдена!")

    def back_to_menu(self):
        self.frame.destroy()
        self.control_frame.destroy()
        self.menu_frame.pack()
#добавить выход
    def exit_game(self):
        result = messagebox.askyesno("Выход", "Вы уверены?")
        if result:
            self.root.destroy()


root = tk.Tk()
game = LightsOut(root)
root.mainloop()
