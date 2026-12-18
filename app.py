"""CARO 3x3 • Minimax — Clean Notebook / Neo-brutalist UI (Pure Python stdlib)."""
import ctypes
import hashlib
import json
import os
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import font as tkfont, messagebox, ttk

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

# --- 1. Color Palette & Typography ---
PAPER = '#FFFDF7'
GRID = '#E2E8F0'
MARGIN = '#E57373'
INK = '#1D2B44'
MUTED = '#64748B'
RED = '#C84040'
BLUE = '#2B5B9E'
YELLOW = '#FCE078'
YELLOW_HOVER = '#F7D354'
BLUE_PASTEL = '#DCEBFF'
CARD_BG = '#FFFFFF'
INPUT_BG = '#F1F5F9'
DANGER_BG = '#FEE2E2'
WIN_BG = '#FEF3C7'

UI_FONT = 'Segoe UI'
HAND_FONT = 'Segoe Print'


def make_xo_icon(master):
    img = tk.PhotoImage(master=master, width=32, height=32)
    img.put(PAPER, to=(0, 0, 32, 32))
    # Draw red X (left: x 4..14, y 8..24)
    for t in range(11):
        for dx in (0, 1):
            img.put(RED, to=(4 + t + dx, 10 + t))
            img.put(RED, to=(14 - t + dx, 10 + t))
    # Draw blue O (right: center 23, 16, r ~6)
    for y in range(9, 24):
        for x in range(17, 30):
            d2 = (x - 23) ** 2 + (y - 16) ** 2
            if 20 <= d2 <= 42:
                img.put(BLUE, to=(x, y))
    return img


def pick_hand_font(root):
    families = set(tkfont.families(root))
    for name in ('Patrick Hand', 'Segoe Print', 'Comic Sans MS', 'Segoe UI'):
        if name in families:
            return name
    return 'Segoe UI'


def rounded_poly(canvas, x1, y1, x2, y2, r=10, **kwargs):
    r = min(r, (x2 - x1) / 2, (y2 - y1) / 2)
    pts = [
        x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
        x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
        x1, y2, x1, y2 - r, x1, y1 + r, x1, y1,
    ]
    return canvas.create_polygon(pts, smooth=True, splinesteps=20, **kwargs)


def draw_xo(canvas, sym, cx, cy, size, color, width=4, tags=''):
    if sym == 'X':
        canvas.create_line(cx - size, cy - size, cx + size, cy + size,
                           fill=color, width=width, capstyle='round', tags=tags)
        canvas.create_line(cx - size, cy + size, cx + size, cy - size,
                           fill=color, width=width, capstyle='round', tags=tags)
    elif sym == 'O':
        canvas.create_oval(cx - size, cy - size, cx + size, cy + size,
                           outline=color, width=width, tags=tags)


# --- 2. Minimax AI ---
class MinimaxAI:
    LINES = [
        (0, 1, 2), (3, 4, 5), (6, 7, 8),
        (0, 3, 6), (1, 4, 7), (2, 5, 8),
        (0, 4, 8), (2, 4, 6),
    ]

    @classmethod
    def check_winner(cls, board):
        for a, b, c in cls.LINES:
            if board[a] and board[a] == board[b] == board[c]:
                return board[a], (a, b, c)
        if '' not in board:
            return 'draw', ()
        return None, ()

    @classmethod
    def threat_cells(cls, board, opponent):
        """Return empty indices where `opponent` can win on their very next move."""
        threats = set()
        for a, b, c in cls.LINES:
            vals = [board[a], board[b], board[c]]
            if vals.count(opponent) == 2 and vals.count('') == 1:
                for idx in (a, b, c):
                    if board[idx] == '':
                        threats.add(idx)
        return threats

    @classmethod
    def minimax(cls, board, depth, is_max, ai_sym, human_sym, alpha, beta):
        winner, _ = cls.check_winner(board)
        if winner == ai_sym:
            return 10 - depth
        if winner == human_sym:
            return depth - 10
        if winner == 'draw':
            return 0

        if is_max:
            best = -999
            for i in range(9):
                if board[i] == '':
                    board[i] = ai_sym
                    score = cls.minimax(board, depth + 1, False, ai_sym, human_sym, alpha, beta)
                    board[i] = ''
                    best = max(best, score)
                    alpha = max(alpha, best)
                    if beta <= alpha:
                        break
            return best
        else:
            best = 999
            for i in range(9):
                if board[i] == '':
                    board[i] = human_sym
                    score = cls.minimax(board, depth + 1, True, ai_sym, human_sym, alpha, beta)
                    board[i] = ''
                    best = min(best, score)
                    beta = min(beta, best)
                    if beta <= alpha:
                        break
            return best

    @classmethod
    def best_move(cls, board, ai_sym):
        human_sym = 'O' if ai_sym == 'X' else 'X'
        if board.count('') == 9:
            return 4
        best_score = -999
        move = -1
        for i in range(9):
            if board[i] == '':
                board[i] = ai_sym
                score = cls.minimax(board, 0, False, ai_sym, human_sym, -999, 999)
                board[i] = ''
                if score > best_score:
                    best_score = score
                    move = i
        return move


# --- 3. Local JSON Storage ---
class LocalStore:
    def __init__(self, path=None):
        folder = Path(os.environ.get('LOCALAPPDATA', Path.home() / '.local/share')) / 'Caro3x3Minimax'
        folder.mkdir(parents=True, exist_ok=True)
        self.path = Path(path) if path else folder / 'caro_data.json'
        self.data = {'users': {}, 'history': [], 'remember_user': ''}
        if self.path.exists():
            try:
                loaded = json.loads(self.path.read_text(encoding='utf-8'))
                self.data.update(loaded)
            except Exception:
                pass

    def _save(self):
        self.path.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding='utf-8')

    @staticmethod
    def _hash(pw):
        return hashlib.sha256(pw.encode('utf-8')).hexdigest()

    def register(self, username, password):
        u = username.strip()
        if len(u) < 2:
            return 'Tên đăng nhập tối thiểu 2 ký tự.'
        if len(password) < 4:
            return 'Mật khẩu tối thiểu 4 ký tự.'
        if u in self.data['users']:
            return 'Tên đăng nhập đã tồn tại.'
        self.data['users'][u] = {'password': self._hash(password), 'created': datetime.now().isoformat()}
        self._save()
        return None

    def login(self, username, password):
        u = username.strip()
        user = self.data['users'].get(u)
        if not user or user['password'] != self._hash(password):
            return False
        return True

    def set_remember(self, username):
        self.data['remember_user'] = username.strip() if username else ''
        self._save()

    def record_match(self, user, mode, outcome):
        self.data['history'].append({
            'user': user or 'Khách',
            'mode': mode,
            'outcome': outcome,
            'time': datetime.now().strftime('%H:%M %d/%m/%Y'),
        })
        self._save()


