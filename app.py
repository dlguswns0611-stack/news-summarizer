import streamlit as st
import requests
from bs4 import BeautifulSoup
import datetime
import nltk
from sumy.parsers.plaintext import PlaintextParser
from sumy.nlp.tokenizers import Tokenizer
from sumy.summarizers.lex_rank import LexRankSummarizer

# --- NLTK 데이터 다운로드 (최초 1회 실행됨) ---
@st.cache_resource
def setup_nltk():
    nltk.download('punkt')
    nltk.download('punkt_tab')

setup_nltk()

# --- 1. 뉴스 검색 로직 (구글 뉴스 RSS 크롤링) ---
def fetch_google_news(keyword, start_date, end_date):
    """구글 뉴스 RSS를 활용해 기간 및 키워드 기반으로 기사 링크를 가져옵니다."""
    # 날짜 포맷 변환 (YYYY-MM-DD)
    start_str = start_date.strftime("%Y-%m-%d")
    end_str = end_date.strftime("%Y-%m-%d")
    
    # 구글 뉴스 RSS URL (한국어 설정)
    url = f"https://news.google.com/rss/search?q={keyword}+after:{start_str}+before:{end_str}&hl=ko&gl=KR&ceid=KR:ko"
    
    try:
        response = requests.get(url)
        soup = BeautifulSoup(response.content, "xml")
        items = soup.find_all("item")
        
        news_list = []
        for item in items[:5]:  # 상위 5개 기사만 추출
            news_list.append({
                "title": item.title.text,
                "link": item.link.text,
                "pub_date": item.pubDate.text
            })
        return news_list
    except Exception as e:
        st.error(f"뉴스 검색 중 오류 발생: {e}")
        return []

# --- 2. 기사 본문 추출 로직 ---
def get_article_text(url):
    """기사 링크에 접속하여 본문(p 태그) 텍스트를 크롤링합니다."""
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
    try:
        res = requests.get(url, headers=headers, timeout=5)
        soup = BeautifulSoup(res.text, 'html.parser')
        # 일반적인 언론사 페이지의 본문은 보통 p 태그 안에 존재함
        paragraphs = soup.find_all('p')
        text = " ".join([p.text for p in paragraphs if len(p.text) > 20])
        return text
    except:
        return ""

# --- 3. 로컬 NLP 요약 로직 (LexRank 알고리즘) ---
def summarize_text(text, sentences_count=3):
    """Sumy 라이브러리를 사용해 텍스트에서 가장 중요한 문장을 추출(Extractive)합니다."""
    if not text or len(text) < 100:
        return "본문이 너무 짧거나 크롤링 보안에 막혀 요약할 수 없습니다."
    
    try:
        parser = PlaintextParser.from_string(text, Tokenizer("korean"))
        summarizer = LexRankSummarizer()
        summary_sentences = summarizer(parser.document, sentences_count)
        
        # 추출된 문장들을 하나의 문자열로 합침
        return " ".join([str(sentence) for sentence in summary_sentences])
    except Exception as e:
        return "요약 알고리즘 처리 중 오류가 발생했습니다."

# --- 4. Streamlit UI 구성 ---
st.set_page_config(page_title="로컬 뉴스 검색 & 요약기", page_icon="📰", layout="centered")

st.title("📰 키워드 뉴스 크롤링 & 로컬 요약 봇")
st.write("외부 API 없이 구글 뉴스 RSS와 로컬 NLP(LexRank)를 활용해 뉴스를 수집하고 요약합니다.")

st.divider()

with st.form("input_form"):
    col1, col2 = st.columns(2)
    with col1:
        keyword = st.text_input("🔍 검색 키워드 (필수)", placeholder="예: 전기차 배터리")
    with col2:
        today = datetime.date.today()
        date_range = st.date_input("📅 뉴스 검색 기간", value=(today - datetime.timedelta(days=7), today))
    
    submitted = st.form_submit_button("크롤링 및 요약 실행")

# --- 5. 결과 출력 로직 ---
if submitted:
    if not keyword:
        st.warning("⚠️ 검색할 키워드를 입력해 주세요.")
    elif len(date_range) != 2:
        st.warning("⚠️ 검색 시작일과 종료일을 모두 선택해 주세요.")
    else:
        start_date, end_date = date_range
        
        with st.spinner("뉴스를 크롤링하고 로컬 알고리즘으로 요약하는 중입니다... ⏳"):
            news_results = fetch_google_news(keyword, start_date, end_date)
            
            if not news_results:
                st.info("조건에 맞는 뉴스를 찾지 못했습니다.")
            else:
                st.subheader(f"💡 '{keyword}' 관련 뉴스 요약 결과")
                
                for idx, news in enumerate(news_results, 1):
                    # 각 기사별 텍스트 추출 및 요약 진행
                    raw_text = get_article_text(news['link'])
                    summary = summarize_text(raw_text, sentences_count=2)
                    
                    with st.expander(f"{idx}. {news['title']}", expanded=True):
                        st.markdown(f"**핵심 문장 요약:**\n> {summary}")
                        st.markdown(f"[기사 원문 보러가기]({news['link']})")import streamlit as st
