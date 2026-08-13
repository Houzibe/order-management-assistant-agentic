#Streamlit Front for the Agentic AI Demo
import streamlit as st
import requests
import json
import time

#Page Configuration
st.set_page_config(
    page_title="Order Mangement Agentic AI",
    page_icon="🤖",
    layout="centered"
)

#Custom CSS
st.markdown("""
<style>
    .main-header {
        text-align: center;
        margin-bottom: 20px;
    }
    .main-header h1 {
        color: #1E3A5F;
        font-size: 2.5rem;
        margin-bottom: 0;
    }
    .main-header p {
        color: #666;
        font-size: 1.1rem;
        margin-top: 5px;
    }
    .status-badge {
        display: inline-block;
        padding: 4px 16px;
        background: #00b894;
        color: white;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
        letter-spacing: 0.5px;
    }
    .system-info {
        background: #f0f2f6;
        padding: 15px 20px;
        border-radius: 10px;
        margin-bottom: 20px;
        border-left: 4px solid #4A90D9;
    }
    .agent-badge {
        display: inline-block;
        padding: 2px 10px;
        border-radius: 12px;
        font-size: 0.7rem;
        font-weight: 600;
        margin-left: 8px;
    }
    .badge-supervisor {
        background: #6C63FF;
        color: white;
    }
    .badge-order {
        background: #00b894;
        color: white;
    }
    .badge-support {
        background: #fdcb6e;
        color: #2d3436;
    }
    .footer {
        text-align: center;
        color: #999;
        font-size: 0.8rem;
        margin-top: 30px;
        padding-top: 20px;
        border-top: 1px solid #eee;
    }
</style>
""", unsafe_allow_html=True)