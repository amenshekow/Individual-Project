import pygame
import os
import sys
from random import randint
from gameclasses import Back, Interactive, Cell, Desk, Slider, BackButton, DifficultyButton, Timer
import json
import time

size = width, height = 1400, 800
screen = pygame.display.set_mode(size)


def menu():
    all_sprites = pygame.sprite.Group()
    btt = pygame.sprite.Group()
    a = Back()
    all_sprites.add(a)
    start = Interactive("play", (width // 2 - 150, 100))
    settings_btn = Interactive("settings", (width // 2 - 150, 299))  # Добавляем кнопку настроек
    btt.add(start)
    btt.add(settings_btn)
    all_sprites.add(start)
    all_sprites.add(settings_btn)
    all_sprites.draw(screen)
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEMOTION:
                btt.update(event)
            if event.type == pygame.MOUSEBUTTONUP:
                if start.text(event):
                    game()
                    running = False
                if settings_btn.text(event):
                    settings()
                    running = False
            screen.fill((0, 0, 0))
            all_sprites.draw(screen)
            pygame.display.flip()
            clock.tick(60)
    sys.exit(0)


def settings():
    # Настройки по умолчанию
    difficulties = {
        "Легкий": {"size": 10, "mines": 10},
        "Средний": {"size": 15, "mines": 40},
        "Профи": {"size": 20, "mines": 80},
        "Пользовательский": {"size": 10, "mines": 10}
    }

    current_diff = "Легкий"
    custom_size = 10
    custom_mines = 10

    # Создаем группу спрайтов
    all_sprites = pygame.sprite.Group()
    buttons_group = pygame.sprite.Group()
    sliders_group = pygame.sprite.Group()

    a = Back()
    all_sprites.add(a)

    # Создаем кнопки сложности
    button_width, button_height = 300, 60
    start_y = 150
    spacing = 15

    difficulty_buttons = {}
    for i, diff in enumerate(difficulties):
        btn = DifficultyButton(
            width // 2 - button_width // 2,
            start_y + i * (button_height + spacing),
            button_width,
            button_height,
            diff,
            diff == current_diff
        )
        difficulty_buttons[diff] = btn
        buttons_group.add(btn)
        all_sprites.add(btn)

    # Создаем слайдеры (изначально скрыты)
    slider_width = 300
    slider_start_x = width // 2 - slider_width // 2
    slider_y = 500

    size_slider = Slider(
        slider_start_x, slider_y, slider_width,
        5, 30, custom_size, "Размер поля"
    )

    mines_slider = Slider(
        slider_start_x, slider_y + 80, slider_width,
        1, 99, custom_mines, "Количество мин"
    )

    sliders_group.add(size_slider)
    sliders_group.add(mines_slider)

    # Показываем слайдеры только для пользовательского режима
    if current_diff == "Пользовательский":
        all_sprites.add(sliders_group)

    # Кнопка "Назад"
    back_button = BackButton(
        width // 2 - button_width // 2,
        height - 100,
        button_width,
        button_height
    )
    all_sprites.add(back_button)

    # Шрифт для заголовка
    title_font = pygame.font.SysFont('Arial', 48, bold=True)

    running = True
    slider_active = None

    while running:
        screen.fill((240, 240, 240))

        # Отрисовка заголовка
        title = title_font.render("НАСТРОЙКИ ИГРЫ", True, (50, 50, 50))
        screen.blit(title, (width // 2 - title.get_width() // 2, 50))

        # Отрисовка всех спрайтов
        all_sprites.draw(screen)

        # Предупреждение о максимальном количестве мин
        if current_diff == "Пользовательский":
            max_mines = int(custom_size * custom_size * 0.35)
            if custom_mines > max_mines * 0.8:
                warn_font = pygame.font.SysFont('Arial', 28)
                warn_text = warn_font.render(
                    f"Максимум {max_mines} мин для поля {custom_size}x{custom_size}",
                    True, (220, 60, 60)
                )
                screen.blit(warn_text, (
                    width // 2 - warn_text.get_width() // 2,
                    slider_y + 160
                ))

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN:
                # Проверка нажатия на кнопки сложности
                for diff, btn in difficulty_buttons.items():
                    if btn.rect.collidepoint(event.pos):
                        current_diff = diff
                        # Обновляем состояние всех кнопок
                        for d, b in difficulty_buttons.items():
                            b.is_active = (d == diff)
                            b.update_button()

                        # Для стандартных уровней устанавливаем значения
                        if diff != "Пользовательский":
                            custom_size = difficulties[diff]["size"]
                            custom_mines = difficulties[diff]["mines"]
                            size_slider.set_value(custom_size)
                            mines_slider.set_value(custom_mines)

                        # Показываем/скрываем слайдеры
                        if diff == "Пользовательский":
                            all_sprites.add(sliders_group)
                        else:
                            all_sprites.remove(sliders_group)

                # Проверка нажатия на слайдеры
                if current_diff == "Пользовательский":
                    for slider in sliders_group:
                        if (slider.rect.x <= event.pos[0] <= slider.rect.x + slider.width and
                                slider.rect.y + 20 <= event.pos[1] <= slider.rect.y + 50):
                            slider_active = slider
                            slider.move_knob(event.pos)

                            # Обновляем значения
                            if slider == size_slider:
                                custom_size = slider.value
                                # Обновляем максимальное количество мин
                                max_mines = int(custom_size * custom_size * 0.35)
                                if custom_mines > max_mines:
                                    custom_mines = max_mines
                                    mines_slider.set_value(custom_mines)
                            else:
                                custom_mines = slider.value

                # Проверка нажатия на кнопку "Назад"
                if back_button.rect.collidepoint(event.pos):
                    # Сохраняем настройки и возвращаемся
                    if current_diff == "Пользовательский":
                        difficulties["Пользовательский"]["size"] = custom_size
                        difficulties["Пользовательский"]["mines"] = custom_mines
                    data = {
                        "field": difficulties[current_diff]["size"],
                        "mines": difficulties[current_diff]["mines"]
                    }
                    # Запись в файл
                    with open('game_data.json', 'w', encoding='utf-8') as file:
                        json.dump(data, file, ensure_ascii=False, indent=4)
                    menu()
                    exit(0)

            if event.type == pygame.MOUSEBUTTONUP:
                slider_active = None

            if event.type == pygame.MOUSEMOTION and slider_active:
                slider_active.move_knob(event.pos)

                # Обновляем значения
                if slider_active == size_slider:
                    custom_size = slider_active.value
                    # Обновляем максимальное количество мин
                    max_mines = int(custom_size * custom_size * 0.35)
                    if custom_mines > max_mines:
                        custom_mines = max_mines
                        mines_slider.set_value(custom_mines)
                else:
                    custom_mines = slider_active.value
    sys.exit(0)

def game():
    global desk
    with open("game_data.json", "r", encoding="utf-8") as file:
        loaded_data = json.load(file)
    x = loaded_data["field"]
    y = loaded_data["field"]
    mine = loaded_data["mines"]
    all_sprites = pygame.sprite.Group()
    cells = pygame.sprite.Group()
    a = Back()
    game_timer = Timer()
    # Шрифт для отображения таймера
    timer_font = pygame.font.SysFont('Arial', 36, bold=True)
    all_sprites.add(a)
    desk = Desk(x, y)
    desk.make()
    desk.upd(all_sprites)
    desk.upd((cells))
    all_sprites.draw(screen)
    running = True
    first = True
    while running:
        current_time = game_timer.get_elapsed_time()
        time_text = timer_font.render(f"Время: {game_timer.format_time(current_time)}", True, (0, 0, 0))
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEBUTTONUP:
                if event.button == pygame.BUTTON_RIGHT:
                    desk.close_temp_opened()
                if event.button == pygame.BUTTON_LEFT:
                    pos = list(event.pos)
                    if x >= 10:
                        pos[0] = (pos[0] - 400) // (700 // x)
                        pos[1] = (pos[1] - 30) // (700 // x)
                    else:
                        pos[0] = (pos[0] - (400 + (700 - 70 * x) // 2)) // 70
                        pos[1] = (pos[1] - (30 + (700 - 70 * x) // 2)) // 70
                    cell = desk.get(pos[1], pos[0])
                    if cell == 0:
                        continue

                    # Если клетка уже открыта и на ней цифра
                    if cell.is_open and 0 < cell.nearby <= 8:
                        flags_around = desk.count_flags_around(pos[1], pos[0])
                        # Если флагов столько же, сколько мин вокруг
                        if flags_around == cell.nearby:
                            # Открываем все соседние нефлаггированные клетки
                            for i in [-1, 0, 1]:
                                for j in [-1, 0, 1]:
                                    if i == 0 and j == 0:
                                        continue  # Пропускаем саму клетку
                                    nr, nc = pos[1] + i, pos[0] + j
                                    if 0 <= nr < desk.y and 0 <= nc < desk.x:
                                        neighbor = desk.get(nr, nc)
                                        if not neighbor.is_flaged and not neighbor.is_open:
                                            desk.open(nr, nc)
                    elif not cell.is_open:  # Обычное открытие клетки
                        if first:
                            desk.start(mine, pos[1], pos[0])
                            first = False
                            game_timer.start()
                        desk.open(pos[1], pos[0])

            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == pygame.BUTTON_RIGHT:
                    pos = list(event.pos)
                    if x>=10:
                        pos[0] = (pos[0] - 400) // (700 // x)
                        pos[1] = (pos[1] - 30) // (700 // x)
                    else:
                        pos[0] = (pos[0] - (400 + (700 - 70 * x)//2)) // 70
                        pos[1] = (pos[1] - (30 + (700 - 70 * x)//2)) // 70
                    if 0 <= pos[1] < desk.y and 0 <= pos[0] < desk.x:
                        cell = desk.get(pos[1], pos[0])
                        if cell.is_open and 0 < cell.nearby <= 8:
                            desk.temp_open_around(pos[1], pos[0])
                        else:
                            desk.flagged(pos[1], pos[0])

            if event.type == pygame.MOUSEBUTTONUP:
                if event.button == pygame.BUTTON_RIGHT:
                    desk.close_temp_opened()

                # Убрать обработку MOUSEMOTION, так как она вызывает проблемы
                # Вместо этого добавить проверку в основном цикле

                # Добавить проверку зажатия ПКМ вне цикла событий
            if pygame.mouse.get_pressed()[2]:  # Если ПКМ зажата
                pos = pygame.mouse.get_pos()
                pos = list(pos)
                if x >= 10:
                    pos[0] = (pos[0] - 400) // (700 // x)
                    pos[1] = (pos[1] - 30) // (700 // x)
                else:
                    pos[0] = (pos[0] - (400 + (700 - 70 * x) // 2)) // 70
                    pos[1] = (pos[1] - (30 + (700 - 70 * x) // 2)) // 70
                if 0 <= pos[1] < desk.y and 0 <= pos[0] < desk.x:
                    cell = desk.get(pos[1], pos[0])
                    if cell.is_open and 0 < cell.nearby <= 8:
                        desk.temp_open_around(pos[1], pos[0])
                    else:
                        desk.close_temp_opened()
                else:
                    desk.close_temp_opened()

            if desk.lose:
                game_timer.stop()
                lose(game_timer.format_time(current_time))
            if desk.for_win == 0:
                game_timer.stop()
                victory(game_timer.format_time(current_time))


        all_sprites.draw(screen)
        all_sprites.update()
        screen.blit(time_text, (width - time_text.get_width() - 20, 20))
        pygame.display.flip()
    sys.exit(0)


def victory(final_time):
    all_sprites = pygame.sprite.Group()
    btt = pygame.sprite.Group()
    a = Back()
    all_sprites.add(a)
    new_game = Interactive("new_game", (width // 2 - 200, 200))
    menuu = Interactive("menu", (width // 2 - 200, 400))
    btt.add(new_game)
    btt.add(menuu)
    all_sprites.add(new_game)
    all_sprites.add(menuu)

    # Шрифт для отображения времени победы
    time_font = pygame.font.SysFont('Arial', 48, bold=True)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEMOTION:
                btt.update(event)
            if event.type == pygame.MOUSEBUTTONUP:
                if menuu.text(event):
                    menu()
                    running = False
                if new_game.text(event):
                    game()
                    running = False

        screen.fill((240, 240, 240))
        all_sprites.draw(screen)

        # Отображаем время победы
        victory_text = time_font.render(f"Победа! Время: {final_time}", True, (0, 0, 0))
        screen.blit(victory_text, (width // 2 - victory_text.get_width() // 2, 100))

        pygame.display.flip()
        clock.tick(60)
    sys.exit(0)


def lose(final_time):
    all_sprites = pygame.sprite.Group()
    btt = pygame.sprite.Group()
    a = Back()
    all_sprites.add(a)
    new_game = Interactive("new_game", (width // 2 - 200, 200))
    menuu = Interactive("menu", (width // 2 - 200, 400))
    btt.add(new_game)
    btt.add(menuu)
    all_sprites.add(new_game)
    all_sprites.add(menuu)

    # Шрифт для отображения времени поражения
    time_font = pygame.font.SysFont('Arial', 48, bold=True)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEMOTION:
                btt.update(event)
            if event.type == pygame.MOUSEBUTTONUP:
                if menuu.text(event):
                    menu()
                    running = False
                if new_game.text(event):
                    game()
                    running = False

        screen.fill((240, 240, 240))
        all_sprites.draw(screen)

        # Отображаем время поражения
        lose_text = time_font.render(f"Поражение! Время: {final_time}", True, (0, 0, 0))
        screen.blit(lose_text, (width // 2 - lose_text.get_width() // 2, 100))

        pygame.display.flip()
        clock.tick(60)
    sys.exit(0)




if __name__ == '__main__':
    pygame.init()
    running = True
    MYEVENTTYPE = pygame.USEREVENT + 1
    pygame.time.set_timer(MYEVENTTYPE, 2000)
    clock = pygame.time.Clock()
    menu()