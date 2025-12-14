import pygame
import sys
from ai import GomokuAI  # 确保你的 AI.py 就在同级目录下

# --- 全局配置 ---
BOARD_WIDTH = 720  # 棋盘区域宽度
PANEL_WIDTH = 200  # 右侧控制面板宽度
SCREEN_WIDTH = BOARD_WIDTH + PANEL_WIDTH
SCREEN_HEIGHT = 720
GRID_SIZE = 15
CELL_SIZE = 40
MARGIN = 40

# 颜色
COLOR_BG = (219, 172, 78)  # 棋盘黄
COLOR_PANEL = (50, 50, 50)  # 面板深灰
COLOR_BLACK = (0, 0, 0)
COLOR_WHITE = (255, 255, 255)
COLOR_GRID = (0, 0, 0)
COLOR_BTN_NORMAL = (70, 130, 180)  # 按钮蓝
COLOR_BTN_HOVER = (100, 149, 237)
COLOR_TEXT = (255, 255, 255)


# --- 简单的按钮类 ---
class Button:
    def __init__(self, x, y, w, h, text, action=None):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.action = action
        self.is_hovered = False

    def draw(self, screen, font):
        color = COLOR_BTN_HOVER if self.is_hovered else COLOR_BTN_NORMAL
        pygame.draw.rect(screen, color, self.rect, border_radius=5)
        text_surf = font.render(self.text, True, COLOR_TEXT)
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)

    def check_hover(self, pos):
        self.is_hovered = self.rect.collidepoint(pos)

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)


# --- 逻辑层 (保持不变，已加入undo) ---
class GomokuBoard:
    def __init__(self):
        self.width = GRID_SIZE
        self.height = GRID_SIZE
        self.grid = [[0 for _ in range(self.width)] for _ in range(self.height)]
        self.current_player = 1
        self.history = []
        self.winner = None
        self.game_over = False

    def is_valid_move(self, row, col):
        if 0 <= row < self.width and 0 <= col < self.height:
            return self.grid[row][col] == 0
        return False

    def move(self, row, col):
        if self.game_over or not self.is_valid_move(row, col):
            return False
        self.grid[row][col] = self.current_player
        self.history.append((row, col))
        if self.check_win(row, col):
            self.winner = self.current_player
            self.game_over = True
        else:
            self.current_player = 3 - self.current_player
        return True

    def undo(self):
        if len(self.history) >= 2:
            r, c = self.history.pop()
            self.grid[r][c] = 0
            r, c = self.history.pop()
            self.grid[r][c] = 0
            self.winner = None
            self.game_over = False
            self.current_player = 1
            return True
        return False

    def check_win(self, row, col):
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        piece = self.grid[row][col]
        for dr, dc in directions:
            count = 1
            r, c = row + dr, col + dc
            while 0 <= r < self.width and 0 <= c < self.height and self.grid[r][c] == piece:
                count += 1
                r += dr
                c += dc
            r, c = row - dr, col - dc
            while 0 <= r < self.width and 0 <= c < self.height and self.grid[r][c] == piece:
                count += 1
                r -= dr
                c -= dc
            if count >= 5: return True
        return False

    def reset(self):
        self.__init__()


