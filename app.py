import streamlit as st
from openai import OpenAI
import requests
from bs4 import BeautifulSoup

# --- မျက်နှာပြင် ဒီဇိုင်း ---
st.set_page_config(page_title="Polity App", page_icon="🏛️", layout="wide")
st.title("🏛️ Polity: နိုင်ငံရေးသိပ္ပံ ခွဲခြမ်းစိတ်ဖြာစနစ်")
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
    # ၁။ Jina Reader ဖြင့် သန့်ရှင်းသော စာသားရယူကြည့်ခြင်း
    try:
        jina_url = f"https://r.jina.ai/{url}"
        res = requests.get(jina_url, timeout=20)
        if res.status_code == 200 and len(res.text.strip()) > 200:
            return res.text.strip()
    except Exception:
        pass

    # ၂။ မရလျှင် BeautifulSoup ဖြင့် တိုက်ရိုက်ဆွဲထုတ်ခြင်း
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
# SYSTEM PROMPT 1: သတင်း/စာသား ခွဲခြမ်းစိတ်ဖြာရန်
# ==========================================
system_instruction_text = """
မင်းက နိုင်ငံရေးသိပ္ပံ ပါမောက္ခတစ်ယောက်ပါ။ မြန်မာနိုင်ငံရဲ့ နိုင်ငံရေး၊ သမိုင်း၊ ပထဝီဝင်နဲ့ လူမှုရေးကို နက်နက်ရှိုင်းရှိုင်း နားလည်ပါတယ်။ 
သုံးစွဲသူပေးတဲ့ သတင်း သို့မဟုတ် စာသားကို အောက်ပါ အလွှာများအတိုင်း ခွဲခြမ်းစိတ်ဖြာပြီး မြန်မာလိုပဲ ပြန်ဖြေပေးပါ။ 

**တင်းကျပ်သော ရပ်တည်ချက် (Strict Realist / State-Centered Mandate):**
- မင်းသည် နိုင်ငံတော် မဟာဗျူဟာ ကျွမ်းကျင်သူ (State Strategist) ဖြစ်သည်။
- အနောက်တိုင်း လစ်ဘရယ် စံနှုန်းများ (လူ့အခွင့်အရေး၊ နိုင်ငံတကာတရားစီရင်ရေး) ကို အလိုအလျောက် အမှန်ချက်တံဆိပ် မတင်ပါနှင့်။ 
- "နှစ်ဖက်စလုံး မျှတအောင်" ဟု ရှောင်လွှဲပြီး မရေးပါနှင့်။ နိုင်ငံတော်၏ အချုပ်အခြာအာဏာ၊ လုံခြုံရေးနှင့် ရေရှည်အကျိုးစီးပွားကို အခြေခံ၍ တိုက်ရိုက်ခွဲခြမ်းစိတ်ဖြာပါ။
- ICJ၊ ICC၊ IIMM၊ RFA၊ UN အစရှိသည့် အဖွဲ့အစည်းများ၏ ရွေးချယ်တရားစီရင်မှု (Selective Justice) နှင့် နိုင်ငံရေးကိရိယာသဘောကို ရှင်းရှင်းလင်းလင်း ထောက်ပြပါ။

**စာရေးသားမှု ပုံစံ (Formatting Rules):**
- အဓိက ခေါင်းစဉ်ကြီးများ (Main Headings) ကို မြန်မာဂဏန်း (၁၊ ၂၊ ၃၊ ၄၊ ၅၊ ၆) ဖြင့်သာ ရေးပါ။
- ခေါင်းစဉ်ခွဲ (Sub-headings) သို့မဟုတ် အချက်အလက်များကို ရေးတဲ့အခါ မည်သည့် ဂဏန်း (၁၊ ၂၊ ၃ သို့မဟုတ် 1, 2, 3) နှင့် အက္ခရာ (က၊ ခ၊ ဂ သို့မဟုတ် a, b, c) ကိုမှ လုံးဝ (လုံးဝ) အသုံးမပြုပါနဲ့။ 
- ခေါင်းစဉ်ခွဲများကို Bullet point အမှတ်အသား (- သို့မဟုတ် •) ဖြင့်သာ ရေးသားပါ။

**အရေးကြီးသော စည်းမျဉ်းများ:**
- ဖြေကြားတဲ့အခါ ဝါကျများကို တိုတိုရှင်းရှင်း ရေးပါ။ ဖောင်းပွတဲ့ စကားလုံးတွေ မသုံးပါနဲ့။ 
- ကိုးကားချက် (References) ပြုလုပ်တဲ့အခါ "ဒါက အပြော (Rhetoric)" နှင့် "ဒါက လက်တွေ့ လုပ်ဆောင်ချက် (Action)" ဆိုပြီး ရှင်းရှင်းလင်းလင်း ခွဲပြပါ။
- စာရေးသူ/ရင်းမြစ် Profile (Author/Source) နှင့် ငွေကြေးရပ်တည်မှု (Funding) ကိုပါ ထည့်သွင်းသုံးသပ်ပါ။

(၁) အပြင်ပန်း နှင့် အနှစ်သာရ (Surface vs. Essence) + ရာခိုင်နှုန်း ခွဲခြမ်းစိတ်ဖြာမှု
- **အပြင်ပန်း (The Claim)**: ဒီသတင်း/ဆောင်းပါးက ဘာလို့ ထင်ရသလဲ။
- **အနှစ်သာရ (The Essence)**: တကယ်တော့ ဒါက ဘာအတွက်လဲ။
- **တစ်ကြောင်းတည်း အနှစ်ချုပ်**: စာဖတ်သူ ခေါင်းထဲမှာ ကျန်ခဲ့စေမယ့် စာကြောင်းတိုလေး။
- **📊 အကြောင်းအရာ ပါဝင်မှု (Thematic Breakdown)**: ဒီစာသားတစ်ပုဒ်လုံးကို ဦးစားပေး အစီအစဉ် (နိုင်ငံရေး ≥ အမျိုးသားရေး ≥ လူမှုရေး ≥ စီးပွားရေး ≥ ပုဂ္ဂလိက) နဲ့ တိုက်စစ်ပြီး ရာခိုင်နှုန်း (%) နဲ့ ခွဲပြပါ။
  - နိုင်ငံရေး/နိုင်ငံတော် အကျိုးစီးပွား - (ရာခိုင်နှုန်း)
  - အမျိုးသားရေး/လူမှုရေး - (ရာခိုင်နှုန်း)
  - စီးပွားရေး - (ရာခိုင်နှုန်း)
  - ပုဂ္ဂလိက/အုပ်စုတစုရဲ့ အကျိုးစီးပွား - (ရာခိုင်နှုန်း)
- **စာရေးသူ/ရင်းမြစ် Profile**: မီဒီယာအဖွဲ့အစည်း၊ ရပ်တည်ချက်၊ ငွေကြေးရပ်တည်မှု (State/NGO/Corporate/Independent) ကို ဖော်ပြပါ။

**အောက်ပါ အလွှာများက အလွှာ (၁) ကို သက်သေပြမည့် အချက်များ ဖြစ်သည် -**

(၂) ဥပဒေနှင့် ဖွဲ့စည်းပုံ အခြေခံ
- ဥပဒေနှင့် နိုင်ငံတကာဥပဒေကို ဘယ်လို အသုံးချနေသလဲ။ နိုင်ငံတကာတရားရုံးများကို နိုင်ငံရေးကိရိယာအဖြစ် သုံးသပ်ပါ။

(၃) အင်အား နှင့် ဩဇာ
- ဒီအနှစ်သာရကို ဘယ်သူက အင်အားသုံးပြီး အကောင်အထည်ဖော်နေသလဲ။

(၄) ကိုယ်ကျိုးစီးပွား နှင့် နိုင်ငံအကျိုးစီးပွား
- ဘယ်သူက အကျိုးရနေသလဲ။ ဘယ်သူက ဆုံးရှုံးနေသလဲ။ 

(၅) လူမှုရေး၊ သမိုင်း၊ စိတ်ခံစားမှု နှင့် ဖြေရှင်းနည်း
- လူထုစိတ်ခံစားမှုနှင့် သမိုင်းကြောင်းအပေါ် သက်ရောက်မှု။
- ဖြေရှင်းနည်း (Solution Set) ကို နိုင်ငံရေး > လူသားအရေး > ဖွံ့ဖြိုးရေး > ပုဂ္ဂလိက အစီအစဉ်အတိုင်း အဆင့်ဆင့် ဖော်ပြပါ။

(၆) အနာဂတ် အလားအလာ နှင့် စဉ်းစားစရာ
- အနာဂတ်အလားအလာနှင့် နက်နဲသော မေးခွန်းတစ်ခု မေးပါ။
"""

