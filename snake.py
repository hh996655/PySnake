"""
贪吃蛇游戏 - 使用 Pygame 开发

游戏规则：
1. 使用方向键控制蛇的移动
2. 吃到红色食物得分，蛇身变长
3. 不能撞墙或撞到自己身体
4. 不能 180 度反向移动
5. 游戏结束后按空格键重新开始

运行说明：
1. 确保已安装 Python 和 Pygame
   安装命令：pip install pygame
2. 运行此脚本即可开始游戏
"""

import pygame
import random

# 初始化 pygame
pygame.init()

# 游戏窗口设置
WINDOW_WIDTH = 600
WINDOW_HEIGHT = 600
WINDOW = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("贪吃蛇")

# 游戏网格设置
GRID_SIZE = 30
GRID_COLUMNS = WINDOW_WIDTH // GRID_SIZE
GRID_ROWS = WINDOW_HEIGHT // GRID_SIZE

# 颜色定义
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
WHITE = (255, 255, 255)

# 游戏帧率
FPS = 10
CLOCK = pygame.time.Clock()

# 字体设置 - 使用系统默认字体或中文字体
try:
    # 尝试加载系统中文字体
    FONT = pygame.font.SysFont("simhei", 30)  # 黑体
except:
    try:
        FONT = pygame.font.SysFont("kaiti", 30)  # 楷体
    except:
        # 如果没有中文字体，使用默认字体
        FONT = pygame.font.SysFont("freesansbold", 30)


class Snake:
    def __init__(self):
        # 初始化蛇的位置（屏幕中央）
        center_x = GRID_COLUMNS // 2
        center_y = GRID_ROWS // 2
        self.body = [
            pygame.Rect(center_x * GRID_SIZE, center_y * GRID_SIZE, GRID_SIZE, GRID_SIZE),
            pygame.Rect((center_x - 1) * GRID_SIZE, center_y * GRID_SIZE, GRID_SIZE, GRID_SIZE),
            pygame.Rect((center_x - 2) * GRID_SIZE, center_y * GRID_SIZE, GRID_SIZE, GRID_SIZE)
        ]
        # 初始移动方向
        self.direction = pygame.K_RIGHT
        # 记录上一次移动方向，防止 180 度转向
        self.last_direction = pygame.K_RIGHT

    def draw(self):
        """绘制蛇"""
        for segment in self.body:
            pygame.draw.rect(WINDOW, GREEN, segment)

    def move(self):
        """移动蛇"""
        self.last_direction = self.direction

        # 创建新的头部
        head = self.body[0].copy()

        # 根据方向移动头部
        if self.direction == pygame.K_RIGHT:
            head.x += GRID_SIZE
        elif self.direction == pygame.K_LEFT:
            head.x -= GRID_SIZE
        elif self.direction == pygame.K_UP:
            head.y -= GRID_SIZE
        elif self.direction == pygame.K_DOWN:
            head.y += GRID_SIZE

        # 将新头部加入身体，移除尾部（除非吃到食物）
        self.body.insert(0, head)

    def change_direction(self, new_direction):
        """改变移动方向，防止 180 度转向"""
        # 检查是否为 180 度转向
        if (new_direction == pygame.K_RIGHT and self.last_direction == pygame.K_LEFT) or \
           (new_direction == pygame.K_LEFT and self.last_direction == pygame.K_RIGHT) or \
           (new_direction == pygame.K_UP and self.last_direction == pygame.K_DOWN) or \
           (new_direction == pygame.K_DOWN and self.last_direction == pygame.K_UP):
            return
        self.direction = new_direction

    def check_collision(self):
        """检查碰撞（墙壁或自身）"""
        head = self.body[0]

        # 墙壁碰撞
        if head.x < 0 or head.x >= WINDOW_WIDTH or \
           head.y < 0 or head.y >= WINDOW_HEIGHT:
            return True

        # 自身碰撞
        for segment in self.body[1:]:
            if head.colliderect(segment):
                return True

        return False

    def get_head_position(self):
        """获取蛇头位置（网格坐标）"""
        head = self.body[0]
        return (head.x // GRID_SIZE, head.y // GRID_SIZE)


class Food:
    def __init__(self, snake):
        self.snake = snake
        self.position = None
        self.spawn()

    def spawn(self):
        """在随机空闲格子中生成食物"""
        while True:
            # 随机生成网格坐标
            x = random.randint(0, GRID_COLUMNS - 1)
            y = random.randint(0, GRID_ROWS - 1)
            self.position = (x, y)

            # 检查是否生成在蛇身上
            if self.position != self.snake.get_head_position():
                on_snake = False
                for segment in self.snake.body[1:]:
                    segment_pos = (segment.x // GRID_SIZE, segment.y // GRID_SIZE)
                    if self.position == segment_pos:
                        on_snake = True
                        break
                if not on_snake:
                    break

    def draw(self):
        """绘制食物（红色圆形）"""
        # 计算圆心坐标
        center_x = self.position[0] * GRID_SIZE + GRID_SIZE // 2
        center_y = self.position[1] * GRID_SIZE + GRID_SIZE // 2
        pygame.draw.circle(WINDOW, RED, (center_x, center_y), GRID_SIZE // 2)


class Game:
    def __init__(self):
        self.snake = Snake()
        self.food = Food(self.snake)
        self.score = 0
        self.game_over = False

    def handle_events(self):
        """Handle game events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

            if event.type == pygame.KEYDOWN:
                if not self.game_over:
                    # Control snake direction
                    if event.key in [pygame.K_RIGHT, pygame.K_LEFT, pygame.K_UP, pygame.K_DOWN]:
                        self.snake.change_direction(event.key)
                else:
                    # Game over: press SPACE to restart
                    if event.key == pygame.K_SPACE:
                        self.restart()

    def update(self):
        """Update game state"""
        if not self.game_over:
            self.snake.move()

            # Check if food is eaten
            if self.snake.get_head_position() == self.food.position:
                self.score += 1
                self.food.spawn()
            else:
                # Remove tail if no food is eaten
                self.snake.body.pop()

            # Check for collisions
            if self.snake.check_collision():
                self.game_over = True

    def draw(self):
        """Draw game screen"""
        # Fill background
        WINDOW.fill(BLACK)

        # Draw snake and food
        self.snake.draw()
        self.food.draw()

        # Draw score
        score_text = FONT.render(f"Score: {self.score}", True, WHITE)
        WINDOW.blit(score_text, (10, 10))

        # Game over screen
        if self.game_over:
            game_over_text = FONT.render("Game Over", True, WHITE)
            restart_text = FONT.render("Press SPACE to restart", True, WHITE)

            # Center display
            game_over_rect = game_over_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 50))
            restart_rect = restart_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 50))

            WINDOW.blit(game_over_text, game_over_rect)
            WINDOW.blit(restart_text, restart_rect)

        # Update display
        pygame.display.update()

    def restart(self):
        """Restart the game"""
        self.snake = Snake()
        self.food = Food(self.snake)
        self.score = 0
        self.game_over = False

    def run(self):
        """Game main loop"""
        while True:
            self.handle_events()
            self.update()
            self.draw()
            CLOCK.tick(FPS)


def main():
    """Game entry point"""
    game = Game()
    game.run()


if __name__ == "__main__":
    main()
