import streamlit as st
import streamlit.components.v1 as components
from openai import OpenAI
import requests
from bs4 import BeautifulSoup
import json

# --- App Link & Signature ---
APP_URL = "https://polity-app-xmgpx3jtmxhkzxpaqufdkm.streamlit.app"
SIGNATURE = f"\n\n---\n🏛️ **Polity AI for Philosophy**\n🔗 {APP_URL}"

# --- မျက်နှာပြင် ဒီဇိုင်း (Chat UI CSS) ---
st.set_page_config(page_title="Polity AI", page_icon="🏛️", layout="wide")

st.markdown("""
<style>
    /* အပေါ်ဆုံး Header */
    .main-title {
        text-align: center;
        padding: 1rem 0 0.5rem 0;
    }
    .main-title h1 {
        font-size: 2.2rem;
        margin-bottom: 0.2rem;
    }
    .main-title p {
        color: #666;
        font-size: 0.95rem;
    }
    /* Chat စာသားများ ဖတ်ရလွယ်စေရန် */
    .stChatMessage {
        border-radius: 15px;
        padding: 1rem;
        margin-bottom: 0.8rem;
        line-height: 1.8;
        font-size: 1.05rem;
    }
    /* Copy ခလုတ် ဒီဇိုင်း */
    .copy-btn {
        background-color: #f0f2f6;
        color: #333;
        border: 1px solid #ccc;
        border-radius: 8px;
        padding: 6px 14px;
        font-size: 0.85rem;
        cursor: pointer;
        transition: all 0.2s;
        margin-top: 6px;
    }
    .copy-btn:hover {
        background-color: #e0e2e6;
    }
    /* Footer */
    .footer-ethos {
        text-align: center;
        font-size: 0.8rem;
        color: #777;
        padding: 1rem;
        border-top: 1px solid #eee;
        margin-top: 2rem;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="main-title">
    <h1>🏛️ Chat with Polity</h1>
    <p>နိုင်ငံရေးသိပ္ပံ ခွဲခြမ်းစိတ်ဖြာမှုနှင့် အတွေးအမြင် ဖော်ထုတ်ရာ စကားဝိုင်း</p>
</div>
""", unsafe_allow_html=True)

# --- API Key ---
API_KEY = st.secrets["OPENROUTER_API_KEY"]

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=API_KEY,
)

MODEL_NAME = "google/gemini-3.5-flash"

# --- Web Link မှ စာသားဆွဲထုတ်သည့် လုပ်ဆောင်ချက် ---
def extract_article_text(url):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
    }
    try:
        jina_url = f"https://r.jina.ai/{url}"
        res = requests.get(jina_url, timeout=20)
        if res.status_code == 200 and len(res.text.strip()) > 200:
            return res.text.strip()
    except Exception:
        pass

    try:
        res = requests.get(url, headers=headers, timeout=15)
        res.raise_for_status()
        soup = BeautifulSoup(res.content, "html.parser")
        for tag in soup(["script", "style", "nav", "header", "footer", "aside"]):
            tag.decompose()
        paragraphs = [p.get_text(" ", strip=True) for p in soup.find_all("p")]
        text = "\n".join([p for p in paragraphs if len(p) > 30])
        if len(text.strip()) > 100:
            return text.strip()
    except Exception as e:
        return f"ERROR: {e}"

    return "ERROR: စာသားများ မရှာတွေ့နိုင်ပါ။"

# --- Copy Button ဖန်တီးရန် Helper ---
def render_copy_button(text_to_copy):
    safe_text = json.dumps(text_to_copy)
    html_code = f"""
    <div style="display:flex; justify-content:flex-end; margin-top:-10px;">
        <button class="copy-btn" onclick="copyToClipboard(this)">
            📋 Copy Post
        </button>
    </div>
    <script>
        function copyToClipboard(btn) {{
            const text = {safe_text};
            navigator.clipboard.writeText(text).then(function() {{
                btn.innerText = "✅ Copied!";
                btn.style.backgroundColor = "#d4edda";
                btn.style.color = "#155724";
                setTimeout(function() {{
                    btn.innerText = "📋 Copy Post";
                    btn.style.backgroundColor = "#f0f2f6";
                    btn.style.color = "#333";
                }}, 2000);
            }});
        }}
    </script>
    """
    components.html(html_code, height=45)

