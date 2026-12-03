import pygame
from settings import IMAGES_DIR, SCREEN_HEIGHT


class Bonus(pygame.sprite.Sprite):
    def __init__(self, x: int, y: int, kind: str) -> None:
        super().__init__()
        self.kind = kind

        img_name = "bonus_star.png" if kind == "star" else "bonus_heart.png"
        self.image = pygame.image.load(IMAGES_DIR / img_name).convert_alpha()
        self.rect = self.image.get_rect(midbottom=(x, y))


def update(self, scroll: int) -> None:
    self.rect.y += scroll
    if self.rect.top > SCREEN_HEIGHT:
        self.kill()
