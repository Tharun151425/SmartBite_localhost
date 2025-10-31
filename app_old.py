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

# Page config
st.set_page_config(
    page_title="SmartBite AI",
    page_icon="🍕",
    layout="wide"
)

# Initialize database
if 'db' not in st.session_state:
    st.session_state.db = Database()

# Custom CSS
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700&display=swap');
    
    .stApp {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    
    h1, h2, h3 {
        font-family: 'Poppins', sans-serif !important;
        color: #ffffff !important;
    }
    
    .stButton button {
        background: linear-gradient(45deg, #FF6B6B, #FFE66D) !important;
        color: #000 !important;
        font-weight: bold !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 12px 24px !important;
    }
    
    .metric-card {
        background: rgba(255,255,255,0.1);
        backdrop-filter: blur(10px);
        border-radius: 12px;
        padding: 20px;
        margin: 10px 0;
        border: 1px solid rgba(255,255,255,0.2);
        color: white;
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
    st.session_state.quantity_unit = "Grams"
if 'page' not in st.session_state:
    st.session_state.page = 'home'

# Helper functions
def create_metric_card(title, value, suffix=""):
    st.markdown(f"""
        <div class="metric-card">
            <h4 style="margin:0; font-size:0.9em; color:#FFE66D;">{title}</h4>
            <p style="margin:0; font-size:1.8em; color:#fff; font-weight:bold;">{value}{suffix}</p>
        </div>
    """, unsafe_allow_html=True)

# Title
st.markdown("<h1 style='text-align: center;'>🍕 SmartBite AI</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #FFE66D; font-size: 1.2em;'>AI-Powered Calorie Tracking</p>", unsafe_allow_html=True)

# Navigation
if st.session_state.page == 'fitbit':
    st.markdown("### 🏃 Fitbit Integration")
    access_token = st.text_input("Fitbit Access Token", type="password")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("💾 Save Token"):
            if access_token.strip():
                save_fitbit_token(st.session_state.db, access_token)
                st.success("Token saved!")
                st.session_state.page = 'home'
                st.rerun()
    with col2:
        if st.button("← Back"):
            st.session_state.page = 'home'
            st.rerun()
    
    st.info("Get your token from: https://dev.fitbit.com/build/reference/web-api/troubleshooting-guide/oauth2-tutorial/")

elif st.session_state.page == 'home':
    # Sidebar
    with st.sidebar:
        st.markdown("### ⚙️ Settings")
        st.session_state.daily_goal = st.slider("Daily Calorie Goal", 1000, 4000, st.session_state.daily_goal, 100)
        
        if st.button("🏃 Connect Fitbit"):
            st.session_state.page = 'fitbit'
            st.rerun()
    
    # Main content
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("### 📸 Upload Food Image")
        uploaded_file = st.file_uploader("", type=["jpg", "jpeg", "png", "webp"])
        
        if uploaded_file:
            image = Image.open(uploaded_file)
            img_display = st.image(image, use_container_width=True)
            
            if st.button("🔍 Analyze Food"):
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
                            
                            result.append({
                                "food": food_name,
                                "cal_per_gram": cal_per_gram,
                                "portion": food_count,
                                "confidence": item['confidence']
                            })
                        
                        st.session_state.history.append({
                            "timestamp": datetime.now(),
                            "foods": result,
                            "meal_calories": 0
                        })
                        
                        img_display.image(output_image, use_container_width=True)
                        st.success("✅ Analysis Complete!")
                        st.session_state.show_save_button = True
                        os.remove(temp_path)
                        
                    except Exception as e:
                        st.error(f"Error: {str(e)}")
    
    with col2:
        st.markdown("### 📊 Today's Stats")
        today = todays_date()
        latest = get_latest_daily_data(st.session_state.db, today)
        
        col_a, col_b = st.columns(2)
        with col_a:
            create_metric_card("Consumed", f"{latest['cal_consumed']:.0f}", " kcal")
        with col_b:
            remaining = st.session_state.daily_goal - latest['cal_consumed']
            create_metric_card("Remaining", f"{remaining:.0f}", " kcal")
        
        # Fitbit data
        access_token = get_fitbit_token(st.session_state.db)
        if access_token:
            col_x, col_y, col_z = st.columns(3)
            with col_x:
                cal = cal_burned(access_token)
                if cal:
                    create_metric_card("Burned", f"{cal:.0f}", " kcal")
            with col_y:
                dist = dist_covered(access_token)
                if dist:
                    create_metric_card("Distance", f"{dist:.2f}", " km")
            with col_z:
                steps = steps_covered(access_token)
                if steps:
                    create_metric_card("Steps", f"{steps}", "")
        
        # Detected foods
        if st.session_state.show_save_button and st.session_state.history:
            st.markdown("### 🍽️ Detected Foods")
            unit = st.radio("Unit:", ["Grams"], horizontal=True)
            st.session_state.quantity_unit = unit
            
            latest = st.session_state.history[-1]
            total_cal = 0
            
            for food in latest["foods"]:
                with st.container():
                    st.markdown(f"**{food['food']}** - {int(food['confidence']*100)}% confident")
                    grams = st.number_input(f"Grams ({food['food']}):", value=100, key=food['food'])
                    food['grams'] = grams
                    food['total_cal'] = grams * food['cal_per_gram']
                    st.write(f"Calories: {food['total_cal']:.1f} kcal")
                    total_cal += food['total_cal']
            
            latest["meal_calories"] = total_cal
            
            if st.button("💾 Save Meal"):
                foods_list = [f"{f['food']}:{f['total_cal']:.1f}kcal" for f in latest["foods"]]
                new_meal_insert(st.session_state.db, today, total_cal, foods_list)
                st.success("Meal saved!")
                st.session_state.show_save_button = False
                st.rerun()
    
    # Analytics
    st.markdown("---")
    st.markdown("### 📈 Analytics")
    
    meal_history = get_meal_history(st.session_state.db, days=1)
    
    if meal_history:
        col_vis1, col_vis2 = st.columns([2, 1])
        
        with col_vis1:
            df = pd.DataFrame([
                {"Time": pd.to_datetime(m["timestamp"]), "Calories": m["meal_cal"]}
                for m in meal_history
            ])
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=df["Time"], y=df["Calories"],
                mode='lines+markers', name='Calories',
                line=dict(color='#FF6B6B', width=3)
            ))
            fig.add_trace(go.Scatter(
                x=df["Time"], y=[st.session_state.daily_goal]*len(df),
                mode='lines', name='Goal',
                line=dict(color='#FFE66D', dash='dash', width=2)
            ))
            fig.update_layout(
                title="Calorie Trend",
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white'),
                xaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.1)'),
                yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.1)')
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
                labels=all_foods, values=all_cals,
                hole=.3, marker=dict(colors=['#FF6B6B', '#FFE66D', '#4ECDC4'])
            )])
            fig.update_layout(
                title="Distribution",
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white')
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # History
    st.markdown("### 📜 Meal History")
    if meal_history:
        df = pd.DataFrame([
            {
                "Time": m["timestamp"],
                "Calories": m["meal_cal"],
                "Foods": ", ".join(m["foods_detected"])
            }
            for m in meal_history[::-1]
        ])
        df.index = range(1, len(df)+1)
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No meals recorded yet!")

st.markdown("---")
st.markdown("<p style='text-align: center; color: #FFE66D;'>SmartBite AI © 2024</p>", unsafe_allow_html=True)
