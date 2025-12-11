import streamlit as st
from PIL import Image
import json
from datetime import datetime, timedelta
import pandas as pd
import plotly.graph_objects as go
import os
from ai_model import food_detect
from database import *
from fitbit_helper import *
import time

# Page config
st.set_page_config(
    page_title="SmartBite AI",
    page_icon="🍕",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize database
if 'db' not in st.session_state:
    st.session_state.db = Database()

# Enhanced CSS with cleaner design
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    @import url('https://fonts.googleapis.com/icon?family=Material+Icons');
    
    /* Hide keyboard_double_arrow_right text completely */
    body *:not(script):not(style) {
        text-indent: 0 !important;
    }
    
    /* Target the specific text and hide it */
    [data-testid="stAppViewContainer"] {
        text-rendering: optimizeLegibility;
    }
    
    /* Hide the problematic text in header */
    [data-testid="stHeader"] {
        display: none !important;
    }
    
    /* Alternative: Hide top bar completely */
    header[data-testid="stHeader"] {
        display: none !important;
    }
    
    /* Hide toolbar */
    .css-18ni7ap, .css-vfskoc {
        display: none !important;
    }
    
    /* Style for Material Icons */
    .material-icons {
        font-family: 'Material Icons' !important;
        font-weight: normal;
        font-style: normal;
        font-size: 24px;
        display: inline-block;
        line-height: 1;
        text-transform: none;
        letter-spacing: normal;
        word-wrap: normal;
        white-space: nowrap;
        direction: ltr;
        -webkit-font-smoothing: antialiased;
        -moz-osx-font-smoothing: grayscale;
        text-rendering: optimizeLegibility;
    }
    
    .stApp {
        background: linear-gradient(135deg, #0a0e27 0%, #1a1f3a 100%);
        color: #ffffff;
    }
    
    * {
        font-family: 'Inter', sans-serif !important;
    }
    
    h1, h2, h3 {
        color: #ffffff !important;
        font-weight: 600 !important;
    }
    
    /* Hide upload box dashes */
    [data-testid="stFileUploader"] {
        border: none !important;
    }
    
    [data-testid="stFileUploader"] > div {
        border: 2px solid rgba(102, 126, 234, 0.3) !important;
        border-radius: 16px !important;
        padding: 30px !important;
        background: rgba(26, 31, 58, 0.5) !important;
        transition: all 0.3s ease !important;
    }
    
    [data-testid="stFileUploader"] > div:hover {
        border-color: rgba(102, 126, 234, 0.6) !important;
        background: rgba(26, 31, 58, 0.7) !important;
    }
    
    [data-testid="stFileUploader"] label {
        color: #a0aec0 !important;
        font-size: 1rem !important;
    }
    
    /* Fix radio button styling */
    .stRadio > div {
        background: transparent !important;
        padding: 0 !important;
    }
    
    .stRadio [role="radiogroup"] {
        gap: 20px !important;
        background: transparent !important;
    }
    
    .stRadio label {
        background: rgba(26, 31, 58, 0.8) !important;
        padding: 10px 20px !important;
        border-radius: 10px !important;
        border: 2px solid rgba(102, 126, 234, 0.3) !important;
        transition: all 0.3s ease !important;
        color: #ffffff !important;
        font-weight: 500 !important;
    }
    
    .stRadio label:hover {
        border-color: rgba(102, 126, 234, 0.6) !important;
        background: rgba(26, 31, 58, 1) !important;
    }
    
    .stRadio input:checked + label {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        border-color: #667eea !important;
    }
    
    .stButton button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: #fff !important;
        font-weight: 600 !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 12px 28px !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
    }
    
    .stButton button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.5);
    }
    
    .metric-card {
        background: rgba(26, 31, 58, 0.8);
        backdrop-filter: blur(10px);
        border-radius: 16px;
        padding: 24px;
        margin: 10px 0;
        border: 1px solid rgba(102, 126, 234, 0.2);
        transition: all 0.3s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.2);
        border-color: rgba(102, 126, 234, 0.4);
    }
    
    .food-item {
        background: rgba(26, 31, 58, 0.6);
        border-radius: 12px;
        padding: 20px;
        margin: 12px 0;
        border-left: 4px solid #667eea;
        transition: all 0.3s ease;
    }
    
    .food-item:hover {
        transform: translateX(5px);
        border-left-color: #764ba2;
        background: rgba(26, 31, 58, 0.8);
    }
    
    .main-title {
        text-align: center;
        font-size: 2.8em;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 8px;
    }
    
    .subtitle {
        text-align: center;
        color: #a0aec0;
        font-size: 1.1em;
        margin-bottom: 40px;
        font-weight: 400;
    }
    
    .stDataFrame {
        background: rgba(26, 31, 58, 0.8) !important;
        border-radius: 12px !important;
    }
    
    .success-badge {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        padding: 8px 16px;
        border-radius: 20px;
        display: inline-block;
        font-weight: 600;
    }
    
    /* Sidebar styling - Make it visible and accessible */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f1629 0%, #1a1f3a 100%) !important;
        border-right: 1px solid rgba(102, 126, 234, 0.2) !important;
        min-width: 280px !important;
    }
    
    section[data-testid="stSidebar"] > div {
        background: transparent !important;
    }
    
    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h3 {
        color: #667eea !important;
        font-weight: 600 !important;
    }
    
    /* Sidebar toggle button styling */
    [data-testid="collapsedControl"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: white !important;
        border-radius: 8px !important;
    }
    
    /* Progress bar styling */
    .stProgress > div > div > div > div {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    
    /* Number input styling */
    .stNumberInput > div > div > input {
        background: rgba(26, 31, 58, 0.8) !important;
        color: #ffffff !important;
        border: 1px solid rgba(102, 126, 234, 0.3) !important;
        border-radius: 8px !important;
        font-weight: 500 !important;
    }
    
    .stNumberInput > div > div > input:focus {
        border-color: rgba(102, 126, 234, 0.6) !important;
        box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.1) !important;
    }
    
    /* Text input styling */
    .stTextInput > div > div > input {
        background: rgba(26, 31, 58, 0.8) !important;
        color: #ffffff !important;
        border: 1px solid rgba(102, 126, 234, 0.3) !important;
        border-radius: 8px !important;
    }
    
    /* Slider styling */
    .stSlider > div > div > div {
        background: rgba(102, 126, 234, 0.2) !important;
    }
    
    .stSlider [role="slider"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
    }
    
    /* Info box styling */
    .stInfo {
        background: rgba(102, 126, 234, 0.1) !important;
        border-left: 4px solid #667eea !important;
        color: #ffffff !important;
    }
    
    /* Remove extra spacing */
    .block-container {
        padding-top: 2rem !important;
        padding-bottom: 2rem !important;
    }
    
    /* Smooth transitions for all interactive elements */
    button, input, select, textarea {
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    }
    
    /* Enhanced hover effects */
    [data-testid="stFileUploader"] > div:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 30px rgba(102, 126, 234, 0.3) !important;
    }
    
    /* Smooth image animations */
    [data-testid="stImage"] {
        transition: all 0.4s ease !important;
        border-radius: 12px !important;
        overflow: hidden !important;
    }
    
    [data-testid="stImage"]:hover {
        transform: scale(1.02) !important;
        box-shadow: 0 10px 40px rgba(102, 126, 234, 0.4) !important;
    }
    
    /* Success message styling */
    .stSuccess {
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.2) 0%, rgba(5, 150, 105, 0.2) 100%) !important;
        border: 1px solid rgba(16, 185, 129, 0.5) !important;
        border-radius: 12px !important;
        animation: slideInDown 0.5s ease !important;
    }
    
    @keyframes slideInDown {
        from {
            opacity: 0;
            transform: translateY(-20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    /* Error message styling */
    .stError {
        background: linear-gradient(135deg, rgba(239, 68, 68, 0.2) 0%, rgba(220, 38, 38, 0.2) 100%) !important;
        border: 1px solid rgba(239, 68, 68, 0.5) !important;
        border-radius: 12px !important;
    }
    
    /* Loading spinner */
    .stSpinner > div {
        border-color: #667eea transparent transparent transparent !important;
    }
    
    /* Improved spacing and alignment */
    h1, h2, h3, h4 {
        letter-spacing: -0.02em !important;
    }
    
    /* Custom scrollbar */
    ::-webkit-scrollbar {
        width: 10px;
        height: 10px;
    }
    
    ::-webkit-scrollbar-track {
        background: rgba(26, 31, 58, 0.5);
        border-radius: 5px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 5px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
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
if 'page' not in st.session_state:
    st.session_state.page = 'home'

# Helper functions
def create_metric_card(title, value, suffix="", icon=""):
    icon_html = f'<span style="font-size: 1.8em; margin-right: 8px;">{icon}</span>' if icon else ''
    st.markdown(f"""
        <div class="metric-card">
            <div style="display: flex; align-items: center;">
                {icon_html}
                <div style="flex: 1;">
                    <h4 style="margin:0; font-size:0.9em; color:#a0aec0; font-weight: 500;">{title}</h4>
                    <p style="margin:5px 0 0 0; font-size:1.8em; color:#fff; font-weight:700;">
                        {value}<span style="font-size:0.5em; color:#a0aec0; font-weight: 400;">{suffix}</span>
                    </p>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)

def show_progress_ring(percentage, label):
    color = "#10b981" if percentage <= 100 else "#ef4444"
    st.markdown(f"""
        <div style="text-align: center; margin: 20px 0;">
            <div style="position: relative; width: 140px; height: 140px; margin: 0 auto;">
                <svg width="140" height="140">
                    <circle cx="70" cy="70" r="60" fill="none" stroke="rgba(26, 31, 58, 0.8)" stroke-width="8"/>
                    <circle cx="70" cy="70" r="60" fill="none" stroke="{color}" stroke-width="8"
                            stroke-dasharray="{percentage * 3.77} 377"
                            transform="rotate(-90 70 70)"
                            style="transition: all 0.5s ease;"/>
                </svg>
                <div style="position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); text-align: center;">
                    <div style="font-size: 1.8em; font-weight: 700; color: {color};">{int(percentage)}%</div>
                    <div style="font-size: 0.85em; color: #a0aec0; font-weight: 500;">{label}</div>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)

# Title
st.markdown('<h1 class="main-title">SmartBite AI</h1>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">AI-Powered Nutrition Tracking</p>', unsafe_allow_html=True)

# Navigation tabs at the top
if st.session_state.page == 'home':
    col_nav1, col_nav2, col_nav3 = st.columns([1, 1, 4])
    with col_nav1:
        st.markdown("""
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                        padding: 10px 20px; border-radius: 10px; text-align: center;
                        font-weight: 600; margin-bottom: 20px;">
                🏠 Home
            </div>
        """, unsafe_allow_html=True)
    with col_nav2:
        if st.button("⌚ Fitbit Connect", use_container_width=True):
            st.session_state.page = 'fitbit'
            st.rerun()
    st.markdown("---")

# Navigation
if st.session_state.page == 'fitbit':
    # Back button at top
    if st.button("← Back to Home", key="top_back"):
        st.session_state.page = 'home'
        st.rerun()
    
    st.markdown("### ⌚ Fitbit Integration")
    st.markdown("Connect your Fitbit to track calories burned, steps, and distance.")
    
    access_token = st.text_input("Fitbit Access Token", type="password", placeholder="Paste your access token here")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("💾 Save Token", use_container_width=True):
            if access_token.strip():
                save_fitbit_token(st.session_state.db, access_token)
                st.success("✓ Token saved successfully!")
                time.sleep(0.8)
                st.session_state.page = 'home'
                st.rerun()
            else:
                st.error("⚠️ Please enter a valid token")
    with col2:
        if st.button("← Back to Home", use_container_width=True):
            st.session_state.page = 'home'
            st.rerun()
    
    st.info("💡 Get your token from the Fitbit OAuth2 Tutorial")
    st.markdown("[📖 Fitbit Developer Guide →](https://dev.fitbit.com/build/reference/web-api/troubleshooting-guide/oauth2-tutorial/)")

elif st.session_state.page == 'home':
    # Sidebar
    with st.sidebar:
        st.markdown("### Settings")
        st.session_state.daily_goal = st.slider(
            "Daily Calorie Goal",
            min_value=1000,
            max_value=4000,
            value=st.session_state.daily_goal,
            step=100
        )
        
        st.markdown("---")
        
        if st.button("Connect Fitbit", use_container_width=True):
            st.session_state.page = 'fitbit'
            st.rerun()
        
        st.markdown("---")
        
        # Quick stats
        today = todays_date()
        latest = get_latest_daily_data(st.session_state.db, today)
        progress = (latest['cal_consumed'] / st.session_state.daily_goal) * 100
        
        st.markdown("### Today's Progress")
        show_progress_ring(progress, "of goal")
    
    # Main content
    col1, col2 = st.columns([1.2, 1])
    
    with col1:
        st.markdown("### 📸 Upload Food Image")
        uploaded_file = st.file_uploader("Choose an image", type=["jpg", "jpeg", "png", "webp"], label_visibility="collapsed")
        
        if uploaded_file:
            image = Image.open(uploaded_file)
            img_display = st.image(image, use_container_width=True)
            
            if st.button("🔍 Analyze Food", use_container_width=True):
                with st.spinner("🤖 Analyzing your food..."):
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
                        
                        img_display.image(output_image, use_container_width=True)
                        st.markdown('<div class="success-badge">✓ Analysis Complete</div>', unsafe_allow_html=True)
                        st.session_state.show_save_button = True
                        os.remove(temp_path)
                        
                    except Exception as e:
                        st.error(f"⚠️ Error: {str(e)}")
        else:
            st.info("📤 Upload an image to start analyzing")
    
    with col2:
        st.markdown("### Today's Overview")
        today = todays_date()
        latest = get_latest_daily_data(st.session_state.db, today)
        
        # Calorie metrics
        col_a, col_b = st.columns(2)
        with col_a:
            create_metric_card("Consumed", f"{latest['cal_consumed']:.0f}", " kcal", "🍽️")
        with col_b:
            remaining = st.session_state.daily_goal - latest['cal_consumed']
            if remaining >= 0:
                create_metric_card("Remaining", f"{remaining:.0f}", " kcal", "⚡")
            else:
                create_metric_card("Over Goal", f"{abs(remaining):.0f}", " kcal", "⚠️")
        
        # Fitbit data
        access_token = get_fitbit_token(st.session_state.db)
        if access_token:
            st.markdown("### Fitness Stats")
            col_x, col_y, col_z = st.columns(3)
            
            with col_x:
                cal = cal_burned(access_token)
                if cal:
                    create_metric_card("Burned", f"{cal:.0f}", " kcal", "🔥")
                else:
                    st.info("No data")
            
            # with col_y:
            #     dist = dist_covered(access_token)
            #     if dist:
            #         if dist < 1:
            #             create_metric_card("Distance", f"{dist*1000:.0f}", " m", "🚶")
            #         else:
            #             create_metric_card("Distance", f"{dist:.2f}", " km", "🚶")
            #     else:
            #         st.info("No data")
            
            # with col_z:
            #     steps = steps_covered(access_token)
            #     if steps:
            #         create_metric_card("Steps", f"{steps:,}", "", "👟")
            #     else:
            #         st.info("No data")
        
        # Detected foods
        if st.session_state.show_save_button and st.session_state.history:
            st.markdown("### Detected Foods")
            
            unit = st.radio("Measurement Unit", ["Servings", "Grams"], horizontal=True, label_visibility="collapsed")
            st.session_state.quantity_unit = unit
            
            latest = st.session_state.history[-1]
            total_cal = 0
            
            for idx, food in enumerate(latest["foods"]):
                st.markdown(f'<div class="food-item">', unsafe_allow_html=True)
                
                col_food1, col_food2 = st.columns([2, 1])
                with col_food1:
                    confidence_color = "#10b981" if food['confidence'] > 0.9 else "#f59e0b"
                    st.markdown(f"""
                        <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 10px;">
                            <h4 style="margin: 0; color: #ffffff; font-weight: 600;">{food['food']}</h4>
                            <span style="background: {confidence_color}; padding: 3px 10px; border-radius: 10px; font-size: 0.75em; font-weight: 600;">
                                {int(food['confidence']*100)}%
                            </span>
                        </div>
                    """, unsafe_allow_html=True)
                
                with col_food2:
                    st.markdown(f"<p style='text-align: right; color: #a0aec0; margin: 0; font-size: 0.9em;'>Detected: {food['portion']}</p>", unsafe_allow_html=True)
                
                if unit == "Servings":
                    servings = st.number_input(
                        "Number of servings",
                        value=float(food['portion']),
                        min_value=0.1,
                        step=0.5,
                        key=f"serving_{idx}"
                    )
                    food['servings'] = servings
                    food['total_cal'] = servings * food['cal_per_serving']
                    st.markdown(f"<h3 style='color: #667eea; margin: 10px 0; font-weight: 700;'>{food['total_cal']:.1f} kcal</h3>", unsafe_allow_html=True)
                    st.caption(f"{food['cal_per_serving']:.1f} kcal per serving")
                    
                else:  # Grams
                    grams = st.number_input(
                        "Weight in grams",
                        value=100.0,
                        min_value=1.0,
                        step=10.0,
                        key=f"gram_{idx}"
                    )
                    food['grams'] = grams
                    food['total_cal'] = grams * food['cal_per_gram']
                    st.markdown(f"<h3 style='color: #667eea; margin: 10px 0; font-weight: 700;'>{food['total_cal']:.1f} kcal</h3>", unsafe_allow_html=True)
                    st.caption(f"{food['cal_per_gram']:.2f} kcal per gram")
                
                total_cal += food['total_cal']
                st.markdown('</div>', unsafe_allow_html=True)
            
            latest["meal_calories"] = total_cal
            
            st.markdown(f"""
                <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                            padding: 24px; border-radius: 16px; margin: 24px 0; text-align: center;
                            box-shadow: 0 8px 32px rgba(102, 126, 234, 0.4);">
                    <h2 style="margin: 0; color: white; font-weight: 700; font-size: 2em;">
                        🍽️ Total: {total_cal:.1f} kcal
                    </h2>
                </div>
            """, unsafe_allow_html=True)
            
            if st.button("💾 Save Meal", use_container_width=True):
                foods_list = [f"{f['food']}:{f['total_cal']:.1f}kcal" for f in latest["foods"]]
                new_meal_insert(st.session_state.db, today, total_cal, foods_list)
                st.success("✓ Meal saved successfully!")
                st.session_state.show_save_button = False
                time.sleep(0.8)
                st.rerun()
    
    # Analytics
    st.markdown("---")
    st.markdown("### Analytics Dashboard")
    
    meal_history = get_meal_history(st.session_state.db, days=1)
    
    if meal_history:
        col_vis1, col_vis2 = st.columns([2, 1])
        
        with col_vis1:
            df = pd.DataFrame([
                {"Time": pd.to_datetime(m["timestamp"]), "Calories": m["meal_cal"]}
                for m in meal_history
            ])
            
            df_sorted = df.sort_values('Time')
            df_sorted['Cumulative'] = df_sorted['Calories'].cumsum()
            
            fig = go.Figure()
            
            fig.add_trace(go.Scatter(
                x=df_sorted["Time"], y=df_sorted["Calories"],
                mode='lines+markers', name='Meal Calories',
                line=dict(color='#667eea', width=3),
                marker=dict(size=10, symbol='circle', line=dict(color='#fff', width=2))
            ))
            
            fig.add_trace(go.Scatter(
                x=df_sorted["Time"], y=df_sorted["Cumulative"],
                mode='lines', name='Cumulative',
                line=dict(color='#10b981', width=3, dash='dot'),
                fill='tonexty', fillcolor='rgba(16, 185, 129, 0.1)'
            ))
            
            fig.add_trace(go.Scatter(
                x=df_sorted["Time"], y=[st.session_state.daily_goal]*len(df_sorted),
                mode='lines', name='Daily Goal',
                line=dict(color='#ef4444', dash='dash', width=2)
            ))
            
            fig.update_layout(
                title="Calorie Intake Timeline",
                plot_bgcolor='rgba(26, 31, 58, 0.8)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white', size=12),
                xaxis=dict(
                    showgrid=True,
                    gridcolor='rgba(255,255,255,0.1)',
                    title='Time'
                ),
                yaxis=dict(
                    showgrid=True,
                    gridcolor='rgba(255,255,255,0.1)',
                    title='Calories (kcal)'
                ),
                legend=dict(
                    bgcolor='rgba(0,0,0,0)',
                    bordercolor='#667eea',
                    orientation='h',
                    yanchor='bottom',
                    y=1.02,
                    xanchor='right',
                    x=1
                ),
                hovermode='x unified'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col_vis2:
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
                hole=.4,
                marker=dict(
                    colors=['#667eea', '#764ba2', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6'],
                    line=dict(color='rgba(26, 31, 58, 0.8)', width=2)
                ),
                textinfo='label+percent',
                textfont=dict(size=12, color='white'),
                hovertemplate='<b>%{label}</b><br>%{value:.1f} kcal<br>%{percent}<extra></extra>'
            )])
            
            fig.update_layout(
                title="Calorie Distribution",
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white'),
                showlegend=False
            )
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("📊 No meals recorded yet. Upload a food image to get started!")
    
    # History table
    st.markdown("---")
    st.markdown("### 📜 Meal History")
    
    if meal_history:
        df = pd.DataFrame([
            {
                "🕒 Time": pd.to_datetime(m["timestamp"]).strftime("%I:%M %p"),
                "🔥 Calories": f"{m['meal_cal']:.0f} kcal",
                "🍽️ Foods": ", ".join(f.split(':')[0] for f in m["foods_detected"])
            }
            for m in meal_history[::-1]
        ])
        df.index = range(1, len(df)+1)
        st.dataframe(df, use_container_width=True)
    else:
        st.info("📋 No meal history available yet")

st.markdown("---")
st.markdown("""
    <div style="text-align: center; padding: 20px; color: #a0aec0;">
        <p style="margin: 0; font-size: 0.9em;">SmartBite AI © 2024</p>
    </div>
""", unsafe_allow_html=True)