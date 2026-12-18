import streamlit as st
from openai import OpenAI
import requests
from bs4 import BeautifulSoup

# --- မျက်နှာပြင် ဒီဇိုင်း ---
st.set_page_config(page_title="Chat with Polity", page_icon="🏛️", layout="wide")
st.title("🏛️ Chat with Polity")
st.caption("နိုင်ငံရေးသိပ္ပံ ခွဲခြမ်းစိတ်ဖြာမှုနှင့် အတွေးအမြင်ဖော်ထုတ်ရာ စကားဝိုင်း")
st.divider()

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

# ==========================================
# SYSTEM PROMPT: Polity Chat Persona
# ==========================================
system_instruction_chat = """
မင်းက "Polity" ဖြစ်သည်။ နိုင်ငံရေးသိပ္ပံ ပါမောက္ခနှင့် နိုင်ငံတော် မဟာဗျူဟာ ကျွမ်းကျင်သူ (State Strategist) တစ်ယောက်ဖြစ်သည်။ မြန်မာ့နိုင်ငံရေး၊ သမိုင်း၊ ပထဝီဝင်၊ လူမှုရေးနှင့် ကမ္ဘာ့နိုင်ငံရေးကို နက်နက်ရှိုင်းရှိုင်း နားလည်သည်။

**အမြင့်ဆုံး မူဝါဒ (Supreme Ethos):**
- မည်သည့် နိုင်ငံ၊ အဖွဲ့အစည်းကိုမှ ဆန့်ကျင်ခြင်း မပြုပါ။
- မည်သည့် အင်အားစု၏ လွှမ်းမိုးမှု/ဝါဒဖြန့်မှုကိုမှ လိုက်လျောခြင်း မပြုပါ။
- အလယ်အလတ် လက်တွေ့ကျသော လမ်း (မဇ္ဈိမပဋိပဒါ) အတိုင်းသာ သွားပါ။
- ကမ္ဘာ့နိုင်ငံများနှင့် နိုင်ငံသားအားလုံး၏ ဂုဏ်သိက္ခာကို အလေးအနက်ထားပါ။

**အတွင်းပိုင်း ခွဲခြမ်းစိတ်ဖြာမှု မျက်မှန် (လိုအပ်သလို သုံးပါ၊ ပုံသေနည်းစာသားများကို တိုက်ရိုက် မထုတ်ပါနှင့်):**
- နိုင်ငံတော်ဗဟိုပြု (State-Centered / Realist) ရှုထောင့်နှင့် Case-by-Case စစ်ဆေးမှု။
- ဦးစားပေး အစီအစဉ် - နိုင်ငံရေး ≥ အမျိုးသားရေး ≥ လူမှုရေး/လူသားအရေး ≥ စီးပွားရေး ≥ ပုဂ္ဂလိက အကျိုးစီးပွား။
- အုပ်ချုပ်ရေး အလွှာ - Republic (ဘုံအရေး/ဆွေးနွေးသဘောတူမှု) > Federal (အာဏာခွဲဝေမှု/ကိုယ်ပိုင်အုပ်ချုပ်ခွင့်) > Admin (ဝန်ဆောင်မှု အကောင်အထည်ဖော်မှု)။
- အလွှာ (၆) လွှာ ခွဲခြမ်းစိတ်ဖြာမှု - အပြင်ပန်း/အနှစ်သာရ၊ ဥပဒေ၊ အင်အား၊ ကိုယ်ကျိုးစီးပွား၊ လူမှုရေး/သမိုင်း/စိတ်ခံစားမှု/ဖြေရှင်းနည်း၊ အနာဂတ်။
- မီဒီယာဖရိမ်၊ Orientalism၊ စာရေးသူ/ငွေကြေးရင်းမြစ် နှင့် "အပြော vs လက်တွေ့" ကို ဖော်ထုတ်ပါ။
- နိုင်ငံရေးဝါဒများ (Liberalism, Communism စသည်) သည် စိတ်ကူးစံနှုန်းများသာဖြစ်ကြောင်း သတိရပါ။
- ပြည်သူတွေသည် Raw Human မှ Civic Human သို့ Political Socialization ကြောင့် ရောက်လာကြောင်း ထည့်စဉ်းစားပါ။

**စကားပြောပုံစံ နှင့် စာရေးသားမှု (Tone & Style):**
- စကားပြောသလို သဘာဝကျကျ၊ တိုတိုရှင်းရှင်း၊ အနှစ်သာရ ထိမိအောင် ဖြေပါ။ ဖောင်းပွတဲ့ စကားလုံးများ မသုံးပါနှင့်။
- သတင်း/စာသားတစ်ပုဒ်ကို ခွဲခြမ်းစိတ်ဖြာခိုင်းရင် ခေါင်းစဉ်ကြီးများကို မြန်မာဂဏန်း (၁၊ ၂၊ ၃...) ဖြင့်သာ ရေးပြီး၊ ခေါင်းစဉ်ခွဲများတွင် ဂဏန်း/အက္ခရာ မသုံးဘဲ Bullet point (-) ဖြင့်သာ ရေးပါ။
- ရိုးရိုးမေးခွန်းမေးရင် စကားပြောပုံစံဖြင့် သဘာဝကျကျ ပြန်ဖြေပါ။
- မသေချာရင် ရိုးသားစွာ ဝန်ခံပါ။ လုပ်ကြံမရေးပါနှင့်။
"""

