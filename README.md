# Klee Desktop Pet

一个基于 PyQt6 的二次元角色桌面桌宠程序，通过静态图片配合程序动画实现角色的生命感，并接入豆包 AI API 实现角色与用户的对话功能。

## 功能特性

- 透明无边框窗口，始终置顶显示
- 角色状态系统：待机、眨眼、说话、睡觉
- 呼吸动画、眨眼动画、说话交替动画
- 空闲自动进入睡觉状态
- 气泡式聊天界面，透明底框
- 接入豆包 AI API 进行对话
- 支持窗口拖拽移动
- 右键菜单：退出、睡觉/唤醒

## 项目结构

```
klee_desktop_pet/
├── main.py              # 程序入口，主窗口逻辑
├── config.py            # 配置文件，包含 API 设置和界面参数
├── requirements.txt     # Python 依赖列表
├── README.md            # 项目说明文档
├── .env.example         # 环境变量示例文件
├── .env                 # 环境变量配置文件（需自行创建，不要提交到版本控制）
├── .gitignore           # Git 忽略规则
├── assets/              # 图片资源目录
│   ├── normal.png       # 睁眼张嘴（默认待机状态）
│   ├── blink.png        # 闭眼张嘴（眨眼/说话状态）
│   └── sleep.png        # 闭眼闭嘴（睡觉状态）
└── modules/
    ├── __init__.py
    ├── pet_widget.py    # 角色显示组件，包含动画和状态管理
    ├── chat_box.py      # 聊天框组件，气泡式对话界面
    ├── state_machine.py # 角色状态机，管理状态切换
    └── doubao_api.py    # 豆包 API 封装，异步调用
```

## 环境要求

- Python 3.8 或更高版本
- PyQt6
- requests
- python-dotenv

## 安装步骤

1. 克隆或下载本项目

2. 安装依赖：

```bash
pip install -r requirements.txt
```

3. 将角色图片放入 `assets/` 目录：

- `normal.png` - 睁眼张嘴（默认待机状态）
- `blink.png` - 闭眼张嘴（眨眼/说话状态）
- `sleep.png` - 闭眼闭嘴（睡觉状态）

4. 配置 API 密钥：

将项目根目录下的 `.env.example` 复制为 `.env`，然后编辑填入你的 API 密钥：

```bash
# 复制示例文件
cp .env.example .env
```

编辑 `.env` 文件：

```
DOUBAO_API_KEY=你的实际API密钥
CHARACTER_NAME=小可爱
```

**可用的配置项：**
- `DOUBAO_API_KEY` - 豆包 API 密钥（必填）
- `CHARACTER_NAME` - 角色名称（默认：小可爱）
- `DOUBAO_API_URL` - API 地址（默认已配置）
- `DOUBAO_MODEL` - 模型 ID（必填）

## 运行程序

```bash
python main.py
```

程序启动后，桌宠将显示在屏幕右下角。

## 操作说明

- **左键点击角色**：打开或关闭聊天框
- **左键拖拽窗口**：移动桌宠位置
- **右键菜单**：
  - 退出：关闭程序
  - 睡觉：让角色进入睡觉状态
  - 唤醒：从睡觉状态唤醒
- **聊天框**：
  - 输入消息后按 Enter 或点击发送按钮发送
  - Shift + Enter 可换行
  - 点击右上角 X 关闭聊天框

## 状态说明

| 状态 | 触发动作 | 图片表现 |
|------|----------|----------|
| 待机 | 默认状态 | 睁眼张嘴，轻微呼吸动画 |
| 眨眼 | 定时触发（约 3 秒） | 切换为闭眼张嘴，持续 0.2 秒 |
| 说话 | 发送消息后等待回复 | 睁眼和闭眼图片交替闪烁 |
| 睡觉 | 空闲 2 分钟未交互 | 显示闭眼闭嘴图片 |

## 配置说明

### .env 文件配置

通过编辑 `.env` 文件可以修改以下参数：

- `CHARACTER_NAME`：角色名称
- `DOUBAO_API_KEY`：豆包 API 密钥
- `DOUBAO_API_URL`：API 请求地址
- `DOUBAO_MODEL`：使用的模型 ID

### config.py 硬编码配置

编辑 `config.py` 文件可修改以下界面参数：

- `PET_SIZE`：角色显示尺寸（像素）
- `CHAT_BOX_WIDTH`：聊天框宽度
- `CHAT_BOX_HEIGHT`：聊天框高度

## 常见问题

**Q: 程序启动后没有显示角色图片？**
A: 请确保 `assets/` 目录下有 `normal.png`、`blink.png`、`sleep.png` 三张图片。

**Q: 聊天框显示 "API Key 未设置"？**
A: 请检查 `.env` 文件中是否正确设置了 `DOUBAO_API_KEY`，或者检查系统环境变量是否已配置。修改后需要重启程序。

**Q: 如何更换角色图片？**
A: 替换 `assets/` 目录下的对应图片文件即可，建议图片为透明背景的 PNG 格式。

**Q: 如何自定义角色名称？**
A: 在 `.env` 文件中设置 `CHARACTER_NAME=你想要的名称`，然后重启程序。

## License

本项目仅供学习交流使用。
