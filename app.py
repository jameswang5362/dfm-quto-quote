# 檔名: app.py
import streamlit as st
import json
import google.generativeai as genai
from PIL import Image
from tool import PlasticPartAnalyzer # 載入我們第一步寫的分析邏輯

# --- 頁面設定 ---
st.set_page_config(page_title="DFM 自動報價與分析系統", page_icon="🏆", layout="wide")

st.title("🏆 塑膠件 DFM 自動報價與分析系統")
st.markdown("🎯 **目標：極致成本優化，快速拿下訂單！** 上傳 2D 工程圖，AI 將自動為您產出最具價格競爭力的模具規格與改善建議。")

# --- 側邊欄設定 ---
with st.sidebar:
    st.header("⚙️ 系統設定")
    api_key = st.text_input("請輸入 Google Gemini API Key", type="password")
    st.markdown("---")
    st.markdown("""
    **💡 業務搶單提示：**
    * 系統預設採用 **平價材質** 與 **最簡化模具結構**。
    * 若客戶無特殊要求，請勿主動勾選或承諾熱膠道、高階咬花。
    * 報告產出後，可直接複製文字內容貼入 Email 或報價單。
    """)

# --- 主畫面：檔案上傳 ---
uploaded_file = st.file_uploader("📂 請上傳塑膠零件 2D 工程圖 (支援 JPG, PNG)", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    # 顯示上傳的圖片
    image = Image.open(uploaded_file)
    st.image(image, caption="已載入的工程圖面", use_container_width=True)

    if st.button("🚀 開始全自動分析圖面", type="primary"):
        if not api_key:
            st.error("⚠️ 請先在左側邊欄輸入您的 Gemini API Key！")
        else:
            with st.spinner("🧠 AI 正在進行圖面特徵萃取與成本最佳化運算..."):
                try:
                    # 1. 設定 Gemini API
                    genai.configure(api_key=api_key)
                    model = genai.GenerativeModel('gemini-2.5-flash')

                    # 2. 組合強力搶單 Prompt
                    prompt = """
                    你是一位資深的塑膠射出模具 DFM 工程師，現在的最高指導原則是「拿下訂單」，必須提供最便宜、最穩定的量產方案。
                    請分析這張塑膠零件 2D 工程圖，並嚴格依照以下 JSON 格式與原則回傳數據：
                    
                    【設計原則】
                    1. 能不用滑塊就不用，請盡量將倒扣判定為可透過「靠破孔」解決。
                    2. 材質請從常見的平價塑料中挑選（如 ABS PA-707, PP 6019NC, PC PC-110, POM M90）。
                    3. 若圖面尺寸未標示清楚，請依據常理給予「根據經驗推估」的合理數值。
                    4. 模座預設給 "SA"，表面要求預設給 "一般"，咬花預設給 "MT-11000"。
                    
                    【必須輸出的 JSON 欄位（請勿包含其他文字，只回傳 JSON 物件）】
                    {
                        "length": 120, "width": 80, "height": 25, "volume_cm3": 85.5,
                        "material": "ABS PA-707", "avg_thickness": 2.0, "mold_base": "SA",
                        "surface_req": "一般", "texture_pattern": "MT-11000", "texture_area_cm2": 45.2,
                        "boss_count": 4, "lifter_count": 0, "ext_thread_count": 0, "int_thread_count": 0,
                        "gate_count": 1, "slider_struct_count": 0,
                        "shutoff_positions": ["側邊卡榫處", "底部散熱孔"],
                        "orientation": "橫放"
                    }
                    """

                    # 3. 呼叫 AI 進行視覺辨識 (強制回傳 JSON)
                    response = model.generate_content(
                        [prompt, image],
                        generation_config={"response_mime_type": "application/json"}
                    )
                    
                    extracted_data = json.loads(response.text)
                    
                    st.success("✅ AI 分析完成！以下是為您量身打造的低成本量產方案：")
                    
                    # 4. 呼叫我們寫好的 tool.py 產生報告
                    analyzer = PlasticPartAnalyzer(extracted_data)
                    report1 = analyzer.generate_report_1()
                    report2 = analyzer.generate_report_2()

                    # 5. 在畫面上雙排並列顯示兩份報告 (讓介面看起來更專業)
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.subheader("📊 模具結構與成本數據表")
                        st.text_area("複製此區塊供廠內工程師評估", report1, height=500)
                        
                        with st.expander("👀 查看 AI 萃取的原始特徵 JSON"):
                            st.json(extracted_data)

                    with col2:
                        st.subheader("💡 專業中文 DFM 改善建議")
                        st.text_area("複製此區塊供業務發送給客戶", report2, height=500)

                except Exception as e:
                    st.error(f"❌ 分析過程中發生錯誤：{e}")
                    st.info("請確認您的 API Key 是否正確，或圖片格式是否支援。")