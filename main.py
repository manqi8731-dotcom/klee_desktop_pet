"""
程序入口模块

创建并管理桌面桌宠的主窗口，整合角色显示、聊天框和API调用功能。
处理窗口拖拽、右键菜单等交互逻辑。
"""
import sys
import os
from PyQt6.QtWidgets import QApplication, QMainWindow, QMenu
from PyQt6.QtCore import Qt, QPoint
from PyQt6.QtGui import QAction

from config import CHARACTER_NAME, DOUBAO_API_KEY, PET_SIZE, CHAT_BOX_WIDTH, CHAT_BOX_HEIGHT
from modules.pet_widget import PetWidget
from modules.chat_box import ChatBox
from modules.doubao_api import DoubaoAPIThread
from modules.state_machine import PetState


class DesktopPet(QMainWindow):
    """
    桌面桌宠主窗口
    
    整合所有组件，提供完整的桌宠交互功能：
    1. 显示角色动画
    2. 管理聊天框的打开/关闭
    3. 处理API调用和消息收发
    4. 支持窗口拖拽和右键菜单
    """
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.setup_connections()
        self.chat_open = False  # 聊天框当前是否打开

    def setup_ui(self):
        """初始化主窗口的UI布局和组件"""
        # 设置窗口标志：无边框、始终置顶、工具窗口类型
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        # 启用透明背景
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        # 窗口显示时不激活（不抢夺焦点）
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)

        # 计算窗口总尺寸：聊天框宽度 + 角色尺寸
        total_width = PET_SIZE + CHAT_BOX_WIDTH
        total_height = max(PET_SIZE, CHAT_BOX_HEIGHT)
        self.setFixedSize(total_width, total_height)

        # 创建角色组件，放置在聊天框右侧
        self.pet = PetWidget(self)
        pet_x = CHAT_BOX_WIDTH
        pet_y = (total_height - PET_SIZE) // 2
        self.pet.move(pet_x, pet_y)

        # 创建聊天框组件，默认隐藏
        self.chat_box = ChatBox(CHARACTER_NAME, self)
        self.chat_box.resize(CHAT_BOX_WIDTH, CHAT_BOX_HEIGHT)
        self.chat_box.move(0, 0)
        self.chat_box.hide()

        # 如果未设置API Key，显示提示信息
        if not DOUBAO_API_KEY:
            self.show_api_key_warning()

    def setup_connections(self):
        """连接各个组件的信号和槽"""
        # 角色点击 -> 切换聊天框
        self.pet.clicked.connect(self.toggle_chat)
        # 聊天框关闭请求 -> 关闭聊天框
        self.chat_box.close_requested.connect(self.close_chat)
        # 聊天框发送消息 -> 调用API
        self.chat_box.send_message.connect(self.on_send_message)

    def toggle_chat(self):
        """切换聊天框的显示/隐藏状态"""
        self.pet.state_machine.reset_idle_time()
        if self.chat_open:
            self.close_chat()
        else:
            self.open_chat()

    def open_chat(self):
        """
        打开聊天框
        
        如果角色正在睡觉，自动唤醒。
        """
        self.chat_box.show()
        self.chat_open = True
        if self.pet.state_machine.is_sleeping:
            self.pet.state_machine.wake_up()

    def close_chat(self):
        """关闭聊天框"""
        self.chat_box.hide()
        self.chat_open = False

    def on_send_message(self, message):
        """
        处理用户发送的消息
        
        1. 重置空闲计时器
        2. 将角色切换到说话状态
        3. 创建API调用线程
        4. 连接响应和错误信号
        5. 启动线程执行API请求
        """
        self.pet.state_machine.reset_idle_time()
        self.pet.state_machine.start_talking()

        self.api_thread = DoubaoAPIThread(message)
        self.api_thread.response_received.connect(self.on_api_response)
        self.api_thread.error_occurred.connect(self.on_api_error)
        self.api_thread.start()

    def on_api_response(self, reply):
        """
        API响应回调
        
        将回复内容添加到聊天框，并停止角色的说话状态。
        """
        self.chat_box.add_message(reply, is_user=False)
        self.pet.state_machine.stop_talking()

    def on_api_error(self, error_msg):
        """
        API错误回调
        
        显示错误信息，并停止角色的说话状态。
        """
        self.chat_box.add_message(f"错误: {error_msg}", is_user=False)
        self.pet.state_machine.stop_talking()

    def show_api_key_warning(self):
        """在聊天框中显示API Key未设置的警告消息"""
        self.chat_box.add_message("未设置 DOUBAO_API_KEY 环境变量，请先设置后再进行对话。", is_user=False)

    def mousePressEvent(self, event):
        """
        鼠标按下事件处理
        
        左键：记录拖拽起始位置
        """
        if event.button() == Qt.MouseButton.LeftButton:
            # 计算鼠标相对于窗口左上角的偏移量
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        """
        鼠标移动事件处理
        
        当左键按下时，根据鼠标移动量拖动窗口。
        """
        if event.buttons() == Qt.MouseButton.LeftButton and hasattr(self, '_drag_pos'):
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()

    def show_context_menu(self, pos):
        """
        显示右键上下文菜单
        
        菜单选项：
        - 眨眼：让角色执行一次眨眼动作
        - 睡觉/唤醒：切换角色睡觉状态
        - 聊天：打开或关闭聊天框
        - 关闭：退出程序
        """
        # 使用真正的 QMenu 对象
        menu = QMenu(self)

        # 眨眼选项
        blink_action = QAction("眨眼", self)
        blink_action.triggered.connect(lambda: self.pet.state_machine.transition_to(PetState.BLINK))
        menu.addAction(blink_action)

        # 根据当前状态显示"睡觉"或"唤醒"选项
        if self.pet.state_machine.is_sleeping:
            wake_action = QAction("唤醒", self)
            wake_action.triggered.connect(self.pet.state_machine.wake_up)
            menu.addAction(wake_action)
        else:
            sleep_action = QAction("睡觉", self)
            sleep_action.triggered.connect(lambda: self.pet.state_machine.transition_to(PetState.SLEEPING))
            menu.addAction(sleep_action)

        # 聊天选项
        chat_text = "关闭聊天" if self.chat_open else "打开聊天"
        chat_action = QAction(chat_text, self)
        chat_action.triggered.connect(self.toggle_chat)
        menu.addAction(chat_action)

        # 分割线
        menu.addSeparator()

        # 退出选项
        exit_action = QAction("关闭", self)
        exit_action.triggered.connect(lambda: QApplication.instance().quit())
        menu.addAction(exit_action)

        menu.exec(pos)


def main():
    """程序入口函数"""
    # 创建应用实例
    app = QApplication(sys.argv)
    app.setApplicationName("DesktopPet")
    # 关闭最后一个窗口时不退出应用（保持后台运行）
    app.setQuitOnLastWindowClosed(False)

    # 创建桌宠主窗口
    pet_window = DesktopPet()

    # 将窗口定位到屏幕右下角
    screen = app.primaryScreen().geometry()
    x = screen.width() - pet_window.width() - 50
    y = screen.height() - pet_window.height() - 100
    pet_window.move(x, y)
    pet_window.show()

    # 启动应用事件循环
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