import requests
from bs4 import BeautifulSoup
import datetime
import nltk
from sumy.parsers.plaintext import PlaintextParser
from sumy.nlp.tokenizers import Tokenizer
from sumy.summarizers.lex_rank import LexRankSummarizer

# --- NLTK 데이터 다운로드 (최초 1회 실행됨) ---
@st.cache_resource
def setup_nltk():
    nltk.download('punkt')
    nltk.download('punkt_tab')

setup_nltk()

# --- 1. 뉴스 검색 로직 (구글 뉴스 RSS 크롤링) ---
def fetch_google_news(keyword, start_date, end_date):
    """구글 뉴스 RSS를 활용해 기간 및 키워드 기반으로 기사 링크를 가져옵니다."""
    # 날짜 포맷 변환 (YYYY-MM-DD)
    start_str = start_date.strftime("%Y-%m-%d")
    end_str = end_date.strftime("%Y-%m-%d")
    
    # 구글 뉴스 RSS URL (한국어 설정)
    url = f"https://news.google.com/rss/search?q={keyword}+after:{start_str}+before:{end_str}&hl=ko&gl=KR&ceid=KR:ko"
    
    try:
        response = requests.get(url)
        soup = BeautifulSoup(response.content, "xml")
        items = soup.find_all("item")
        
        news_list = []
        for item in items[:5]:  # 상위 5개 기사만 추출
            news_list.append({
                "title": item.title.text,
                "link": item.link.text,
                "pub_date": item.pubDate.text
            })
        return news_list
    except Exception as e:
        st.error(f"뉴스 검색 중 오류 발생: {e}")
        return []

# --- 2. 기사 본문 추출 로직 ---
def get_article_text(url):
    """기사 링크에 접속하여 본문(p 태그) 텍스트를 크롤링합니다."""
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
    try:
        res = requests.get(url, headers=headers, timeout=5)
        soup = BeautifulSoup(res.text, 'html.parser')
        # 일반적인 언론사 페이지의 본문은 보통 p 태그 안에 존재함
        paragraphs = soup.find_all('p')
        text = " ".join([p.text for p in paragraphs if len(p.text) > 20])
        return text
    except:
        return ""

# --- 3. 로컬 NLP 요약 로직 (LexRank 알고리즘) ---
def summarize_text(text, sentences_count=3):
    """Sumy 라이브러리를 사용해 텍스트에서 가장 중요한 문장을 추출(Extractive)합니다."""
    if not text or len(text) < 100:
        return "본문이 너무 짧거나 크롤링 보안에 막혀 요약할 수 없습니다."
    
    try:
        parser = PlaintextParser.from_string(text, Tokenizer("korean"))
        summarizer = LexRankSummarizer()
        summary_sentences = summarizer(parser.document, sentences_count)
        
        # 추출된 문장들을 하나의 문자열로 합침
        return " ".join([str(sentence) for sentence in summary_sentences])
    except Exception as e:
        return "요약 알고리즘 처리 중 오류가 발생했습니다."

# --- 4. Streamlit UI 구성 ---
st.set_page_config(page_title="로컬 뉴스 검색 & 요약기", page_icon="📰", layout="centered")

st.title("📰 키워드 뉴스 크롤링 & 로컬 요약 봇")
st.write("외부 API 없이 구글 뉴스 RSS와 로컬 NLP(LexRank)를 활용해 뉴스를 수집하고 요약합니다.")

st.divider()

with st.form("input_form"):
    col1, col2 = st.columns(2)
    with col1:
        keyword = st.text_input("🔍 검색 키워드 (필수)", placeholder="예: 전기차 배터리")
    with col2:
        today = datetime.date.today()
        date_range = st.date_input("📅 뉴스 검색 기간", value=(today - datetime.timedelta(days=7), today))
    
    submitted = st.form_submit_button("크롤링 및 요약 실행")

# --- 5. 결과 출력 로직 ---
if submitted:
    if not keyword:
        st.warning("⚠️ 검색할 키워드를 입력해 주세요.")
    elif len(date_range) != 2:
        st.warning("⚠️ 검색 시작일과 종료일을 모두 선택해 주세요.")
    else:
        start_date, end_date = date_range
        
        with st.spinner("뉴스를 크롤링하고 로컬 알고리즘으로 요약하는 중입니다... ⏳"):
            news_results = fetch_google_news(keyword, start_date, end_date)
            
            if not news_results:
                st.info("조건에 맞는 뉴스를 찾지 못했습니다.")
            else:
                st.subheader(f"💡 '{keyword}' 관련 뉴스 요약 결과")
                
                for idx, news in enumerate(news_results, 1):
                    # 각 기사별 텍스트 추출 및 요약 진행
                    raw_text = get_article_text(news['link'])
                    summary = summarize_text(raw_text, sentences_count=2)
                    
                    with st.expander(f"{idx}. {news['title']}", expanded=True):
                        st.markdown(f"**핵심 문장 요약:**\n> {summary}")
                        st.markdown(f"[기사 원문 보러가기]({news['link']})")