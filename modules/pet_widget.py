"""
角色显示组件模块

负责加载角色图片、管理动画效果（眨眼、说话交替）以及处理用户点击事件。
根据状态机发出的状态变化信号切换显示的图片。
"""
import os
from PyQt6.QtWidgets import QLabel
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QPixmap, QPainter
from config import PET_SIZE
from modules.state_machine import PetState, PetStateMachine


class PetWidget(QLabel):
    """
    角色显示组件
    
    继承自QLabel，负责：
    1. 加载并显示角色图片
    2. 根据角色状态切换不同的图片
    3. 实现呼吸动画效果（待机时的轻微缩放）
    4. 响应用户点击事件
    """
    # 用户点击角色时发出的信号
    clicked = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        # 设置固定尺寸和透明背景
        self.setFixedSize(PET_SIZE, PET_SIZE)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # 创建状态机实例，监听状态变化
        self.state_machine = PetStateMachine(self)
        self.state_machine.state_changed.connect(self.on_state_changed)

        # 存储三张原始图片，key为状态名，value为QPixmap对象
        self.original_images = {
            "normal": None,
            "blink": None,
            "sleep": None
        }
        self.current_pixmap = None    # 当前显示的图片（经过缩放处理）

        self.load_images()
        self.setup_animations()

    def load_images(self):
        """
        从assets目录加载角色图片
        
        期望的图片文件：
        - normal.png: 睁眼张嘴（待机状态）
        - blink.png: 闭眼张嘴（眨眼/说话状态）
        - sleep.png: 闭眼闭嘴（睡觉状态）
        
        图片加载后会保存为QPixmap对象，不进行缩放。
        缩放操作在显示时根据需要进行。
        """
        # 计算assets目录的绝对路径
        assets_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")

        image_files = {
            "normal": os.path.join(assets_dir, "normal.png"),
            "blink": os.path.join(assets_dir, "blink.png"),
            "sleep": os.path.join(assets_dir, "sleep.png")
        }

        # 遍历加载每张图片
        for key, path in image_files.items():
            if os.path.exists(path):
                pixmap = QPixmap(path)
                if not pixmap.isNull():
                    self.original_images[key] = pixmap

        # 设置初始显示的图片
        if self.original_images["normal"]:
            self.current_pixmap = self.get_scaled_pixmap(self.original_images["normal"])

    def setup_animations(self):
        """
        初始化所有动画定时器
        
        包含三个定时器：
        1. blink_timer: 控制眨眼间隔
        2. talking_timer: 控制说话时图片切换频率
        3. idle_timer: 累计空闲时间，每秒触发一次
        """
        # 眨眼定时器：初始间隔3秒
        self.blink_timer = QTimer(self)
        self.blink_timer.timeout.connect(self.do_blink)
        self.blink_timer.setInterval(3000)
        self.blink_timer.start()

        # 说话动画定时器：每200毫秒切换一次图片
        self.talking_timer = QTimer(self)
        self.talking_timer.timeout.connect(self.update_talking_frame)
        self.talking_timer.setInterval(200)

        # 空闲计时器：每秒累加空闲时间
        self.idle_timer = QTimer(self)
        self.idle_timer.timeout.connect(self.on_idle_tick)
        self.idle_timer.setInterval(1000)
        self.idle_timer.start()

    def on_idle_tick(self):
        """空闲计时器回调，通知状态机增加空闲时间"""
        self.state_machine.increment_idle_time()

    def on_state_changed(self, state):
        """
        状态变化回调函数
        
        根据不同的状态执行相应的操作：
        - IDLE: 启动眨眼和呼吸动画，显示正常图片
        - BLINK: 显示眨眼图片，200ms后自动恢复
        - TALKING: 停止眨眼，启动说话动画
        - SLEEPING: 停止所有动画，显示睡觉图片
        """
        if state == PetState.IDLE:
            self.blink_timer.start()
            self.talking_timer.stop()
            self.show_normal_image()

        elif state == PetState.BLINK:
            self.show_blink_image()
            # 200毫秒后自动退出眨眼状态
            QTimer.singleShot(200, self.after_blink)

        elif state == PetState.TALKING:
            self.blink_timer.stop()
            self.talking_timer.start()

        elif state == PetState.SLEEPING:
            self.blink_timer.stop()
            self.talking_timer.stop()
            self.show_sleep_image()

    def after_blink(self):
        """眨眼结束后恢复到待机状态"""
        if self.state_machine.current_state == PetState.BLINK:
            self.state_machine.transition_to(PetState.IDLE)

    def do_blink(self):
        """
        执行眨眼动作
        
        仅在待机状态下才会眨眼，眨眼后重置定时器间隔。
        """
        if self.state_machine.current_state == PetState.IDLE:
            self.state_machine.transition_to(PetState.BLINK)
            # 设置下一次眨眼的间隔时间（2~5秒）
            self.blink_timer.setInterval(2000 + int(3000 * 0.5))

    def update_talking_frame(self):
        """
        更新说话时的显示帧
        
        根据状态机返回的索引，在两张图片之间切换，
        模拟角色说话时嘴巴开合的效果。
        """
        idx = self.state_machine.get_talking_image_index()
        if idx == 0:
            self.show_normal_image()
        else:
            self.show_blink_image()

    def get_scaled_pixmap(self, original_pixmap, scale_factor=1.0):
        """
        获取缩放后的图片
        
        参数:
            original_pixmap: 原始图片
            scale_factor: 缩放比例，1.0为原始大小
        
        返回:
            缩放后的QPixmap对象
        """
        size = int(PET_SIZE * scale_factor)
        return original_pixmap.scaled(
            size, size,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )

    def show_normal_image(self):
        """显示正常待机图片"""
        if self.original_images["normal"]:
            self.current_pixmap = self.get_scaled_pixmap(self.original_images["normal"])
            self.update()

    def show_blink_image(self):
        """
        显示眨眼图片
        
        如果没有blink.png，则回退到正常图片。
        """
        if self.original_images["blink"]:
            self.current_pixmap = self.get_scaled_pixmap(self.original_images["blink"])
            self.update()
        else:
            self.show_normal_image()

    def show_sleep_image(self):
        """显示睡觉图片"""
        if self.original_images["sleep"]:
            self.current_pixmap = self.get_scaled_pixmap(self.original_images["sleep"])
            self.update()

    def paintEvent(self, event):
        """
        重绘事件
        
        将当前图片居中绘制到组件上。
        如果没有加载到图片，则不执行绘制。
        """
        if not self.current_pixmap:
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

        # 计算居中位置
        pw = self.current_pixmap.width()
        ph = self.current_pixmap.height()
        x = (self.width() - pw) // 2
        y = (self.height() - ph) // 2

        painter.drawPixmap(x, y, self.current_pixmap)

    def mousePressEvent(self, event):
        """鼠标按下事件，左键点击时发出clicked信号，右键传递给父窗口显示菜单"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
            # 手动将事件传递给父窗口以支持拖动
            parent_window = self.window()
            if parent_window and hasattr(parent_window, 'mousePressEvent'):
                parent_window.mousePressEvent(event)
        elif event.button() == Qt.MouseButton.RightButton:
            parent_window = self.window()
            if parent_window and hasattr(parent_window, 'show_context_menu'):
                parent_window.show_context_menu(event.globalPosition().toPoint())
            event.accept()
