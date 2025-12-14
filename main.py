import pygame
import sys
from ai import GomokuAI

# --- 全局配置参数 ---
SCREEN_WIDTH = 720  # 窗口宽度
SCREEN_HEIGHT = 720  # 窗口高度
GRID_SIZE = 15  # 棋盘网格数 (15x15)
CELL_SIZE = 40  # 每个格子的像素大小
MARGIN = 40  # 棋盘边缘留白

# 颜色定义 (R, G, B)
COLOR_BG = (219, 172, 78)  # 木纹黄（棋盘底色）
COLOR_BLACK = (0, 0, 0)  # 黑棋
COLOR_WHITE = (255, 255, 255)  # 白棋
COLOR_GRID = (0, 0, 0)  # 网格线颜色
COLOR_LAST_MOVE = (255, 0, 0)  # 红色标记，标出最后一步


# --- 核心逻辑类 (Model) ---
class GomokuBoard:
    """
    负责维护棋盘数据、落子逻辑和胜负判定。
    完全不涉及 UI 绘图，方便后续 AI 调用。
    """

    def __init__(self):
        self.width = GRID_SIZE
        self.height = GRID_SIZE
        # 0: 空, 1: 黑棋, 2: 白棋
        self.grid = [[0 for _ in range(self.width)] for _ in range(self.height)]
        self.current_player = 1  # 默认黑棋先手
        self.history = []  # 记录落子历史，格式 (row, col)
        self.winner = None  # 0: 未结束, 1: 黑胜, 2: 白胜
        self.game_over = False

    def is_valid_move(self, row, col):
        """检查落子是否合法（在界内且该位置为空）"""
        if 0 <= row < self.width and 0 <= col < self.height:
            return self.grid[row][col] == 0
        return False

    def move(self, row, col):
        """执行落子"""
        if self.game_over or not self.is_valid_move(row, col):
            return False

        # 更新网格
        self.grid[row][col] = self.current_player
        self.history.append((row, col))

        # 检查是否获胜
        if self.check_win(row, col):
            self.winner = self.current_player
            self.game_over = True
        else:
            # 切换玩家
            self.current_player = 3 - self.current_player  # 1变2，2变1

        return True

    def check_win(self, row, col):
        """
        以 (row, col) 为中心，检查四个方向是否有 5 连珠。
        方向：横、竖、主对角、副对角
        """
        directions = [
            (0, 1),  # 水平
            (1, 0),  # 垂直
            (1, 1),  # 主对角线 (\)
            (1, -1)  # 副对角线 (/)
        ]

        piece = self.grid[row][col]

        for dr, dc in directions:
            count = 1  # 包含当前落子

            # 向正方向检查
            r, c = row + dr, col + dc
            while 0 <= r < self.width and 0 <= c < self.height and self.grid[r][c] == piece:
                count += 1
                r += dr
                c += dc

            # 向反方向检查
            r, c = row - dr, col - dc
            while 0 <= r < self.width and 0 <= c < self.height and self.grid[r][c] == piece:
                count += 1
                r -= dr
                c -= dc

            if count >= 5:
                return True
        return False

    def reset(self):
        """重置棋盘"""
        self.__init__()


