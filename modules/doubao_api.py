"""
豆包API封装模块

提供与豆包AI服务的交互功能。
使用独立线程执行API请求，避免阻塞UI主线程。
"""
import requests
from PyQt6.QtCore import QObject, pyqtSignal, QThread
from config import DOUBAO_API_KEY, DOUBAO_API_URL, DOUBAO_MODEL, CHARACTER_SYSTEM_PROMPT


class DoubaoAPI(QObject):
    """
    豆包API客户端
    
    负责向豆包服务发送对话请求并接收回复。
    通过信号机制通知调用方响应结果或错误信息。
    """
    # 收到API回复时发出的信号
    response_received = pyqtSignal(str)
    # 发生错误时发出的信号
    error_occurred = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.api_key = DOUBAO_API_KEY
        self.api_url = DOUBAO_API_URL
        self.model = DOUBAO_MODEL

    def send_message(self, user_message):
        """
        发送用户消息到豆包API
        
        参数:
            user_message: 用户输入的文本消息
            
        流程:
            1. 检查API Key是否已设置
            2. 构造HTTP请求头和请求体
            3. 发送POST请求
            4. 解析响应并通过信号返回结果
        """
        if not self.api_key:
            self.error_occurred.emit("API Key 未设置，请设置环境变量 DOUBAO_API_KEY")
            return

        # 构造请求头，包含认证信息
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        # 构造请求体，包含系统提示词和用户消息
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": CHARACTER_SYSTEM_PROMPT},
                {"role": "user", "content": user_message}
            ],
            "stream": False,      # 不使用流式响应
            "max_tokens": 300,    # 限制回复长度
            "temperature": 0.8    # 控制回复的创造性
        }

        try:
            # 发送HTTP POST请求，设置30秒超时
            response = requests.post(self.api_url, headers=headers, json=payload, timeout=30)
            response.raise_for_status()  # 检查HTTP状态码
            data = response.json()

            # 从响应中提取AI回复内容
            if "choices" in data and len(data["choices"]) > 0:
                reply = data["choices"][0]["message"]["content"]
                self.response_received.emit(reply)
            else:
                self.error_occurred.emit("API 返回格式异常")

        except requests.exceptions.RequestException as e:
            # 网络请求异常
            self.error_occurred.emit(f"请求失败: {str(e)}")
        except Exception as e:
            # 其他未知异常
            self.error_occurred.emit(f"未知错误: {str(e)}")


class DoubaoAPIThread(QThread):
    """
    豆包API异步调用线程
    
    在独立线程中执行API请求，防止阻塞UI主线程。
    封装了 DoubaoAPI 类，将信号转发给外部调用者。
    """
    # 转发API回复信号
    response_received = pyqtSignal(str)
    # 转发API错误信号
    error_occurred = pyqtSignal(str)

    def __init__(self, user_message):
        super().__init__()
        self.user_message = user_message
        # 创建API客户端实例
        self.api = DoubaoAPI()
        # 将API客户端的信号转发到本线程的信号
        self.api.response_received.connect(self.response_received.emit)
        self.api.error_occurred.connect(self.error_occurred.emit)

    def run(self):
        """线程入口点，执行API调用"""
        self.api.send_message(self.user_message)
