import random
import pygame
from settings import (
    BIRD_ANIM_DELAY,
    BIRD_FRAME_H,
    BIRD_FRAME_W,
    IMAGES_DIR,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    SNOWBALL_COOLDOWN_MS,
    SNOWBALL_SPEED,
)


class Snowball(pygame.sprite.Sprite):
    def init(self, x: int, y: int, extra_speed: int = 0) -> None:
        super().__init__()
        self.image = pygame.image.load(IMAGES_DIR / "snowball.png").convert_alpha()
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = SNOWBALL_SPEED + extra_speed

    def update(self, scroll: int) -> None:
        self.rect.y += self.speed + scroll
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()


class Enemy(pygame.sprite.Sprite):
    def __init__(self, y: int, speed_bonus: int = 0) -> None:
        super().__init__()
        sheet = pygame.image.load(IMAGES_DIR / "bird.png").convert_alpha()
        self.frames = [
            sheet.subsurface((i * BIRD_FRAME_W, 0, BIRD_FRAME_W, BIRD_FRAME_H))
            for i in range(2)
        ]

        self.frame_index = 0
        self.last_anim_time = pygame.time.get_ticks()
        self.direction = random.choice([-1, 1])
        start_x = 10 if self.direction == 1 else SCREEN_WIDTH - BIRD_FRAME_W - 10
        self.speed = 2 + speed_bonus

        self.image = self._get_current_frame()
        self.rect = self.image.get_rect(topleft=(start_x, y))
        self.last_drop_time = pygame.time.get_ticks() - random.randint(0, 1000)


def _get_current_frame(self) -> pygame.Surface:
    frame = self.frames[self.frame_index]
    return pygame.transform.flip(frame, self.direction == 1, False)


def update(
    self,
    scroll: int,
    projectiles_group: pygame.sprite.Group,
    extra_snowball_speed: int,
    drop_sound: pygame.mixer.Sound | None,
) -> None:
    now = pygame.time.get_ticks()
    if now - self.last_anim_time >= BIRD_ANIM_DELAY:
        self.frame_index = (self.frame_index + 1) % len(self.frames)
        self.last_anim_time = now

    self.rect.x += self.direction * self.speed
    if self.rect.left <= 0 or self.rect.right >= SCREEN_WIDTH:
        self.direction *= -1

    self.image = self._get_current_frame()
    self.rect.y += scroll

    if (
        0 < self.rect.top < SCREEN_HEIGHT - 160
        and now - self.last_drop_time >= SNOWBALL_COOLDOWN_MS
    ):
        snowball = Snowball(self.rect.centerx, self.rect.bottom, extra_snowball_speed)
        projectiles_group.add(snowball)
        if drop_sound:
            drop_sound.play()
        self.last_drop_time = now

    if self.rect.top > SCREEN_HEIGHT:
        self.kill()