# --- 4. Neo-brutalist Notebook Button ---
class NotebookButton(tk.Canvas):
    def __init__(self, parent, text, command, bg_color=CARD_BG, hover_color='#F1F5F9',
                 border_color=INK, dashed=False, shadow=True, width=180, height=42,
                 subtext=None, font_bold=True):
        super().__init__(parent, width=width, height=height, bg=parent.cget('bg'),
                         highlightthickness=0, cursor='hand2', takefocus=True)
        self.text = text
        self.command = command
        self.bg_color = bg_color
        self.hover_color = hover_color
        self.border_color = border_color
        self.dashed = dashed
        self.shadow = shadow
        self.subtext = subtext
        self.font_bold = font_bold
        self.hover = False

        self.bind('<Configure>', self.draw)
        self.bind('<Enter>', lambda _e: self._set_hover(True))
        self.bind('<Leave>', lambda _e: self._set_hover(False))
        self.bind('<ButtonRelease-1>', lambda _e: self.command() if callable(self.command) else None)
        self.bind('<Return>', lambda _e: self.command() if callable(self.command) else None)

    def _set_hover(self, state):
        self.hover = state
        self.draw()

    def set_style(self, bg_color, hover_color):
        self.bg_color = bg_color
        self.hover_color = hover_color
        self.draw()

    def draw(self, _e=None):
        self.delete('all')
        w, h = max(self.winfo_width(), 20), max(self.winfo_height(), 20)
        off = 3 if self.shadow else 0
        if self.shadow:
            rounded_poly(self, 4, 4, w - 1, h - 1, 10, fill=INK, outline='')
        fill = self.hover_color if self.hover else self.bg_color
        dash = (5, 3) if self.dashed else ()
        rounded_poly(self, 1, 1, w - 1 - off, h - 1 - off, 10,
                     fill=fill, outline=self.border_color, width=2, dash=dash)
        cx, cy = (w - off) / 2, (h - off) / 2
        if self.subtext:
            self.create_text(cx, cy - 8, text=self.text, fill=INK, font=(UI_FONT, 10, 'bold'))
            self.create_text(cx, cy + 9, text=self.subtext, fill=MUTED, font=(UI_FONT, 8))
        else:
            weight = 'bold' if self.font_bold else 'normal'
            self.create_text(cx, cy, text=self.text, fill=INK, font=(UI_FONT, 10, weight))


