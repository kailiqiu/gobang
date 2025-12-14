import math

# --- 评分权重表 ---
SCORE_FIVE = 10000000  # 赢是天大的事
SCORE_LIVE_FOUR = 1000000 # 活四≈赢
SCORE_DEAD_FOUR = 100000  # 冲四也很危险
SCORE_LIVE_THREE = 100000 # 活三和冲四威胁度相当，必须堵！
SCORE_LIVE_TWO = 100


class GomokuAI:
    def __init__(self, color, search_depth=2):
        self.color = color  # AI 执子 (2:白)
        self.opponent = 3 - color  # 玩家执子 (1:黑)
        self.depth = search_depth  # 搜索深度，建议 2 或 3，太深会卡
        self.grid_size = 15

    def get_best_move(self, board_grid):
        """
        AI 入口函数：调用 Minimax 寻找最佳点
        """
        # 1. 只有一颗子时（开局），直接抢占中心周围，减少计算
        piece_count = sum(row.count(1) + row.count(2) for row in board_grid)
        if piece_count <= 1:
            if board_grid[7][7] == 0:
                return (7, 7)
            else:
                return (7, 8)

        # 2. 开启 Alpha-Beta 搜索
        # alpha 初始化为负无穷，beta 初始化为正无穷
        score, move = self.minimax(board_grid, self.depth, -math.inf, math.inf, True)

        return move

    def get_nearby_empty_spots(self, board_grid):
        """
        关键优化：只搜索现有棋子周围 1-2 格的空位。
        大幅减小分支因子，从 225 降低到 10-20 左右。
        """
        considered = set()
        moves = []
        directions = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]

        for r in range(self.grid_size):
            for c in range(self.grid_size):
                if board_grid[r][c] != 0:  # 如果这里有子
                    # 检查它周围邻居
                    for dr, dc in directions:
                        for k in range(1, 2):  # 范围 1-2 格
                            nr, nc = r + dr * k, c + dc * k
                            if 0 <= nr < self.grid_size and 0 <= nc < self.grid_size:
                                if board_grid[nr][nc] == 0 and (nr, nc) not in considered:
                                    moves.append((nr, nc))
                                    considered.add((nr, nc))
        return moves

    def minimax(self, board, depth, alpha, beta, is_maximizing):
        """
        核心算法：Minimax + Alpha-Beta 剪枝
        is_maximizing: True 代表 AI 回合, False 代表玩家回合
        """

        # --- 1. 递归终止条件 ---
        # 检查是否有人赢了（上一层落子导致游戏结束）
        winner = self.check_winner_fast(board)
        if winner == self.color:
            return SCORE_FIVE * 10, None  # AI 赢，返回极大值
        elif winner == self.opponent:
            return -SCORE_FIVE * 10, None  # 玩家赢，返回极小值

        # 达到搜索深度，或者平局（无处可下），调用静态评估函数
        if depth == 0:
            return self.evaluate_board(board), None

        # --- 2. 获取候选步 ---
        possible_moves = self.get_nearby_empty_spots(board)
        if not possible_moves:
            return 0, None

        best_move = None

        # --- 3. Maximizing 层 (AI) ---
        if is_maximizing:
            max_eval = -math.inf
            for r, c in possible_moves:
                # 模拟落子
                board[r][c] = self.color
                # 递归调用
                eval_score, _ = self.minimax(board, depth - 1, alpha, beta, False)
                # 撤销落子 (回溯)
                board[r][c] = 0

                if eval_score > max_eval:
                    max_eval = eval_score
                    best_move = (r, c)

                # Alpha 剪枝
                alpha = max(alpha, eval_score)
                if beta <= alpha:
                    break  # 剪枝：对手太精明了，不会让我走到这个分支的
            return max_eval, best_move

        # --- 4. Minimizing 层 (玩家) ---
        else:
            min_eval = math.inf
            for r, c in possible_moves:
                board[r][c] = self.opponent
                eval_score, _ = self.minimax(board, depth - 1, alpha, beta, True)
                board[r][c] = 0

                if eval_score < min_eval:
                    min_eval = eval_score
                    best_move = (r, c)

                # Beta 剪枝
                beta = min(beta, eval_score)
                if beta <= alpha:
                    break  # 剪枝
            return min_eval, best_move

    def evaluate_board(self, board):
        """
        全盘静态评估函数。
        总分 = AI的局势分 - 玩家的局势分
        """
        ai_score = self.scan_score(board, self.color)
        player_score = self.scan_score(board, self.opponent)
        return ai_score - player_score * 1.5  # 稍微调高防守权重

    def scan_score(self, board, player):
        """
        扫描棋盘所有方向（横、竖、左斜、右斜），计算某位玩家的总分。
        """
        total_score = 0
        lines = []

        # 1. 横向 (Rows)
        for r in range(self.grid_size):
            lines.append(board[r])

        # 2. 纵向 (Columns)
        for c in range(self.grid_size):
            col_line = [board[r][c] for r in range(self.grid_size)]
            lines.append(col_line)

        # 3. 主对角线 (Main Diagonals, \)
        # 逻辑：对于主对角线，row - col 是一个常数 k
        # k 的范围从 -(N-1) 到 (N-1)
        for k in range(-(self.grid_size - 1), self.grid_size):
            line = []
            for r in range(self.grid_size):
                c = r + k
                if 0 <= c < self.grid_size:
                    line.append(board[r][c])
            # 优化：长度小于5的线不可能连成五子，直接忽略
            if len(line) >= 5:
                lines.append(line)

        # 4. 副对角线 (Anti-Diagonals, /)
        # 逻辑：对于副对角线，row + col 是一个常数 k
        # k 的范围从 0 到 2*(N-1)
        for k in range(2 * self.grid_size - 1):
            line = []
            for r in range(self.grid_size):
                c = k - r
                if 0 <= c < self.grid_size:
                    line.append(board[r][c])
            if len(line) >= 5:
                lines.append(line)

        # --- 统一评分 ---
        # 现在 lines 列表里包含了棋盘上所有可能连成5子的线
        for line in lines:
            total_score += self.evaluate_line(line, player)

        return total_score

    def evaluate_line(self, line, player):
        """
        精细化评分：增加对'跳三'、'跳四'的检测
        """
        s = "".join(map(str, line))
        p = str(player)
        o = str(3 - player)  # 对手

        score = 0

        # --- 必胜棋型 ---
        if p * 5 in s:
            return SCORE_FIVE

        # --- 活四 (011110) ---
        # 这种棋形基本等于赢了
        if "0" + p * 4 + "0" in s:
            return SCORE_LIVE_FOUR

        # --- 冲四 (011112, 211110, 10111, 11011...) ---
        # 只要能连成5个，且没被两头堵死，就是冲四
        # 简单逻辑：有4个子，且两头不全是对手
        # 更严谨的写法是把所有冲四情况列出来
        dead_4_patterns = [
            p * 4 + "0", "0" + p * 4,  # 连四
            p + "0" + p * 3, p * 3 + "0" + p, p * 2 + "0" + p * 2  # 跳四 (10111, 11101, 11011)
        ]
        for pat in dead_4_patterns:
            if pat in s:
                score += SCORE_DEAD_FOUR

        # --- 活三 (01110, 010110, 011010) ---
        # 这是很多 AI 显得笨的关键。活三如果不堵，下一手就是活四(必胜)。
        live_3_patterns = [
            "0" + p * 3 + "0",  # 连活三
            "0" + p + "0" + p * 2 + "0",  # 跳活三 (1011)
            "0" + p * 2 + "0" + p + "0"  # 跳活三 (1101)
        ]
        for pat in live_3_patterns:
            if pat in s:
                score += SCORE_LIVE_THREE

        # --- 活二 ---
        live_2_patterns = [
            "0" + p * 2 + "0",
            "0" + p + "0" + p + "0",
            "0" + p + "00" + p + "0"
        ]
        for pat in live_2_patterns:
            if pat in s:
                score += SCORE_LIVE_TWO

        return score

    def check_winner_fast(self, board):
        """快速检查胜负（仅用于递归中）"""
        # 这里应该把 main.py 里的 check_win 逻辑搬过来，或者引用
        # 简单起见，假设每次都做一次全盘扫描（性能略低但逻辑安全）
        # 实际开发中，Minimax 里的 check_win 应该只检查最后一步
        return 0  # 暂时返回0，依赖 eval 函数去给连五打高分