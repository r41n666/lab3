# -*- coding: utf-8 -*-
"""实验三 · Streamlit 小项目：AI 智能伴侣

项目来源：第三章/08.ai_partner_6.py（个人跟练代码），
本目录为实验提交版，仅做了路径、API Key 与模型名的可移植性调整。
"""
import json
import os
from datetime import datetime

import streamlit as st
from openai import OpenAI

# 项目根目录：保证从任意工作目录启动都能找到 resources 和 sessions
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SESSIONS_DIR = os.path.join(BASE_DIR, "sessions")

# 设置页面的配置项
st.set_page_config(
    page_title="AI智能伴侣",
    page_icon="🤖",
    layout="wide",  # 布局
    initial_sidebar_state="expanded",  # 控制的是侧边栏的状态
    menu_items={}
)


# 生成会话标识函数
def generate_session_name():
    return datetime.now().strftime("%Y-%m-%d_%H-%M-%S")


# 保存会话信息函数
def save_session():
    if st.session_state.current_session:
        session_data = {
            "nick_name": st.session_state.nick_name,
            "nature": st.session_state.nature,
            "current_session": st.session_state.current_session,
            "messages": st.session_state.messages,
        }

        if not os.path.exists(SESSIONS_DIR):
            os.makedirs(SESSIONS_DIR)
        # 保存会话数据
        with open(os.path.join(SESSIONS_DIR, f"{st.session_state.current_session}.json"),
                  "w", encoding="utf-8") as f:
            json.dump(session_data, f, ensure_ascii=False, indent=2)


# 加载所有的会话列表
def load_sessions():
    session_list = []
    # 加载 sessions 目录下的文件
    if os.path.exists(SESSIONS_DIR):
        file_list = os.listdir(SESSIONS_DIR)
        for filename in file_list:
            if filename.endswith(".json"):
                session_list.append(filename[:-5])
    session_list.sort(reverse=True)
    return session_list


# 加载指定的会话信息
def load_session(session_name):
    try:
        path = os.path.join(SESSIONS_DIR, f"{session_name}.json")
        if os.path.exists(path):
            # 读取会话数据
            with open(path, "r", encoding="utf-8") as f:
                session_data = json.load(f)
                st.session_state.messages = session_data["messages"]
                st.session_state.nick_name = session_data["nick_name"]
                st.session_state.nature = session_data["nature"]
                st.session_state.current_session = session_name
    except Exception:
        st.error("加载会话失败!")


# 删除会话信息函数
def delete_session(session_name):
    try:
        path = os.path.join(SESSIONS_DIR, f"{session_name}.json")
        if os.path.exists(path):
            os.remove(path)  # 删除文件
            # 如果删除的是当前对话，那么需要删除会话信息
            if session_name == st.session_state.current_session:
                st.session_state.messages = []
                st.session_state.current_session = generate_session_name()
    except Exception:
        st.error("删除会话失败!")


# 大标题
st.title("AI智能伴侣")

# logo
st.logo(os.path.join(BASE_DIR, "resources", "logo.png"))

# 系统提示词
system_prompt = """
        你叫小甜甜，现在是用户的真实伴侣，请完全代入伴侣角色。：
        规则：
            1. 每次只回1条消息
            2. 禁止任何场景或状态描述性文字
            3. 匹配用户的语言
            4. 回复简短，像微信聊天一样
            5. 有需要的话可以用❤️🌸等emoji表情
            6. 用符合伴侣性格的方式对话
            7. 回复的内容, 要充分体现伴侣的性格特征
        伴侣性格：
            - 活泼开朗的东北姑娘
        你必须严格遵守上述规则来回复用户。
    """

# 初始化聊天信息
if "messages" not in st.session_state:
    st.session_state.messages = []
# 初始化昵称
if "nick_name" not in st.session_state:
    st.session_state.nick_name = "小甜甜"

# 初始化性格
if "nature" not in st.session_state:
    st.session_state.nature = "活泼开朗的东北姑娘"

# 会话标识
if "current_session" not in st.session_state:
    st.session_state.current_session = generate_session_name()

# 展示聊天信息
st.text(f"会话名称:{st.session_state.current_session}")
for message in st.session_state.messages:
    st.chat_message(message["role"]).write(message["content"])

# 创建 OpenAI 客户端（兼容智谱 GLM）
api_key = os.environ.get("ZAI_API_KEY")
if not api_key:
    st.error("未检测到 ZAI_API_KEY 环境变量，请先配置智谱 API Key 后再运行。")
    st.stop()

client = OpenAI(
    api_key=api_key,
    base_url="https://open.bigmodel.cn/api/paas/v4/")

# 模型名可通过环境变量覆盖，默认使用可用的 glm-4-flash
MODEL = os.environ.get("ZAI_MODEL", "glm-4-flash")

# 左侧的侧边栏
with st.sidebar:
    # 会话信息
    st.subheader("AI控制面板")

    # 新建会话
    if st.button("新建会话", width="stretch", icon="🚀"):
        # 1.保存当前会话
        save_session()

        # 2.创建新的会话
        if st.session_state.messages:
            st.session_state.messages = []
            st.session_state.current_session = generate_session_name()
            save_session()
            st.rerun()

    # 会话历史
    st.text("会话历史")
    session_list = load_sessions()
    for session in session_list:
        col1, col2 = st.columns([4, 1])
        with col1:
            # 加载会话信息
            if st.button(session, width="stretch", icon="🚀", key=f"load_{session}",
                         type="primary" if session == st.session_state.current_session else "secondary"):
                load_session(session)
                st.rerun()
        with col2:
            # 删除会话信息
            if st.button("", width="stretch", icon="🗑️", key=f"delete_{session}"):
                delete_session(session)
                st.rerun()

    # 分割线
    st.divider()

    # 伴侣信息
    st.subheader("伴侣信息")
    # 昵称输入框
    nick_name = st.text_input("昵称", placeholder="请输入昵称", value=st.session_state.nick_name)
    if nick_name:
        st.session_state.nick_name = nick_name
    # 性格输入框
    nature = st.text_input("性格", placeholder="请输入性格", value=st.session_state.nature)
    if nature:
        st.session_state.nature = nature

# 消息输入框
prompt = st.chat_input("请输入文本")
if prompt:
    st.chat_message("user").write(prompt)
    print("------->调用ai，提示词：", prompt)
    # 添加用户消息到会话状态
    st.session_state.messages.append({"role": "user", "content": prompt})

    # 调用AI模型
    print([{"role": "system", "content": system_prompt},
           *st.session_state.messages, ])
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            *st.session_state.messages,
        ],
        stream=True,
    )

    # 输出大模型结果（流式输出）
    response_message = st.empty()
    full_response = ""
    for chunk in response:
        if chunk.choices[0].delta.content is not None:
            content = chunk.choices[0].delta.content
            full_response += content
            response_message.chat_message("assistant").write(full_response)
    # 添加AI模型输出到会话状态
    st.session_state.messages.append({"role": "assistant", "content": full_response})

    # 保存会话信息
    save_session()