# --- 5. Screen 1: LoginFrame ---
class LoginFrame:
    def __init__(self, app, canvas):
        self.app = app
        self.canvas = canvas
        self.tab = 'login'
        self.show_pw = tk.BooleanVar(value=False)
        self.remember_me = tk.BooleanVar(value=bool(self.app.store.data.get('remember_user')))
        self.card = None
        self.card_win = None
        self.build_card()

    def build_card(self):
        if self.card is not None:
            self.card.destroy()
        if self.card_win is not None:
            self.canvas.delete(self.card_win)

        self.card = tk.Frame(self.canvas, bg=CARD_BG, padx=26, pady=18,
                             highlightthickness=0)
        self.card_win = self.canvas.create_window(0, 0, window=self.card, anchor='n', tags='login_card')

        # Tabs
        tabs = tk.Frame(self.card, bg=CARD_BG)
        tabs.pack(fill='x', pady=(4, 12))
        tabs.columnconfigure(0, weight=1)
        tabs.columnconfigure(1, weight=1)

        login_active = self.tab == 'login'
        tr = self.app.tr
        btn_login = NotebookButton(
            tabs, tr('Đăng nhập', 'Sign in'), lambda: self.switch_tab('login'),
            bg_color='#FFF0A8' if login_active else CARD_BG,
            hover_color='#FDE68A' if login_active else '#F8FAFC',
            border_color=INK if login_active else '#94A3B8',
            dashed=not login_active,
            shadow=False, width=155, height=38, font_bold=login_active
        )
        btn_login.grid(row=0, column=0, sticky='ew', padx=(0, 8))

        btn_reg = NotebookButton(
            tabs, tr('Đăng ký', 'Sign up'), lambda: self.switch_tab('register'),
            bg_color='#FFF0A8' if not login_active else CARD_BG,
            hover_color='#FDE68A' if not login_active else '#F8FAFC',
            border_color=INK if not login_active else '#94A3B8',
            dashed=login_active,
            shadow=False, width=155, height=38, font_bold=not login_active
        )
        btn_reg.grid(row=0, column=1, sticky='ew')

        title = tr('Chào mừng trở lại', 'Welcome back') if login_active else tr('Tạo tài khoản mới', 'Create account')
        sub = tr('Đăng nhập để lưu lịch sử và tiếp tục ván đấu.', 'Sign in to save history and continue.') if login_active else tr('Đăng ký tài khoản cục bộ để lưu lịch sử.', 'Register a local account to save history.')
        tk.Label(self.card, text=title, bg=CARD_BG, fg=INK, font=(self.app.hand_font, 17, 'bold')).pack()
        tk.Label(self.card, text=sub, bg=CARD_BG, fg=MUTED, font=(UI_FONT, 9)).pack(pady=(2, 10))

        self.user_entry = self._make_input(tr('Tên đăng nhập', 'Username'), 'user', tr('Nhập tên đăng nhập của bạn', 'Enter your username'), secret=False)
        self.pass_entry = self._make_input(tr('Mật khẩu', 'Password'), 'lock', tr('Nhập mật khẩu', 'Enter password'), secret=True)
        self.confirm_entry = self._make_input(tr('Xác nhận mật khẩu', 'Confirm password'), 'lock', tr('Nhập lại mật khẩu', 'Re-enter password'), secret=True) if not login_active else None

        # Remember me + Forgot password
        opts = tk.Frame(self.card, bg=CARD_BG)
        opts.pack(fill='x', pady=(6, 4))
        if login_active:
            tk.Checkbutton(
                opts, text=tr('Ghi nhớ đăng nhập', 'Remember me'), variable=self.remember_me,
                bg=CARD_BG, fg=INK, activebackground=CARD_BG, selectcolor=CARD_BG,
                font=(UI_FONT, 9), cursor='hand2', bd=0, highlightthickness=0
            ).pack(side='left')
            forgot = tk.Label(opts, text=tr('Quên mật khẩu?', 'Forgot password?'), bg=CARD_BG, fg=BLUE,
                              font=(UI_FONT, 9, 'underline'), cursor='hand2')
            forgot.pack(side='right')
            forgot.bind('<Button-1>', lambda _e: messagebox.showinfo(
                tr('Quên mật khẩu', 'Forgot password'),
                tr('Dữ liệu tài khoản lưu cục bộ trên máy này.\nBạn có thể đăng ký tài khoản mới hoặc chọn "Tiếp tục với tư cách Khách".',
                   'Account data is stored locally on this device.\nYou can register a new account or choose "Continue as Guest".')
            ))

        remembered = self.app.store.data.get('remember_user', '')
        if login_active and remembered:
            self.user_entry.delete(0, 'end')
            self.user_entry.insert(0, remembered)
            self.user_entry.configure(fg=INK)
            self.user_entry._has_placeholder = False

        self.msg_lbl = tk.Label(self.card, text='', bg=CARD_BG, fg=RED, font=(UI_FONT, 9), anchor='w')
        self.msg_lbl.pack(fill='x', pady=(2, 4))

        cta_text = tr('ĐĂNG NHẬP', 'SIGN IN') if login_active else tr('ĐĂNG KÝ', 'SIGN UP')
        NotebookButton(
            self.card, cta_text, self.submit,
            bg_color=YELLOW, hover_color=YELLOW_HOVER, shadow=True, width=330, height=44
        ).pack(fill='x')

        # Divider "--- hoặc ---"
        div = tk.Frame(self.card, bg=CARD_BG)
        div.pack(fill='x', pady=(10, 8))
        left_line = tk.Canvas(div, height=16, bg=CARD_BG, highlightthickness=0)
        left_line.pack(side='left', fill='x', expand=True)
        left_line.bind('<Configure>', lambda e: (e.widget.delete('all'), e.widget.create_line(0, 8, e.width, 8, fill='#CBD5E1', dash=(4, 3))))
        tk.Label(div, text=tr('hoặc', 'or'), bg=CARD_BG, fg='#475569', font=(UI_FONT, 9), padx=10).pack(side='left')
        right_line = tk.Canvas(div, height=16, bg=CARD_BG, highlightthickness=0)
        right_line.pack(side='left', fill='x', expand=True)
        right_line.bind('<Configure>', lambda e: (e.widget.delete('all'), e.widget.create_line(0, 8, e.width, 8, fill='#CBD5E1', dash=(4, 3))))

        NotebookButton(
            self.card, tr('Tiếp tục với tư cách Khách', 'Continue as Guest'), self.app.enter_as_guest,
            bg_color=CARD_BG, hover_color='#F8FAFC', border_color=INK,
            dashed=True, shadow=False, width=330, height=46,
            subtext=tr('Chơi ngay không cần tài khoản', 'Play immediately without an account')
        ).pack(fill='x')

        tk.Label(
            self.card,
            text=tr('ⓘ Dữ liệu tài khoản và lịch sử đấu chỉ lưu cục bộ trên máy này.',
                    'ⓘ Account data and match history are stored locally on this device.'),
            bg=CARD_BG, fg=MUTED, font=(UI_FONT, 8), wraplength=330
        ).pack(pady=(10, 0))

        self.user_entry.focus_set()

    def _make_input(self, label_text, icon_kind, placeholder, secret=False):
        tk.Label(self.card, text=label_text, bg=CARD_BG, fg=INK, font=(UI_FONT, 9, 'bold')).pack(anchor='w', pady=(6, 3))
        box = tk.Frame(self.card, bg='#F4F6F9', padx=10, pady=7,
                       highlightbackground='#CBD5E1', highlightthickness=1)
        box.pack(fill='x')

        ic = tk.Canvas(box, width=24, height=24, bg='#F4F6F9', highlightthickness=0)
        ic.pack(side='left', padx=(0, 8))
        c_icon = '#475569'
        if icon_kind == 'user':
            ic.create_oval(7, 3, 17, 13, outline=c_icon, width=2)
            ic.create_arc(3, 14, 21, 26, start=0, extent=180, style='arc', outline=c_icon, width=2)
        elif icon_kind == 'lock':
            ic.create_rectangle(4, 10, 20, 21, outline=c_icon, width=2)
            ic.create_arc(7, 3, 17, 14, start=0, extent=180, style='arc', outline=c_icon, width=2)
            ic.create_oval(10.5, 14, 13.5, 17, fill=c_icon, outline='')

        entry = tk.Entry(box, bg='#F4F6F9', fg=INK, relief='flat', bd=0, highlightthickness=0,
                         font=(UI_FONT, 10), insertbackground=INK, show='•' if secret else '')
        entry.pack(side='left', fill='x', expand=True)
        entry.bind('<Return>', lambda _e: self.submit())

        if not secret and placeholder:
            entry._placeholder = placeholder
            entry._has_placeholder = True
            entry.insert(0, placeholder)
            entry.configure(fg='#94A3B8')

            def on_in(_e):
                box.configure(highlightbackground=INK, highlightthickness=1.5)
                if getattr(entry, '_has_placeholder', False):
                    entry.delete(0, 'end')
                    entry.configure(fg=INK)
                    entry._has_placeholder = False

            def on_out(_e):
                box.configure(highlightbackground='#CBD5E1', highlightthickness=1)
                if not entry.get():
                    entry.insert(0, placeholder)
                    entry.configure(fg='#94A3B8')
                    entry._has_placeholder = True

            entry.bind('<FocusIn>', on_in)
            entry.bind('<FocusOut>', on_out)
        else:
            entry.bind('<FocusIn>', lambda _e: box.configure(highlightbackground=INK, highlightthickness=1.5))
            entry.bind('<FocusOut>', lambda _e: box.configure(highlightbackground='#CBD5E1', highlightthickness=1))

        if secret:
            self._eye_canvas = tk.Canvas(box, width=26, height=24, bg='#F4F6F9', highlightthickness=0, cursor='hand2')
            self._eye_canvas.pack(side='right', padx=(6, 0))
            self._draw_eye()
            self._eye_canvas.bind('<Button-1>', lambda _e: self._flip_eye())
        return entry

    def _draw_eye(self):
        if not hasattr(self, '_eye_canvas') or not self._eye_canvas.winfo_exists():
            return
        c = self._eye_canvas
        c.delete('all')
        col = '#475569'
        c.create_arc(2, 5, 24, 19, start=0, extent=180, style='arc', outline=col, width=2)
        c.create_arc(2, 5, 24, 19, start=180, extent=180, style='arc', outline=col, width=2)
        c.create_oval(9.5, 8.5, 16.5, 15.5, outline=col, width=2)
        if not self.show_pw.get():
            c.create_line(4, 20, 22, 4, fill=col, width=2)

    def _flip_eye(self):
        self.show_pw.set(not self.show_pw.get())
        self._toggle_pw()
        self._draw_eye()

    def _toggle_pw(self):
        mask = '' if self.show_pw.get() else '•'
        if self.pass_entry.winfo_exists():
            self.pass_entry.configure(show=mask)
        if self.confirm_entry and self.confirm_entry.winfo_exists():
            self.confirm_entry.configure(show=mask)
        self._draw_eye()

    def switch_tab(self, tab):
        self.tab = tab
        self.build_card()
        self.app.redraw_bg()

    def submit(self):
        u = '' if getattr(self.user_entry, '_has_placeholder', False) else self.user_entry.get()
        p = self.pass_entry.get()
        if self.tab == 'register':
            if p != self.confirm_entry.get():
                self.msg_lbl.configure(text='Mật khẩu xác nhận không khớp.')
                return
            err = self.app.store.register(u, p)
            if err:
                self.msg_lbl.configure(text=err)
                return
            self.tab = 'login'
            self.build_card()
            self.app.redraw_bg()
            self.user_entry.insert(0, u.strip())
            self.msg_lbl.configure(text='Đăng ký thành công! Hãy đăng nhập.', fg=BLUE)
        else:
            if not self.app.store.login(u, p):
                self.msg_lbl.configure(text='Sai tên đăng nhập hoặc mật khẩu.', fg=RED)
                return
            self.app.store.set_remember(u if self.remember_me.get() else '')
            self.app.enter_as_user(u.strip())

    def draw_decor(self, w, h):
        c = self.canvas
        lx = 118
        tr = self.app.tr
        # Yellow highlighter tag
        c.create_rectangle(lx, 114, lx + 186, 138, fill=YELLOW, outline='', tags='bg')
        c.create_text(lx + 10, 126, anchor='w', text=tr('TƯ DUY CHIẾN THUẬT', 'TACTICAL THINKING'), fill=INK, font=(UI_FONT, 9, 'bold'), tags='bg')

        # Main title: "Mỗi nước đi," + "một chiến lược."
        c.create_text(lx, 150, anchor='nw', text=tr('Mỗi nước đi,', 'Every move,'), fill=INK, font=(self.app.hand_font, 26, 'bold'), tags='bg')
        c.create_text(lx, 198, anchor='nw', text=tr('một chiến lược.', 'a new strategy.'), fill=BLUE, font=(self.app.hand_font, 26, 'bold'), tags='bg')
        # Red wavy underline
        uy = 256
        c.create_line(lx, uy, lx + 55, uy - 4, lx + 110, uy + 4, lx + 165, uy - 4, lx + 220, uy + 4, lx + 280, uy - 1,
                      smooth=True, fill=RED, width=2.5, tags='bg')

        c.create_text(
            lx, 266, anchor='nw', fill='#334155', font=(UI_FONT, 10), tags='bg',
            text=tr('Thử thách trí tuệ với AI Minimax không thể đánh bại,\nhoặc so tài cùng bạn bè ngay trên trang vở ô ly.',
                    'Challenge the unbeatable Minimax AI,\nor compete with friends right on graph paper.')
        )

        # Decorative 3x3 board
        gx, gy, size = lx + 16, 336, 165
        step = size / 3
        for i in (1, 2):
            c.create_line(gx + i * step, gy + 4, gx + i * step, gy + size - 4, fill=INK, width=3, capstyle='round', tags='bg')
            c.create_line(gx + 4, gy + i * step, gx + size - 4, gy + i * step, fill=INK, width=3, capstyle='round', tags='bg')
        for r, col, sym in [(0, 0, 'X'), (0, 2, 'O'), (1, 1, 'O'), (2, 0, 'X'), (2, 2, 'X')]:
            draw_xo(c, sym, gx + (col + 0.5) * step, gy + (r + 0.5) * step, step * 0.24,
                    RED if sym == 'X' else BLUE, width=4, tags='bg')
        c.create_text(gx - 14, gy + 10, text='☆', fill=INK, font=(UI_FONT, 14), tags='bg')
        c.create_text(gx - 14, gy + size - 8, text='✳', fill=INK, font=(UI_FONT, 11), tags='bg')

        # 2 tilted sticky notes
        sx = gx + size + 36
        sw = 205
        # Yellow sticky note (tilted ~2 deg)
        ny1 = gy + 6
        c.create_polygon(sx + 4, ny1 + 6, sx + sw + 4, ny1 + 2, sx + sw + 2, ny1 + 66, sx + 2, ny1 + 70,
                         fill='#CBD5E1', outline='', tags='bg')
        c.create_polygon(sx, ny1 + 4, sx + sw, ny1, sx + sw - 2, ny1 + 64, sx - 2, ny1 + 68,
                         fill=YELLOW, outline=INK, width=1.5, tags='bg')
        c.create_rectangle(sx + sw / 2 - 22, ny1 - 6, sx + sw / 2 + 22, ny1 + 8,
                           fill='#FDE68A', outline='#D97706', tags='bg')
        c.create_text(sx + 14, ny1 + 34, anchor='w', fill=INK, font=(self.app.hand_font, 9), tags='bg',
                      text=tr('AI đang đợi • Độ sâu\nMinimax: Tối đa', 'AI waiting • Minimax\nDepth: Maximum'))
        c.create_line(gx + size + 8, gy + 26, sx - 10, ny1 + 24, smooth=True, arrow='first', fill=INK, width=1.5, tags='bg')

        # Blue pastel sticky note (tilted ~-2 deg)
        ny2 = ny1 + 88
        c.create_polygon(sx + 2, ny2 + 2, sx + sw + 2, ny2 + 6, sx + sw + 4, ny2 + 68, sx + 4, ny2 + 64,
                         fill='#CBD5E1', outline='', tags='bg')
        c.create_polygon(sx - 2, ny2, sx + sw - 2, ny2 + 4, sx + sw, ny2 + 66, sx, ny2 + 62,
                         fill=BLUE_PASTEL, outline=INK, width=1.5, tags='bg')
        c.create_rectangle(sx + sw - 34, ny2 - 4, sx + sw + 4, ny2 + 10,
                           fill='#E2E8F0', outline='#94A3B8', tags='bg')
        c.create_text(sx + 14, ny2 + 32, anchor='w', fill=INK, font=(self.app.hand_font, 9), tags='bg',
                      text=tr('Chế độ: 1 Người chơi /\n2 Người chơi', 'Modes: 1 Player /\n2 Players'))
        c.create_line(gx + size + 8, gy + size - 18, sx - 10, ny2 + 34, smooth=True, arrow='first', fill=INK, width=1.5, tags='bg')

        # Position Login Card + Rounded Border + 4px Hard Shadow + Top Tape
        if self.card_win is not None and self.card.winfo_exists():
            card_w = min(440, max(340, int(w * 0.35)))
            self.canvas.itemconfigure(self.card_win, width=card_w)
            self.card.update_idletasks()
            ch = self.card.winfo_reqheight()
            cx = w - 48 - card_w / 2
            cy = max(116, (h + 84 - ch) / 2)
            self.canvas.coords(self.card_win, cx, cy)
            x1, y1, x2, y2 = cx - card_w / 2 - 6, cy - 14, cx + card_w / 2 + 6, cy + ch + 8
            rounded_poly(self.canvas, x1 + 4, y1 + 4, x2 + 4, y2 + 4, 14, fill=INK, outline='', tags='bg')
            rounded_poly(self.canvas, x1, y1, x2, y2, 14, fill=CARD_BG, outline=INK, width=2, tags='bg')
            # Tilted yellow tape raised on top of the card border (above cy so card Frame never clips it)
            self.canvas.create_polygon(cx - 46, y1 - 7, cx + 44, y1 - 11, cx + 46, y1 + 8, cx - 44, y1 + 12,
                                       fill='#FCE078', outline='#D97706', tags=('bg', 'tape'))
            self.canvas.tag_raise('tape')


