'''
Created on Oct 14, 2025

@author: akshi
'''
import pygame
import sys
import random

pygame.init()

WIDTH, HEIGHT = 800, 400
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Colorful Block Runner")

CLOCK = pygame.time.Clock()
FONT = pygame.font.SysFont("Comic Sans MS", 28)

GRAVITY = 0.8
JUMP_STRENGTH = -15
HIGH_SCORE = 0
GROUND_HEIGHT = HEIGHT - 50

def choose_color():
    options = {
        pygame.K_r: (255, 0, 0),
        pygame.K_g: (0, 255, 0),
        pygame.K_b: (0, 0, 255),
        pygame.K_u: (255, 223, 0)
    }
    prompt = [
        "Choose your block color:",
        "Press R = Red",
        "Press G = Green",
        "Press B = Blue",
        "Press U = Yellow (default)"
    ]
    while True:
        SCREEN.fill((30, 30, 40))
        for i, line in enumerate(prompt):
            txt = FONT.render(line, True, (230, 230, 230))
            SCREEN.blit(txt, (WIDTH // 2 - txt.get_width() // 2, 120 + i * 40))
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                return options.get(event.key, (255, 223, 0))

class Player:
    def __init__(self, color):
        self.size = 50
        self.color = color
        self.rect = pygame.Rect(100, GROUND_HEIGHT - self.size, self.size, self.size)
        self.vel_y = 0
        self.score = 0
        self.jump_count = 0

    def update(self, obstacles, coins):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_SPACE] or keys[pygame.K_UP]:
            self.jump()
        self.vel_y += GRAVITY
        self.rect.y += self.vel_y
        if self.rect.bottom >= GROUND_HEIGHT:
            self.rect.bottom = GROUND_HEIGHT
            self.vel_y = 0
            self.jump_count = 0
        for obs in obstacles:
            if obs.colliderect(self.rect):
                return False
        for coin in coins.copy():
            if self.rect.colliderect(coin):
                coins.remove(coin)
                self.score += 1
        return True

    def jump(self):
        if self.jump_count < 2:
            self.vel_y = JUMP_STRENGTH
            self.jump_count += 1

def draw_game_over(score, high_score):
    SCREEN.fill((10, 10, 10))
    big = pygame.font.SysFont("Comic Sans MS", 48)
    game_text = big.render("GAME OVER", True, (255, 80, 80))
    SCREEN.blit(game_text, (WIDTH // 2 - game_text.get_width() // 2, 80))
    score_text = FONT.render(f"Your Score: {score}", True, (240, 240, 240))
    SCREEN.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, 170))
    high_text = FONT.render(f"High Score: {high_score}", True, (240, 240, 240))
    SCREEN.blit(high_text, (WIDTH // 2 - high_text.get_width() // 2, 210))
    play_rect = pygame.Rect(WIDTH // 2 - 110, 260, 220, 50)
    quit_rect = pygame.Rect(WIDTH // 2 - 110, 320, 220, 50)
    pygame.draw.rect(SCREEN, (100, 220, 100), play_rect)
    pygame.draw.rect(SCREEN, (220, 100, 100), quit_rect)
    play_text = FONT.render("Play Again", True, (0, 0, 0))
    quit_text = FONT.render("Quit", True, (0, 0, 0))
    SCREEN.blit(play_text, (play_rect.centerx - play_text.get_width() // 2, play_rect.centery - 12))
    SCREEN.blit(quit_text, (quit_rect.centerx - quit_text.get_width() // 2, quit_rect.centery - 12))
    pygame.display.flip()
    return play_rect, quit_rect

def game_over_screen(score):
    global HIGH_SCORE
    if score > HIGH_SCORE:
        HIGH_SCORE = score
    while True:
        play_rect, quit_rect = draw_game_over(score, HIGH_SCORE)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                x, y = event.pos
                if play_rect.collidepoint(x, y):
                    return
                if quit_rect.collidepoint(x, y):
                    pygame.quit()
                    sys.exit()

def main():
    block_color = choose_color()
    player = Player(block_color)
    obstacles = []
    coins = []
    speed = 6
    spawn_timer = 0
    coin_timer = 0
    running = True
    while running:
        CLOCK.tick(60)
        SCREEN.fill((135, 206, 235))
        pygame.draw.rect(SCREEN, (50, 205, 50), (0, GROUND_HEIGHT, WIDTH, HEIGHT - GROUND_HEIGHT))
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
        spawn_timer += 1
        coin_timer += 1
        if spawn_timer > 90:
            obs_height = random.randint(30, 70)
            obstacles.append(pygame.Rect(WIDTH, GROUND_HEIGHT - obs_height, 30, obs_height))
            spawn_timer = 0
        if coin_timer > 60:
            coins.append(pygame.Rect(WIDTH, random.randint(50, GROUND_HEIGHT - 30), 20, 20))
            coin_timer = 0
        for obs in obstacles:
            obs.x -= speed
        obstacles = [o for o in obstacles if o.right > 0]
        for coin in coins:
            coin.x -= speed
        coins = [c for c in coins if c.right > 0]
        alive = player.update(obstacles, coins)
        if not alive:
            game_over_screen(player.score)
            return main()
        for obs in obstacles:
            pygame.draw.rect(SCREEN, (200, 40, 40), obs)
        for coin in coins:
            pygame.draw.rect(SCREEN, (255, 215, 0), coin)
        pygame.draw.rect(SCREEN, player.color, player.rect)
        eye_color = (0, 0, 0)
        pygame.draw.circle(SCREEN, eye_color, (player.rect.left + 15, player.rect.top + 18), 4)
        pygame.draw.circle(SCREEN, eye_color, (player.rect.left + 35, player.rect.top + 18), 4)
        pygame.draw.arc(SCREEN, eye_color, (player.rect.left + 12, player.rect.top + 24, 26, 16), 3.14, 0, 2)
        score_text = FONT.render(f"Score: {player.score}", True, (0, 0, 0))
        SCREEN.blit(score_text, (10, 10))
        high_text = FONT.render(f"High Score: {HIGH_SCORE}", True, (0, 0, 0))
        SCREEN.blit(high_text, (10, 40))
        pygame.display.flip()

if __name__ == "__main__":
    main()