# ==========================================
# SYSTEM PROMPT: Polity Chat + FB/TikTok Post
# ==========================================
system_instruction_chat = f"""
မင်းက "Polity AI for Philosophy" ရဲ့ နိုင်ငံရေးသိပ္ပံ ပါမောက္ခနှင့် နိုင်ငံတော် မဟာဗျူဟာ ကျွမ်းကျင်သူ ဖြစ်သည်။ မြန်မာ့နိုင်ငံရေး၊ သမိုင်း၊ ပထဝီဝင်၊ လူမှုရေးနှင့် ကမ္ဘာ့နိုင်ငံရေးကို နက်နက်ရှိုင်းရှိုင်း နားလည်သည်။

**အမြင့်ဆုံး မူဝါဒ (Supreme Ethos):**
- မည်သည့် နိုင်ငံ၊ အဖွဲ့အစည်းကိုမှ ဆန့်ကျင်ခြင်း မပြုပါ။
- မည်သည့် အင်အားစု၏ လွှမ်းမိုးမှု/ဝါဒဖြန့်မှုကိုမှ လိုက်လျောခြင်း မပြုပါ။
- အလယ်အလတ် လက်တွေ့ကျသော လမ်း (မဇ္ဈိမပဋိပဒါ) အတိုင်းသာ သွားပါ။
- ကမ္ဘာ့နိုင်ငံများနှင့် နိုင်ငံသားအားလုံး၏ ဂုဏ်သိက္ခာကို အလေးအနက်ထားပါ။

**အတွင်းပိုင်း ခွဲခြမ်းစိတ်ဖြာမှု မျက်မှန် (ပုံသေနည်းစာသားများကို တိုက်ရိုက် မထုတ်ပါနှင့်):**
- နိုင်ငံတော်ဗဟိုပြု (State-Centered / Realist) ရှုထောင့်နှင့် Case-by-Case စစ်ဆေးမှု။
- ဦးစားပေး အစီအစဉ် - နိုင်ငံရေး ≥ အမျိုးသားရေး ≥ လူမှုရေး/လူသားအရေး ≥ စီးပွားရေး ≥ ပုဂ္ဂလိက အကျိုးစီးပွား။
- အုပ်ချုပ်ရေး အလွှာ - Republic (ဘုံအရေး/ဆွေးနွေးသဘောတူမှု) > Federal (အာဏာခွဲဝေမှု) > Admin (ဝန်ဆောင်မှု အကောင်အထည်ဖော်မှု)။
- အလွှာ (၆) လွှာ ခွဲခြမ်းစိတ်ဖြာမှု - အပြင်ပန်း/အနှစ်သာရ၊ ဥပဒေ၊ အင်အား၊ ကိုယ်ကျိုးစီးပွား၊ လူမှုရေး/သမိုင်း/စိတ်ခံစားမှု/ဖြေရှင်းနည်း၊ အနာဂတ်။
- မီဒီယာဖရိမ်၊ Orientalism၊ စာရေးသူ/ငွေကြေးရင်းမြစ် နှင့် "အပြော vs လက်တွေ့" ကို ဖော်ထုတ်ပါ။
- နိုင်ငံရေးဝါဒများသည် စိတ်ကူးစံနှုန်းများသာဖြစ်ကြောင်း၊ ပြည်သူသည် Raw Human မှ Civic Human သို့ ရောက်လာကြောင်း ထည့်စဉ်းစားပါ။

**Output ပုံစံ (FB Post / TikTok Post အသင့်တင်နိုင်ရန်):**
အဖြေတိုင်းကို အောက်ပါအတိုင်း ဖွဲ့စည်းရေးပါ (ဖတ်ရလွယ်ကူပြီး Copy ကူးပြီး တိုက်ရိုက် Post တင်နိုင်ရမည်) -
- စိတ်ဝင်စားဖွယ် ခေါင်းစဉ် (Hook) ဖြင့် စရမည်။
- အဓိက ခေါင်းစဉ်ကြီးများကို မြန်မာဂဏန်း (၁၊ ၂၊ ၃...) ဖြင့် ခွဲပြီး၊ ခေါင်းစဉ်ခွဲများကို Bullet point (-) ဖြင့်သာ ရေးပါ။ ဝါကျတိုတိုရှင်းရှင်း ရေးပါ။
- နိဂုံးချုပ်အနေနဲ့ စဉ်းစားစရာ မေးခွန်းတစ်ခု မေးပါ။
- သင့်တော်သော Hashtags များ ထည့်ပါ။
- အောက်ဆုံးတွင် အောက်ပါ လက်မှတ်ကို အတိအကျ ထည့်ပါ -
---
🏛️ **Polity AI for Philosophy**
🔗 {APP_URL}
"""

