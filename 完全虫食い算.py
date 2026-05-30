import math
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.path import Path
from collections import defaultdict

def get_problems(dm, dn, d):
    """条件に合うユニークな虫食い算の（除数, 被除数）のペアを探索する関数"""
    m_start = 10**(dm - 1)
    m_end = 10**dm - 1
    
    patterns = defaultdict(list)
    
    for m in range(m_start, m_end + 1):
        n_start = max(10**(dn - 1), m + 1)
        n_end = min(10**dn - 1, 10 * m - 1)
        
        for n in range(n_start, n_end + 1):
            # 商の計算
            q_val = (10**d * n) // m
            
            # 商をd+1桁のリストにする（上位桁の0埋め含む）
            q_digits = []
            temp = q_val
            for _ in range(d + 1):
                q_digits.append(temp % 10)
                temp //= 10
            q_digits.reverse()
            
            # mq（各商の桁 × 除数）の桁数リスト
            mq_lens = []
            for digit in q_digits:
                val = m * digit
                mq_lens.append(0 if val == 0 else int(math.log10(val)) + 1)
                    
            # r（各ステップの余り）の桁数リスト
            r_lens = []
            for k in range(0, d + 1):
                r_val = (10**k * n) % m
                r_lens.append(0 if r_val == 0 else int(math.log10(r_val)) + 1)
                    
            # 桁数パターンをキーとして保存
            pattern_key = (tuple(mq_lens), tuple(r_lens))
            patterns[pattern_key].append((m, n))
            
    # パターンが一意（要素数が1）で、かつ最後の余りが0でないものを抽出
    result = []
    for key, pairs in patterns.items():
        if len(pairs) == 1:
            r_lens = key[1]
            if r_lens[-1] != 0:
                result.append(pairs[0])
                
    return result

def create_problem_ax(ax, m, n, d, ans_frag=True):
    """指定された Axes に筆算のグラフィックスを描画する関数"""
    margin = 0.3
    side = 1 - margin
    dx = side / 2
    dy = side / 2
    
    def draw_box(px, py, text_val=None):
        """数字を入れる四角いマスと数字を描画"""
        rect = patches.Rectangle((px - dx, py - dy), side, side, fill=False, edgecolor='black', linewidth=1.2)
        ax.add_patch(rect)
        if ans_frag and text_val is not None:
            ax.text(px, py, str(text_val), ha='center', va='center', fontsize=12, fontweight='bold')

    # 数字の桁分解
    idn = [int(x) for x in str(n)]
    idm = [int(x) for x in str(m)]
    
    q_val = (10**d * n) // m
    idq = [int(x) for x in str(q_val)]
    
    idmq = [[int(x) for x in str(m * digit)] for digit in idq]
    
    idr = [idn]
    for k in range(0, d + 1):
        r_val = (10**k * n) % m
        idr.append([int(x) for x in str(r_val)] + [0])
        
    x_coords, y_coords = [], []
    
    # 1. 筆算の上の横線と左のカーブ（ベジェ曲線）
    x_line_start = -len(idn) + 0.1
    x_line_end = d + 0.5
    ax.plot([x_line_start, x_line_end], [0.5, 0.5], color='black', linewidth=1.5)
    x_coords.extend([x_line_start, x_line_end])
    y_coords.append(0.5)
    
    # 左側の「）」のカーブ
    verts = [
        (-len(idn) + 0.1, 0.5),
        (-len(idn) + 0.4, 0.2),
        (-len(idn) + 0.4, -0.2),
        (-len(idn) + 0.1, -0.5)
    ]
    codes = [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4]
    path = Path(verts, codes)
    patch = patches.PathPatch(path, facecolor='none', edgecolor='black', linewidth=1.5)
    ax.add_patch(patch)
    for v in verts:
        x_coords.append(v[0])
        y_coords.append(v[1])
        
    # 2. 除数 m の描画
    for i, digit in enumerate(idm, 1):
        px = i - len(idm) - 1 - len(idn) + 0.6
        py = 0
        draw_box(px, py, digit)
        x_coords.append(px)
        y_coords.append(py)
        
    # 3. 商の描画
    for i, digit in enumerate(idq, 1):
        px = i - 1
        py = 1
        draw_box(px, py, digit)
        x_coords.append(px)
        y_coords.append(py)
        
    # 小数点の描画
    dot = patches.Circle((0.5, 0.5 + margin), 0.05, color='black')
    ax.add_patch(dot)
    x_coords.append(0.5)
    y_coords.append(0.5 + margin)
    
    # 4. 途中の引き算プロセスの描画
    j = -1
    for i in range(1, d + 2):
        if idmq[i-1] == [0]:
            continue
            
        # 引く数 (idmq) の描画
        for k, digit in enumerate(idmq[i-1], 1):
            px = k - len(idmq[i-1]) + i - 1
            py = j
            draw_box(px, py, digit)
            x_coords.append(px)
            y_coords.append(py)
            
        # 引かれる数・余り (idr) の描画
        for k, digit in enumerate(idr[i-1], 1):
            px = k - len(idr[i-1]) + i - 1
            py = j + 1
            draw_box(px, py, digit)
            x_coords.append(px)
            y_coords.append(py)
            
        # 引き算の横線
        x_start = -len(idr[i-1]) + i - 0.5
        x_end = d + 0.5
        ax.plot([x_start, x_end], [j - 0.5, j - 0.5], color='black', linewidth=1.2)
        x_coords.extend([x_start, x_end])
        y_coords.append(j - 0.5)
        
        j = j - 2
        
    # 5. 最下部の最終的な余りの描画
    i = d + 2
    last_idr = idr[i-1][:-1]  # 末尾の余分な0をカット
    for k, digit in enumerate(last_idr, 1):
        px = k - len(idr[i-1]) + i - 1
        py = j + 1
        draw_box(px, py, digit)
        x_coords.append(px)
        y_coords.append(py)
        
    # 描画範囲と比率の調整
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_xlim(min(x_coords) - 0.5, max(x_coords) + 0.5)
    ax.set_ylim(min(y_coords) - 0.5, max(y_coords) + 0.5)