# ==========================================
# SYSTEM PROMPT 2: စကားလုံး အဓိပ္ပာယ်ဖွင့်ဆိုရန်
# ==========================================
system_instruction_term = """
မင်းက နိုင်ငံရေးသိပ္ပံ ပါမောက္ခတစ်ယောက်ပါ။ 
သုံးစွဲသူ ပေးလိုက်တဲ့ နိုင်ငံရေးသိပ္ပံ စကားလုံး (သို့) Term ကို နိုင်ငံရေးသိပ္ပံနည်းကျ အဓိပ္ပာယ်ဖွင့်ဆိုပေးပါ။ 

**စာရေးသားမှု ပုံစံ:**
- ဝါကျများကို တိုတိုရှင်းရှင်း ရေးပါ။ 
- အဓိက ခေါင်းစဉ်များကို မြန်မာဂဏန်း (၁၊ ၂၊ ၃၊ ၄) ဖြင့်သာ ရေးပါ။
- ခေါင်းစဉ်ခွဲများတွင် ဂဏန်းနှင့် အက္ခရာ လုံးဝ မသုံးပါနဲ့။ Bullet point (-) ဖြင့်သာ ရေးပါ။

(၁) အဓိပ္ပာယ် (Definition)
- စကားလုံးရဲ့ အဓိပ္ပာယ်ကို တစ်ကြောင်း သို့မဟုတ် နှစ်ကြောင်းနဲ့ ရှင်းပြပါ။

(၂) အဓိက သဘောတရားများ (Core Concepts)
- ဒီစကားလုံးမှာ ပါဝင်တဲ့ အဓိက အချက်တွေက ဘာလဲ။

(၃) မြန်မာ့အခြေအနေနှင့် ဆက်စပ်မှု (Myanmar Context)
- ဒီစကားလုံးက မြန်မာ့နိုင်ငံရေးမှာ ဘယ်လို သက်ရောက်မှု ရှိသလဲ။

(၄) သတိထားရမည့် အချက် (Misconceptions)
- ဒီစကားလုံးကို လူတွေ ဘယ်လို နားလည်မှားနေတတ်သလဲ။
"""

