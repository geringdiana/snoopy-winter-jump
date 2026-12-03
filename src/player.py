import pygame
from settings import (
    GRAVITY,
    IMAGES_DIR,
    INVULNERABLE_FRAMES,
    JUMP_STRENGTH,
    MAX_HP,
    PLAYER_HITBOX_H,
    PLAYER_HITBOX_W,
    PLAYER_SPEED,
    PLAYER_SPRITE_SIZE,
    SCREEN_WIDTH,
    SUPER_JUMP_STRENGTH,
)


class Player(pygame.sprite.Sprite):
    def __init__(self, x: int, y: int) -> None:
        super().__init__()
        raw_image = pygame.image.load(IMAGES_DIR / "snoopy.png").convert_alpha()
        self.base_image = pygame.transform.scale(
            raw_image, (PLAYER_SPRITE_SIZE, PLAYER_SPRITE_SIZE)
        )
        self.image = self.base_image.copy()
        self.rect = pygame.Rect(0, 0, PLAYER_HITBOX_W, PLAYER_HITBOX_H)
        self.rect.center = (x, y)
        self.velocity_y: float = 0.0
        self.facing_right: bool = True
        self.hp: int = MAX_HP
        self.invulnerable_timer: int = 0

    def reset(self, x: int, y: int) -> None:
        self.rect.center = (x, y)
        self.velocity_y = 0.0
        self.facing_right = True
        self.hp = MAX_HP
        self.invulnerable_timer = 0

    def handle_input(self) -> None:
        keys = pygame.key.get_pressed()
        dx = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx = -PLAYER_SPEED
            self.facing_right = False
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx = PLAYER_SPEED
            self.facing_right = True

        self.rect.x += dx

        if self.rect.right < 0:
            self.rect.left = SCREEN_WIDTH
        elif self.rect.left > SCREEN_WIDTH:
            self.rect.right = 0

    def jump(self, super_jump: bool = False) -> None:
        self.velocity_y = SUPER_JUMP_STRENGTH if super_jump else JUMP_STRENGTH

    def take_damage(self) -> bool:
        if self.invulnerable_timer > 0:
            return False
        self.hp = max(0, self.hp - 1)
        self.invulnerable_timer = INVULNERABLE_FRAMES
        return True

    def heal(self) -> None:
        self.hp = min(MAX_HP, self.hp + 1)

    def update(self) -> None:
        self.handle_input()
        self.velocity_y += GRAVITY
        if self.invulnerable_timer > 0:
            self.invulnerable_timer -= 1

        flipped = pygame.transform.flip(self.base_image, not self.facing_right, False)
        if self.invulnerable_timer > 0 and (self.invulnerable_timer // 5) % 2 == 0:
            flipped.set_alpha(110)
        self.image = flipped

    def draw(self, surface: pygame.Surface) -> None:
        offset_x = (PLAYER_SPRITE_SIZE - PLAYER_HITBOX_W) // 2
        offset_y = PLAYER_SPRITE_SIZE - PLAYER_HITBOX_H
        surface.blit(self.image, (self.rect.x - offset_x, self.rect.y - offset_y))
