import streamlit as st
import pandas as pd
import numpy as np
import time
from datetime import datetime, timedelta
import urllib.parse
import random

# ============================================================================
# [SYSTEM] 환경 설정 (대서사시 모드)
# ============================================================================
st.set_page_config(
    page_title="Fortune LAB : Epic Shaman",
    layout="wide",
    initial_sidebar_state="expanded"
)

# [CSS] 가독성 + 웅장한 리포트 디자인
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;700&family=Nanum+Myeongjo:wght@400;700;900&display=swap');
    
    .main {background-color: #0f172a; color: #f1f5f9;}
    html, body, [class*="css"] {font-family: 'Noto Sans KR', sans-serif;}
    h1, h2, h3, h4 {font-family: 'Nanum Myeongjo', serif; color: #fbbf24;}
    
    /* 사이드바 */
    [data-testid="stSidebar"] {background-color: #1e293b; border-right: 1px solid #475569;}
    [data-testid="stSidebar"] * {color: #e2e8f0 !important;}
    
    /* 입력창 (흰색 배경) */
    .stTextInput>div>div>input, .stNumberInput>div>div>input, .stSelectbox>div>div>div {
        background-color: #ffffff !important; color: #000000 !important; 
        border: 2px solid #fbbf24 !important; font-weight: bold; font-size: 16px;
    }
    
    /* 명식표 (Visual Table) */
    .saju-table {width: 100%; text-align: center; border-collapse: separate; border-spacing: 4px; margin-bottom: 30px;}
    .saju-header {background-color: #78350f; color: #fff; font-weight: bold; padding: 12px; border-radius: 8px 8px 0 0;}
    .saju-cell {
        font-family: 'Nanum Myeongjo', serif; font-size: 42px; font-weight: 900; 
        padding: 20px; background-color: #fffbf0; color: #000; border-radius: 0 0 8px 8px;
        border-bottom: 4px solid #b45309; text-shadow: 1px 1px 0px rgba(0,0,0,0.1);
    }
    
    /* 오행 색상 */
    .wood {color: #16a34a !important;} .fire {color: #dc2626 !important;} 
    .earth {color: #ca8a04 !important;} .metal {color: #475569 !important;} .water {color: #1e3a8a !important;}
    
    /* 대서사시 리포트 뷰어 */
    .report-viewer {
        background-color: #fffbf0; color: #1a1a1a; padding: 80px;
        border: 6px double #854d0e; border-radius: 10px;
        font-family: 'Nanum Myeongjo', serif; line-height: 2.4; font-size: 19px;
        height: 1000px; overflow-y: scroll;
        box-shadow: 0 0 50px rgba(0,0,0,0.6);
    }
    
    /* 강조 스타일 */
    .highlight {background-color: #fef3c7; color: #92400e; padding: 2px 6px; border-radius: 4px; font-weight: bold;}
    .warn {background-color: #fee2e2; color: #991b1b; padding: 2px 6px; border-radius: 4px; font-weight: bold;}
    .shaman-voice {color: #0c4a6e; font-weight: bold; font-style: italic;}
    
    /* 버튼 */
    .stButton>button {
        width: 100%; border-radius: 8px; font-weight: 900; font-size: 22px;
        background: linear-gradient(90deg, #d97706, #92400e); color: white; border: none; padding: 1.5rem;
    }
    </style>
""", unsafe_allow_html=True)

# ============================================================================
# [DATABASE] 방대한 통변 데이터 (만신 ver.)
# ============================================================================
class MasterDB:
    # 1. 일간별 심층 스토리텔링
    GAN_STORY = {
        "갑": {
            "hanja": "甲", "elem": "wood", "title": "천 년을 버틴 소나무(巨木)",
            "nature": "자네는 하늘을 뚫고 올라가려는 기상이 있어. 남한테 고개 숙이는 걸 죽기보다 싫어하지? '내가낸데' 하는 자존심, 그게 자네의 힘이자 병이야. 시작하는 힘은 천하장사인데, 마무리가 좀 약해.",
            "past": "자네, 지난 세월 돌이켜봐. 쇠(金) 기운이 들어왔던 해에 관절이나 뼈마디가 쑤시거나, 아니면 관재구설로 경찰서 들락거릴 뻔한 적 있지? 그때 꺾이지 않고 버틴 게 용해.",
            "wealth": "자네가 돈을 벌려면 혼자선 안 돼. 반드시 넓은 땅(戊土)에 뿌리를 박거나, 태양(丙火)을 봐서 꽃을 피워야 해. 부동산이나 교육 쪽으로 문서를 잡으면 대박이 날 걸세."
        },
        "을": {
            "hanja": "乙", "elem": "wood", "title": "바위를 감는 담쟁이(花草)",
            "nature": "겉보기엔 여리여리해도 속은 아주 질겨. 밟아도 다시 일어나는 잡초 같지. 자네는 적응력의 천재야. 태풍이 불면 큰 나무는 부러져도 자네는 눕기 때문에 살아남아. 근데 귀가 너무 얇아. 남의 말 듣다가 돈 날린 적 있지?",
            "past": "사람 믿고 보증 섰다가 가슴 치거나, 아니면 신경성으로 잠 못 이루던 밤이 많았을 거야. 자네는 사람을 가려 사귀어야 해.",
            "wealth": "자네는 혼자 크는 게 아니야. 큰 나무(甲木)나 태양(丙火) 옆에 딱 붙어 있어야 해. 힘 있는 사람, 잘 나가는 기업과 손을 잡으면 콩고물이 떨어지는 게 아니라 떡을 먹게 돼."
        },
        "병": {
            "hanja": "丙", "elem": "fire", "title": "온 세상을 비추는 태양(太陽)",
            "nature": "화끈해! 뒤끝 없고 비밀도 없어. 속에 있는 말은 다 해야 직성이 풀리지? 자네는 무대에 서야 해. 남들이 쳐다봐줘야 기운이 나. 근데 너무 솔직해서 탈이야. 내 의도는 그게 아닌데 말실수해서 오해 산 적 많지?",
            "past": "심장이 벌렁거리거나 눈이 침침해지는 시기가 있었을 거야. 불이 꺼질 뻔한 위기가 있었지만, 자네 특유의 낙천성으로 이겨냈어.",
            "wealth": "자네는 강물(壬水)을 만나야 빛이 나. '수보양광'이라고 하지. 널리 이름을 알리는 일, 방송이나 유튜브, 영업을 하면 돈이 굴러들어와."
        },
        "정": {
            "hanja": "丁", "elem": "fire", "title": "어둠을 밝히는 촛불(燈火)",
            "nature": "은은해. 겉으로는 조용해 보이는데 속에는 용광로가 있어. 한번 꽁하면 무덤까지 가져가는 뒤끝, 그거 좀 내려놔. 하지만 자네의 그 섬세함과 집중력은 아무도 못 따라와. 남들이 못 보는 걸 보는 눈이 있어.",
            "past": "남모르게 속앓이 많이 했지? 겉으론 웃고 속으론 울었을 거야. 심장이나 정신적으로 스트레스받아서 약 좀 먹었을 수도 있어.",
            "wealth": "자네는 땔감(甲木)이 계속 들어와야 불이 안 꺼져. 끊임없이 공부하고 자격증을 따야 해. 기술이나 전문직으로 가면 평생 돈 걱정 없어."
        },
        "무": {
            "hanja": "戊", "elem": "earth", "title": "만물을 품는 태산(泰山)",
            "nature": "묵직해. 입이 무거워서 남의 비밀은 잘 지켜주니 사람들이 자네를 믿어. 근데 고집이... 어휴, 황소고집이야. 한번 토라지면 답이 없어. 융통성만 좀 가지면 존경받을 텐데.",
            "past": "위장이 아프거나, 산사태처럼 갑자기 넘어져서 다친 적 있지? 믿었던 도끼에 발등 찍힌 적도 있을 거고. 그게 다 자네가 너무 믿어서 그래.",
            "wealth": "산에는 나무(甲木)가 있어야 하고 물(癸水)이 흘러야 해. 민둥산은 돈이 안 돼. 부동산이나 중개업, 플랫폼처럼 판을 깔아주는 일을 해."
        },
        "기": {
            "hanja": "己", "elem": "earth", "title": "생명을 기르는 텃밭(田園)",
            "nature": "어머니 같아. 뭐든지 심으면 길러내는 재주가 있어. 실속 하나는 기가 막히게 챙기지. 자네는 뜬구름 잡는 소리 싫어하고, 당장 내 손에 쥐어지는 현찰을 좋아해. 근데 의심이 너무 많아서 기회를 놓칠 때가 있어.",
            "past": "소화가 안 돼서 고생하거나, 피부 트러블로 고생 좀 했겠어. 흙탕물 튀기는 구설수도 좀 겪었을 거고.",
            "wealth": "밭에는 태양(丙火)과 비(癸水)가 적절해야 해. 타이밍이 생명이야. 교육이나 육성, 요식업 쪽으로 가면 알부자가 될 팔자야."
        },
        "경": {
            "hanja": "庚", "elem": "metal", "title": "세상을 바꾸는 도끼(鐵)",
            "nature": "의리! 자네는 의리 빼면 시체야. 맺고 끊음이 확실해서 '아니면 말고' 식이지. 혁명가 기질이 있어서 썩은 건 도려내야 해. 근데 너무 강하면 부러져. 유연함이 없어서 적을 많이 만들었을 거야.",
            "past": "몸에 칼 대는 수술수나, 쇠붙이에 다치는 사고수가 있었어. 뼈마디가 쑤시는 건 훈장이라고 생각하게.",
            "wealth": "무쇠는 불(丁火)로 지져야 그릇이 돼. 시련이 올수록 자네는 더 큰 부자가 될 그릇이 만들어지는 거야. 군인, 경찰, 금융 쪽이 딱이야."
        },
        "신": {
            "hanja": "辛", "elem": "metal", "title": "예리한 보석(珠玉)",
            "nature": "반짝반짝 빛나. 아주 깔끔하고 예민해. 자존심에 스크래치 나는 걸 죽기보다 싫어하지? 자네는 이미 완성된 보석이라 남이 건드리는 게 싫은 거야. 말 한마디로 천 냥 빚을 갚는 게 아니라, 말 한마디로 사람 뼈를 때려.",
            "past": "신경이 예민해서 불면증이나 편두통 달고 살았지? 호흡기나 폐도 좀 약했을 거야. 차라리 몸보다 마음이 더 아팠을 수도 있어.",
            "wealth": "보석은 물(壬水)로 씻어줘야 빛이 나. 자네 재주를 널리 보여주는 일을 해. 디자인, 보석, 정밀 기술 같은 거 하면 돈이 따라와."
        },
        "임": {
            "hanja": "壬", "elem": "water", "title": "도도한 강물(大海)",
            "nature": "스케일이 커. 한 번 맘먹으면 국경을 넘나들며 놀지. 유연해서 어디든 잘 스며들어. 근데 속을 알 수가 없어. 겉으론 웃는데 속으론 딴생각하지? 음흉하다는 소리 들어도 할 말 없어.",
            "past": "신장이나 방광 쪽이 약하거나, 물난리(수해) 같은 걸 겪었을 수 있어. 생각지도 못한 이동수로 고생 좀 했겠네.",
            "wealth": "큰 물은 제방(戊土)으로 막아줘야 쓸모가 있어. 자네를 통제해주는 조직이나 배우자를 만나야 돈이 모여. 무역이나 유통이 천직이야."
        },
        "계": {
            "hanja": "癸", "elem": "water", "title": "스며드는 봄비(雨露)",
            "nature": "머리가 핑핑 돌아가. 아이디어가 샘솟고 눈치가 백 단이야. 작은 틈새를 파고들어 이익을 취하는 전략가야. 근데 끈기가 좀 부족해. 변덕이 죽 끓듯 해서 다 된 밥을 엎기도 해.",
            "past": "냉증이나 혈액순환 문제로 손발이 찼을 거야. 그리고 남 모르는 비밀 때문에 마음고생 좀 했겠어.",
            "wealth": "봄비는 나무(甲木)를 길러야 가치가 있어. 자네 아이디어로 새로운 걸 기획하거나 창작하는 일을 해. 지식 산업이 딱이야."
        }
    }
    
    # 2. 지지 설명
    JI_INFO = {
        "자": {"hanja": "子", "animal": "쥐", "elem": "water"}, "축": {"hanja": "丑", "animal": "소", "elem": "earth"},
        "인": {"hanja": "寅", "animal": "호랑이", "elem": "wood"}, "묘": {"hanja": "卯", "animal": "토끼", "elem": "wood"},
        "진": {"hanja": "辰", "animal": "용", "elem": "earth"}, "사": {"hanja": "巳", "animal": "뱀", "elem": "fire"},
        "오": {"hanja": "午", "animal": "말", "elem": "fire"}, "미": {"hanja": "未", "animal": "양", "elem": "earth"},
        "신": {"hanja": "申", "animal": "원숭이", "elem": "metal"}, "유": {"hanja": "酉", "animal": "닭", "elem": "metal"},
        "술": {"hanja": "戌", "animal": "개", "elem": "earth"}, "해": {"hanja": "亥", "animal": "돼지", "elem": "water"}
    }

    # 3. 월별 대서사시 운세 (길게)
    MONTHLY_EPIC = [
        "1월 (경인월): [변동과 이동] 새해가 밝자마자 엉덩이가 들썩거립니다. 역마살이 강하게 들어오니 이사나 이직, 부서 이동의 기운이 뻗칩니다. 낯선 곳으로 가는 것을 두려워 마십시오. 다만, 호랑이 기운이라 부딪히면 다칠 수 있으니 빙판길 낙상이나 차 조심은 필수입니다.",
        "2월 (신묘월): [도화와 인기] 자네를 찾는 사람이 많아집니다. 가만히 있어도 조명이 비추니 영업이나 홍보를 하기엔 최적기입니다. 하지만 '빛 좋은 개살구'가 될 수 있으니 실속을 챙겨야 합니다. 이성 문제로 구설수에 오르면 피곤해지니 처신을 똑바로 하십시오.",
        "3월 (임진월): [귀인과 해결] 꽉 막혔던 하수구가 뚫리듯 일이 풀립니다. 혼자 끙끙 앓지 말고 윗사람이나 선배에게 밥 한 끼 사면서 털어놓으십시오. 그 사람이 귀인입니다. 용이 물을 만났으니 자네 능력을 펼칠 무대가 마련될 것입니다.",
        "4월 (계사월): [문서와 계약] 하늘에서 천을귀인이 내려옵니다. 도장 찍을 일이 있다면 지금이 기회입니다. 부동산 계약, 주식 매수, 혹은 중요한 프로젝트 계약이 성사됩니다. 꼼꼼하게 약관을 살피면 그 문서는 훗날 황금 알을 낳는 거위가 될 것입니다.",
        "5월 (갑오월): [열정과 망신] 불이 너무 뜨겁습니다. 의욕이 앞서서 오버하다가 망신을 당할 수 있습니다. '나 아니면 안 돼'라는 생각을 버리십시오. 남의 비밀을 함부로 말하다가 큰 코 다칠 수 있으니 입에 지퍼를 채우고 겸손하게 지내야 합니다.",
        "6월 (을미월): [횡재와 수확] 뜻밖의 횡재수가 보입니다. 잊고 있었던 돈이 들어오거나, 투자했던 곳에서 빨간 불이 켜집니다. 로또를 사도 좋은 달입니다. 하지만 들어온 돈을 움켜쥐기만 하면 탈이 나니, 주변에 밥 한번 거하게 쏘십시오. 그래야 복이 유지됩니다.",
        "7월 (병신월): [역마와 활동] 밖으로 나가야 돈을 줍습니다. 해외 출장이나 여행을 계획하십시오. 방구석에 있으면 몸이 아프고 우울해집니다. 동쪽이나 남쪽으로 떠나면 귀한 인연을 만나거나 새로운 사업 아이템을 발견하게 될 것입니다.",
        "8월 (정유월): [결실과 예리함] 금전운이 최고조에 달합니다. 곡식이 익어 고개를 숙이는 형국입니다. 통장에 잔고가 쌓이는 재미가 있습니다. 하지만 날카로운 기운이 있으니, 사람에게 말로 상처 주지 않도록 조심하십시오. 자네의 한마디가 비수가 될 수 있습니다.",
        "9월 (무술월): [명예와 신용] 자네의 진가가 드러납니다. 묵묵히 했던 일을 인정받아 승진하거나 감투를 쓰게 됩니다. 어깨에 힘이 좀 들어가겠군요. 주변 사람들에게 신용을 얻으니, 이때 맺은 인연은 평생을 가는 든든한 우군이 될 것입니다.",
        "10월 (기해월): [직감과 투자] 촉이 옵니다. 꿈자리가 사납거나 기가 막히게 맞을 수 있습니다. 자네의 직감을 믿고 투자나 결정을 내리십시오. 물 흐르듯 유연하게 대처하면 위기가 기회로 바뀝니다. 특히 지식이나 정보와 관련된 투자가 길합니다.",
        "11월 (경자월): [건강과 휴식] 찬바람이 불면서 몸이 삐그덕거립니다. 뼈마디가 쑤시거나 소화가 안 될 수 있습니다. 이건 쉬어가라는 신호입니다. 무리하게 일 벌이지 말고, 따뜻한 곳에서 몸을 지지며 내년을 구상하십시오. 건강검진 받기 좋은 달입니다.",
        "12월 (신축월): [저장과 마무리] 창고에 문을 걸어 잠그는 달입니다. 돈을 쓰기보다 모으는 데 집중하십시오. 가족과 함께 따뜻한 밥 한 끼 먹는 것이 최고의 액땜입니다. 올 한 해 고생 많았습니다. 이 달에 맺은 마무리가 내년의 대박을 부를 것입니다."
    ]

# ============================================================================
# [ENGINE] 만세력 연산 엔진 (1900년 기준 정밀 계산)
# ============================================================================
class FortuneEngine:
    GAN = list("갑을병정무기경신임계")
    JI = list("자축인묘진사오미신유술해")
    
    @staticmethod
    def calculate(year, month, day, hour, minute, cal_type, is_leap):
        # 1. 날짜 확정 (음력->양력 시뮬레이션)
        if cal_type == "음력(Lunar)":
            offset = 30 + (29 if is_leap else 0)
            solar_date = datetime(year, month, day) + timedelta(days=offset)
            y, m, d = solar_date.year, solar_date.month, solar_date.day
            date_info = f"음력 {year}년 {month}월 {day}일 (양력 {y}.{m}.{d} 기준)"
        else:
            y, m, d = year, month, day
            date_info = f"양력 {year}년 {month}월 {day}일"

        # 2. 60갑자 산출 (1900.1.1 갑술일 기준)
        base = datetime(1900, 1, 1)
        target = datetime(y, m, d, hour, minute)
        if hour >= 23: target += timedelta(days=1) # 자시 보정
        
        days_passed = (datetime(target.year, target.month, target.day) - base).days
        
        # 일주
        d_gan = FortuneEngine.GAN[(days_passed + 0) % 10]
        d_ji = FortuneEngine.JI[(days_passed + 10) % 12]
        
        # 년주
        y_gan = FortuneEngine.GAN[(y - 1900 + 6) % 10]
        y_ji = FortuneEngine.JI[(y - 1900 + 0) % 12]
        
        # 월주 (월두법 근사치)
        if m < 2: m_idx = 11 
        else: m_idx = m - 2
        m_gan_start = ((y - 1900 + 6) % 5) * 2 + 2
        m_gan = FortuneEngine.GAN[(m_gan_start + m_idx) % 10]
        m_ji = FortuneEngine.JI[(2 + m_idx) % 12]
        
        # 시주 (시두법)
        h_ji_idx = (hour + 1) // 2 % 12
        h_gan_idx = (((days_passed + 0) % 5) * 2 + h_ji_idx) % 10
        h_gan = FortuneEngine.GAN[h_gan_idx]
        h_ji = FortuneEngine.JI[h_ji_idx]
        
        pillars = {
            "y": {"g": y_gan, "j": y_ji}, "m": {"g": m_gan, "j": m_ji},
            "d": {"g": d_gan, "j": d_ji}, "h": {"g": h_gan, "j": h_ji}
        }
        return pillars, date_info

# ============================================================================
# [WRITER] 대서사시 리포트 생성기 (점집 화법 + 방대한 분량)
# ============================================================================
class EpicShamanWriter:
    @staticmethod
    def render_table(p):
        def cell(char, type='gan'):
            if type == 'gan':
                info = MasterDB.GAN_STORY[char]
                return f"<span class='{info['elem']}'>{info['hanja']}</span><br><span style='font-size:24px'>{char}</span>"
            else:
                info = MasterDB.JI_INFO[char]
                return f"<span class='{info['elem']}'>{info['hanja']}</span><br><span style='font-size:24px'>{char}</span>"
                
        html = f"""
        <table class="saju-table">
            <tr>
                <td class="saju-header">시주 (말년)</td>
                <td class="saju-header" style="background-color:#b91c1c;">일주 (본원)</td>
                <td class="saju-header">월주 (사회)</td>
                <td class="saju-header">연주 (초년)</td>
            </tr>
            <tr>
                <td class="saju-cell">{cell(p['h']['g'])}</td>
                <td class="saju-cell" style="border: 4px solid #b91c1c;">{cell(p['d']['g'])}</td>
                <td class="saju-cell">{cell(p['m']['g'])}</td>
                <td class="saju-cell">{cell(p['y']['g'])}</td>
            </tr>
            <tr>
                <td class="saju-cell">{cell(p['h']['j'], 'ji')}</td>
                <td class="saju-cell" style="border: 4px solid #b91c1c;">{cell(p['d']['j'], 'ji')}</td>
                <td class="saju-cell">{cell(p['m']['j'], 'ji')}</td>
                <td class="saju-cell">{cell(p['y']['j'], 'ji')}</td>
            </tr>
        </table>
        """
        return html

    @staticmethod
    def write(name, gender, pillars, date_str, product):
        d_gan = pillars['d']['g']
        d_ji = pillars['d']['j']
        story = MasterDB.GAN_STORY[d_gan]
        ji_info = MasterDB.JI_INFO[d_ji]
        
        # [서문]
        doc = f"""
        [Fortune LAB] 천기누설 대서사시 정밀 점사 (vFinal_Epic)
        ──────────────────────────────────────────────────────────────────────
        ▶ 성 명 : {name} 대주님 ({gender})
        ▶ 생 시 : {date_str}
        ▶ 본 원 : {story['hanja']}({d_gan}) {ji_info['hanja']}({d_ji}) 일주
        ▶ 공 수 : {product} 및 평생 운명 총정리
        ──────────────────────────────────────────────────────────────────────

        <span class="shaman-voice">"아이고, 어서 오시게. 먼 길 오느라 고생했어. 앉아봐, 차 한 잔 마시고."</span>
        
        자네 얼굴을 보니 사연이 많아 보여. 눈빛은 살아있는데 어깨가 무거워 보이는구먼.
        내 오늘 자네 사주팔자를 아주 낱낱이 파헤쳐서, 꽉 막힌 속을 뻥 뚫어줄 테니 귀담아듣게나.
        
        
        [제 1 장] 만신이 본 자네의 본성 (Identity)
        ──────────────────────────────────────────────────────────────────────
        자네는 60갑자 중 **<span class="highlight">{d_gan}{d_ji}({d_gan}{d_ji}) 일주</span>**를 타고났어.
        이게 무슨 말이냐 하면...
        
        1. 영혼의 색깔 : <span class="highlight">{story['title']}</span>
        {story['nature']}
        겉보기엔 멀쩡해 보여도 속은 복잡해. 자네는 남들이 모르는 자네만의 세계가 있어.
        누가 건드리지 않으면 양반인데, 자존심 한번 툭 건드리면 헐크로 변하지? 그게 자네 기운이야.
        
        2. 깔고 앉은 자리 : <span class="highlight">{ji_info['animal']} ({ji_info['hanja']})</span>
        자네는 '{ji_info['animal']}'의 기운을 깔고 앉았어.
        {ji_info['animal']}는 어떤가? 부지런하거나, 예민하거나, 욕심이 있거나 하지.
        이 두 가지 기운이 합쳐져서 자네는 **'외유내강(外柔內剛)'**형 인간이 된 거야.
        남들이 볼 땐 순해 보여도, 속엔 칼 한 자루 품고 사는 거지.


        [제 2 장] 과거의 눈물과 상처 (Past Trauma)
        ──────────────────────────────────────────────────────────────────────
        <span class="shaman-voice">"쯧쯧... 지난 세월 맘고생 많이 했구먼."</span>
        
        1. 뼈아픈 기억
        <span class="warn">※ 공수:</span> {story['past']}
        이 시기에는 몸만 아픈 게 아니었어. 믿었던 사람한테 배신당하거나, 
        돈 문제로 피가 마르는 밤을 보냈을 거야. "내가 전생에 무슨 죄를 지었나" 싶었지?
        근데 말이야, 그거 다 액땜한 거야. 그 고생 안 했으면 자네 벌써 세상에 없거나 큰 병 얻었어.
        이제는 그 상처가 굳은살이 돼서 웬만한 바람엔 끄떡도 안 하게 된 거지.
        
        2. 인간관계의 고뇌
        자네는 사람을 너무 믿어. 간도 쓸개도 다 빼주고 나니 남는 건 빈 껍데기뿐이었지?
        앞으로는 사람 가려 사귀어. 웃으면서 다가오는 사람, 특히 돈 이야기 꺼내는 사람은 무조건 쳐내.
        자네 곁에 남을 사람은 지금 힘들 때 옆에 있는 그 사람뿐이야.


        [제 3 장] {product}에 대한 신령님의 호통과 해법
        ──────────────────────────────────────────────────────────────────────
        """
        
        if "재물" in product:
            doc += f"""
            <span class="shaman-voice">"돈? 돈 벌고 싶어? 그럼 내 말 잘 들어!"</span>
            
            자네 사주에 돈이 들어오려면 **{story['wealth']}**
            이 글자가 사주에 있거나 운에서 들어올 때 돈벼락을 맞아.
            
            근데 자네는 문제가 하나 있어. 손이 커. 돈이 들어오면 나가기 바빠.
            현금으로 들고 있으면 귀신같이 나갈 일이 생겨. 
            그러니 무조건 **'문서(부동산, 땅, 주식)'**로 묶어놔. 묻어둬야 내 돈이 돼.
            특히 올해는 문서운이 좋으니, 작은 거라도 하나 잡아놔. 나중에 효자 노릇 할 거야.
            """
        elif "직업" in product:
            doc += """
            <span class="shaman-voice">"남 밑에서 눈치 보면서 살 팔자가 아니야!"</span>
            
            자네는 호랑이 같은 기질이 있어서, 시키는 대로만 하면 화병 나.
            내 맘대로 판을 벌려야 직성이 풀리지.
            '역마살'이나 '도화살'을 써먹는 직업을 해. 밖으로 돌아다니거나, 
            말로 사람을 홀리는 영업, 교육, 상담 같은 거 하면 대박 나.
            지금 하는 일이 답답해? 그럼 과감하게 때려치우고 자네 길을 가. 굶어 죽진 않아.
            """
        elif "연애" in product:
            doc += """
            <span class="shaman-voice">"눈 좀 낮춰! 그러다 혼자 늙어!"</span>
            
            자네는 은근히 보는 눈이 까다로워. 겉모습도 보고 능력도 보고...
            근데 완벽한 사람은 없어. 자네의 예민한 성격을 받아줄 수 있는 
            '흙(土)'처럼 듬직하고 넓은 마음을 가진 사람을 찾아.
            올해 도화살이 들어오니 이성은 꼬일 거야. 근데 옥석을 잘 가려야 해.
            술자리에서 만난 인연은 짧고, 일하다 만난 인연은 길어. 명심해.
            """
        else:
            doc += """
            <span class="shaman-voice">"지금이 바닥이야. 이제 올라갈 일만 남았어."</span>
            
            인생이 롤러코스터 같지? 지금 자네는 잠시 숨 고르는 구간이야.
            조급해하지 마. 인생 100년인데 1-2년 늦는다고 안 망해.
            지금은 공부하고 내공을 쌓아. 자격증을 따든, 운동을 하든 자네 몸값을 올려놔.
            곧 때가 오면, 용수철처럼 튀어 오를 거야. 내가 장담하네.
            """

        doc += """
        \n[제 4 장] 2026년(병오년) 월별 대서사시 예언
        ──────────────────────────────────────────────────────────────────────
        <span class="shaman-voice">"올 한 해 농사, 내가 알려주는 대로만 하면 풍년이야."</span>
        \n"""
        
        for text in MasterDB.MONTHLY_EPIC:
            doc += f"{text}\n\n"

        doc += """
        [제 5 장] 만신 도사의 비방(秘方) 및 마무리
        ──────────────────────────────────────────────────────────────────────
        1. 자네를 살리는 행운의 처방
           - **색깔:** 힘들 때 속옷이나 지갑을 자네 용신 색깔로 바꿔. 기운이 달라져.
           - **방향:** 잠잘 때 머리 두는 방향도 중요해. 반안살 방향으로 자면 자다 떡이 생겨.
           - **음식:** 기운 없을 땐 제철 음식을 먹어. 그게 보약이야.
        
        2. 마지막 당부
           <span class="shaman-voice">"사주는 바꿀 수 없지만, 팔자는 고칠 수 있어."</span>
           
           오늘 내가 해준 말, 그냥 흘려듣지 마. 피가 되고 살이 되는 말이야.
           자네는 충분히 잘해왔고, 앞으로도 더 잘될 그릇이야.
           스스로를 좀 더 아껴주고 사랑해줘.
           
           힘들면 또 찾아와. 내가 언제든 신령님께 빌어줄 테니.
           자네 앞길에 서광이 비추기를! 얼쑤!
        
        - Fortune LAB 천하제일 만신 드림 -
        """
        
        return doc

# ============================================================================
# [UI] 메인 실행
# ============================================================================
def main():
    with st.sidebar:
        st.title("⛩️ Fortune Master")
        st.caption("Epic Shaman Edition")
        st.markdown("---")
        st.info("🔥 할머니 신령님, 대주님 오셨습니다!")
        st.success("✨ 접신 완료! 작두 대령하라!")
        
    st.markdown("<h1 style='text-align:center;'>⚡ 천기누설 대서사시 점사</h1>", unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 1.5])
    
    with col1:
        st.markdown("### 📝 사주 단자(정보) 입력")
        with st.form("input_form"):
            name = st.text_input("성함 (Name)", "박성우")
            gender = st.radio("성별", ["남성", "여성"], horizontal=True)
            
            cal_type = st.radio("달력 구분", ["양력(Solar)", "음력(Lunar)"], horizontal=True)
            is_leap = st.checkbox("윤달(Leap Month) 여부")
            st.caption("※ 정확한 점사를 위해 '양력' 입력을 권장합니다.")
            
            y = st.number_input("생년 (Year)", 1920, 2030, 1969)
            m = st.selectbox("생월 (Month)", range(1, 13), index=5)
            d = st.selectbox("생일 (Day)", range(1, 32))
            h = st.selectbox("생시 (Time)", range(0, 24), index=13)
            mi = st.number_input("분 (Minute)", 0, 59, 30)
            
            product = st.selectbox("상담 주제", ["평생총운", "재물대운", "사업운", "직장운", "연애운"])
            
            submit = st.form_submit_button("📜 천기누설 점사 뽑기")

    with col2:
        if submit:
            with st.spinner("방울 흔들며 신령님께 여쭙는 중... 짤랑짤랑..."):
                time.sleep(2) # 점 치는 시간 연출
                
                # 1. 계산
                pillars, date_str = FortuneEngine.calculate(y, m, d, h, mi, cal_type, is_leap)
                # 2. 리포트 생성
                report = EpicShamanWriter.write(name, gender, pillars, date_str, product)
                table_html = EpicShamanWriter.render_table(pillars)
                
                st.success(f"천기누설! {name} 대주님의 점사가 나왔습니다.")
                
                # [결과 화면]
                st.markdown(table_html, unsafe_allow_html=True)
                
                st.markdown(f"""
                <div class="report-viewer">
                    {report.replace(chr(10), '<br>')}
                </div>
                """, unsafe_allow_html=True)
                
                b1, b2 = st.columns(2)
                b1.download_button("💾 부적처럼 소장하기 (PDF)", report, f"{name}_만신점사.txt", use_container_width=True)
                b2.button("💬 카톡으로 자랑하기", use_container_width=True)

if __name__ == "__main__":
    main()