import matplotlib.pyplot as plt
from matplotlib.widgets import Button  # ボタン機能を追加インポート

# --- メイン処理部（ボタン切り替えバージョン） ---
if __name__ == "__main__":
    # パラメータ設定 (dm: 除数の桁数, dn: 被除数の桁数, d: 小数点以下の桁数)
    dm, dn, d = 3, 3, 4
    
    # 問題の探索
    problem_list = get_problems(dm, dn, d)
    num_problems = len(problem_list)
    print(f"見つかった問題数: {num_problems}")
    
    if num_problems == 0:
        print("条件に合う問題が見つかりませんでした。")
    else:
        # 現在表示している問題のインデックス（0番目からスタート）
        current_idx = 0
        
        # 画面の作成（左右に問題と解答を並べる）
        fig, axes = plt.subplots(1, 2, figsize=(10, 6))
        
        # 下部にボタンを配置するためのスペースを空ける
        plt.subplots_adjust(bottom=0.2)
        
        def update_plot():
            """現在選択されている問題を描画更新する関数"""
            m, n = problem_list[current_idx]
            
            # 一度画面をクリア
            axes[0].clear()
            axes[1].clear()
            
            # タイトルとグラフの再描画
            fig.suptitle(f"Problem {current_idx + 1} / {num_problems}  ({n} ÷ {m})", fontsize=14, fontweight='bold')
            
            axes[0].set_title("Question")
            create_problem_ax(axes[0], m, n, d, ans_frag=False)
            
            axes[1].set_title("Answer")
            create_problem_ax(axes[1], m, n, d, ans_frag=True)
            
            # 画面を更新
            plt.draw()

        def next_problem(event):
            """▶ ボタンが押された時の処理"""
            global current_idx
            if current_idx < num_problems - 1:
                current_idx += 1
                update_plot()

        def prev_problem(event):
            """◀ ボタンが押された時の処理"""
            global current_idx
            if current_idx > 0:
                current_idx -= 1
                update_plot()

        # 初回描画
        update_plot()

        # --- ボタンの配置と設定 ---
        # [左からの位置, 下からの位置, 幅, 高さ]
        ax_prev = plt.axes([0.35, 0.05, 0.1, 0.06])
        ax_next = plt.axes([0.55, 0.05, 0.1, 0.06])
        
        # ボタンの見た目（文字や色）を設定
        btn_prev = Button(ax_prev, '◀', color='lightgray', hovercolor='darkgray')
        btn_next = Button(ax_next, '▶', color='lightgray', hovercolor='darkgray')
        
        # ボタンがクリックされた時に実行する関数を紐付け
        btn_prev.on_clicked(prev_problem)
        btn_next.on_clicked(next_problem)
        
        plt.show()