import sys
import random
import sqlite3
import string
from PyQt5.QtWidgets import (QApplication, QWidget, QLabel, QMainWindow, 
                             QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton, 
                             QMessageBox, QStackedWidget, QDialog, QDialogButtonBox,
                             QCheckBox, QFrame)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QPainter, QColor, QFont

class RetroFont:
    @staticmethod
    def small():
        font = QFont('Arial', 10)
        return font
    
    @staticmethod
    def medium():
        font = QFont('Arial', 12)
        return font
    
    @staticmethod
    def large():
        font = QFont('Arial', 16)
        return font
    
    @staticmethod
    def title():
        font = QFont('Arial', 20, QFont.Bold)
        return font

class CaptchaDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('CAPTCHA Verification')
        self.setFixedSize(400, 250)
        self.setStyleSheet("""
            QDialog {
                background-color: #0a0a0a;
                color: #00ff00;
                border: 2px solid #00ff00;
            }
        """)
        
        self.captcha_text = self.generate_captcha()
        self.init_ui()
        
    def generate_captcha(self):
        characters = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
        return ''.join(random.choice(characters) for _ in range(6))
        
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        title = QLabel('ROBOT VERIFICATION')
        title.setFont(RetroFont.medium())
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #00ff00; margin-bottom: 10px;")
        layout.addWidget(title)
        
        captcha_frame = QFrame()
        captcha_frame.setFrameStyle(QFrame.Box)
        captcha_frame.setStyleSheet("""
            QFrame {
                background-color: #1a1a1a;
                border: 2px solid #00ff00;
                min-height: 60px;
            }
        """)
        
        captcha_layout = QVBoxLayout(captcha_frame)
        captcha_layout.setContentsMargins(10, 10, 10, 10)
        
        self.captcha_label = QLabel(self.captcha_text)
        self.captcha_label.setAlignment(Qt.AlignCenter)
        
        font = QFont()
        font.setFamily('Arial')
        font.setPointSize(20)
        font.setBold(True)
        font.setLetterSpacing(QFont.AbsoluteSpacing, 5)
        
        self.captcha_label.setFont(font)
        self.captcha_label.setStyleSheet("""
            QLabel {
                color: #00ff00;
                background-color: transparent;
                padding: 0px;
                margin: 0px;
            }
        """)
        
        captcha_layout.addWidget(self.captcha_label)
        layout.addWidget(captcha_frame)
        
        instruction = QLabel('Enter the code shown above:')
        instruction.setFont(RetroFont.small())
        instruction.setAlignment(Qt.AlignCenter)
        instruction.setStyleSheet("color: #00aa00;")
        layout.addWidget(instruction)
        
        self.captcha_input = QLineEdit()
        self.captcha_input.setMaxLength(6)
        self.captcha_input.setAlignment(Qt.AlignCenter)
        
        input_font = QFont()
        input_font.setFamily('Arial')
        input_font.setPointSize(12)
        input_font.setBold(True)
        
        self.captcha_input.setFont(input_font)
        self.captcha_input.setStyleSheet("""
            QLineEdit {
                background-color: #1a1a1a;
                color: #00ff00;
                border: 1px solid #00ff00;
                padding: 8px;
                margin: 5px;
            }
        """)
        layout.addWidget(self.captcha_input)
        
        buttons_layout = QHBoxLayout()
        
        refresh_btn = QPushButton('New Code')
        refresh_btn.setFont(RetroFont.small())
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #1a1a1a;
                color: #00ff00;
                border: 1px solid #00ff00;
                padding: 5px 10px;
            }
            QPushButton:hover {
                background-color: #2a2a2a;
            }
        """)
        refresh_btn.clicked.connect(self.refresh_captcha)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.setFont(RetroFont.small())
        buttons.setStyleSheet("""
            QPushButton {
                background-color: #1a1a1a;
                color: #00ff00;
                border: 1px solid #00ff00;
                padding: 5px 15px;
                min-width: 60px;
            }
            QPushButton:hover {
                background-color: #2a2a2a;
            }
        """)
        
        buttons.accepted.connect(self.verify_captcha)
        buttons.rejected.connect(self.reject)
        
        buttons_layout.addWidget(refresh_btn)
        buttons_layout.addWidget(buttons)
        layout.addLayout(buttons_layout)
        
        self.setLayout(layout)
        
    def refresh_captcha(self):
        """Обновление капчи"""
        self.captcha_text = self.generate_captcha()
        self.captcha_label.setText(self.captcha_text)
        self.captcha_input.clear()
        
    def verify_captcha(self):
        """Проверка капчи"""
        user_input = self.captcha_input.text().strip().upper().replace(' ', '')
        
        if user_input == self.captcha_text:
            self.accept()
        else:
            self.show_error()
            
    def show_error(self):
        """Показ ошибки"""
        QMessageBox.warning(self, 'Error', 'Invalid CAPTCHA code! Please try again.')
        self.refresh_captcha()

class LoginWindow(QWidget):
    def __init__(self, stacked_widget):
        super().__init__()
        self.stacked_widget = stacked_widget
        self.init_ui()
        self.init_database()
        
    def init_ui(self):
        self.setStyleSheet("background-color: #0a0a0a;")
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(40, 40, 40, 40)
        self.setLayout(layout)
        
        title_label = QLabel('PING PONG')
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFont(RetroFont.title())
        title_label.setStyleSheet("color: #00ff00; margin: 20px;")
        layout.addWidget(title_label)
        
        subtitle_label = QLabel('LOGIN')
        subtitle_label.setAlignment(Qt.AlignCenter)
        subtitle_label.setFont(RetroFont.medium())
        subtitle_label.setStyleSheet("color: #00ff00; margin: 10px;")
        layout.addWidget(subtitle_label)
        
        separator = QLabel("─" * 40)
        separator.setAlignment(Qt.AlignCenter)
        separator.setFont(RetroFont.medium())
        separator.setStyleSheet("color: #00ff00; margin: 15px;")
        layout.addWidget(separator)
        
        form_layout = QVBoxLayout()
        form_layout.setSpacing(10)
        
        login_layout = QVBoxLayout()
        login_label = QLabel('USERNAME:')
        login_label.setStyleSheet("color: white;")
        login_label.setFont(RetroFont.small())
        self.login_input = QLineEdit()
        self.login_input.setPlaceholderText('Enter username')
        self.login_input.setFont(RetroFont.small())
        self.login_input.setStyleSheet("""
            QLineEdit {
                background-color: #1a1a1a;
                color: #00ff00;
                border: 1px solid #00ff00;
                padding: 8px;
                min-height: 25px;
            }
            QLineEdit:focus {
                border: 2px solid #00ff00;
                background-color: #2a2a2a;
            }
        """)
        login_layout.addWidget(login_label)
        login_layout.addWidget(self.login_input)
        form_layout.addLayout(login_layout)
        
        password_layout = QVBoxLayout()
        password_label = QLabel('PASSWORD:')
        password_label.setStyleSheet("color: white;")
        password_label.setFont(RetroFont.small())
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText('Enter password')
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setFont(RetroFont.small())
        self.password_input.setStyleSheet("""
            QLineEdit {
                background-color: #1a1a1a;
                color: #00ff00;
                border: 1px solid #00ff00;
                padding: 8px;
                min-height: 25px;
            }
            QLineEdit:focus {
                border: 2px solid #00ff00;
                background-color: #2a2a2a;
            }
        """)
        password_layout.addWidget(password_label)
        password_layout.addWidget(self.password_input)
        form_layout.addLayout(password_layout)
        
        layout.addLayout(form_layout)
        
        self.captcha_check = QCheckBox('I am not a robot')
        self.captcha_check.setFont(RetroFont.small())
        self.captcha_check.setStyleSheet("""
            QCheckBox {
                color: #00ff00;
                spacing: 5px;
            }
            QCheckBox::indicator {
                width: 15px;
                height: 15px;
            }
            QCheckBox::indicator:unchecked {
                border: 1px solid #00ff00;
                background-color: #1a1a1a;
            }
            QCheckBox::indicator:checked {
                border: 1px solid #00ff00;
                background-color: #00ff00;
            }
        """)
        layout.addWidget(self.captcha_check)
        
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(15)
        
        self.login_button = QPushButton('LOGIN')
        self.login_button.clicked.connect(self.login)
        self.login_button.setFont(RetroFont.medium())
        self.login_button.setStyleSheet('''
            QPushButton {
                background-color: #1a1a1a;
                color: #00ff00;
                border: 2px solid #00ff00;
                padding: 10px 20px;
                min-width: 120px;
            }
            QPushButton:hover {
                background-color: #2a2a2a;
            }
            QPushButton:pressed {
                background-color: #00ff00;
                color: #0a0a0a;
            }
        ''')
        
        self.register_button = QPushButton('REGISTER')
        self.register_button.clicked.connect(self.show_register_dialog)
        self.register_button.setFont(RetroFont.medium())
        self.register_button.setStyleSheet('''
            QPushButton {
                background-color: #1a1a1a;
                color: #00ff00;
                border: 2px solid #00ff00;
                padding: 10px 20px;
                min-width: 120px;
            }
            QPushButton:hover {
                background-color: #2a2a2a;
            }
            QPushButton:pressed {
                background-color: #00ff00;
                color: #0a0a0a;
            }
        ''')
        
        buttons_layout.addWidget(self.login_button)
        buttons_layout.addWidget(self.register_button)
        layout.addLayout(buttons_layout)
        
        
    def init_database(self):
        """Инициализация базы данных"""
        self.conn = sqlite3.connect('pong2k_players.db')
        self.cursor = self.conn.cursor()
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS players (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                high_score INTEGER DEFAULT 0,
                total_games INTEGER DEFAULT 0,
                total_wins INTEGER DEFAULT 0,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        self.conn.commit()
        
        self.cursor.execute('SELECT COUNT(*) FROM players')
        if self.cursor.fetchone()[0] == 0:
            self.cursor.execute(
                'INSERT INTO players (username, password) VALUES (?, ?)',
                ('player', '1234')
            )
            self.conn.commit()
    
    def login(self):
        username = self.login_input.text().strip()
        password = self.password_input.text().strip()
        
        if not username or not password:
            self.show_retro_message('ERROR', 'Please fill all fields!')
            return
            
        if not self.captcha_check.isChecked():
            self.show_retro_message('ERROR', 'Please verify you are not a robot!')
            return
            
        captcha_dialog = CaptchaDialog(self)
        if captcha_dialog.exec_() != QDialog.Accepted:
            return
        
        self.cursor.execute(
            'SELECT * FROM players WHERE username = ? AND password = ?',
            (username, password)
        )
        
        user = self.cursor.fetchone()
        
        if user:
            self.show_retro_message('SUCCESS', f'Welcome back, {username}!')
            self.login_input.clear()
            self.password_input.clear()
            self.captcha_check.setChecked(False)
            self.stacked_widget.setCurrentIndex(1)
            self.stacked_widget.widget(1).set_player_info(user[1], user[3], user[4], user[5])
        else:
            self.show_retro_message('ERROR', 'Invalid credentials!')
            self.password_input.clear()
            self.captcha_check.setChecked(False)
    
    def show_retro_message(self, title, message):
        msg = QMessageBox()
        msg.setWindowTitle(title)
        msg.setText(message)
        msg.setFont(RetroFont.small())
        msg.setStyleSheet("""
            QMessageBox {
                background-color: #0a0a0a;
                color: #00ff00;
                border: 2px solid #00ff00;
            }
            QMessageBox QLabel {
                color: #00ff00;
            }
            QMessageBox QPushButton {
                background-color: #1a1a1a;
                color: #00ff00;
                border: 1px solid #00ff00;
                padding: 5px 15px;
                min-width: 60px;
            }
            QMessageBox QPushButton:hover {
                background-color: #2a2a2a;
            }
        """)
        msg.exec_()
    
    def show_register_dialog(self):
        dialog = RegisterDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            self.login_input.setText(dialog.username_input.text())
            self.password_input.setText(dialog.password_input.text())

class RegisterDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.setWindowTitle('REGISTER')
        self.setFixedSize(400, 300)
        self.setStyleSheet("background-color: #0a0a0a; color: #00ff00;")
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        title_label = QLabel('NEW ACCOUNT')
        title_label.setFont(RetroFont.medium())
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        username_layout = QVBoxLayout()
        username_label = QLabel('USERNAME:')
        username_label.setFont(RetroFont.small())
        self.username_input = QLineEdit()
        self.username_input.setFont(RetroFont.small())
        self.username_input.setStyleSheet("""
            QLineEdit {
                background-color: #1a1a1a;
                color: #00ff00;
                border: 1px solid #00ff00;
                padding: 8px;
            }
        """)
        username_layout.addWidget(username_label)
        username_layout.addWidget(self.username_input)
        layout.addLayout(username_layout)
        
        password_layout = QVBoxLayout()
        password_label = QLabel('PASSWORD:')
        password_label.setFont(RetroFont.small())
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setFont(RetroFont.small())
        self.password_input.setStyleSheet("""
            QLineEdit {
                background-color: #1a1a1a;
                color: #00ff00;
                border: 1px solid #00ff00;
                padding: 8px;
            }
        """)
        password_layout.addWidget(password_label)
        password_layout.addWidget(self.password_input)
        layout.addLayout(password_layout)
        
        confirm_layout = QVBoxLayout()
        confirm_label = QLabel('CONFIRM PASSWORD:')
        confirm_label.setFont(RetroFont.small())
        self.confirm_input = QLineEdit()
        self.confirm_input.setEchoMode(QLineEdit.Password)
        self.confirm_input.setFont(RetroFont.small())
        self.confirm_input.setStyleSheet("""
            QLineEdit {
                background-color: #1a1a1a;
                color: #00ff00;
                border: 1px solid #00ff00;
                padding: 8px;
            }
        """)
        confirm_layout.addWidget(confirm_label)
        confirm_layout.addWidget(self.confirm_input)
        layout.addLayout(confirm_layout)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.setFont(RetroFont.small())
        buttons.setStyleSheet("""
            QPushButton {
                background-color: #1a1a1a;
                color: #00ff00;
                border: 1px solid #00ff00;
                padding: 5px 15px;
                min-width: 60px;
            }
            QPushButton:hover {
                background-color: #2a2a2a;
            }
        """)
        buttons.accepted.connect(self.register)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        
        self.setLayout(layout)
    
    def register(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        confirm = self.confirm_input.text().strip()
        
        if not username or not password:
            self.parent.show_retro_message('ERROR', 'Fill all fields!')
            return
            
        if password != confirm:
            self.parent.show_retro_message('ERROR', 'Passwords do not match!')
            return
            
        if len(password) < 4:
            self.parent.show_retro_message('ERROR', 'Password too short!')
            return
            
        try:
            self.parent.cursor.execute(
                'INSERT INTO players (username, password) VALUES (?, ?)',
                (username, password)
            )
            self.parent.conn.commit()
            self.parent.show_retro_message('SUCCESS', 'Registration complete!')
            self.accept()
        except sqlite3.IntegrityError:
            self.parent.show_retro_message('ERROR', 'Username exists!')

class PongGame(QWidget):
    def __init__(self, stacked_widget):
        super().__init__()
        self.stacked_widget = stacked_widget
        self.player_name = "GUEST"
        self.high_score = 0
        self.total_games = 0
        self.total_wins = 0
        self.init_game()
        
    def init_game(self):
        self.setFixedSize(800, 600)
        self.setStyleSheet("background-color: #000000;")
        
        self.paddle_height = 80
        self.paddle_width = 12
        self.ball_size = 10
        self.player_y = 260
        self.ai_y = 260
        self.ball_x, self.ball_y = 400, 300
        self.ball_speed_x, self.ball_speed_y = 4, 3
        self.player_score = 0
        self.ai_score = 0
        self.game_active = False
        
        self.ai_speed = 3
        self.ai_error = 0.2
        
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_game)
        
        self.setup_ui()
        
    def setup_ui(self):
        self.player_info = QLabel(self)
        self.player_info.setFont(RetroFont.small())
        self.player_info.setStyleSheet("color: #00ff00; background-color: transparent;")
        self.player_info.setGeometry(10, 10, 400, 20)
        
        self.score_display = QLabel(self)
        self.score_display.setFont(RetroFont.large())
        self.score_display.setStyleSheet("color: #00ff00; background-color: transparent;")
        self.score_display.setGeometry(0, 40, 800, 40)
        self.score_display.setAlignment(Qt.AlignCenter)
        
        self.exit_btn = QPushButton('EXIT', self)
        self.exit_btn.setGeometry(700, 550, 80, 30)
        self.exit_btn.setFont(RetroFont.small())
        self.exit_btn.setStyleSheet('''
            QPushButton {
                background-color: #1a1a1a;
                color: #00ff00;
                border: 1px solid #00ff00;
                padding: 5px;
            }
            QPushButton:hover {
                background-color: #2a2a2a;
            }
        ''')
        self.exit_btn.clicked.connect(self.exit_game)
        
        self.message = QLabel('CLICK TO START', self)
        self.message.setFont(RetroFont.medium())
        self.message.setStyleSheet("""
            QLabel {
                color: #00ff00;
                background-color: rgba(10, 10, 10, 200);
                padding: 20px;
                border: 2px solid #00ff00;
            }
        """)
        self.message.setAlignment(Qt.AlignCenter)
        self.message.setGeometry(250, 250, 300, 80)
        
        self.update_display()
        
    def set_player_info(self, username, high_score, total_games, total_wins):
        self.player_name = username
        self.high_score = high_score
        self.total_games = total_games
        self.total_wins = total_wins
        self.update_display()
        self.message.show()
        
    def update_display(self):
        self.player_info.setText(
            f"PLAYER: {self.player_name} | HIGH: {self.high_score} | WINS: {self.total_wins}/{self.total_games}"
        )
        self.score_display.setText(f"{self.player_score} : {self.ai_score}")
        
    def mousePressEvent(self, event):
        if not self.game_active:
            self.game_active = True
            self.message.hide()
            self.timer.start(16)
            
    def mouseMoveEvent(self, event):
        if self.game_active:
            self.player_y = event.y() - self.paddle_height // 2
            self.player_y = max(0, min(600 - self.paddle_height, self.player_y))
            
    def update_game(self):
        if not self.game_active:
            return
            
        self.ball_x += self.ball_speed_x
        self.ball_y += self.ball_speed_y
        
        if self.ball_y <= 0 or self.ball_y >= 600 - self.ball_size:
            self.ball_speed_y = -self.ball_speed_y
            
        if random.random() > self.ai_error:
            target_y = self.ball_y - self.paddle_height // 2
            if self.ai_y < target_y:
                self.ai_y += min(self.ai_speed, target_y - self.ai_y)
            elif self.ai_y > target_y:
                self.ai_y -= min(self.ai_speed, self.ai_y - target_y)
                
        self.ai_y = max(0, min(600 - self.paddle_height, self.ai_y))
            
        if (self.ball_x <= 30 and 
            self.ball_y + self.ball_size >= self.player_y and 
            self.ball_y <= self.player_y + self.paddle_height):
            self.ball_speed_x = abs(self.ball_speed_x)
            self.ball_speed_y += random.uniform(-1, 1)
            
        if (self.ball_x >= 770 and 
            self.ball_y + self.ball_size >= self.ai_y and 
            self.ball_y <= self.ai_y + self.paddle_height):
            self.ball_speed_x = -abs(self.ball_speed_x)
            self.ball_speed_y += random.uniform(-1, 1)
            
        if self.ball_x < 0:
            self.ai_score += 1
            self.reset_ball()
        if self.ball_x > 800:
            self.player_score += 1
            if self.player_score > self.high_score:
                self.high_score = self.player_score
            self.reset_ball()
            
        if self.player_score >= 5 or self.ai_score >= 5:
            self.end_game()
            
        self.update_display()
        self.update()
        
    def reset_ball(self):
        self.ball_x, self.ball_y = 400, 300
        self.ball_speed_x = random.choice([-4, 4])
        self.ball_speed_y = random.uniform(-3, 3)
        
    def end_game(self):
        self.timer.stop()
        self.game_active = False
        
        conn = sqlite3.connect('pong2k_players.db')
        cursor = conn.cursor()
        
        won = self.player_score > self.ai_score
        new_wins = self.total_wins + 1 if won else self.total_wins
        
        cursor.execute('''
            UPDATE players SET 
            high_score = MAX(high_score, ?),
            total_games = total_games + 1,
            total_wins = ?
            WHERE username = ?
        ''', (self.high_score, new_wins, self.player_name))
        conn.commit()
        conn.close()
        
        self.total_games += 1
        if won:
            self.total_wins += 1
        
        winner = "YOU" if won else "COMPUTER"
        self.message.setText(f'GAME OVER - {winner} WINS!\n\nFINAL SCORE: {self.player_score}-{self.ai_score}\n\nCLICK TO PLAY AGAIN')
        self.message.show()
        
        self.player_score = 0
        self.ai_score = 0
        self.reset_ball()
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, False)
        
        painter.fillRect(0, 0, self.width(), self.height(), QColor(0, 0, 0))
        
        painter.setPen(QColor(0, 255, 0))
        for i in range(0, 600, 20):
            painter.fillRect(399, i, 2, 10, QColor(0, 255, 0))
        
        painter.fillRect(20, int(self.player_y), self.paddle_width, self.paddle_height, QColor(0, 255, 0))
        painter.fillRect(768, int(self.ai_y), self.paddle_width, self.paddle_height, QColor(0, 255, 0))
        
        painter.fillRect(int(self.ball_x), int(self.ball_y), self.ball_size, self.ball_size, QColor(0, 255, 0))
        
        painter.setPen(QColor(0, 255, 0))
        painter.drawRect(0, 0, 799, 599)
        
    def exit_game(self):
        self.timer.stop()
        self.stacked_widget.setCurrentIndex(0)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('PING PONG')
        self.setFixedSize(800, 600)
        self.setStyleSheet("background-color: #0a0a0a;")
        
        self.stacked_widget = QStackedWidget()
        self.setCentralWidget(self.stacked_widget)
        
        self.login_window = LoginWindow(self.stacked_widget)
        self.stacked_widget.addWidget(self.login_window)
        
        self.game_window = PongGame(self.stacked_widget)
        self.stacked_widget.addWidget(self.game_window)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    main_window = MainWindow()
    main_window.show()
    
    sys.exit(app.exec_())