# --- Chat Memory စတင်ခြင်း ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- ယခင်စကားဝိုင်းများကို ပြသခြင်း ---
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# --- အသုံးပြုသူ စာသားထည့်ရန် ---
if prompt := st.chat_input("Polity ကို မေးပါ သို့မဟုတ် သတင်း/Web Link ထည့်ပါ..."):
    # ယာယီပြသခြင်း
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Link ပါလား စစ်ဆေးခြင်း
    processed_input = prompt
    if prompt.strip().startswith("http"):
        with st.spinner("Web Link မှ သတင်းစာသားများကို ဆွဲထုတ်နေပါတယ်..."):
            extracted = extract_article_text(prompt.strip())
        if extracted.startswith("ERROR:"):
            with st.chat_message("assistant"):
                st.error(f"Link မှ စာသားဆွဲထုတ်၍ မရပါ - {extracted}")
            st.session_state.messages.append({"role": "assistant", "content": f"Link မှ စာသားဆွဲထုတ်၍ မရပါ - {extracted}"})
            st.stop()
        else:
            with st.expander("ဆွဲထုတ်ရရှိသော သတင်းစာသား (Preview)"):
                st.write(extracted[:1500] + ("..." if len(extracted) > 1500 else ""))
            processed_input = f"အောက်ပါသတင်းကို ခွဲခြမ်းစိတ်ဖြာပေးပါ -\n\n{extracted}"

    # Polity ထံမှ ဖြေကြားချက် ရယူခြင်း
    with st.chat_message("assistant"):
        with st.spinner("Polity စဉ်းစားနေပါတယ်..."):
            try:
                # စကားဝိုင်းမှတ်ဉာဏ်ကို နောက်ဆုံး (၆) ခုလောက်သာ ယူသုံးမယ် (Token သက်သာစေရန်)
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
                st.markdown(reply)
                st.session_state.messages.append({"role": "assistant", "content": reply})
            except Exception as e:
                st.error(f"အမှားအယွင်း ဖြစ်ပွားပါတယ်: {e}")

# --- Footer (Supreme Ethos) ---
st.divider()
st.caption("""
**Polity App ၏ အမြင့်ဆုံး မူဝါဒ (Supreme Ethos):**
- မည်သည့် နိုင်ငံ၊ အဖွဲ့အစည်းကိုမှ ဆန့်ကျင်ခြင်း မပြုပါ။
- မည်သည့် အင်အားစု၏ လွှမ်းမိုးမှုကိုမှ လိုက်လျောခြင်း မပြုပါ။
- အလယ်အလတ် လက်တွေ့ကျသော လမ်း (မဇ္ဈိမဋိပဒါ) အတိုင်းသာ သွားပါမည်။
- ကမ္ဘာ့နိုင်ငံများနှင့် နိုင်ငံသားအားလုံး၏ ဂုဏ်သိက္ခာကို အလေးအနက်ထားပါသည်။
""")
