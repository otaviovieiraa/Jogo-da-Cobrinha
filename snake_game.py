import sys
import random
import pygame

# ======================
#  Funções para Recorde
# ======================

def load_best_score():
    try:
        with open("record.txt", "r") as f:
            return int(f.read().strip())
    except:
        return 0

def save_best_score(score):
    with open("record.txt", "w") as f:
        f.write(str(score))


# ======================
# Configurações do Jogo
# ======================

CELL_SIZE = 25
GRID_WIDTH = 24
GRID_HEIGHT = 24
MARGIN = 60

WINDOW_WIDTH = CELL_SIZE * GRID_WIDTH
WINDOW_HEIGHT = CELL_SIZE * GRID_HEIGHT + MARGIN

FPS_BASE = 10
SPEED_STEP_EVERY = 5
SPEED_STEP = 1

# Cores
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (40, 40, 40)
GREEN = (0, 200, 0)
DARKGREEN = (0, 160, 0)
RED = (220, 40, 40)
ORANGE = (255, 165, 0)
BLUE = (70, 120, 255)

# Direções
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)


# ======================
# Classe Snake
# ======================

class Snake:
    def __init__(self):
        self.reset()

    def reset(self):
        cx, cy = GRID_WIDTH // 2, GRID_HEIGHT // 2
        self.body = [(cx, cy), (cx-1, cy), (cx-2, cy)]
        self.direction = RIGHT
        self.grow = False
        self.alive = True

    def set_direction(self, new_dir):
        if (new_dir[0] == -self.direction[0] and new_dir[1] == -self.direction[1]):
            return
        self.direction = new_dir

    def update(self):
        if not self.alive:
            return

        head_x, head_y = self.body[0]
        dx, dy = self.direction
        new_head = (head_x + dx, head_y + dy)

        # Colisão com parede
        if not (0 <= new_head[0] < GRID_WIDTH and 0 <= new_head[1] < GRID_HEIGHT):
            self.alive = False
            return

        # Colisão com o corpo
        if new_head in self.body:
            self.alive = False
            return

        self.body.insert(0, new_head)

        if self.grow:
            self.grow = False
        else:
            self.body.pop()


# ======================
# Classe Food
# ======================

class Food:
    def __init__(self, snake_body):
        self.position = self.random_position(snake_body)

    def random_position(self, snake_body):
        empty = [(x, y) for x in range(GRID_WIDTH) for y in range(GRID_HEIGHT) if (x, y) not in snake_body]
        return random.choice(empty) if empty else None

    def respawn(self, snake_body):
        self.position = self.random_position(snake_body)


# ======================
# Funções de Desenho
# ======================

def draw_grid(surface):
    for x in range(GRID_WIDTH + 1):
        pygame.draw.line(surface, (55,55,55), (x * CELL_SIZE, 0), (x * CELL_SIZE, GRID_HEIGHT * CELL_SIZE), 1)
    for y in range(GRID_HEIGHT + 1):
        pygame.draw.line(surface, (55,55,55), (0, y * CELL_SIZE), (GRID_WIDTH * CELL_SIZE, y * CELL_SIZE), 1)

def draw_snake(surface, snake):
    for i, (x, y) in enumerate(snake.body):
        rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        color = DARKGREEN if i == 0 else GREEN
        pygame.draw.rect(surface, color, rect, border_radius=6)
        pygame.draw.rect(surface, (20, 70, 20), rect, width=2, border_radius=6)

def draw_food(surface, food):
    if food.position is None:
        return
    x, y = food.position
    rect = pygame.Rect(x * CELL_SIZE + 3, y * CELL_SIZE + 3, CELL_SIZE - 6, CELL_SIZE - 6)
    pygame.draw.rect(surface, ORANGE, rect, border_radius=6)

