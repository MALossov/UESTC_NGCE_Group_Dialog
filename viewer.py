import streamlit as st
import pandas as pd
import os
import datetime
import textwrap


@st.cache_data
def load_data(file_source):
    """
    带缓存的数据加载函数。
    """
    try:
        df = pd.read_csv(file_source)
        # 确保 senderQQnumber 是字符串类型，以便进行判断
        if "senderQQnumber" in df.columns:
            df["senderQQnumber"] = df["senderQQnumber"].astype(str)
        # 转换时间列为datetime对象，便于日期筛选
        if "时间" in df.columns:
            df["时间"] = pd.to_datetime(df["时间"])
            df["日期"] = df["时间"].dt.date
        return df
    except Exception as e:
        st.error(f"文件读取失败: {e}")
        return None


def main():
    """
    Streamlit 应用主函数。
    """
    # 初始化会话状态
    if "page_number" not in st.session_state:
        st.session_state.page_number = 1

    # 初始化搜索词状态
    if "search_term" not in st.session_state:
        st.session_state.search_term = ""

    st.set_page_config(
        page_title="UESTC工程硕博(NGCEs)交流群聊天记录一览",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    # --- 数据加载 ---
    default_file_path = "1_fake.csv"
    df = None

    # 自动加载默认CSV文件
    if os.path.exists(default_file_path):
        with st.spinner(f"正在加载默认文件: {default_file_path}..."):
            df = load_data(default_file_path)

    # 移到侧边栏，默认隐藏
    with st.sidebar.expander("上传其他CSV文件"):
        uploaded_file = st.file_uploader("选择一个CSV文件", type=["csv"])
        if uploaded_file is not None:
            df = load_data(uploaded_file)

    if df is None:
        st.error(
            f"无法加载数据。请确保名为 `{default_file_path}` 的文件存在于应用目录下，或通过侧边栏上传一个文件。"
        )
        return

    # 计算最小和最大日期
    min_date = df["日期"].min()
    max_date = df["日期"].max()

    # --- 侧边栏筛选功能区 ---
    st.sidebar.title("💬 筛选面板")

    # 移动搜索功能到侧边栏，并使用session_state中的值
    search_term = st.sidebar.text_input(
        "🔍 搜索消息内容",
        value=st.session_state.search_term,
        placeholder="输入关键词...",
        key="sidebar_search",
    )

    # 更新session_state中的搜索词
    st.session_state.search_term = search_term

    # 移动发送者选择到侧边栏
    senders_list = df["sender"].unique().tolist()
    # 处理可能存在的空值和类型问题
    senders_list = [str(s) for s in senders_list if pd.notna(s)]
    senders = ["所有人"] + sorted(senders_list)
    selected_sender = st.sidebar.selectbox("👤 选择发送者", senders)

    st.sidebar.markdown("---")
    st.sidebar.header("📅 日期筛选")

    # 初始化日期变量
    date_start = min_date
    date_end = max_date

    # 添加快速时间跨度选择
    time_spans = {
        "今天": 0,
        "过去24小时": 1,
        "过去3天": 3,
        "过去一周": 7,
        "过去一个月": 30,
        "过去三个月": 90,
        "全部时间": None,
    }

    selected_span = st.sidebar.selectbox(
        "快速选择时间跨度",
        options=list(time_spans.keys()),
        index=len(time_spans) - 1,  # 默认选择"全部时间"
    )

    # 根据选择的时间跨度设置日期范围
    if selected_span != "全部时间" and time_spans[selected_span] is not None:
        days = time_spans[selected_span]
        if selected_span == "今天":
            # 只选择今天的日期
            today = datetime.date.today()
            date_start = today
            date_end = today
        else:
            # 计算起始日期
            date_end = max_date
            date_start = date_end - datetime.timedelta(days=days)

    # 自定义日期选择器（仍然保留，便于精确选择）
    custom_dates = st.sidebar.checkbox(
        "自定义日期范围", value=selected_span == "全部时间"
    )

    if custom_dates:
        date_start = st.sidebar.date_input(
            "起始日期", value=date_start, min_value=min_date, max_value=max_date
        )
        date_end = st.sidebar.date_input(
            "结束日期", value=date_end, min_value=min_date, max_value=max_date
        )

    # 添加项目信息区域
    st.sidebar.markdown("---")
    st.sidebar.header("📢 项目信息")

    st.sidebar.markdown(
        """
    - 📊 数据来源: 工程硕博交流群 (816791521)
    - 📆 数据范围: 2024.09.07 - 2025.09.09
    - 🔒 隐私保护: 所有用户名已匿名化处理
    - 👤 联系维护者: QQ 2235064977
    """
    )

    # 添加刷新按钮在侧边栏底部
    st.sidebar.markdown("---")
    if st.sidebar.button("🔄 刷新数据", use_container_width=True):
        st.rerun()

    # 添加页脚
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 👨‍🎓 关于工程硕博计划")
    st.sidebar.info(
        """
    电子科技大学工程硕博（NGCEs）是学校与企业联合培养的高层次人才项目，旨在培养具有创新能力和工程实践能力的高素质复合型人才。
    
    本项目旨在帮助新加入的同学快速了解群内历史讨论，为专业选择和就业提供参考。
    """
    )

    st.sidebar.caption("© 2025 UESTC NGCEs Group | Powered by Streamlit")

    # --- 主界面 ---
    # 使用列布局创建一个更加美观的标题区域
    st.title("️UESTC工程硕博(NGCEs)交流群聊天记录一览")
    st.caption("🔍 探索历史讨论 | 💡 获取专业见解 | 🚀 助力职业发展")

    # 项目介绍
    with st.expander("📚 项目背景", expanded=False):
        st.markdown(
            """
        #### 项目背景
        此项目旨在为电子科技大学（UESTC）工程硕博（NGCEs）同学们提供群内历史讨论资源。

        - **数据来源**：工程硕博项目交流群（群号：816791521）
        - **收录时间**：2024年9月7日 至 2025年9月9日
        - **项目目的**：帮助新加入工程硕博计划的同学获取有价值的历史交流信息
        - **维护招募**：我们需要招募新的维护者持续更新数据，联系QQ：2235064977
        
        #### 特别鸣谢
        本项目得益于以下项目的支持：
        - [QQDecrypt](https://docs.aaqwq.top/) - 提供聊天记录解密功能
        - [Streamlit](https://streamlit.io/) - 提供网页界面框架

        #### 更多内容
        
        请查看我们公开创建的语雀文档知识库：[语雀知识库](https://www.yuque.com/malossov/ts924k/)
        
        > 目前信息都亟待添加和维护，欢迎学长学弟入群交流分享。
        
        #### 免责声明
        如有法律风险和信息错误，本项目维护者和项目背后的群组概不承担责任，请自行规避错误信息。
        """
        )

    with st.expander(
        "🔍 寻找在线QA？",
        expanded=False,
    ):
        st.markdown(
            """
            1.  **问题收集和回复：**对于大家一些比较关心的问题，我们做了一些解答并将不断完善，内容在腾讯文档中：[问题收集和回复文档](https://docs.qq.com/smartsheet/DU3BaVXdyd0Z3SEpx?tab=t00i2h)
            2.  **新问题提交入口**：若有新的问题，请通过以下表单链接提交，我们将尽快回复：[新问题提交表单](https://docs.qq.com/smartsheet/form/SpZUwrwFwHJq%2Ft00i2h%2FvQsgsM?tab=t00i2h) 在填写前，请保证如实填写，不重复提交。我们会删除无关的信息。
            """
        )
    # 显示筛选状态信息
    filter_info = []
    if selected_sender != "所有人":
        filter_info.append(f"发送者: {selected_sender}")
    if search_term:
        filter_info.append(f"搜索: {search_term}")
    if selected_span != "全部时间" or custom_dates:
        filter_info.append(f"时间: {date_start} 至 {date_end}")

    if filter_info:
        st.caption(f"当前筛选: {' | '.join(filter_info)}")
    else:
        st.caption("显示全部消息，可在左侧进行筛选")

    # 创建一个空容器用于显示记录数量
    records_count = st.empty()

    # --- 数据筛选逻辑 ---
    filtered_df = df.copy()

    # 筛选日期范围
    filtered_df = filtered_df[
        (filtered_df["日期"] >= date_start) & (filtered_df["日期"] <= date_end)
    ]

    # 筛选发送者
    if selected_sender != "所有人":
        filtered_df = filtered_df[filtered_df["sender"] == selected_sender]

    # 搜索内容
    if search_term:
        filtered_df = filtered_df[
            filtered_df["消息内容"].str.contains(search_term, case=False, na=False)
            | filtered_df["引用内容"].str.contains(search_term, case=False, na=False)
        ]

    # 添加分页功能
    items_per_page = 200  # 每页显示的消息数量
    total_items = len(filtered_df)
    total_pages = max(
        1, (total_items + items_per_page - 1) // items_per_page
    )  # 向上取整，至少1页

    # 在顶部添加简洁分页控件
    if total_pages > 1:
        # 显示页码选择
        top_pag_col1, top_pag_col2 = st.columns([1, 4])

        # 页码选择器，使用session_state保存状态
        page_number = top_pag_col1.number_input(
            "跳转到页码",
            min_value=1,
            max_value=total_pages,
            value=st.session_state.page_number,
            step=1,
            format="%d",
            key="current_page",
        )
        # 底部添加分页导航按钮
        st.markdown("<div class='pagination-nav'>", unsafe_allow_html=True)
        (
            head_pag_col1,
            head_pag_col2,
            head_pag_col3,
            head_pag_col4,
            head_pag_col5,
        ) = st.columns([1, 1, 2, 1, 1])

        # 首页按钮
        if head_pag_col1.button(
            "⏮️ 首页", key="head_first_page", use_container_width=True
        ):
            st.session_state.page_number = 1
            st.rerun()

        # 上一页按钮
        prev_disabled = page_number <= 1
        if head_pag_col2.button(
            "◀️ 上一页",
            disabled=prev_disabled,
            key="head_prev_page",
            use_container_width=True,
        ):
            st.session_state.page_number = max(1, page_number - 1)
            st.rerun()

        # 页码指示器
        head_pag_col3.markdown(
            f"<div style='text-align: center; padding: 8px;'>第 {page_number} 页 / 共 {total_pages} 页</div>",
            unsafe_allow_html=True,
        )

        # 下一页按钮
        next_disabled = page_number >= total_pages
        if head_pag_col4.button(
            "▶️ 下一页",
            disabled=next_disabled,
            key="head_next_page",
            use_container_width=True,
        ):
            st.session_state.page_number = min(total_pages, page_number + 1)
            st.rerun()

        # 末页按钮
        if head_pag_col5.button(
            "⏭️ 末页", key="head_last_page", use_container_width=True
        ):
            st.session_state.page_number = total_pages
            st.rerun()

        st.markdown("</div>", unsafe_allow_html=True)
        # 更新session_state
        st.session_state.page_number = page_number

        # 显示页码信息
        top_pag_col2.markdown(
            f"<div style='padding: 12px 0px;'><span style='color:#666; font-size:0.9em;'>共 {total_pages} 页 / {total_items} 条记录</span></div>",
            unsafe_allow_html=True,
        )
    else:
        page_number = 1

    # 根据页码筛选数据
    start_idx = (page_number - 1) * items_per_page
    end_idx = min(start_idx + items_per_page, total_items)
    page_df = filtered_df.iloc[start_idx:end_idx].copy().reset_index(drop=True)

    # 更新记录计数
    records_count.info(
        f"显示: {start_idx+1}-{end_idx}/{total_items} 条记录 (共{len(df)}条)"
    )

    # --- 页面显示 ---
    st.header("聊天记录", divider="rainbow")

    # 应用自定义CSS使聊天更紧凑
    st.markdown(
        """
    <style>
    /* 聊天消息容器样式 */
    .stChatMessage {
        padding: 0.1rem 0 !important;
        margin-bottom: 0 !important;
    }
    .stChatMessageContent {
        padding: 0.1rem 0.4rem !important;
    }
    .stChatMessageAvatar {
        margin-right: 0.5rem !important;
    }
    
    /* 减少文本间距 */
    .stMarkdown p {
        margin: 0 !important;
        padding: 0 !important;
    }
    .stMarkdown div {
        margin: 0 !important;
        padding: 0 !important;
    }
    .stChatMessageContent .stMarkdown div {
        margin: 0 !important;
    }
    
    /* 消息行样式 */
    .message-line {
        display: flex !important;
        align-items: center !important;
        justify-content: space-between !important;
        margin-bottom: 0 !important;
    }
    .message-content {
        flex-grow: 1 !important;
        margin-left: 15px !important;
    }
    .message-meta {
        white-space: nowrap !important;
        color: #aaa !important;
        font-size: 0.7em !important;
        margin-left: 8px !important;
    }
    
    /* 改进的连续消息样式 - 使用网格布局 */
    .message-grid {
        display: grid !important;
        grid-template-columns: 40px 1fr !important;
        # grid-column-gap: 8px !important;
        align-items: start !important;
        margin: 0 !important;
        width: 100% !important;
    }
    
    .message-avatar-space {
        grid-column: 1 !important;
        width: 40px !important;
        min-height: 10px !important;
    }
    
    .continuous-message-content {
        grid-column: 2 !important;
        # border-left: 1px solid #f0f0f0 !important;
        padding-left: 0px !important;
        margin-top: 0px !important;
        margin-bottom: 0px !important;
        # width: calc(100% - 10px) !important;
    }
    
    /* 底部导航样式 */
    .pagination-nav {
        background: #f8f9fa !important;
        border-radius: 4px !important;
        padding: 8px !important;
        margin-top: 20px !important;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1) !important;
    }
    
    .pagination-button {
        margin: 0 4px !important;
    }
    
    /* 侧边栏样式优化 */
    .sidebar .stTextInput input {
        border-radius: 20px !important;
    }
    
    .sidebar .stSelectbox div[data-baseweb="select"] {
        border-radius: 12px !important;
    }
    
    /* 确保消息内容和元数据之间有足够间距 */
    .message-content {
        flex-grow: 1 !important;
        margin-left: 0 !important; 
        margin-right: 12px !important;
        padding-right: 8px !important;
        word-break: break-word !important;
    }
    
    /* 聊天组件整体样式优化 */
    .stChatMessage {
        margin-bottom: 4px !important;
    }
    
    /* 确保连续消息的引用内容适当对齐 */
    .continuous-message-content > div {
        width: 100% !important;
    }
    
    /* 防止文本溢出 */
    span {
        word-wrap: break-word !important;
        overflow-wrap: break-word !important;
    }
    </style>
    """,
        unsafe_allow_html=True,
    )

    if page_df.empty:
        st.warning("没有找到匹配的记录。")
    else:
        # 处理连续消息的显示逻辑
        last_sender = None
        current_message_group = None

        # 使用更紧凑的布局显示聊天记录
        for idx, row in page_df.iterrows():
            current_sender = row["sender"]
            avatar = "👤"  # 默认头像

            # 如果存在 senderQQnumber 并且不是 '0'，则生成头像URL
            if (
                "senderQQnumber" in row
                and pd.notna(row["senderQQnumber"])
                and row["senderQQnumber"] != "0"
            ):
                avatar = f"http://q1.qlogo.cn/g?b=qq&nk={row['senderQQnumber']}&s=100"

            # 时间格式化
            time_str = (
                row["时间"].strftime("%y-%m-%d %H:%M")
                if isinstance(row["时间"], pd.Timestamp)
                else row["时间"]
            )

            # 判断是否是同一发送者的连续消息
            is_continuous = (current_sender == last_sender) and (
                last_sender is not None
            )

            # 如果不是连续消息，或者是每组的第一条，需要显示头像和用户名
            if not is_continuous:
                # 开始新的消息组，显示头像和用户名
                with st.chat_message(name=current_sender, avatar=avatar):
                    # 在消息开头显示用户名称
                    st.markdown(
                        f"""<div style="font-weight:bold; font-size:0.9em; margin-bottom:3px; color:#555;">
                            {current_sender}
                        </div>""",
                        unsafe_allow_html=True,
                    )

                    # 处理引用内容
                    quote_html = ""
                    if pd.notna(row["引用内容"]) and row["引用内容"].strip() != "":
                        quote_content = row["引用内容"].strip()
                        if len(quote_content) > 100:
                            quote_content = quote_content[:97] + "..."

                        quote_html = f"""<div style="background-color:#f0f2f6; padding:4px 8px; 
                            border-radius:4px; margin-bottom:2px; border-left:3px solid #7e57c2; 
                            font-size:0.85em; color:#666;">
                            {quote_content}</div>"""

                    # 显示消息内容和时间/编号在同一行，确保HTML结构完整
                    html_content = f"""
                        {quote_html}
                        <div class="message-line">
                            <div class="message-content">
                                <span style='font-size:0.95em;'>{row['消息内容']}</span>
                            </div>
                            <div class="message-meta">
                                {time_str} #{row['msgSeq']}
                            </div>
                        </div>
                    """
                    st.html(textwrap.dedent(html_content))

            else:
                # 使用container和grid布局改善连续消息的显示
                with st.container():
                    quote_html = ""
                    if pd.notna(row["引用内容"]) and row["引用内容"].strip() != "":
                        quote_content = row["引用内容"].strip()
                        if len(quote_content) > 100:
                            quote_content = quote_content[:97] + "..."

                        quote_html = f"""<div style="background-color:#f0f2f6; padding:4px 8px; 
                            border-radius:4px; margin:2px 0; border-left:3px solid #7e57c2; 
                            font-size:0.85em; color:#666;">{quote_content}</div>"""

                    # ... 在 else: 代码块中 ...
                    html_content = f"""
                        <div class="message-grid">
                            <div class="message-avatar-space"></div>
                            <div class="continuous-message-content">
                                {quote_html}
                                <div class="message-line">
                                    <div class="message-content">
                                        <span style='font-size:0.95em;'>{row['消息内容']}</span>
                                    </div>
                                    <div class="message-meta">
                                        {time_str} #{row['msgSeq']}
                                    </div>
                                </div>
                            </div>
                        </div>
                    """
                    # st.markdown(textwrap.dedent(html_content), unsafe_allow_html=True)
                    st.html(textwrap.dedent(html_content))

            # 更新上一个发送者
            last_sender = current_sender

        # 底部添加分页导航按钮
        if total_pages > 1:
            st.markdown("<div class='pagination-nav'>", unsafe_allow_html=True)
            (
                bottom_pag_col1,
                bottom_pag_col2,
                bottom_pag_col3,
                bottom_pag_col4,
                bottom_pag_col5,
            ) = st.columns([1, 1, 2, 1, 1])

            # 首页按钮
            if bottom_pag_col1.button(
                "⏮️ 首页", key="bottom_first_page", use_container_width=True
            ):
                st.session_state.page_number = 1
                st.rerun()

            # 上一页按钮
            prev_disabled = page_number <= 1
            if bottom_pag_col2.button(
                "◀️ 上一页",
                disabled=prev_disabled,
                key="bottom_prev_page",
                use_container_width=True,
            ):
                st.session_state.page_number = max(1, page_number - 1)
                st.rerun()

            # 页码指示器
            bottom_pag_col3.markdown(
                f"<div style='text-align: center; padding: 8px;'>第 {page_number} 页 / 共 {total_pages} 页</div>",
                unsafe_allow_html=True,
            )

            # 下一页按钮
            next_disabled = page_number >= total_pages
            if bottom_pag_col4.button(
                "▶️ 下一页",
                disabled=next_disabled,
                key="bottom_next_page",
                use_container_width=True,
            ):
                st.session_state.page_number = min(total_pages, page_number + 1)
                st.rerun()

            # 末页按钮
            if bottom_pag_col5.button(
                "⏭️ 末页", key="bottom_last_page", use_container_width=True
            ):
                st.session_state.page_number = total_pages
                st.rerun()

            st.markdown("</div>", unsafe_allow_html=True)

    # 保留数据表格查看功能，但默认折叠
    # with st.expander("查看原始数据"):
    #     # 创建一个格式化的数据副本，而不是直接格式化 DataFrame
    #     display_df = page_df.copy()

    #     # 手动格式化时间列
    #     if "时间" in display_df.columns:
    #         display_df["时间"] = display_df["时间"].apply(
    #             lambda x: (
    #                 x.strftime("%Y-%m-%d %H:%M:%S")
    #                 if isinstance(x, pd.Timestamp)
    #                 else str(x)
    #             )
    #         )

    #     st.dataframe(
    #         display_df,
    #         use_container_width=True,
    #     )


if __name__ == "__main__":
    main()
