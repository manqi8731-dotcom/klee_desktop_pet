"""
角色状态机模块

管理角色的各种状态及其切换逻辑。
状态包括：待机(IDLE)、眨眼(BLINK)、说话(TALKING)、睡觉(SLEEPING)。
"""
from enum import Enum
from PyQt6.QtCore import QObject, pyqtSignal
import random


class PetState(Enum):
    """角色状态枚举"""
    IDLE = "idle"          # 待机状态
    BLINK = "blink"        # 眨眼状态
    TALKING = "talking"    # 说话状态
    SLEEPING = "sleeping"  # 睡觉状态


class PetStateMachine(QObject):
    """
    角色状态机
    
    负责管理角色的状态切换，当状态变化时发出 state_changed 信号。
    同时维护空闲计时器，超过阈值后自动进入睡觉状态。
    """
    # 状态变化信号，携带新的状态
    state_changed = pyqtSignal(PetState)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._current_state = PetState.IDLE       # 初始状态为待机
        self._idle_seconds = 0                    # 空闲时间累计（秒）
        self._idle_threshold = 120                # 进入睡觉的空闲阈值（秒）

    @property
    def current_state(self):
        """获取当前状态"""
        return self._current_state

    @property
    def is_talking(self):
        """判断是否正在说话"""
        return self._current_state == PetState.TALKING

    @property
    def is_sleeping(self):
        """判断是否正在睡觉"""
        return self._current_state == PetState.SLEEPING

    def set_idle_threshold(self, seconds):
        """设置进入睡觉状态的空闲时间阈值（秒）"""
        self._idle_threshold = seconds

    def reset_idle_time(self):
        """重置空闲计时器，由用户交互(如点击角色、发送消息)时调用"""
        self._idle_seconds = 0

    def increment_idle_time(self):
        """
        增加空闲时间，由外部定时器每秒调用一次。
        当累计时间超过阈值且当前不在说话或睡觉时，自动切换到睡觉状态。
        """
        self._idle_seconds += 1
        if (self._idle_seconds >= self._idle_threshold
                and self._current_state != PetState.SLEEPING
                and self._current_state != PetState.TALKING):
            self.transition_to(PetState.SLEEPING)

    def transition_to(self, state):
        """
        切换到指定状态。
        如果目标状态与当前状态相同则不执行切换。
        状态切换成功后发出 state_changed 信号。
        """
        if self._current_state == state:
            return

        self._current_state = state
        self.state_changed.emit(state)

    def wake_up(self):
        """唤醒角色，切换到待机状态"""
        self.transition_to(PetState.IDLE)

    def start_talking(self):
        """开始说话，切换到说话状态"""
        self.transition_to(PetState.TALKING)

    def stop_talking(self):
        """停止说话，回到待机状态"""
        self.transition_to(PetState.IDLE)

    def get_talking_image_index(self):
        """
        获取说话时使用的图片索引。
        返回 0 或 1，用于在两张图片之间随机切换，模拟说话效果。
        """
        return random.randint(0, 1)
