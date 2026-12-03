import json
import random
import pygame
from bonus import Bonus
from enemy import Enemy
from platform import Platform
from player import Player
from settings import (
    BLACK,
    BUTTON_COLOR,
    BUTTON_HOVER,
    DATA_FILE,
    FPS,
    GAME_TITLE,
    GOLD,
    ICE_BLUE,
    IMAGES_DIR,
    LEVEL_STEP_SCORE,
    MAX_HP,
    MAX_PLATFORMS,
    PANEL_BG,
    PLATFORM_GAP_MAX,
    PLATFORM_GAP_MIN,
    PLATFORM_W,
    POINTS_PER_SCROLL,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    SCROLL_THRESH,
    SOUNDS_DIR,
    STAR_BONUS_POINTS,
    STATE_GAME_OVER,
    STATE_MENU,
    STATE_PAUSED,
    STATE_PLAYING,
    STATE_RULES,
    WHITE,
)


class Game:
    def __init__(self) -> None:
        pygame.init()
        pygame.mixer.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(GAME_TITLE)
        self.clock = pygame.time.Clock()
        self.running = True
        self.font_title = pygame.font.SysFont("arial", 34, bold=True)
        self.font_large = pygame.font.SysFont("arial", 26, bold=True)
        self.font_medium = pygame.font.SysFont("arial", 19, bold=True)
        self.font_small = pygame.font.SysFont("arial", 15)

        self.bg_image = pygame.image.load(IMAGES_DIR / "bg.png").convert()
        self._load_sounds()

        self.state = STATE_MENU
        self.high_score = self._load_high_score()
        self.score = 0
        self.level = 1
        self.bg_scroll = 0
        self.fade_counter = 0

        self.player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 130)
        self.platforms = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.projectiles = pygame.sprite.Group()
        self.bonuses = pygame.sprite.Group()

        self.btn_play = pygame.Rect(SCREEN_WIDTH // 2 - 95, 260, 190, 46)
        self.btn_rules = pygame.Rect(SCREEN_WIDTH // 2 - 95, 322, 190, 46)
        self.btn_quit = pygame.Rect(SCREEN_WIDTH // 2 - 95, 384, 190, 46)
        self.btn_back = pygame.Rect(SCREEN_WIDTH // 2 - 85, 490, 170, 42)

        self._start_music()

    def _safe_sound(self, filename: str) -> pygame.mixer.Sound | None:
        path = SOUNDS_DIR / filename
        if path.exists() and path.stat().st_size > 44:
            try:
                return pygame.mixer.Sound(path)
            except pygame.error:
                return None
        return None

    def _play(self, sound: pygame.mixer.Sound | None) -> None:
        if sound is not None:
            sound.play()

    def _load_sounds(self) -> None:
        self.snd_jump = self._safe_sound("jump.wav")
        self.snd_bonus = self._safe_sound("bonus.wav")
        self.snd_drop = self._safe_sound("drop.wav")
        self.snd_hit = self._safe_sound("hit.wav")

    def _start_music(self) -> None:
        bgm_path = SOUNDS_DIR / "bgm.wav"
        if bgm_path.exists() and bgm_path.stat().st_size > 44:
            try:
                pygame.mixer.music.load(bgm_path)
                pygame.mixer.music.set_volume(0.35)
                pygame.mixer.music.play(-1)
            except pygame.error:
                pass

    def _load_high_score(self) -> int:
        if DATA_FILE.exists():
            try:
                data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
                return int(data.get("high_score", 0))
            except (ValueError, OSError):
                return 0
        return 0

    def _save_high_score(self) -> None:
        if self.score > self.high_score:
            self.high_score = self.score
            DATA_FILE.write_text(
                json.dumps({"high_score": self.high_score}, indent=2),
                encoding="utf-8",
            )

    def reset_game(self) -> None:
        self.score = 0
        self.level = 1
        self.bg_scroll = 0
        self.fade_counter = 0

        self.platforms.empty()
        self.enemies.empty()
        self.projectiles.empty()
        self.bonuses.empty()

        self.player.reset(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 130)

        start_plat = Platform(SCREEN_WIDTH // 2 - PLATFORM_W // 2, SCREEN_HEIGHT - 60)
        self.platforms.add(start_plat)

        y = SCREEN_HEIGHT - 135
        while len(self.platforms) < MAX_PLATFORMS:
            x = random.randint(10, SCREEN_WIDTH - PLATFORM_W - 10)
            self.platforms.add(Platform(x, y))
            y -= random.randint(PLATFORM_GAP_MIN, PLATFORM_GAP_MAX)

        self.state = STATE_PLAYING

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if event.type == pygame.KEYDOWN:
                if self.state == STATE_MENU and event.key in (
                    pygame.K_RETURN,
                    pygame.K_SPACE,
                ):
                    self.reset_game()
            elif self.state == STATE_RULES and event.key in (
                pygame.K_ESCAPE,
                pygame.K_SPACE,
            ):
                self.state = STATE_MENU
            elif self.state == STATE_PLAYING and event.key in (
                pygame.K_p,
                pygame.K_ESCAPE,
            ):
                self.state = STATE_PAUSED
            elif self.state == STATE_PAUSED:
                if event.key in (pygame.K_p, pygame.K_ESCAPE):
                    self.state = STATE_PLAYING
                elif event.key == pygame.K_m:
                    self.state = STATE_MENU
            elif self.state == STATE_GAME_OVER and event.key == pygame.K_SPACE:
                self.reset_game()

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.state == STATE_MENU:
                if self.btn_play.collidepoint(event.pos):
                    self.reset_game()
                elif self.btn_rules.collidepoint(event.pos):
                    self.state = STATE_RULES
                elif self.btn_quit.collidepoint(event.pos):
                    self.running = False
            elif self.state == STATE_RULES and self.btn_back.collidepoint(event.pos):
                self.state = STATE_MENU

    def _spawn_entities(self) -> None:
        speed_bonus = max(0, (self.level - 1) // 2)
        moving_chance = min(0.55, 0.12 + (self.level - 1) * 0.08)

        while len(self.platforms) < MAX_PLATFORMS:
            highest_y = min(p.rect.y for p in self.platforms)
            new_y = highest_y - random.randint(PLATFORM_GAP_MIN, PLATFORM_GAP_MAX)
            new_x = random.randint(10, SCREEN_WIDTH - PLATFORM_W - 10)
            is_moving = random.random() < moving_chance

            plat = Platform(new_x, new_y, moving=is_moving, speed_bonus=speed_bonus)
            self.platforms.add(plat)

            if not is_moving and random.random() < 0.18:
                kind = (
                    "heart"
                    if (self.player.hp < MAX_HP and random.random() < 0.35)
                    else "star"
                )
                self.bonuses.add(Bonus(plat.rect.centerx, plat.rect.top, kind))

        max_enemies = min(3, 1 + self.level // 3)
        if len(self.enemies) < max_enemies and random.random() < 0.015 * self.level:
            self.enemies.add(Enemy(random.randint(-90, -35), speed_bonus=speed_bonus))

        def _handle_collisions(self, dy: int) -> int:
            if self.player.velocity_y > 0:
                future_rect = self.player.rect.move(0, dy)
                for plat in self.platforms:
                    if (
                        plat.rect.colliderect(future_rect)
                        and self.player.rect.bottom <= plat.rect.centery + 8
                    ):
                        self.player.rect.bottom = plat.rect.top
                        self.player.jump()
                        self._play(self.snd_jump)
                        return 0

        hit_bonuses = pygame.sprite.spritecollide(self.player, self.bonuses, True)
        for bonus in hit_bonuses:
            self._play(self.snd_bonus)
            if bonus.kind == "star":
                self.score += STAR_BONUS_POINTS
                self.player.jump(super_jump=True)
            elif bonus.kind == "heart":
                self.player.heal()
                self.score += 50

        enemy_hit = pygame.sprite.spritecollideany(self.player, self.enemies)
        snowball_hit = pygame.sprite.spritecollide(self.player, self.projectiles, True)

        if enemy_hit or snowball_hit:
            if self.player.take_damage():
                self._play(self.snd_hit)
            if self.player.hp <= 0:
                self._trigger_game_over()

        return dy

    def _trigger_game_over(self) -> None:
        self._play(self.snd_hit)
        self._save_high_score()
        self.state = STATE_GAME_OVER

    def update(self) -> None:
        if self.state == STATE_GAME_OVER:
            if self.fade_counter < SCREEN_WIDTH:
                self.fade_counter += 12
            return

        if self.state != STATE_PLAYING:
            return

        self.player.update()
        dy = int(self.player.velocity_y)
        dy = self._handle_collisions(dy)

        scroll = 0
        if self.player.rect.top <= SCROLL_THRESH and dy < 0:
            scroll = -dy
        else:
            self.player.rect.y += dy
        if scroll > 0:
            self.score += scroll * POINTS_PER_SCROLL
            self.level = 1 + self.score // LEVEL_STEP_SCORE
            self.bg_scroll = (self.bg_scroll + scroll * 0.4) % SCREEN_HEIGHT

            extra_snowball_speed = max(0, (self.level - 1) // 2)
            self.platforms.update(scroll)
            self.bonuses.update(scroll)
            self.projectiles.update(scroll)
            self.enemies.update(
                scroll, self.projectiles, extra_snowball_speed, self.snd_drop
            )

            self._spawn_entities()

            if self.player.rect.top > SCREEN_HEIGHT:
                self._trigger_game_over()

    def _draw_scrolling_bg(self) -> None:
        y_offset = int(self.bg_scroll)
        self.screen.blit(self.bg_image, (0, y_offset))
        self.screen.blit(self.bg_image, (0, y_offset - SCREEN_HEIGHT))

    def _draw_text_centered(self, text, font, color, y) -> None:
        surf = font.render(text, True, color)
        self.screen.blit(surf, surf.get_rect(center=(SCREEN_WIDTH // 2, y)))

    def _draw_button(self, rect: pygame.Rect, label: str) -> None:
        color = (
            BUTTON_HOVER if rect.collidepoint(pygame.mouse.get_pos()) else BUTTON_COLOR
        )
        pygame.draw.rect(self.screen, color, rect, border_radius=10)
        txt = self.font_medium.render(label, True, WHITE)
        self.screen.blit(txt, txt.get_rect(center=rect.center))

    def _draw_menu(self) -> None:
        self._draw_scrolling_bg()
        self.player.draw(self.screen)
        self._draw_text_centered("SNOOPY WINTER JUMP", self.font_large, GOLD, 130)
        self._draw_text_centered(
            f"BEST: {self.high_score}", self.font_medium, ICE_BLUE, 185
        )
        self._draw_button(self.btn_play, "ИГРАТЬ")
        self._draw_button(self.btn_rules, "ПРАВИЛА")
        self._draw_button(self.btn_quit, "ВЫХОД")

    def _draw_rules(self) -> None:
        self._draw_scrolling_bg()
        self._draw_text_centered(
            "A / D или ← / → — движение", self.font_small, WHITE, 180
        )
        self._draw_text_centered("P / ESC — пауза", self.font_small, WHITE, 220)
        self._draw_text_centered(
            "Уворачивайся от птиц и снежков!", self.font_small, GOLD, 260
        )
        self._draw_button(self.btn_back, "НАЗАД")

    def _draw_playing(self) -> None:
        self._draw_scrolling_bg()
        self.platforms.draw(self.screen)
        self.bonuses.draw(self.screen)
        self.enemies.draw(self.screen)
        self.projectiles.draw(self.screen)
        self.player.draw(self.screen)
        hud = f"SCORE: {self.score}  |  LVL: {self.level}  |  HP: {self.player.hp}"
        self.screen.blit(self.font_small.render(hud, True, WHITE), (15, 10))

    def _draw_paused(self) -> None:
        self._draw_playing()
        self._draw_text_centered("ПАУЗА (P / ESC)", self.font_large, GOLD, 260)

    def _draw_game_over(self) -> None:
        self._draw_playing()
        self.screen.fill(BLACK)
        self._draw_text_centered("GAME OVER!", self.font_title, BUTTON_COLOR, 200)
        self._draw_text_centered(
            f"SCORE: {self.score}  |  BEST: {self.high_score}",
            self.font_medium,
            WHITE,
            265,
        )
        self._draw_text_centered(
            "SPACE — ИГРАТЬ СНОВА", self.font_medium, ICE_BLUE, 340
        )

    def draw(self) -> None:
        screens = {
            STATE_MENU: self._draw_menu,
            STATE_RULES: self._draw_rules,
            STATE_PLAYING: self._draw_playing,
            STATE_PAUSED: self._draw_paused,
            STATE_GAME_OVER: self._draw_game_over,
        }

        screens[self.state]()
        pygame.display.flip()

    def run(self) -> None:
        while self.running:
            self.clock.tick(FPS)
            self.handle_events()
            self.update()
            self.draw()
            pygame.quit()
