import streamlit as st
import requests
import pandas as pd
import time
from datetime import datetime

# تنظیمات صفحه
st.set_page_config(page_title="Eagle Intelligence Dashboard", layout="wide")

st.title("🦅 Eagle Intelligence | پنل هوشمند رصد بازار")
st.markdown("---")

# تابع دریافت داده‌ها از نوبیتکس
@st.cache_data(ttl=10) # داده‌ها را هر ۱۰ ثانیه آپدیت می‌کند
def get_market_data():
    try:
        url = "https://api.nobitex.ir/market/stats"
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            return response.json().get('stats', [])
        else:
            st.error(f"خطا در اتصال به نوبیتکس: کد {response.status_code}")
            return []
    except Exception as e:
        st.error(f"خطای شبکه: {e}")
        return []

# بخش اصلی داشبورد
def main():
    data = get_market_data()
    
    if not data:
        st.warning("در حال تلاش برای دریافت داده‌ها... لطفاً لحظاتی صبر کنید.")
        return

    # تبدیل داده‌ها به دیتافریم برای کاربری آسان
    df = pd.DataFrame(data)
    
    # فیلتر کردن جفت‌ارزهای اصلی برای نمایش سریع
    main_pairs = ['btc-rls', 'eth-rls', 'usdt-rls', 'doge-rls', 'sol-rls']
    df_main = df[df['market'].isin(main_pairs)].copy()

    # نمایش کارت‌های وضعیت (Metrics)
    st.subheader("📊 وضعیت لحظه‌ای ارزهای اصلی")
    cols = st.columns(len(df_main))
    
    for idx, row in df_main.iterrows():
        col_idx = main_pairs.index(row['market'])
        with cols[col_idx]:
            price = float(row['lastPrice'])
            change = float(row['24hChange'])
            st.metric(
                label=row['market'].upper(), 
                value=f"{price:,.0f}", 
                delta=f"{change}%"
            )

    st.markdown("---")

    # جدول کامل بازار
    st.subheader("🔍 لیست کامل بازار")
    # مرتب‌سازی بر اساس بیشترین تغییرات
    df['24hChange'] = df['24hChange'].astype(float)
    df_sorted = df.sort_values(by='24hChange', ascending=False)
    
    st.dataframe(
        df_sorted[['market', 'lastPrice', '24hChange', 'volume']],
        use_container_width=True
    )

    # بخش تحلیل هوشمند (نمونه)
    st.subheader("🧠 تحلیل هوشمند Eagle")
    for idx, row in df_main.iterrows():
        change = float(row['24hChange'])
        if change > 5:
            st.success(f"🚀 **{row['market'].upper()}**: روند صعودی قوی تشخیص داده شد! ({change}%)")
        elif change < -5:
            st.error(f"🔻 **{row['market'].upper()}**: روند نزولی شدید تشخیص داده شد! ({change}%)")
        else:
            st.info(f"⚖️ **{row['market'].upper()}**: بازار در حالت خنثی است.")

if __name__ == "__main__":
    main()