# --- 6. Screen 2: GameFrame (3 Columns) ---
class GameFrame:
    def __init__(self, app, canvas):
        self.app = app
        self.canvas = canvas
        self.mode = 'ai'  # 'ai' or 'pvp'
        self.board = [''] * 9
        self.turn = 'X'
        self.finished = False
        self.win_line = ()
        self.move_history = []  # list of (idx, sym)
        self.scores = {'X': 0, 'O': 0, 'draw': 0}

        self.container = tk.Frame(canvas, bg=PAPER)
        self.win_id = canvas.create_window(104, 96, window=self.container, anchor='nw', tags='game_win')
        self.build_ui()

    def build_ui(self):
        for w in self.container.winfo_children():
            w.destroy()

        self.container.columnconfigure(0, weight=26, uniform='col')
        self.container.columnconfigure(1, weight=44, uniform='col')
        self.container.columnconfigure(2, weight=30, uniform='col')
        self.container.rowconfigure(0, weight=1)

        tr = self.app.tr
        # --- Column 1: Scoreboard & Mode ---
        col1 = tk.Frame(self.container, bg=PAPER, padx=8)
        col1.grid(row=0, column=0, sticky='nsew')

        tk.Label(col1, text=tr('Bảng điểm', 'Scoreboard'), bg=PAPER, fg=INK, font=(self.app.hand_font, 16, 'bold')).pack(anchor='w', pady=(4, 8))
        self.score_box = tk.Frame(col1, bg=CARD_BG, padx=14, pady=10,
                                  highlightbackground=INK, highlightthickness=2)
        self.score_box.pack(fill='x')
        self._render_scores()

        tk.Label(col1, text=tr('Chế độ', 'Mode'), bg=PAPER, fg=INK, font=(self.app.hand_font, 14, 'bold')).pack(anchor='w', pady=(16, 6))
        self.btn_ai = NotebookButton(
            col1, tr('1 Người chơi', '1 Player'), lambda: self.set_mode('ai'),
            bg_color=YELLOW if self.mode == 'ai' else CARD_BG,
            hover_color=YELLOW_HOVER if self.mode == 'ai' else '#F1F5F9',
            width=220, height=40
        )
        self.btn_ai.pack(fill='x', pady=(0, 8))

        self.btn_pvp = NotebookButton(
            col1, tr('2 Người chơi', '2 Players'), lambda: self.set_mode('pvp'),
            bg_color=YELLOW if self.mode == 'pvp' else CARD_BG,
            hover_color=YELLOW_HOVER if self.mode == 'pvp' else '#F1F5F9',
            width=220, height=40
        )
        self.btn_pvp.pack(fill='x')

        # Tilted yellow sticky note
        note1 = tk.Canvas(col1, bg=PAPER, width=230, height=96, highlightthickness=0)
        note1.pack(anchor='w', pady=(18, 0))
        note1.create_polygon(8, 12, 224, 6, 220, 86, 4, 92, fill='#CBD5E1', outline='')
        note1.create_polygon(4, 8, 220, 2, 216, 82, 0, 88, fill=YELLOW, outline=INK, width=1.5)
        note1.create_text(14, 46, anchor='w', fill=INK, font=(self.app.hand_font, 9),
                          text=tr('Độ sâu Minimax: Tối đa\nAI không bao giờ đi sai nước.',
                                  'Minimax Depth: Max\nAI never makes a mistake.'))

        # --- Column 2: Main Board ---
        col2 = tk.Frame(self.container, bg=PAPER, padx=12)
        col2.grid(row=0, column=1, sticky='nsew')

        self.status_lbl = tk.Label(col2, text='', bg=PAPER, fg=INK, font=(self.app.hand_font, 16, 'bold'))
        self.status_lbl.pack(pady=(2, 8))

        self.board_canvas = tk.Canvas(col2, bg=CARD_BG, width=330, height=330,
                                      highlightbackground=INK, highlightthickness=2, cursor='hand2')
        self.board_canvas.pack()
        self.board_canvas.bind('<Button-1>', self.on_board_click)

        self.hint_lbl = tk.Label(col2, text='', bg=PAPER, fg=RED, font=(UI_FONT, 9, 'bold'), height=2)
        self.hint_lbl.pack(pady=(6, 4))

        actions = tk.Frame(col2, bg=PAPER)
        actions.pack(pady=(2, 0))
        NotebookButton(actions, tr('Ván mới', 'New Game'), self.new_game, bg_color=YELLOW, hover_color=YELLOW_HOVER,
                       width=145, height=40).pack(side='left', padx=(0, 12))
        NotebookButton(actions, tr('Đi lại', 'Undo'), self.undo_move, bg_color=CARD_BG, hover_color='#F1F5F9',
                       width=145, height=40).pack(side='left')

        # --- Column 3: Move History ---
        col3 = tk.Frame(self.container, bg=PAPER, padx=8)
        col3.grid(row=0, column=2, sticky='nsew')

        hist_card = tk.Frame(col3, bg=CARD_BG, padx=14, pady=12,
                             highlightbackground=INK, highlightthickness=2)
        hist_card.pack(fill='both', expand=True, pady=(4, 10))
        tk.Label(hist_card, text=tr('Lịch sử nước đi', 'Move History'), bg=CARD_BG, fg=INK,
                 font=(self.app.hand_font, 14, 'bold')).pack(anchor='w', pady=(0, 6))

        list_wrap = tk.Frame(hist_card, bg=CARD_BG)
        list_wrap.pack(fill='both', expand=True)
        self.hist_canvas = tk.Canvas(list_wrap, bg=CARD_BG, highlightthickness=0, height=250)
        scroll = ttk.Scrollbar(list_wrap, orient='vertical', command=self.hist_canvas.yview)
        self.hist_inner = tk.Frame(self.hist_canvas, bg=CARD_BG)
        self.hist_inner.bind('<Configure>', lambda _e: self.hist_canvas.configure(scrollregion=self.hist_canvas.bbox('all')))
        self.hist_canvas.create_window((0, 0), window=self.hist_inner, anchor='nw', width=240)
        self.hist_canvas.configure(yscrollcommand=scroll.set)
        self.hist_canvas.pack(side='left', fill='both', expand=True)
        scroll.pack(side='right', fill='y')

        # Tilted pastel blue sticky note
        note2 = tk.Canvas(col3, bg=PAPER, width=270, height=92, highlightthickness=0)
        note2.pack(anchor='w', pady=(4, 0))
        note2.create_polygon(4, 6, 266, 12, 262, 88, 0, 82, fill='#CBD5E1', outline='')
        note2.create_polygon(2, 2, 262, 8, 258, 84, -2, 78, fill=BLUE_PASTEL, outline=INK, width=1.5)
        note2.create_text(14, 42, anchor='w', fill=INK, font=(self.app.hand_font, 9),
                          text=tr('Mẹo: Minimax luôn chọn nước tối ưu —\nhoà đã là một thành công rồi!',
                                  'Tip: Minimax always plays optimally —\na draw is already a success!'))

        self.refresh_board()
        self.refresh_history()

    def _tally(self, count):
        if count <= 0:
            return ''
        groups = count // 5
        rem = count % 5
        return ('||||/ ' * groups + '|' * rem).strip()

    def _render_scores(self):
        for w in self.score_box.winfo_children():
            w.destroy()
        tr = self.app.tr
        p2_name = tr('Máy (O)', 'AI (O)') if self.mode == 'ai' else tr('Người chơi 2 (O)', 'Player 2 (O)')
        rows = [
            ('X', tr('Bạn (X)', 'You (X)'), RED, self.scores['X']),
            ('O', p2_name, BLUE, self.scores['O']),
            ('=', tr('Hoà', 'Draw'), MUTED, self.scores['draw']),
        ]
        for idx, (sym, label, color, val) in enumerate(rows):
            if idx > 0:
                tk.Frame(self.score_box, bg='#CBD5E1', height=1).pack(fill='x', pady=6)
            r = tk.Frame(self.score_box, bg=CARD_BG)
            r.pack(fill='x')
            tk.Label(r, text=f'{sym}  {label}', bg=CARD_BG, fg=color, font=(UI_FONT, 10, 'bold')).pack(side='left')
            tk.Label(r, text=str(val), bg=CARD_BG, fg=INK, font=(UI_FONT, 11, 'bold')).pack(side='right')
            tally = self._tally(val)
            if tally:
                tk.Label(self.score_box, text=tally, bg=CARD_BG, fg=MUTED, font=(self.app.hand_font, 9)).pack(anchor='w')

    def set_mode(self, mode):
        self.mode = mode
        self.scores = {'X': 0, 'O': 0, 'draw': 0}
        self.btn_ai.set_style(YELLOW if mode == 'ai' else CARD_BG, YELLOW_HOVER if mode == 'ai' else '#F1F5F9')
        self.btn_pvp.set_style(YELLOW if mode == 'pvp' else CARD_BG, YELLOW_HOVER if mode == 'pvp' else '#F1F5F9')
        self.new_game()

    def new_game(self):
        self.board = [''] * 9
        self.turn = 'X'
        self.finished = False
        self.win_line = ()
        self.move_history = []
        self._render_scores()
        self.refresh_board()
        self.refresh_history()

    def undo_move(self):
        if not self.move_history or self.finished:
            return
        steps = 2 if self.mode == 'ai' and len(self.move_history) >= 2 and self.turn == 'X' else 1
        for _ in range(steps):
            if self.move_history:
                idx, _ = self.move_history.pop()
                self.board[idx] = ''
                self.turn = 'O' if self.turn == 'X' else 'X'
        self.refresh_board()
        self.refresh_history()

    def on_board_click(self, event):
        if self.finished:
            return
        if self.mode == 'ai' and self.turn == 'O':
            return
        col = min(2, max(0, event.x // 110))
        row = min(2, max(0, event.y // 110))
        idx = row * 3 + col
        if self.board[idx] != '':
            return
        self.make_move(idx)
        if not self.finished and self.mode == 'ai' and self.turn == 'O':
            self.app.after(220, self.ai_turn)

    def ai_turn(self):
        if self.finished:
            return
        idx = MinimaxAI.best_move(self.board, 'O')
        if idx != -1:
            self.make_move(idx)

    def make_move(self, idx):
        self.board[idx] = self.turn
        self.move_history.append((idx, self.turn))
        winner, line = MinimaxAI.check_winner(self.board)
        if winner:
            self.finished = True
            self.win_line = line
            if winner == 'draw':
                self.scores['draw'] += 1
                self.app.store.record_match(self.app.current_user, self.mode, 'Hoà')
            else:
                self.scores[winner] += 1
                self.app.store.record_match(self.app.current_user, self.mode, f'{winner} thắng')
            self._render_scores()
        else:
            self.turn = 'O' if self.turn == 'X' else 'X'
        self.refresh_board()
        self.refresh_history()

    def refresh_board(self):
        c = self.board_canvas
        c.delete('all')
        threats = set() if self.finished else MinimaxAI.threat_cells(self.board, 'O' if self.turn == 'X' else 'X')

        for idx in range(9):
            r, col = divmod(idx, 3)
            x1, y1 = col * 110, r * 110
            x2, y2 = x1 + 110, y1 + 110
            if idx in self.win_line:
                c.create_rectangle(x1 + 3, y1 + 3, x2 - 3, y2 - 3, fill=WIN_BG, outline='')
            elif idx in threats:
                c.create_rectangle(x1 + 6, y1 + 6, x2 - 6, y2 - 6, fill=DANGER_BG, outline=RED, width=2, dash=(5, 3))

            sym = self.board[idx]
            if sym:
                draw_xo(c, sym, x1 + 55, y1 + 55, 28, RED if sym == 'X' else BLUE, width=5)

        # Thick 3x3 grid lines
        for i in (1, 2):
            c.create_line(i * 110, 10, i * 110, 320, fill=INK, width=3.5, capstyle='round')
            c.create_line(10, i * 110, 320, i * 110, fill=INK, width=3.5, capstyle='round')

        # Status & Threat hint
        tr = self.app.tr
        if self.finished:
            winner, _ = MinimaxAI.check_winner(self.board)
            if winner == 'draw':
                self.status_lbl.configure(text=tr('Kết quả: Hoà!', 'Result: Draw!'), fg=INK)
            else:
                self.status_lbl.configure(text=tr(f'[{winner}] Chiến thắng!', f'[{winner}] Wins!'), fg=RED if winner == 'X' else BLUE)
            self.hint_lbl.configure(text='')
        else:
            if self.mode == 'ai' and self.turn == 'O':
                self.status_lbl.configure(text=tr('[O] Lượt của máy...', '[O] AI thinking...'), fg=BLUE)
            else:
                self.status_lbl.configure(text=tr(f'[{self.turn}] Lượt của bạn', f'[{self.turn}] Your turn'), fg=RED if self.turn == 'X' else BLUE)
            if threats:
                opp = 'O' if self.turn == 'X' else 'X'
                self.hint_lbl.configure(text=tr(f'Ô khoanh nét đứt là nơi {opp} sắp thắng — hãy chặn ngay!',
                                                f'Dashed cell is where {opp} is about to win — block it!'))
            else:
                self.hint_lbl.configure(text='')

    def refresh_history(self):
        for w in self.hist_inner.winfo_children():
            w.destroy()
        tr = self.app.tr
        if not self.move_history:
            tk.Label(self.hist_inner, text=tr('Chưa có nước đi nào.', 'No moves yet.'), bg=CARD_BG, fg=MUTED, font=(UI_FONT, 9)).pack(anchor='w', pady=6)
            return
        for step, (idx, sym) in enumerate(self.move_history, 1):
            r, col = divmod(idx, 3)
            if step > 1:
                sep = tk.Canvas(self.hist_inner, height=2, bg=CARD_BG, highlightthickness=0)
                sep.pack(fill='x', pady=3)
                sep.create_line(0, 1, 240, 1, fill='#CBD5E1', dash=(4, 3))
            color = RED if sym == 'X' else BLUE
            move_txt = tr(f'{step}. {sym}   hàng {r + 1}, cột {col + 1}', f'{step}. {sym}   row {r + 1}, col {col + 1}')
            tk.Label(self.hist_inner, text=move_txt,
                     bg=CARD_BG, fg=color, font=(UI_FONT, 10, 'bold')).pack(anchor='w', pady=2)


# --- 7. Main App ---
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('CARO 3×3 • Minimax')
        self.geometry('1200x720')
        self.minsize(1100, 680)
        self.configure(bg=PAPER)
        self._icon_img = make_xo_icon(self)
        self.iconphoto(True, self._icon_img)
        self.hand_font = pick_hand_font(self)
        self.store = LocalStore()
        self.current_user = None
        self.lang = 'vi'
        self.screen = 'login'

        self.bg_canvas = tk.Canvas(self, bg=PAPER, highlightthickness=0)
        self.bg_canvas.pack(fill='both', expand=True)
        self.bg_canvas.bind('<Configure>', lambda _e: self.redraw_bg())

        self.active_frame = None
        self.render_screen()

    def tr(self, vi, en):
        return vi if self.lang == 'vi' else en

    def render_screen(self):
        self.bg_canvas.delete('all')
        self.active_frame = None
        if self.screen == 'login':
            self.active_frame = LoginFrame(self, self.bg_canvas)
            self._build_login_header_controls()
        else:
            self.active_frame = GameFrame(self, self.bg_canvas)
            self._build_game_header_controls()
        self.redraw_bg()

    def _build_login_header_controls(self):
        ctrl = tk.Frame(self.bg_canvas, bg=PAPER)
        lang_text = '🌐  Tiếng Việt  ▾' if self.lang == 'vi' else '🌐  English  ▾'
        lang_btn = NotebookButton(
            ctrl, lang_text, lambda: self._open_lang_menu(lang_btn),
            bg_color=CARD_BG, hover_color='#FFF0A8', width=148, height=36
        )
        lang_btn.pack(side='left', padx=(0, 8))

        NotebookButton(
            ctrl, '⚙', lambda: messagebox.showinfo(
                self.tr('Cài đặt', 'Settings'),
                self.tr('Thuật toán: Minimax (Độ sâu tối đa)\nLưu trữ: JSON cục bộ',
                        'Algorithm: Minimax (Max Depth)\nStorage: Local JSON')
            ),
            bg_color=CARD_BG, hover_color='#F1F5F9', width=40, height=36
        ).pack(side='left')
        self.bg_canvas.create_window(0, 0, window=ctrl, anchor='ne', tags='hdr_ctrl')

    def _open_lang_menu(self, anchor_widget):
        pop = tk.Toplevel(self)
        pop.overrideredirect(True)
        pop.configure(bg=INK, padx=2, pady=2)
        inner = tk.Frame(pop, bg=PAPER)
        inner.pack(fill='both', expand=True)

        for code, label in (('vi', 'Tiếng Việt'), ('en', 'English')):
            item = tk.Label(inner, text=label, bg=PAPER, fg=INK, font=(UI_FONT, 10, 'bold' if self.lang == code else 'normal'),
                            padx=16, pady=7, anchor='w', cursor='hand2', width=14)
            item.pack(fill='x')
            item.bind('<Enter>', lambda _e, w=item: w.configure(bg='#FFF0A8'))
            item.bind('<Leave>', lambda _e, w=item: w.configure(bg=PAPER))
            item.bind('<Button-1>', lambda _e, c=code: (pop.destroy(), setattr(self, 'lang', c), self.render_screen()))

        x = anchor_widget.winfo_rootx()
        y = anchor_widget.winfo_rooty() + anchor_widget.winfo_height() + 4
        pop.geometry(f'+{x}+{y}')
        pop.focus_force()
        pop.bind('<FocusOut>', lambda _e: pop.destroy())

    def _build_game_header_controls(self):
        ctrl = tk.Frame(self.bg_canvas, bg=PAPER)
        NotebookButton(
            ctrl, self.tr('← Trang chủ', '← Home'), self.go_home,
            bg_color=CARD_BG, hover_color='#F1F5F9', width=120, height=36
        ).pack(side='left', padx=(0, 10))
        badge_text = self.current_user if self.current_user else self.tr('Khách', 'Guest')
        NotebookButton(
            ctrl, badge_text, None,
            bg_color=BLUE_PASTEL, hover_color=BLUE_PASTEL, shadow=False, width=100, height=36
        ).pack(side='left')
        self.bg_canvas.create_window(0, 0, window=ctrl, anchor='ne', tags='hdr_ctrl')

    def enter_as_guest(self):
        self.current_user = None
        self.screen = 'game'
        self.render_screen()

    def enter_as_user(self, username):
        self.current_user = username
        self.screen = 'game'
        self.render_screen()

    def go_home(self):
        self.screen = 'login'
        self.render_screen()

    def redraw_bg(self):
        c = self.bg_canvas
        c.delete('bg')
        w, h = c.winfo_width(), c.winfo_height()
        if w < 20 or h < 20:
            return

        # Graph paper 24px grid
        for x in range(0, w, 24):
            c.create_line(x, 0, x, h, fill=GRID, width=1, tags='bg')
        for y in range(0, h, 24):
            c.create_line(0, y, w, y, fill=GRID, width=1, tags='bg')

        # Red vertical margin at x=85
        c.create_line(85, 0, 85, h, fill=MARGIN, width=1.5, tags='bg')

        # 3 binder punch holes
        for frac in (0.22, 0.50, 0.78):
            cy = int(h * frac)
            c.create_oval(30, cy - 12, 54, cy + 12, fill='#CBD5E1', outline='#94A3B8', width=1.5, tags='bg')
            c.create_oval(33, cy - 9, 54, cy + 12, fill='#E2E8F0', outline='', tags='bg')

        # Fixed Header
        draw_xo(c, 'X', 124, 42, 12, RED, width=4, tags='bg')
        draw_xo(c, 'O', 156, 42, 12, BLUE, width=4, tags='bg')
        c.create_text(182, 33, anchor='w', text='CARO 3×3', fill=INK, font=(self.hand_font, 19, 'bold'), tags='bg')
        c.create_text(182, 57, anchor='w',
                      text=self.tr('Tic Tac Toe • Thuật toán Minimax', 'Tic Tac Toe • Minimax Algorithm'),
                      fill=MUTED, font=(UI_FONT, 9), tags='bg')
        c.create_line(0, 84, w, 84, fill=INK, width=2, tags='bg')

        c.coords('hdr_ctrl', w - 32, 22)

        if isinstance(self.active_frame, LoginFrame):
            self.active_frame.draw_decor(w, h)
        elif isinstance(self.active_frame, GameFrame):
            c.itemconfigure(self.active_frame.win_id, width=max(w - 136, 900), height=max(h - 110, 540))

        c.tag_lower('bg')


if __name__ == '__main__':
    App().mainloop()