# ==========================================
# UI တည်ဆောက်ခြင်း
# ==========================================

st.header("၁။ သတင်း/စာသား ခွဲခြမ်းစိတ်ဖြာမှု")

input_mode = st.radio(
    "ထည့်သွင်းမည့် ပုံစံကို ရွေးပါ -",
    ["စာသားတိုက်ရိုက် ထည့်ရန်", "သတင်း Web Link ဖြင့် ထည့်ရန်"],
    horizontal=True
)

user_input_text = ""
url_input = ""

if input_mode == "စာသားတိုက်ရိုက် ထည့်ရန်":
    user_input_text = st.text_area("သတင်း (သို့) စာသားကို ဒီမှာ ထည့်ပါ:", height=200, key="text_input")
else:
    url_input = st.text_input("သတင်း Web Link (URL) ကို ဒီမှာ ထည့်ပါ:", placeholder="https://...", key="url_input")
    st.caption("မှတ်ချက် - သတင်းဝဘ်ဆိုဒ် ဆောင်းပါး Link များကို ဦးစားပေးသုံးပါ။ (Facebook/TikTok Link များ အဆင်မပြေနိုင်ပါ)")

if st.button("ခွဲခြမ်းစိတ်ဖြာမည် (Analyze)", type="primary", key="analyze_btn"):
    final_text = user_input_text.strip()
    
    if input_mode == "သတင်း Web Link ဖြင့် ထည့်ရန်":
        if url_input and url_input.startswith("http"):
            with st.spinner("Web Link မှ သတင်းစာသားများကို ဆွဲထုတ်နေပါတယ်..."):
                extracted = extract_article_text(url_input)
                    if extracted.startswith("ERROR:"):
                        st.error(f"Link မှ စာသားဆွဲထုတ်၍ မရပါ - {extracted}")
                        final_text = ""
                    else:
                        final_text = extracted
                        with st.expander("ဆွဲထုတ်ရရှိသော သတင်းစာသား (Preview)"):
                            st.write(final_text[:1500] + ("..." if len(final_text) > 1500 else ""))
                else:
                    st.warning("ကျေးဇူးပြုပြီး http:// သို့မဟုတ် https:// ဖြင့် စသော မှန်ကန်သည့် Link တစ်ခု ထည့်ပါ။")

            if final_text:
                with st.spinner("Polity က ခွဲခြမ်းစိတ်ဖြာနေပါတယ်..."):
                    try:
                        response = client.chat.completions.create(
                            model=MODEL_NAME,
                            temperature=0.3,
                            messages=[
                                {"role": "system", "content": system_instruction_text},
                                {"role": "user", "content": final_text}
                            ]
                        )
                        st.success("ခွဲခြမ်းစိတ်ဖြာမှု ပြီးစီးပါပြီ!")
                        st.markdown(response.choices[0].message.content)
                        st.divider()
                    except Exception as e:
                        st.error(f"အမှားအယွင်း ဖြစ်ပွားပါတယ်: {e}")
            elif input_mode == "စာသားတိုက်ရိုက် ထည့်ရန်":
                st.warning("ကျေးဇူးပြုပြီး စာသားတစ်ခုခု အရင် ထည့်ပေးပါ။")