# --- 游戏主控类 ---
class GomokuGame:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("五子棋 AI 终极版")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont('SimHei', 24)
        self.large_font = pygame.font.SysFont('SimHei', 48)

        self.state = "MENU"  # MENU, PLAYING
        self.difficulty = 2  # 默认中等

        self.board = GomokuBoard()
        self.ai = None

        # 定义按钮
        btn_x = BOARD_WIDTH + 25
        self.btns_menu = [
            Button(btn_x, 200, 150, 50, "简单 (Easy)", lambda: self.start_game(1)),
            Button(btn_x, 300, 150, 50, "中等 (Normal)", lambda: self.start_game(2)),
            Button(btn_x, 400, 150, 50, "困难 (Hard)", lambda: self.start_game(3))
        ]

        self.btns_game = [
            Button(btn_x, 200, 150, 50, "悔棋 (Undo)", self.do_undo),
            Button(btn_x, 300, 150, 50, "提示 (Hint)", self.do_hint),
            Button(btn_x, 400, 150, 50, "重开 (Reset)", self.return_to_menu)
        ]

        self.hint_pos = None  # 存储提示坐标

    def start_game(self, depth):
        self.difficulty = depth
        self.ai = GomokuAI(color=2, search_depth=depth)  # 初始化 AI
        self.board.reset()
        self.state = "PLAYING"
        self.hint_pos = None

    def return_to_menu(self):
        self.state = "MENU"

    def do_undo(self):
        if not self.board.game_over:
            self.board.undo()
            self.hint_pos = None

    def do_hint(self):
        if not self.board.game_over:
            print("Thinking for hint...")
            # 技巧：临时把 AI 的身份变成黑棋(1)，帮玩家想一步
            self.ai.color = 1
            move = self.ai.get_best_move(self.board.grid)
            self.ai.color = 2  # 换回来
            self.hint_pos = move

    def draw_board(self):
        # 画左侧棋盘区
        pygame.draw.rect(self.screen, COLOR_BG, (0, 0, BOARD_WIDTH, SCREEN_HEIGHT))

        # 网格
        for i in range(GRID_SIZE):
            start = (MARGIN, MARGIN + i * CELL_SIZE)
            end = (MARGIN + (GRID_SIZE - 1) * CELL_SIZE, MARGIN + i * CELL_SIZE)
            pygame.draw.line(self.screen, COLOR_GRID, start, end, 1)
            start = (MARGIN + i * CELL_SIZE, MARGIN)
            end = (MARGIN + i * CELL_SIZE, MARGIN + (GRID_SIZE - 1) * CELL_SIZE)
            pygame.draw.line(self.screen, COLOR_GRID, start, end, 1)

        # 星位
        for r, c in [(3, 3), (11, 3), (7, 7), (3, 11), (11, 11)]:
            pygame.draw.circle(self.screen, COLOR_GRID,
                               (MARGIN + c * CELL_SIZE, MARGIN + r * CELL_SIZE), 5)

        # 棋子
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                piece = self.board.grid[r][c]
                if piece != 0:
                    x, y = MARGIN + c * CELL_SIZE, MARGIN + r * CELL_SIZE
                    color = COLOR_BLACK if piece == 1 else COLOR_WHITE
                    pygame.draw.circle(self.screen, color, (x, y), CELL_SIZE // 2 - 2)
                    # 最后一手标记
                    if self.board.history and (r, c) == self.board.history[-1]:
                        pygame.draw.rect(self.screen, (255, 0, 0), (x - 5, y - 5, 10, 10))

        # 画提示点 (绿色虚影)
        if self.hint_pos:
            r, c = self.hint_pos
            x, y = MARGIN + c * CELL_SIZE, MARGIN + r * CELL_SIZE
            pygame.draw.circle(self.screen, (0, 255, 0), (x, y), 5)
            # 也可以画个空心圈
            pygame.draw.circle(self.screen, (0, 255, 0), (x, y), CELL_SIZE // 2, 2)

    def draw_panel(self):
        # 画右侧面板
        pygame.draw.rect(self.screen, COLOR_PANEL, (BOARD_WIDTH, 0, PANEL_WIDTH, SCREEN_HEIGHT))

        btns = self.btns_menu if self.state == "MENU" else self.btns_game
        for btn in btns:
            btn.draw(self.screen, self.font)

        # 显示状态文字
        if self.state == "MENU":
            msg = self.large_font.render("五子棋 AI", True, COLOR_TEXT)
            rect = msg.get_rect(center=(BOARD_WIDTH + PANEL_WIDTH // 2, 100))
            self.screen.blit(msg, rect)
        else:
            diff_text = ["简单", "中等", "困难"][self.difficulty - 1]
            info = self.font.render(f"难度: {diff_text}", True, COLOR_TEXT)
            self.screen.blit(info, (BOARD_WIDTH + 20, 50))

            if self.board.game_over:
                res = "黑棋胜!" if self.board.winner == 1 else "白棋胜!"
                res_surf = self.large_font.render(res, True, (255, 50, 50))
                self.screen.blit(res_surf, (BOARD_WIDTH + 20, 500))

    def run(self):
        while True:
            mouse_pos = pygame.mouse.get_pos()
            btns = self.btns_menu if self.state == "MENU" else self.btns_game

            # 事件处理
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit();
                    sys.exit()

                if event.type == pygame.MOUSEBUTTONDOWN:
                    # 1. 检查按钮点击
                    clicked_btn = False
                    for btn in btns:
                        if btn.is_clicked(mouse_pos):
                            if btn.action: btn.action()
                            clicked_btn = True
                            break

                    # 2. 检查棋盘落子 (仅在游戏中且没点到按钮时)
                    if not clicked_btn and self.state == "PLAYING" and not self.board.game_over:
                        if mouse_pos[0] < BOARD_WIDTH:  # 点击在棋盘区域
                            self.handle_board_click(mouse_pos)

            # 逻辑更新：检查按钮悬停
            for btn in btns:
                btn.check_hover(mouse_pos)

            # 绘图
            if self.state == "MENU":
                self.draw_board()  # 背景还是显示棋盘好看
                self.draw_panel()
            else:
                self.draw_board()
                self.draw_panel()

            pygame.display.flip()
            self.clock.tick(60)

    def handle_board_click(self, pos):
        x, y = pos
        col = round((x - MARGIN) / CELL_SIZE)
        row = round((y - MARGIN) / CELL_SIZE)

        # 玩家落子
        if self.board.current_player == 1:
            if self.board.move(row, col):
                self.hint_pos = None  # 清除提示
                self.draw_board()
                pygame.display.flip()

                # AI 落子
                if not self.board.game_over:
                    # 简单难度可以稍微sleep一下模拟思考，避免瞬间落子太吓人
                    if self.difficulty == 1: pygame.time.wait(500)

                    move = self.ai.get_best_move(self.board.grid)
                    if move:
                        self.board.move(move[0], move[1])


if __name__ == "__main__":
    game = GomokuGame()
    game.run()