# --- 界面交互类 (View & Controller) ---
class GomokuGame:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("五子棋 AI 课程大作业 - 基础框架")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont('SimHei', 36)  # 尝试使用系统黑体

        # 初始化逻辑层
        self.board = GomokuBoard()

        # --- 新增：初始化 AI ---
        # 假设 AI 执白棋 (2)，玩家执黑棋 (1)
        self.ai_player = GomokuAI(color=2)
        self.is_pve = True  # 开启人机模式开关

    def draw_board(self):
        """绘制棋盘背景和网格"""
        self.screen.fill(COLOR_BG)

        # 画网格线
        for i in range(GRID_SIZE):
            # 横线
            start_pos = (MARGIN, MARGIN + i * CELL_SIZE)
            end_pos = (MARGIN + (GRID_SIZE - 1) * CELL_SIZE, MARGIN + i * CELL_SIZE)
            pygame.draw.line(self.screen, COLOR_GRID, start_pos, end_pos, 1)
            # 竖线
            start_pos = (MARGIN + i * CELL_SIZE, MARGIN)
            end_pos = (MARGIN + i * CELL_SIZE, MARGIN + (GRID_SIZE - 1) * CELL_SIZE)
            pygame.draw.line(self.screen, COLOR_GRID, start_pos, end_pos, 1)

        # 画五个星位（天元等装饰点），让棋盘更专业
        star_points = [(3, 3), (11, 3), (7, 7), (3, 11), (11, 11)]
        for r, c in star_points:
            x = MARGIN + c * CELL_SIZE
            y = MARGIN + r * CELL_SIZE
            pygame.draw.circle(self.screen, COLOR_GRID, (x, y), 5)

    def draw_pieces(self):
        """绘制所有棋子"""
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                piece = self.board.grid[r][c]
                if piece != 0:
                    x = MARGIN + c * CELL_SIZE
                    y = MARGIN + r * CELL_SIZE
                    color = COLOR_BLACK if piece == 1 else COLOR_WHITE
                    pygame.draw.circle(self.screen, color, (x, y), CELL_SIZE // 2 - 2)

        # 标记最后一步落子（方便看清对手下了哪里）
        if self.board.history:
            last_r, last_c = self.board.history[-1]
            x = MARGIN + last_c * CELL_SIZE
            y = MARGIN + last_r * CELL_SIZE
            pygame.draw.rect(self.screen, COLOR_LAST_MOVE, (x - 5, y - 5, 10, 10))

    def show_message(self, text):
        """在屏幕中心显示胜负提示"""
        # 注意：如果系统没有SimHei字体，可能无法显示中文，可改为英文提示
        try:
            text_surface = self.font.render(text, True, (255, 0, 0))
        except:
            text_surface = pygame.font.SysFont(None, 48).render("Game Over", True, (255, 0, 0))

        text_rect = text_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(text_surface, text_rect)

    def handle_click(self, pos):
        """处理鼠标点击逻辑"""
        x, y = pos
        # 将像素坐标转换为网格坐标
        # 使用 round() 实现吸附效果（点击交叉点附近都算）
        col = round((x - MARGIN) / CELL_SIZE)
        row = round((y - MARGIN) / CELL_SIZE)

        # 1. 玩家落子 (黑棋)
        if self.board.current_player == 1:
            if self.board.move(row, col):  # 如果落子成功
                # 检查玩家是否赢了
                if self.board.game_over: return

                # 2. 如果是人机模式，轮到 AI 行动 (白棋)
                if self.is_pve:
                    # 为了不卡住界面，最好画一下玩家的子再思考，但简单起见先直接算
                    # 可以在这里加个 pygame.display.flip() 强制刷新一下屏幕
                    self.draw_pieces()
                    pygame.display.flip()

                    self.ai_move()

    def ai_move(self):
        """执行 AI 落子逻辑"""
        print("AI is thinking...")  # 控制台提示

        # 获取最佳位置
        move = self.ai_player.get_best_move(self.board.grid)

        if move:
            row, col = move
            self.board.move(row, col)
            print(f"AI moved to {move}")




    def run(self):
        """主循环"""
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.MOUSEBUTTONDOWN and not self.board.game_over:
                    if event.button == 1:  # 左键点击
                        self.handle_click(event.pos)

                # 按 'R' 键重置游戏
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        self.board.reset()

            # 绘图流程
            self.draw_board()
            self.draw_pieces()

            if self.board.game_over:
                winner_text = "Black Wins!" if self.board.winner == 1 else "White Wins!"
                self.show_message(winner_text + " (Press R to Reset)")

            pygame.display.flip()
            self.clock.tick(60)


if __name__ == "__main__":
    game = GomokuGame()
    game.run()