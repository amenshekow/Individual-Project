import pygame
import os
import sys
size = width, height = 1400, 800
screen = pygame.display.set_mode(size)
def load_image(name, colorkey=None):
    size = width, height = 1400, 800
    screen = pygame.display.set_mode(size)
    fullname = os.path.join('data', name)
    # если файл не существует, то выходим
    if not os.path.isfile(fullname):
        print(f"Файл с изображением '{fullname}' не найден")
        sys.exit()
    image = pygame.image.load(fullname)
    if colorkey is not None:
        image = image.convert()
        if colorkey == -1:
            colorkey = image.get_at((0, 0))
        image.set_colorkey(colorkey)
    else:
        image = image.convert_alpha()
    return image