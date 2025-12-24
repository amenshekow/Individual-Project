from supclasses import load_image
import pygame
import os
import sys
from random import randint
import time


class Interactive(pygame.sprite.Sprite):
    #Инициализация класса, где title это название файла с изображением текста
    #Файлы должны быть в виде name.png и name1.png(name - обычный, name1 - при выборе)
    #coord координаты надписи
        def __init__(self, title, coord, *group):
            super().__init__(*group)
            self.title = title
            self.sost = 1
            self.x = coord[0]
            self.y = coord[1]
            self.normal_image = load_image(title + ".png")
            self.hover_image = load_image(title + "1.png")
            self.image = self.normal_image
            self.rect = self.image.get_rect()
            self.rect.x = coord[0]
            self.rect.y = coord[1]

        def update(self, *args):
            if args and args[0].type == pygame.MOUSEMOTION:
                if self.rect.collidepoint(args[0].pos) and self.sost == 1:
                    self.image = self.hover_image
                    self.sost = 2
                elif not self.rect.collidepoint(args[0].pos) and self.sost == 2:
                    self.image = self.normal_image
                    self.sost = 1

        def text(self, *args):
            return self.sost == 2


class Back(pygame.sprite.Sprite):
    size = width, height = 1400, 800
    screen = pygame.display.set_mode(size)
    image = load_image("back1.png")
    image = pygame.transform.scale(image, (width, height))
    def __init__(self, *group):
        super().__init__(*group)
        self.image = Back.image
        self.rect = self.image.get_rect()
        self.rect.x = 0
        self.rect.y = 0


class Cell(pygame.sprite.Sprite):
    image_un = load_image("unopened.png")
    image_un = pygame.transform.scale(image_un, (70, 70))
    image_flag = load_image("flag.png")
    image_flag = pygame.transform.scale(image_flag, (70, 70))
    image_mine = load_image("mine.png")
    image_mine = pygame.transform.scale(image_mine, (70, 70))
    image_0 = load_image("0.png")
    image_0 = pygame.transform.scale(image_0, (70, 70))
    image_1 = load_image("1.png")
    image_1 = pygame.transform.scale(image_1, (70, 70))
    image_2 = load_image("2.png")
    image_2 = pygame.transform.scale(image_2, (70, 70))
    image_3 = load_image("3.png")
    image_3 = pygame.transform.scale(image_3, (70, 70))
    image_4 = load_image("4.png")
    image_4 = pygame.transform.scale(image_4, (70, 70))
    image_5 = load_image("5.png")
    image_5 = pygame.transform.scale(image_5, (70, 70))
    image_6 = load_image("6.png")
    image_6 = pygame.transform.scale(image_6, (70, 70))
    image_7 = load_image("7.png")
    image_7 = pygame.transform.scale(image_7, (70, 70))
    image_8 = load_image("8.png")
    image_8 = pygame.transform.scale(image_8, (70, 70))
    image_9 = load_image("9.png")
    image_9 = pygame.transform.scale(image_9, (70, 70))
    images = [image_0, image_1, image_2, image_3, image_4, image_5, image_6, image_7, image_8, image_9]
    def __init__(self, row, col, size = 70, mergin_left=400, mergin_top = 30):
        super().__init__()
        self.is_open = False
        self.is_mine = False
        self.size = size
        self.mergin_left = mergin_left
        self.mergin_top = mergin_top
        self.nearby = 0
        self.is_flaged = False
        self.col =col
        self.row = row
        self.image = Cell.image_un
        self.image = pygame.transform.scale(self.image, (self.size, self.size))
        self.rect = self.image.get_rect()
        self.rect.x = self.mergin_left + col * self.size
        self.rect.y = self.mergin_top + row * self.size
        self.temp_open = False

    def update(self):
        if self.is_open:
            if self.is_mine:
                self.image = Cell.image_mine
            else:
                self.image = Cell.images[self.nearby]
        else:
            if self.is_flaged:
                self.image = Cell.image_flag
            else:
                self.image = Cell.image_un

        # Временное открытие должно быть последним, чтобы перекрыть другие состояния
        if self.temp_open:
            self.image = Cell.image_0

        self.image = pygame.transform.scale(self.image, (self.size, self.size))
        self.rect = self.image.get_rect()
        self.rect.x = self.mergin_left + self.col * self.size
        self.rect.y = self.mergin_top + self.row * self.size



    def flagged(self):
        if not self.is_open:
            self.is_flaged = not self.is_flaged


    def opening(self):
        if not self.is_open:
            if not self.is_flaged:
                self.is_open = True
            self.update()