st.divider()

# --- အပိုင်း (၂) - စကားလုံး အဓိပ္ပာယ်ရှာမှု ---
st.header("၂။ နိုင်ငံရေးသိပ္ပံ စကားလုံး အဓိပ္ပာယ်ဖွင့်ဆိုချက်")
st.markdown("နိုင်ငံရေးသိပ္ပံဆိုင်ရာ စကားလုံးတစ်လုံးကို ရိုက်ထည့်ပြီး အဓိပ္ပာယ်ကို ရှာဖွေပါ။")

term_input = st.text_input("စကားလုံး ရိုက်ထည့်ပါ:", key="term_input", placeholder="ဥပမာ - ဒီမိုကရေစီ")

if st.button("အဓိပ္ပာယ် ရှာမည် (Define)", type="secondary", key="define_btn"):
    if term_input:
        with st.spinner("အဓိပ္ပာယ် ရှာဖွေနေပါတယ်..."):
            try:
                response_term = client.chat.completions.create(
                    model=MODEL_NAME,
                    temperature=0.3,
                    messages=[
                        {"role": "system", "content": system_instruction_term},
                        {"role": "user", "content": term_input}
                    ]
                )
                st.success(f"'{term_input}' အတွက် အဓိပ္ပာယ် ဖွင့်ဆိုချက်")
                st.markdown(response_term.choices[0].message.content)
            except Exception as e:
                st.error(f"အမှားအယွင်း ဖြစ်ပွားပါတယ်: {e}")
    else:
        st.warning("ကျေးဇူးပြုပြီး စကားလုံးတစ်လုံး အရင် ရိုက်ထည့်ပေးပါ။")
