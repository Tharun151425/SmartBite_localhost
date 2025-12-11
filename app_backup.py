import streamlit as st
from PIL import Image
import json
from datetime import datetime, timedelta
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import os
from ai_model import food_detect
from database import *
from fitbit_helper import *
import time
import numpy as np

# Page config
st.set_page_config(
    page_title="SmartBite AI",
    page_icon="🍕",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Initialize database
if 'db' not in st.session_state:
    st.session_state.db = Database()

# CSS Styling
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    /* Hide Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Hide sidebar */
    [data-testid="stSidebar"], [data-testid="collapsedControl"] {
        display: none !important;
    }
    
    .stApp {
        background: linear-gradient(135deg, #0a0e27 0%, #1a1f3a 100%);
        color: #ffffff;
    }
    
    * {
        font-family: 'Inter', sans-serif !important;
    }
    
    h1, h2, h3, h4 {
        color: #ffffff !important;
        font-weight: 600 !important;
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 4px;
        background: rgba(26, 31, 58, 0.6);
        padding: 8px;
        border-radius: 12px;
        border: 1px solid rgba(102, 126, 234, 0.2);
    }
    
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        border: none;
        border-radius: 8px;
        color: #a0aec0;
        font-weight: 500;
        padding: 10px 20px;
        font-size: 0.9rem;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        background: rgba(102, 126, 234, 0.2);
        color: #ffffff;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: #ffffff !important;
    }
    
    /* File uploader */
    [data-testid="stFileUploader"] > div {
        border: 2px dashed rgba(102, 126, 234, 0.4) !important;
        border-radius: 12px !important;
        padding: 20px !important;
        background: rgba(26, 31, 58, 0.4) !important;
    }
    
    [data-testid="stFileUploader"] > div:hover {
        border-color: rgba(102, 126, 234, 0.7) !important;
        background: rgba(26, 31, 58, 0.6) !important;
    }
    
    /* Buttons */
    .stButton button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: #fff !important;
        font-weight: 600 !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 10px 24px !important;
        transition: all 0.3s ease !important;
    }
    
    .stButton button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
    }
    
    /* Metric cards */
    .metric-card {
        background: rgba(26, 31, 58, 0.7);
        border-radius: 12px;
        padding: 16px 20px;
        border: 1px solid rgba(102, 126, 234, 0.15);
    }
    
    .metric-label {
        font-size: 0.8rem;
        color: #a0aec0;
        margin-bottom: 4px;
    }
    
    .metric-value {
        font-size: 1.6rem;
        font-weight: 700;
        color: #ffffff;
    }
    
    .metric-suffix {
        font-size: 0.9rem;
        color: #a0aec0;
        font-weight: 400;
    }
    
    /* Food item card */
    .food-card {
        background: rgba(26, 31, 58, 0.6);
        border-radius: 10px;
        padding: 16px;
        margin: 8px 0;
        border-left: 3px solid #667eea;
    }
    
    /* Input styling */
    .stNumberInput > div > div > input,
    .stTextInput > div > div > input,
    .stSelectbox > div > div {
        background: rgba(26, 31, 58, 0.8) !important;
        color: #ffffff !important;
        border: 1px solid rgba(102, 126, 234, 0.3) !important;
        border-radius: 8px !important;
    }
    
    /* Radio buttons */
    .stRadio > div {
        background: transparent !important;
    }
    
    .stRadio label {
        background: rgba(26, 31, 58, 0.6) !important;
        padding: 8px 16px !important;
        border-radius: 8px !important;
        border: 1px solid rgba(102, 126, 234, 0.2) !important;
        color: #ffffff !important;
    }
    
    /* DataFrames */
    .stDataFrame {
        background: rgba(26, 31, 58, 0.6) !important;
        border-radius: 10px !important;
    }
    
    /* Slider */
    .stSlider [data-baseweb="slider"] {
        background: transparent !important;
    }
    
    /* Remove extra padding */
    .block-container {
        padding-top: 1.5rem !important;
        padding-bottom: 1rem !important;
    }
    
    /* Scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: rgba(26, 31, 58, 0.5);
    }
    
    ::-webkit-scrollbar-thumb {
        background: #667eea;
        border-radius: 4px;
    }
    
    /* Divider */
    hr {
        border-color: rgba(102, 126, 234, 0.2) !important;
        margin: 1.5rem 0 !important;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'history' not in st.session_state:
    st.session_state.history = []
if 'daily_goal' not in st.session_state:
    st.session_state.daily_goal = 2000
if 'show_save_button' not in st.session_state:
    st.session_state.show_save_button = False
if 'quantity_unit' not in st.session_state:
    st.session_state.quantity_unit = "Servings"

# Helper functions
def metric_card(label, value, suffix="", icon=""):
    st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">{icon} {label}</div>
            <div class="metric-value">{value}<span class="metric-suffix">{suffix}</span></div>
        </div>
    """, unsafe_allow_html=True)

def progress_ring(percentage):
    color = "#10b981" if percentage <= 100 else "#ef4444"
    capped = min(percentage, 100)
    st.markdown(f"""
        <div style="text-align: center;">
            <svg width="120" height="120" style="margin: 0 auto;">
                <circle cx="60" cy="60" r="50" fill="none" stroke="rgba(26, 31, 58, 0.8)" stroke-width="8"/>
                <circle cx="60" cy="60" r="50" fill="none" stroke="{color}" stroke-width="8"
                        stroke-dasharray="{capped * 3.14} 314"
                        transform="rotate(-90 60 60)"/>
            </svg>
            <div style="margin-top: -75px; position: relative;">
                <div style="font-size: 1.5rem; font-weight: 700; color: {color};">{int(percentage)}%</div>
                <div style="font-size: 0.75rem; color: #a0aec0;">of goal</div>
            </div>
        </div>
    """, unsafe_allow_html=True)

# Header
col_logo, col_title, col_space = st.columns([0.5, 2, 1])
with col_title:
    st.markdown("""
        <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 20px;">
            <span style="font-size: 2rem;">🍕</span>
            <span style="font-size: 1.5rem; font-weight: 700; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">SmartBite AI</span>
        </div>
    """, unsafe_allow_html=True)

# Create tabs
tab1, tab2, tab3 = st.tabs(["📊 Analyse", "⌚ Fitbit", "📈 Analytics"])

# ==================== TAB 1: ANALYSE ====================
with tab1:
    col_main, col_stats = st.columns([1.3, 1])
    
    with col_main:
        st.markdown("#### 📸 Upload Food Image")
        uploaded_file = st.file_uploader("", type=["jpg", "jpeg", "png", "webp"], label_visibility="collapsed")
        
        if uploaded_file:
            image = Image.open(uploaded_file)
            st.image(image, use_container_width=True)
            
            if st.button("🔍 Analyze Food", use_container_width=True):
                with st.spinner("Analyzing..."):
                    try:
                        temp_path = "temp_image.jpg"
                        image.save(temp_path)
                        json_out, output_image = food_detect(temp_path)
                        json_data = json.loads(json_out)
                        
                        result = []
                        for item in json_data:
                            if item['confidence'] < 0.8:
                                continue
                            
                            food_name = item['food_name']
                            food_count = item['food_count']
                            cal_per_gram = get_calories_for_food(st.session_state.db, food_name)
                            cal_per_serving = get_calories_per_serving(st.session_state.db, food_name)
                            
                            result.append({
                                "food": food_name,
                                "cal_per_gram": cal_per_gram,
                                "cal_per_serving": cal_per_serving,
                                "portion": food_count,
                                "confidence": item['confidence']
                            })
                        
                        st.session_state.history.append({
                            "timestamp": datetime.now(),
                            "foods": result,
                            "meal_calories": 0
                        })
                        
                        st.image(output_image, use_container_width=True)
                        st.success("✓ Analysis complete!")
                        st.session_state.show_save_button = True
                        os.remove(temp_path)
                        
                    except Exception as e:
                        st.error(f"Error: {str(e)}")
        
        # Detected foods
        if st.session_state.show_save_button and st.session_state.history:
            st.markdown("---")
            st.markdown("#### Detected Foods")
            
            unit = st.radio("Unit", ["Servings", "Grams"], horizontal=True, label_visibility="collapsed")
            
            latest_hist = st.session_state.history[-1]
            total_cal = 0
            
            for idx, food in enumerate(latest_hist["foods"]):
                with st.container():
                    col_f1, col_f2 = st.columns([2, 1])
                    with col_f1:
                        conf_color = "#10b981" if food['confidence'] > 0.9 else "#f59e0b"
                        st.markdown(f"""
                            <div style="display: flex; align-items: center; gap: 8px;">
                                <span style="font-weight: 600; color: #fff;">{food['food']}</span>
                                <span style="background: {conf_color}; padding: 2px 8px; border-radius: 8px; font-size: 0.7rem; font-weight: 600;">{int(food['confidence']*100)}%</span>
                            </div>
                        """, unsafe_allow_html=True)
                    with col_f2:
                        st.caption(f"Detected: {food['portion']}")
                    
                    if unit == "Servings":
                        servings = st.number_input("Servings", value=float(food['portion']), min_value=0.1, step=0.5, key=f"srv_{idx}", label_visibility="collapsed")
                        food['total_cal'] = servings * food['cal_per_serving']
                        st.markdown(f"**{food['total_cal']:.0f} kcal** ({food['cal_per_serving']:.0f}/serving)")
                    else:
                        grams = st.number_input("Grams", value=100.0, min_value=1.0, step=10.0, key=f"grm_{idx}", label_visibility="collapsed")
                        food['total_cal'] = grams * food['cal_per_gram']
                        st.markdown(f"**{food['total_cal']:.0f} kcal** ({food['cal_per_gram']:.2f}/g)")
                    
                    total_cal += food['total_cal']
                    st.markdown("---")
            
            latest_hist["meal_calories"] = total_cal
            
            st.markdown(f"""
                <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 16px; border-radius: 12px; text-align: center;">
                    <span style="font-size: 1.3rem; font-weight: 700; color: white;">Total: {total_cal:.0f} kcal</span>
                </div>
            """, unsafe_allow_html=True)
            
            st.markdown("")
            if st.button("💾 Save Meal", use_container_width=True):
                today = todays_date()
                foods_list = [f"{f['food']}:{f['total_cal']:.1f}kcal" for f in latest_hist["foods"]]
                new_meal_insert(st.session_state.db, today, total_cal, foods_list)
                st.success("✓ Meal saved!")
                st.session_state.show_save_button = False
                time.sleep(0.5)
                st.rerun()
    
    with col_stats:
        today = todays_date()
        latest = get_latest_daily_data(st.session_state.db, today)
        progress = (latest['cal_consumed'] / st.session_state.daily_goal) * 100
        
        # Progress ring
        st.markdown("")
        progress_ring(progress)
        st.markdown("")
        
        # Stats
        col_s1, col_s2 = st.columns(2)
        with col_s1:
            metric_card("Consumed", f"{latest['cal_consumed']:.0f}", " kcal", "🍽️")
        with col_s2:
            remaining = st.session_state.daily_goal - latest['cal_consumed']
            if remaining >= 0:
                metric_card("Remaining", f"{remaining:.0f}", " kcal", "⚡")
            else:
                metric_card("Over", f"{abs(remaining):.0f}", " kcal", "⚠️")
        
        st.markdown("")
        
        # Fitbit
        access_token = get_fitbit_token(st.session_state.db)
        if access_token:
            cal = cal_burned(access_token)
            if cal:
                metric_card("Burned", f"{cal:.0f}", " kcal", "🔥")
        
        st.markdown("---")
        
        # Settings
        st.markdown("#### ⚙️ Settings")
        st.session_state.daily_goal = st.slider("Daily Goal (kcal)", 1000, 4000, st.session_state.daily_goal, 100)
        
        st.markdown("---")
        
        # Recent meals
        st.markdown("#### 📜 Recent Meals")
        meal_history = get_meal_history(st.session_state.db, days=1)
        
        if meal_history:
            for m in meal_history[::-1][:4]:
                time_str = pd.to_datetime(m["timestamp"]).strftime("%I:%M %p")
                foods = ", ".join(f.split(':')[0] for f in m["foods_detected"])
                st.markdown(f"""
                    <div style="background: rgba(26, 31, 58, 0.5); padding: 10px 12px; border-radius: 8px; margin-bottom: 8px; border-left: 3px solid #667eea;">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <span style="color: #a0aec0; font-size: 0.8rem;">{time_str}</span>
                            <span style="color: #667eea; font-weight: 600;">{m['meal_cal']:.0f} kcal</span>
                        </div>
                        <div style="color: #fff; font-size: 0.85rem; margin-top: 4px;">{foods[:50]}{'...' if len(foods) > 50 else ''}</div>
                    </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No meals recorded yet")

# ==================== TAB 2: FITBIT ====================
with tab2:
    col_fit1, col_fit2 = st.columns([1.5, 1])
    
    with col_fit1:
        st.markdown("#### ⌚ Fitbit Integration")
        st.markdown("Connect your Fitbit to track calories burned, steps, and distance.")
        
        st.markdown("")
        access_token_input = st.text_input("Access Token", type="password", placeholder="Paste your Fitbit access token")
        
        col_b1, col_b2 = st.columns(2)
        with col_b1:
            if st.button("💾 Save Token", use_container_width=True):
                if access_token_input.strip():
                    save_fitbit_token(st.session_state.db, access_token_input)
                    st.success("✓ Token saved!")
                    time.sleep(0.5)
                    st.rerun()
                else:
                    st.error("Please enter a token")
        
        st.markdown("---")
        st.markdown("**How to get your token:**")
        st.markdown("""
        1. Go to [Fitbit Developer Portal](https://dev.fitbit.com)
        2. Create an application
        3. Use the OAuth2 Tutorial to get your token
        """)
        st.link_button("📖 Fitbit Guide", "https://dev.fitbit.com/build/reference/web-api/troubleshooting-guide/oauth2-tutorial/")
    
    with col_fit2:
        st.markdown("#### Connection Status")
        access_token = get_fitbit_token(st.session_state.db)
        
        if access_token:
            st.success("✓ Connected")
            
            st.markdown("")
            cal = cal_burned(access_token)
            if cal:
                metric_card("Calories Burned", f"{cal:.0f}", " kcal", "🔥")
            
            st.markdown("")
            steps = steps_covered(access_token)
            if steps:
                metric_card("Steps", f"{steps:,}", "", "👟")
            
            st.markdown("")
            dist = dist_covered(access_token)
            if dist:
                if dist < 1:
                    metric_card("Distance", f"{dist*1000:.0f}", " m", "🚶")
                else:
                    metric_card("Distance", f"{dist:.2f}", " km", "🚶")
        else:
            st.warning("Not connected")
            st.info("Enter your access token to connect")

# ==================== TAB 3: ANALYTICS ====================
with tab3:
    col_ctrl1, col_ctrl2 = st.columns([1, 3])
    with col_ctrl1:
        days_range = st.selectbox("Period", [1, 7, 14, 30], index=1, format_func=lambda x: f"{x} day{'s' if x > 1 else ''}")
    with col_ctrl2:
        view_type = st.radio("View", ["Basic", "Advanced"], horizontal=True, label_visibility="collapsed")
    
    st.markdown("---")
    
    meal_history = get_meal_history(st.session_state.db, days=days_range)
    
    if not meal_history:
        st.info("📊 No data for this period. Start tracking meals!")
    else:
        if view_type == "Basic":
            # Summary metrics
            total_meals = len(meal_history)
            total_cals = sum(m['meal_cal'] for m in meal_history)
            avg_cals = total_cals / total_meals if total_meals > 0 else 0
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                metric_card("Total Meals", str(total_meals), "", "🍽️")
            with col2:
                metric_card("Total Calories", f"{total_cals:.0f}", " kcal", "🔥")
            with col3:
                metric_card("Average/Meal", f"{avg_cals:.0f}", " kcal", "📊")
            with col4:
                daily_avg = total_cals / days_range
                diff = daily_avg - st.session_state.daily_goal
                if diff > 0:
                    metric_card("Daily Avg", f"+{diff:.0f}", " over", "⚠️")
                else:
                    metric_card("Daily Avg", f"{abs(diff):.0f}", " under", "✅")
            
            st.markdown("---")
            
            # Timeline chart
            col_chart1, col_chart2 = st.columns([2, 1])
            
            with col_chart1:
                st.markdown("#### Calorie Timeline")
                df = pd.DataFrame([
                    {"Time": pd.to_datetime(m["timestamp"]), "Calories": m["meal_cal"]}
                    for m in meal_history
                ]).sort_values('Time')
                df['Cumulative'] = df['Calories'].cumsum()
                
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=df["Time"], y=df["Calories"],
                    mode='lines+markers', name='Per Meal',
                    line=dict(color='#667eea', width=2),
                    marker=dict(size=8)
                ))
                fig.add_trace(go.Scatter(
                    x=df["Time"], y=df["Cumulative"],
                    mode='lines', name='Cumulative',
                    line=dict(color='#10b981', width=2, dash='dot')
                ))
                
                fig.update_layout(
                    plot_bgcolor='rgba(26, 31, 58, 0.6)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='#a0aec0', size=11),
                    xaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
                    yaxis=dict(gridcolor='rgba(255,255,255,0.1)', title='Calories'),
                    legend=dict(orientation='h', y=1.1),
                    margin=dict(l=40, r=20, t=30, b=40),
                    height=300
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col_chart2:
                st.markdown("#### Food Distribution")
                all_foods = []
                all_cals = []
                for m in meal_history:
                    for f in m["foods_detected"]:
                        parts = f.split(':')
                        all_foods.append(parts[0])
                        all_cals.append(float(parts[1].replace('kcal','')))
                
                fig = go.Figure(data=[go.Pie(
                    labels=all_foods,
                    values=all_cals,
                    hole=.5,
                    marker=dict(colors=['#667eea', '#764ba2', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6'])
                )])
                fig.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='#a0aec0', size=10),
                    showlegend=True,
                    legend=dict(font=dict(size=9)),
                    margin=dict(l=10, r=10, t=10, b=10),
                    height=300
                )
                st.plotly_chart(fig, use_container_width=True)
            
            # Meal table
            st.markdown("---")
            st.markdown("#### Meal History")
            df_table = pd.DataFrame([
                {
                    "Time": pd.to_datetime(m["timestamp"]).strftime("%b %d, %I:%M %p"),
                    "Calories": f"{m['meal_cal']:.0f}",
                    "Foods": ", ".join(f.split(':')[0] for f in m["foods_detected"])
                }
                for m in meal_history[::-1]
            ])
            st.dataframe(df_table, use_container_width=True, hide_index=True)
        
        else:  # Advanced view
            # Metrics row
            cal_values = [m['meal_cal'] for m in meal_history]
            
            col1, col2, col3, col4, col5 = st.columns(5)
            with col1:
                st.metric("Total Meals", len(meal_history))
            with col2:
                st.metric("Total Cals", f"{sum(cal_values):.0f}")
            with col3:
                st.metric("Average", f"{np.mean(cal_values):.0f}")
            with col4:
                st.metric("Highest", f"{max(cal_values):.0f}")
            with col5:
                st.metric("Lowest", f"{min(cal_values):.0f}")
            
            st.markdown("---")
            
            # Charts row 1
            col_adv1, col_adv2 = st.columns(2)
            
            with col_adv1:
                st.markdown("#### Distribution")
                fig = go.Figure(data=[go.Histogram(x=cal_values, nbinsx=15, marker=dict(color='#667eea'))])
                fig.update_layout(
                    plot_bgcolor='rgba(26, 31, 58, 0.6)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='#a0aec0'),
                    xaxis=dict(title='Calories', gridcolor='rgba(255,255,255,0.1)'),
                    yaxis=dict(title='Count', gridcolor='rgba(255,255,255,0.1)'),
                    margin=dict(l=40, r=20, t=20, b=40),
                    height=280
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col_adv2:
                st.markdown("#### Meal Timing")
                df = pd.DataFrame([
                    {"Time": pd.to_datetime(m["timestamp"]), "Calories": m["meal_cal"]}
                    for m in meal_history
                ])
                df['Hour'] = df['Time'].dt.hour
                hourly = df.groupby('Hour')['Calories'].mean().reset_index()
                
                fig = go.Figure(data=[go.Bar(x=hourly['Hour'], y=hourly['Calories'], marker=dict(color='#764ba2'))])
                fig.update_layout(
                    plot_bgcolor='rgba(26, 31, 58, 0.6)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='#a0aec0'),
                    xaxis=dict(title='Hour', gridcolor='rgba(255,255,255,0.1)'),
                    yaxis=dict(title='Avg Calories', gridcolor='rgba(255,255,255,0.1)'),
                    margin=dict(l=40, r=20, t=20, b=40),
                    height=280
                )
                st.plotly_chart(fig, use_container_width=True)
            
            st.markdown("---")
            
            # Cumulative tracking
            st.markdown("#### Cumulative Progress")
            df_sorted = df.sort_values('Time')
            df_sorted['Cumulative'] = df_sorted['Calories'].cumsum()
            goal_total = st.session_state.daily_goal * days_range
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=df_sorted["Time"], y=df_sorted["Cumulative"],
                mode='lines+markers', name='Actual',
                line=dict(color='#667eea', width=3),
                fill='tozeroy', fillcolor='rgba(102, 126, 234, 0.1)'
            ))
            fig.add_hline(y=goal_total, line_dash="dash", line_color="#ef4444", annotation_text=f"Goal: {goal_total}")
            
            fig.update_layout(
                plot_bgcolor='rgba(26, 31, 58, 0.6)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#a0aec0'),
                xaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
                yaxis=dict(title='Total Calories', gridcolor='rgba(255,255,255,0.1)'),
                margin=dict(l=40, r=20, t=30, b=40),
                height=300
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Food analysis
            st.markdown("---")
            col_food1, col_food2 = st.columns(2)
            
            food_freq = {}
            food_cals = {}
            for m in meal_history:
                for f in m["foods_detected"]:
                    parts = f.split(':')
                    name = parts[0]
                    cal = float(parts[1].replace('kcal',''))
                    food_freq[name] = food_freq.get(name, 0) + 1
                    food_cals[name] = food_cals.get(name, 0) + cal
            
            with col_food1:
                st.markdown("#### Most Eaten Foods")
                sorted_freq = sorted(food_freq.items(), key=lambda x: x[1], reverse=True)[:8]
                if sorted_freq:
                    fig = go.Figure(data=[go.Bar(
                        y=[f[0] for f in sorted_freq],
                        x=[f[1] for f in sorted_freq],
                        orientation='h',
                        marker=dict(color='#10b981')
                    )])
                    fig.update_layout(
                        plot_bgcolor='rgba(26, 31, 58, 0.6)',
                        paper_bgcolor='rgba(0,0,0,0)',
                        font=dict(color='#a0aec0'),
                        xaxis=dict(title='Times', gridcolor='rgba(255,255,255,0.1)'),
                        margin=dict(l=100, r=20, t=20, b=40),
                        height=280
                    )
                    st.plotly_chart(fig, use_container_width=True)
            
            with col_food2:
                st.markdown("#### Highest Calorie Foods")
                sorted_cals = sorted(food_cals.items(), key=lambda x: x[1], reverse=True)[:8]
                if sorted_cals:
                    fig = go.Figure(data=[go.Bar(
                        y=[f[0] for f in sorted_cals],
                        x=[f[1] for f in sorted_cals],
                        orientation='h',
                        marker=dict(color='#f59e0b')
                    )])
                    fig.update_layout(
                        plot_bgcolor='rgba(26, 31, 58, 0.6)',
                        paper_bgcolor='rgba(0,0,0,0)',
                        font=dict(color='#a0aec0'),
                        xaxis=dict(title='Calories', gridcolor='rgba(255,255,255,0.1)'),
                        margin=dict(l=100, r=20, t=20, b=40),
                        height=280
                    )
                    st.plotly_chart(fig, use_container_width=True)
            
            # Stats summary
            st.markdown("---")
            st.markdown("#### Statistics")
            col_st1, col_st2, col_st3, col_st4 = st.columns(4)
            with col_st1:
                st.metric("Mean", f"{np.mean(cal_values):.0f} kcal")
                st.metric("Median", f"{np.median(cal_values):.0f} kcal")
            with col_st2:
                st.metric("Std Dev", f"{np.std(cal_values):.0f}")
                st.metric("Variance", f"{np.var(cal_values):.0f}")
            with col_st3:
                st.metric("Min", f"{np.min(cal_values):.0f} kcal")
                st.metric("Max", f"{np.max(cal_values):.0f} kcal")
            with col_st4:
                st.metric("Range", f"{np.max(cal_values) - np.min(cal_values):.0f}")
                st.metric("Sum", f"{np.sum(cal_values):.0f} kcal")

# Footer
st.markdown("---")
st.markdown("""
    <div style="text-align: center; color: #a0aec0; font-size: 0.8rem; padding: 10px;">
        SmartBite AI © 2024
    </div>
""", unsafe_allow_html=True)
