import random
import pygame
from settings import IMAGES_DIR, PLATFORM_H, PLATFORM_W, SCREEN_HEIGHT, SCREEN_WIDTH


class Platform(pygame.sprite.Sprite):
    def init(self, x: int, y: int, moving: bool = False, speed_bonus: int = 0) -> None:
        super().init()
        img_name = "platform_moving.png" if moving else "platform.png"
        raw_img = pygame.image.load(IMAGES_DIR / img_name).convert_alpha()
        self.image = pygame.transform.scale(raw_img, (PLATFORM_W, PLATFORM_H))
        self.rect = self.image.get_rect(topleft=(x, y))

        self.moving = moving
        self.direction = random.choice([-1, 1])
        self.speed = random.randint(1, 2) + speed_bonus if moving else 0

    def update(self, scroll: int) -> None:
        if self.moving:
            self.rect.x += self.direction * self.speed
            if self.rect.left <= 0 or self.rect.right >= SCREEN_WIDTH:
                self.direction *= -1

        self.rect.y += scroll
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()
