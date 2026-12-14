import random
import pygame

# ---------- Setup ----------
pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Space Shooter")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 36)
big_font = pygame.font.SysFont(None, 80)

# Colours (R, G, B)
BG = (24, 26, 38)
WHITE = (255, 255, 255)
PLAYER_COLOR = (80, 200, 255)
GOLD = (255, 210, 0)
ROCK_COLOR = (150, 155, 170)
RED = (255, 90, 90)

PLAYER_SPEED = 7
BULLET_SPEED = 10
ROCK_SIZE = 40
STARTING_LIVES = 3


def reset_game():
    """Set every game variable back to its starting value."""
    global player, score, lives, bullets, rocks, spawn_timer, shoot_cooldown

    player = pygame.Rect(WIDTH // 2 - 25, HEIGHT - 80, 50, 50)
    score = 0
    lives = STARTING_LIVES
    bullets = []
    rocks = []
    spawn_timer = 0
    shoot_cooldown = 0


def draw_text(text, the_font, color, center_y):
    """Draw text centred horizontally at height center_y."""
    surface = the_font.render(text, True, color)
    screen.blit(surface, surface.get_rect(center=(WIDTH // 2, center_y)))


reset_game()
state = "start"
running = True

# ---------- Game loop ----------
while running:
    # ===== 1. EVENTS =====
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and state in ("start", "game_over"):
                reset_game()
                state = "playing"

    # ===== 2. UPDATE =====
    if state == "playing":
        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            player.x -= PLAYER_SPEED
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            player.x += PLAYER_SPEED
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            player.y -= PLAYER_SPEED
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            player.y += PLAYER_SPEED

        player.clamp_ip(screen.get_rect())

        # Hold Space to fire, with a short delay between shots.
        if shoot_cooldown > 0:
            shoot_cooldown -= 1
        if keys[pygame.K_SPACE] and shoot_cooldown == 0:
            bullets.append(
                pygame.Rect(player.centerx - 4, player.top - 16, 8, 16)
            )
            shoot_cooldown = 12

        # Move bullets and remove bullets that leave the screen.
        for bullet in bullets[:]:
            bullet.y -= BULLET_SPEED
            if bullet.bottom < 0:
                bullets.remove(bullet)

        # Spawn rocks. They fall faster as the score grows.
        spawn_timer += 1
        spawn_interval = max(18, 45 - score // 5)
        if spawn_timer >= spawn_interval:
            spawn_timer = 0
            x = random.randint(0, WIDTH - ROCK_SIZE)
            speed = random.randint(3, 5) + score // 10
            rocks.append({
                "rect": pygame.Rect(x, -ROCK_SIZE, ROCK_SIZE, ROCK_SIZE),
                "speed": speed,
            })

        # Move rocks down the screen.
        for rock in rocks[:]:
            rock["rect"].y += rock["speed"]

            # A rock that passes the ship costs one life.
            if rock["rect"].top > HEIGHT:
                rocks.remove(rock)
                lives -= 1
                if lives <= 0:
                    state = "game_over"
                    break

        # Bullet-rock collisions award points.
        if state == "playing":
            for bullet in bullets[:]:
                hit_rock = None
                for rock in rocks:
                    if bullet.colliderect(rock["rect"]):
                        hit_rock = rock
                        break

                if hit_rock is not None:
                    bullets.remove(bullet)
                    rocks.remove(hit_rock)
                    score += 1

        # Rock-ship collisions cost a life.
        if state == "playing":
            for rock in rocks[:]:
                if player.colliderect(rock["rect"]):
                    rocks.remove(rock)
                    lives -= 1
                    if lives <= 0:
                        state = "game_over"
                        break

    # ===== 3. DRAW =====
    screen.fill(BG)

    if state == "start":
        draw_text("SPACE SHOOTER", big_font, GOLD, 220)
        draw_text("Move with arrow keys or WASD", font, WHITE, 310)
        draw_text("Hold SPACE to shoot the falling rocks", font, WHITE, 355)
        draw_text("Press SPACE to start", font, WHITE, 420)

    elif state == "playing":
        # Draw the ship, bullets, and rocks.
        pygame.draw.rect(screen, PLAYER_COLOR, player, border_radius=8)

        # Small cockpit detail.
        pygame.draw.rect(
            screen, WHITE,
            (player.centerx - 5, player.y + 8, 10, 16),
            border_radius=4
        )

        for bullet in bullets:
            pygame.draw.rect(screen, GOLD, bullet, border_radius=3)

        for rock in rocks:
            pygame.draw.circle(
                screen, ROCK_COLOR, rock["rect"].center, ROCK_SIZE // 2
            )

        screen.blit(font.render(f"Score: {score}", True, WHITE), (10, 10))
        screen.blit(font.render(f"Lives: {lives}", True, WHITE), (10, 45))

    else:  # game_over
        draw_text("GAME OVER", big_font, RED, 220)
        draw_text(f"Score: {score}", font, WHITE, 310)
        draw_text("Press SPACE to play again", font, WHITE, 365)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()