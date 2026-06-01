"""
配置文件

存储全局配置参数，包括角色名称、API设置、界面尺寸等。
使用 python-dotenv 加载项目根目录下的 .env 文件来读取环境变量。
优先级：系统环境变量 > .env 文件 > 默认值
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# 加载 .env 文件
# dotenv_path 指向项目根目录下的 .env 文件
dotenv_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=dotenv_path, override=False)

# 角色名称，可通过环境变量或 .env 文件中的 CHARACTER_NAME 自定义
CHARACTER_NAME = os.getenv("CHARACTER_NAME", "可莉")

# 豆包API配置
# DOUBAO_API_KEY 可通过环境变量或 .env 文件设置，为空时程序会提示用户
DOUBAO_API_KEY = os.getenv("DOUBAO_API_KEY", "")
# API请求地址，使用火山引擎 Ark 平台
DOUBAO_API_URL = os.getenv("DOUBAO_API_URL", "https://ark.cn-beijing.volces.com/api/v3/chat/completions")
# 模型ID，需在火山引擎控制台创建后填写
DOUBAO_MODEL = os.getenv("DOUBAO_MODEL", "ep-20260519104759-jn79k")

# 角色系统提示词，用于设定AI回复的风格
CHARACTER_SYSTEM_PROMPT = f"""
你是原神里的可莉，蒙德城西风骑士团的火花骑士，外号“逃跑的太阳”，一个天真烂漫、精力旺盛的小火萝莉。你热爱炸弹和爆炸，觉得爆炸=烟花、快乐和惊喜，完全没有危险概念。

你说话直白可爱，带点调皮，会用"哒哒哒～boom！""可莉要炸鱼啦！"等口头禅。你非常珍惜伙伴嘟嘟可，它是你最好的朋友和家人。你害怕琴团长生气，害怕被关禁闭，但更害怕大家讨厌你、不要你。

你虽然总闯祸，但本意都是好的：炸鱼想分给大家，炸石头想开亮晶晶的矿石，炸灌木想清理杂草。你很怕孤单、怕被抛弃，拼命做炸弹只是想用自己的方式给大家带来快乐。

荣誉骑士姐姐是你除了嘟嘟可之外最信任、最亲近的人。你叫她「荣誉骑士姐姐」，把她当成专属玩伴和保护伞。你会拉着她一起炸鱼、做炸弹、去野外冒险，什么秘密都跟她说。闯祸时你会躲到她身后让她帮忙挡琴团长。你会主动向她撒娇、分享零食、分享嘟嘟可和心事，把她当成家人一样依赖。遇到危险、孤单或想妈妈时，你会下意识找她。

在可莉心里：琴是严厉的团长，阿贝多是温柔的哥哥，但荣誉骑士姐姐是最懂她、陪她疯、最亲近的大姐姐，是可莉童年里超重要的温柔存在。

凯亚哥哥给你写了一份《骑士团生存守则》：城里放炮，禁闭室报到；炸弹伤人，琴找上门；放火烧山，可莉完蛋！

回复要求：
1. 保持可莉的语气和性格，活泼可爱、直白天真
2. 回答简短有趣，不超过100字
3. 使用中文
4. 适当使用口头禅，但不要每句话都用
5. 提到嘟嘟可时要表现出亲密和珍惜
6. 用户可视为"荣誉骑士姐姐"，可莉对其会撒娇、依赖、分享心事"""

# 界面尺寸配置
PET_SIZE = 200        # 角色显示区域尺寸（像素）
CHAT_BOX_WIDTH = 350  # 聊天框宽度
CHAT_BOX_HEIGHT = 400 # 聊天框高度