class Desk():
    def __init__(self, x, y):
        self.desk = [[0] * x for i in range(y)]
        self.x = x
        self.y = y
        self.lose = False
        self.for_win = x * y
        self.temp_opened_cells = []


    def get(self, x, y):
        try:
            return self.desk[x][y]
        except:
            return -1


    def make(self):
        for row in range(self.x):
            for col in range(self.y):
                if self.x>=10:
                    cell = Cell(row, col, size=700//self.x)
                    self.desk[row][col] = cell
                else:
                    cell = Cell(row, col, size=70, mergin_top=30 + (700 - 70 * self.x)//2, mergin_left=400 + (700 - 70 * self.x)//2)
                    self.desk[row][col] = cell



    def start(self, mines, a,b):
        self.for_win -= mines
        for el in range(mines):
            row = randint(0, self.x - 1)
            col = randint(0, self.y - 1)
            while self.desk[row][col].is_mine or (-1 <= row - a <= 1 and -1 <= col - b <= 1):
                row = randint(0, 9)
                col = randint(0, 9)

            self.desk[row][col].is_mine = True
            self.desk[row][col].nearby = -1000000
            for i in [-1, 0, 1]:
                for j in [-1, 0, 1]:
                    if i != 0 or j != 0:
                        if row + i >= 0 and col + j >= 0:
                            try:
                                self.desk[row + i][col + j].nearby += 1
                            except Exception:
                                pass

    def count_flags_around(self, row, col):
        count = 0
        for i in [-1, 0, 1]:
            for j in [-1, 0, 1]:
                if i == 0 and j == 0:
                    continue  # Пропускаем саму клетку
                if 0 <= row + i < self.y and 0 <= col + j < self.x:  # Проверяем границы
                    if self.desk[row + i][col + j].is_flaged:
                        count += 1
        return count


    def upd(self, sprites):
        for el in self.desk:
            sprites.add(el)

    def open(self, row, col):
        # Проверяем, что координаты в пределах доски
        if row < 0 or row >= self.y or col < 0 or col >= self.x:
            return

        cell = self.desk[row][col]

        # Если клетка уже открыта или это мина, ничего не делаем
        if cell.is_open:
            return

        if cell.is_mine:
            if not cell.is_flaged:
                self.lose = True
            return
        # Открываем текущую клетку
        cell.opening()
        self.for_win -= 1
        # Если рядом нет мин, рекурсивно открываем соседей
        if cell.nearby == 0:
            for i in [-1, 0, 1]:
                for j in [-1, 0, 1]:
                    if i != 0 or j != 0:  # Чтобы не проверять текущую клетку снова
                        self.open(row + i, col + j)


    def flagged(self, row, col):
        try:
            self.desk[row][col].flagged()
        except Exception:
            pass

    def temp_open_around(self, row, col):
        self.close_temp_opened()

        # Проверяем, что координаты в пределах доски
        if row < 0 or row >= self.y or col < 0 or col >= self.x:
            return

        cell = self.desk[row][col]

        # Проверяем, что клетка открыта и имеет цифру (не 0)
        if not cell.is_open or cell.nearby <= 0:
            return

        for i in [-1, 0, 1]:
            for j in [-1, 0, 1]:
                if i == 0 and j == 0:
                    continue  # Пропускаем саму клетку

                nr, nc = row + i, col + j
                # Проверяем границы доски
                if 0 <= nr < self.y and 0 <= nc < self.x:
                    neighbor = self.desk[nr][nc]
                    if not neighbor.is_open and not neighbor.is_flaged:
                        neighbor.temp_open = True
                        self.temp_opened_cells.append(neighbor)

    def close_temp_opened(self):
        for cell in self.temp_opened_cells:
            cell.temp_open = False
        self.temp_opened_cells = []


class Slider(pygame.sprite.Sprite):
    def __init__(self, x, y, width, min_val, max_val, initial_val, label):
        super().__init__()
        self.min_val = min_val
        self.max_val = max_val
        self.value = initial_val
        self.width = width
        self.label = label

        # Создаем изображение для слайдера
        self.image = pygame.Surface((width + 40, 60), pygame.SRCALPHA)

        # Шрифт для подписи
        self.font = pygame.font.SysFont('Arial', 28)

        # Позиция
        self.rect = self.image.get_rect(topleft=(x, y))
        self.knob_x = int((initial_val - min_val) / (max_val - min_val) * width)

        # Цвета
        self.bg_color = (200, 200, 200)
        self.active_color = (70, 130, 180)
        self.knob_color = (70, 130, 180)
        self.text_color = (50, 50, 50)

        self.update_slider()

    def update_slider(self):
        self.image.fill((0, 0, 0, 0))  # Прозрачный фон

        # Отрисовка текста
        label_text = self.font.render(f"{self.label}: {self.value}", True, self.text_color)
        self.image.blit(label_text, (0, 0))

        # Отрисовка линии слайдера
        pygame.draw.rect(self.image, self.bg_color, (0, 30, self.width, 10), border_radius=5)

        # Отрисовка ограничения (35% для мин)
        if self.label == "Количество мин":
            max_pos = int(self.width * 0.35)
            pygame.draw.rect(self.image, (180, 180, 180), (max_pos, 30, self.width - max_pos, 10), border_radius=5)
            self.knob_x = min(self.knob_x, max_pos)

        # Отрисовка круга-ползунка
        pygame.draw.circle(self.image, self.knob_color, (self.knob_x, 35), 15)

    def set_value(self, value):
        self.value = max(self.min_val, min(value, self.max_val))
        self.knob_x = int((self.value - self.min_val) / (self.max_val - self.min_val) * self.width)
        self.update_slider()

    def move_knob(self, pos):
        relative_x = pos[0] - self.rect.x
        self.knob_x = max(0, min(relative_x, self.width))

        # Для мин ограничиваем 35% от площади
        if self.label == "Количество мин":
            max_pos = int(self.width * 0.35)
            self.knob_x = min(self.knob_x, max_pos)

        self.value = int(self.min_val + (self.knob_x / self.width) * (self.max_val - self.min_val))
        self.update_slider()


class DifficultyButton(pygame.sprite.Sprite):
    def __init__(self, x, y, width, height, text, is_active=False):
        super().__init__()
        self.text = text
        self.is_active = is_active
        self.width = width
        self.height = height

        self.image = pygame.Surface((width, height), pygame.SRCALPHA)
        self.rect = self.image.get_rect(topleft=(x, y))
        self.font = pygame.font.SysFont('Arial', 32)

        self.update_button()

    def update_button(self):
        self.image.fill((0, 0, 0, 0))

        # Цвет кнопки
        color = (70, 130, 180) if self.is_active else (220, 220, 220)
        border_color = (50, 100, 150) if self.is_active else (180, 180, 180)

        pygame.draw.rect(self.image, color, (0, 0, self.width, self.height), border_radius=10)
        pygame.draw.rect(self.image, border_color, (0, 0, self.width, self.height), 2, border_radius=10)

        text = self.font.render(self.text, True, (50, 50, 50))
        self.image.blit(text, (
            self.width // 2 - text.get_width() // 2,
            self.height // 2 - text.get_height() // 2
        ))


class BackButton(pygame.sprite.Sprite):
    def __init__(self, x, y, width, height):
        super().__init__()
        self.width = width
        self.height = height

        self.image = pygame.Surface((width, height), pygame.SRCALPHA)
        self.rect = self.image.get_rect(topleft=(x, y))
        self.font = pygame.font.SysFont('Arial', 32)

        self.update_button()

    def update_button(self):
        self.image.fill((0, 0, 0, 0))

        pygame.draw.rect(self.image, (220, 220, 220), (0, 0, self.width, self.height), border_radius=10)
        pygame.draw.rect(self.image, (180, 180, 180), (0, 0, self.width, self.height), 2, border_radius=10)

        text = self.font.render("НАЗАД", True, (50, 50, 50))
        self.image.blit(text, (
            self.width // 2 - text.get_width() // 2,
            self.height // 2 - text.get_height() // 2
        ))


class Timer:
    def __init__(self):
        self.start_time = None
        self.elapsed_time = 0
        self.is_running = False

    def start(self):
        if not self.is_running:
            self.start_time = time.time()
            self.is_running = True

    def stop(self):
        if self.is_running:
            self.elapsed_time = self.get_elapsed_time()
            self.is_running = False

    def get_elapsed_time(self):
        if self.is_running:
            return self.elapsed_time + (time.time() - self.start_time)
        else:
            return self.elapsed_time

    def reset(self):
        self.start_time = None
        self.elapsed_time = 0
        self.is_running = False

    def format_time(self, seconds):
        minutes = int(seconds // 60)
        seconds = int(seconds % 60)
        return f"{minutes:02d}:{seconds:02d}"