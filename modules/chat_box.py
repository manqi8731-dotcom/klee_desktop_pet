"""
聊天框组件模块

实现悬浮式聊天窗口，包含气泡式消息显示、输入框和发送按钮。
聊天框底框透明，消息以气泡样式区分用户和角色。
"""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, QPushButton,
                              QListWidget, QListWidgetItem, QLabel)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont


class ChatBubble(QLabel):
    """
    聊天气泡组件
    
    用于显示单条消息，根据发送者不同使用不同的颜色样式。
    用户消息显示为蓝色气泡（靠右对齐），角色消息显示为粉色气泡（靠左对齐）。
    """
    def __init__(self, text, is_user=True, parent=None):
        super().__init__(text, parent)
        self.is_user = is_user
        self.setWordWrap(True)  # 启用文本自动换行
        self.setMaximumWidth(280)  # 限制气泡最大宽度

        if is_user:
            # 用户消息样式：蓝色背景，白色文字，右对齐
            self.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.setStyleSheet("""
                QLabel {
                    background-color: rgba(74, 144, 226, 0.8);
                    color: white;
                    border-radius: 12px;
                    padding: 10px;
                    margin: 4px;
                    font-size: 13px;
                }
            """)
        else:
            # 角色消息样式：粉色背景，深色文字，左对齐
            self.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
            self.setStyleSheet("""
                QLabel {
                    background-color: rgba(255, 182, 193, 0.8);
                    color: #333;
                    border-radius: 12px;
                    padding: 10px;
                    margin: 4px;
                    font-size: 13px;
                }
            """)


class ChatBox(QWidget):
    """
    聊天框组件
    
    提供完整的聊天交互界面，包括：
    1. 标题栏和关闭按钮
    2. 消息列表区域（使用QListWidget + 自定义气泡组件）
    3. 文本输入框和发送按钮
    
    聊天框为悬浮窗口，背景半透明，通过信号与外部交互。
    """
    # 用户发送消息时发出的信号
    send_message = pyqtSignal(str)
    # 请求关闭聊天框时发出的信号
    close_requested = pyqtSignal()

    def __init__(self, character_name="小可莉", parent=None):
        super().__init__(parent)
        self.character_name = character_name
        self.setup_ui()

    def setup_ui(self):
        """初始化聊天框的UI布局和样式"""
        # 设置窗口标志：无边框、工具窗口类型
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.resize(350, 400)

        # 主布局
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # 容器部件，用于应用半透明圆角背景
        container = QWidget(self)
        container.setStyleSheet("""
            QWidget {
                background-color: rgba(255, 255, 255, 0.3);
                border-radius: 15px;
            }
        """)

        layout = QVBoxLayout(container)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(5)

        # --- 标题栏 ---
        title_bar = QHBoxLayout()
        title_label = QLabel(f"与 {self.character_name} 聊天")
        title_label.setStyleSheet("color: white; font-size: 14px; font-weight: bold;")
        title_bar.addWidget(title_label)
        title_bar.addStretch()  # 弹性空间，将关闭按钮推到右侧

        # 关闭按钮
        close_btn = QPushButton("x")
        close_btn.setFixedSize(24, 24)
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 100, 100, 0.7);
                color: white;
                border: none;
                border-radius: 12px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(255, 80, 80, 0.9);
            }
        """)
        close_btn.clicked.connect(self.close_requested.emit)
        title_bar.addWidget(close_btn)
        layout.addLayout(title_bar)

        # --- 消息列表 ---
        self.message_list = QListWidget()
        self.message_list.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.message_list.setSpacing(5)
        self.message_list.setStyleSheet("""
            QListWidget {
                background-color: transparent;
                border: none;
                outline: none;
            }
            QListWidget::item {
                background-color: transparent;
            }
        """)
        layout.addWidget(self.message_list)

        # --- 输入区域 ---
        input_layout = QHBoxLayout()
        
        # 文本输入框
        self.input_field = QTextEdit()
        self.input_field.setFixedHeight(50)
        self.input_field.setPlaceholderText("输入消息...")
        self.input_field.setStyleSheet("""
            QTextEdit {
                background-color: rgba(255, 255, 255, 0.6);
                border-radius: 10px;
                padding: 8px;
                font-size: 13px;
            }
        """)
        input_layout.addWidget(self.input_field)

        # 发送按钮
        send_btn = QPushButton("发送")
        send_btn.setFixedWidth(60)
        send_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(74, 144, 226, 0.8);
                color: white;
                border: none;
                border-radius: 10px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(74, 144, 226, 1);
            }
        """)
        send_btn.clicked.connect(self.on_send)
        input_layout.addWidget(send_btn)
        layout.addLayout(input_layout)

        main_layout.addWidget(container)

    def add_message(self, text, is_user=True):
        """
        向聊天框添加一条消息
        
        参数:
            text: 消息文本内容
            is_user: True表示用户消息，False表示角色消息
        """
        item = QListWidgetItem()
        bubble = ChatBubble(text, is_user)

        # 根据气泡内容设置列表项大小
        height = bubble.sizeHint().height() + 20
        item.setSizeHint(bubble.sizeHint())

        # 设置对齐方式
        if is_user:
            item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
        else:
            item.setTextAlignment(Qt.AlignmentFlag.AlignLeft)

        # 添加消息到列表并自动滚动到底部
        self.message_list.addItem(item)
        self.message_list.setItemWidget(item, bubble)
        self.message_list.scrollToBottom()

    def on_send(self):
        """处理发送按钮点击事件"""
        text = self.input_field.toPlainText().strip()
        if text:
            self.add_message(text, is_user=True)
            self.input_field.clear()
            self.send_message.emit(text)

    def keyPressEvent(self, event):
        """
        键盘事件处理
        
        支持快捷键：
        - Enter: 发送消息
        - Shift + Enter: 换行
        """
        if event.key() == Qt.Key.Key_Return or event.key() == Qt.Key.Key_Enter:
            if not event.modifiers() & Qt.KeyboardModifier.ShiftModifier:
                self.on_send()
                return
        super().keyPressEvent(event)
