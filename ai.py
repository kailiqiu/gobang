import random

# --- 棋型分值表 ---
SCORE_FIVE = 100000
SCORE_LIVE_FOUR = 10000
SCORE_DEAD_FOUR = 1000
SCORE_LIVE_THREE = 1000
SCORE_LIVE_TWO = 100


class GomokuAI:
    def __init__(self, color):
        self.color = color  # AI执的棋子颜色 (1:黑, 2:白)
        self.grid_size = 15

    def get_best_move(self, board_grid):
        """
        当前策略：贪心算法 (Greedy)
        对每一个空位进行评分，选择分数最高的位置。
        分数 = 进攻分 + 防守分
        """
        best_score = -1
        best_move = None

        # 获取所有空位
        empty_spots = []
        for r in range(self.grid_size):
            for c in range(self.grid_size):
                if board_grid[r][c] == 0:
                    empty_spots.append((r, c))

        # 优化：如果没有空位（极为罕见），返回 None
        if not empty_spots:
            return None

        # 遍历每一个空位，模拟落子
        for r, c in empty_spots:
            # 1. 进攻分数：如果我在这一步下，我能得多少分？
            attack_score = self.evaluate_point(board_grid, r, c, self.color)

            # 2. 防守分数：如果我不下这里，对手下这里，对手能得多少分？
            # 这里的逻辑是：阻止对手得分高的位置，就是我必须防守的位置。
            opponent_color = 3 - self.color
            defense_score = self.evaluate_point(board_grid, r, c, opponent_color)

            # 总分 = 进攻 + 防守 (通常防守权重要略高一点，防止猝死)
            total_score = attack_score + defense_score * 1.2

            if total_score > best_score:
                best_score = total_score
                best_move = (r, c)
            elif total_score == best_score:
                # 如果分数一样，50%概率替换，增加随机性
                if random.choice([True, False]):
                    best_move = (r, c)

        # 如果开局第一步（棋盘全空），下天元
        if best_move is None and len(empty_spots) == 225:
            return (7, 7)

        return best_move

    def evaluate_point(self, grid, row, col, player):
        """
        评估在 (row, col) 落子后，该点在四个方向上构成的棋型总分
        """
        total_score = 0

        # 模拟落子：注意这里不能真的改 grid，我们只是计算
        # 为了方便计算，我们临时把 grid[row][col] 当作 player
        # 但由于不想深拷贝整个棋盘(慢)，我们直接把四个方向的棋子取出来拼成列表分析

        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]

        for dr, dc in directions:
            # 构建一个以 (row, col) 为中心，长度为 9 的向量 (前后各找4个)
            line = []
            for k in range(-4, 5):
                r, c = row + k * dr, col + k * dc
                if 0 <= r < self.grid_size and 0 <= c < self.grid_size:
                    if k == 0:
                        line.append(player)  # 假设这里落子了
                    else:
                        line.append(grid[r][c])
                else:
                    line.append(-1)  # 边界用 -1 表示，相当于对手棋子（也就是堵住了）

            # 分析这条线上的棋型
            total_score += self.evaluate_line(line, player)

        return total_score

    def evaluate_line(self, line, player):
        """
        给一条线打分。
        line 是一个数组，例如 [-1, 0, 1, 1, 1, 0, 0, -1]
        """
        # 将数组转为字符串便于匹配，例如 "-1011100-1"
        s = "".join(map(str, line))
        p = str(player)  # 当前玩家 "1" 或 "2"

        score = 0

        # 连五
        if p * 5 in s:
            return SCORE_FIVE

        # 活四 "011110"
        if "0" + p * 4 + "0" in s:
            return SCORE_LIVE_FOUR

        # 冲四 "011112", "211110", "10111", "11101" 等
        # 只要包含 "1111" 且不是活四，基本上就是冲四（或者被堵死，但被堵死就不算分了）
        # 简易逻辑：包含 1111 且没被封死
        if (p * 4 in s) and ("0" + p * 4 in s or p * 4 + "0" in s):
            score += SCORE_DEAD_FOUR

        # 活三 "01110" (中间不能有间隔)
        if "0" + p * 3 + "0" in s:
            score += SCORE_LIVE_THREE

        # 活二 "0110"
        if "0" + p * 2 + "0" in s:
            score += SCORE_LIVE_TWO

        return score