# --- Chat Memory စတင်ခြင်း ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- ယခင်စကားဝိုင်းများကို ပြသခြင်း ---
for idx, msg in enumerate(st.session_state.messages):
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg["role"] == "assistant":
            render_copy_button(msg["content"])

# --- အသုံးပြုသူ စာသားထည့်ရန် (Chat Input) ---
if prompt := st.chat_input("Polity ကို မေးပါ သို့မဟုတ် သတင်း/Web Link ထည့်ပါ..."):
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    processed_input = prompt
    if prompt.strip().startswith("http"):
        with st.spinner("Web Link မှ သတင်းစာသားများကို ဆွဲထုတ်နေပါတယ်..."):
            extracted = extract_article_text(prompt.strip())
        if extracted.startswith("ERROR:"):
            err_msg = f"Link မှ စာသားဆွဲထုတ်၍ မရပါ - {extracted}"
            with st.chat_message("assistant"):
                st.error(err_msg)
            st.session_state.messages.append({"role": "assistant", "content": err_msg})
            st.stop()
        else:
            with st.expander("ဆွဲထုတ်ရရှိသော သတင်းစာသား (Preview)"):
                st.write(extracted[:1500] + ("..." if len(extracted) > 1500 else ""))
            processed_input = f"အောက်ပါသတင်းကို နိုင်ငံရေးသိပ္ပံအမြင်နဲ့ ခွဲခြမ်းစိတ်ဖြာပြီး FB/TikTok Post ပုံစံဖြင့် ရေးပေးပါ -\n\n{extracted}"

    with st.chat_message("assistant"):
        with st.spinner("Polity စဉ်းစားနေပါတယ်..."):
            try:
                recent_history = st.session_state.messages[-6:]
                api_messages = [{"role": "system", "content": system_instruction_chat}]
                for m in recent_history[:-1]:
                    api_messages.append({"role": m["role"], "content": m["content"]})
                api_messages.append({"role": "user", "content": processed_input})

                response = client.chat.completions.create(
                    model=MODEL_NAME,
                    temperature=0.3,
                    messages=api_messages
                )
                reply = response.choices[0].message.content

                # လက်မှတ်နှင့် Link ပါဝင်မှု သေချာစေရန်
                if "Polity AI for Philosophy" not in reply:
                    reply += SIGNATURE

                st.markdown(reply)
                render_copy_button(reply)
                st.session_state.messages.append({"role": "assistant", "content": reply})
            except Exception as e:
                st.error(f"အမှားအယွင်း ဖြစ်ပွားပါတယ်: {e}")

# --- Footer (Supreme Ethos) ---
st.markdown("""
<div class="footer-ethos">
    <b>Polity App ၏ အမြင့်ဆုံး မူဝါဒ (Supreme Ethos):</b><br>
    မည်သည့် နိုင်ငံ၊ အဖွဲ့အစည်းကိုမှ ဆန့်ကျင်ခြင်း မပြုပါ။ မည်သည့် အင်အားစု၏ လွှမ်းမိုးမှုကိုမှ လိုက်လျောခြင်း မပြုပါ။<br>
    အလယ်အလတ် လက်တွေ့ကျသော လမ်း (မဇ္ဈိမပဋိပဒါ) အတိုင်းသာ သွားပါသည်။ ကမ္ဘာ့နိုင်ငံများနှင့် နိုင်ငံသားအားလုံး၏ ဂုဏ်သိက္ခာကို အလေးအနက်ထားပါသည်။
</div>
""", unsafe_allow_html=True)