def draw_header(surface, font, score, best, paused):
    pygame.draw.rect(surface, BLACK, (0, GRID_HEIGHT * CELL_SIZE, WINDOW_WIDTH, MARGIN))
    label = font.render(f"Score: {score}   Best: {best}", True, WHITE)
    surface.blit(label, (10, GRID_HEIGHT * CELL_SIZE + 15))

    hint = font.render("Arrows/WASD: mover  |  P: Pausar  |  R: Reiniciar  |  ESC: Sair", True, WHITE)
    surface.blit(hint, (10, GRID_HEIGHT * CELL_SIZE + 35))

    if paused:
        ptxt = font.render("PAUSADO", True, BLUE)
        rect = ptxt.get_rect(center=(WINDOW_WIDTH - 90, GRID_HEIGHT * CELL_SIZE + MARGIN // 2 + 4))
        surface.blit(ptxt, rect)


# ======================
# Função Principal
# ======================

def main():
    pygame.init()
    pygame.display.set_caption("Snake - Pygame")
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    clock = pygame.time.Clock()

    ui_font = pygame.font.SysFont("consolas", 18)
    big_font = pygame.font.SysFont("consolas", 48, bold=True)
    mid_font = pygame.font.SysFont("consolas", 24, bold=True)

    snake = Snake()
    food = Food(snake.body)
    score = 0

    best = load_best_score()  # <<< CARREGA RECORDES

    paused = False

    def restart():
        nonlocal snake, food, score, paused
        snake = Snake()
        food = Food(snake.body)
        score = 0
        paused = False

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_q):
                    running = False
                elif event.key in (pygame.K_UP, pygame.K_w):
                    snake.set_direction(UP)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    snake.set_direction(DOWN)
                elif event.key in (pygame.K_LEFT, pygame.K_a):
                    snake.set_direction(LEFT)
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    snake.set_direction(RIGHT)
                elif event.key == pygame.K_p:
                    paused = not paused
                elif event.key == pygame.K_r:
                    restart()

        if not paused and snake.alive:
            snake.update()

            if snake.body[0] == food.position:
                snake.grow = True
                score += 1
                food.respawn(snake.body)

        screen.fill(GRAY)
        play_surface = pygame.Surface((GRID_WIDTH * CELL_SIZE, GRID_HEIGHT * CELL_SIZE))
        play_surface.fill((25, 25, 25))
        draw_grid(play_surface)
        draw_food(play_surface, food)
        draw_snake(play_surface, snake)

        screen.blit(play_surface, (0, 0))
        draw_header(screen, ui_font, score, best, paused)

        # =====================
        # Tela de Game Over
        # =====================
        if not snake.alive:
            best = max(best, score)
            save_best_score(best)  # <<< SALVA O RECORDISTA

            overlay = pygame.Surface((WINDOW_WIDTH, GRID_HEIGHT * CELL_SIZE), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 160))
            screen.blit(overlay, (0, 0))

            text = big_font.render("Game Over", True, RED)
            text_rect = text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 80))
            screen.blit(text, text_rect)

            sc = mid_font.render(f"Pontuação: {score}   Melhor: {best}", True, WHITE)
            sc_rect = sc.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 35))
            screen.blit(sc, sc_rect)

            tip = ui_font.render("Pressione R para reiniciar ou ESC para sair", True, WHITE)
            tip_rect = tip.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 5))
            screen.blit(tip, tip_rect)

        fps = FPS_BASE + (score // SPEED_STEP_EVERY) * SPEED_STEP
        clock.tick(fps)
        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("Erro:", e)
        pygame.quit()
        sys.exit(1)



# Esse código é uma implementação do jogo Snake usando a biblioteca Pygame.

#Primeiro eu defino as configurações básicas, como o tamanho da grade, as cores e as direções do movimento.

#Depois criei duas classes principais: a classe Snake, que controla o corpo da cobra, a direção dela, o movimento e as colisões; e a classe Food, que gera a comida sempre em um espaço vazio do mapa.

#O jogo funciona dentro de um loop principal, onde eu verifico as teclas pressionadas, atualizo a posição da cobra, aumento a pontuação quando ela come a comida e também trato quando o jogo acaba.

#Nessa parte também desenho tudo na tela: a grade, a cobra, a comida e o cabeçalho que mostra a pontuação.

#Além disso, o jogo tem funções de pausa, reiniciar e o aumento automático de velocidade conforme o score.

#No final, quando a cobra morre, aparece a tela de ‘Game Over’ com a opção de reiniciar.

#No geral, o código organiza o jogo em classes e funções para manter tudo estruturado e fácil de entender.