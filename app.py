import hashlib
import hmac
import html
import inspect
import io
import json
import math
import os
import re
import time
import secrets
import uuid
from datetime import datetime
import unicodedata
import urllib.request
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components
from plotly.subplots import make_subplots

try:
    from supabase import ClientOptions, create_client
    SUPABASE_DISPONIVEL = True
except Exception:
    SUPABASE_DISPONIVEL = False
    ClientOptions = None
    create_client = None


# ==============================================================================
# 1. CONFIGURAÇÃO DA PÁGINA & CSS RESPONSIVO (PC + SMARTPHONE)
# ==============================================================================
st.set_page_config(
    page_title="Estúdio de Gráficos IA",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

CSS_GLOBAL = """
<style>
    html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"], .block-container {
        overflow-anchor: none !important;
    }
    header[data-testid="stHeader"] {
        background: transparent !important;
    }
    [data-testid="stMainBlockContainer"],
    .block-container {
        padding-top: 4.2rem !important;
        padding-bottom: 8rem !important;
        max-width: 1440px;
        overflow: visible !important;
        height: auto !important;
        max-height: none !important;
    }
    div[data-testid="stElementContainer"]:has(> iframe[height="0"]),
    div[data-testid="stElementContainer"]:has(iframe[height="0"]),
    div[data-testid="stElementContainer"]:has(.cg-login-card-host),
    div[data-testid="stElementContainer"]:has(.cg-btn-pwd-host),
    div[data-testid="stElementContainer"]:has(.cg-btn-logout-host) {
        height: 0 !important;
        min-height: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
        overflow: hidden !important;
        display: none !important;
    }
    .cg-header-card {
        background: linear-gradient(135deg, rgba(10, 26, 46, 0.96) 0%, rgba(12, 34, 58, 0.92) 100%);
        border: 1px solid rgba(56, 189, 248, 0.34);
        border-radius: 16px;
        padding: 20px 26px;
        margin-bottom: 6px;
        box-shadow: 0 8px 26px rgba(2, 6, 23, 0.45);
        box-sizing: border-box;
    }
    .cg-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 8px 18px;
        border-radius: 999px;
        font-size: 0.86rem;
        font-weight: 600;
        background: rgba(14, 165, 233, 0.14);
        border: 1px solid rgba(56, 189, 248, 0.56);
        color: #BAE6FD;
        white-space: nowrap;
    }
    html body:not(#_cg) div[data-testid="stElementContainer"]:has(.cg-btn-pwd-host) + div[data-testid="stElementContainer"] button {
        background-color: #0e2d4b !important;
        background-image: linear-gradient(180deg, #13395d 0%, #0e2d4b 100%) !important;
        border: 1px solid rgba(56, 189, 248, 0.48) !important;
        color: #E0F2FE !important;
        border-radius: 11px !important;
        font-weight: 700 !important;
        min-height: 44px !important;
        box-shadow: 0 3px 12px rgba(2, 6, 23, 0.35) !important;
        transition: all 0.15s ease !important;
    }
    html body:not(#_cg) div[data-testid="stElementContainer"]:has(.cg-btn-pwd-host) + div[data-testid="stElementContainer"] button:hover {
        background-image: linear-gradient(180deg, #194875 0%, #12385c 100%) !important;
        border-color: rgba(125, 211, 252, 0.72) !important;
        color: #FFFFFF !important;
    }
    html body:not(#_cg) div[data-testid="stElementContainer"]:has(.cg-btn-logout-host) + div[data-testid="stElementContainer"] button {
        background-color: #2c0b11 !important;
        background-image: linear-gradient(180deg, #3f1119 0%, #2c0b11 100%) !important;
        border: 1px solid rgba(248, 113, 113, 0.48) !important;
        color: #FECACA !important;
        border-radius: 11px !important;
        font-weight: 700 !important;
        min-height: 44px !important;
        box-shadow: 0 3px 12px rgba(2, 6, 23, 0.35) !important;
        transition: all 0.15s ease !important;
    }
    html body:not(#_cg) div[data-testid="stElementContainer"]:has(.cg-btn-logout-host) + div[data-testid="stElementContainer"] button:hover {
        background-image: linear-gradient(180deg, #541722 0%, #3a0f17 100%) !important;
        border-color: rgba(252, 165, 165, 0.75) !important;
        color: #FFFFFF !important;
    }
    html body:not(#_cg) [data-testid="stAppViewContainer"]:has(.cg-login-card-host),
    html body:not(#_cg) [data-testid="stApp"]:has(.cg-login-card-host) {
        background:
            radial-gradient(ellipse 68% 44% at 50% 0%, rgba(14, 78, 138, 0.38), transparent 70%),
            radial-gradient(ellipse 46% 36% at 88% 34%, rgba(2, 132, 199, 0.18), transparent 70%),
            #020B18 !important;
    }
    .cg-login-hero {
        text-align: center;
        padding: 18px 12px 22px 12px;
        max-width: 620px;
        margin: 0 auto;
    }
    .cg-login-hero-icon {
        font-size: 3.1rem;
        line-height: 1;
        margin-bottom: 12px;
        filter: drop-shadow(0 6px 18px rgba(14, 165, 233, 0.25));
    }
    .cg-login-hero-title {
        margin: 0 0 12px 0;
        font-size: 2.35rem;
        font-weight: 800;
        color: #F8FAFC;
        letter-spacing: -0.02em;
        line-height: 1.15;
    }
    .cg-login-hero-sub {
        color: #94A3B8;
        font-size: 1.05rem;
        line-height: 1.48;
        max-width: 490px;
        margin: 0 auto;
    }
    html body:not(#_cg) [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .cg-login-card-host) {
        background: linear-gradient(180deg, rgba(9, 25, 45, 0.94) 0%, rgba(5, 17, 34, 0.96) 100%) !important;
        border: 1px solid rgba(56, 189, 248, 0.30) !important;
        border-radius: 18px !important;
        padding: 26px 26px 22px 26px !important;
        box-shadow: 0 20px 48px rgba(0, 0, 0, 0.50), inset 0 1px 0 rgba(147, 197, 253, 0.10) !important;
        box-sizing: border-box !important;
    }
    html body:not(#_cg) [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .cg-login-card-host) [data-testid="stForm"],
    html body:not(#_cg) [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .cg-login-card-host) [data-baseweb="tab-panel"] [data-testid="stVerticalBlockBorderWrapper"] {
        background: transparent !important;
        border: none !important;
        padding: 0 !important;
        box-shadow: none !important;
    }
    .cg-sso-btn {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 10px;
        width: 100%;
        padding: 12px 16px;
        border-radius: 12px;
        background: #FFFFFF;
        color: #0F172A !important;
        font-weight: 700;
        font-size: 0.98rem;
        text-decoration: none !important;
        border: 1px solid rgba(255, 255, 255, 0.92);
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.28);
        transition: transform 0.12s ease, background 0.12s ease;
    }
    .cg-sso-btn:hover {
        background: #F1F5F9;
        transform: translateY(-1px);
    }
    html body:not(#_cg) [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .cg-login-card-host) [data-testid="stTabs"] [data-baseweb="tab-border"],
    html body:not(#_cg) [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .cg-login-card-host) [data-testid="stTabs"] [data-baseweb="tab-highlight"] {
        display: none !important;
        height: 0 !important;
        opacity: 0 !important;
    }
    html body:not(#_cg) [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .cg-login-card-host) [data-testid="stTabs"] [role="tablist"] {
        display: flex !important;
        flex-direction: row !important;
        gap: 10px !important;
        padding: 6px 0 10px 0 !important;
        border-bottom: none !important;
        width: 100% !important;
    }
    html body:not(#_cg) [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .cg-login-card-host) [data-testid="stTabs"] [role="tablist"] [role="tab"] {
        flex: 1 1 0% !important;
        min-width: 0 !important;
        justify-content: center !important;
        align-items: center !important;
        text-align: center !important;
        background: rgba(11, 28, 49, 0.88) !important;
        border: 1px solid rgba(125, 211, 252, 0.24) !important;
        border-radius: 10px !important;
        padding: 9px 8px !important;
        min-height: 40px !important;
        height: auto !important;
        color: #CBD5E1 !important;
        transition: all 0.15s ease !important;
    }
    html body:not(#_cg) [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .cg-login-card-host) [data-testid="stTabs"] [role="tablist"] [role="tab"]:hover {
        background: rgba(18, 44, 76, 0.94) !important;
        border-color: rgba(56, 189, 248, 0.48) !important;
        color: #F8FAFC !important;
    }
    html body:not(#_cg) [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .cg-login-card-host) [data-testid="stTabs"] [role="tablist"] [role="tab"][aria-selected="true"] {
        background-color: #0284C7 !important;
        background-image: linear-gradient(180deg, #0EA5E9 0%, #0284C7 100%) !important;
        border: 1px solid rgba(125, 211, 252, 0.72) !important;
        color: #FFFFFF !important;
        box-shadow: 0 3px 14px rgba(14, 165, 233, 0.30) !important;
    }
    html body:not(#_cg) [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .cg-login-card-host) [data-testid="stTabs"] [role="tablist"] [role="tab"] p {
        margin: 0 !important;
        font-size: 0.86rem !important;
        font-weight: 600 !important;
        color: inherit !important;
        white-space: nowrap !important;
    }
    html body:not(#_cg) [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .cg-login-card-host) [data-testid="stTabs"] [data-baseweb="tab-panel"] {
        padding: 4px 0 0 0 !important;
    }
    html body:not(#_cg) [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .cg-login-card-host) label p {
        color: #CBD5E1 !important;
        font-size: 0.88rem !important;
        font-weight: 500 !important;
    }
    html body:not(#_cg) [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .cg-login-card-host) div[data-baseweb="input"] {
        background: #061325 !important;
        background-color: #061325 !important;
        border: 1px solid rgba(56, 189, 248, 0.32) !important;
        border-radius: 10px !important;
        min-height: 44px !important;
        transition: border-color 0.15s ease, box-shadow 0.15s ease !important;
    }
    html body:not(#_cg) [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .cg-login-card-host) div[data-baseweb="input"]:hover {
        border-color: rgba(56, 189, 248, 0.56) !important;
    }
    html body:not(#_cg) [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .cg-login-card-host) div[data-baseweb="input"]:focus-within {
        border-color: #38BDF8 !important;
        box-shadow: 0 0 0 2px rgba(56, 189, 248, 0.22) !important;
    }
    html body:not(#_cg) [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .cg-login-card-host) div[data-baseweb="input"] > div,
    html body:not(#_cg) [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .cg-login-card-host) div[data-baseweb="base-input"],
    html body:not(#_cg) [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .cg-login-card-host) input {
        background: transparent !important;
        background-color: transparent !important;
        border: none !important;
        color: #F8FAFC !important;
    }
    html body:not(#_cg) [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .cg-login-card-host) input::placeholder {
        color: #7D95B2 !important;
    }
    html body:not(#_cg) [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .cg-login-card-host) [data-testid="stFormSubmitButton"] button[kind="primaryFormSubmit"],
    html body:not(#_cg) [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .cg-login-card-host) [data-testid="stFormSubmitButton"] button[data-testid="stBaseButton-primaryFormSubmit"],
    html body:not(#_cg) [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .cg-login-card-host) [data-testid="stFormSubmitButton"] button[kind="primary"] {
        background-color: #0288D1 !important;
        background-image: linear-gradient(180deg, #29B6F6 0%, #0288D1 100%) !important;
        border: 1px solid rgba(125, 211, 252, 0.52) !important;
        color: #FFFFFF !important;
        border-radius: 11px !important;
        font-weight: 700 !important;
        min-height: 46px !important;
        box-shadow: 0 4px 16px rgba(14, 165, 233, 0.28) !important;
    }
    html body:not(#_cg) [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .cg-login-card-host) [data-testid="stFormSubmitButton"] button[kind="primaryFormSubmit"]:hover,
    html body:not(#_cg) [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .cg-login-card-host) [data-testid="stFormSubmitButton"] button[data-testid="stBaseButton-primaryFormSubmit"]:hover,
    html body:not(#_cg) [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .cg-login-card-host) [data-testid="stFormSubmitButton"] button[kind="primary"]:hover {
        background-image: linear-gradient(180deg, #38BDF8 0%, #0284C7 100%) !important;
    }
    html body:not(#_cg) [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .cg-login-card-host) [data-testid="stButton"] button[kind="secondary"],
    html body:not(#_cg) [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .cg-login-card-host) [data-testid="stButton"] button[data-testid="stBaseButton-secondary"] {
        background: rgba(14, 39, 68, 0.90) !important;
        border: 1px solid rgba(56, 189, 248, 0.36) !important;
        color: #E0F2FE !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        min-height: 42px !important;
    }
    html body:not(#_cg) [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .cg-login-card-host) [data-testid="stButton"] button[kind="secondary"]:hover,
    html body:not(#_cg) [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .cg-login-card-host) [data-testid="stButton"] button[data-testid="stBaseButton-secondary"]:hover {
        background: rgba(20, 54, 92, 0.96) !important;
        border-color: rgba(56, 189, 248, 0.58) !important;
    }
    @media (max-width: 640px) {
        .cg-login-hero-title { font-size: 1.75rem; }
        .cg-login-hero-sub { font-size: 0.95rem; }
        html body:not(#_cg) [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .cg-login-card-host) {
            padding: 18px 14px 16px 14px !important;
            border-radius: 14px !important;
        }
        html body:not(#_cg) [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .cg-login-card-host) [data-testid="stTabs"] [role="tablist"] {
            flex-wrap: wrap !important;
            gap: 6px !important;
        }
        html body:not(#_cg) [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .cg-login-card-host) [data-testid="stTabs"] [role="tablist"] [role="tab"] {
            flex: 1 1 auto !important;
            padding: 8px 8px !important;
        }
    }
    /* Barras de rolagem da tabela sempre visíveis (embaixo e na direita) */
    .dvn-scroller::-webkit-scrollbar {
        width: 11px !important;
        height: 11px !important;
    }
    .dvn-scroller::-webkit-scrollbar-track {
        background: rgba(15, 23, 42, 0.85) !important;
        border-radius: 6px;
    }
    .dvn-scroller::-webkit-scrollbar-thumb {
        background: rgba(56, 189, 248, 0.45) !important;
        border-radius: 6px;
        border: 2px solid rgba(15, 23, 42, 0.85);
    }
    .dvn-scroller::-webkit-scrollbar-thumb:hover {
        background: rgba(56, 189, 248, 0.75) !important;
    }
    /* Permite rolagem horizontal quando o usuário define largura personalizada maior no gráfico */
    div[data-testid="stPlotlyChart"] {
        overflow-x: auto !important;
        overflow-y: hidden !important;
    }
    /* Blocos (st.expander) no estilo azul translúcido com brilho sutil (abertura/fechamento instantâneos e sem travar rolagem) */
    div[data-testid="stExpander"],
    div[data-testid="stExpander"] > details,
    div[data-testid="stExpander"] > details > div,
    div[data-testid="stExpander"] [data-testid="stExpanderDetails"] {
        animation: none !important;
        transition: none !important;
    }
    div[data-testid="stExpander"] {
        border: 1px solid rgba(59, 130, 246, 0.48) !important;
        border-radius: 14px !important;
        background:
            radial-gradient(ellipse 72% 46% at 28% 38%, rgba(30, 64, 175, 0.22), transparent 70%),
            radial-gradient(ellipse 56% 42% at 82% 72%, rgba(14, 116, 144, 0.14), transparent 70%),
            linear-gradient(180deg, rgba(11, 22, 48, 0.96), rgba(7, 13, 30, 0.98)) !important;
        box-shadow: 0 10px 30px rgba(2, 6, 23, 0.55), inset 0 1px 0 rgba(147, 197, 253, 0.10);
        overflow: visible !important;
        height: auto !important;
        max-height: none !important;
    }
    div[data-testid="stExpander"] > details {
        border: none !important;
        background: transparent !important;
        height: auto !important;
        max-height: none !important;
    }
    div[data-testid="stExpander"] > details[open],
    div[data-testid="stExpander"] > details[open] > div,
    div[data-testid="stExpander"] > details[open] [data-testid="stExpanderDetails"] {
        border: none !important;
        background: transparent !important;
        overflow: visible !important;
        height: auto !important;
        max-height: none !important;
    }
    div[data-testid="stExpander"] > details:not([open]) > div,
    div[data-testid="stExpander"] > details:not([open]) [data-testid="stExpanderDetails"] {
        display: none !important;
    }
    div[data-testid="stExpander"] > details > summary {
        display: flex !important;
        align-items: center !important;
        background: linear-gradient(180deg, rgba(15, 33, 74, 0.92), rgba(10, 22, 50, 0.95)) !important;
        border-radius: 13px !important;
        padding: 0.72rem 1rem !important;
        min-height: 46px;
        transition: background 0.15s ease;
    }
    div[data-testid="stExpander"] > details > summary:hover {
        background: linear-gradient(180deg, rgba(22, 46, 102, 0.96), rgba(14, 30, 68, 0.96)) !important;
    }
    div[data-testid="stExpander"] > details[open] > summary {
        border-radius: 13px 13px 0 0 !important;
        border-bottom: 1px solid rgba(59, 130, 246, 0.28) !important;
    }
    div[data-testid="stExpander"] > details > summary > :last-child {
        flex: 1 1 auto !important;
        text-align: center !important;
        padding-right: 24px;
    }
    div[data-testid="stExpander"] > details > summary [data-testid="stMarkdownContainer"] {
        width: 100% !important;
        text-align: center !important;
    }
    div[data-testid="stExpander"] > details > summary [data-testid="stMarkdownContainer"] p {
        text-align: center !important;
        font-weight: 600 !important;
        color: #F8FAFC !important;
        margin: 0 !important;
    }
    /* Expanders internos um pouco mais sutis e compactos */
    div[data-testid="stExpander"] div[data-testid="stExpander"] {
        border-color: rgba(59, 130, 246, 0.40) !important;
        border-radius: 10px !important;
        box-shadow: 0 3px 12px rgba(2, 6, 23, 0.32);
    }
    div[data-testid="stExpander"] div[data-testid="stExpander"] > details > summary {
        min-height: 38px !important;
        padding: 0.46rem 1rem !important;
        border-radius: 9px !important;
        background: linear-gradient(180deg, rgba(14, 30, 68, 0.90), rgba(9, 20, 46, 0.94)) !important;
    }
    div[data-testid="stExpander"] div[data-testid="stExpander"] > details[open] > summary {
        border-radius: 9px 9px 0 0 !important;
    }
    div[data-testid="stExpander"] div[data-testid="stExpander"] > details > summary [data-testid="stMarkdownContainer"] p {
        font-size: 0.91rem !important;
    }
    /* Divisores sutis dentro dos cards */
    div[data-testid="stExpander"] hr {
        border: none !important;
        height: 1px !important;
        background: linear-gradient(90deg, transparent, rgba(59, 130, 246, 0.22), transparent) !important;
        margin: 0.65rem 0 !important;
    }
    /* Abas (st.tabs) em formato pílula com borda luminosa na aba ativa */
    .stTabs [data-baseweb="tab-list"],
    div[data-testid="stTabs"] [data-baseweb="tab-list"],
    div[data-baseweb="tabs"] [data-baseweb="tab-list"] {
        gap: 8px !important;
        border-bottom: none !important;
        padding-bottom: 6px !important;
    }
    .stTabs [data-baseweb="tab-border"],
    .stTabs [data-baseweb="tab-highlight"],
    div[data-testid="stTabs"] [data-baseweb="tab-border"],
    div[data-testid="stTabs"] [data-baseweb="tab-highlight"],
    div[data-baseweb="tabs"] [data-baseweb="tab-border"],
    div[data-baseweb="tabs"] [data-baseweb="tab-highlight"] {
        display: none !important;
        height: 0 !important;
        opacity: 0 !important;
        background: transparent !important;
    }
    .stTabs button[data-baseweb="tab"],
    div[data-testid="stTabs"] button[data-baseweb="tab"],
    div[data-baseweb="tabs"] button[data-baseweb="tab"] {
        border-radius: 9px !important;
        padding: 7px 14px !important;
        color: #94A3B8 !important;
        background: transparent !important;
        border: 1px solid transparent !important;
        font-weight: 500 !important;
        transition: all 0.16s ease !important;
    }
    .stTabs button[data-baseweb="tab"] p,
    div[data-baseweb="tabs"] button[data-baseweb="tab"] p {
        margin: 0 !important;
        color: inherit !important;
    }
    .stTabs button[data-baseweb="tab"]:hover,
    div[data-testid="stTabs"] button[data-baseweb="tab"]:hover,
    div[data-baseweb="tabs"] button[data-baseweb="tab"]:hover {
        color: #E2E8F0 !important;
        background: rgba(30, 58, 138, 0.24) !important;
        border-color: rgba(96, 165, 250, 0.24) !important;
    }
    .stTabs button[data-baseweb="tab"][aria-selected="true"],
    div[data-testid="stTabs"] button[data-baseweb="tab"][aria-selected="true"],
    div[data-baseweb="tabs"] button[data-baseweb="tab"][aria-selected="true"] {
        background: linear-gradient(180deg, rgba(30, 64, 138, 0.56), rgba(15, 35, 82, 0.78)) !important;
        border: 1px solid rgba(56, 189, 248, 0.56) !important;
        color: #F8FAFC !important;
        font-weight: 600 !important;
        box-shadow: 0 0 16px rgba(56, 189, 248, 0.22), inset 0 1px 0 rgba(191, 219, 254, 0.20) !important;
    }
    .stTabs button[data-baseweb="tab"][aria-selected="true"] p,
    div[data-testid="stTabs"] button[data-baseweb="tab"][aria-selected="true"] p,
    div[data-baseweb="tabs"] button[data-baseweb="tab"][aria-selected="true"] p {
        color: #F8FAFC !important;
        font-weight: 600 !important;
    }
    /* Labels e Inputs translúcidos azul-escuro com borda suave */
    div[data-testid="stWidgetLabel"] p {
        font-weight: 600 !important;
        color: #F1F5F9 !important;
    }
    div[data-testid="stTextInput"] div[data-baseweb="input"],
    div[data-testid="stNumberInput"] div[data-baseweb="input"],
    div[data-testid="stTextArea"] div[data-baseweb="textarea"],
    div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
        background: linear-gradient(180deg, rgba(19, 31, 60, 0.78), rgba(12, 22, 46, 0.88)) !important;
        border: 1px solid rgba(96, 165, 250, 0.28) !important;
        border-radius: 10px !important;
        box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.05), 0 2px 10px rgba(2, 6, 23, 0.22) !important;
        transition: border-color 0.16s ease, box-shadow 0.16s ease !important;
    }
    div[data-testid="stTextInput"] div[data-baseweb="base-input"],
    div[data-testid="stNumberInput"] div[data-baseweb="base-input"],
    div[data-testid="stTextArea"] div[data-baseweb="base-input"] {
        background: transparent !important;
    }
    div[data-testid="stTextInput"] input,
    div[data-testid="stNumberInput"] input,
    div[data-testid="stTextArea"] textarea {
        background: transparent !important;
        color: #F1F5F9 !important;
    }
    div[data-testid="stTextInput"] input::placeholder,
    div[data-testid="stNumberInput"] input::placeholder,
    div[data-testid="stTextArea"] textarea::placeholder {
        color: #7B8BA5 !important;
        opacity: 1 !important;
    }
    div[data-testid="stTextInput"] div[data-baseweb="input"]:focus-within,
    div[data-testid="stNumberInput"] div[data-baseweb="input"]:focus-within,
    div[data-testid="stTextArea"] div[data-baseweb="textarea"]:focus-within,
    div[data-testid="stSelectbox"] div[data-baseweb="select"] > div:focus-within {
        border-color: rgba(56, 189, 248, 0.65) !important;
        box-shadow: 0 0 0 1px rgba(56, 189, 248, 0.24), 0 0 14px rgba(56, 189, 248, 0.16), inset 0 1px 0 rgba(255, 255, 255, 0.06) !important;
    }
    div[data-testid="stNumberInput"] button[data-testid="stNumberInputStepDown"],
    div[data-testid="stNumberInput"] button[data-testid="stNumberInputStepUp"] {
        background: rgba(24, 40, 76, 0.52) !important;
        border-left: 1px solid rgba(96, 165, 250, 0.18) !important;
        color: #CBD5E1 !important;
    }
    div[data-testid="stNumberInput"] button[data-testid="stNumberInputStepDown"]:hover,
    div[data-testid="stNumberInput"] button[data-testid="stNumberInputStepUp"]:hover {
        background: rgba(37, 99, 235, 0.28) !important;
        color: #FFFFFF !important;
    }
    /* Pílula do Modo Série Histórica e Modo Edição Direta */
    div[class*="st-key-tgl_serie_historica_"],
    div[class*="st-key-tgl_modo_edicao_"] {
        width: fit-content !important;
        max-width: 100% !important;
    }
    div[class*="st-key-tgl_serie_historica_"] div[data-testid="stCheckbox"],
    div[class*="st-key-tgl_modo_edicao_"] div[data-testid="stCheckbox"] {
        display: inline-flex !important;
        align-items: center !important;
        background: linear-gradient(180deg, rgba(19, 33, 66, 0.78), rgba(12, 22, 46, 0.88)) !important;
        border: 1px solid rgba(96, 165, 250, 0.30) !important;
        border-radius: 11px !important;
        padding: 7px 14px !important;
        box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.06), 0 2px 10px rgba(2, 6, 23, 0.28);
        transition: border-color 0.16s ease, box-shadow 0.16s ease;
    }
    div[class*="st-key-tgl_serie_historica_"] div[data-testid="stCheckbox"]:hover,
    div[class*="st-key-tgl_modo_edicao_"] div[data-testid="stCheckbox"]:hover {
        border-color: rgba(56, 189, 248, 0.52) !important;
    }
    div[class*="st-key-tgl_serie_historica_"] label p {
        color: #94A3B8 !important;
        font-size: 0.90rem !important;
    }
    div[class*="st-key-tgl_serie_historica_"] label p strong,
    div[class*="st-key-tgl_modo_edicao_"] label p {
        color: #F8FAFC !important;
        font-weight: 600 !important;
        font-size: 0.90rem !important;
    }
    /* Banner st.info com brilho suave azul-ciano */
    div[data-testid="stAlert"]:has([data-testid="stAlertContentInfo"]) > div {
        background: linear-gradient(90deg, rgba(22, 52, 108, 0.62), rgba(15, 34, 74, 0.68)) !important;
        border: 1px solid rgba(56, 189, 248, 0.34) !important;
        border-radius: 11px !important;
        box-shadow: 0 4px 18px rgba(14, 165, 233, 0.14), inset 0 1px 0 rgba(147, 197, 253, 0.12) !important;
        color: #BAE6FD !important;
    }
    div[data-testid="stAlert"]:has([data-testid="stAlertContentInfo"]) p {
        color: #93C5FD !important;
    }
    div[data-testid="stAlert"]:has([data-testid="stAlertContentInfo"]) strong {
        color: #38BDF8 !important;
    }
    /* Cards pílula para opções de aplicação da IA e Ordem da tabela (st.radio) */
    div[class*="st-key-rad_modo_ia_"] div[data-testid="stRadio"] > div,
    div[class*="st-key-sel_ord_dir_"] div[data-testid="stRadio"] > div {
        display: flex !important;
        flex-wrap: wrap !important;
        gap: 8px !important;
    }
    div[class*="st-key-rad_modo_ia_"] label:has(input[type="radio"]),
    div[class*="st-key-sel_ord_dir_"] label:has(input[type="radio"]) {
        background: linear-gradient(180deg, rgba(19, 32, 62, 0.72), rgba(12, 22, 46, 0.86)) !important;
        border: 1px solid rgba(96, 165, 250, 0.28) !important;
        border-radius: 10px !important;
        padding: 8px 14px !important;
        margin-right: 0 !important;
        box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.05), 0 2px 8px rgba(2, 6, 23, 0.24);
        transition: border-color 0.16s ease, background 0.16s ease, box-shadow 0.16s ease !important;
    }
    div[class*="st-key-rad_modo_ia_"] label:has(input[type="radio"]):hover,
    div[class*="st-key-sel_ord_dir_"] label:has(input[type="radio"]):hover {
        border-color: rgba(56, 189, 248, 0.48) !important;
    }
    div[class*="st-key-rad_modo_ia_"] label:has(input[type="radio"]:checked) {
        background: linear-gradient(180deg, rgba(28, 62, 130, 0.56), rgba(14, 34, 82, 0.78)) !important;
        border: 1.5px solid rgba(56, 189, 248, 0.78) !important;
        box-shadow: 0 0 16px rgba(56, 189, 248, 0.24), inset 0 1px 0 rgba(191, 219, 254, 0.18) !important;
    }
    div[class*="st-key-sel_ord_dir_"] label:has(input[type="radio"]:checked) {
        background: linear-gradient(180deg, rgba(255, 255, 255, 0.14) 0%, rgba(255, 255, 255, 0) 48%), linear-gradient(90deg, #0EA5E9 0%, #2563EB 100%) !important;
        border: 1px solid rgba(125, 211, 252, 0.74) !important;
        box-shadow: 0 3px 16px rgba(14, 165, 233, 0.36), inset 0 1px 0 rgba(255, 255, 255, 0.28) !important;
    }
    div[class*="st-key-rad_modo_ia_"] label:has(input[type="radio"]) p,
    div[class*="st-key-sel_ord_dir_"] label:has(input[type="radio"]) p {
        color: #CBD5E1 !important;
        font-size: 0.88rem !important;
        font-weight: 500 !important;
    }
    div[class*="st-key-rad_modo_ia_"] label:has(input[type="radio"]:checked) p,
    div[class*="st-key-sel_ord_dir_"] label:has(input[type="radio"]:checked) p {
        color: #FFFFFF !important;
        font-weight: 600 !important;
    }
    /* Nota IA e banner verde de prompt compacto */
    .cg-ai-note {
        display: flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 6px;
        font-size: 0.88rem;
        color: #93C5FD;
        margin: 2px 0 10px 0;
        line-height: 1.4;
    }
    .cg-ai-badge {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        padding: 1px 6px;
        border-radius: 5px;
        font-size: 0.75rem;
        font-weight: 700;
        color: #7DD3FC;
        background: rgba(30, 58, 138, 0.55);
        border: 1px solid rgba(56, 189, 248, 0.40);
    }
    .cg-ai-note strong {
        color: #E2E8F0;
        font-weight: 600;
    }
    .cg-ai-note code {
        background: rgba(23, 37, 84, 0.72);
        border: 1px solid rgba(96, 165, 250, 0.30);
        color: #7DD3FC;
        border-radius: 5px;
        padding: 1px 6px;
        font-size: 0.82rem;
    }
    .cg-compact-banner {
        display: flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 5px;
        width: 100%;
        box-sizing: border-box;
        padding: 8px 13px;
        margin: 4px 0 10px 0;
        border-radius: 10px;
        background: linear-gradient(90deg, rgba(16, 85, 62, 0.40), rgba(14, 52, 68, 0.46));
        border: 1px solid rgba(52, 211, 153, 0.36);
        box-shadow: 0 3px 14px rgba(16, 185, 129, 0.10), inset 0 1px 0 rgba(167, 243, 208, 0.10);
        font-size: 0.86rem;
        color: #CBD5E1;
        line-height: 1.4;
    }
    .cg-compact-banner strong {
        color: #F8FAFC;
    }
    .cg-compact-num {
        color: #4ADE80;
        font-weight: 700;
    }
    .cg-compact-chip {
        background: rgba(15, 23, 42, 0.72);
        border: 1px solid rgba(148, 163, 184, 0.28);
        color: #E2E8F0;
        border-radius: 5px;
        padding: 1px 7px;
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
        font-size: 0.82rem;
    }
    /* Cabeçalho da Tabela Interativa + Tabela estilizada dark-blue */
    .cg-tbl-header {
        display: flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 10px;
        margin: 2px 0;
    }
    .cg-tbl-title {
        font-size: 1.42rem;
        font-weight: 700;
        color: #F8FAFC;
        letter-spacing: -0.01em;
    }
    .cg-tbl-count-pill {
        display: inline-flex;
        align-items: center;
        padding: 3px 12px;
        border-radius: 999px;
        background: rgba(30, 58, 138, 0.50);
        border: 1px solid rgba(96, 165, 250, 0.36);
        color: #93C5FD;
        font-size: 0.82rem;
        font-weight: 600;
    }
    .cg-tbl-card {
        border: 1px solid rgba(59, 130, 246, 0.36);
        border-radius: 12px;
        background: linear-gradient(180deg, rgba(10, 21, 46, 0.94), rgba(7, 14, 32, 0.97));
        box-shadow: 0 8px 26px rgba(2, 6, 23, 0.45), inset 0 1px 0 rgba(147, 197, 253, 0.08);
        overflow: hidden;
        margin-bottom: 10px;
    }
    .cg-tbl-scroll {
        max-height: 520px;
        overflow: auto;
    }
    .cg-tbl-scroll::-webkit-scrollbar {
        width: 10px;
        height: 10px;
    }
    .cg-tbl-scroll::-webkit-scrollbar-track {
        background: rgba(10, 19, 40, 0.9);
    }
    .cg-tbl-scroll::-webkit-scrollbar-thumb {
        background: rgba(56, 189, 248, 0.42);
        border-radius: 6px;
        border: 2px solid rgba(10, 19, 40, 0.9);
    }
    .cg-tbl-scroll::-webkit-scrollbar-thumb:hover {
        background: rgba(56, 189, 248, 0.72);
    }
    table.cg-tbl {
        width: 100%;
        border-collapse: separate;
        border-spacing: 0;
        font-size: 0.87rem;
        color: #E2E8F0;
    }
    table.cg-tbl thead th {
        position: sticky;
        top: 0;
        z-index: 3;
        background: linear-gradient(180deg, rgba(16, 33, 72, 0.98), rgba(11, 24, 54, 0.98));
        border-bottom: 1px solid rgba(59, 130, 246, 0.28);
        color: #CBD5E1;
        font-weight: 600;
        font-size: 0.84rem;
        padding: 11px 14px;
        white-space: nowrap;
    }
    table.cg-tbl th.cg-num,
    table.cg-tbl td.cg-num {
        text-align: right;
        font-variant-numeric: tabular-nums;
    }
    table.cg-tbl th.cg-txt,
    table.cg-tbl td.cg-txt {
        text-align: left;
    }
    table.cg-tbl th:first-child,
    table.cg-tbl td:first-child {
        position: sticky;
        left: 0;
        z-index: 2;
        text-align: left;
        font-weight: 600;
        color: #F8FAFC;
    }
    table.cg-tbl thead th:first-child {
        z-index: 4;
    }
    table.cg-tbl tbody td {
        padding: 9px 14px;
        border-bottom: 1px solid rgba(59, 130, 246, 0.12);
        white-space: nowrap;
    }
    table.cg-tbl tbody tr {
        background: rgba(9, 18, 40, 0.88);
        transition: background 0.12s ease;
    }
    table.cg-tbl tbody tr:nth-child(even) {
        background: rgba(14, 27, 58, 0.72);
    }
    table.cg-tbl tbody tr td:first-child {
        background: inherit;
    }
    table.cg-tbl tbody tr:hover {
        background: rgba(30, 58, 138, 0.34);
    }
    table.cg-tbl td.cg-tbl-neg {
        color: #FB7185;
        font-weight: 500;
    }
    .cg-tbl-year-pill {
        display: inline-block;
        padding: 2px 9px;
        border-radius: 999px;
        background: rgba(30, 58, 138, 0.45);
        border: 1px solid rgba(96, 165, 250, 0.30);
        color: #93C5FD;
        font-size: 0.79rem;
        font-weight: 600;
        font-variant-numeric: tabular-nums;
    }
    .cg-tbl-none-pill {
        display: inline-block;
        padding: 2px 9px;
        border-radius: 999px;
        background: rgba(30, 41, 59, 0.68);
        border: 1px solid rgba(100, 116, 139, 0.28);
        color: #64748B;
        font-size: 0.78rem;
        font-weight: 500;
    }
    /* Botões principais (CTA) e secundários com acabamento glossy */
    button[data-testid="stBaseButton-primary"],
    button[kind="primary"] {
        background: linear-gradient(180deg, rgba(255, 255, 255, 0.18) 0%, rgba(255, 255, 255, 0) 46%), linear-gradient(90deg, #38BDF8 0%, #0EA5E9 50%, #0284C7 100%) !important;
        border: 1px solid rgba(125, 211, 252, 0.70) !important;
        border-radius: 10px !important;
        color: #FFFFFF !important;
        font-weight: 700 !important;
        min-height: 44px !important;
        box-shadow: 0 4px 22px rgba(14, 165, 233, 0.44), inset 0 1px 0 rgba(255, 255, 255, 0.35) !important;
        text-shadow: 0 1px 2px rgba(2, 6, 23, 0.25);
        transition: filter 0.15s ease, transform 0.12s ease, box-shadow 0.15s ease !important;
    }
    button[data-testid="stBaseButton-primary"]:hover:not(:disabled),
    button[kind="primary"]:hover:not(:disabled) {
        filter: brightness(1.08);
        box-shadow: 0 6px 26px rgba(56, 189, 248, 0.56), inset 0 1px 0 rgba(255, 255, 255, 0.40) !important;
        transform: translateY(-1px);
    }
    button[data-testid="stBaseButton-secondary"],
    button[kind="secondary"] {
        background: linear-gradient(180deg, rgba(24, 42, 84, 0.82), rgba(14, 26, 56, 0.90)) !important;
        border: 1px solid rgba(96, 165, 250, 0.35) !important;
        border-radius: 9px !important;
        color: #E2E8F0 !important;
        box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.08), 0 2px 8px rgba(2, 6, 23, 0.28) !important;
        transition: border-color 0.15s ease, background 0.15s ease !important;
    }
    button[data-testid="stBaseButton-secondary"]:hover:not(:disabled),
    button[kind="secondary"]:hover:not(:disabled) {
        border-color: rgba(56, 189, 248, 0.60) !important;
        background: linear-gradient(180deg, rgba(30, 58, 120, 0.88), rgba(17, 34, 74, 0.94)) !important;
        color: #FFFFFF !important;
    }
    @media (max-width: 768px) {
        .block-container {
            padding-left: 0.75rem !important;
            padding-right: 0.75rem !important;
            padding-top: 0.75rem !important;
        }
        .cg-header-card {
            padding: 12px 14px;
        }
        div[data-testid="stHorizontalBlock"] {
            gap: 0.55rem !important;
        }
        .stButton > button, .stDownloadButton > button {
            width: 100%;
            min-height: 42px;
        }
    }
</style>
"""
st.markdown(CSS_GLOBAL, unsafe_allow_html=True)


# ==============================================================================
# 2. SUPABASE CLIENT, PKCE STORE, PERSISTÊNCIA DE SESSÃO (COOKIES) E AUTH
# ==============================================================================
COOKIE_AUTH_NAME = "cg_sb_rt"
_BASE_DIR = os.path.dirname(os.path.abspath(__file__))
_AUTH_COMP_DIR = os.path.join(_BASE_DIR, "cg_auth_bridge")
_cg_auth_storage_comp = (
    components.declare_component("cg_auth_storage", path=_AUTH_COMP_DIR)
    if os.path.isdir(_AUTH_COMP_DIR)
    else None
)
_TABLE_COMP_DIR = os.path.join(_BASE_DIR, "cg_table_editor")
_cg_table_editor_comp = (
    components.declare_component("cg_table_editor", path=_TABLE_COMP_DIR)
    if os.path.isdir(_TABLE_COMP_DIR)
    else None
)
_IMG_PASTE_DIR = os.path.join(_BASE_DIR, "cg_image_paste")
_cg_image_paste_comp = (
    components.declare_component("cg_image_paste", path=_IMG_PASTE_DIR)
    if os.path.isdir(_IMG_PASTE_DIR)
    else None
)


class MemoriaAuthStorage:
    """Armazenamento em memória compatível com GoTrue/Supabase Auth."""

    def __init__(self, dados_iniciais: Optional[Dict[str, str]] = None) -> None:
        self.data: Dict[str, str] = dict(dados_iniciais or {})

    def get_item(self, key: str) -> Optional[str]:
        return self.data.get(key)

    def set_item(self, key: str, value: str) -> None:
        self.data[key] = value

    def remove_item(self, key: str) -> None:
        self.data.pop(key, None)


@st.cache_resource
def obter_infra_supabase() -> Dict[str, Any]:
    """Mantém store PKCE e sessões em cache de recurso sem vazar entre usuários."""
    return {
        "pkce_store": {},      # sid -> (storage_dict, timestamp)
        "sessions_store": {},  # auth_sid -> dados da sessão
    }


def ler_secrets_supabase() -> Tuple[Optional[str], Optional[str], str]:
    url = None
    key = None
    redirect_url = "https://cria-graficos.streamlit.app"
    try:
        if "supabase" in st.secrets:
            url = st.secrets["supabase"].get("url")
            key = st.secrets["supabase"].get("key")
        else:
            url = st.secrets.get("SUPABASE_URL")
            key = st.secrets.get("SUPABASE_KEY")
        if "app" in st.secrets and st.secrets["app"].get("redirect_url"):
            redirect_url = str(st.secrets["app"]["redirect_url"]).strip().rstrip("/")
    except Exception:
        pass
    if url:
        url = str(url).strip().rstrip("/")
    if key:
        key = str(key).strip()
    return url, key, redirect_url


def _ler_secret_flex(chave: str, default: Any = None) -> Any:
    """Lê chave no topo dos Secrets ou em seções comuns ([smtp], [supabase])."""
    try:
        if chave in st.secrets:
            return st.secrets[chave]
    except Exception:
        pass
    chave_low = chave.lower()
    for sec, aliases in (
        ("smtp", (chave, chave_low, chave_low.replace("smtp_", ""))),
        ("auth", (chave,)),
    ):
        try:
            bloco = st.secrets.get(sec)
            if isinstance(bloco, dict):
                for al in aliases:
                    if al in bloco and bloco[al] not in (None, ""):
                        return bloco[al]
        except Exception:
            pass
    return default


def ler_service_role_supabase() -> Optional[str]:
    val = None
    try:
        if "supabase" in st.secrets:
            sb = st.secrets["supabase"]
            val = sb.get("service_role_key") or sb.get("service_role")
        if not val:
            val = st.secrets.get("SUPABASE_SERVICE_ROLE_KEY") or st.secrets.get("SUPABASE_SERVICE_ROLE")
    except Exception:
        val = None
    return str(val).strip() if val else None


def smtp_configurado() -> bool:
    return bool(
        str(_ler_secret_flex("SMTP_HOST", "") or "").strip()
        and str(_ler_secret_flex("SMTP_USER", "") or "").strip()
        and str(_ler_secret_flex("SMTP_PASS", "") or "").strip()
    )


def secrets_faltando_codigo_email() -> List[str]:
    faltando: List[str] = []
    if not str(_ler_secret_flex("SMTP_HOST", "") or "").strip():
        faltando.append("SMTP_HOST")
    if not str(_ler_secret_flex("SMTP_USER", "") or "").strip():
        faltando.append("SMTP_USER")
    if not str(_ler_secret_flex("SMTP_PASS", "") or "").strip():
        faltando.append("SMTP_PASS")
    if not ler_service_role_supabase():
        faltando.append("SUPABASE_SERVICE_ROLE_KEY")
    return faltando


def hash_codigo_auth(codigo: str, salt_hex: Optional[str] = None) -> Tuple[str, str]:
    salt = bytes.fromhex(salt_hex) if salt_hex else secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", codigo.encode("utf-8"), salt, 100_000)
    return salt.hex(), dk.hex()


def verificar_codigo_auth(codigo: str, salt_hex: str, hash_salvo: str) -> bool:
    if not salt_hex or not hash_salvo:
        return False
    _, novo_hash = hash_codigo_auth(codigo, salt_hex)
    return hmac.compare_digest(novo_hash, hash_salvo)


def _armazenar_codigo_auth(finalidade: str, email: str, codigo: str, ttl_seg: int = 900) -> None:
    store = obter_infra_supabase().setdefault("auth_codes", {})
    agora = time.time()
    expirados = [k for k, v in store.items() if not isinstance(v, dict) or agora > float(v.get("exp", 0.0) or 0.0)]
    for k in expirados:
        store.pop(k, None)
    salt_h, hash_h = hash_codigo_auth(codigo)
    store[(finalidade, email.strip().lower())] = {
        "salt": salt_h,
        "hash": hash_h,
        "exp": agora + ttl_seg,
        "tentativas": 0,
        "enviado_em": agora,
    }


def _obter_codigo_auth(finalidade: str, email: str) -> Optional[Dict[str, Any]]:
    store = obter_infra_supabase().setdefault("auth_codes", {})
    return store.get((finalidade, email.strip().lower()))


def _remover_codigo_auth(finalidade: str, email: str) -> None:
    store = obter_infra_supabase().setdefault("auth_codes", {})
    store.pop((finalidade, email.strip().lower()), None)


def enviar_email_codigo_verificacao(
    email_dest: str,
    codigo: str,
    finalidade: str = "recuperacao",
    minutos: int = 15,
) -> None:
    import smtplib
    from email.message import EmailMessage

    host = str(_ler_secret_flex("SMTP_HOST", "") or "").strip()
    port_raw = _ler_secret_flex("SMTP_PORT", 587)
    try:
        port = int(port_raw) if port_raw not in (None, "") else 587
    except Exception:
        port = 587
    user = str(_ler_secret_flex("SMTP_USER", "") or "").strip()
    pwd = str(_ler_secret_flex("SMTP_PASS", "") or "").strip()
    if "gmail" in host.lower():
        pwd = "".join(pwd.split())
    remetente = str(_ler_secret_flex("SMTP_FROM", "") or user).strip()
    ssl_cfg = _ler_secret_flex("SMTP_USE_SSL", None)
    usar_ssl = (port == 465) if ssl_cfg is None else str(ssl_cfg).strip().lower() in ("1", "true", "sim", "yes")

    if finalidade == "cadastro":
        assunto = "Estúdio de Gráficos IA — Código para confirmar seu e-mail"
        acao_txt = "a criação da sua conta e senha no Estúdio de Gráficos IA"
    else:
        assunto = "Estúdio de Gráficos IA — Código para recuperação de senha"
        acao_txt = "a redefinição de senha da sua conta no Estúdio de Gráficos IA"

    msg = EmailMessage()
    msg["Subject"] = assunto
    msg["From"] = remetente
    msg["To"] = email_dest
    msg.set_content(
        "Olá,\n\n"
        f"Você solicitou {acao_txt}.\n\n"
        f"Seu código de verificação é: {codigo}\n\n"
        f"Este código expira em {minutos} minutos.\n"
        "Se você não fez esta solicitação, pode ignorar este e-mail com segurança.\n"
    )

    if usar_ssl:
        with smtplib.SMTP_SSL(host, port, timeout=20) as srv:
            srv.login(user, pwd)
            srv.send_message(msg)
    else:
        with smtplib.SMTP(host, port, timeout=20) as srv:
            srv.ehlo()
            srv.starttls()
            srv.ehlo()
            srv.login(user, pwd)
            srv.send_message(msg)


def _criar_cliente_admin_supabase() -> Optional[Any]:
    url, _, _ = ler_secrets_supabase()
    srv_key = ler_service_role_supabase()
    if not SUPABASE_DISPONIVEL or not url or not srv_key:
        return None
    opts = ClientOptions(auto_refresh_token=False, persist_session=False)
    return create_client(url, srv_key, options=opts)


def _buscar_usuario_supabase_por_email(admin_client: Any, email: str) -> Optional[Any]:
    alvo = email.strip().lower()
    per_page = 1000
    for page in range(1, 11):
        resp = admin_client.auth.admin.list_users(page=page, per_page=per_page)
        lote = getattr(resp, "users", resp) or []
        for u in lote:
            if str(getattr(u, "email", "") or "").strip().lower() == alvo:
                return u
        if len(lote) < per_page:
            break
    return None


def criar_cliente_supabase_sessao(
    url: str,
    key: str,
    storage_dict: Optional[Dict[str, str]] = None,
    access_token: Optional[str] = None,
    refresh_token: Optional[str] = None,
) -> Any:
    if not SUPABASE_DISPONIVEL or not url or not key:
        return None
    mem_storage = MemoriaAuthStorage(storage_dict)
    opts = ClientOptions(
        flow_type="pkce",
        auto_refresh_token=True,
        persist_session=True,
        storage=mem_storage,
    )
    client = create_client(url, key, options=opts)
    if access_token and refresh_token:
        try:
            resp_set = client.auth.set_session(access_token, refresh_token)
            sess_set = getattr(resp_set, "session", None)
            if sess_set and getattr(sess_set, "access_token", None):
                access_token = sess_set.access_token
        except Exception:
            pass
    if access_token:
        try:
            client.postgrest.auth(access_token)
        except Exception:
            pass
    return client


def ler_cookie_auth() -> Optional[str]:
    try:
        val = st.context.cookies.get(COOKIE_AUTH_NAME)
        if val and str(val).strip():
            return str(val).strip()
    except Exception:
        pass
    return None


def registrar_sessao_ativa(
    usr: Any,
    sess: Any,
    client: Any,
    auth_sid: Optional[str] = None,
    recarregar_projetos: bool = False,
) -> str:
    sid = str(auth_sid or uuid.uuid4().hex)
    exp_sess = float(getattr(sess, "expires_at", 0) or 0)
    exp_jwt = _jwt_exp_ts(getattr(sess, "access_token", None))
    exp_at = exp_jwt or exp_sess or (time.time() + 3500)
    email_str = str(getattr(usr, "email", None) or "Usuário")
    usr_id = str(usr.id)

    infra = obter_infra_supabase()
    sessions_store = infra.setdefault("sessions_store", {})
    agora = time.time()
    if len(sessions_store) > 500:
        antigos = [k for k, v in sessions_store.items() if agora - float(v.get("updated_at", 0)) > 2592000]
        for k in antigos:
            sessions_store.pop(k, None)

    sessions_store[sid] = {
        "id": usr_id,
        "email": email_str,
        "access_token": sess.access_token,
        "refresh_token": sess.refresh_token,
        "expires_at": exp_at,
        "updated_at": agora,
    }

    st.session_state["auth_user"] = {
        "id": usr_id,
        "email": email_str,
        "access_token": sess.access_token,
        "refresh_token": sess.refresh_token,
        "expires_at": exp_at,
        "auth_sid": sid,
        "modo_local": False,
    }
    if client is not None and getattr(sess, "access_token", None):
        try:
            client.postgrest.auth(sess.access_token)
        except Exception:
            pass
    st.session_state["_sb_session_client"] = client
    st.session_state["_just_logged_out"] = False
    st.session_state["_ls_auth_checked"] = True
    if recarregar_projetos:
        st.session_state["projetos_carregados_flag"] = False
    st.session_state["_cookie_sync_op"] = ("set", sess.refresh_token, sid)
    return sid


def sincronizar_cookie_browser_js() -> None:
    """Grava ou limpa a sessão e o projeto ativo no localStorage (componente bidirecional) e cookie."""
    op_proj = st.session_state.pop("_proj_sync_op", None)
    if op_proj and _cg_auth_storage_comp is not None:
        seq_p = st.session_state.get("_proj_sync_seq", 1) + 1
        st.session_state["_proj_sync_seq"] = seq_p
        _cg_auth_storage_comp(
            op="set_proj" if (op_proj[0] == "set_proj" and op_proj[1]) else "clear_proj",
            rt="",
            sid="",
            proj=str(op_proj[1] or ""),
            seq=seq_p,
            key="cg_proj_sync_writer",
        )

    op = st.session_state.pop("_cookie_sync_op", None)
    if not op:
        return
    acao = op[0]
    valor = op[1] if len(op) > 1 else ""
    sid = op[2] if len(op) > 2 else ""
    seq = st.session_state.get("_auth_sync_seq", 1) + 1
    st.session_state["_auth_sync_seq"] = seq

    if _cg_auth_storage_comp is not None:
        _cg_auth_storage_comp(
            op="set" if (acao == "set" and valor) else "clear",
            rt=str(valor or ""),
            sid=str(sid or ""),
            seq=seq,
            key="cg_auth_sync_writer",
        )
        return

    val_json = json.dumps(str(valor or ""))
    nome_json = json.dumps(COOKIE_AUTH_NAME)
    if acao == "set" and valor:
        js = f"""
        <script>
        (function() {{
            var nome = {nome_json};
            var val = encodeURIComponent({val_json});
            var sec = (window.location.protocol === "https:") ? "; Secure" : "";
            var c = nome + "=" + val + "; max-age=2592000; path=/; SameSite=Lax" + sec;
            try {{ document.cookie = c; }} catch(e) {{}}
            try {{ window.parent.document.cookie = c; }} catch(e) {{}}
        }})();
        </script>
        """
    else:
        js = f"""
        <script>
        (function() {{
            var nome = {nome_json};
            var sec = (window.location.protocol === "https:") ? "; Secure" : "";
            var c = nome + "=; max-age=0; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/; SameSite=Lax" + sec;
            try {{ document.cookie = c; }} catch(e) {{}}
            try {{ window.parent.document.cookie = c; }} catch(e) {{}}
        }})();
        </script>
        """
    components.html(js, height=0)


def _erro_token_invalido(exc: Exception) -> bool:
    msg = str(exc).lower()
    return any(
        termo in msg
        for termo in (
            "invalid",
            "expired",
            "already used",
            "not found",
            "revoked",
            "refresh token",
            "bad_jwt",
            "400",
            "401",
        )
    )


def restaurar_sessao_persistente() -> bool:
    """Restaura sessão por cookie ou localStorage. Retorna True se aguarda resposta do browser."""
    if st.session_state.get("auth_user") or st.session_state.get("_just_logged_out"):
        return False

    url, key, _ = ler_secrets_supabase()
    if not url or not key or not SUPABASE_DISPONIVEL:
        return False

    rt_cookie = ler_cookie_auth()
    if rt_cookie:
        try:
            client = criar_cliente_supabase_sessao(url, key)
            resp = client.auth.refresh_session(rt_cookie)
            sess = getattr(resp, "session", None)
            usr = getattr(resp, "user", None) or (getattr(sess, "user", None) if sess else None)
            if sess and usr:
                registrar_sessao_ativa(usr, sess, client, recarregar_projetos=True)
                return False
        except Exception:
            pass

    if st.session_state.get("_ls_auth_checked") or _cg_auth_storage_comp is None:
        return False

    res_ls = _cg_auth_storage_comp(op="read", rt="", sid="", seq=1, key="cg_auth_read_bridge")
    if res_ls is None:
        col_e, col_c, col_d = st.columns([1, 1.5, 1])
        with col_c:
            st.markdown(
                '<div class="cg-header-card" style="text-align:center;">'
                '<h2 style="margin:0; font-size:1.35rem;">📊 Estúdio de Gráficos IA</h2>'
                '<p style="color:#94A3B8; margin-top:8px; margin-bottom:0;">🔄 Restaurando sua sessão...</p>'
                '</div>',
                unsafe_allow_html=True,
            )
            if st.button("Ir para tela de login", use_container_width=True, key="btn_pular_restore_ls"):
                st.session_state["_ls_auth_checked"] = True
                st.rerun()
        return True

    st.session_state["_ls_auth_checked"] = True
    if isinstance(res_ls, dict) and res_ls.get("proj"):
        st.session_state["_ls_last_proj_id"] = str(res_ls.get("proj") or "").strip()
    if not isinstance(res_ls, dict) or not res_ls.get("found"):
        return False

    rt_ls = str(res_ls.get("rt") or "").strip()
    sid_ls = str(res_ls.get("sid") or "").strip()

    infra = obter_infra_supabase()
    sessions_store = infra.get("sessions_store") or {}
    reg_mem = sessions_store.get(sid_ls) if sid_ls else None
    if reg_mem and reg_mem.get("access_token") and reg_mem.get("refresh_token"):
        exp_at = float(reg_mem.get("expires_at") or 0)
        if exp_at - time.time() > 180:
            client = criar_cliente_supabase_sessao(
                url,
                key,
                access_token=reg_mem["access_token"],
                refresh_token=reg_mem["refresh_token"],
            )
            st.session_state["auth_user"] = {
                "id": reg_mem["id"],
                "email": reg_mem["email"],
                "access_token": reg_mem["access_token"],
                "refresh_token": reg_mem["refresh_token"],
                "expires_at": exp_at,
                "auth_sid": sid_ls,
                "modo_local": False,
            }
            st.session_state["_sb_session_client"] = client
            st.session_state["projetos_carregados_flag"] = False
            st.session_state["_just_logged_out"] = False
            return False
        rt_ls = str(reg_mem.get("refresh_token") or rt_ls)

    if rt_ls:
        try:
            client = criar_cliente_supabase_sessao(url, key)
            resp = client.auth.refresh_session(rt_ls)
            sess = getattr(resp, "session", None)
            usr = getattr(resp, "user", None) or (getattr(sess, "user", None) if sess else None)
            if sess and usr:
                registrar_sessao_ativa(usr, sess, client, auth_sid=sid_ls or None, recarregar_projetos=True)
                return False
            st.session_state["_cookie_sync_op"] = ("clear", "", "")
        except Exception as exc:
            if _erro_token_invalido(exc):
                st.session_state["_cookie_sync_op"] = ("clear", "", "")
                st.session_state["auth_flash_error"] = "Sua sessão expirou. Faça login novamente."
            else:
                st.session_state["auth_flash_error"] = f"Não foi possível reconectar agora ({exc}). Atualize a página."
    return False


def limpar_pkce_expirado(pkce_store: Dict[str, Any]) -> None:
    agora = time.time()
    expirados = [k for k, v in pkce_store.items() if agora - v[1] > 3600]
    for k in expirados:
        pkce_store.pop(k, None)


def _jwt_exp_ts(token: Optional[str]) -> float:
    """Extrai o timestamp `exp` diretamente do payload JWT (sem dependências extras)."""
    if not token or not isinstance(token, str):
        return 0.0
    try:
        import base64

        partes = token.split(".")
        if len(partes) < 2:
            return 0.0
        payload_b64 = partes[1]
        payload_b64 += "=" * (-len(payload_b64) % 4)
        payload = json.loads(base64.urlsafe_b64decode(payload_b64.encode("ascii")).decode("utf-8"))
        return float(payload.get("exp") or 0)
    except Exception:
        return 0.0


def _eh_erro_jwt_expirado(exc: Exception) -> bool:
    msg = str(exc).lower()
    return any(
        termo in msg
        for termo in (
            "pgrst303",
            "pgrst301",
            "jwt expired",
            "token is expired",
            "invalid jwt",
            "bad_jwt",
            "expired",
            "unauthorized",
        )
    )


def obter_cliente_autenticado(forcar_refresh: bool = False) -> Optional[Any]:
    st.session_state["_ultimo_refresh_ok"] = False
    url, key, _ = ler_secrets_supabase()
    if not url or not key or not SUPABASE_DISPONIVEL:
        return None
    auth_info = st.session_state.get("auth_user")
    if not auth_info or auth_info.get("modo_local"):
        return None

    agora = time.time()
    sid = str(auth_info.get("auth_sid") or "")
    client = st.session_state.get("_sb_session_client")
    access_token = auth_info.get("access_token")
    refresh_token = auth_info.get("refresh_token")
    exp_at = max(float(auth_info.get("expires_at") or 0), _jwt_exp_ts(access_token))

    # Se outra aba/execução já rotacionou a sessão no sessions_store, aproveita o token mais novo.
    infra = obter_infra_supabase()
    reg_mem = (infra.get("sessions_store") or {}).get(sid) if sid else None
    if reg_mem and reg_mem.get("access_token"):
        mem_tok = reg_mem.get("access_token")
        mem_rt = reg_mem.get("refresh_token")
        mem_exp = max(float(reg_mem.get("expires_at") or 0), _jwt_exp_ts(mem_tok))
        if mem_exp - agora > 180 and (not forcar_refresh or mem_tok != access_token):
            if mem_tok != access_token or client is None:
                client = criar_cliente_supabase_sessao(
                    url, key, access_token=mem_tok, refresh_token=mem_rt
                )
                st.session_state["_sb_session_client"] = client
            st.session_state["auth_user"] = {
                **auth_info,
                "access_token": mem_tok,
                "refresh_token": mem_rt or refresh_token,
                "expires_at": mem_exp,
            }
            if mem_tok != access_token:
                st.session_state["_ultimo_refresh_ok"] = True
            access_token = mem_tok
            refresh_token = mem_rt or refresh_token
            exp_at = mem_exp
            if client is not None:
                try:
                    client.postgrest.auth(access_token)
                except Exception:
                    pass
                return client

    if client is None:
        client = criar_cliente_supabase_sessao(
            url, key, access_token=access_token, refresh_token=refresh_token
        )
        st.session_state["_sb_session_client"] = client

    # Verifica se o cliente interno do supabase-py já fez auto-refresh do token.
    sess_interna = None
    if client is not None:
        try:
            sess_interna = client.auth.get_session()
        except Exception:
            sess_interna = None
    if sess_interna and getattr(sess_interna, "access_token", None):
        int_tok = sess_interna.access_token
        int_rt = getattr(sess_interna, "refresh_token", None)
        int_usr = getattr(sess_interna, "user", None)
        int_exp = max(float(getattr(sess_interna, "expires_at", 0) or 0), _jwt_exp_ts(int_tok))
        if int_exp - agora > 180 and int_tok != access_token and int_rt:
            if int_usr is not None:
                registrar_sessao_ativa(int_usr, sess_interna, client, auth_sid=sid or None)
            else:
                st.session_state["auth_user"] = {
                    **auth_info,
                    "access_token": int_tok,
                    "refresh_token": int_rt,
                    "expires_at": int_exp,
                }
                if sid:
                    infra.setdefault("sessions_store", {})[sid] = {
                        "id": auth_info.get("id"),
                        "email": auth_info.get("email"),
                        "access_token": int_tok,
                        "refresh_token": int_rt,
                        "expires_at": int_exp,
                        "updated_at": agora,
                    }
            access_token = int_tok
            refresh_token = int_rt
            exp_at = int_exp
            st.session_state["_ultimo_refresh_ok"] = True
            try:
                client.postgrest.auth(access_token)
            except Exception:
                pass
            return client

    precisa_refresh = forcar_refresh or (not access_token) or (exp_at <= 0) or ((exp_at - agora) < 180)
    if precisa_refresh:
        candidatos_rt: List[str] = []
        vistos_rt = set()
        for rt_item in (
            reg_mem.get("refresh_token") if reg_mem else None,
            refresh_token,
            getattr(sess_interna, "refresh_token", None) if sess_interna else None,
            ler_cookie_auth(),
        ):
            rt_str = str(rt_item or "").strip()
            if rt_str and rt_str not in vistos_rt:
                vistos_rt.add(rt_str)
                candidatos_rt.append(rt_str)

        ultimo_erro: Optional[Exception] = None
        for rt_try in candidatos_rt:
            try:
                client_refresh = criar_cliente_supabase_sessao(url, key)
                resp = client_refresh.auth.refresh_session(rt_try)
                sess = getattr(resp, "session", None)
                usr = getattr(resp, "user", None) or (getattr(sess, "user", None) if sess else None)
                if sess and usr and getattr(sess, "access_token", None):
                    registrar_sessao_ativa(usr, sess, client_refresh, auth_sid=sid or None)
                    st.session_state["_ultimo_refresh_ok"] = True
                    st.session_state.pop("_ultimo_erro_refresh_jwt", None)
                    return client_refresh
            except Exception as exc:
                ultimo_erro = exc
        if ultimo_erro is not None:
            st.session_state["_ultimo_erro_refresh_jwt"] = str(ultimo_erro)

    if access_token and client is not None:
        try:
            client.postgrest.auth(access_token)
        except Exception:
            pass
    return client


def processar_retorno_oauth() -> None:
    """Trata o retorno ?code=...&sid=... do Google SSO via PKCE."""
    url, key, _ = ler_secrets_supabase()
    if not url or not key or not SUPABASE_DISPONIVEL:
        return

    qp = st.query_params
    erro_oauth = qp.get("error_description") or qp.get("error")
    if erro_oauth:
        st.session_state["auth_flash_error"] = f"Falha no login Google: {erro_oauth}"
        st.query_params.clear()
        return

    code = qp.get("code")
    if not code or st.session_state.get("auth_user"):
        return

    sid = qp.get("sid")
    infra = obter_infra_supabase()
    pkce_store = infra["pkce_store"]
    limpar_pkce_expirado(pkce_store)

    storage_salvo = {}
    if sid and sid in pkce_store:
        storage_salvo = pkce_store.pop(sid)[0]

    try:
        client = criar_cliente_supabase_sessao(url, key, storage_dict=storage_salvo)
        code_verifier = None
        for k_s, v_s in storage_salvo.items():
            if "code-verifier" in k_s:
                code_verifier = v_s
                break

        if not code_verifier:
            st.session_state.pop("oauth_google_url_cache", None)
            st.session_state["auth_flash_error"] = (
                "A sessão de login do Google expirou ou o servidor reiniciou. "
                "Clique novamente em 'Entrar com Google (SSO)'."
            )
            st.query_params.clear()
            return

        payload_troca: Dict[str, Any] = {
            "auth_code": str(code),
            "code_verifier": code_verifier,
        }

        resp = client.auth.exchange_code_for_session(payload_troca)
        sess = getattr(resp, "session", None)
        usr = getattr(resp, "user", None) or (getattr(sess, "user", None) if sess else None)

        if sess and usr:
            registrar_sessao_ativa(usr, sess, client, recarregar_projetos=True)
            st.query_params.clear()
            st.rerun()
        else:
            st.session_state["auth_flash_error"] = "Não foi possível concluir a sessão OAuth com o Google."
            st.query_params.clear()
    except Exception as exc:
        st.session_state["auth_flash_error"] = f"Erro ao validar retorno do Google SSO: {exc}"
        st.query_params.clear()


def gerar_url_google_sso(url: str, key: str, redirect_url: str) -> Optional[str]:
    try:
        infra = obter_infra_supabase()
        pkce_store = infra["pkce_store"]
        limpar_pkce_expirado(pkce_store)

        sid = uuid.uuid4().hex[:16]
        mem = MemoriaAuthStorage()
        opts = ClientOptions(
            flow_type="pkce",
            auto_refresh_token=False,
            persist_session=True,
            storage=mem,
        )
        client = create_client(url, key, options=opts)
        resp = client.auth.sign_in_with_oauth(
            {
                "provider": "google",
                "options": {
                    "redirect_to": f"{redirect_url}?sid={sid}",
                    "query_params": {"prompt": "select_account"},
                },
            }
        )
        oauth_url = getattr(resp, "url", None)
        if oauth_url:
            pkce_store[sid] = (dict(mem.data), time.time())
            return oauth_url
    except Exception:
        return None
    return None


def fazer_logout() -> None:
    auth_info = st.session_state.get("auth_user") or {}
    auth_sid = auth_info.get("auth_sid")
    if auth_sid:
        try:
            obter_infra_supabase().get("sessions_store", {}).pop(auth_sid, None)
        except Exception:
            pass

    client = st.session_state.get("_sb_session_client")
    if client:
        try:
            client.auth.sign_out()
        except Exception:
            pass
    for k in [
        "auth_user",
        "_sb_session_client",
        "lista_projetos",
        "projetos_carregados_flag",
        "projeto_atual_id",
        "oauth_google_url_cache",
        "_ls_last_proj_id",
        "_proj_auto_restored",
        "_ls_proj_checked",
    ]:
        st.session_state.pop(k, None)
    try:
        st.query_params.pop("proj", None)
    except Exception:
        pass
    st.session_state["_just_logged_out"] = True
    st.session_state["_ls_auth_checked"] = True
    st.session_state["_cookie_sync_op"] = ("clear", "", "")
    st.rerun()


# ==============================================================================
# 3. PERSISTÊNCIA EM BANCO DE DADOS (ISOLADA POR USUÁRIO / RLS)
# ==============================================================================
def definir_projeto_ativo_persistente(proj_id: Optional[str]) -> None:
    if proj_id:
        pid = str(proj_id).strip()
        st.session_state["projeto_atual_id"] = pid
        st.session_state["_ls_last_proj_id"] = pid
        st.session_state["_proj_sync_op"] = ("set_proj", pid)
        try:
            st.query_params["proj"] = pid
        except Exception:
            pass
    else:
        st.session_state["projeto_atual_id"] = None
        st.session_state["_ls_last_proj_id"] = ""
        st.session_state["_proj_sync_op"] = ("clear_proj", "")
        try:
            st.query_params.pop("proj", None)
        except Exception:
            pass


def restaurar_projeto_ao_recarregar() -> bool:
    """Reabre automaticamente o projeto ativo após F5 / atualização da página."""
    if st.session_state.get("estudio_atual") or st.session_state.get("_proj_auto_restored"):
        return False
    auth_u = st.session_state.get("auth_user") or {}
    if not auth_u or auth_u.get("modo_local"):
        st.session_state["_proj_auto_restored"] = True
        return False

    proj_alvo = ""
    try:
        proj_alvo = str(st.query_params.get("proj") or "").strip()
    except Exception:
        pass

    if not proj_alvo:
        proj_alvo = str(st.session_state.get("_ls_last_proj_id") or "").strip()

    if not proj_alvo and _cg_auth_storage_comp is not None and not st.session_state.get("_ls_proj_checked"):
        res_p = _cg_auth_storage_comp(op="read", rt="", sid="", seq=2, key="cg_proj_read_bridge")
        if res_p is None:
            st.info("🔄 Restaurando último projeto ativo...")
            return True
        st.session_state["_ls_proj_checked"] = True
        if isinstance(res_p, dict) and res_p.get("proj"):
            proj_alvo = str(res_p.get("proj") or "").strip()

    st.session_state["_proj_auto_restored"] = True
    if proj_alvo:
        ok, _ = carregar_projeto_supabase(proj_alvo)
        if not ok:
            definir_projeto_ativo_persistente(None)
    return False


def carregar_lista_projetos_usuario(forcar: bool = False) -> List[Dict[str, Any]]:
    if not forcar and st.session_state.get("projetos_carregados_flag"):
        return st.session_state.get("lista_projetos", [])

    client = obter_cliente_autenticado()
    auth_user = st.session_state.get("auth_user") or {}
    if not client or auth_user.get("modo_local"):
        st.session_state["lista_projetos"] = []
        st.session_state["projetos_carregados_flag"] = True
        return []

    def _listar(cli: Any) -> List[Dict[str, Any]]:
        res = (
            cli.table("estudios_salvos")
            .select("id, titulo, data_referencia, updated_at, created_at")
            .eq("user_id", auth_user["id"])
            .order("updated_at", desc=True)
            .execute()
        )
        lista = res.data or []
        st.session_state["lista_projetos"] = lista
        st.session_state["projetos_carregados_flag"] = True
        return lista

    try:
        return _listar(client)
    except Exception as exc:
        if _eh_erro_jwt_expirado(exc):
            cli_novo = obter_cliente_autenticado(forcar_refresh=True)
            if cli_novo is not None and st.session_state.get("_ultimo_refresh_ok"):
                try:
                    return _listar(cli_novo)
                except Exception as exc2:
                    exc = exc2
        st.toast(f"Erro ao listar projetos: {exc}", icon="⚠️")
        return st.session_state.get("lista_projetos", [])


def salvar_projeto_supabase(titulo_custom: Optional[str] = None, criar_novo: bool = False) -> Tuple[bool, str]:
    client = obter_cliente_autenticado()
    auth_user = st.session_state.get("auth_user") or {}
    if not client or auth_user.get("modo_local"):
        return False, "Conecte-se com uma conta Supabase configurada para salvar na nuvem."

    est = st.session_state.get("estudio_atual")
    if not est or not est.get("dados"):
        return False, "Não há dados carregados para salvar."

    titulo_final = (titulo_custom or est.get("titulo") or "Estúdio sem título").strip()
    est["titulo"] = titulo_final

    cfg_salvar = dict(st.session_state.get("config_grafico") or {})
    cfg_salvar["_estado_tabela"] = {
        "ordenacao": dict(st.session_state.get("ordenacao_atual") or {"coluna": "", "direcao": "desc"}),
        "filtros": dict(st.session_state.get("filtros_ativos_resumo") or {}),
    }

    payload = {
        "user_id": auth_user["id"],
        "titulo": titulo_final,
        "resumo_contexto": str(est.get("resumo_contexto") or ""),
        "data_referencia": str(est.get("data_referencia") or ""),
        "fontes": est.get("fontes") or [],
        "colunas": est.get("colunas") or [],
        "dados": est.get("dados") or [],
        "sugestoes": est.get("sugestoes") or {},
        "config_grafico": cfg_salvar,
    }

    proj_id = None if criar_novo else st.session_state.get("projeto_atual_id")
    def _executar_save(cli: Any) -> Tuple[bool, str]:
        if proj_id:
            res = (
                cli.table("estudios_salvos")
                .update(payload)
                .eq("id", proj_id)
                .eq("user_id", auth_user["id"])
                .execute()
            )
            if res.data:
                definir_projeto_ativo_persistente(proj_id)
                st.session_state["_projeto_alterado_nao_salvo"] = False
                carregar_lista_projetos_usuario(forcar=True)
                return True, f"Projeto '{titulo_final}' atualizado na nuvem!"
        res = cli.table("estudios_salvos").insert(payload).execute()
        if res.data:
            definir_projeto_ativo_persistente(res.data[0]["id"])
            st.session_state["_projeto_alterado_nao_salvo"] = False
            carregar_lista_projetos_usuario(forcar=True)
            return True, f"Projeto '{titulo_final}' salvo na sua conta!"
        return False, "Resposta vazia do Supabase ao salvar."

    try:
        return _executar_save(client)
    except Exception as exc:
        if _eh_erro_jwt_expirado(exc):
            cli_novo = obter_cliente_autenticado(forcar_refresh=True)
            if cli_novo is not None and st.session_state.get("_ultimo_refresh_ok"):
                try:
                    return _executar_save(cli_novo)
                except Exception as exc2:
                    exc = exc2
            if _eh_erro_jwt_expirado(exc):
                return (
                    False,
                    "Sua sessão expirou no Supabase (JWT expired) e não pôde ser renovada automaticamente. "
                    "Seus dados continuam seguros nesta tela — baixe o backup .json em 'Exportar Dados' "
                    "antes de recarregar a página, depois faça login novamente e importe o arquivo.",
                )
        return False, f"Erro ao salvar no Supabase: {exc}"


def carregar_projeto_supabase(proj_id: str) -> Tuple[bool, str]:
    client = obter_cliente_autenticado()
    auth_user = st.session_state.get("auth_user") or {}
    if not client or auth_user.get("modo_local"):
        return False, "Conta Supabase não conectada."
    def _buscar_proj(cli: Any) -> Any:
        return (
            cli.table("estudios_salvos")
            .select("*")
            .eq("id", proj_id)
            .eq("user_id", auth_user["id"])
            .limit(1)
            .execute()
        )

    try:
        try:
            res = _buscar_proj(client)
        except Exception as exc:
            if _eh_erro_jwt_expirado(exc):
                cli_novo = obter_cliente_autenticado(forcar_refresh=True)
                if cli_novo is not None and st.session_state.get("_ultimo_refresh_ok"):
                    res = _buscar_proj(cli_novo)
                else:
                    raise
            else:
                raise
        if not res.data:
            return False, "Projeto não encontrado."
        reg = res.data[0]
        salvar_snapshot_undo("Antes de carregar projeto salvo")
        aplicar_estrutura_estudio(
            {
                "titulo": reg.get("titulo", "Projeto Carregado"),
                "resumo_contexto": reg.get("resumo_contexto", ""),
                "data_referencia": reg.get("data_referencia", ""),
                "fontes": reg.get("fontes", []),
                "colunas": reg.get("colunas", []),
                "dados": reg.get("dados", []),
                "sugestoes": reg.get("sugestoes", {}),
            },
            config_grafico_override=reg.get("config_grafico") or None,
            limpar_changelog=True,
            incrementar_seq=True,
        )
        definir_projeto_ativo_persistente(reg["id"])
        st.session_state["_projeto_alterado_nao_salvo"] = False
        return True, f"Projeto '{reg.get('titulo')}' carregado!"
    except Exception as exc:
        return False, f"Erro ao carregar: {exc}"


def renomear_projeto_supabase(proj_id: str, novo_titulo: str) -> Tuple[bool, str]:
    client = obter_cliente_autenticado()
    auth_user = st.session_state.get("auth_user") or {}
    if not client or not novo_titulo.strip():
        return False, "Título inválido."
    try:
        try:
            client.table("estudios_salvos").update({"titulo": novo_titulo.strip()}).eq("id", proj_id).eq("user_id", auth_user["id"]).execute()
        except Exception as exc:
            if _eh_erro_jwt_expirado(exc):
                cli_novo = obter_cliente_autenticado(forcar_refresh=True)
                if cli_novo is not None and st.session_state.get("_ultimo_refresh_ok"):
                    cli_novo.table("estudios_salvos").update({"titulo": novo_titulo.strip()}).eq("id", proj_id).eq("user_id", auth_user["id"]).execute()
                else:
                    raise
            else:
                raise
        if st.session_state.get("projeto_atual_id") == proj_id and st.session_state.get("estudio_atual"):
            st.session_state["estudio_atual"]["titulo"] = novo_titulo.strip()
        carregar_lista_projetos_usuario(forcar=True)
        return True, "Projeto renomeado!"
    except Exception as exc:
        return False, f"Erro ao renomear: {exc}"


def excluir_projeto_supabase(proj_id: str) -> Tuple[bool, str]:
    client = obter_cliente_autenticado()
    auth_user = st.session_state.get("auth_user") or {}
    if not client:
        return False, "Conta Supabase não conectada."
    try:
        try:
            client.table("estudios_salvos").delete().eq("id", proj_id).eq("user_id", auth_user["id"]).execute()
        except Exception as exc:
            if _eh_erro_jwt_expirado(exc):
                cli_novo = obter_cliente_autenticado(forcar_refresh=True)
                if cli_novo is not None and st.session_state.get("_ultimo_refresh_ok"):
                    cli_novo.table("estudios_salvos").delete().eq("id", proj_id).eq("user_id", auth_user["id"]).execute()
                else:
                    raise
            else:
                raise
        if st.session_state.get("projeto_atual_id") == proj_id:
            definir_projeto_ativo_persistente(None)
        carregar_lista_projetos_usuario(forcar=True)
        return True, "Projeto excluído."
    except Exception as exc:
        return False, f"Erro ao excluir: {exc}"


# ==============================================================================
# 4. AUTO-REPARO DE JSON, NORMALIZAÇÃO DE SCHEMA E HISTÓRICO (UNDO / CHANGELOG)
# ==============================================================================
def _remover_comentarios_fora_strings(texto: str) -> str:
    out = []
    i = 0
    n = len(texto)
    em_str = False
    escapado = False
    while i < n:
        ch = texto[i]
        if em_str:
            out.append(ch)
            if escapado:
                escapado = False
            elif ch == "\\":
                escapado = True
            elif ch == '"':
                em_str = False
            i += 1
        else:
            if ch == '"':
                em_str = True
                out.append(ch)
                i += 1
            elif ch == "/" and i + 1 < n and texto[i + 1] == "/":
                i += 2
                while i < n and texto[i] != "\n":
                    i += 1
            elif ch == "/" and i + 1 < n and texto[i + 1] == "*":
                i += 2
                while i + 1 < n and not (texto[i] == "*" and texto[i + 1] == "/"):
                    i += 1
                i += 2
            else:
                out.append(ch)
                i += 1
    return "".join(out)


def _fechar_json_truncado(texto: str) -> str:
    pilha: List[str] = []
    em_str = False
    escapado = False
    for ch in texto:
        if em_str:
            if escapado:
                escapado = False
            elif ch == "\\":
                escapado = True
            elif ch == '"':
                em_str = False
        else:
            if ch == '"':
                em_str = True
            elif ch == "{":
                pilha.append("}")
            elif ch == "[":
                pilha.append("]")
            elif ch in ("}", "]") and pilha and pilha[-1] == ch:
                pilha.pop()
    res = texto.rstrip()
    if em_str:
        res += '"'
    res = re.sub(r",\s*$", "", res)
    if pilha:
        res += "".join(reversed(pilha))
    return res


def reparar_e_parsear_json(texto_bruto: str) -> Tuple[Optional[Any], Optional[str]]:
    if not texto_bruto or not isinstance(texto_bruto, str):
        return None, "Texto vazio."

    txt = texto_bruto.strip()
    m_fence = re.search(r"```(?:json)?\s*([\s\S]*?)(?:```|$)", txt, re.IGNORECASE)
    if m_fence and ("{" in m_fence.group(1) or "[" in m_fence.group(1)):
        txt = m_fence.group(1).strip()

    idx_obj = txt.find("{")
    idx_arr = txt.find("[")
    if idx_obj == -1 and idx_arr == -1:
        return None, "Nenhum bloco JSON ({...} ou [...]) encontrado."
    if idx_obj != -1 and (idx_arr == -1 or idx_obj < idx_arr):
        txt = txt[idx_obj:]
        ultimo_fecha = txt.rfind("}")
    else:
        txt = txt[idx_arr:]
        ultimo_fecha = txt.rfind("]")

    if ultimo_fecha > 0:
        cand_cortado = txt[: ultimo_fecha + 1]
    else:
        cand_cortado = txt

    for tentativa_txt in (cand_cortado, txt):
        limpo = _remover_comentarios_fora_strings(tentativa_txt)
        limpo = re.sub(r"\b(?:NaN|-?Infinity|undefined)\b", "null", limpo)
        limpo = re.sub(r",(\s*[}\]])", r"\1", limpo)
        try:
            return json.loads(limpo), None
        except json.JSONDecodeError:
            reparado = _fechar_json_truncado(limpo)
            reparado = re.sub(r",(\s*[}\]])", r"\1", reparado)
            try:
                return json.loads(reparado), None
            except json.JSONDecodeError:
                pass

    return None, "Não foi possível reparar o JSON automaticamente. Verifique a estrutura retornada pela IA."


def _inferir_tipo_coluna(valores: List[Any]) -> str:
    nao_nulos = [v for v in valores if v is not None and str(v).strip() != ""]
    if not nao_nulos:
        return "text"
    if all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in nao_nulos):
        return "number"
    qtd_num = 0
    for v in nao_nulos:
        try:
            float(str(v).replace(",", "."))
            qtd_num += 1
        except Exception:
            pass
    if qtd_num == len(nao_nulos):
        return "number"
    return "text"


def normalizar_payload_estudio(obj: Any) -> Dict[str, Any]:
    """Aceita o schema completo ou uma lista simples de objetos e normaliza."""
    if isinstance(obj, list):
        dados = [r for r in obj if isinstance(r, dict)]
        chaves = []
        for r in dados:
            for k in r.keys():
                if k not in chaves:
                    chaves.append(k)
        colunas = []
        for k in chaves:
            vals = [r.get(k) for r in dados]
            colunas.append(
                {
                    "key": k,
                    "label": k.replace("_", " ").title(),
                    "type": _inferir_tipo_coluna(vals),
                    "unidade": "",
                    "direcao_ideal": "maior",
                    "fonte": "",
                }
            )
        return {
            "titulo": "Estúdio de Dados Personalizado",
            "resumo_contexto": "Dados importados para análise interativa.",
            "data_referencia": datetime.now().strftime("%Y-%m-%d"),
            "fontes": [],
            "colunas": colunas,
            "dados": dados,
            "sugestoes": {},
        }

    if not isinstance(obj, dict):
        raise ValueError("O JSON deve ser um objeto ou uma lista de registros.")

    # Aceita também o formato de backup completo {"estudio": {...}, "config_grafico": {...}}
    if isinstance(obj.get("estudio"), dict) and "dados" not in obj and "data" not in obj:
        obj = obj["estudio"]

    dados_raw = obj.get("dados")
    if dados_raw is None and isinstance(obj.get("data"), list):
        dados_raw = obj.get("data")
    if not isinstance(dados_raw, list):
        dados_raw = []
    dados = [dict(r) for r in dados_raw if isinstance(r, dict)]

    colunas_raw = obj.get("colunas")
    colunas: List[Dict[str, Any]] = []
    chaves_vistas = set()

    if isinstance(colunas_raw, list) and colunas_raw:
        for c in colunas_raw:
            if isinstance(c, dict) and c.get("key"):
                k = str(c["key"]).strip()
                if k in chaves_vistas:
                    continue
                chaves_vistas.add(k)
                tipo = str(c.get("type") or "text").lower()
                if tipo not in ("text", "number", "currency", "percent", "date"):
                    tipo = "text"
                unid_c = str(c.get("unidade") or "").strip()
                if tipo == "currency" and not unid_c:
                    unid_c = "R$"
                colunas.append(
                    {
                        "key": k,
                        "label": str(c.get("label") or k),
                        "type": tipo,
                        "unidade": unid_c,
                        "direcao_ideal": str(c.get("direcao_ideal") or "neutro"),
                        "fonte": str(c.get("fonte") or "").strip(),
                    }
                )

    for r in dados:
        for k in r.keys():
            if k not in chaves_vistas:
                chaves_vistas.add(k)
                vals = [row.get(k) for row in dados]
                colunas.append(
                    {
                        "key": k,
                        "label": str(k).replace("_", " ").title(),
                        "type": _inferir_tipo_coluna(vals),
                        "unidade": "",
                        "direcao_ideal": "neutro",
                        "fonte": "",
                    }
                )

    for c in colunas:
        k = c["key"]
        if c["type"] in ("number", "currency", "percent"):
            for r in dados:
                v = r.get(k)
                if v is None or v == "":
                    r[k] = None
                elif isinstance(v, (int, float)) and not isinstance(v, bool):
                    if np.isnan(v) or np.isinf(v):
                        r[k] = None
                else:
                    s = str(v).strip().replace("%", "").replace("R$", "").replace("$", "").replace(" ", "")
                    if "," in s and "." in s:
                        if s.rfind(",") > s.rfind("."):
                            s = s.replace(".", "").replace(",", ".")
                        else:
                            s = s.replace(",", "")
                    elif "," in s:
                        s = s.replace(",", ".")
                    try:
                        r[k] = float(s)
                    except Exception:
                        r[k] = None

    fontes = obj.get("fontes")
    if isinstance(fontes, str):
        fontes = [fontes]
    elif not isinstance(fontes, list):
        fontes = []

    sugestoes = obj.get("sugestoes")
    if not isinstance(sugestoes, dict):
        sugestoes = {}

    return {
        "titulo": str(obj.get("titulo") or "Estúdio de Dados IA"),
        "resumo_contexto": str(obj.get("resumo_contexto") or ""),
        "data_referencia": str(obj.get("data_referencia") or ""),
        "fontes": [str(f) for f in fontes if f],
        "colunas": colunas,
        "dados": dados,
        "sugestoes": sugestoes,
    }


def identificar_chaves_identidade(colunas: List[Dict[str, Any]]) -> List[str]:
    keys_todas = [c.get("key") for c in colunas if c.get("key")]
    padroes_id = [
        r"\b(pais|country|estado|state|cidade|city|municipio|entidade|ticker|empresa|time|equipe)\b",
        r"\b(ano|year|data|date|periodo|period|mes|month|dia|day)\b",
        r"\b(id|codigo|code|sigla|iso3|uf)\b",
    ]
    chaves_id: List[str] = []
    for pat in padroes_id:
        for k in keys_todas:
            if k not in chaves_id and re.search(pat, k, re.IGNORECASE):
                chaves_id.append(k)
    return chaves_id if chaves_id else (keys_todas[:2] if len(keys_todas) >= 2 else keys_todas)


def mesclar_lote_estudio(estudio_base: Dict[str, Any], lote_obj: Any) -> Tuple[Dict[str, Any], int]:
    """Mescla ou anexa registros com suporte a atualização inteligente por chave composta (ex.: pais + ano)."""
    if isinstance(lote_obj, list):
        lote_obj = {"dados": lote_obj}
    if not isinstance(lote_obj, dict):
        lote_obj = {}
    if isinstance(lote_obj.get("estudio"), dict) and "dados" not in lote_obj and "data" not in lote_obj:
        lote_obj = lote_obj["estudio"]

    novos_raw = lote_obj.get("dados")
    if novos_raw is None and isinstance(lote_obj.get("data"), list):
        novos_raw = lote_obj.get("data")
    if not isinstance(novos_raw, list):
        novos_raw = []

    colunas_base = [dict(c) for c in (estudio_base.get("colunas") or []) if isinstance(c, dict)]
    mapa_cols_base = {c.get("key"): c for c in colunas_base if c.get("key")}
    for c_novo in (lote_obj.get("colunas") or []):
        if not isinstance(c_novo, dict) or not c_novo.get("key"):
            continue
        k_cn = c_novo.get("key")
        if k_cn not in mapa_cols_base:
            colunas_base.append(dict(c_novo))
            mapa_cols_base[k_cn] = colunas_base[-1]
        elif str(c_novo.get("fonte") or "").strip():
            mapa_cols_base[k_cn]["fonte"] = str(c_novo["fonte"]).strip()
    dados_atuais = [dict(r) for r in (estudio_base.get("dados") or []) if isinstance(r, dict)]
    lote_norm = normalizar_payload_estudio({
        "colunas": colunas_base,
        "dados": novos_raw,
    })
    novos_normalizados = [dict(r) for r in (lote_norm.get("dados") or []) if isinstance(r, dict)]

    chaves_id = identificar_chaves_identidade(colunas_base)

    def _sig_id(row: Dict[str, Any]) -> str:
        partes_sig: List[str] = []
        for k in chaves_id:
            s_val = str(row.get(k, "")).strip().lower()
            if re.fullmatch(r"\d+\.0+", s_val):
                s_val = s_val.split(".", 1)[0]
            partes_sig.append(s_val)
        return "|".join(partes_sig)

    indices_existentes: Dict[str, int] = {}
    for idx_row, r in enumerate(dados_atuais):
        s = _sig_id(r)
        if s and s != "|".join([""] * len(chaves_id)):
            indices_existentes[s] = idx_row

    adicionados_ou_atualizados = 0
    for r_novo in novos_normalizados:
        s_novo = _sig_id(r_novo)
        if s_novo in indices_existentes:
            idx_dest = indices_existentes[s_novo]
            reg_dest = dados_atuais[idx_dest]
            for k_v, val_v in r_novo.items():
                if val_v is not None and val_v != "":
                    reg_dest[k_v] = val_v
            adicionados_ou_atualizados += 1
        else:
            dados_atuais.append(r_novo)
            if s_novo:
                indices_existentes[s_novo] = len(dados_atuais) - 1
            adicionados_ou_atualizados += 1

    combinado = dict(estudio_base)
    combinado["colunas"] = colunas_base
    combinado["dados"] = dados_atuais
    fontes_base = list(estudio_base.get("fontes") or [])
    novas_fontes = lote_obj.get("fontes")
    if isinstance(novas_fontes, list):
        for f_n in novas_fontes:
            if f_n and str(f_n) not in fontes_base:
                fontes_base.append(str(f_n))
    combinado["fontes"] = fontes_base
    return normalizar_payload_estudio(combinado), adicionados_ou_atualizados


MOEDAS_SUPORTE: List[Tuple[str, str, str]] = [
    ("R$", "BRL", "Real Brasileiro (R$)"),
    ("US$", "USD", "Dólar Americano (US$)"),
    ("€", "EUR", "Euro (€)"),
    ("£", "GBP", "Libra Esterlina (£)"),
    ("¥", "JPY", "Iene Japonês (¥)"),
    ("CN¥", "CNY", "Yuan Chinês (CN¥)"),
    ("CHF", "CHF", "Franco Suíço (CHF)"),
    ("CA$", "CAD", "Dólar Canadense (CA$)"),
    ("AU$", "AUD", "Dólar Australiano (AU$)"),
    ("ARS$", "ARS", "Peso Argentino (ARS$)"),
]
_MAPA_SYM_PARA_ISO = {sym: iso for sym, iso, _ in MOEDAS_SUPORTE}
_MAPA_SYM_PARA_ISO.update({"$": "USD", "USD": "USD", "BRL": "BRL", "EUR": "EUR", "GBP": "GBP", "JPY": "JPY", "CNY": "CNY"})
_TAXAS_USD_FALLBACK = {
    "USD": 1.0,
    "BRL": 5.50,
    "EUR": 0.92,
    "GBP": 0.79,
    "JPY": 152.0,
    "CNY": 7.25,
    "CHF": 0.88,
    "CAD": 1.40,
    "AUD": 1.55,
    "ARS": 1020.0,
}


def extrair_moeda_e_sufixo(unidade: str) -> Tuple[str, str]:
    u = str(unidade or "").strip()
    if not u:
        return "R$", ""
    for sym, iso, _ in sorted(MOEDAS_SUPORTE, key=lambda x: len(x[0]), reverse=True):
        if u.upper().startswith(sym.upper()):
            return sym, u[len(sym):].strip()
        if u.upper().startswith(iso):
            return sym, u[len(iso):].strip()
    if u.startswith("$"):
        return "US$", u[1:].strip()
    return "R$", u


ESCALAS_UNIDADE: List[Tuple[str, str, float]] = [
    ("(Manter escala)", "__KEEP__", 0.0),
    ("Automático (tri, bi, mi, mil por valor)", "", 1.0),
    ("Mil (mil)", "mil", 1e3),
    ("Milhão (mi)", "mi", 1e6),
    ("Bilhão (bi)", "bi", 1e9),
    ("Trilhão (tri)", "tri", 1e12),
    ("Quadrilhão (quad)", "quad", 1e15),
]


def extrair_escala_numerica(sufixo: str) -> Tuple[str, float]:
    s = str(sufixo or "").strip().lower()
    if not s:
        return "", 1.0
    if re.search(r"\bquad(?:rilh[oõ]es|rilh[aã]o)?\b", s):
        return "quad", 1e15
    if re.search(r"\b(?:tri(?:lh[oõ]es|lh[aã]o)?|t)\b", s):
        return "tri", 1e12
    if re.search(r"\b(?:bi(?:lh[oõ]es|lh[aã]o)?|bn?|bil)\b", s):
        return "bi", 1e9
    if re.search(r"\b(?:mi(?:lh[oõ]es|lh[aã]o)?|mn?|milh)\b", s):
        return "mi", 1e6
    if re.search(r"\b(?:mil|k)\b", s):
        return "mil", 1e3
    return "", 1.0


def montar_unidade_moeda(moeda_sym: str, sufixo: str = "") -> str:
    s = str(sufixo or "").strip()
    return f"{moeda_sym} {s}".strip() if s else moeda_sym


@st.cache_data(ttl=3600, show_spinner=False)
def obter_taxa_cambio_aprox(moeda_orig: str, moeda_dest: str) -> float:
    iso_o = _MAPA_SYM_PARA_ISO.get(moeda_orig, "USD")
    iso_d = _MAPA_SYM_PARA_ISO.get(moeda_dest, "BRL")
    if iso_o == iso_d:
        return 1.0
    try:
        req = urllib.request.Request(
            f"https://open.er-api.com/v6/latest/{iso_o}",
            headers={"User-Agent": "Mozilla/5.0"},
        )
        with urllib.request.urlopen(req, timeout=2.5) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            rate = (data.get("rates") or {}).get(iso_d)
            if rate and float(rate) > 0:
                return round(float(rate), 4)
    except Exception:
        pass
    r_o = _TAXAS_USD_FALLBACK.get(iso_o, 1.0)
    r_d = _TAXAS_USD_FALLBACK.get(iso_d, 1.0)
    return round(r_d / r_o, 4) if r_o else 1.0


def _extrair_ano_linha(val: Any) -> Optional[int]:
    if val is None or isinstance(val, bool):
        return None
    if isinstance(val, (int, float)):
        try:
            iv = int(round(float(val)))
            if 1900 <= iv <= 2100 and abs(float(val) - iv) < 1e-6:
                return iv
        except Exception:
            return None
    m = re.search(r"\b(19\d{2}|20\d{2})\b", str(val).strip())
    return int(m.group(1)) if m else None


def detectar_coluna_ano(
    colunas: List[Dict[str, Any]],
    dados: List[Dict[str, Any]],
) -> Optional[str]:
    if not colunas or not dados:
        return None
    amostra = dados[: min(60, len(dados))]
    candidatas: List[Tuple[int, str]] = []
    for c in colunas:
        k = str(c.get("key") or "")
        lbl = str(c.get("label") or "")
        if not k:
            continue
        prior = 0
        if re.search(r"\b(ano|year)\b", f"{k} {lbl}", re.IGNORECASE):
            prior = 3
        elif c.get("type") == "date" or re.search(r"\b(data|date|periodo|period)\b", f"{k} {lbl}", re.IGNORECASE):
            prior = 2
        if prior == 0:
            continue
        validos = sum(1 for r in amostra if _extrair_ano_linha(r.get(k)) is not None)
        if validos >= max(1, int(len(amostra) * 0.7)):
            candidatas.append((prior, k))
    if not candidatas:
        return None
    candidatas.sort(key=lambda x: x[0], reverse=True)
    return candidatas[0][1]


@st.cache_data(ttl=21600, show_spinner=False)
def _buscar_ptax_usd_brl_anual(anos_ord: Tuple[int, ...]) -> Tuple[Dict[int, float], Dict[int, float]]:
    """Consulta a PTAX oficial (Banco Central / Olinda) e devolve (médias_anuais, fechamentos_anuais)."""
    if not anos_ord:
        return {}, {}
    ano_min = max(1985, int(anos_ord[0]))
    ano_max = min(datetime.now().year, int(anos_ord[-1]))
    if ano_min > ano_max:
        return {}, {}

    por_ano: Dict[int, List[Tuple[str, float]]] = {}
    jan_ini = ano_min
    while jan_ini <= ano_max:
        jan_fim = min(ano_max, jan_ini + 9)
        dt_i = f"01-01-{jan_ini}"
        dt_f = f"12-31-{jan_fim}"
        url = (
            "https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/"
            "CotacaoDolarPeriodo(dataInicial=@dataInicial,dataFinalCotacao=@dataFinalCotacao)"
            f"?@dataInicial='{dt_i}'&@dataFinalCotacao='{dt_f}'"
            "&$top=10000&$format=json&$select=cotacaoVenda,dataHoraCotacao"
        )
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "cria-grafico-streamlit/1.0"})
            with urllib.request.urlopen(req, timeout=6.0) as resp:
                if getattr(resp, "status", 200) == 200:
                    payload = json.loads(resp.read().decode("utf-8"))
                    for item in payload.get("value") or []:
                        dt_s = str(item.get("dataHoraCotacao") or "")
                        cot = item.get("cotacaoVenda")
                        if len(dt_s) >= 10 and cot is not None:
                            yr = int(dt_s[:4])
                            por_ano.setdefault(yr, []).append((dt_s[:10], float(cot)))
        except Exception:
            pass
        jan_ini = jan_fim + 1

    medias: Dict[int, float] = {}
    fechamentos: Dict[int, float] = {}
    for yr, lista in por_ano.items():
        if not lista:
            continue
        lista_ord = sorted(lista, key=lambda x: x[0])
        vals = [v for _, v in lista_ord if v > 0]
        if vals:
            medias[yr] = round(sum(vals) / len(vals), 4)
            fechamentos[yr] = round(vals[-1], 4)
    return medias, fechamentos


@st.cache_data(ttl=21600, show_spinner=False)
def _buscar_frankfurter_anual(
    iso_o: str,
    iso_d: str,
    anos_ord: Tuple[int, ...],
) -> Tuple[Dict[int, float], Dict[int, float]]:
    """Consulta séries diárias (Frankfurter / bancos centrais) e devolve (médias_anuais, fechamentos_anuais)."""
    if not anos_ord:
        return {}, {}
    ano_min = max(1999, int(anos_ord[0]))
    ano_max = min(datetime.now().year, int(anos_ord[-1]))
    if ano_min > ano_max:
        return {}, {}

    por_ano: Dict[int, List[Tuple[str, float]]] = {}
    url = f"https://api.frankfurter.dev/v1/{ano_min}-01-01..{ano_max}-12-31?base={iso_o}&symbols={iso_d}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "cria-grafico-streamlit/1.0"})
        with urllib.request.urlopen(req, timeout=6.0) as resp:
            if getattr(resp, "status", 200) == 200:
                payload = json.loads(resp.read().decode("utf-8"))
                rates = payload.get("rates") or {}
                for dt_s, obj_r in rates.items():
                    if len(dt_s) >= 10 and isinstance(obj_r, dict) and iso_d in obj_r:
                        val = float(obj_r[iso_d])
                        if val > 0:
                            por_ano.setdefault(int(dt_s[:4]), []).append((dt_s[:10], val))
    except Exception:
        pass

    medias: Dict[int, float] = {}
    fechamentos: Dict[int, float] = {}
    for yr, lista in por_ano.items():
        if not lista:
            continue
        lista_ord = sorted(lista, key=lambda x: x[0])
        vals = [v for _, v in lista_ord if v > 0]
        if vals:
            medias[yr] = round(sum(vals) / len(vals), 4)
            fechamentos[yr] = round(vals[-1], 4)
    return medias, fechamentos


def obter_taxas_cambio_historicas(
    moeda_orig: str,
    moeda_dest: str,
    anos: List[int],
    modo: str = "media_anual",
) -> Tuple[Dict[int, float], str]:
    """Retorna (mapa_ano_taxa, fonte_descricao) para conversão histórica ou atual."""
    anos_ord = tuple(sorted({int(a) for a in anos if 1900 <= int(a) <= 2100}))
    iso_o = _MAPA_SYM_PARA_ISO.get(moeda_orig, "USD")
    iso_d = _MAPA_SYM_PARA_ISO.get(moeda_dest, "BRL")
    if iso_o == iso_d:
        return ({a: 1.0 for a in anos_ord}, "mesma moeda")
    if modo == "atual" or not anos_ord:
        tx_at = obter_taxa_cambio_aprox(moeda_orig, moeda_dest)
        return ({a: tx_at for a in anos_ord}, f"cotação atual ({tx_at})")

    medias: Dict[int, float] = {}
    fechs: Dict[int, float] = {}
    fonte = ""
    if {iso_o, iso_d} == {"USD", "BRL"}:
        m_raw, f_raw = _buscar_ptax_usd_brl_anual(anos_ord)
        if m_raw or f_raw:
            inverter = (iso_o == "BRL" and iso_d == "USD")
            medias = {y: (round(1.0 / v, 6) if inverter else v) for y, v in m_raw.items() if v > 0}
            fechs = {y: (round(1.0 / v, 6) if inverter else v) for y, v in f_raw.items() if v > 0}
            fonte = "PTAX oficial (Banco Central do Brasil)"
    else:
        medias, fechs = _buscar_frankfurter_anual(iso_o, iso_d, anos_ord)
        if medias or fechs:
            fonte = "Frankfurter (bancos centrais)"

    base_mapa = fechs if modo == "fechamento_anual" else medias
    if not base_mapa:
        tx_fb = obter_taxa_cambio_aprox(moeda_orig, moeda_dest)
        return ({a: tx_fb for a in anos_ord}, f"cotação atual fallback ({tx_fb})")

    anos_disp = sorted(base_mapa.keys())
    mapa_final: Dict[int, float] = {}
    anos_fb = 0
    for a in anos_ord:
        if a in base_mapa:
            mapa_final[a] = base_mapa[a]
        else:
            # Usa o ano disponível mais próximo (prioriza anterior para anos futuros/corrente)
            ant = [y for y in anos_disp if y <= a]
            ref = ant[-1] if ant else anos_disp[0]
            mapa_final[a] = base_mapa[ref]
            anos_fb += 1

    suf_modo = "fechamento anual" if modo == "fechamento_anual" else "média anual"
    desc = f"{fonte} · {suf_modo}"
    if anos_fb > 0:
        desc += f" ({anos_fb} ano(s) por ano mais próximo)"
    return mapa_final, desc


def _sig_linha_backup_moeda(row: Dict[str, Any], chaves_id: List[str]) -> str:
    partes: List[str] = []
    for k in chaves_id:
        s_val = str(row.get(k, "")).strip().lower()
        if re.fullmatch(r"\d+\.0+", s_val):
            s_val = s_val.split(".", 1)[0]
        partes.append(s_val)
    return "|".join(partes)


def _obter_backup_moeda_col(est: Dict[str, Any], col_key: str) -> Optional[Dict[str, Any]]:
    bkp_all = (est.get("sugestoes") or {}).get("_backup_moeda_orig")
    if isinstance(bkp_all, dict) and isinstance(bkp_all.get(col_key), dict):
        return bkp_all[col_key]
    return None


def _garantir_backup_moeda_col(est: Dict[str, Any], col_key: str) -> Optional[Dict[str, Any]]:
    existente = _obter_backup_moeda_col(est, col_key)
    if existente is not None:
        return existente
    col_meta = next((c for c in (est.get("colunas") or []) if c.get("key") == col_key), None)
    if not col_meta:
        return None
    dados = est.get("dados") or []
    chaves_id = identificar_chaves_identidade(est.get("colunas") or [])
    valores_map: Optional[Dict[str, Any]] = None
    valores_lista: Optional[List[Any]] = None

    if chaves_id and dados:
        mapa_tmp: Dict[str, Any] = {}
        ok_unico = True
        for r in dados:
            if not isinstance(r, dict):
                ok_unico = False
                break
            sig = _sig_linha_backup_moeda(r, chaves_id)
            if not sig or sig == "|".join([""] * len(chaves_id)) or sig in mapa_tmp:
                ok_unico = False
                break
            mapa_tmp[sig] = r.get(col_key)
        if ok_unico:
            valores_map = mapa_tmp

    if valores_map is None:
        valores_lista = [r.get(col_key) if isinstance(r, dict) else None for r in dados]

    bkp_entry: Dict[str, Any] = {
        "unidade": str(col_meta.get("unidade") or ""),
        "label": str(col_meta.get("label") or col_key),
        "type": str(col_meta.get("type") or "currency"),
        "chaves_id": list(chaves_id),
        "valores_map": valores_map,
        "valores_lista": valores_lista,
    }
    sug = est.get("sugestoes")
    if not isinstance(sug, dict):
        sug = {}
        est["sugestoes"] = sug
    bkp_all = sug.get("_backup_moeda_orig")
    if not isinstance(bkp_all, dict):
        bkp_all = {}
        sug["_backup_moeda_orig"] = bkp_all
    bkp_all[col_key] = bkp_entry
    return bkp_entry


def _reaplicar_valores_backup_sem_remover(est: Dict[str, Any], col_key: str, bkp: Dict[str, Any]) -> None:
    for c in est.get("colunas") or []:
        if c.get("key") == col_key:
            c["unidade"] = str(bkp.get("unidade") or "")
            c["label"] = str(bkp.get("label") or c.get("label") or col_key)
            c["type"] = str(bkp.get("type") or c.get("type") or "currency")
            break
    dados = est.get("dados") or []
    v_map = bkp.get("valores_map")
    v_lst = bkp.get("valores_lista")
    chaves_id = bkp.get("chaves_id") or []
    if isinstance(v_map, dict) and chaves_id:
        for r in dados:
            if isinstance(r, dict):
                sig = _sig_linha_backup_moeda(r, chaves_id)
                if sig in v_map:
                    r[col_key] = v_map[sig]
    elif isinstance(v_lst, list):
        for idx_r, r in enumerate(dados):
            if idx_r < len(v_lst) and isinstance(r, dict):
                r[col_key] = v_lst[idx_r]


def restaurar_moeda_original_coluna(est: Dict[str, Any], col_key: str) -> Tuple[bool, str]:
    bkp = _obter_backup_moeda_col(est, col_key)
    if not bkp:
        return False, ""
    _reaplicar_valores_backup_sem_remover(est, col_key, bkp)
    unid_orig = str(bkp.get("unidade") or "")
    sug = est.get("sugestoes")
    if isinstance(sug, dict) and isinstance(sug.get("_backup_moeda_orig"), dict):
        sug["_backup_moeda_orig"].pop(col_key, None)
        if not sug["_backup_moeda_orig"]:
            sug.pop("_backup_moeda_orig", None)
    return True, unid_orig


def aplicar_troca_moeda_coluna(
    est: Dict[str, Any],
    col_key: str,
    nova_moeda: Optional[str] = None,
    sufixo_escala: Optional[str] = None,
    converter_valores: bool = False,
    taxa: float = 1.0,
    fator_escala: float = 1.0,
    modo_cambio: str = "atual",
    col_ano: Optional[str] = None,
    taxas_por_ano: Optional[Dict[int, float]] = None,
) -> bool:
    alterado = False
    for c in est.get("colunas") or []:
        if c.get("key") == col_key:
            tipo_at = c.get("type", "number")
            unid_ant = str(c.get("unidade") or "").strip()
            lbl = str(c.get("label") or "")

            if tipo_at == "currency" or nova_moeda:
                moeda_ant, suf_ant = extrair_moeda_e_sufixo(unid_ant)
                moeda_fin = nova_moeda if nova_moeda else moeda_ant
                suf_final = suf_ant if sufixo_escala is None else sufixo_escala
                c["type"] = "currency"
                c["unidade"] = montar_unidade_moeda(moeda_fin, suf_final)
                if moeda_ant and moeda_ant in lbl and moeda_ant != moeda_fin:
                    lbl = lbl.replace(moeda_ant, moeda_fin)
                elif "$" in lbl and moeda_fin not in lbl and moeda_ant == "US$":
                    lbl = lbl.replace("US$", moeda_fin).replace("$", moeda_fin)
                esc_ant_cod, _ = extrair_escala_numerica(suf_ant)
            else:
                suf_final = unid_ant if sufixo_escala is None else sufixo_escala
                c["unidade"] = suf_final
                esc_ant_cod, _ = extrair_escala_numerica(unid_ant)

            if sufixo_escala is not None and esc_ant_cod and esc_ant_cod != suf_final:
                if suf_final:
                    lbl = re.sub(rf"\b{re.escape(esc_ant_cod)}\b", suf_final, lbl, flags=re.IGNORECASE)
                else:
                    lbl = re.sub(rf"\s*\b{re.escape(esc_ant_cod)}\b", "", lbl, flags=re.IGNORECASE).strip()
            c["label"] = lbl
            alterado = True
            break

    fator_esc = float(fator_escala) if fator_escala else 1.0
    usa_hist = bool(
        alterado
        and converter_valores
        and modo_cambio in ("media_anual", "fechamento_anual")
        and col_ano
        and isinstance(taxas_por_ano, dict)
        and len(taxas_por_ano) > 0
    )
    if usa_hist:
        tx_padrao = float(taxa) if taxa else 1.0
        for r in est.get("dados") or []:
            v = r.get(col_key)
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                ano_r = _extrair_ano_linha(r.get(col_ano))
                tx_r = float(taxas_por_ano.get(ano_r, tx_padrao)) if ano_r is not None else tx_padrao
                r[col_key] = float(v) * tx_r * fator_esc
        return alterado

    fator_total = (float(taxa) if taxa else 1.0) * fator_esc
    if alterado and converter_valores and abs(fator_total - 1.0) > 1e-18:
        for r in est.get("dados") or []:
            v = r.get(col_key)
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                r[col_key] = float(v) * fator_total
    return alterado


def _norm_txt_filtro(val: Any) -> str:
    s = unicodedata.normalize("NFKD", str(val or "")).encode("ascii", "ignore").decode("ascii")
    return s.strip().lower()




def gerar_config_grafico_padrao(estudio: Dict[str, Any]) -> Dict[str, Any]:
    colunas = estudio.get("colunas") or []
    dados = estudio.get("dados") or []
    sug = (estudio.get("sugestoes") or {}).get("grafico_padrao") or {}

    keys_todas = [c["key"] for c in colunas]
    keys_texto = [c["key"] for c in colunas if c["type"] in ("text", "date")]
    keys_num = [c["key"] for c in colunas if c["type"] in ("number", "currency", "percent")]

    eixo_x = sug.get("eixo_x") if sug.get("eixo_x") in keys_todas else (keys_texto[0] if keys_texto else (keys_todas[0] if keys_todas else ""))

    paleta = ["#38BDF8", "#4ADE80", "#FBBF24", "#F472B6", "#A78BFA", "#FB7185", "#2DD4BF"]
    series_validas = []
    for idx, s in enumerate(sug.get("series") or []):
        if isinstance(s, dict) and s.get("coluna") in keys_todas:
            series_validas.append(
                {
                    "coluna": s["coluna"],
                    "tipo": s.get("tipo") or "Barras Verticais",
                    "eixo_y": s.get("eixo_y") if s.get("eixo_y") in ("Esquerdo", "Direito") else "Esquerdo",
                    "cor": s.get("cor") or paleta[idx % len(paleta)],
                    "colorir_por_sinal": bool(s.get("colorir_por_sinal", False)),
                }
            )

    if not series_validas and keys_num:
        for idx, k in enumerate(keys_num[:2]):
            series_validas.append(
                {
                    "coluna": k,
                    "tipo": "Barras Verticais" if idx == 0 else "Linhas",
                    "eixo_y": "Esquerdo",
                    "cor": paleta[idx % len(paleta)],
                    "colorir_por_sinal": False,
                }
            )
    elif not series_validas and keys_todas:
        series_validas.append(
            {
                "coluna": keys_todas[-1],
                "tipo": "Barras Verticais",
                "eixo_y": "Esquerdo",
                "cor": paleta[0],
                "colorir_por_sinal": False,
            }
        )

    top_n_sug = sug.get("top_n")
    try:
        top_n = max(0, int(top_n_sug)) if top_n_sug is not None else 0
    except Exception:
        top_n = 0

    ent_col = str(sug.get("entidade_coluna") or "")
    if ent_col not in keys_todas:
        ent_col = ""
    ent_val = str(sug.get("entidade_valor") or "")
    ent_vals_sug = sug.get("entidade_valores")
    if isinstance(ent_vals_sug, list):
        ent_valores = [str(v).strip() for v in ent_vals_sug if str(v).strip()]
    elif ent_val and ent_val != "(Todos)":
        ent_valores = [ent_val]
    else:
        ent_valores = []
    return {
        "titulo_grafico": sug.get("titulo_grafico") or estudio.get("titulo") or "Visualização Analítica",
        "subtitulo_grafico": str(sug.get("subtitulo") or ""),
        "eixo_x": eixo_x,
        "entidade_coluna": ent_col,
        "entidade_valor": ent_val,
        "entidade_valores": ent_valores,
        "series": series_validas,
        "escala": sug.get("escala") or "Bruto",
        "agregacao": sug.get("agregacao") or "Nenhum (bruto)",
        "ordenacao_grafico": "Ordem da tabela",
        "top_n": top_n,
        "mostrar_rotulos": False,
        "mostrar_media": False,
        "conectar_lacunas": True,
        "range_slider": False,
        "modo_rolagem_celular": False,
        "mostrar_todos_x": bool(sug.get("mostrar_todos_x")) if "mostrar_todos_x" in sug else True,
        "altura": 480,
        "largura": 0,
        "auto_dimensoes": False,
        "modo_expandido": False,
        "posicao_controles_exp": "Acima",
        "filtro_categorias": [],
    }


def inicializar_estado() -> None:
    defaults = {
        "estudio_atual": None,
        "config_grafico": {},
        "changelog_usuario": [],
        "historico_versoes": [],
        "bridge_seq": 1,
        "modo_edicao_tabela": False,
        "filtros_ativos_resumo": {},
        "ordenacao_atual": {"coluna": "", "direcao": "desc"},
        "projeto_atual_id": None,
        "lista_projetos": [],
        "projetos_carregados_flag": False,
        "mostrar_renomear_proj": False,
        "_tgl_ed_seq": 0,
        "_ed_session_seq": 1,
        "_confirmar_descarte_edicao": False,
        "_col_remover_confirmar": None,
        "_ed_painel_col_aberto": False,
        "_ed_painel_col_key": "",
        "_last_table_action_seq": "",
        "_ed_draft": None,
        "_projeto_alterado_nao_salvo": False,
        "_confirmar_novo_projeto": False,
        "ultimo_pedido_ia": "",
        "ultimo_tema_ia": "",
        "_paginacao_pendente": None,
        "_graf_wseq": 1,
        "_ia_imgs_alt": [],
        "_ia_imgs_novo": [],
        "_ia_img_reset_seq": 1,
        "_ia_expander_aberto": None,
        "modo_aplicacao_ia": "adicionar",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def _limpar_widgets_estado_estudio(apenas_grafico: bool = False) -> None:
    prefixos_graf = ("graf_", "ser_")
    prefixos_todos = (
        "graf_", "ser_", "flt_", "sel_ord_",
        "inp_nome_salvar_nuvem", "ren_col_", "moeda_",
    )
    prefixos = prefixos_graf if apenas_grafico else prefixos_todos
    for k in list(st.session_state.keys()):
        if k.startswith(prefixos):
            st.session_state.pop(k, None)


_EXP_PARAMS_IA = inspect.signature(st.expander).parameters
_SUPORTA_KEY_EXPANDER_IA = ("key" in _EXP_PARAMS_IA) and ("on_change" in _EXP_PARAMS_IA)


def _manter_expander_ia_aberto() -> None:
    st.session_state["_ia_expander_aberto"] = True
    if _SUPORTA_KEY_EXPANDER_IA:
        st.session_state["exp_ia_principal"] = True


def _definir_expander_ia(aberto: bool) -> None:
    st.session_state["_ia_expander_aberto"] = aberto
    if _SUPORTA_KEY_EXPANDER_IA:
        st.session_state["_sync_exp_ia_principal"] = aberto


_OPCOES_MODO_CARGA_IA = [
    "➕ Adicionar à tabela atual (Padrão)",
    "♻️ Substituir toda a tabela atual",
]


def _ao_mudar_modo_ia_alt() -> None:
    _manter_expander_ia_aberto()
    val_sel = str(st.session_state.get("rad_modo_ia_alt") or "")
    modo = "substituir" if val_sel.startswith("♻️") else "adicionar"
    st.session_state["modo_aplicacao_ia"] = modo
    st.session_state["_sync_rad_modo_ia_load"] = _OPCOES_MODO_CARGA_IA[1 if modo == "substituir" else 0]


def _ao_mudar_modo_ia_load() -> None:
    _manter_expander_ia_aberto()
    val_sel = str(st.session_state.get("rad_modo_ia_load") or "")
    modo = "substituir" if val_sel.startswith("♻️") else "adicionar"
    st.session_state["modo_aplicacao_ia"] = modo
    st.session_state["_sync_rad_modo_ia_alt"] = _OPCOES_MODO_CARGA_IA[1 if modo == "substituir" else 0]


def executar_novo_projeto_zero() -> None:
    salvar_snapshot_undo("Antes de iniciar novo projeto do zero")
    st.session_state["estudio_atual"] = None
    st.session_state["config_grafico"] = {}
    definir_projeto_ativo_persistente(None)
    st.session_state["_proj_auto_restored"] = True
    st.session_state["changelog_usuario"] = []
    st.session_state["filtros_ativos_resumo"] = {}
    st.session_state["ordenacao_atual"] = {"coluna": "", "direcao": "desc"}
    st.session_state["modo_edicao_tabela"] = False
    st.session_state["_confirmar_descarte_edicao"] = False
    st.session_state["_col_remover_confirmar"] = None
    st.session_state["_ed_painel_col_aberto"] = False
    st.session_state["_ed_draft"] = None
    st.session_state["_projeto_alterado_nao_salvo"] = False
    st.session_state["_confirmar_novo_projeto"] = False
    st.session_state["mostrar_renomear_proj"] = False
    st.session_state["ultimo_pedido_ia"] = ""
    st.session_state["ultimo_tema_ia"] = ""
    st.session_state["_paginacao_pendente"] = None
    st.session_state["_ia_imgs_alt"] = []
    st.session_state["_ia_imgs_novo"] = []
    st.session_state["_ia_img_reset_seq"] = st.session_state.get("_ia_img_reset_seq", 1) + 1
    st.session_state["modo_aplicacao_ia"] = "adicionar"
    st.session_state.pop("_sync_rad_modo_ia_alt", None)
    st.session_state.pop("_sync_rad_modo_ia_load", None)
    st.session_state.pop("rad_modo_ia_alt", None)
    st.session_state.pop("rad_modo_ia_load", None)
    st.session_state.pop("_df_filtrado_cache", None)
    st.session_state.pop("ta_estudio_json", None)
    _limpar_widgets_estado_estudio(apenas_grafico=False)
    _definir_expander_ia(True)
    st.session_state["bridge_seq"] = st.session_state.get("bridge_seq", 1) + 1
    st.session_state["_graf_wseq"] = st.session_state.get("_graf_wseq", 1) + 1


def registrar_changelog(acao: str) -> None:
    log = st.session_state.get("changelog_usuario", [])
    if not log or log[-1] != acao:
        log.append(acao)
    st.session_state["changelog_usuario"] = log[-30:]
    st.session_state["_projeto_alterado_nao_salvo"] = True


def salvar_snapshot_undo(descricao: str = "", config_override: Optional[Dict[str, Any]] = None) -> None:
    est = st.session_state.get("estudio_atual")
    if not est:
        return
    hist = st.session_state.get("historico_versoes", [])
    cfg_snap = config_override if config_override is not None else (st.session_state.get("config_grafico") or {})
    snap = {
        "desc": descricao or "Alteração",
        "estudio": json.loads(json.dumps(est)),
        "config_grafico": json.loads(json.dumps(cfg_snap)),
        "changelog": list(st.session_state.get("changelog_usuario") or []),
    }
    hist.append(snap)
    st.session_state["historico_versoes"] = hist[-15:]


def desfazer_ultima_acao() -> bool:
    hist = st.session_state.get("historico_versoes", [])
    if not hist:
        return False
    snap = hist.pop()
    st.session_state["historico_versoes"] = hist
    st.session_state["estudio_atual"] = snap["estudio"]
    st.session_state["config_grafico"] = snap["config_grafico"]
    st.session_state["changelog_usuario"] = snap["changelog"]
    st.session_state["_ed_draft"] = None
    st.session_state["_ed_session_seq"] = st.session_state.get("_ed_session_seq", 1) + 1
    _limpar_widgets_estado_estudio(apenas_grafico=False)
    st.session_state["bridge_seq"] = st.session_state.get("bridge_seq", 1) + 1
    st.session_state["_graf_wseq"] = st.session_state.get("_graf_wseq", 1) + 1
    return True


def aplicar_estrutura_estudio(
    estudio_norm: Dict[str, Any],
    config_grafico_override: Optional[Dict[str, Any]] = None,
    limpar_changelog: bool = True,
    incrementar_seq: bool = True,
) -> None:
    st.session_state["estudio_atual"] = estudio_norm
    cols_keys = [c["key"] for c in estudio_norm.get("colunas") or []]
    estado_tbl = None

    if config_grafico_override and isinstance(config_grafico_override, dict):
        cfg_copia = dict(config_grafico_override)
        estado_tbl = cfg_copia.pop("_estado_tabela", None)
        padrao = gerar_config_grafico_padrao(estudio_norm)
        for k_def, v_def in padrao.items():
            cfg_copia.setdefault(k_def, v_def)
        st.session_state["config_grafico"] = cfg_copia
    else:
        st.session_state["config_grafico"] = gerar_config_grafico_padrao(estudio_norm)

    if isinstance(estado_tbl, dict):
        ord_salva = estado_tbl.get("ordenacao") or {}
        col_ord_s = ord_salva.get("coluna") if ord_salva.get("coluna") in cols_keys else ""
        dir_ord_s = "asc" if str(ord_salva.get("direcao", "")).lower() == "asc" else "desc"
        st.session_state["ordenacao_atual"] = {"coluna": col_ord_s, "direcao": dir_ord_s}

        flt_salvo = estado_tbl.get("filtros") or {}
        st.session_state["filtros_ativos_resumo"] = flt_salvo if isinstance(flt_salvo, dict) else {}
    else:
        ord_sug = (estudio_norm.get("sugestoes") or {}).get("ordenacao_padrao") or {}
        col_ord = ord_sug.get("coluna") if ord_sug.get("coluna") in cols_keys else ""
        dir_ord = "asc" if str(ord_sug.get("direcao", "")).lower() == "asc" else "desc"
        st.session_state["ordenacao_atual"] = {"coluna": col_ord, "direcao": dir_ord}
        st.session_state["filtros_ativos_resumo"] = {}

    if limpar_changelog:
        st.session_state["changelog_usuario"] = []
    if incrementar_seq:
        _limpar_widgets_estado_estudio(apenas_grafico=False)
        _definir_expander_ia(False)
        st.session_state.pop("_df_filtrado_cache", None)
        st.session_state["bridge_seq"] = st.session_state.get("bridge_seq", 1) + 1
        st.session_state["_graf_wseq"] = st.session_state.get("_graf_wseq", 1) + 1


def limpar_referencias_quebradas() -> None:
    est = st.session_state.get("estudio_atual")
    if not est:
        return
    keys_validas = {c["key"] for c in est.get("colunas") or []}
    cfg = st.session_state.get("config_grafico") or {}
    if cfg.get("eixo_x") not in keys_validas:
        cfg["eixo_x"] = next(iter(keys_validas), "")
    series = [s for s in (cfg.get("series") or []) if s.get("coluna") in keys_validas]
    if not series and keys_validas:
        num_cols = [c["key"] for c in est["colunas"] if c["type"] in ("number", "currency", "percent")]
        col_fallback = num_cols[0] if num_cols else next(iter(keys_validas))
        series = [{"coluna": col_fallback, "tipo": "Barras Verticais", "eixo_y": "Esquerdo", "cor": "#38BDF8"}]
    cfg["series"] = series
    st.session_state["config_grafico"] = cfg

    ord_at = st.session_state.get("ordenacao_atual") or {}
    if ord_at.get("coluna") and ord_at["coluna"] not in keys_validas:
        st.session_state["ordenacao_atual"] = {"coluna": "", "direcao": "desc"}


# ==============================================================================
# 5. CONSTRUÇÃO DE PROMPTS E PONTE TAMPERMONKEY (COM ESTADO REAL + CHANGELOG)
# ==============================================================================
CONTRATO_SCHEMA_PROMPT = """
REGRAS DE FORMATO OBRIGATÓRIAS:
1. Retorne EXCLUSIVAMENTE um bloco JSON válido dentro de ```json ... ``` (sem texto explicativo fora do JSON).
2. Não use comentários // ou /* */, não use NaN/Infinity (use null), não deixe vírgulas sobrando no fim.
3. REGRA DE ENTREGA EM ETAPAS (OTIMIZADA PARA PESQUISA WEB SEM ESTOURO DE TOKENS):
   - Use chaves ("key") bem curtas (ex.: "pais", "ano", "res_prim", "res_nom", "juros", "juros_real") e nomes completos em "label". Compacte cada item de "dados" em 1 linha sem espaços extras e use null para indisponíveis.
   - Para pedidos simples (sem múltiplos países × dezenas de anos em busca web), retorne até ~120 registros de uma vez na Etapa 1 com "paginacao": { "etapa_atual": 1, "total_etapas_estimado": 1, "tem_mais": false }.
   - PROIBIDO RECUSAR OU ENVIAR AVISO DE LIMITAÇÃO: Mesmo que o pedido exija muitos países × muitos anos de série histórica, NUNCA devolva aviso de limitação e NUNCA pesquise 5+ países de 30 anos em uma única resposta (pois excesso de buscas Google Search na mesma rodada estoura o limite de tokens/tempo do modelo):
     * Em SÉRIES HISTÓRICAS com múltiplos países/entidades e pesquisa na web, divida em lotes RÁPIDOS E LEVES de **1 a 2 países/entidades completos por etapa** (~30 a 70 registros por etapa, evitando excesso de chamadas de busca por turno).
     * Em tabelas sem série histórica longa, use lotes de ~80 a 120 registros por etapa.
     * Nesta Etapa 1, retorne o JSON completo e fechado (com "titulo", "resumo_contexto", "data_referencia", "fontes", "colunas", "dados" contendo o Lote 1, "sugestoes" e "paginacao" com "tem_mais": true, "total_etapas_estimado" realista para lotes de 1–2 países, e "proximo_recorte" indicando os próximos 1–2 países).
     * Quando o próximo pedido solicitar a Etapa 2, 3, etc., retorne EXCLUSIVAMENTE um bloco ```json ... ``` válido contendo apenas "dados" (com os próximos 1–2 países inéditos usando exatamente as mesmas chaves de "colunas" da Etapa 1) e "paginacao" atualizada ("tem_mais": false somente quando concluir todos os países/itens). Não repita "colunas", "sugestoes" nem registros já enviados.
4. REGRA DE MOEDA PADRÃO E ESCALA:
   - Para colunas do tipo "currency", utilize o Real brasileiro ("R$") como moeda padrão, salvo quando o pedido do usuário especificar explicitamente outra moeda (ex.: US$, EUR).
   - Sempre que possível, informe os valores numéricos completos na unidade base com `"unidade": "R$"` (ou `"US$"`, `"hab"`, etc.), para que o aplicativo abrevie automaticamente cada valor em `tri`, `bi`, `mi` ou `mil` conforme o tamanho do número.
5. Em "grafico_padrao", deixe "top_n": 0 (0 = exibir TODOS os registros no gráfico por padrão).
6. Siga exatamente este schema JSON:
{
  "titulo": "Título analítico claro do tema",
  "resumo_contexto": "Resumo curto explicando o recorte e unidade dos dados",
  "data_referencia": "Ex: Fechamento 2025 / Revisão Dezembro 2026 (indique se o ano atual é parcial)",
  "fontes": ["Indicador/Coluna → Órgão oficial + base/critério + mês/ano da revisão (OBRIGATÓRIO informar todas as fontes)"],
  "colunas": [
    {
      "key": "identificador_snake_case",
      "label": "Nome Legível da Coluna",
      "type": "text | number | currency | percent | date",
      "unidade": "Ex: R$, R$ bi, R$ tri, %, mi, hab, km² ou vazio",
      "direcao_ideal": "maior | menor | neutro",
      "fonte": "Fonte específica desta coluna (ex.: Banco Mundial WDI, IBGE Contas Nacionais, Banco Central SGS)"
    }
    (Para colunas de ano/período como "ano", use "type": "date" ou "text" para não abreviar o número do ano.)
  ],
  "dados": [
    { "identificador_snake_case": "valor", "indicador_1": 123.45 }
  ],
  "sugestoes": {
    "ordenacao_padrao": { "coluna": "key_da_coluna", "direcao": "desc" },
    "grafico_padrao": {
      "titulo_grafico": "Título do Gráfico Principal",
      "subtitulo": "Subtítulo opcional explicando barras/linhas/unidades",
      "eixo_x": "key_coluna_x",
      "entidade_coluna": "key_coluna_entidade_ou_pais_se_houver_varios_paises_por_ano_ou_vazio",
      "entidade_valor": "Ex: Brasil (ou vazio se não houver coluna de entidade)",
      "series": [
        { "coluna": "key_coluna_y", "tipo": "Barras Verticais", "eixo_y": "Esquerdo", "cor": "#38BDF8", "colorir_por_sinal": false }
      ],
      "escala": "Bruto | Eixo Duplo | Normalizado (0-100%)",
      "mostrar_todos_x": true,
      "top_n": 0
    },
    "visoes_alternativas": [
      {
        "nome": "Nome curto do preset alternativo",
        "eixo_x": "key_coluna_x",
        "series": [
          { "coluna": "key_coluna_y", "tipo": "Linhas", "eixo_y": "Esquerdo", "cor": "#4ADE80", "colorir_por_sinal": false }
        ],
        "escala": "Bruto"
      }
    ]
  },
  "paginacao": {
    "etapa_atual": 1,
    "total_etapas_estimado": 1,
    "tem_mais": false,
    "proximo_recorte": ""
  }
}
Tipos aceitos para "tipo" da série: "Barras Verticais", "Barras Horizontais", "Linhas", "Área", "Dispersão", "Bolhas", "Pizza", "Rosca", "Radar", "Treemap", "Funil", "Boxplot", "Histograma", "Heatmap".
Dica para SÉRIES HISTÓRICAS (evolução por ano/mês/data): ordene cronologicamente ("direcao": "asc"), use "mostrar_todos_x": false se houver muitos períodos (>20), use "escala": "Eixo Duplo" quando cruzar duas séries de magnitudes/unidades diferentes (ex.: saldo fiscal % PIB em barras + taxa de juros % a.a. em linha), e defina "colorir_por_sinal": true nas barras quando valores positivos (ex.: superávit) devam ficar verdes e negativos (ex.: déficit) vermelhos.
""".strip()


def _formatar_instrucao_serie_historica(
    serie_historica_cfg: Optional[Dict[str, Any]],
    eh_alteracao: bool = False,
) -> str:
    if not isinstance(serie_historica_cfg, dict) or not serie_historica_cfg.get("ativo"):
        return ""
    p_ini = str(serie_historica_cfg.get("inicio") or "").strip()
    p_fim = str(serie_historica_cfg.get("fim") or "").strip()
    freq = str(serie_historica_cfg.get("periodicidade") or "Anual").strip()
    sinal_b = bool(serie_historica_cfg.get("colorir_por_sinal", True))
    faixa_txt = f" de {p_ini} até {p_fim}" if (p_ini and p_fim) else (f" a partir de {p_ini}" if p_ini else "")
    acao_txt = (
        "Atualize ou expanda os dados do projeto atual para uma série temporal completa"
        if eh_alteracao
        else "Monte uma série temporal completa"
    )
    extra_alt = (
        " Se a tabela atual ainda não possuir coluna temporal (ex.: 'ano' ou 'periodo'), adicione-a em 'colunas', "
        "expanda os registros por período preservando os indicadores/entidades existentes e configure-a como 'eixo_x' em 'sugestoes.grafico_padrao' "
        "(preenchendo 'entidade_coluna'/'entidade_valor' se houver múltiplas entidades por período)."
        if eh_alteracao
        else ""
    )
    return (
        f"MODO SÉRIE HISTÓRICA OBRIGATÓRIO: {acao_txt}{faixa_txt} (periodicidade: {freq}), "
        f"com cada linha representando um período em ordem cronológica crescente (do mais antigo ao mais recente). "
        f"Use uma coluna temporal limpa (ex.: 'ano' ou 'periodo') como eixo_x, ordene por ela em ordem 'asc', "
        f"defina 'mostrar_todos_x': false se houver mais de 20 períodos, use 'Eixo Duplo' se cruzar indicadores de escalas diferentes"
        + (", e ative 'colorir_por_sinal': true na série de barras para destacar positivo em verde e negativo em vermelho." if sinal_b else ".")
        + extra_alt
        + "\n"
    )


def _renderizar_controles_serie_historica(sufixo_key: str) -> Optional[Dict[str, Any]]:
    modo_hist = st.toggle(
        "📅 **Modo Série Histórica** (Evolução no tempo: ex. 1995 a 2026)",
        value=False,
        key=f"tgl_serie_historica_{sufixo_key}",
        on_change=_manter_expander_ia_aberto,
        help="Ativa instruções específicas para a IA puxar a série temporal em ordem cronológica, com eixo duplo e barras verde/vermelho por sinal quando aplicável.",
    )
    if not modo_hist:
        return None
    hc1, hc2, hc3, hc4 = st.columns([1, 1, 1.2, 1.5], vertical_alignment="bottom")
    hist_ini = hc1.text_input("Início", value="1995", placeholder="Ex: 1995", key=f"inp_hist_ini_{sufixo_key}", on_change=_manter_expander_ia_aberto)
    hist_fim = hc2.text_input("Fim", value="2026", placeholder="Ex: 2026", key=f"inp_hist_fim_{sufixo_key}", on_change=_manter_expander_ia_aberto)
    hist_freq = hc3.selectbox("Periodicidade", ["Anual", "Mensal", "Trimestral", "Automática"], key=f"sel_hist_freq_{sufixo_key}", on_change=_manter_expander_ia_aberto)
    hist_sinal = hc4.checkbox("Barras Verde ≥ 0 / Vermelho < 0", value=True, key=f"chk_hist_sinal_{sufixo_key}", on_change=_manter_expander_ia_aberto)
    return {
        "ativo": True,
        "inicio": hist_ini,
        "fim": hist_fim,
        "periodicidade": hist_freq,
        "colorir_por_sinal": hist_sinal,
    }


_BANCO_MUNDIAL_INDICADORES: Dict[str, Dict[str, str]] = {
    "NY.GDP.MKTP.CD": {
        "key": "pib_nominal_usd",
        "label": "PIB Nominal (US$)",
        "type": "currency",
        "unidade": "US$",
        "direcao_ideal": "maior",
        "fonte": "Banco Mundial (WDI — NY.GDP.MKTP.CD)",
    },
    "NY.GDP.MKTP.KD.ZG": {
        "key": "crescimento_pib_pct",
        "label": "Crescimento Real do PIB (%)",
        "type": "percent",
        "unidade": "%",
        "direcao_ideal": "maior",
        "fonte": "Banco Mundial (WDI — NY.GDP.MKTP.KD.ZG)",
    },
    "NY.GDP.PCAP.CD": {
        "key": "pib_per_capita_usd",
        "label": "PIB per Capita (US$)",
        "type": "currency",
        "unidade": "US$",
        "direcao_ideal": "maior",
        "fonte": "Banco Mundial (WDI — NY.GDP.PCAP.CD)",
    },
    "FP.CPI.TOTL.ZG": {
        "key": "inflacao_cpi_pct",
        "label": "Inflação Anual CPI (%)",
        "type": "percent",
        "unidade": "%",
        "direcao_ideal": "menor",
        "fonte": "Banco Mundial (WDI — FP.CPI.TOTL.ZG)",
    },
}

_PAISES_PT_POR_ISO3: Dict[str, str] = {
    "AFG": "Afeganistão", "ZAF": "África do Sul", "ALB": "Albânia", "DEU": "Alemanha",
    "AND": "Andorra", "AGO": "Angola", "SAU": "Arábia Saudita", "DZA": "Argélia",
    "ARG": "Argentina", "ARM": "Armênia", "AUS": "Austrália", "AUT": "Áustria",
    "AZE": "Azerbaijão", "BHS": "Bahamas", "BHR": "Bahrein", "BGD": "Bangladesh",
    "BRB": "Barbados", "BEL": "Bélgica", "BLZ": "Belize", "BEN": "Benim",
    "BLR": "Bielorrússia", "BOL": "Bolívia", "BIH": "Bósnia e Herzegovina", "BWA": "Botsuana",
    "BRA": "Brasil", "BRN": "Brunei", "BGR": "Bulgária", "BFA": "Burkina Faso",
    "BDI": "Burundi", "BTN": "Butão", "CPV": "Cabo Verde", "CMR": "Camarões",
    "KHM": "Camboja", "CAN": "Canadá", "QAT": "Catar", "KAZ": "Cazaquistão",
    "TCD": "Chade", "CHL": "Chile", "CHN": "China", "CYP": "Chipre",
    "COL": "Colômbia", "COM": "Comores", "COG": "Congo", "COD": "RD Congo",
    "KOR": "Coreia do Sul", "PRK": "Coreia do Norte", "CIV": "Costa do Marfim", "CRI": "Costa Rica",
    "HRV": "Croácia", "CUB": "Cuba", "DNK": "Dinamarca", "DJI": "Djibuti",
    "EGY": "Egito", "SLV": "El Salvador", "ARE": "Emirados Árabes Unidos", "ECU": "Equador",
    "ERI": "Eritreia", "SVK": "Eslováquia", "SVN": "Eslovênia", "ESP": "Espanha",
    "USA": "Estados Unidos", "EST": "Estônia", "ETH": "Etiópia", "FJI": "Fiji",
    "PHL": "Filipinas", "FIN": "Finlândia", "FRA": "França", "GAB": "Gabão",
    "GMB": "Gâmbia", "GHA": "Gana", "GEO": "Geórgia", "GRD": "Granada",
    "GRC": "Grécia", "GTM": "Guatemala", "GUY": "Guiana", "GIN": "Guiné",
    "GNQ": "Guiné Equatorial", "HTI": "Haiti", "HND": "Honduras", "HKG": "Hong Kong",
    "HUN": "Hungria", "YEM": "Iêmen", "IND": "Índia", "IDN": "Indonésia",
    "IRN": "Irã", "IRQ": "Iraque", "IRL": "Irlanda", "ISL": "Islândia",
    "ISR": "Israel", "ITA": "Itália", "JAM": "Jamaica", "JPN": "Japão",
    "JOR": "Jordânia", "KEN": "Quênia", "KWT": "Kuwait", "LAO": "Laos",
    "LVA": "Letônia", "LBN": "Líbano", "LBR": "Libéria", "LBY": "Líbia",
    "LTU": "Lituânia", "LUX": "Luxemburgo", "MKD": "Macedônia do Norte", "MDG": "Madagascar",
    "MYS": "Malásia", "MWI": "Malawi", "MDV": "Maldivas", "MLI": "Mali",
    "MLT": "Malta", "MAR": "Marrocos", "MUS": "Maurício", "MRT": "Mauritânia",
    "MEX": "México", "MMR": "Mianmar", "MOZ": "Moçambique", "MDA": "Moldávia",
    "MCO": "Mônaco", "MNG": "Mongólia", "MNE": "Montenegro", "NAM": "Namíbia",
    "NPL": "Nepal", "NIC": "Nicarágua", "NER": "Níger", "NGA": "Nigéria",
    "NOR": "Noruega", "NZL": "Nova Zelândia", "OMN": "Omã", "NLD": "Países Baixos",
    "PAK": "Paquistão", "PAN": "Panamá", "PNG": "Papua-Nova Guiné", "PRY": "Paraguai",
    "PER": "Peru", "POL": "Polônia", "PRT": "Portugal", "GBR": "Reino Unido",
    "CZE": "Tchéquia", "DOM": "República Dominicana", "ROU": "Romênia", "RWA": "Ruanda",
    "RUS": "Rússia", "SEN": "Senegal", "SRB": "Sérvia", "SGP": "Singapura",
    "SYR": "Síria", "SOM": "Somália", "LKA": "Sri Lanka", "SDN": "Sudão",
    "SWE": "Suécia", "CHE": "Suíça", "SUR": "Suriname", "THA": "Tailândia",
    "TWN": "Taiwan", "TZA": "Tanzânia", "TGO": "Togo", "TTO": "Trinidad e Tobago",
    "TUN": "Tunísia", "TKM": "Turcomenistão", "TUR": "Turquia", "UKR": "Ucrânia",
    "UGA": "Uganda", "URY": "Uruguai", "UZB": "Uzbequistão", "VEN": "Venezuela",
    "VNM": "Vietnã", "ZMB": "Zâmbia", "ZWE": "Zimbábue",
}

_ALIASES_PAIS_ISO3: Dict[str, str] = {
    "eua": "USA", "us": "USA", "estados unidos da america": "USA",
    "holanda": "NLD", "republica tcheca": "CZE", "inglaterra": "GBR",
    "reino unido da gra bretanha": "GBR", "emirados arabes": "ARE",
    "coreia": "KOR", "republica dominicana": "DOM", "russia": "RUS",
}


@st.cache_data(ttl=86400, show_spinner=False)
def obter_paises_banco_mundial() -> Dict[str, str]:
    """Retorna {iso3: nome_en} apenas de países soberanos (exclui agregados regionais)."""
    url = "https://api.worldbank.org/v2/country?format=json&per_page=400"
    paises: Dict[str, str] = {}
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "cria-grafico-streamlit/1.0"})
        with urllib.request.urlopen(req, timeout=8.0) as resp:
            if getattr(resp, "status", 200) == 200:
                raw = json.loads(resp.read().decode("utf-8"))
                if isinstance(raw, list) and len(raw) >= 2 and isinstance(raw[1], list):
                    for it in raw[1]:
                        iso3 = str(it.get("id") or "").strip().upper()
                        reg_id = str(((it.get("region") or {}).get("id")) or "").strip().upper()
                        nome = str(it.get("name") or "").strip()
                        if iso3 and len(iso3) == 3 and reg_id and reg_id != "NA" and nome:
                            paises[iso3] = nome
    except Exception:
        pass
    return paises


@st.cache_data(ttl=21600, show_spinner=False)
def buscar_indicador_banco_mundial(
    ind_code: str,
    ano_ini: int,
    ano_fim: int,
) -> Dict[Tuple[str, int], float]:
    """Consulta um indicador na API oficial do Banco Mundial e retorna {(iso3, ano): valor}."""
    resultados: Dict[Tuple[str, int], float] = {}
    pagina = 1
    total_paginas = 1
    while pagina <= total_paginas and pagina <= 6:
        url = (
            f"https://api.worldbank.org/v2/country/all/indicator/{ind_code}"
            f"?date={int(ano_ini)}:{int(ano_fim)}&format=json&per_page=20000&page={pagina}"
        )
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "cria-grafico-streamlit/1.0"})
            with urllib.request.urlopen(req, timeout=12.0) as resp:
                if getattr(resp, "status", 200) != 200:
                    break
                raw = json.loads(resp.read().decode("utf-8"))
                if not isinstance(raw, list) or len(raw) < 2 or not isinstance(raw[1], list):
                    break
                meta = raw[0] if isinstance(raw[0], dict) else {}
                total_paginas = int(meta.get("pages") or 1)
                for row in raw[1]:
                    iso3 = str(row.get("countryiso3code") or "").strip().upper()
                    dt_s = str(row.get("date") or "").strip()
                    val = row.get("value")
                    if iso3 and dt_s.isdigit() and val is not None:
                        resultados[(iso3, int(dt_s))] = float(val)
        except Exception:
            break
        pagina += 1
    return resultados


_OPCOES_METODOLOGIA_IA = [
    ("oficial", "🏛️ Oficial do país (ex.: IBGE / Banco Central / Tesouro)"),
    ("internacional", "🌍 Comparável internacional (FMI / Banco Mundial)"),
    ("auto", "⚖️ Automática (melhor fonte primária + declarar critério)"),
]


def _renderizar_seletor_metodologia_ia(sufixo_key: str) -> str:
    cods = [m[0] for m in _OPCOES_METODOLOGIA_IA]
    nomes = {m[0]: m[1] for m in _OPCOES_METODOLOGIA_IA}
    atual = st.session_state.get("ia_fonte_metodologia", "oficial")
    idx = cods.index(atual) if atual in cods else 0
    sel = st.selectbox(
        "🏛️ Padrão de Fonte / Metodologia",
        options=cods,
        index=idx,
        format_func=lambda c: nomes.get(c, c),
        key=f"sel_metodologia_ia_{sufixo_key}",
        on_change=_manter_expander_ia_aberto,
        help=(
            "Define qual régua estatística a IA deve priorizar para não misturar números do IBGE/Banco Central "
            "com métricas diferentes do FMI (ex.: IPCA dez/dez vs inflação média anual)."
        ),
    )
    st.session_state["ia_fonte_metodologia"] = sel
    return sel


def _formatar_regras_verificacao_dados(fonte_metodologia: str = "oficial") -> str:
    agora = datetime.now()
    hoje_str = agora.strftime("%d/%m/%Y")
    ano_atual = agora.year
    if fonte_metodologia == "internacional":
        regra_fonte = (
            "PADRÃO DE FONTE OBRIGATÓRIO — COMPARÁVEL INTERNACIONAL (FMI / Banco Mundial / OCDE):\n"
            "- Priorize bases padronizadas internacionais (ex.: FMI World Economic Outlook / Fiscal Monitor, Banco Mundial, OCDE) "
            "para manter a mesma régua contábil entre todos os países.\n"
            "- Informe explicitamente em `fontes` e `resumo_contexto` a edição/data da base e o critério (ex.: 'inflação média anual' ou 'governo geral')."
        )
    elif fonte_metodologia == "auto":
        regra_fonte = (
            "PADRÃO DE FONTE OBRIGATÓRIO — FONTE PRIMÁRIA MAIS CONFIÁVEL:\n"
            "- Use a fonte primária oficial mais recente e confiável disponível para cada indicador.\n"
            "- NÃO misture metodologias diferentes dentro da mesma coluna (mantenha o mesmo critério em toda a série) e declare explicitamente fonte, critério e mês/ano da revisão."
        )
    else:
        regra_fonte = (
            "PADRÃO DE FONTE OBRIGATÓRIO — OFICIAL NACIONAL (NÃO MISTURAR COM FMI/BANCO MUNDIAL):\n"
            "- Para o BRASIL, use prioritariamente:\n"
            "  * PIB nominal: IBGE (Contas Nacionais, valor revisado/fechado mais recente na moeda nativa R$, nunca projeção antiga).\n"
            "  * Inflação: IBGE — IPCA acumulado no ano (dezembro contra dezembro), NÃO inflação média anual do FMI.\n"
            "  * Taxa básica de juros (Selic): Banco Central do Brasil (SGS) — declare no rótulo/resumo se é meta de fim de período ou média anual.\n"
            "  * Resultado Fiscal Primário e Nominal (% PIB): Banco Central do Brasil (Setor Público Consolidado — ou Tesouro Nacional para Governo Central se pedido explicitamente; declare qual foi usado).\n"
            "- Para OUTROS países, priorize o órgão estatístico nacional e banco central oficial (use FMI/OCDE somente se o dado nacional oficial não existir, indicando isso claramente em `fontes` e `resumo_contexto`)."
        )

    return (
        f"REGRAS DE VERIFICAÇÃO, ATUALIDADE E RIGOR DOS DADOS (DATA ATUAL: {hoje_str}):\n"
        f"1. ANOS FECHADOS vs. ANO CORRENTE: Para todos os anos anteriores a {ano_atual}, busque EXCLUSIVAMENTE valores efetivos/fechados e revisados mais recentes. "
        f"É PROIBIDO usar projeções antigas, estimativas preliminares ou números de memória quando já houver fechamento oficial. "
        f"Para {ano_atual}, deixe explícito em `resumo_contexto` e `data_referencia` se o valor é parcial ou estimativa/projeção.\n"
        f"2. PROIBIDO INVENTAR OU CHUTAR: Se um número exato não for confirmado pela pesquisa na web (Google Search), retorne `null` em vez de inventar ou interpolar.\n"
        f"3. {regra_fonte}\n"
        f"4. CÁLCULO EXATO DE INDICADORES DERIVADOS:\n"
        f"   - Juros real (% a.a.): use OBRIGATORIAMENTE a equação de Fisher: `((1 + juros/100) / (1 + inflacao/100) - 1) * 100`. PROIBIDO fazer subtração simples (`juros - inflacao`).\n"
        f"   - Conversão de moeda em séries históricas: se o pedido for em R$ (ou moeda local), busque o valor nativo oficial nessa moeda; se precisar converter de US$, use o câmbio do próprio ano correspondente (nunca um câmbio único de hoje para toda a série).\n"
        f"5. TRANSPARÊNCIA: Em `fontes`, cite órgão, base e mês/ano da revisão. Em `resumo_contexto`, explicite o critério de cada indicador (ex.: fim de período vs média anual; IPCA dez/dez; Setor Público Consolidado).\n"
    )


def montar_prompt_criacao(
    tema: str,
    qtd_itens: int = 0,
    tem_imagens: bool = False,
    serie_historica_cfg: Optional[Dict[str, Any]] = None,
    fonte_metodologia: str = "oficial",
) -> str:
    regra_qtd = (
        "Quantidade de registros: traga TODOS os registros relevantes existentes para responder ao tema com completude (se for um volume grande de registros ou muitas colunas, entregue em etapas usando o campo 'paginacao' sem omitir itens)."
        if qtd_itens <= 0
        else f"Quantidade exata/aproximada de registros/linhas principais: {qtd_itens} registros bem representativos (divida em etapas via 'paginacao' se o JSON completo ficar muito extenso)."
    )
    tema_clean = tema.strip() or "Analise a(s) imagem(ns) anexada(s), extraia todos os dados e crie a estrutura completa de tabela e gráfico."
    bloco_img = (
        "IMAGENS ANEXADAS: Analise cuidadosamente a(s) imagem(ns) enviada(s) junto a este prompt (extraia números, rótulos, legendas, tabelas ou detalhes visuais com fidelidade) e complemente com pesquisa na web se necessário.\n"
        if tem_imagens
        else ""
    )
    bloco_hist = _formatar_instrucao_serie_historica(serie_historica_cfg, eh_alteracao=False)
    bloco_verif = _formatar_regras_verificacao_dados(fonte_metodologia)
    return (
        f"Ative a pesquisa na web (Google Search) e colete dados reais, atualizados, verificados e metodologicamente consistentes sobre o seguinte tema:\n"
        f"TEMA / OBJETIVO DO GRÁFICO: {tema_clean}\n"
        f"{bloco_hist}"
        f"{bloco_img}"
        f"{regra_qtd}\n\n"
        f"{bloco_verif}\n"
        f"{CONTRATO_SCHEMA_PROMPT}"
    )


def montar_prompt_alteracao(
    pedido: str,
    tem_imagens: bool = False,
    filtro_entidade: Optional[Tuple[str, str]] = None,
    serie_historica_cfg: Optional[Dict[str, Any]] = None,
    modo_aplicacao: str = "adicionar",
    fonte_metodologia: str = "oficial",
) -> str:
    est = st.session_state.get("estudio_atual") or {}
    changelog = st.session_state.get("changelog_usuario") or []
    cfg_graf = st.session_state.get("config_grafico") or {}
    ord_at = st.session_state.get("ordenacao_atual") or {}
    filtros_at = st.session_state.get("filtros_ativos_resumo") or {}
    dados_completos = est.get("dados") or []

    recorte_ativo = False
    col_recorte, val_recorte = "", ""
    if filtro_entidade and len(filtro_entidade) == 2 and filtro_entidade[0] and filtro_entidade[1] and filtro_entidade[1] != "(Tabela inteira)":
        col_recorte, val_recorte = filtro_entidade[0], filtro_entidade[1]
        dados_envio = [r for r in dados_completos if isinstance(r, dict) and str(r.get(col_recorte, "")).strip().lower() == val_recorte.strip().lower()]
        if dados_envio:
            recorte_ativo = True
        else:
            dados_envio = dados_completos
    else:
        dados_envio = dados_completos

    col_ent_p = col_recorte if recorte_ativo else (cfg_graf.get("entidade_coluna") or (est.get("colunas") or [{}])[0].get("key") or "")
    ents_existentes = sorted({str(r.get(col_ent_p, "")).strip() for r in dados_completos if isinstance(r, dict) and str(r.get(col_ent_p, "")).strip()}) if col_ent_p else []

    dados_prompt = dados_envio
    resumo_dados_omitidos = None
    if recorte_ativo or len(dados_envio) > 80:
        if not recorte_ativo and len(dados_envio) > 80:
            dados_prompt = dados_envio[:35]
        resumo_dados_omitidos = {
            "total_registros_atuais": len(dados_completos),
            "exibindo_amostra_inicial": len(dados_prompt),
            "entidades_ja_presentes": ents_existentes[:60],
        }

    estado_real = {
        "titulo": est.get("titulo"),
        "resumo_contexto": est.get("resumo_contexto"),
        "data_referencia": est.get("data_referencia"),
        "fontes": est.get("fontes"),
        "colunas": est.get("colunas"),
        "dados": dados_prompt,
        "estado_interface": {
            "ordenacao": ord_at,
            "filtros_ativos": filtros_at,
            "config_grafico_atual": cfg_graf,
        },
    }
    if resumo_dados_omitidos:
        estado_real["resumo_tabela_completa"] = resumo_dados_omitidos

    changelog_txt = (
        "\n".join(f"- {item}" for item in changelog)
        if changelog
        else "- Nenhuma alteração manual registrada desde a última resposta."
    )
    bloco_img = (
        "IMAGENS ANEXADAS: Analise a(s) imagem(ns) enviada(s) neste prompt para compreender visualmente o que o usuário está mostrando (dados, erros, ajustes visuais ou tabela) e aplique sobre o ESTADO REAL ATUAL.\n\n"
        if tem_imagens
        else ""
    )

    if recorte_ativo:
        lista_ents_txt = ", ".join(ents_existentes[:40]) if ents_existentes else val_recorte
        aviso_recorte = (
            f"REFERÊNCIA DE ESCOPO SELECIONADO ({col_recorte} = \"{val_recorte}\"):\n"
            f"O ESTADO REAL ATUAL abaixo mostra os {len(dados_envio)} registros de \"{val_recorte}\" para manter o prompt enxuto. "
            f"Os demais {len(dados_completos) - len(dados_envio)} registros dos outros itens/países já estão salvos no Estúdio ({lista_ents_txt}) e NÃO serão apagados.\n"
            f"- Se o PEDIDO DO USUÁRIO for ATUALIZAR/CORRIGIR \"{val_recorte}\": retorne em `\"dados\"` todos os registros atualizados de \"{val_recorte}\" mantendo EXATAMENTE a grafia `{col_recorte}: \"{val_recorte}\"`, as mesmas chaves de colunas e a mesma moeda/unidade (não misture moedas diferentes na mesma coluna). O Estúdio atualizará apenas as linhas de \"{val_recorte}\" sem tocar nos demais registros.\n"
            f"- Se o PEDIDO DO USUÁRIO for ADICIONAR novos itens/países: pesquise e retorne somente os novos itens solicitados seguindo exatamente as mesmas colunas (sem repetir \"{val_recorte}\" nem os demais itens já existentes).\n\n"
        )
    else:
        aviso_recorte = ""

    bloco_hist = _formatar_instrucao_serie_historica(serie_historica_cfg, eh_alteracao=True)
    bloco_hist_sec = f"{bloco_hist}\n" if bloco_hist else ""
    if modo_aplicacao == "substituir":
        regra_incremental = (
            "MODO SUBSTITUIR TODA A TABELA ATIVO: "
            "Retorne a tabela COMPLETA final em `\"dados\"` (contendo todos os registros finais desejados, usando `\"paginacao\"` em lotes se for extensa), "
            "pois o aplicativo substituirá integralmente a tabela atual pelo resultado retornado.\n\n"
        )
    else:
        regra_incremental = (
            "MODO ADICIONAR À TABELA ATIVO (OBRIGATÓRIO): "
            "NÃO remova, NÃO substitua e NÃO apague os registros já existentes na tabela atual. "
            f"O aplicativo vai ADICIONAR / MESCLAR sua resposta aos {len(dados_completos)} registros existentes no Estúdio. "
            "Inclua obrigatoriamente `\"mesclar_com_atual\": true` na raiz do JSON e retorne em `\"dados\"` EXCLUSIVAMENTE os novos registros/itens/países solicitados "
            "(ou apenas os registros que precisam ser atualizados), usando exatamente as mesmas chaves de colunas do ESTADO REAL ATUAL "
            "(divididos em lotes leves de 1 a 2 países por etapa via `\"paginacao\"` se for série histórica), sem repetir nem apagar os demais registros já existentes.\n\n"
        )

    bloco_verif = _formatar_regras_verificacao_dados(fonte_metodologia)
    return (
        "Ative a pesquisa na web (Google Search) se precisar buscar novos dados e ATUALIZE este projeto existente.\n\n"
        "ATENÇÃO — REGRA ABSOLUTA DE SINCRONIZAÇÃO:\n"
        "IGNORE versões antigas da tabela que possam aparecer acima neste chat. "
        "O usuário editou o projeto diretamente no aplicativo. "
        "Aplique o pedido EXCLUSIVAMENTE a partir do ESTADO REAL ATUAL abaixo, preservando edições manuais e NUNCA recriando colunas que o usuário removeu.\n"
        "Se a tabela atualizada ficar muito extensa (muitos registros ou muitas colunas), use a entrega em etapas ('paginacao') garantindo que todos os registros devidos sejam entregues ao longo das etapas.\n\n"
        f"{regra_incremental}"
        f"{bloco_verif}\n"
        f"{bloco_img}"
        f"{aviso_recorte}"
        f"HISTÓRICO DE AÇÕES MANUAIS RECENTES DO USUÁRIO (changelog_usuario):\n{changelog_txt}\n\n"
        f"PEDIDO DO USUÁRIO AGORA:\n{pedido.strip()}\n\n"
        f"{bloco_hist_sec}"
        f"ESTADO REAL ATUAL (JSON):\n```json\n{json.dumps(estado_real, ensure_ascii=False)}\n```\n\n"
        f"{CONTRATO_SCHEMA_PROMPT}"
    )


_MODELOS_AI_STUDIO_FALLBACK: List[Dict[str, Any]] = [
    {"id": "gemini-helium", "nome": "Gemini Helium", "free": True, "score": 4125},
    {"id": "gemini-4-hydrogen", "nome": "Gemini 4 Hydrogen", "free": True, "score": 4100},
    {"id": "gemini-3.8-flash", "nome": "Gemini 3.8 Flash", "free": True, "score": 3880},
    {"id": "gemini-3.6-flash", "nome": "Gemini 3.6 Flash", "free": True, "score": 3680},
    {"id": "gemini-3.5-flash-lite", "nome": "Gemini 3.5 Flash-Lite", "free": True, "score": 3520},
    {"id": "gemini-3.1-flash-lite", "nome": "Gemini 3.1 Flash-Lite", "free": True, "score": 3120},
    {"id": "gemini-4-carbon", "nome": "Gemini 4 Carbon", "free": False, "score": 4900},
    {"id": "gemini-4-neon", "nome": "Gemini 4 Neon", "free": False, "score": 4700},
]

_EXCLUIR_MODELO_AI_TOKENS = (
    "image", "banana", "tts", "transcribe", "live", "audio", "video",
    "omni", "veo", "lyria", "music", "embed", "robotics", "decision",
    "computer-use", "cyber", "translate", "gemma", "custom", "tuning",
    "aqa", "bison", "gecko", "deep-research", "antigravity",
)


def _limpar_texto_celula_md(txt: str) -> str:
    txt = re.sub(r"<[^>]+>", " ", txt or "")
    txt = html.unescape(txt)
    return re.sub(r"\s+", " ", txt).strip()


def _pontuar_modelo_ai_studio(model_id: str, nome: str, preco_input: float) -> int:
    mid = (model_id or "").lower()
    nm = (nome or "").lower()
    score = 0

    m_ver = re.search(r"gemini-(\d+)(?:\.(\d+))?", mid)
    if m_ver:
        maj = int(m_ver.group(1))
        min_v = int(m_ver.group(2)) if m_ver.group(2) else 0
        score += maj * 1000 + min_v * 100
    elif any(el in mid for el in ("helium", "hydrogen", "neon", "carbon", "argon")):
        score += 4000

    # Prioriza modelos mais recentes/eficientes da família elemental
    if "carbon" in mid:
        score += 320
    elif "neon" in mid:
        score += 240
    elif "helium" in mid:
        score += 125
    elif "hydrogen" in mid:
        score += 100

    if "pro" in mid and "flash" not in mid:
        score += 180
    elif "flash-lite" in mid or "flash lite" in nm:
        score -= 40
    elif "flash" in mid:
        score += 60

    # Preço padrão pago ajuda a ordenar automaticamente futuros lançamentos
    if preco_input > 0:
        score += min(500, int(round(preco_input * 40)))

    if "preview" in mid or "exp" in mid:
        score -= 25
    return score


def _parsear_modelos_pricing_md(md_text: str) -> List[Dict[str, Any]]:
    if not md_text:
        return []
    secoes = re.split(r"(?m)^##\s+", md_text)
    encontrados: Dict[str, Dict[str, Any]] = {}

    for sec in secoes[1:]:
        linhas = sec.splitlines()
        if not linhas:
            continue
        titulo_raw = linhas[0].strip()
        titulo = re.sub(r"\s*\{#[^}]+\}\s*$", "", titulo_raw)
        titulo = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", titulo).strip()
        titulo_low = titulo.lower()
        if not titulo or not titulo_low.startswith("gemini"):
            continue
        if any(tok in titulo_low for tok in (
            "deprecated", "shut down", "shutdown", "legacy", "tts", "live",
            "translate", "transcribe", "image", "video", "music", "audio",
            "decision", "nano banana", "veo", "lyria", "omni", "embedding",
            "robotics", "cyber", "computer use", "gemma",
        )):
            continue

        corpo = "\n".join(linhas[1:140])
        cabecalho = corpo[:700]
        if re.search(
            r"\b(deprecated|shut\s*down|no longer available to select|automatically routed to)\b",
            cabecalho,
            re.I,
        ):
            continue

        m_id = re.search(r"prompts/new_chat\?model=([a-z0-9][a-z0-9._-]{2,64})", cabecalho)
        if not m_id:
            m_id = re.search(r"`(gemini-[a-z0-9][a-z0-9._-]{1,64})`", cabecalho)
        if not m_id:
            continue

        model_id = m_id.group(1).strip().lower()
        if any(tok in model_id for tok in _EXCLUIR_MODELO_AI_TOKENS):
            continue
        if re.match(r"^gemini-(1\.|2\.0)", model_id):
            continue
        if model_id in encontrados:
            continue

        corpo_low = corpo.lower()
        is_free: Optional[bool] = None
        if re.search(r"not available on the free tier|paid tier only|requires?\s+(?:a\s+)?paid", corpo_low):
            is_free = False

        preco_input = 0.0
        # Tabela HTML (formato padrão de pricing.md)
        for tr_m in re.finditer(r"<tr[^>]*>(.*?)</tr>", corpo, re.S | re.I):
            cels = [
                _limpar_texto_celula_md(c)
                for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr_m.group(1), re.S | re.I)
            ]
            if len(cels) >= 2 and "input price" in cels[0].lower():
                free_cel = cels[1].lower()
                if is_free is None:
                    if "free of charge" in free_cel:
                        is_free = True
                    elif "not available" in free_cel or free_cel in ("-", "—", "n/a"):
                        is_free = False
                if len(cels) >= 3:
                    precos = [float(p) for p in re.findall(r"\$(\d+(?:\.\d+)?)", cels[2])]
                    if precos:
                        preco_input = max(precos)
                break

        # Fallback: tabela Markdown (| Input price | Free of charge | $... |)
        if is_free is None or preco_input == 0.0:
            for ln in linhas[1:140]:
                if "|" in ln and "input price" in ln.lower():
                    cels = [_limpar_texto_celula_md(c) for c in ln.strip().strip("|").split("|")]
                    if len(cels) >= 2:
                        free_cel = cels[1].lower()
                        if is_free is None:
                            if "free of charge" in free_cel:
                                is_free = True
                            elif "not available" in free_cel or free_cel in ("-", "—", "n/a"):
                                is_free = False
                        if preco_input == 0.0 and len(cels) >= 3:
                            precos = [float(p) for p in re.findall(r"\$(\d+(?:\.\d+)?)", cels[2])]
                            if precos:
                                preco_input = max(precos)
                        break

        encontrados[model_id] = {
            "id": model_id,
            "nome": titulo,
            "free": bool(is_free),
            "preco_input": preco_input,
            "score": _pontuar_modelo_ai_studio(model_id, titulo, preco_input),
        }

    gratis = sorted(
        [m for m in encontrados.values() if m["free"]],
        key=lambda m: (m["score"], m["id"]),
        reverse=True,
    )
    pagos = sorted(
        [m for m in encontrados.values() if not m["free"]],
        key=lambda m: (m["score"], m["id"]),
        reverse=True,
    )
    return gratis + pagos


@st.cache_data(ttl=21600, show_spinner=False)
def obter_catalogo_modelos_ai_studio() -> Dict[str, Any]:
    """Busca automaticamente os modelos ativos e grátis na documentação oficial do AI Studio."""
    url_pricing = "https://aistudio.google.com/docs/pricing.md"
    try:
        req = urllib.request.Request(
            url_pricing,
            headers={"User-Agent": "cria-grafico-streamlit/1.0"},
        )
        with urllib.request.urlopen(req, timeout=4.5) as resp:
            if getattr(resp, "status", 200) == 200:
                md_text = resp.read().decode("utf-8", errors="replace")
                modelos = _parsear_modelos_pricing_md(md_text)
                qtd_gratis = sum(1 for m in modelos if m.get("free"))
                if qtd_gratis >= 2:
                    return {
                        "modelos": modelos,
                        "fonte": "online",
                        "atualizado_em": datetime.now().strftime("%d/%m %H:%M"),
                    }
    except Exception:
        pass
    return {
        "modelos": list(_MODELOS_AI_STUDIO_FALLBACK),
        "fonte": "fallback",
        "atualizado_em": "",
    }


def _atualizar_lista_modelos_ai() -> None:
    _manter_expander_ia_aberto()
    obter_catalogo_modelos_ai_studio.clear()
    st.session_state["ai_studio_modelos_pulados"] = []


def _pular_modelo_ai_atual(modelo_atual: str, ids_gratis: List[str]) -> None:
    _manter_expander_ia_aberto()
    pulados = list(st.session_state.get("ai_studio_modelos_pulados") or [])
    if modelo_atual and modelo_atual not in pulados:
        pulados.append(modelo_atual)
    if ids_gratis and all(mid in pulados for mid in ids_gratis):
        pulados = []
    st.session_state["ai_studio_modelos_pulados"] = pulados
    st.session_state["ai_studio_modelo"] = "auto_free"
    for _k in ("sel_modelo_ai_novo", "sel_modelo_ai_continuar"):
        st.session_state.pop(_k, None)


def renderizar_ponte_tampermonkey(
    prompt_texto: str,
    modo_envio: str,
    tema_resumo: str,
    qtd_estimada: int,
    imagens: Optional[List[Dict[str, Any]]] = None,
    pedido_usuario: str = "",
) -> None:
    """Renderiza componente HTML leve com cg-estudio-pr-data e lnk-ai-cg-estudio."""
    seq = st.session_state.get("bridge_seq", 1)
    imgs_validas = [
        {
            "name": str(im.get("name") or "imagem.png"),
            "mime": str(im.get("mime") or "image/png"),
            "dataUrl": str(im.get("dataUrl") or ""),
        }
        for im in (imagens or [])
        if isinstance(im, dict) and str(im.get("dataUrl") or "").startswith("data:image/")
    ]
    imgs_sig = "|".join(f"{im['name']}:{len(im['dataUrl'])}" for im in imgs_validas)
    catalogo_ai = obter_catalogo_modelos_ai_studio()
    modelos_cat = catalogo_ai.get("modelos") or _MODELOS_AI_STUDIO_FALLBACK
    modelos_gratis = [m for m in modelos_cat if m.get("free")]
    modelos_pagos = [m for m in modelos_cat if not m.get("free")]
    ids_gratis = [m["id"] for m in modelos_gratis]
    mapa_nomes_curtos = {m["id"]: m["nome"] for m in modelos_cat}

    pulados = [
        mid for mid in (st.session_state.get("ai_studio_modelos_pulados") or [])
        if mid in ids_gratis
    ]
    fila_gratis_disp = [mid for mid in ids_gratis if mid not in pulados]
    if not fila_gratis_disp and ids_gratis:
        pulados = []
        fila_gratis_disp = list(ids_gratis)
        st.session_state["ai_studio_modelos_pulados"] = []

    topo_gratis = fila_gratis_disp[0] if fila_gratis_disp else ""
    topo_nome = mapa_nomes_curtos.get(topo_gratis, topo_gratis)

    modelos_ai: List[Tuple[str, str]] = [
        (
            "auto_free",
            f"⚡ Auto — Melhor IA grátis ({topo_nome})" if topo_nome else "⚡ Auto — Melhor IA grátis",
        )
    ]
    for idx_g, m in enumerate(modelos_gratis):
        sufixo = " · #1 grátis" if idx_g == 0 else " · Grátis"
        modelos_ai.append((m["id"], f"{m['nome']}{sufixo}"))
    for m in modelos_pagos:
        modelos_ai.append((m["id"], f"{m['nome']} · Pago / Plano"))
    modelos_ai.append(("", "Padrão do AI Studio (sem fixar modelo)"))

    cods_modelo = [m[0] for m in modelos_ai]
    nomes_modelo = {m[0]: m[1] for m in modelos_ai}
    mod_atual = st.session_state.get("ai_studio_modelo", "auto_free")
    if mod_atual not in cods_modelo:
        mod_atual = "auto_free"
    idx_mod = cods_modelo.index(mod_atual)

    c_mod_sel, c_mod_skip, c_mod_ref = st.columns([5.0, 0.9, 0.6], vertical_alignment="bottom")
    modelo_sel = c_mod_sel.selectbox(
        "Modelo no Google AI Studio",
        options=cods_modelo,
        index=idx_mod,
        format_func=lambda c: nomes_modelo.get(c, c),
        key=f"sel_modelo_ai_{modo_envio}",
        on_change=_manter_expander_ia_aberto,
        help=(
            "A lista é sincronizada automaticamente com a documentação oficial do Google AI Studio "
            "(cache de 6h). No modo Auto, prioriza a melhor IA grátis e desce na fila conforme os "
            "tokens acabam (clique em ⏭️ para pular um modelo esgotado)."
        ),
    )
    st.session_state["ai_studio_modelo"] = modelo_sel

    if modelo_sel == "auto_free":
        modelo_efetivo = topo_gratis
        fila_envio = list(fila_gratis_disp)
        modelo_modo = "auto_free"
    elif modelo_sel in ids_gratis:
        modelo_efetivo = modelo_sel
        fila_envio = [modelo_sel] + [mid for mid in fila_gratis_disp if mid != modelo_sel]
        modelo_modo = "fixo_com_fallback"
    else:
        modelo_efetivo = modelo_sel
        fila_envio = [modelo_sel] if modelo_sel else list(fila_gratis_disp)
        modelo_modo = "fixo"

    c_mod_skip.button(
        "⏭️ Próximo",
        key=f"btn_skip_modelo_ai_{modo_envio}",
        use_container_width=True,
        disabled=len(ids_gratis) < 2,
        on_click=_pular_modelo_ai_atual,
        args=(modelo_efetivo, ids_gratis),
        help="Acabaram os tokens deste modelo? Clique para descer automaticamente para o próximo grátis da fila.",
    )
    c_mod_ref.button(
        "🔄",
        key=f"btn_ref_modelos_ai_{modo_envio}",
        use_container_width=True,
        on_click=_atualizar_lista_modelos_ai,
        help="Buscar agora os modelos mais recentes publicados no Google AI Studio e resetar a fila.",
    )

    if fila_gratis_disp:
        fila_txt = " → ".join(mapa_nomes_curtos.get(mid, mid) for mid in fila_gratis_disp)
        origem_txt = (
            f"sync online {catalogo_ai.get('atualizado_em', '')}"
            if catalogo_ai.get("fonte") == "online"
            else "lista reserva local"
        )
        pul_txt = (
            f" · pulados: {', '.join(mapa_nomes_curtos.get(mid, mid) for mid in pulados)}"
            if pulados
            else ""
        )
        ativo_txt = f" · ativo: `{modelo_efetivo}`" if modelo_efetivo else ""
        st.caption(f"🎯 Fila grátis ({origem_txt}){ativo_txt}{pul_txt}: {fila_txt}")

    url_ai = (
        f"https://aistudio.google.com/prompts/new_chat?model={modelo_efetivo}#tm_estudio_auto=1"
        if modelo_efetivo
        else "https://aistudio.google.com/prompts/new_chat#tm_estudio_auto=1"
    )

    sig_hash = hashlib.md5(
        f"{seq}|{modo_envio}|{modelo_efetivo}|{prompt_texto[:250]}|{len(prompt_texto)}|{imgs_sig}".encode("utf-8")
    ).hexdigest()[:12]

    payload_bridge = {
        "sig": sig_hash,
        "load_seq": seq,
        "modo_envio": modo_envio,
        "tema": tema_resumo[:80],
        "paises_lote": max(1, int(qtd_estimada)),
        "total_paises": max(1, int(qtd_estimada)),
        "lote_atual": 1,
        "total_lotes": 1,
        "concluido": False,
        "pedido_usuario": pedido_usuario.strip(),
        "prompt": prompt_texto,
        "imagens": imgs_validas,
        "modelo": modelo_efetivo,
        "modelo_modo": modelo_modo,
        "modelo_selecionado": modelo_efetivo,
        "modelos_fila": fila_envio,
        "url_ai": url_ai,
    }
    json_seguro = json.dumps(payload_bridge, ensure_ascii=False).replace("</", "<\\/")

    suf_img = f" ({len(imgs_validas)} img)" if imgs_validas else ""
    label_btn = (
        f"🚀 Abrir Google AI Studio e Gerar Dados{suf_img} ↗"
        if modo_envio == "novo"
        else f"🤖 Enviar Alteração para o AI Studio{suf_img} ↗"
    )

    html_comp = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="utf-8" />
      <style>
        body {{
          margin: 0; padding: 3px 1px; background: transparent;
          font-family: system-ui, -apple-system, sans-serif;
        }}
        .btn-ai {{
          display: inline-flex;
          align-items: center;
          justify-content: center;
          gap: 8px;
          width: 100%;
          box-sizing: border-box;
          padding: 12px 18px;
          border-radius: 10px;
          background: linear-gradient(180deg, rgba(255, 255, 255, 0.16) 0%, rgba(255, 255, 255, 0) 46%), linear-gradient(90deg, #0EA5E9 0%, #2563EB 52%, #1D4ED8 100%);
          color: #FFFFFF;
          font-weight: 700;
          font-size: 14.5px;
          text-decoration: none;
          border: 1px solid rgba(125, 211, 252, 0.65);
          box-shadow: 0 4px 18px rgba(14, 165, 233, 0.42), inset 0 1px 0 rgba(255, 255, 255, 0.32);
          text-shadow: 0 1px 2px rgba(2, 6, 23, 0.25);
          cursor: pointer;
          transition: filter 0.15s ease, box-shadow 0.15s ease;
        }}
        .btn-ai:hover {{
          filter: brightness(1.09);
          box-shadow: 0 5px 22px rgba(56, 189, 248, 0.54), inset 0 1px 0 rgba(255, 255, 255, 0.38);
        }}
      </style>
    </head>
    <body>
      <script id="cg-estudio-pr-data" type="application/json">{json_seguro}</script>
      <a id="lnk-ai-cg-estudio" class="btn-ai" href="{url_ai}" data-model="{html.escape(modelo_efetivo, quote=True)}" data-model-mode="{html.escape(modelo_modo, quote=True)}" target="_blank" rel="noopener noreferrer">{label_btn}</a>
      <script>
        (function () {{
          var lnk = document.getElementById("lnk-ai-cg-estudio");
          var dataEl = document.getElementById("cg-estudio-pr-data");
          if (!lnk || !dataEl) return;

          function tentarBlurParent() {{
            try {{
              var pDoc = window.parent && window.parent.document;
              if (!pDoc) return;
              var ae = pDoc.activeElement;
              if (ae && (ae.tagName === "TEXTAREA" || ae.tagName === "INPUT") && typeof ae.blur === "function") {{
                ae.blur();
              }}
            }} catch (_) {{}}
          }}

          function sincronizarPedidoVivo() {{
            try {{
              var pDoc = window.parent && window.parent.document;
              if (!pDoc) return;
              var payload = JSON.parse(dataEl.textContent || "{{}}");
              var liveTxt = "";
              if (payload.modo_envio === "continuar") {{
                var ta = pDoc.querySelector('textarea[aria-label*="Peça à IA"]')
                  || pDoc.querySelector('textarea[placeholder*="Preencha os dados"]');
                if (ta && typeof ta.value === "string") liveTxt = ta.value.trim();
              }} else if (payload.modo_envio === "novo") {{
                var inp = pDoc.querySelector('input[aria-label*="Qual tema"]')
                  || pDoc.querySelector('input[placeholder*="resultado fiscal"]');
                if (inp && typeof inp.value === "string") liveTxt = inp.value.trim();
              }}
              if (!liveTxt || liveTxt === String(payload.pedido_usuario || "").trim()) return;

              var pTxt = String(payload.prompt || "");
              if (payload.modo_envio === "continuar") {{
                var mk = "PEDIDO DO USUÁRIO AGORA:\\n";
                var idx = pTxt.indexOf(mk);
                if (idx !== -1) {{
                  var after = idx + mk.length;
                  var endIdx = pTxt.indexOf("\\n\\n", after);
                  if (endIdx !== -1) {{
                    pTxt = pTxt.slice(0, after) + liveTxt + pTxt.slice(endIdx);
                  }}
                }}
              }} else if (payload.modo_envio === "novo") {{
                var mkN = "TEMA / OBJETIVO DO GRÁFICO: ";
                var idxN = pTxt.indexOf(mkN);
                if (idxN !== -1) {{
                  var afterN = idxN + mkN.length;
                  var endN = pTxt.indexOf("\\n", afterN);
                  if (endN !== -1) {{
                    pTxt = pTxt.slice(0, afterN) + liveTxt + pTxt.slice(endN);
                  }}
                }}
                payload.tema = liveTxt.slice(0, 80);
              }}
              payload.prompt = pTxt;
              payload.pedido_usuario = liveTxt;
              payload.sig = String(payload.sig || "sig") + "_" + Date.now();
              dataEl.textContent = JSON.stringify(payload);
            }} catch (_) {{}}
          }}

          lnk.addEventListener("pointerdown", tentarBlurParent, true);
          lnk.addEventListener("click", sincronizarPedidoVivo, true);
        }})();
      </script>
    </body>
    </html>
    """
    components.html(html_comp, height=58)


def renderizar_barra_rolagem_topo_tabela() -> None:
    """Adiciona uma barra de rolagem horizontal sincronizada no TOPO da tabela."""
    html_scroll = """
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="utf-8" />
      <style>
        body { margin: 0; padding: 0; background: transparent; overflow: hidden; }
        #top-scroll-wrap {
          width: 100%;
          height: 16px;
          overflow-x: auto;
          overflow-y: hidden;
          background: rgba(15, 23, 42, 0.72);
          border: 1px solid rgba(56, 189, 248, 0.25);
          border-radius: 6px;
        }
        #top-scroll-wrap::-webkit-scrollbar { height: 10px; }
        #top-scroll-wrap::-webkit-scrollbar-track { background: rgba(15, 23, 42, 0.85); border-radius: 6px; }
        #top-scroll-wrap::-webkit-scrollbar-thumb {
          background: rgba(56, 189, 248, 0.55);
          border-radius: 6px;
        }
        #top-scroll-wrap::-webkit-scrollbar-thumb:hover { background: rgba(56, 189, 248, 0.85); }
        #top-scroll-inner { height: 1px; }
      </style>
    </head>
    <body>
      <div id="top-scroll-wrap" title="Rolagem horizontal superior da tabela">
        <div id="top-scroll-inner"></div>
      </div>
      <script>
      (function() {
        var wrap = document.getElementById("top-scroll-wrap");
        var inner = document.getElementById("top-scroll-inner");
        var targetScroller = null;
        var syncingFromTop = false;
        var syncingFromBottom = false;

        function encontrarScrollerTabela() {
          try {
            var pDoc = window.parent.document;
            var all = pDoc.querySelectorAll(".dvn-scroller");
            if (all && all.length > 0) {
              return all[all.length - 1];
            }
          } catch(e) {}
          return null;
        }

        function atualizarLargura() {
          if (!targetScroller || !targetScroller.isConnected) {
            targetScroller = encontrarScrollerTabela();
            if (targetScroller && !targetScroller.dataset.cgTopSynced) {
              targetScroller.dataset.cgTopSynced = "1";
              targetScroller.addEventListener("scroll", function() {
                if (syncingFromTop) return;
                syncingFromBottom = true;
                wrap.scrollLeft = targetScroller.scrollLeft;
                requestAnimationFrame(function() { syncingFromBottom = false; });
              }, { passive: true });
            }
          }
          if (targetScroller) {
            var sw = targetScroller.scrollWidth || 0;
            var cw = targetScroller.clientWidth || 1;
            inner.style.width = Math.max(sw, cw) + "px";
          }
        }

        wrap.addEventListener("scroll", function() {
          if (syncingFromBottom || !targetScroller) return;
          syncingFromTop = true;
          targetScroller.scrollLeft = wrap.scrollLeft;
          requestAnimationFrame(function() { syncingFromTop = false; });
        }, { passive: true });

        setInterval(atualizarLargura, 400);
        setTimeout(atualizarLargura, 120);
      })();
      </script>
    </body>
    </html>
    """
    components.html(html_scroll, height=20)


def renderizar_tabela_estilizada_html(df_raw: pd.DataFrame, colunas: List[Dict[str, Any]]) -> None:
    """Renderiza tabela interativa dark-blue com badges de ano/None e valores negativos destacados."""
    ths: List[str] = []
    cols_meta: List[Tuple[str, Dict[str, Any], bool, bool]] = []
    for c in colunas:
        k = c["key"]
        if k not in df_raw.columns:
            continue
        lbl_esc = html.escape(str(c.get("label") or k))
        eh_ano = bool(re.search(r"\b(ano|anos|year|years|exercicio|safra)\b", f"{k} {c.get('label', '')}".lower()))
        eh_num = c.get("type") in ("number", "currency", "percent") and not eh_ano
        cls_al = "cg-num" if eh_num else "cg-txt"
        ths.append(f'<th class="{cls_al}">{lbl_esc}</th>')
        cols_meta.append((k, c, eh_ano, eh_num))

    trs: List[str] = []
    for row_vals in df_raw[[m[0] for m in cols_meta]].itertuples(index=False, name=None):
        tds: List[str] = []
        for idx_c, val in enumerate(row_vals):
            _, c_meta, eh_ano, eh_num = cols_meta[idx_c]
            cls_list = ["cg-num" if eh_num else "cg-txt"]
            v_is_na = val is None or (isinstance(val, float) and np.isnan(val)) or str(val).strip() == ""
            if v_is_na:
                cell_html = '<span class="cg-tbl-none-pill">None</span>'
            elif eh_ano:
                try:
                    num_y = float(val)
                    txt_y = str(int(round(num_y))) if abs(num_y - round(num_y)) < 1e-6 else str(val)
                except Exception:
                    txt_y = str(val)
                cell_html = f'<span class="cg-tbl-year-pill">{html.escape(txt_y)}</span>'
            elif c_meta.get("type") == "percent":
                try:
                    num_p = float(val)
                    if num_p < 0:
                        cls_list.append("cg-tbl-neg")
                    cell_html = html.escape(f"{num_p:.2f}%")
                except Exception:
                    cell_html = html.escape(str(val))
            elif c_meta.get("type") in ("currency", "number"):
                try:
                    num_v = float(val)
                    if num_v < 0:
                        cls_list.append("cg-tbl-neg")
                except Exception:
                    pass
                cell_html = html.escape(formatar_valor_kpi(val, c_meta))
            else:
                cell_html = html.escape(str(val))
            tds.append(f'<td class="{" ".join(cls_list)}">{cell_html}</td>')
        trs.append(f'<tr>{"".join(tds)}</tr>')

    html_tbl = (
        '<div class="cg-tbl-card"><div class="cg-tbl-scroll">'
        '<table class="cg-tbl">'
        f'<thead><tr>{"".join(ths)}</tr></thead>'
        f'<tbody>{"".join(trs)}</tbody>'
        '</table></div></div>'
    )
    st.markdown(html_tbl, unsafe_allow_html=True)


# ==============================================================================
# 6. CACHE & EXPORTAÇÃO (CSV, XLSX, JSON)
# ==============================================================================
@st.cache_data(show_spinner=False, max_entries=16)
def gerar_bytes_csv(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8-sig")


@st.cache_data(show_spinner=False, max_entries=16)
def gerar_bytes_excel(df: pd.DataFrame) -> bytes:
    buf = io.BytesIO()
    df_exp = df.copy()
    for col in df_exp.columns:
        if pd.api.types.is_datetime64tz_dtype(df_exp[col]):
            df_exp[col] = df_exp[col].dt.tz_localize(None)
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df_exp.to_excel(writer, index=False, sheet_name="Dados")
    return buf.getvalue()


def formatar_numero_abreviado(num: float, casas: int = 2) -> Tuple[float, str]:
    """Abrevia números grandes para mil, mi, bi, tri e quad automaticamente."""
    v_abs = abs(num)
    if v_abs >= 1e15:
        return round(num / 1e15, casas), "quad"
    if v_abs >= 1e12:
        return round(num / 1e12, casas), "tri"
    if v_abs >= 1e9:
        return round(num / 1e9, casas), "bi"
    if v_abs >= 1e6:
        return round(num / 1e6, casas), "mi"
    if v_abs >= 1e3:
        return round(num / 1e3, casas), "mil"
    return round(num, casas), ""


def _fmt_num_ptbr(n: float) -> str:
    a = abs(n)
    if a == 0:
        return "0,00"
    if a < 0.01:
        exp = -int(math.floor(math.log10(a)))
        dec = min(18, max(4, exp + 2))
        s = f"{n:,.{dec}f}".rstrip("0").rstrip(".")
    else:
        s = f"{n:,.2f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def _eh_coluna_ano(col_meta: Optional[Dict[str, Any]]) -> bool:
    if not col_meta:
        return False
    if col_meta.get("type") == "date":
        return True
    txt = f"{col_meta.get('key', '')} {col_meta.get('label', '')}".lower()
    return bool(re.search(r"\b(ano|anos|year|years|exercicio|safra)\b", txt))


def formatar_valor_kpi(val: Any, col_meta: Optional[Dict[str, Any]]) -> str:
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return "—"
    tipo = (col_meta or {}).get("type", "number")
    unidade = str((col_meta or {}).get("unidade") or "").strip()
    try:
        num = float(val)
    except Exception:
        return str(val)
    if _eh_coluna_ano(col_meta) and not unidade:
        return str(int(round(num))) if abs(num - round(num)) < 1e-6 else str(val)
    if tipo == "percent":
        return f"{_fmt_num_ptbr(num)}%"

    if tipo == "currency":
        moeda_sym, suf_u = extrair_moeda_e_sufixo(unidade)
        _, fator_u = extrair_escala_numerica(suf_u)
        if fator_u > 1.0:
            suf_txt = f" {suf_u}".rstrip() if suf_u else ""
            return f"{moeda_sym}{suf_txt} {_fmt_num_ptbr(num)}"
        num_abrev, suf_abrev = formatar_numero_abreviado(num, casas=2)
        suf_final = f" {suf_abrev}".rstrip() if suf_abrev else ""
        pref = moeda_sym if moeda_sym else "R$"
        return f"{pref}{suf_final} {_fmt_num_ptbr(num_abrev)}"

    _, fator_u = extrair_escala_numerica(unidade)
    if fator_u > 1.0:
        suf = f" {unidade}" if unidade else ""
        return f"{_fmt_num_ptbr(num)}{suf}"

    num_abrev, suf_abrev = formatar_numero_abreviado(num, casas=2)
    suf_final = f" {suf_abrev}".rstrip() if suf_abrev else ""
    resto_unid = f" {unidade}".rstrip() if unidade else ""
    return f"{_fmt_num_ptbr(num_abrev)}{suf_final}{resto_unid}"


# ==============================================================================
# 7. CONSTRUÇÃO DO GRÁFICO PLOTLY (COM ESCALAS, PROTEÇÕES E WEBGL)
# ==============================================================================
def _agregar_dataframe(df: pd.DataFrame, eixo_x: str, cols_y: List[str], agregacao: str) -> pd.DataFrame:
    if agregacao == "Nenhum (bruto)" or not eixo_x or eixo_x not in df.columns:
        return df

    cols_num_validas = [c for c in cols_y if c in df.columns and c != eixo_x]
    if not cols_num_validas:
        return df

    df_work = df[[eixo_x] + cols_num_validas].copy()
    for c in cols_num_validas:
        df_work[c] = pd.to_numeric(df_work[c], errors="coerce")

    mapa_agg = {
        "Soma": "sum",
        "Média": "mean",
        "Contagem": "count",
        "Máximo": "max",
        "Mínimo": "min",
    }
    fn = mapa_agg.get(agregacao, "sum")
    agrupado = df_work.groupby(eixo_x, dropna=False, sort=False)[cols_num_validas].agg(fn).reset_index()
    return agrupado


def _transformar_escala_serie(vals: pd.Series, escala: str) -> Tuple[pd.Series, Optional[str]]:
    s = pd.to_numeric(vals, errors="coerce")
    validos = s.dropna()
    if validos.empty:
        return s, None

    if escala == "Normalizado (0-100%)":
        vmin, vmax = validos.min(), validos.max()
        if vmax == vmin:
            return s.apply(lambda x: 50.0 if pd.notna(x) else np.nan), "Série constante normalizada para 50% (evitada divisão por zero)."
        return ((s - vmin) / (vmax - vmin)) * 100.0, None

    if escala == "Z-Score":
        std = validos.std(ddof=0)
        media = validos.mean()
        if std == 0 or pd.isna(std):
            return s.apply(lambda x: 0.0 if pd.notna(x) else np.nan), "Desvio padrão zero na série (Z-Score definido como 0)."
        return (s - media) / std, None

    if escala == "Base 100":
        primeiro = validos.iloc[0]
        if primeiro == 0 or pd.isna(primeiro):
            return s, "Primeiro valor é zero — não foi possível aplicar Base 100 nesta série."
        return (s / primeiro) * 100.0, None

    if escala == "% do Total":
        total = validos.sum()
        if total == 0 or pd.isna(total):
            return s, "Soma total é zero — não foi possível calcular % do Total."
        return (s / total) * 100.0, None

    return s, None


def calcular_dimensoes_ideais_grafico(qtd_pts: int, tem_barra_horiz: bool, eh_cartesiano: bool) -> Tuple[int, int]:
    n = max(1, int(qtd_pts))
    if not eh_cartesiano:
        return 500, 0
    if tem_barra_horiz:
        alt = max(380, min(4500, n * 24 + 130))
        return alt, 0
    alt = 480 if n <= 20 else (540 if n <= 60 else 600)
    larg = 0 if n <= 24 else min(4500, max(1100, n * 24))
    return alt, larg


def _calcular_variacao_yoy(
    df_plot: pd.DataFrame,
    col_y: str,
    eixo_x: str,
) -> Tuple[List[str], List[str], List[str]]:
    """Calcula variação % em relação ao período anterior (ordenada cronologicamente se Eixo X for numérico)."""
    n = len(df_plot)
    if n == 0 or col_y not in df_plot.columns:
        return ([""] * n, [""] * n, ["#CBD5E1"] * n)

    vals = pd.to_numeric(df_plot[col_y], errors="coerce")
    x_num = (
        pd.to_numeric(df_plot[eixo_x], errors="coerce")
        if (eixo_x and eixo_x in df_plot.columns)
        else pd.Series(dtype=float)
    )
    usar_ordem_x = (
        not x_num.empty
        and int(x_num.notna().sum()) >= max(2, int(n * 0.8))
        and int(x_num.nunique(dropna=True)) == int(x_num.notna().sum())
    )
    if usar_ordem_x:
        ordem_pos = x_num.sort_values(ascending=True, na_position="last", kind="mergesort").index
        vals_ord = vals.loc[ordem_pos]
        prev_ord = vals_ord.shift(1)
        pct_ord = pd.Series(index=ordem_pos, dtype=float)
        mask_ok = vals_ord.notna() & prev_ord.notna() & (prev_ord != 0)
        pct_ord.loc[mask_ok] = ((vals_ord.loc[mask_ok] - prev_ord.loc[mask_ok]) / prev_ord.loc[mask_ok].abs()) * 100.0
        pcts = pct_ord.reindex(df_plot.index)
    else:
        prev = vals.shift(1)
        pcts = pd.Series(index=df_plot.index, dtype=float)
        mask_ok = vals.notna() & prev.notna() & (prev != 0)
        pcts.loc[mask_ok] = ((vals.loc[mask_ok] - prev.loc[mask_ok]) / prev.loc[mask_ok].abs()) * 100.0

    plain_list: List[str] = []
    hover_list: List[str] = []
    cores_list: List[str] = []
    for v in pcts.tolist():
        if v is None or pd.isna(v) or not math.isfinite(float(v)):
            plain_list.append("")
            hover_list.append("")
            cores_list.append("#CBD5E1")
            continue
        fv = float(v)
        if abs(fv) < 0.05:
            plain_list.append("0,0%")
            hover_list.append(" · <span style='color:#94A3B8'><b>= 0,0%</b> vs ant.</span>")
            cores_list.append("#94A3B8")
        elif fv > 0:
            t = f"+{fv:,.0f}%".replace(",", ".") if abs(fv) >= 100 else f"+{fv:.1f}%".replace(".", ",")
            plain_list.append(t)
            hover_list.append(f" · <span style='color:#4ADE80'><b>▲ {t}</b> vs ant.</span>")
            cores_list.append("#4ADE80")
        else:
            t = f"{fv:,.0f}%".replace(",", ".") if abs(fv) >= 100 else f"{fv:.1f}%".replace(".", ",")
            plain_list.append(t)
            hover_list.append(f" · <span style='color:#FB7185'><b>▼ {t}</b> vs ant.</span>")
            cores_list.append("#FB7185")
    return plain_list, hover_list, cores_list


def construir_figura_plotly(
    df_base: pd.DataFrame,
    estudio: Dict[str, Any],
    cfg: Dict[str, Any],
) -> Tuple[go.Figure, List[str], bool]:
    avisos: List[str] = []
    alerta_escala_diferente = False

    col_map = {c["key"]: c for c in (estudio.get("colunas") or [])}
    eixo_x = cfg.get("eixo_x") or ""
    series = cfg.get("series") or []
    escala = cfg.get("escala") or "Bruto"
    agregacao = cfg.get("agregacao") or "Nenhum (bruto)"
    ord_graf = cfg.get("ordenacao_grafico") or "Ordem da tabela"
    top_n = int(cfg.get("top_n") or 0)
    mostrar_rotulos = bool(cfg.get("mostrar_rotulos"))
    mostrar_media = bool(cfg.get("mostrar_media"))
    conectar_lacunas = bool(cfg.get("conectar_lacunas", True))
    range_slider = bool(cfg.get("range_slider"))
    modo_rolagem_celular = bool(cfg.get("modo_rolagem_celular"))
    mostrar_todos_x = bool(cfg.get("mostrar_todos_x"))
    auto_dimensoes = bool(cfg.get("auto_dimensoes"))
    altura = int(cfg.get("altura") or 480)
    largura = int(cfg.get("largura") or 0)
    filtro_cats = cfg.get("filtro_categorias") or []

    if df_base.empty or not eixo_x or eixo_x not in df_base.columns or not series:
        fig_vazia = go.Figure()
        fig_vazia.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            title="Selecione um Eixo X e pelo menos uma série para visualizar o gráfico.",
            height=340,
        )
        return fig_vazia, avisos, False

    df_plot = df_base.copy()
    ent_col = cfg.get("entidade_coluna") or ""
    ent_vals_cfg = cfg.get("entidade_valores")
    if isinstance(ent_vals_cfg, list):
        ent_vals: List[str] = []
        for _ev in ent_vals_cfg:
            _evs = str(_ev or "").strip()
            if _evs and _evs != "(Todos)" and _evs not in ent_vals:
                ent_vals.append(_evs)
    else:
        ent_val_leg = str(cfg.get("entidade_valor") or "").strip()
        ent_vals = [ent_val_leg] if (ent_val_leg and ent_val_leg != "(Todos)") else []

    ent_mostrar_todos = bool(cfg.get("entidade_mostrar_todos", False))
    if ent_col and ent_col in df_plot.columns and not ent_vals and not ent_mostrar_todos:
        fig_pausa = go.Figure()
        fig_pausa.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=220,
            meta={"cg_qtd_regs_plotados": 0},
        )
        return fig_pausa, [], False

    if ent_col and ent_col in df_plot.columns and ent_vals:
        df_plot = df_plot[df_plot[ent_col].astype(str).str.strip().isin(ent_vals)]
    if filtro_cats:
        df_plot = df_plot[df_plot[eixo_x].astype(str).isin([str(x) for x in filtro_cats])]

    if (
        not ent_vals
        and agregacao == "Nenhum (bruto)"
        and len(df_plot) > 1500
        and eixo_x in df_plot.columns
        and df_plot[eixo_x].nunique() < len(df_plot) * 0.5
    ):
        fig_guard = go.Figure()
        fig_guard.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=260,
            meta={"cg_qtd_regs_plotados": 0},
        )
        return (
            fig_guard,
            [
                f"Existem **{len(df_plot)} registros brutos** sem filtro de país/entidade. "
                "Para evitar travar o navegador, selecione **1 ou mais itens** acima ou escolha um agrupamento "
                "(ex.: **Média** ou **Soma**) em **Eixo X → Agrupar Eixo X por**."
            ],
            False,
        )

    cols_y = [s["coluna"] for s in series if s.get("coluna") in df_plot.columns]
    if not cols_y:
        fig_vazia = go.Figure()
        fig_vazia.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        return fig_vazia, ["Nenhuma coluna Y válida selecionada."], False

    modo_multi_ent = bool(ent_col and ent_col in df_plot.columns and len(ent_vals) >= 2)
    ord_x = cfg.get("ordenacao_eixo_x") or "Ordem da tabela"
    series_com_ordem = [
        s for s in series
        if s.get("coluna") in df_plot.columns and s.get("ordem") in ("↑ Crescente", "↓ Decrescente")
    ]

    def _ordenar_df_coluna(df_in: pd.DataFrame, col_name: str, asc: bool) -> pd.DataFrame:
        tipo_c = (col_map.get(col_name) or {}).get("type", "")
        if pd.api.types.is_numeric_dtype(df_in[col_name]) or tipo_c in ("number", "currency", "percent"):
            return df_in.sort_values(
                by=col_name,
                ascending=asc,
                na_position="last",
                kind="mergesort",
                key=lambda ser: pd.to_numeric(ser, errors="coerce"),
            )
        return df_in.sort_values(
            by=col_name,
            ascending=asc,
            na_position="last",
            kind="mergesort",
            key=lambda ser: ser.map(_norm_txt_filtro),
        )

    paleta_ents = [
        "#38BDF8", "#4ADE80", "#F472B6", "#FBBF24",
        "#A78BFA", "#FB7185", "#2DD4BF", "#FB923C",
        "#60A5FA", "#C084FC", "#A3E635", "#E879F9",
    ]
    tracos_linhas_multi = ["solid", "dash", "dot", "dashdot"]
    simbolos_multi = ["circle", "diamond", "square", "triangle-up", "cross", "star"]
    dfs_por_ent: Dict[str, pd.DataFrame] = {}
    dfs_por_ent_raw: Dict[str, pd.DataFrame] = {}
    x_cats_unif: List[str] = []
    qtd_regs_meta = 0

    if modo_multi_ent:
        x_vistos: Dict[str, Any] = {}
        for _en in ent_vals:
            _dfe = df_plot[df_plot[ent_col].astype(str).str.strip() == _en].copy()
            if _dfe.empty:
                continue
            _dfe = _agregar_dataframe(_dfe, eixo_x, cols_y, agregacao)
            dfs_por_ent_raw[_en] = _dfe
            for _xv in _dfe[eixo_x].tolist():
                _xs = str(_xv)
                if _xs not in x_vistos:
                    x_vistos[_xs] = _xv

        x_cats_unif = list(x_vistos.keys())
        total_apos_agg = len(x_cats_unif)

        if series_com_ordem and dfs_por_ent_raw:
            s_ord = series_com_ordem[0]
            col_sort = s_ord["coluna"]
            asc_s = s_ord["ordem"] == "↑ Crescente"
            df_ord_aux = pd.concat(list(dfs_por_ent_raw.values()), ignore_index=True)
            df_ord_aux["__x_str__"] = df_ord_aux[eixo_x].astype(str)
            medias_ord = pd.to_numeric(df_ord_aux[col_sort], errors="coerce").groupby(df_ord_aux["__x_str__"]).mean()
            x_cats_unif = sorted(
                x_cats_unif,
                key=lambda k: (pd.isna(medias_ord.get(k)), float(medias_ord.get(k)) if pd.notna(medias_ord.get(k)) else 0.0),
                reverse=not asc_s,
            )
        elif ord_graf in ("Decrescente (Maior → Menor)", "Crescente (Menor → Maior)") and cols_y and dfs_por_ent_raw:
            col_sort = cols_y[0]
            asc_g = ord_graf == "Crescente (Menor → Maior)"
            df_ord_aux = pd.concat(list(dfs_por_ent_raw.values()), ignore_index=True)
            df_ord_aux["__x_str__"] = df_ord_aux[eixo_x].astype(str)
            medias_ord = pd.to_numeric(df_ord_aux[col_sort], errors="coerce").groupby(df_ord_aux["__x_str__"]).mean()
            x_cats_unif = sorted(
                x_cats_unif,
                key=lambda k: (pd.isna(medias_ord.get(k)), float(medias_ord.get(k)) if pd.notna(medias_ord.get(k)) else 0.0),
                reverse=not asc_g,
            )
        elif x_cats_unif:
            _x_nums = pd.to_numeric(pd.Series(x_cats_unif), errors="coerce")
            eh_x_num = int(_x_nums.notna().sum()) >= max(2, int(len(x_cats_unif) * 0.8))
            if ord_x in ("↑ Crescente", "↓ Decrescente"):
                asc_x = ord_x == "↑ Crescente"
                if eh_x_num:
                    x_cats_unif = sorted(
                        x_cats_unif,
                        key=lambda k: (pd.isna(pd.to_numeric(k, errors="coerce")), float(pd.to_numeric(k, errors="coerce")) if pd.notna(pd.to_numeric(k, errors="coerce")) else 0.0),
                        reverse=not asc_x,
                    )
                else:
                    x_cats_unif = sorted(x_cats_unif, key=_norm_txt_filtro, reverse=not asc_x)
            elif eh_x_num:
                x_cats_unif = sorted(
                    x_cats_unif,
                    key=lambda k: (pd.isna(pd.to_numeric(k, errors="coerce")), float(pd.to_numeric(k, errors="coerce")) if pd.notna(pd.to_numeric(k, errors="coerce")) else 0.0),
                )

        if top_n > 0 and len(x_cats_unif) > top_n:
            x_cats_unif = x_cats_unif[:top_n]
        set_x_keep = set(x_cats_unif)

        for _en, _dfe in dfs_por_ent_raw.items():
            _dfe_f = _dfe[_dfe[eixo_x].astype(str).isin(set_x_keep)].copy()
            if _dfe_f[eixo_x].astype(str).is_unique and x_cats_unif:
                _dfe_f["__x_str__"] = _dfe_f[eixo_x].astype(str)
                _dfe_f = _dfe_f.set_index("__x_str__").reindex(x_cats_unif).reset_index()
                _dfe_f[eixo_x] = _dfe_f["__x_str__"]
                _dfe_f = _dfe_f.drop(columns=["__x_str__"])
                _dfe_f[ent_col] = _en
            elif x_cats_unif:
                _ord_map = {k: i for i, k in enumerate(x_cats_unif)}
                _dfe_f["__x_ord__"] = _dfe_f[eixo_x].astype(str).map(_ord_map)
                _dfe_f = _dfe_f.sort_values("__x_ord__", kind="mergesort").drop(columns=["__x_ord__"])
            dfs_por_ent[_en] = _dfe_f
            qtd_regs_meta += int(len(_dfe[_dfe[eixo_x].astype(str).isin(set_x_keep)]))

        qtd_plotada = len(x_cats_unif)
        x_vals = pd.Series(x_cats_unif)
    else:
        df_plot = _agregar_dataframe(df_plot, eixo_x, cols_y, agregacao)
        total_apos_agg = len(df_plot)

        if series_com_ordem:
            s_ord = series_com_ordem[0]
            col_sort = s_ord["coluna"]
            asc_s = s_ord["ordem"] == "↑ Crescente"
            df_plot = _ordenar_df_coluna(df_plot, col_sort, asc_s)
        elif ord_x in ("↑ Crescente", "↓ Decrescente") and eixo_x in df_plot.columns:
            asc_x = ord_x == "↑ Crescente"
            df_plot = _ordenar_df_coluna(df_plot, eixo_x, asc_x)
        elif ord_graf in ("Decrescente (Maior → Menor)", "Crescente (Menor → Maior)") and cols_y:
            col_sort = cols_y[0]
            df_plot = _ordenar_df_coluna(df_plot, col_sort, ord_graf == "Crescente (Menor → Maior)")

        if top_n > 0 and len(df_plot) > top_n:
            df_plot = df_plot.head(top_n)

        qtd_plotada = len(df_plot)
        qtd_regs_meta = qtd_plotada
        x_vals = df_plot[eixo_x].astype(str) if df_plot[eixo_x].dtype == object else df_plot[eixo_x]

    tipos_series = [s.get("tipo", "Barras Verticais") for s in series]
    tipo_principal = tipos_series[0]
    tem_barra_horiz = any(t == "Barras Horizontais" for t in tipos_series)
    eh_cartesiano_pre = tipo_principal not in ("Pizza", "Rosca", "Treemap", "Funil", "Radar", "Boxplot", "Histograma")
    if auto_dimensoes:
        altura, largura = calcular_dimensoes_ideais_grafico(qtd_plotada, tem_barra_horiz, eh_cartesiano_pre)

    if modo_multi_ent and tipo_principal in ("Pizza", "Rosca", "Treemap", "Funil", "Heatmap"):
        avisos.append("Para comparar vários países/entidades lado a lado com mais clareza, experimente usar **Linhas**, **Barras Verticais**, **Barras Horizontais** ou **Radar**.")

    if tipo_principal in ("Pizza", "Rosca"):
        s0 = series[0]
        y_vals = pd.to_numeric(df_plot[s0["coluna"]], errors="coerce").fillna(0).clip(lower=0)
        fig = go.Figure(
            data=[
                go.Pie(
                    labels=x_vals,
                    values=y_vals,
                    hole=0.48 if tipo_principal == "Rosca" else 0.0,
                    textinfo="label+percent" if not mostrar_rotulos else "label+value+percent",
                )
            ]
        )
    elif tipo_principal == "Treemap":
        s0 = series[0]
        y_vals = pd.to_numeric(df_plot[s0["coluna"]], errors="coerce").fillna(0).clip(lower=0)
        fig = go.Figure(
            data=[
                go.Treemap(
                    labels=x_vals,
                    parents=[""] * len(x_vals),
                    values=y_vals,
                    textinfo="label+value+percent root",
                )
            ]
        )
    elif tipo_principal == "Funil":
        s0 = series[0]
        y_vals = pd.to_numeric(df_plot[s0["coluna"]], errors="coerce").fillna(0)
        fig = go.Figure(data=[go.Funnel(y=x_vals, x=y_vals, textinfo="value+percent initial")])
    elif tipo_principal == "Radar":
        fig = go.Figure()
        if modo_multi_ent and dfs_por_ent:
            for idx_ent, (ent_nome, df_ent) in enumerate(dfs_por_ent.items()):
                cor_ent = paleta_ents[idx_ent % len(paleta_ents)]
                x_ent = df_ent[eixo_x].astype(str)
                for idx_s, s in enumerate(series):
                    col_y = s["coluna"]
                    if col_y not in df_ent.columns:
                        continue
                    y_trans, av = _transformar_escala_serie(df_ent[col_y], escala)
                    if av and idx_ent == 0:
                        avisos.append(av)
                    lbl = (col_map.get(col_y) or {}).get("label", col_y)
                    nome_r = ent_nome if len(series) == 1 else f"{ent_nome} — {lbl}"
                    fig.add_trace(
                        go.Scatterpolar(
                            r=y_trans,
                            theta=x_ent,
                            fill="toself",
                            name=nome_r,
                            line=dict(color=cor_ent, dash=tracos_linhas_multi[idx_s % len(tracos_linhas_multi)]),
                        )
                    )
        else:
            for s in series:
                col_y = s["coluna"]
                if col_y not in df_plot.columns:
                    continue
                y_trans, av = _transformar_escala_serie(df_plot[col_y], escala)
                if av:
                    avisos.append(av)
                lbl = (col_map.get(col_y) or {}).get("label", col_y)
                fig.add_trace(
                    go.Scatterpolar(
                        r=y_trans,
                        theta=x_vals,
                        fill="toself",
                        name=lbl,
                        line=dict(color=s.get("cor", "#38BDF8")),
                    )
                )
        fig.update_layout(polar=dict(bgcolor="rgba(15, 23, 42, 0.45)"))
    elif tipo_principal == "Heatmap":
        z_cols = [s["coluna"] for s in series if s["coluna"] in df_plot.columns]
        z_mat = []
        y_labels = []
        for c in z_cols:
            y_trans, av = _transformar_escala_serie(df_plot[c], escala if escala != "Bruto" else "Normalizado (0-100%)")
            if av:
                avisos.append(av)
            z_mat.append(y_trans.tolist())
            y_labels.append((col_map.get(c) or {}).get("label", c))
        fig = go.Figure(
            data=[
                go.Heatmap(
                    z=z_mat,
                    x=x_vals.tolist(),
                    y=y_labels,
                    colorscale="Viridis",
                )
            ]
        )
    elif tipo_principal == "Boxplot":
        fig = go.Figure()
        if modo_multi_ent and dfs_por_ent:
            for idx_ent, (ent_nome, df_ent) in enumerate(dfs_por_ent.items()):
                cor_ent = paleta_ents[idx_ent % len(paleta_ents)]
                for s in series:
                    col_y = s["coluna"]
                    if col_y not in df_ent.columns:
                        continue
                    lbl = (col_map.get(col_y) or {}).get("label", col_y)
                    fig.add_trace(
                        go.Box(
                            y=pd.to_numeric(df_ent[col_y], errors="coerce"),
                            name=ent_nome if len(series) == 1 else f"{ent_nome} — {lbl}",
                            marker_color=cor_ent,
                        )
                    )
        else:
            for s in series:
                col_y = s["coluna"]
                if col_y not in df_plot.columns:
                    continue
                lbl = (col_map.get(col_y) or {}).get("label", col_y)
                fig.add_trace(
                    go.Box(
                        y=pd.to_numeric(df_plot[col_y], errors="coerce"),
                        name=lbl,
                        marker_color=s.get("cor", "#38BDF8"),
                    )
                )
    elif tipo_principal == "Histograma":
        fig = go.Figure()
        if modo_multi_ent and dfs_por_ent:
            for idx_ent, (ent_nome, df_ent) in enumerate(dfs_por_ent.items()):
                cor_ent = paleta_ents[idx_ent % len(paleta_ents)]
                for s in series:
                    col_y = s["coluna"]
                    if col_y not in df_ent.columns:
                        continue
                    lbl = (col_map.get(col_y) or {}).get("label", col_y)
                    fig.add_trace(
                        go.Histogram(
                            x=pd.to_numeric(df_ent[col_y], errors="coerce"),
                            name=ent_nome if len(series) == 1 else f"{ent_nome} — {lbl}",
                            marker_color=cor_ent,
                            opacity=0.62,
                        )
                    )
        else:
            for s in series:
                col_y = s["coluna"]
                if col_y not in df_plot.columns:
                    continue
                lbl = (col_map.get(col_y) or {}).get("label", col_y)
                fig.add_trace(
                    go.Histogram(
                        x=pd.to_numeric(df_plot[col_y], errors="coerce"),
                        name=lbl,
                        marker_color=s.get("cor", "#38BDF8"),
                        opacity=0.78,
                    )
                )
        fig.update_layout(barmode="overlay")
    elif tipo_principal == "Barras Horizontais" and len(series) == 1 and not modo_multi_ent:
        s0 = series[0]
        y_trans, av = _transformar_escala_serie(df_plot[s0["coluna"]], escala)
        if av:
            avisos.append(av)
        lbl = (col_map.get(s0["coluna"]) or {}).get("label", s0["coluna"])
        cor_eixo_esq = s0.get("cor") or "#38BDF8"
        lbl_eixo_esq = lbl
        tipo_eixo_esq = (col_map.get(s0["coluna"]) or {}).get("type", "")
        cor_eixo_dir = ""
        lbl_eixo_dir = ""
        tipo_eixo_dir = ""
        cores_h = (
            [("#22C55E" if (pd.notna(v) and float(v) >= 0) else "#EF4444") for v in y_trans]
            if s0.get("colorir_por_sinal")
            else cor_eixo_esq
        )
        var_yoy_h = bool(s0.get("mostrar_var_yoy"))
        if var_yoy_h:
            var_plain_h, var_hover_h, var_cores_h = _calcular_variacao_yoy(df_plot, s0["coluna"], eixo_x)
            if mostrar_rotulos:
                meta_h = col_map.get(s0["coluna"])
                vals_fmt_h = y_trans.apply(lambda v: formatar_valor_kpi(v, meta_h) if pd.notna(v) else "").tolist()
                txt_h: Any = [f"{vf} ({vp})" if (vf and vp) else (vf or vp) for vf, vp in zip(vals_fmt_h, var_plain_h)]
                tfont_h: Optional[Dict[str, Any]] = None
            else:
                txt_h = var_plain_h
                tfont_h = dict(color=var_cores_h, size=10)
            bar_h_kw: Dict[str, Any] = dict(
                text=txt_h,
                textposition="outside" if not mostrar_rotulos else "auto",
                cliponaxis=False if not mostrar_rotulos else True,
                customdata=var_hover_h,
                hovertemplate="<b>%{y}</b><br>%{fullData.name}: <b>%{x}</b>%{customdata}<extra></extra>",
            )
            if tfont_h:
                bar_h_kw["textfont"] = tfont_h
        else:
            bar_h_kw = dict(
                text=y_trans.round(2) if mostrar_rotulos else None,
                textposition="auto" if mostrar_rotulos else None,
                hovertemplate="<b>%{y}</b><br>%{fullData.name}: <b>%{x}</b><extra></extra>",
            )
        fig = go.Figure(
            data=[
                go.Bar(
                    y=x_vals,
                    x=y_trans,
                    orientation="h",
                    name=lbl,
                    marker_color=cores_h,
                    **bar_h_kw,
                )
            ]
        )
        fig.update_yaxes(autorange="reversed")
    else:
        eixos_escolhidos = {s.get("eixo_y") or "Esquerdo" for s in series}
        usa_eixo_duplo = (not tem_barra_horiz) and (
            (escala == "Eixo Duplo")
            or ("Esquerdo" in eixos_escolhidos and "Direito" in eixos_escolhidos)
        )
        tem_barras_mix = any(t in ("Barras Verticais", "Barras Horizontais") for t in tipos_series)
        tem_linha_ou_disp = any(t in ("Linhas", "Dispersão", "Bolhas") for t in tipos_series)
        fig = make_subplots(specs=[[{"secondary_y": usa_eixo_duplo}]])
        usar_webgl = len(df_plot) > 1000
        ranges_unico: List[float] = []
        cor_eixo_esq = ""
        lbl_eixo_esq = ""
        tipo_eixo_esq = ""
        cor_eixo_dir = ""
        lbl_eixo_dir = ""
        tipo_eixo_dir = ""

        avisos_vistos_esc = set()
        itens_ent_plot = (
            list(dfs_por_ent.items())
            if (modo_multi_ent and dfs_por_ent)
            else [("", df_plot)]
        )
        ordem_nao_barra = [
            idx_nb for idx_nb, s_nb in enumerate(series)
            if s_nb.get("tipo", "Barras Verticais") not in ("Barras Verticais", "Barras Horizontais")
        ]

        for idx, s in enumerate(series):
            col_y = s.get("coluna")
            if col_y not in df_plot.columns:
                continue
            tipo_s = s.get("tipo", "Barras Verticais")
            cor_s_base = s.get("cor") or "#38BDF8"
            lbl = (col_map.get(col_y) or {}).get("label", col_y)
            pos_nb = ordem_nao_barra.index(idx) if idx in ordem_nao_barra else 0
            dash_s_multi = tracos_linhas_multi[pos_nb % len(tracos_linhas_multi)]
            symb_s_multi = simbolos_multi[pos_nb % len(simbolos_multi)]

            eixo_sec = False
            if usa_eixo_duplo:
                if "Esquerdo" in eixos_escolhidos and "Direito" in eixos_escolhidos:
                    eixo_sec = (s.get("eixo_y") == "Direito")
                else:
                    eixo_sec = (s.get("eixo_y") == "Direito") or (escala == "Eixo Duplo" and idx > 0 and s.get("eixo_y") != "Esquerdo")
                    if "Esquerdo" not in eixos_escolhidos and idx == 0:
                        eixo_sec = False

            if not eixo_sec:
                if not cor_eixo_esq:
                    cor_eixo_esq = cor_s_base
                    lbl_eixo_esq = lbl
                    tipo_eixo_esq = (col_map.get(col_y) or {}).get("type", "")
            else:
                if not cor_eixo_dir:
                    cor_eixo_dir = cor_s_base
                    lbl_eixo_dir = lbl
                    tipo_eixo_dir = (col_map.get(col_y) or {}).get("type", "")

            meta_s = col_map.get(col_y)
            var_yoy_ativo = bool(s.get("mostrar_var_yoy"))

            for idx_ent, (ent_nome, df_ent_cur) in enumerate(itens_ent_plot):
                if col_y not in df_ent_cur.columns:
                    continue
                if modo_multi_ent:
                    cor_s = paleta_ents[idx_ent % len(paleta_ents)]
                    nome_trace = ent_nome if len(series) == 1 else f"{ent_nome} — {lbl}"
                    x_cur = df_ent_cur[eixo_x].astype(str)
                else:
                    cor_s = cor_s_base
                    nome_trace = lbl
                    x_cur = x_vals

                y_trans, av = _transformar_escala_serie(df_ent_cur[col_y], escala)
                if av and (lbl, av) not in avisos_vistos_esc:
                    avisos.append(f"{lbl}: {av}")
                    avisos_vistos_esc.add((lbl, av))

                if not usa_eixo_duplo:
                    max_abs = pd.to_numeric(y_trans, errors="coerce").abs().max()
                    if pd.notna(max_abs) and max_abs > 0:
                        ranges_unico.append(float(max_abs))

                var_hover_s: Optional[List[str]] = None
                tfont_var: Optional[Dict[str, Any]] = None
                if var_yoy_ativo:
                    var_plain_s, var_hover_s, var_cores_s = _calcular_variacao_yoy(df_ent_cur, col_y, eixo_x)
                    if mostrar_rotulos:
                        vals_fmt_s = y_trans.apply(lambda v: formatar_valor_kpi(v, meta_s) if pd.notna(v) else "").tolist()
                        txt_lbl: Any = [
                            (f"{vf}<br>{vp}" if (vf and vp) else (vf or vp))
                            for vf, vp in zip(vals_fmt_s, var_plain_s)
                        ]
                    else:
                        txt_lbl = var_plain_s
                        tfont_var = dict(color=var_cores_s, size=9 if modo_multi_ent else 10)
                elif mostrar_rotulos:
                    txt_lbl = y_trans.apply(lambda v: formatar_valor_kpi(v, meta_s) if pd.notna(v) else "")
                else:
                    txt_lbl = None

                exibir_texto_s = bool(mostrar_rotulos or var_yoy_ativo)
                extra_txt_kw: Dict[str, Any] = {}
                if tfont_var and not usar_webgl:
                    extra_txt_kw["textfont"] = tfont_var
                if var_hover_s is not None:
                    extra_txt_kw["customdata"] = var_hover_s
                suf_ht = "%{customdata}" if var_hover_s is not None else ""

                cores_barras = (
                    [("#22C55E" if (pd.notna(v) and float(v) >= 0) else "#EF4444") for v in y_trans]
                    if (s.get("colorir_por_sinal") and not modo_multi_ent)
                    else cor_s
                )
                opacidade_barra = (0.76 if tem_linha_ou_disp else 0.90) if modo_multi_ent else (0.82 if tem_linha_ou_disp else 1.0)

                if tipo_s == "Barras Horizontais":
                    bar_pos_h = ("outside" if (var_yoy_ativo and not mostrar_rotulos) else "auto") if exibir_texto_s else None
                    fig.add_trace(
                        go.Bar(
                            y=x_cur,
                            x=y_trans,
                            orientation="h",
                            name=nome_trace,
                            marker=dict(color=cores_barras, opacity=opacidade_barra),
                            zorder=1,
                            text=txt_lbl,
                            textposition=bar_pos_h,
                            cliponaxis=False if (var_yoy_ativo and not mostrar_rotulos) else True,
                            hovertemplate=f"<b>%{{y}}</b><br>%{{fullData.name}}: <b>%{{x}}</b>{suf_ht}<extra></extra>",
                            **extra_txt_kw,
                        ),
                        secondary_y=eixo_sec,
                    )
                elif tipo_s == "Barras Verticais":
                    bar_pos_v = ("outside" if (var_yoy_ativo and not mostrar_rotulos) else "auto") if exibir_texto_s else None
                    fig.add_trace(
                        go.Bar(
                            x=x_cur,
                            y=y_trans,
                            name=nome_trace,
                            marker=dict(color=cores_barras, opacity=opacidade_barra),
                            zorder=1,
                            text=txt_lbl,
                            textposition=bar_pos_v,
                            cliponaxis=False if (var_yoy_ativo and not mostrar_rotulos) else True,
                            hovertemplate=f"<b>%{{x}}</b><br>%{{fullData.name}}: <b>%{{y}}</b>{suf_ht}<extra></extra>",
                            **extra_txt_kw,
                        ),
                        secondary_y=eixo_sec,
                    )
                elif tipo_s == "Área":
                    px_v, py_v = (y_trans, x_cur) if tem_barra_horiz else (x_cur, y_trans)
                    ht_v = (
                        f"<b>%{{y}}</b><br>%{{fullData.name}}: <b>%{{x}}</b>{suf_ht}<extra></extra>"
                        if tem_barra_horiz
                        else f"<b>%{{x}}</b><br>%{{fullData.name}}: <b>%{{y}}</b>{suf_ht}<extra></extra>"
                    )
                    line_area = dict(color=cor_s, width=2.4, dash=dash_s_multi) if modo_multi_ent else dict(color=cor_s, width=2.4)
                    fig.add_trace(
                        go.Scatter(
                            x=px_v,
                            y=py_v,
                            name=nome_trace,
                            mode="lines+text" if exibir_texto_s else "lines",
                            fill="tozerox" if tem_barra_horiz else "tozeroy",
                            line=line_area,
                            zorder=2,
                            text=txt_lbl,
                            textposition="middle right" if (exibir_texto_s and tem_barra_horiz) else ("top center" if exibir_texto_s else None),
                            connectgaps=conectar_lacunas,
                            hovertemplate=ht_v,
                            **({k: v for k, v in extra_txt_kw.items() if k != "textfont" or not usar_webgl}),
                        ),
                        secondary_y=eixo_sec,
                    )
                elif tipo_s in ("Dispersão", "Bolhas"):
                    scatter_cls = go.Scattergl if usar_webgl else go.Scatter
                    tamanhos = 10
                    if tipo_s == "Bolhas":
                        v_abs = pd.to_numeric(y_trans, errors="coerce").abs().fillna(1)
                        vmax_b = v_abs.max()
                        tamanhos = ((v_abs / vmax_b) * 32 + 8).tolist() if vmax_b > 0 else 14
                    px_v, py_v = (y_trans, x_cur) if tem_barra_horiz else (x_cur, y_trans)
                    ht_v = (
                        f"<b>%{{y}}</b><br>%{{fullData.name}}: <b>%{{x}}</b>{suf_ht}<extra></extra>"
                        if tem_barra_horiz
                        else f"<b>%{{x}}</b><br>%{{fullData.name}}: <b>%{{y}}</b>{suf_ht}<extra></extra>"
                    )
                    extra_z = {"zorder": 10} if not usar_webgl else {}
                    marker_disp = (
                        dict(color=cor_s, size=tamanhos, opacity=0.88, symbol=symb_s_multi)
                        if modo_multi_ent
                        else dict(color=cor_s, size=tamanhos, opacity=0.88)
                    )
                    fig.add_trace(
                        scatter_cls(
                            x=px_v,
                            y=py_v,
                            name=nome_trace,
                            mode="markers+text" if (exibir_texto_s and not usar_webgl) else "markers",
                            marker=marker_disp,
                            text=txt_lbl if not usar_webgl else None,
                            textposition="middle right" if (exibir_texto_s and tem_barra_horiz) else ("top center" if exibir_texto_s else None),
                            hovertemplate=ht_v,
                            **extra_z,
                            **extra_txt_kw,
                        ),
                        secondary_y=eixo_sec,
                    )
                else:
                    scatter_cls = go.Scattergl if usar_webgl else go.Scatter
                    px_v, py_v = (y_trans, x_cur) if tem_barra_horiz else (x_cur, y_trans)
                    ht_v = (
                        f"<b>%{{y}}</b><br>%{{fullData.name}}: <b>%{{x}}</b>{suf_ht}<extra></extra>"
                        if tem_barra_horiz
                        else f"<b>%{{x}}</b><br>%{{fullData.name}}: <b>%{{y}}</b>{suf_ht}<extra></extra>"
                    )
                    extra_z = {"zorder": 10} if not usar_webgl else {}
                    line_ln = (
                        dict(color=cor_s, width=(2.8 if tem_barras_mix else 2.5), dash=dash_s_multi)
                        if modo_multi_ent
                        else dict(color=cor_s, width=(3.0 if tem_barras_mix else 2.6))
                    )
                    marker_ln = (
                        dict(size=(7 if tem_barras_mix else 6), symbol=symb_s_multi, line=dict(color="#0B1120", width=1.0))
                        if modo_multi_ent
                        else dict(size=(7 if tem_barras_mix else 6))
                    )
                    fig.add_trace(
                        scatter_cls(
                            x=px_v,
                            y=py_v,
                            name=nome_trace,
                            mode="lines+markers+text" if (exibir_texto_s and not usar_webgl) else ("lines" if usar_webgl else "lines+markers"),
                            line=line_ln,
                            marker=marker_ln,
                            text=txt_lbl if not usar_webgl else None,
                            textposition="middle right" if (exibir_texto_s and tem_barra_horiz) else ("top center" if exibir_texto_s else None),
                            connectgaps=conectar_lacunas,
                            hovertemplate=ht_v,
                            **extra_z,
                            **extra_txt_kw,
                        ),
                        secondary_y=eixo_sec,
                    )

                if mostrar_media and idx == 0 and (not modo_multi_ent or len(itens_ent_plot) <= 3):
                    media_v = pd.to_numeric(y_trans, errors="coerce").mean()
                    if pd.notna(media_v):
                        lbl_med = f"Média ({ent_nome}): {media_v:.2f}" if modo_multi_ent else f"Média: {media_v:.2f}"
                        cor_med = cor_s if modo_multi_ent else "#FBBF24"
                        if tem_barra_horiz:
                            fig.add_vline(
                                x=float(media_v),
                                line_dash="dot",
                                line_color=cor_med,
                                annotation_text=lbl_med,
                                annotation_position="top right",
                            )
                        else:
                            fig.add_hline(
                                y=float(media_v),
                                line_dash="dot",
                                line_color=cor_med,
                                annotation_text=lbl_med,
                                annotation_position="top left",
                            )

        if tem_barra_horiz:
            fig.update_yaxes(autorange="reversed")

        if len(ranges_unico) >= 2 and escala == "Bruto" and not usa_eixo_duplo:
            if min(ranges_unico) > 0 and (max(ranges_unico) / min(ranges_unico)) >= 12.0:
                alerta_escala_diferente = True

        if escala == "Escala Logarítmica":
            if tem_barra_horiz:
                fig.update_xaxes(type="log")
            else:
                fig.update_yaxes(type="log", secondary_y=False)
        if range_slider and not tem_barra_horiz:
            fig.update_xaxes(rangeslider_visible=True)

    # Hover exato no item sob o mouse para barras horizontais, gráficos de 1 série (entidade única), especiais ou muitos pontos;
    # x unified quando há múltiplas séries ou múltiplas entidades verticais/linhas compartilhando o mesmo eixo X em volume leve.
    total_pts_hover = qtd_plotada * max(1, len(fig.data))
    if (
        tem_barra_horiz
        or (len(series) <= 1 and not modo_multi_ent)
        or qtd_plotada > 400
        or total_pts_hover > 2500
        or tipo_principal in ("Pizza", "Rosca", "Treemap", "Radar", "Heatmap", "Funil", "Boxplot", "Histograma", "Dispersão", "Bolhas")
    ):
        hover_mode = "closest"
    else:
        hover_mode = "x unified"

    pos_eixo_x = cfg.get("pos_eixo_x") or "Embaixo"
    pos_eixo_y = cfg.get("pos_eixo_y") or "Esquerdo"
    side_x = "top" if pos_eixo_x == "Em cima" else "bottom"
    side_y = "right" if pos_eixo_y == "Direito" else "left"

    titulo_base = str(cfg.get("titulo_grafico") or estudio.get("titulo") or "").strip()
    if modo_multi_ent and dfs_por_ent:
        ents_tit = list(dfs_por_ent.keys())
        if len(ents_tit) <= 4:
            pref_ent = ", ".join(ents_tit[:-1]) + f" e {ents_tit[-1]}"
        else:
            pref_ent = f"{', '.join(ents_tit[:3])} (+{len(ents_tit) - 3})"
        if pref_ent.lower() not in titulo_base.lower():
            titulo_base = f"{pref_ent}: {titulo_base}" if titulo_base else pref_ent
    elif ent_col and len(ent_vals) == 1:
        ent_val_t = ent_vals[0]
        if ent_val_t.lower() not in titulo_base.lower():
            titulo_base = f"{ent_val_t}: {titulo_base}" if titulo_base else ent_val_t
    subtitulo_cfg = str(cfg.get("subtitulo_grafico") or "").strip()
    if modo_multi_ent and dfs_por_ent:
        sub_reg = f"{len(dfs_por_ent)} comparados · {qtd_plotada} períodos ({qtd_regs_meta} registros)"
    else:
        sub_reg = (
            f"{qtd_plotada} de {total_apos_agg} registros"
            if qtd_plotada != total_apos_agg
            else f"{qtd_plotada} registros"
        )
    fontes_series_graf: List[str] = []
    for s_f in series:
        meta_sf = col_map.get(s_f.get("coluna") or "") or {}
        f_col = str(meta_sf.get("fonte") or "").strip()
        if f_col:
            item_f = f"{meta_sf.get('label', s_f.get('coluna'))}: {f_col}"
            if item_f not in fontes_series_graf:
                fontes_series_graf.append(item_f)
    fontes_est_graf = [str(f).strip() for f in (estudio.get("fontes") or []) if str(f).strip()]
    fontes_usar = fontes_series_graf if fontes_series_graf else fontes_est_graf
    data_ref_graf = str(estudio.get("data_referencia") or "").strip()
    fonte_rodape_txt = ""
    if fontes_usar:
        f_joined = " · ".join(fontes_usar)
        fonte_rodape_txt = f"Fonte(s): {f_joined}"
        if data_ref_graf and data_ref_graf.lower() not in f_joined.lower():
            fonte_rodape_txt += f" · Ref.: {data_ref_graf}"
    elif data_ref_graf:
        fonte_rodape_txt = f"Ref.: {data_ref_graf}"

    fonte_rodape_linhas: List[str] = []
    if fonte_rodape_txt:
        linha_cur = ""
        for pal_f in fonte_rodape_txt.split(" "):
            cand_f = f"{linha_cur} {pal_f}".strip() if linha_cur else pal_f
            if len(cand_f) > 105 and linha_cur:
                fonte_rodape_linhas.append(linha_cur)
                linha_cur = pal_f
            else:
                linha_cur = cand_f
        if linha_cur:
            fonte_rodape_linhas.append(linha_cur)
        if len(fonte_rodape_linhas) > 3:
            fonte_rodape_linhas = fonte_rodape_linhas[:3]
            fonte_rodape_linhas[-1] = fonte_rodape_linhas[-1][:100].rstrip() + "..."

    sub_linha = f"{subtitulo_cfg} · Exibindo {sub_reg}" if subtitulo_cfg else f"Exibindo {sub_reg}"
    titulo_texto = (
        f"{titulo_base}<br><span style='font-size:12px;color:#94A3B8;font-weight:500;'>{sub_linha}</span>"
        if titulo_base
        else f"<span style='font-size:12px;color:#94A3B8;font-weight:500;'>{sub_linha}</span>"
    )

    eh_cartesiano = tipo_principal not in ("Pizza", "Rosca", "Treemap", "Funil", "Radar", "Boxplot", "Histograma")
    exibir_todos_x_final = (
        (bool(cfg.get("mostrar_todos_x", True)) and (largura > 0 or qtd_plotada <= 250))
        or (largura > 0 and qtd_plotada > 0 and largura >= qtd_plotada * 16)
    )
    exibir_todos_y_horiz = (
        (bool(cfg.get("mostrar_todos_x", True)) and qtd_plotada <= 350)
        or (qtd_plotada > 0 and altura >= qtd_plotada * 16)
    )

    extra_rodape_px = (18 * len(fonte_rodape_linhas) + 20) if fonte_rodape_linhas else 0
    if tipo_principal in ("Pizza", "Rosca"):
        legend_cfg = dict(orientation="h", yanchor="top", y=-0.06, xanchor="center", x=0.5)
        pad_legenda = 20
        margem_topo = 80
        margem_baixo = 52 + extra_rodape_px
        altura_final = altura + extra_rodape_px
    else:
        qtd_series_leg = max(1, len(fig.data))
        if modo_multi_ent and qtd_series_leg > 4:
            linhas_leg_est = min(7, math.ceil(qtd_series_leg / 3))
        else:
            linhas_leg_est = 1 if qtd_series_leg <= 1 else (2 if qtd_series_leg <= 4 else 3)
        pad_legenda = 26 + linhas_leg_est * 24
        leg_font_kw = dict(font=dict(size=10.5)) if (modo_multi_ent and qtd_series_leg > 6) else {}
        if side_x == "top":
            legend_cfg = dict(orientation="h", yanchor="top", y=-0.12, xanchor="left", x=0, **leg_font_kw)
            margem_topo = 155 if (exibir_todos_x_final and not tem_barra_horiz) else 108
            margem_baixo = 58 + linhas_leg_est * 22 + extra_rodape_px
        else:
            legend_cfg = dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, **leg_font_kw)
            margem_topo = 78 + pad_legenda
            if tem_barra_horiz:
                margem_baixo = 68 + extra_rodape_px
            elif exibir_todos_x_final:
                margem_baixo = 130 + extra_rodape_px
            else:
                margem_baixo = 52 + extra_rodape_px
        altura_final = max(altura, altura + (linhas_leg_est - 1) * 20) + extra_rodape_px

    cats_lista = [str(v) for v in x_vals.tolist()]
    if eh_cartesiano:
        if tem_barra_horiz:
            fig.update_yaxes(
                categoryorder="array",
                categoryarray=cats_lista,
                autorange="reversed",
                side=side_y,
                automargin=True,
            )
            if exibir_todos_y_horiz:
                tam_f_y = 10 if altura >= qtd_plotada * 14 else 8
                fig.update_yaxes(tickmode="linear", dtick=1, tickfont=dict(size=tam_f_y))

            xk_args: Dict[str, Any] = dict(
                side=side_x,
                automargin=True,
                autorange=("reversed" if side_y == "right" else True),
            )
            if "cor_eixo_esq" in locals() and cor_eixo_esq:
                cor_eixo_x_draw = "#E2E8F0" if modo_multi_ent else cor_eixo_esq
                xk_args.update(
                    title_text=lbl_eixo_esq,
                    title_font=dict(color=cor_eixo_x_draw, size=12),
                    tickfont=dict(color=cor_eixo_x_draw),
                    linecolor=cor_eixo_x_draw,
                    showline=True,
                )
            fig.update_xaxes(**xk_args)
        else:
            fig.update_xaxes(
                categoryorder="array",
                categoryarray=cats_lista,
                side=side_x,
                automargin=True,
                showgrid=False,
            )
            if exibir_todos_x_final:
                tam_f_x = 10 if (largura > 0 and largura >= qtd_plotada * 16) else (8 if qtd_plotada > 90 else 9)
                fig.update_xaxes(
                    tickmode="linear",
                    dtick=1,
                    tickangle=(-90 if (largura == 0 and qtd_plotada > 80) else (-70 if side_x == "bottom" else -55)),
                    tickfont=dict(size=tam_f_x),
                )

            eh_esc_pct = escala in ("Normalizado (0-100%)", "% do Total")
            suf_y1 = "%" if (eh_esc_pct or (escala in ("Bruto", "Eixo Duplo", "Escala Logarítmica") and locals().get("tipo_eixo_esq") == "percent")) else None
            suf_y2 = "%" if (eh_esc_pct or (escala in ("Bruto", "Eixo Duplo", "Escala Logarítmica") and locals().get("tipo_eixo_dir") == "percent")) else None

            y_rev_kw = {"autorange": "reversed"} if side_x == "top" else {}
            if "usa_eixo_duplo" in locals() and usa_eixo_duplo:
                y1_kw: Dict[str, Any] = dict(
                    side="left",
                    automargin=True,
                    gridcolor="rgba(148, 163, 184, 0.14)",
                    zeroline=True,
                    zerolinecolor="rgba(148, 163, 184, 0.42)",
                    zerolinewidth=1.2,
                    **y_rev_kw,
                )
                if suf_y1:
                    y1_kw["ticksuffix"] = suf_y1
                if "cor_eixo_esq" in locals() and cor_eixo_esq:
                    cor_y1_draw = "#E2E8F0" if modo_multi_ent else cor_eixo_esq
                    y1_kw.update(
                        title_text=lbl_eixo_esq,
                        title_font=dict(color=cor_y1_draw, size=12),
                        tickfont=dict(color=cor_y1_draw),
                        linecolor=cor_y1_draw,
                        showline=True,
                    )
                fig.update_yaxes(secondary_y=False, **y1_kw)

                y2_kw: Dict[str, Any] = dict(side="right", automargin=True, showgrid=False, zeroline=False, **y_rev_kw)
                if suf_y2:
                    y2_kw["ticksuffix"] = suf_y2
                if "cor_eixo_dir" in locals() and cor_eixo_dir:
                    cor_y2_draw = "#CBD5E1" if modo_multi_ent else cor_eixo_dir
                    y2_kw.update(
                        title_text=lbl_eixo_dir,
                        title_font=dict(color=cor_y2_draw, size=12),
                        tickfont=dict(color=cor_y2_draw),
                        linecolor=cor_y2_draw,
                        showline=True,
                    )
                fig.update_yaxes(secondary_y=True, **y2_kw)
            else:
                eixos_esc_v = {s.get("eixo_y") or "Esquerdo" for s in series}
                lado_unico = "right" if (eixos_esc_v == {"Direito"} or side_y == "right") else "left"
                y1_kw = dict(
                    side=lado_unico,
                    automargin=True,
                    gridcolor="rgba(148, 163, 184, 0.14)",
                    zeroline=True,
                    zerolinecolor="rgba(148, 163, 184, 0.42)",
                    zerolinewidth=1.2,
                    **y_rev_kw,
                )
                if suf_y1:
                    y1_kw["ticksuffix"] = suf_y1
                if "cor_eixo_esq" in locals() and cor_eixo_esq:
                    cor_y1_draw = "#E2E8F0" if modo_multi_ent else cor_eixo_esq
                    y1_kw.update(
                        title_text=lbl_eixo_esq,
                        title_font=dict(color=cor_y1_draw, size=12),
                        tickfont=dict(color=cor_y1_draw),
                        linecolor=cor_y1_draw,
                        showline=True,
                    )
                fig.update_yaxes(**y1_kw)

    layout_kwargs: Dict[str, Any] = dict(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(15, 23, 42, 0.35)",
        title=dict(
            text=titulo_texto,
            font=dict(size=17),
            x=0.0,
            xanchor="left",
            y=0.985,
            yref="container",
            yanchor="top",
            automargin=True,
            pad=dict(t=8, b=pad_legenda if side_x != "top" else 10),
        ),
        hoverlabel=dict(
            bgcolor="#0F172A",
            bordercolor="#38BDF8",
            font=dict(color="#F8FAFC", size=12),
        ),
        height=altura_final,
        margin=dict(l=24, r=24, t=margem_topo, b=margem_baixo),
        legend=legend_cfg,
        dragmode=False if (modo_rolagem_celular or largura > 0) else "zoom",
        hovermode=hover_mode,
        transition_duration=0,
    )
    if modo_multi_ent and tipo_principal != "Histograma" and any(t in ("Barras Verticais", "Barras Horizontais") for t in tipos_series):
        layout_kwargs["barmode"] = "group"
        layout_kwargs["bargap"] = 0.18
        layout_kwargs["bargroupgap"] = 0.08
    if largura > 0:
        layout_kwargs["width"] = largura
        layout_kwargs["autosize"] = False
    meta_fig: Dict[str, Any] = {"cg_qtd_regs_plotados": int(qtd_regs_meta)}
    if fonte_rodape_txt:
        meta_fig["cg_fonte_rodape"] = fonte_rodape_txt
        meta_fig["cg_extra_rodape_px"] = extra_rodape_px
    layout_kwargs["meta"] = meta_fig

    fig.update_layout(**layout_kwargs)
    if fonte_rodape_linhas:
        fig.add_annotation(
            name="cg_fonte_rodape",
            text="<br>".join(html.escape(ln_f) for ln_f in fonte_rodape_linhas),
            xref="paper",
            yref="paper",
            x=0.0,
            y=0.0,
            yshift=-max(24, int(margem_baixo) - 8),
            xanchor="left",
            yanchor="bottom",
            showarrow=False,
            font=dict(size=10.5, color="#94A3B8"),
            align="left",
        )
    return fig, avisos, alerta_escala_diferente


# ==============================================================================
# 8. SEÇÕES MODULARES COM @st.fragment (ANTI-TRAVAMENTO & MOBILE-FRIENDLY)
# ==============================================================================
def filtrar_dataframe_busca_rapida(df: pd.DataFrame, busca_txt: str) -> pd.DataFrame:
    """Filtra por um ou múltiplos termos (separados por vírgula/;/| ou espaços)."""
    txt = str(busca_txt or "").strip()
    if not txt or df.empty:
        return df
    cols_busca = [c for c in df.columns if c != "_cg_rid"]
    if not cols_busca:
        return df

    serie_linhas = df[cols_busca].fillna("").astype(str).agg(" | ".join, axis=1).apply(_norm_txt_filtro)

    if any(sep in txt for sep in (",", ";", "|")):
        termos = [_norm_txt_filtro(p) for p in re.split(r"[,;|]+", txt)]
        termos = [t for t in termos if t]
        if not termos:
            return df
        mask = pd.Series(False, index=df.index)
        for t in termos:
            mask |= serie_linhas.str.contains(t, regex=False, na=False)
        return df[mask]

    frase = _norm_txt_filtro(txt)
    mask_frase = serie_linhas.str.contains(frase, regex=False, na=False)
    if mask_frase.any():
        return df[mask_frase]

    stopwords = {"do", "da", "de", "dos", "das", "e", "em", "no", "na"}
    palavras = [p for p in frase.split() if len(p) >= 2 and p not in stopwords]
    if len(palavras) > 1:
        mask_multi = pd.Series(False, index=df.index)
        for p in palavras:
            mask_multi |= serie_linhas.str.contains(p, regex=False, na=False)
        return df[mask_multi]

    return df[mask_frase]


@st.fragment
def _limpar_rid_linhas(linhas: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    saida = []
    for r in linhas:
        if isinstance(r, dict):
            c = dict(r)
            c.pop("_cg_rid", None)
            saida.append(c)
    return saida


def _reconciliar_edicao_tabela(
    draft: Dict[str, Any],
    res_ed: Any,
    ed_token: str,
    tem_filtro_ou_ord: bool,
) -> None:
    if not isinstance(res_ed, dict):
        return
    tok_ret = str(res_ed.get("session_token") or "")
    if not tok_ret.startswith(f"{ed_token}|"):
        return
    views_rids = draft.setdefault("views_rids", {})
    if tok_ret not in views_rids:
        return

    if isinstance(res_ed.get("colunas"), list):
        draft["colunas"] = res_ed["colunas"]
    if res_ed.get("dirty"):
        draft["dirty"] = True

    rows_ret = res_ed.get("dados")
    if not isinstance(rows_ret, list):
        return

    rids_enviados = set(views_rids[tok_ret])
    mapa_master = {r["_cg_rid"]: r for r in draft["dados_master"] if r.get("_cg_rid") is not None}
    mapa_ret: Dict[str, Dict[str, Any]] = {}
    novos_rids: List[str] = []

    for r in rows_ret:
        if not isinstance(r, dict):
            continue
        rid = r.get("_cg_rid")
        if rid is None:
            rid = f"new_{draft.get('next_rid', 1)}"
            draft["next_rid"] = int(draft.get("next_rid", 1)) + 1
            r = dict(r)
            r["_cg_rid"] = rid
        mapa_ret[rid] = dict(r)
        if rid not in mapa_master:
            novos_rids.append(rid)

    nova_master: List[Dict[str, Any]] = []
    if not tem_filtro_ou_ord and len(rids_enviados) == len(draft["dados_master"]):
        for r in rows_ret:
            if isinstance(r, dict) and r.get("_cg_rid") in mapa_ret:
                nova_master.append(mapa_ret[r["_cg_rid"]])
    else:
        for r_orig in draft["dados_master"]:
            rid = r_orig.get("_cg_rid")
            if rid in rids_enviados:
                if rid in mapa_ret:
                    nova_master.append(mapa_ret[rid])
            else:
                nova_master.append(r_orig)
        for rid_n in novos_rids:
            nova_master.append(mapa_ret[rid_n])
            draft.setdefault("pinned_rids", set()).add(rid_n)

    draft["dados_master"] = nova_master
    views_rids[tok_ret] = [r["_cg_rid"] for r in rows_ret if isinstance(r, dict) and r.get("_cg_rid") is not None]


def _auto_sincronizar_projeto_nuvem_se_ativo() -> None:
    auth_u = st.session_state.get("auth_user") or {}
    if not auth_u.get("modo_local") and st.session_state.get("projeto_atual_id"):
        ok_s, _ = salvar_projeto_supabase(criar_novo=False)
        if ok_s:
            st.toast("Sincronizado automaticamente na nuvem!", icon="☁️")


def renderizar_secao_tabela_e_kpis() -> None:
    est = st.session_state.get("estudio_atual")
    if not est:
        return

    bseq = st.session_state.get("bridge_seq", 1)
    modo_ed_ativo = bool(st.session_state.get("modo_edicao_tabela", False))
    ed_token = f"{bseq}_{st.session_state.get('_ed_session_seq', 1)}"

    colunas_base = est.get("colunas") or []
    dados_base = est.get("dados") or []
    if not colunas_base:
        st.info("Nenhuma coluna definida ainda.")
        return

    draft_at: Optional[Dict[str, Any]] = None
    if modo_ed_ativo:
        draft_at = st.session_state.get("_ed_draft")
        if not isinstance(draft_at, dict) or draft_at.get("token") != ed_token or not isinstance(draft_at.get("dados_master"), list):
            draft_at = {
                "token": ed_token,
                "dirty": False,
                "colunas": [dict(c) for c in colunas_base],
                "dados_master": [dict(r, _cg_rid=f"r_{i}") for i, r in enumerate(dados_base)],
                "next_rid": len(dados_base) + 1,
                "views_rids": {},
                "pinned_rids": set(),
                "last_view_sig": "",
                "last_tem_filtro": False,
            }
            st.session_state["_ed_draft"] = draft_at
        else:
            prev_res = st.session_state.get("cg_table_editor_main")
            _reconciliar_edicao_tabela(draft_at, prev_res, ed_token, bool(draft_at.get("last_tem_filtro", False)))

        colunas = draft_at["colunas"]
        dados_fonte_tabela = draft_at["dados_master"]
    else:
        colunas = colunas_base
        dados_fonte_tabela = dados_base

    df_orig = pd.DataFrame(dados_fonte_tabela)
    for c in colunas:
        if c["key"] not in df_orig.columns:
            df_orig[c["key"]] = None
    col_keys = [c["key"] for c in colunas]
    if modo_ed_ativo and "_cg_rid" in df_orig.columns:
        df_orig = df_orig[col_keys + ["_cg_rid"]]
    else:
        df_orig = df_orig[col_keys]
    col_map = {c["key"]: c for c in colunas}

    fontes_geral = [str(f).strip() for f in (est.get("fontes") or []) if str(f).strip()]
    cols_com_fonte = [c for c in colunas if str(c.get("fonte") or "").strip()]
    ref_txt_hdr = str(est.get("data_referencia") or "").strip() or "Não informada"
    resumo_fontes_lbl = " · ".join(
        [f"{c['label']}: {c['fonte']}" for c in cols_com_fonte[:4]]
        if cols_com_fonte
        else fontes_geral[:3]
    )
    if resumo_fontes_lbl:
        st.caption(f"📚 **Fontes:** {resumo_fontes_lbl} · **Ref.:** {ref_txt_hdr}")
    else:
        st.caption(f"📚 **Fontes:** Não informadas · **Ref.:** {ref_txt_hdr}")

    with st.expander("📚 Fontes e Data de Referência (detalhes por coluna)", expanded=False):
        st.write(f"**Data / Período de Referência:** {ref_txt_hdr}")
        if cols_com_fonte:
            st.markdown("**Fontes por indicador/coluna:**")
            for c_f in cols_com_fonte:
                st.markdown(f"- **{c_f['label']}:** {c_f['fonte']}")
        if fontes_geral:
            st.markdown("**Fontes gerais do conjunto de dados:**")
            for f in fontes_geral:
                st.markdown(f"- {f}")
        if not cols_com_fonte and not fontes_geral:
            st.caption("Nenhuma fonte listada para este conjunto de dados.")

    flt_salvo = st.session_state.get("filtros_ativos_resumo") or {}
    busca_key = f"flt_busca_geral_{bseq}"

    col_t1, col_t_undo, col_t2 = st.columns([2.45, 0.90, 1.25], vertical_alignment="center")
    with col_t1:
        ph_titulo_tbl = st.empty()
    with col_t_undo:
        ph_undo_tbl = st.empty()
    with col_t2:
        tgl_key = f"tgl_modo_edicao_{st.session_state.get('_tgl_ed_seq', 0)}"
        modo_ed = st.toggle("✏️ Modo Edição Direta", value=modo_ed_ativo, key=tgl_key)
        if modo_ed != modo_ed_ativo:
            if modo_ed:
                st.session_state["modo_edicao_tabela"] = True
                st.session_state["_ed_session_seq"] = st.session_state.get("_ed_session_seq", 1) + 1
                st.session_state["_ed_draft"] = None
                st.session_state["_confirmar_descarte_edicao"] = False
                st.session_state["_col_remover_confirmar"] = None
                st.session_state["_ed_painel_col_aberto"] = False
                st.rerun(scope="app")
            else:
                tem_pendencias = bool(
                    isinstance(draft_at, dict)
                    and draft_at.get("token") == ed_token
                    and draft_at.get("dirty")
                )
                if tem_pendencias:
                    st.session_state["_confirmar_descarte_edicao"] = True
                    st.session_state["_tgl_ed_seq"] = st.session_state.get("_tgl_ed_seq", 0) + 1
                    st.rerun()
                else:
                    st.session_state["modo_edicao_tabela"] = False
                    st.session_state["_ed_draft"] = None
                    st.session_state["_confirmar_descarte_edicao"] = False
                    st.session_state["_col_remover_confirmar"] = None
                    st.session_state["_ed_painel_col_aberto"] = False
                    st.rerun(scope="app")

    if st.session_state.get("_confirmar_descarte_edicao") and modo_ed_ativo:
        st.warning("⚠️ Você iniciou alterações na tabela que ainda não foram salvas. Deseja descartar as mudanças?")
        cd1, cd2 = st.columns(2)
        if cd1.button("🗑️ Sim, descartar mudanças", type="primary", use_container_width=True, key="btn_descartar_ed_tabela"):
            st.session_state["_confirmar_descarte_edicao"] = False
            st.session_state["modo_edicao_tabela"] = False
            st.session_state["_ed_draft"] = None
            st.session_state["_col_remover_confirmar"] = None
            st.session_state["_ed_painel_col_aberto"] = False
            st.session_state["_ed_session_seq"] = st.session_state.get("_ed_session_seq", 1) + 1
            st.session_state["_tgl_ed_seq"] = st.session_state.get("_tgl_ed_seq", 0) + 1
            st.rerun(scope="app")
        if cd2.button("✏️ Continuar editando", use_container_width=True, key="btn_continuar_ed_tabela"):
            st.session_state["_confirmar_descarte_edicao"] = False
            st.rerun()

    # Busca rápida + Ordenação (Crescente / Decrescente) logo acima da tabela
    c_busca, c_ord_col, c_ord_dir = st.columns([1.85, 1.75, 1.65], vertical_alignment="bottom")
    busca_txt = c_busca.text_input(
        "🔎 Busca rápida na tabela (múltiplos termos)",
        value=str(flt_salvo.get("busca_texto") or ""),
        placeholder="Ex: Brasil, Argentina, Japão (ou separe por espaço)...",
        key=busca_key,
        help="Digite um termo ou vários separados por vírgula/espaço (ex: 'Brasil, Argentina' ou 'Brasil argentina').",
    )

    ord_atual = st.session_state.get("ordenacao_atual") or {}
    opcoes_ord = ["(Ordem original)"] + col_keys
    idx_ord = opcoes_ord.index(ord_atual.get("coluna")) if ord_atual.get("coluna") in opcoes_ord else 0
    col_ord_sel = c_ord_col.selectbox(
        "↕️ Ordenar tabela por",
        options=opcoes_ord,
        index=idx_ord,
        format_func=lambda k: "(Ordem original)" if k == "(Ordem original)" else col_map[k]["label"],
        key=f"sel_ord_col_{bseq}",
    )
    dir_ord_sel = c_ord_dir.radio(
        "Ordem",
        options=["desc", "asc"],
        index=0 if ord_atual.get("direcao", "desc") == "desc" else 1,
        format_func=lambda d: "↓ Decrescente" if d == "desc" else "↑ Crescente",
        horizontal=True,
        key=f"sel_ord_dir_{bseq}",
    )

    col_ord_norm = "" if col_ord_sel == "(Ordem original)" else col_ord_sel
    if col_ord_norm != (ord_atual.get("coluna") or "") or dir_ord_sel != (ord_atual.get("direcao") or "desc"):
        nova_ord = {"coluna": col_ord_norm, "direcao": dir_ord_sel}
        st.session_state["ordenacao_atual"] = nova_ord
        if nova_ord["coluna"]:
            registrar_changelog(f"Ordenou a tabela por '{col_map[nova_ord['coluna']]['label']}' ({dir_ord_sel})")

    # Barra compacta de Moeda e Escala (mil, mi, bi, tri, quad) integrada logo acima da tabela
    cols_moeda = [c for c in colunas if c.get("type") == "currency"]
    cols_escala_alvo = cols_moeda + [c for c in colunas if c.get("type") == "number"]
    if cols_escala_alvo:
        op_moedas = ["(Manter moeda)"] + [sym for sym, _, _ in MOEDAS_SUPORTE]
        lbl_moedas = {"(Manter moeda)": "(Manter moeda)"}
        lbl_moedas.update({sym: f"{sym} ({nome.split(' (')[0]})" for sym, _, nome in MOEDAS_SUPORTE})

        op_escalas = [cod for _, cod, _ in ESCALAS_UNIDADE]
        lbl_escalas = {cod: lbl_e for lbl_e, cod, _ in ESCALAS_UNIDADE}
        fator_escalas = {cod: fat_e for _, cod, fat_e in ESCALAS_UNIDADE}

        keys_esc_alvo = [c["key"] for c in cols_escala_alvo]
        tem_moedas = len(cols_moeda) > 0

        m_cols = st.columns([1.9, 1.3, 1.35, 1.45, 0.95, 1.4] if tem_moedas else [2.3, 1.7, 1.6, 1.2], vertical_alignment="bottom")
        col_m_sel = m_cols[0].selectbox(
            "💱 Moeda / Escala da coluna",
            options=keys_esc_alvo,
            format_func=lambda k: f"{col_map[k]['label']} [{col_map[k].get('unidade') or ('R$' if col_map[k]['type'] == 'currency' else 'unid.')}]",
            key=f"moeda_col_sel_compact_{bseq}",
        )
        eh_col_moeda = col_map[col_m_sel].get("type") == "currency"
        if eh_col_moeda:
            moeda_at, suf_at = extrair_moeda_e_sufixo(col_map[col_m_sel].get("unidade", ""))
        else:
            moeda_at, suf_at = "", str(col_map[col_m_sel].get("unidade") or "")
        _, fator_at = extrair_escala_numerica(suf_at)

        op_modo_conv = [
            "🔄 Converter números",
            "🏷️ Só mudar rótulo",
        ]

        if tem_moedas:
            moeda_dest = m_cols[1].selectbox(
                "Para moeda",
                options=op_moedas,
                index=0,
                format_func=lambda s: lbl_moedas.get(s, s),
                key=f"moeda_dest_compact_{col_m_sel}_{bseq}",
            )
            escala_dest = m_cols[2].selectbox(
                "Escala",
                options=op_escalas,
                index=0,
                format_func=lambda c: lbl_escalas.get(c, c),
                key=f"moeda_esc_compact_{col_m_sel}_{bseq}",
            )
            modo_conv_sel = m_cols[3].selectbox(
                "Ação nos números",
                options=op_modo_conv,
                index=0,
                key=f"moeda_conv_compact_{col_m_sel}_{bseq}",
                help="'Converter números' multiplica/divide pelo câmbio e escala (ex: R$ 29.170 bi → R$ 29,17 tri). 'Só mudar rótulo' altera apenas o texto da unidade sem mexer nos números (útil se o valor já está em trilhões e só faltou escrever 'tri').",
            )
            conv_m = modo_conv_sel == "🔄 Converter números"
            btn_ap_col = m_cols[4]
            btn_ap_todas = m_cols[5]
        else:
            moeda_dest = "(Manter moeda)"
            escala_dest = m_cols[1].selectbox(
                "Escala",
                options=op_escalas,
                index=0,
                format_func=lambda c: lbl_escalas.get(c, c),
                key=f"moeda_esc_compact_{col_m_sel}_{bseq}",
            )
            modo_conv_sel = m_cols[2].selectbox(
                "Ação nos números",
                options=op_modo_conv,
                index=0,
                key=f"moeda_conv_compact_{col_m_sel}_{bseq}",
                help="'Converter números' multiplica/divide pela escala escolhida. 'Só mudar rótulo' altera apenas o texto da unidade sem mexer nos números.",
            )
            conv_m = modo_conv_sel == "🔄 Converter números"
            btn_ap_col = m_cols[3]
            btn_ap_todas = None

        col_ano_det = detectar_coluna_ano(colunas, est.get("dados") or []) if tem_moedas else None
        modo_cambio_sel = "atual"
        if tem_moedas and conv_m and moeda_dest != "(Manter moeda)" and col_ano_det:
            op_cambio_hist = [
                ("media_anual", "📊 Média anual de cada ano (Recomendado p/ PIB e fluxos)"),
                ("fechamento_anual", "🏁 Fechamento de cada ano — 31/12 (Recomendado p/ dívida/estoques)"),
                ("atual", "⚡ Cotação única atual (mesmo câmbio em todos os anos)"),
            ]
            cods_ch = [o[0] for o in op_cambio_hist]
            lbls_ch = {o[0]: o[1] for o in op_cambio_hist}
            ch_atual = st.session_state.get("moeda_modo_cambio", "media_anual")
            idx_ch = cods_ch.index(ch_atual) if ch_atual in cods_ch else 0
            ch_c1, ch_c2 = st.columns([2.6, 2.4], vertical_alignment="center")
            modo_cambio_sel = ch_c1.selectbox(
                "📅 Critério de câmbio por ano",
                options=cods_ch,
                index=idx_ch,
                format_func=lambda c: lbls_ch.get(c, c),
                key=f"moeda_modo_cambio_{bseq}",
                help=(
                    "Usa a coluna de ano detectada na tabela para converter cada registro com a taxa "
                    "daquele próprio ano. US$ ↔ R$ usa a PTAX oficial do Banco Central do Brasil; "
                    "demais moedas usam a API Frankfurter (bancos centrais)."
                ),
            )
            st.session_state["moeda_modo_cambio"] = modo_cambio_sel
            lbl_col_ano = col_map.get(col_ano_det, {}).get("label", col_ano_det)
            ch_c2.caption(
                f"Coluna temporal detectada: **{lbl_col_ano}** · "
                + ("PTAX oficial (BCB) p/ US$ ↔ R$ · Frankfurter p/ demais moedas" if modo_cambio_sel != "atual" else "A mesma cotação de hoje será aplicada a todos os anos.")
            )

        bkp_moeda_all = (est.get("sugestoes") or {}).get("_backup_moeda_orig") or {}
        if not isinstance(bkp_moeda_all, dict):
            bkp_moeda_all = {}
        bkp_col_sel = bkp_moeda_all.get(col_m_sel) if isinstance(bkp_moeda_all.get(col_m_sel), dict) else None

        if bkp_col_sel or bkp_moeda_all:
            if bkp_col_sel and len(bkp_moeda_all) > 1:
                rb_info, rb_col, rb_all = st.columns([2.6, 1.35, 1.25], vertical_alignment="center")
            elif bkp_col_sel:
                rb_info, rb_col = st.columns([3.5, 1.6], vertical_alignment="center")
                rb_all = None
            else:
                rb_info, rb_all = st.columns([3.5, 1.6], vertical_alignment="center")
                rb_col = None

            if bkp_col_sel:
                un_orig_lbl = str(bkp_col_sel.get("unidade") or "original")
                rb_info.caption(f"💾 Original salvo: **{bkp_col_sel.get('label', col_m_sel)}** (`{un_orig_lbl}`) — conversões usam sempre o valor exato original.")
            else:
                rb_info.caption(f"💾 {len(bkp_moeda_all)} coluna(s) com backup da moeda original salvo no projeto.")

            if rb_col is not None and bkp_col_sel:
                un_orig_btn = str(bkp_col_sel.get("unidade") or "original")
                if rb_col.button(f"↩️ Voltar p/ original ({un_orig_btn})", use_container_width=True, key=f"moeda_btn_rest_col_{bseq}"):
                    salvar_snapshot_undo(f"Antes de restaurar moeda original de '{col_map[col_m_sel]['label']}'")
                    if modo_ed_ativo and draft_at:
                        est["colunas"] = [dict(c) for c in draft_at["colunas"]]
                        est["dados"] = _limpar_rid_linhas(draft_at["dados_master"])
                    ok_r, un_r = restaurar_moeda_original_coluna(est, col_m_sel)
                    if ok_r:
                        st.session_state["estudio_atual"] = normalizar_payload_estudio(est)
                        registrar_changelog(f"Restaurou valores e unidade originais ({un_r}) de '{col_map[col_m_sel]['label']}'")
                        st.session_state.pop("_ultimo_cambio_info", None)
                        st.session_state["_ed_draft"] = None
                        st.session_state["_ed_session_seq"] = st.session_state.get("_ed_session_seq", 1) + 1
                        st.session_state["bridge_seq"] += 1
                        st.session_state["_graf_wseq"] = st.session_state.get("_graf_wseq", 1) + 1
                        _auto_sincronizar_projeto_nuvem_se_ativo()
                        st.toast(f"Valores originais ({un_r}) restaurados com precisão exata!", icon="↩️")
                        st.rerun(scope="app")

            if rb_all is not None and bkp_moeda_all:
                if rb_all.button("↩️ Restaurar todas originais", use_container_width=True, key=f"moeda_btn_rest_all_{bseq}"):
                    salvar_snapshot_undo("Antes de restaurar todas as moedas originais")
                    if modo_ed_ativo and draft_at:
                        est["colunas"] = [dict(c) for c in draft_at["colunas"]]
                        est["dados"] = _limpar_rid_linhas(draft_at["dados_master"])
                    qtd_r = 0
                    for k_bkp in list(bkp_moeda_all.keys()):
                        ok_ri, _ = restaurar_moeda_original_coluna(est, k_bkp)
                        if ok_ri:
                            qtd_r += 1
                    if qtd_r > 0:
                        st.session_state["estudio_atual"] = normalizar_payload_estudio(est)
                        registrar_changelog(f"Restaurou valores e moedas originais em {qtd_r} coluna(s)")
                        st.session_state.pop("_ultimo_cambio_info", None)
                        st.session_state["_ed_draft"] = None
                        st.session_state["_ed_session_seq"] = st.session_state.get("_ed_session_seq", 1) + 1
                        st.session_state["bridge_seq"] += 1
                        st.session_state["_graf_wseq"] = st.session_state.get("_graf_wseq", 1) + 1
                        _auto_sincronizar_projeto_nuvem_se_ativo()
                        st.toast(f"{qtd_r} coluna(s) restaurada(s) para o valor original!", icon="↩️")
                        st.rerun(scope="app")

        info_cambio_ant = st.session_state.get("_ultimo_cambio_info")
        if isinstance(info_cambio_ant, dict) and info_cambio_ant.get("msg"):
            st.caption(info_cambio_ant["msg"])

        def _resolver_anos_tabela(dados_lista: List[Dict[str, Any]], col_a: Optional[str]) -> List[int]:
            if not col_a:
                return []
            return sorted({a for r in dados_lista if (a := _extrair_ano_linha(r.get(col_a))) is not None})

        def _resumir_taxas_amostra(mapa_tx: Dict[int, float]) -> str:
            if not mapa_tx:
                return ""
            ys = sorted(mapa_tx.keys())
            if len(ys) == 1:
                picks = ys
            elif len(ys) == 2:
                picks = [ys[0], ys[-1]]
            else:
                picks = [ys[0], ys[len(ys) // 2], ys[-1]]
            return " · ".join(f"{y}: {mapa_tx[y]:.2f}".replace(".", ",") for y in picks)

        if btn_ap_col.button("Aplicar", type="primary", use_container_width=True, key=f"moeda_btn_ap_compact_{bseq}"):
            mudar_moeda = eh_col_moeda and moeda_dest != "(Manter moeda)"
            mudar_escala = escala_dest != "__KEEP__"
            if not mudar_moeda and not mudar_escala:
                st.toast("Escolha uma moeda ou escala para aplicar na coluna.", icon="ℹ️")
            else:
                salvar_snapshot_undo(f"Antes de alterar moeda/escala de '{col_map[col_m_sel]['label']}'")
                if modo_ed_ativo and draft_at:
                    est["colunas"] = [dict(c) for c in draft_at["colunas"]]
                    est["dados"] = _limpar_rid_linhas(draft_at["dados_master"])

                bkp_base = _garantir_backup_moeda_col(est, col_m_sel) if conv_m else _obter_backup_moeda_col(est, col_m_sel)
                if conv_m and bkp_base:
                    un_base = str(bkp_base.get("unidade") or "")
                    if eh_col_moeda:
                        moeda_base_conv, suf_base_conv = extrair_moeda_e_sufixo(un_base)
                    else:
                        moeda_base_conv, suf_base_conv = "", un_base
                    esc_base_cod, fator_base_conv = extrair_escala_numerica(suf_base_conv)
                    moeda_alvo = (moeda_dest if mudar_moeda else moeda_at) if eh_col_moeda else None
                    suf_alvo = escala_dest if mudar_escala else suf_base_conv
                    voltando_ao_orig = (
                        (not eh_col_moeda or moeda_alvo == moeda_base_conv)
                        and (suf_alvo == suf_base_conv or suf_alvo == esc_base_cod)
                    )
                    if voltando_ao_orig:
                        restaurar_moeda_original_coluna(est, col_m_sel)
                        st.session_state["estudio_atual"] = normalizar_payload_estudio(est)
                        registrar_changelog(f"Voltou '{col_map[col_m_sel]['label']}' para unidade original ({un_base or 'sem escala'})")
                        st.session_state.pop("_ultimo_cambio_info", None)
                        st.session_state["_ed_draft"] = None
                        st.session_state["_ed_session_seq"] = st.session_state.get("_ed_session_seq", 1) + 1
                        st.session_state["bridge_seq"] += 1
                        st.session_state["_graf_wseq"] = st.session_state.get("_graf_wseq", 1) + 1
                        _auto_sincronizar_projeto_nuvem_se_ativo()
                        st.toast(f"'{col_map[col_m_sel]['label']}' restaurado para o valor original exato!", icon="↩️")
                        st.rerun(scope="app")
                    _reaplicar_valores_backup_sem_remover(est, col_m_sel, bkp_base)
                    moeda_calc_orig = moeda_base_conv
                    fator_calc_orig = fator_base_conv
                else:
                    moeda_alvo = (moeda_dest if mudar_moeda else moeda_at) if eh_col_moeda else None
                    suf_alvo = escala_dest if mudar_escala else None
                    moeda_calc_orig = moeda_at
                    fator_calc_orig = fator_at

                fator_esc_m = (fator_calc_orig / fator_escalas[suf_alvo]) if (conv_m and suf_alvo is not None and fator_escalas.get(suf_alvo, 0) > 0) else 1.0

                taxas_ano_m: Optional[Dict[int, float]] = None
                fonte_ch_desc = ""
                if conv_m and eh_col_moeda and moeda_alvo and moeda_calc_orig != moeda_alvo:
                    if modo_cambio_sel in ("media_anual", "fechamento_anual") and col_ano_det:
                        anos_tbl = _resolver_anos_tabela(est.get("dados") or [], col_ano_det)
                        with st.spinner("Consultando câmbio histórico oficial..."):
                            taxas_ano_m, fonte_ch_desc = obter_taxas_cambio_historicas(moeda_calc_orig, moeda_alvo, anos_tbl, modo_cambio_sel)
                        taxa_m = float(obter_taxa_cambio_aprox(moeda_calc_orig, moeda_alvo))
                    else:
                        taxa_m = float(obter_taxa_cambio_aprox(moeda_calc_orig, moeda_alvo))
                        fonte_ch_desc = f"cotação atual ({taxa_m})"
                else:
                    taxa_m = 1.0

                aplicar_troca_moeda_coluna(
                    est,
                    col_m_sel,
                    moeda_alvo,
                    suf_alvo,
                    conv_m,
                    taxa_m,
                    fator_esc_m,
                    modo_cambio=modo_cambio_sel if taxas_ano_m else "atual",
                    col_ano=col_ano_det if taxas_ano_m else None,
                    taxas_por_ano=taxas_ano_m,
                )
                st.session_state["estudio_atual"] = normalizar_payload_estudio(est)
                nova_un_txt = next((c.get("unidade", "") for c in st.session_state["estudio_atual"]["colunas"] if c["key"] == col_m_sel), "")
                det_fonte = f" via {fonte_ch_desc}" if fonte_ch_desc else ""
                registrar_changelog(f"Alterou unidade de '{col_map[col_m_sel]['label']}' para '{nova_un_txt or 'sem escala'}'{det_fonte}")
                if taxas_ano_m and fonte_ch_desc:
                    am_txt = _resumir_taxas_amostra(taxas_ano_m)
                    st.session_state["_ultimo_cambio_info"] = {
                        "msg": f"✅ Última conversão ({col_map[col_m_sel]['label']} · {moeda_calc_orig} → {moeda_alvo}): {fonte_ch_desc}" + (f" · ex.: {am_txt}" if am_txt else "")
                    }
                else:
                    st.session_state.pop("_ultimo_cambio_info", None)
                st.session_state["_ed_draft"] = None
                st.session_state["_ed_session_seq"] = st.session_state.get("_ed_session_seq", 1) + 1
                st.session_state["bridge_seq"] += 1
                st.session_state["_graf_wseq"] = st.session_state.get("_graf_wseq", 1) + 1
                _auto_sincronizar_projeto_nuvem_se_ativo()
                st.toast(f"'{col_map[col_m_sel]['label']}' atualizado para '{nova_un_txt or 'sem escala'}'!", icon="💱")
                st.rerun(scope="app")

        if btn_ap_todas is not None and tem_moedas:
            if btn_ap_todas.button(
                "🌐 Moeda em todas",
                use_container_width=True,
                key=f"moeda_btn_all_compact_{bseq}",
                help="Aplica a moeda escolhida em 'Para moeda' a todas as colunas de moeda de uma vez, preservando a escala individual de cada coluna (ex.: PIB Total em tri e PIB per Capita em unidade).",
            ):
                if moeda_dest == "(Manter moeda)":
                    st.toast("Selecione uma moeda em 'Para moeda' para aplicar em todas as colunas monetárias.", icon="ℹ️")
                else:
                    salvar_snapshot_undo(f"Antes de aplicar moeda {moeda_dest} em todas as colunas de moeda")
                    if modo_ed_ativo and draft_at:
                        est["colunas"] = [dict(c) for c in draft_at["colunas"]]
                        est["dados"] = _limpar_rid_linhas(draft_at["dados_master"])

                    anos_tbl_all = _resolver_anos_tabela(est.get("dados") or [], col_ano_det) if (conv_m and modo_cambio_sel in ("media_anual", "fechamento_anual") and col_ano_det) else []
                    cache_hist_all: Dict[str, Tuple[Dict[int, float], str]] = {}
                    ultima_desc_all = ""
                    ultimo_mapa_all: Dict[int, float] = {}
                    with st.spinner("Convertendo colunas monetárias..."):
                        for cm in cols_moeda:
                            k_cm = cm["key"]
                            if conv_m:
                                bkp_i = _garantir_backup_moeda_col(est, k_cm)
                                if bkp_i:
                                    m_orig_i, _ = extrair_moeda_e_sufixo(str(bkp_i.get("unidade") or ""))
                                    if m_orig_i == moeda_dest:
                                        restaurar_moeda_original_coluna(est, k_cm)
                                        continue
                                    _reaplicar_valores_backup_sem_remover(est, k_cm, bkp_i)
                                else:
                                    m_orig_i, _ = extrair_moeda_e_sufixo(cm.get("unidade", ""))
                            else:
                                m_orig_i, _ = extrair_moeda_e_sufixo(cm.get("unidade", ""))

                            if conv_m and m_orig_i != moeda_dest:
                                if anos_tbl_all:
                                    if m_orig_i not in cache_hist_all:
                                        cache_hist_all[m_orig_i] = obter_taxas_cambio_historicas(m_orig_i, moeda_dest, anos_tbl_all, modo_cambio_sel)
                                    tx_mapa_i, desc_i = cache_hist_all[m_orig_i]
                                    tx_i = float(obter_taxa_cambio_aprox(m_orig_i, moeda_dest))
                                    ultima_desc_all = desc_i
                                    ultimo_mapa_all = tx_mapa_i
                                    aplicar_troca_moeda_coluna(
                                        est, k_cm, moeda_dest, None, True, tx_i, 1.0,
                                        modo_cambio=modo_cambio_sel, col_ano=col_ano_det, taxas_por_ano=tx_mapa_i,
                                    )
                                else:
                                    tx_i = float(obter_taxa_cambio_aprox(m_orig_i, moeda_dest))
                                    aplicar_troca_moeda_coluna(est, k_cm, moeda_dest, None, True, tx_i, 1.0)
                            else:
                                aplicar_troca_moeda_coluna(est, k_cm, moeda_dest, None, False, 1.0, 1.0)

                    st.session_state["estudio_atual"] = normalizar_payload_estudio(est)
                    det_all = f" via {ultima_desc_all}" if ultima_desc_all else ""
                    registrar_changelog(f"Aplicou moeda {moeda_dest} em todas as colunas de moeda (mantendo escala de cada coluna){det_all}")
                    if ultimo_mapa_all and ultima_desc_all:
                        am_all = _resumir_taxas_amostra(ultimo_mapa_all)
                        st.session_state["_ultimo_cambio_info"] = {
                            "msg": f"✅ Última conversão em todas (→ {moeda_dest}): {ultima_desc_all}" + (f" · ex.: {am_all}" if am_all else "")
                        }
                    else:
                        st.session_state.pop("_ultimo_cambio_info", None)
                    st.session_state["_ed_draft"] = None
                    st.session_state["_ed_session_seq"] = st.session_state.get("_ed_session_seq", 1) + 1
                    st.session_state["bridge_seq"] += 1
                    st.session_state["_graf_wseq"] = st.session_state.get("_graf_wseq", 1) + 1
                    _auto_sincronizar_projeto_nuvem_se_ativo()
                    st.toast(f"Moeda {moeda_dest} aplicada em todas as colunas monetárias!", icon="🌐")
                    st.rerun(scope="app")

    df_filtrado = df_orig.copy()
    if busca_txt and busca_txt.strip():
        df_filtrado = filtrar_dataframe_busca_rapida(df_filtrado, busca_txt)

    if col_ord_norm and col_ord_norm in df_filtrado.columns and not df_filtrado.empty:
        tipo_ord_c = (col_map.get(col_ord_norm) or {}).get("type", "")
        ser_ord = df_filtrado[col_ord_norm]
        ser_num_ord = pd.to_numeric(ser_ord, errors="coerce")
        qtd_nao_vazios = int(ser_ord.map(lambda v: v is not None and not (isinstance(v, float) and np.isnan(v)) and str(v).strip() != "").sum())
        eh_ord_num = (
            pd.api.types.is_numeric_dtype(ser_ord)
            or tipo_ord_c in ("number", "currency", "percent")
            or (qtd_nao_vazios > 0 and int(ser_num_ord.notna().sum()) >= max(1, int(qtd_nao_vazios * 0.7)))
        )
        df_filtrado = df_filtrado.sort_values(
            by=col_ord_norm,
            ascending=(dir_ord_sel == "asc"),
            na_position="last",
            kind="mergesort",
            key=(
                (lambda ser: pd.to_numeric(ser, errors="coerce"))
                if eh_ord_num
                else (lambda ser: ser.map(lambda v: None if (v is None or (isinstance(v, float) and np.isnan(v)) or str(v).strip() == "") else _norm_txt_filtro(v)))
            ),
        )

    qtd_tot_reg = len(df_orig)
    qtd_flt_reg = len(df_filtrado)
    txt_cont_tbl = (
        f"{qtd_flt_reg} de {qtd_tot_reg} registros"
        if qtd_flt_reg != qtd_tot_reg
        else f"{qtd_tot_reg} registros"
    )
    ph_titulo_tbl.markdown(
        f'<div class="cg-tbl-header">'
        f'<span class="cg-tbl-title">📋 Tabela Interativa</span>'
        f'<span class="cg-tbl-count-pill">{txt_cont_tbl}</span>'
        f'</div>',
        unsafe_allow_html=True,
    )

    st.session_state["filtros_ativos_resumo"] = {
        "busca_texto": busca_txt.strip() if busca_txt else "",
    }
    df_para_cache = df_filtrado.drop(columns=["_cg_rid"], errors="ignore")
    st.session_state["_df_filtrado_cache"] = df_para_cache

    column_cfg = {}
    for idx, c in enumerate(colunas):
        k = c["key"]
        lbl = c["label"]
        unid = c.get("unidade") or ""
        pinned = idx == 0
        if c["type"] == "currency":
            column_cfg[k] = st.column_config.TextColumn(
                lbl,
                pinned=pinned,
                help=f"Valores monetários abreviados ({unid or 'R$'})",
            )
        elif c["type"] == "percent":
            column_cfg[k] = st.column_config.NumberColumn(lbl, format="%.2f%%", pinned=pinned)
        elif c["type"] == "number":
            column_cfg[k] = st.column_config.TextColumn(
                lbl,
                pinned=pinned,
                help=f"Valores numéricos ({unid})" if unid else "Valores numéricos",
            )
        else:
            column_cfg[k] = st.column_config.TextColumn(lbl, pinned=pinned)

    # Formata números grandes na exibição da tabela estática
    df_exibicao_tabela = df_para_cache.copy()
    for c in colunas:
        k = c["key"]
        if k in df_exibicao_tabela.columns and c["type"] in ("currency", "number"):
            df_exibicao_tabela[k] = df_exibicao_tabela[k].apply(
                lambda v, meta_c=c: formatar_valor_kpi(v, meta_c) if pd.notna(v) and v != "" else ""
            )

    if modo_ed_ativo and draft_at is not None:
        colunas_ed = draft_at["colunas"]
        dados_ed_master = draft_at["dados_master"]
        dirty_ed = bool(draft_at.get("dirty"))

        col_map_ed = {c["key"]: c for c in colunas_ed}
        col_keys_ed = [c["key"] for c in colunas_ed]

        k_rem_pend = st.session_state.get("_col_remover_confirmar")
        if k_rem_pend and k_rem_pend in col_map_ed:
            lbl_rem_pend = col_map_ed[k_rem_pend]["label"]
            st.warning(f"⚠️ Tem certeza que deseja remover definitivamente a coluna **'{lbl_rem_pend}'**?")
            rc_ok, rc_cancel = st.columns(2)
            if rc_ok.button("✅ Sim, remover coluna", type="primary", use_container_width=True, key="btn_conf_rem_col_direta"):
                salvar_snapshot_undo(f"Antes de remover coluna '{lbl_rem_pend}'")
                novas_cols_rem = [c for c in colunas_ed if c["key"] != k_rem_pend]
                novos_dados_rem = _limpar_rid_linhas(dados_ed_master)
                for r in novos_dados_rem:
                    r.pop(k_rem_pend, None)
                est["colunas"] = [dict(c) for c in novas_cols_rem]
                est["dados"] = novos_dados_rem
                limpar_referencias_quebradas()
                registrar_changelog(f"Removeu definitivamente a coluna '{lbl_rem_pend}' — NÃO recriar")
                st.session_state["_col_remover_confirmar"] = None
                st.session_state["_ed_draft"] = None
                st.session_state["_ed_session_seq"] = st.session_state.get("_ed_session_seq", 1) + 1
                st.session_state["bridge_seq"] += 1
                st.session_state["_graf_wseq"] = st.session_state.get("_graf_wseq", 1) + 1
                _auto_sincronizar_projeto_nuvem_se_ativo()
                st.toast(f"Coluna '{lbl_rem_pend}' removida!", icon="🗑️")
                st.rerun(scope="app")
            if rc_cancel.button("✖️ Cancelar remoção", use_container_width=True, key="btn_canc_rem_col_direta"):
                st.session_state["_col_remover_confirmar"] = None
                st.rerun()

        if st.session_state.get("_ed_painel_col_aberto"):
            with st.expander("🔧 Alterar Tipo / Moeda / Unidade da Coluna", expanded=True):
                h_p1, h_p2 = st.columns([4, 1], vertical_alignment="center")
                h_p1.caption("Altere o tipo de dado, moeda ou unidade da coluna selecionada:")
                if h_p2.button("✖️ Fechar", use_container_width=True, key="btn_fechar_painel_col"):
                    st.session_state["_ed_painel_col_aberto"] = False
                    st.rerun()

                k_pref = st.session_state.get("_ed_painel_col_key") or ""
                idx_pref = col_keys_ed.index(k_pref) if k_pref in col_keys_ed else 0
                r1, r2, r3 = st.columns([2, 1.3, 1.3], vertical_alignment="bottom")
                col_ren = r1.selectbox(
                    "Coluna",
                    options=col_keys_ed,
                    index=idx_pref,
                    format_func=lambda k: col_map_ed[k]["label"],
                    key=f"ren_col_sel_{k_pref}",
                )
                meta_r = col_map_ed[col_ren]
                tipos_l = ["text", "number", "currency", "percent", "date"]
                novo_tp_r = r2.selectbox(
                    "Tipo",
                    tipos_l,
                    index=tipos_l.index(meta_r["type"]) if meta_r["type"] in tipos_l else 0,
                    key=f"ren_col_tp_{col_ren}",
                )
                conv_col_m = False
                taxa_col_m = 1.0
                fator_esc_col_m = 1.0
                if novo_tp_r == "currency":
                    op_m_r = [sym for sym, _, _ in MOEDAS_SUPORTE]
                    m_cur_r, suf_cur_r = extrair_moeda_e_sufixo(meta_r.get("unidade", ""))
                    esc_cur_cod, esc_cur_fat = extrair_escala_numerica(suf_cur_r)
                    idx_mr = op_m_r.index(m_cur_r) if m_cur_r in op_m_r else 0
                    m_sel_r = r3.selectbox("Moeda", op_m_r, index=idx_mr, key=f"ren_col_moeda_{col_ren}")

                    escs_r = [e for e in ESCALAS_UNIDADE if e[1] != "__KEEP__"]
                    op_esc_r = [cod for _, cod, _ in escs_r]
                    lbl_esc_r = {cod: lbl_e for lbl_e, cod, _ in escs_r}
                    fat_esc_r = {cod: fat_e for _, cod, fat_e in escs_r}
                    idx_er = op_esc_r.index(esc_cur_cod) if esc_cur_cod in op_esc_r else 0
                    esc_sel_r = st.selectbox(
                        "Escala (mil, milhão, bilhão, trilhão...)",
                        options=op_esc_r,
                        index=idx_er,
                        format_func=lambda c: lbl_esc_r.get(c, c),
                        key=f"ren_col_esc_{col_ren}",
                    )
                    nova_un_r = montar_unidade_moeda(m_sel_r, esc_sel_r)
                    mudou_m_r = (meta_r.get("type") == "currency" and m_sel_r != m_cur_r)
                    mudou_e_r = (esc_sel_r != esc_cur_cod)
                    if mudou_m_r or mudou_e_r:
                        conv_col_m = st.checkbox("Converter valores (câmbio / escala)", value=True, key=f"ren_col_conv_{col_ren}")
                        if conv_col_m and mudou_m_r:
                            taxa_col_m = st.number_input(
                                f"Cotação (1 {m_cur_r} = ? {m_sel_r})",
                                min_value=0.0001,
                                max_value=1000000.0,
                                value=float(obter_taxa_cambio_aprox(m_cur_r, m_sel_r)),
                                step=0.01,
                                format="%.4f",
                                key=f"ren_col_tx_{col_ren}_{m_sel_r}",
                            )
                        if conv_col_m and mudou_e_r and fat_esc_r.get(esc_sel_r, 0) > 0:
                            fator_esc_col_m = esc_cur_fat / fat_esc_r[esc_sel_r]
                else:
                    nova_un_r = r3.text_input("Unidade", value=meta_r.get("unidade", ""), key=f"ren_col_un_{col_ren}")

                if st.button("Aplicar Tipo / Unidade", type="primary", key="btn_exec_ren_col"):
                    salvar_snapshot_undo(f"Antes de alterar tipo/unidade de '{meta_r['label']}'")
                    est["colunas"] = [dict(c) for c in colunas_ed]
                    est["dados"] = _limpar_rid_linhas(dados_ed_master)
                    if novo_tp_r == "currency":
                        m_dest_f, suf_dest_f = extrair_moeda_e_sufixo(nova_un_r)
                        aplicar_troca_moeda_coluna(est, col_ren, m_dest_f, suf_dest_f, conv_col_m, taxa_col_m, fator_esc_col_m)
                    else:
                        for c_item in est["colunas"]:
                            if c_item["key"] == col_ren:
                                c_item["type"] = novo_tp_r
                                c_item["unidade"] = nova_un_r.strip()
                    st.session_state["estudio_atual"] = normalizar_payload_estudio(est)
                    registrar_changelog(f"Alterou coluna '{meta_r['label']}' para tipo {novo_tp_r} (unidade: '{nova_un_r.strip()}')")
                    st.session_state["_ed_painel_col_aberto"] = False
                    st.session_state["_ed_draft"] = None
                    st.session_state["_ed_session_seq"] = st.session_state.get("_ed_session_seq", 1) + 1
                    st.session_state["bridge_seq"] += 1
                    st.session_state["_graf_wseq"] = st.session_state.get("_graf_wseq", 1) + 1
                    _auto_sincronizar_projeto_nuvem_se_ativo()
                    st.toast("Tipo/unidade atualizados!", icon="🔧")
                    st.rerun(scope="app")

        tem_filtro_ou_ord = bool(filtros_dif_escolhidos or filtros_escolhidos or (busca_txt and busca_txt.strip()) or col_ord_norm)
        view_sig = hashlib.md5(
            json.dumps(
                {
                    "fd": filtros_dif_escolhidos,
                    "fc": filtros_escolhidos,
                    "b": busca_txt.strip() if busca_txt else "",
                    "oc": col_ord_norm,
                    "od": dir_ord_sel,
                },
                sort_keys=True,
                ensure_ascii=False,
            ).encode("utf-8")
        ).hexdigest()[:10]
        if view_sig != draft_at.get("last_view_sig"):
            draft_at["pinned_rids"] = set()
            draft_at["last_view_sig"] = view_sig
        draft_at["last_tem_filtro"] = tem_filtro_ou_ord

        rids_filtrados = list(df_filtrado["_cg_rid"].tolist()) if "_cg_rid" in df_filtrado.columns else []
        mapa_master_ed = {r["_cg_rid"]: r for r in dados_ed_master if r.get("_cg_rid") is not None}
        dados_visiveis_ed = [mapa_master_ed[rid] for rid in rids_filtrados if rid in mapa_master_ed]
        rids_vis_set = set(rids_filtrados)
        for rid_pin in draft_at.get("pinned_rids") or set():
            if rid_pin in mapa_master_ed and rid_pin not in rids_vis_set:
                dados_visiveis_ed.append(mapa_master_ed[rid_pin])

        view_token = f"{ed_token}|{view_sig}"
        draft_at.setdefault("views_rids", {})[view_token] = [r["_cg_rid"] for r in dados_visiveis_ed if r.get("_cg_rid") is not None]

        if _cg_table_editor_comp is not None:
            res_ed = _cg_table_editor_comp(
                session_token=view_token,
                colunas=colunas_ed,
                dados=dados_visiveis_ed,
                dirty_inicial=dirty_ed,
                key="cg_table_editor_main",
            )
            if isinstance(res_ed, dict) and res_ed.get("session_token") == view_token:
                _reconciliar_edicao_tabela(draft_at, res_ed, ed_token, tem_filtro_ou_ord)
                act = res_ed.get("action")
                if isinstance(act, dict) and act.get("seq") and act.get("seq") != st.session_state.get("_last_table_action_seq"):
                    st.session_state["_last_table_action_seq"] = act["seq"]
                    if act.get("type") == "remove_col":
                        st.session_state["_col_remover_confirmar"] = act.get("col_key")
                        st.session_state["_ed_painel_col_aberto"] = False
                        st.rerun()
                    elif act.get("type") == "edit_col":
                        ck_act = str(act.get("col_key") or "")
                        if st.session_state.get("_ed_painel_col_aberto") and st.session_state.get("_ed_painel_col_key") == ck_act:
                            st.session_state["_ed_painel_col_aberto"] = False
                        else:
                            st.session_state["_ed_painel_col_aberto"] = True
                            st.session_state["_ed_painel_col_key"] = ck_act
                        st.session_state["_col_remover_confirmar"] = None
                        st.rerun()

        if st.button("✅ Salvar Edições da Tabela", type="primary", key="btn_salvar_ed_tabela_direta"):
            salvar_snapshot_undo("Antes de editar células/nomes das colunas da tabela")
            cols_fin = draft_at["colunas"]
            regs_fin = _limpar_rid_linhas(draft_at["dados_master"])
            ordem_ant = [c["key"] for c in est["colunas"]]
            ordem_nova = [c.get("key") for c in cols_fin]
            ant_labels = {c["key"]: c["label"] for c in est["colunas"]}
            renomeadas = []
            adicionadas_c = []
            for c_new in cols_fin:
                k_c = c_new.get("key")
                lbl_n = str(c_new.get("label") or "").strip()
                if k_c not in ant_labels:
                    adicionadas_c.append(lbl_n or str(k_c))
                elif lbl_n and lbl_n != ant_labels[k_c]:
                    renomeadas.append(f"'{ant_labels[k_c]}' → '{lbl_n}'")
            est["colunas"] = cols_fin
            est["dados"] = regs_fin
            st.session_state["estudio_atual"] = normalizar_payload_estudio(est)
            st.session_state["modo_edicao_tabela"] = False
            st.session_state["_confirmar_descarte_edicao"] = False
            st.session_state["_col_remover_confirmar"] = None
            st.session_state["_ed_painel_col_aberto"] = False
            st.session_state["_ed_draft"] = None
            st.session_state["_ed_session_seq"] = st.session_state.get("_ed_session_seq", 1) + 1
            st.session_state["_tgl_ed_seq"] = st.session_state.get("_tgl_ed_seq", 0) + 1
            if adicionadas_c:
                registrar_changelog(f"Adicionou coluna(s) na tabela: {', '.join(adicionadas_c)}")
            if renomeadas:
                registrar_changelog(f"Renomeou coluna(s) na tabela: {', '.join(renomeadas)}")
            if ordem_ant != ordem_nova:
                nomes_ord = [str(c.get("label") or c.get("key")) for c in cols_fin]
                registrar_changelog(f"Reordenou as colunas da tabela: {', '.join(nomes_ord)}")
            registrar_changelog(f"Editou diretamente os dados/linhas da tabela (agora com {len(regs_fin)} registros)")
            st.session_state["bridge_seq"] += 1
            st.session_state["_graf_wseq"] = st.session_state.get("_graf_wseq", 1) + 1
            _auto_sincronizar_projeto_nuvem_se_ativo()
            st.toast("Edições salvas na tabela!", icon="✅")
            st.rerun(scope="app")
    else:
        if len(df_para_cache) <= 1500:
            renderizar_tabela_estilizada_html(df_para_cache, colunas)
        else:
            renderizar_barra_rolagem_topo_tabela()
            st.dataframe(
                df_exibicao_tabela,
                column_config=column_cfg,
                use_container_width=True,
                hide_index=True,
                height=min(520, max(220, 48 + len(df_exibicao_tabela) * 35)),
            )

    hist_tbl = st.session_state.get("historico_versoes") or []
    with ph_undo_tbl:
        if st.button(
            f"↩ Desfazer ({len(hist_tbl)})",
            use_container_width=True,
            disabled=len(hist_tbl) == 0,
            key=f"btn_undo_tabela_{bseq}",
        ):
            if desfazer_ultima_acao():
                st.toast("Última alteração desfeita!", icon="↩️")
                st.rerun(scope="app")

    with st.expander("⬇️ Exportar Dados (Tabela Filtrada & Backup Completo)"):
        e1, e2, e3 = st.columns(3)
        nome_arq = re.sub(r"[^a-zA-Z0-9_-]+", "_", est.get("titulo", "estudio")).strip("_") or "estudio"
        with e1:
            st.download_button(
                "📄 Baixar CSV",
                data=gerar_bytes_csv(df_para_cache),
                file_name=f"{nome_arq}.csv",
                mime="text/csv",
                use_container_width=True,
            )
        with e2:
            st.download_button(
                "📊 Baixar Excel (.xlsx)",
                data=gerar_bytes_excel(df_para_cache),
                file_name=f"{nome_arq}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )
        with e3:
            pacote_json = json.dumps(
                {
                    "estudio": est,
                    "config_grafico": st.session_state.get("config_grafico") or {},
                },
                ensure_ascii=False,
                indent=2,
            ).encode("utf-8")
            st.download_button(
                "💾 Backup Projeto (.json)",
                data=pacote_json,
                file_name=f"{nome_arq}_projeto.json",
                mime="application/json",
                use_container_width=True,
            )


def renderizar_grafico_largura_personalizada(fig: go.Figure, largura_px: int) -> None:
    """Renderiza gráfico Plotly com largura fixa real, scroll horizontal superior/inferior, arraste lateral e scroll vertical livre."""
    alt_fig = int(getattr(fig.layout, "height", None) or 520)
    fig_json_seguro = fig.to_json().replace("</", "<\\/")

    html_plot = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="utf-8" />
      <script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
      <style>
        * {{ box-sizing: border-box; }}
        body {{ margin: 0; padding: 0; background: transparent; overflow: hidden; }}
        #top-scroll {{
          width: 100%;
          height: 14px;
          overflow-x: auto;
          overflow-y: hidden;
          background: rgba(15, 23, 42, 0.85);
          border: 1px solid rgba(56, 189, 248, 0.28);
          border-radius: 6px;
          margin-bottom: 10px;
        }}
        #top-scroll-inner {{ height: 1px; width: {largura_px}px; }}
        #chart-scroll {{
          width: 100%;
          overflow-x: auto;
          overflow-y: hidden;
          padding-top: 6px;
          cursor: grab;
        }}
        #chart-scroll.dragging {{ cursor: grabbing; }}
        #top-scroll::-webkit-scrollbar,
        #chart-scroll::-webkit-scrollbar {{ height: 11px; }}
        #top-scroll::-webkit-scrollbar-track,
        #chart-scroll::-webkit-scrollbar-track {{ background: rgba(15, 23, 42, 0.88); border-radius: 6px; }}
        #top-scroll::-webkit-scrollbar-thumb,
        #chart-scroll::-webkit-scrollbar-thumb {{
          background: rgba(56, 189, 248, 0.55);
          border-radius: 6px;
          border: 2px solid rgba(15, 23, 42, 0.88);
        }}
        #top-scroll::-webkit-scrollbar-thumb:hover,
        #chart-scroll::-webkit-scrollbar-thumb:hover {{ background: rgba(56, 189, 248, 0.85); }}
        #cg-plot {{ width: {largura_px}px; height: {alt_fig}px; }}
      </style>
    </head>
    <body>
      <div id="top-scroll" title="Rolagem horizontal superior do gráfico"><div id="top-scroll-inner"></div></div>
      <div id="chart-scroll" title="Arraste para os lados ou use a barra de rolagem">
        <div id="cg-plot"></div>
      </div>
      <script>
        (function () {{
          var fig = {fig_json_seguro};
          var larg = {largura_px};
          var alt = {alt_fig};
          fig.layout = fig.layout || {{}};
          fig.layout.width = larg;
          fig.layout.height = alt;
          fig.layout.autosize = false;
          fig.layout.dragmode = false;

          var topSc = document.getElementById("top-scroll");
          var chSc = document.getElementById("chart-scroll");
          var plotEl = document.getElementById("cg-plot");
          var sTop = false, sBot = false;

          topSc.addEventListener("scroll", function () {{
            if (sBot) return;
            sTop = true;
            chSc.scrollLeft = topSc.scrollLeft;
            requestAnimationFrame(function () {{ sTop = false; }});
          }}, {{ passive: true }});

          chSc.addEventListener("scroll", function () {{
            if (sTop) return;
            sBot = true;
            topSc.scrollLeft = chSc.scrollLeft;
            requestAnimationFrame(function () {{ sBot = false; }});
          }}, {{ passive: true }});

          // Arraste horizontal com o mouse sobre o gráfico
          var dragAtivo = false, startX = 0, startScroll = 0;
          chSc.addEventListener("pointerdown", function (e) {{
            if (e.button !== 0) return;
            if (e.target && e.target.closest && e.target.closest(".modebar")) return;
            dragAtivo = true;
            startX = e.clientX;
            startScroll = chSc.scrollLeft;
            chSc.classList.add("dragging");
          }});
          window.addEventListener("pointermove", function (e) {{
            if (!dragAtivo) return;
            chSc.scrollLeft = startScroll - (e.clientX - startX);
          }});
          window.addEventListener("pointerup", function () {{
            dragAtivo = false;
            chSc.classList.remove("dragging");
          }});

          // Encaminha rolagem vertical para a página principal (Shift+Scroll rola horizontalmente)
          window.addEventListener("wheel", function (e) {{
            if (e.shiftKey) {{
              chSc.scrollLeft += e.deltaY;
              e.preventDefault();
              return;
            }}
            if (Math.abs(e.deltaY) >= Math.abs(e.deltaX)) {{
              try {{
                var pDoc = window.parent.document;
                var cands = [
                  pDoc.querySelector('[data-testid="stAppViewContainer"]'),
                  pDoc.querySelector('[data-testid="stMain"]'),
                  pDoc.querySelector('section.main'),
                  pDoc.scrollingElement
                ];
                for (var i = 0; i < cands.length; i++) {{
                  var el = cands[i];
                  if (el && el.scrollHeight > el.clientHeight + 2) {{
                    el.scrollTop += e.deltaY;
                    return;
                  }}
                }}
                window.parent.scrollBy(0, e.deltaY);
              }} catch (err) {{}}
            }}
          }}, {{ passive: false }});

          function renderPlot() {{
            if (typeof Plotly === "undefined") {{
              setTimeout(renderPlot, 100);
              return;
            }}
            Plotly.newPlot(plotEl, fig.data || [], fig.layout, {{
              displaylogo: false,
              responsive: false,
              scrollZoom: false
            }});
          }}
          renderPlot();
        }})();
      </script>
    </body>
    </html>
    """
    components.html(html_plot, height=alt_fig + 60)


@st.fragment
def renderizar_estudio_grafico() -> None:


    est = st.session_state.get("estudio_atual")
    if not est or not est.get("colunas"):
        return

    colunas = est["colunas"]
    col_keys = [c["key"] for c in colunas]
    col_map = {c["key"]: c for c in colunas}
    cfg = json.loads(json.dumps(st.session_state.get("config_grafico") or gerar_config_grafico_padrao(est)))
    cfg_antes_snap = json.loads(json.dumps(cfg))
    bseq = st.session_state.get("bridge_seq", 1)
    wseq = st.session_state.get("_graf_wseq", 1)
    gseq = f"{bseq}_{wseq}"

    if cfg.get("modo_expandido"):
        st.markdown(
            """
            <style>
                .block-container {
                    max-width: 99vw !important;
                    padding-left: 0.9rem !important;
                    padding-right: 0.9rem !important;
                }
            </style>
            """,
            unsafe_allow_html=True,
        )

    st.markdown('<div style="height: 10px;"></div>', unsafe_allow_html=True)
    with st.expander("📈 Estúdio de Gráficos Personalizável — clique para minimizar/maximizar", expanded=True):
        visoes_alt = (est.get("sugestoes") or {}).get("visoes_alternativas") or []
        vis_validas = [v for v in visoes_alt[:3] if isinstance(v, dict)]
        qtd_btns_topo = 2 + len(vis_validas)
        btn_cols = st.columns(qtd_btns_topo, vertical_alignment="center")
        with btn_cols[0]:
            if st.button("↺ Restaurar Padrão da IA", use_container_width=True, key=f"btn_restaurar_graf_ia_{gseq}"):
                salvar_snapshot_undo("Antes de restaurar padrão da IA", config_override=cfg_antes_snap)
                st.session_state["config_grafico"] = gerar_config_grafico_padrao(est)
                _limpar_widgets_estado_estudio(apenas_grafico=True)
                st.session_state["_graf_wseq"] = wseq + 1
                registrar_changelog("Restaurou o gráfico padrão sugerido pela IA")
                st.rerun()

        for idx_v, vis in enumerate(vis_validas):
            nome_v = vis.get("nome") or f"Visão {idx_v + 1}"
            with btn_cols[idx_v + 1]:
                if st.button(f"✨ {nome_v}", use_container_width=True, key=f"btn_vis_alt_{idx_v}_{gseq}"):
                    salvar_snapshot_undo(f"Antes de aplicar visão '{nome_v}'", config_override=cfg_antes_snap)
                    novo_cfg = dict(cfg)
                    if vis.get("eixo_x") in col_keys:
                        novo_cfg["eixo_x"] = vis["eixo_x"]
                    if isinstance(vis.get("series"), list):
                        s_ok = [s for s in vis["series"] if isinstance(s, dict) and s.get("coluna") in col_keys]
                        if s_ok:
                            novo_cfg["series"] = s_ok
                    if vis.get("escala"):
                        novo_cfg["escala"] = vis["escala"]
                    novo_cfg["titulo_grafico"] = vis.get("titulo_grafico") or f"{est.get('titulo')} — {nome_v}"
                    st.session_state["config_grafico"] = novo_cfg
                    _limpar_widgets_estado_estudio(apenas_grafico=True)
                    st.session_state["_graf_wseq"] = wseq + 1
                    registrar_changelog(f"Aplicou visão alternativa '{nome_v}' no gráfico")
                    st.rerun()

        ph_undo_graf = btn_cols[-1].empty()

        df_fonte = pd.DataFrame(est.get("dados") or [])
        for ck_f in col_keys:
            if ck_f not in df_fonte.columns:
                df_fonte[ck_f] = None

        eh_painel_lateral = bool(cfg.get("modo_expandido") and cfg.get("posicao_controles_exp") == "Ao lado")

        def _renderizar_controles_grafico() -> None:
            # ==================================================================
            # 📌 BLOCO 1: EIXO X (Categorias / Tempo & Agrupamento)
            # ==================================================================
            with st.expander("📌 Eixo X (Categorias / Tempo & Agrupamento)", expanded=False):
                if eh_painel_lateral:
                    x_c1, x_c2 = st.columns(2, vertical_alignment="bottom")
                    x_c3, x_c4 = st.columns(2, vertical_alignment="bottom")
                else:
                    x_c1, x_c2, x_c3, x_c4 = st.columns([2.0, 1.5, 1.5, 1.4], vertical_alignment="bottom")

                idx_x = col_keys.index(cfg.get("eixo_x")) if cfg.get("eixo_x") in col_keys else 0
                novo_x = x_c1.selectbox("Eixo X (Coluna)", options=col_keys, index=idx_x, format_func=lambda k: col_map[k]["label"], key=f"graf_eixo_x_{gseq}")
                if novo_x != cfg.get("eixo_x"):
                    cfg["eixo_x"] = novo_x
                    cfg["filtro_categorias"] = []
                    registrar_changelog(f"Alterou Eixo X do gráfico para '{col_map[novo_x]['label']}'")

                op_agg = ["Nenhum (bruto)", "Soma", "Média", "Contagem", "Máximo", "Mínimo"]
                idx_agg = op_agg.index(cfg.get("agregacao")) if cfg.get("agregacao") in op_agg else 0
                cfg["agregacao"] = x_c2.selectbox("Agrupar Eixo X por", options=op_agg, index=idx_agg, key=f"graf_agg_{gseq}")

                op_ord_x = ["Ordem da tabela", "↑ Crescente", "↓ Decrescente"]
                ord_x_ant = cfg.get("ordenacao_eixo_x") or "Ordem da tabela"
                idx_ox = op_ord_x.index(ord_x_ant) if ord_x_ant in op_ord_x else 0
                novo_ord_x = x_c3.selectbox("↕️ Ordenar Eixo X", options=op_ord_x, index=idx_ox, key=f"graf_ord_x_{gseq}")
                if novo_ord_x != ord_x_ant:
                    salvar_snapshot_undo("Antes de ordenar Eixo X do gráfico", config_override=cfg_antes_snap)
                    cfg["ordenacao_eixo_x"] = novo_ord_x
                    if novo_ord_x != "Ordem da tabela":
                        for s_item in (cfg.get("series") or []):
                            s_item["ordem"] = "—"
                        cfg["ordenacao_grafico"] = "Ordem da tabela"
                        st.session_state["config_grafico"] = cfg
                        _limpar_widgets_estado_estudio(apenas_grafico=True)
                        st.session_state["_graf_wseq"] = wseq + 1
                        st.rerun()

                cfg["pos_eixo_x"] = x_c4.radio(
                    "Posição do Eixo X",
                    options=["Embaixo", "Em cima"],
                    index=0 if cfg.get("pos_eixo_x", "Embaixo") != "Em cima" else 1,
                    horizontal=True,
                    key=f"graf_pos_x_{gseq}",
                )

                cats_unicas = sorted({str(v) for v in df_fonte[cfg["eixo_x"]].dropna().tolist()}) if cfg["eixo_x"] in df_fonte.columns else []
                if eh_painel_lateral:
                    xf_c1 = st.container()
                    xf_c2, xf_c3 = st.columns(2)
                else:
                    xf_c1, xf_c2, xf_c3 = st.columns([2.6, 1.2, 1.0], vertical_alignment="bottom")

                if len(cats_unicas) <= 300:
                    cfg["filtro_categorias"] = xf_c1.multiselect(
                        "Filtrar itens/categorias do Eixo X (opcional)",
                        options=cats_unicas,
                        default=[c for c in (cfg.get("filtro_categorias") or []) if c in cats_unicas],
                        key=f"graf_flt_cats_{gseq}",
                    )
                cfg["mostrar_todos_x"] = xf_c2.toggle("📋 Mostrar todos os nomes", value=bool(cfg.get("mostrar_todos_x", True)), key=f"graf_todos_x_{gseq}")
                cfg["range_slider"] = xf_c3.toggle("↔️ RangeSlider", value=bool(cfg.get("range_slider")), key=f"graf_rslider_{gseq}")

            # ==================================================================
            # 📊 BLOCO 2: EIXO Y (Séries / Métricas & Escala)
            # ==================================================================
            if "_sync_exp_eixo_y" in st.session_state:
                _val_sync_y = bool(st.session_state.pop("_sync_exp_eixo_y"))
                st.session_state["_graf_exp_eixo_y_aberto"] = _val_sync_y
                if _SUPORTA_KEY_EXPANDER_IA:
                    st.session_state["exp_graf_eixo_y"] = _val_sync_y

            _exp_y_default = bool(
                st.session_state.get("_graf_exp_eixo_y_aberto", False)
                or st.session_state.get("_graf_painel_add_serie", False)
                or st.session_state.get("_graf_painel_rem_serie", False)
            )
            _exp_y_kwargs: Dict[str, Any] = {}
            if _SUPORTA_KEY_EXPANDER_IA:
                def _ao_alternar_exp_y() -> None:
                    st.session_state["_graf_exp_eixo_y_aberto"] = bool(st.session_state.get("exp_graf_eixo_y"))

                _exp_y_kwargs["key"] = "exp_graf_eixo_y"
                _exp_y_kwargs["on_change"] = _ao_alternar_exp_y
                if "exp_graf_eixo_y" not in st.session_state:
                    _exp_y_kwargs["expanded"] = _exp_y_default
            else:
                _exp_y_kwargs["expanded"] = _exp_y_default

            with st.expander("📊 Eixo Y (Séries / Métricas & Escala)", **_exp_y_kwargs):
                series_at = cfg.get("series") or []
                if eh_painel_lateral:
                    b_add, b_rem = st.columns(2)
                    y_c1, y_c2 = st.columns(2, vertical_alignment="bottom")
                else:
                    col_ser_add, y_c1, y_c2 = st.columns([2.0, 1.4, 1.6], vertical_alignment="bottom")
                    with col_ser_add:
                        b_add, b_rem = st.columns(2)

                if b_add.button("➕ Adicionar Série(s)", use_container_width=True, key=f"btn_add_serie_{gseq}"):
                    st.session_state["_graf_painel_add_serie"] = not st.session_state.get("_graf_painel_add_serie", False)
                    st.session_state["_graf_painel_rem_serie"] = False
                    st.session_state["_sync_exp_eixo_y"] = True
                    st.rerun(scope="fragment")
                if b_rem.button("🗑️ Remover Série(s)", use_container_width=True, disabled=len(series_at) <= 1, key=f"btn_rem_serie_{gseq}"):
                    st.session_state["_graf_painel_rem_serie"] = not st.session_state.get("_graf_painel_rem_serie", False)
                    st.session_state["_graf_painel_add_serie"] = False
                    st.session_state["_sync_exp_eixo_y"] = True
                    st.rerun(scope="fragment")

                op_esc = ["Bruto", "Eixo Duplo", "Normalizado (0-100%)", "Z-Score", "Base 100", "% do Total", "Escala Logarítmica"]
                idx_esc = op_esc.index(cfg.get("escala")) if cfg.get("escala") in op_esc else 0
                nova_esc = y_c1.selectbox("Escala", options=op_esc, index=idx_esc, key=f"graf_escala_{gseq}")
                if nova_esc != cfg.get("escala"):
                    cfg["escala"] = nova_esc
                    registrar_changelog(f"Alterou escala do gráfico para '{nova_esc}'")

                cfg["pos_eixo_y"] = y_c2.radio(
                    "Posição do Eixo Y Principal",
                    options=["Esquerdo", "Direito"],
                    index=0 if cfg.get("pos_eixo_y", "Esquerdo") != "Direito" else 1,
                    horizontal=True,
                    key=f"graf_pos_y_{gseq}",
                )

                if st.session_state.get("_graf_painel_add_serie"):
                    a_c1, a_c2, a_c3 = st.columns([2, 1.2, 1.2], vertical_alignment="bottom")
                    qtd_add_s = a_c1.number_input(
                        "Número de série(s) para adicionar",
                        min_value=1,
                        max_value=12,
                        value=1,
                        step=1,
                        key=f"inp_qtd_add_series_{gseq}",
                    )
                    if a_c2.button("✅ Confirmar", type="primary", use_container_width=True, key=f"btn_conf_add_series_{gseq}"):
                        salvar_snapshot_undo("Antes de adicionar série(s) ao gráfico", config_override=cfg_antes_snap)
                        pal = ["#38BDF8", "#4ADE80", "#FBBF24", "#F472B6", "#A78BFA", "#FB7185", "#2DD4BF"]
                        adicionadas = []
                        for _ in range(int(qtd_add_s)):
                            usadas = {s["coluna"] for s in series_at}
                            prox = next((k for k in col_keys if k not in usadas and k != cfg["eixo_x"]), col_keys[-1])
                            series_at.append(
                                {
                                    "coluna": prox,
                                    "tipo": "Linhas",
                                    "eixo_y": "Esquerdo",
                                    "ordem": "—",
                                    "cor": pal[len(series_at) % len(pal)],
                                }
                            )
                            adicionadas.append(col_map[prox]["label"])
                        cfg["series"] = series_at
                        st.session_state["config_grafico"] = cfg
                        st.session_state["_graf_painel_add_serie"] = False
                        st.session_state["_sync_exp_eixo_y"] = True
                        _limpar_widgets_estado_estudio(apenas_grafico=True)
                        st.session_state["_graf_wseq"] = wseq + 1
                        registrar_changelog(f"Adicionou {int(qtd_add_s)} série(s) ({', '.join(adicionadas)}) ao gráfico")
                        st.rerun(scope="fragment")
                    if a_c3.button("✖️ Cancelar", use_container_width=True, key=f"btn_canc_add_series_{gseq}"):
                        st.session_state["_graf_painel_add_serie"] = False
                        st.session_state["_sync_exp_eixo_y"] = True
                        st.rerun(scope="fragment")

                if st.session_state.get("_graf_painel_rem_serie") and len(series_at) > 1:
                    r_c1, r_c2, r_c3 = st.columns([2.4, 1.1, 1.1], vertical_alignment="bottom")
                    idxs_rem = r_c1.multiselect(
                        "Selecione a(s) série(s) que deseja remover",
                        options=list(range(len(series_at))),
                        format_func=lambda idx_r: f"Série {idx_r + 1}: {col_map.get(series_at[idx_r]['coluna'], {}).get('label', series_at[idx_r]['coluna'])}",
                        key=f"ms_rem_series_{gseq}",
                    )
                    if r_c2.button("🗑️ Remover", type="primary", use_container_width=True, disabled=not idxs_rem, key=f"btn_conf_rem_series_{gseq}"):
                        if len(idxs_rem) >= len(series_at):
                            st.warning("Mantenha pelo menos 1 série no gráfico.")
                        else:
                            salvar_snapshot_undo("Antes de remover série(s) do gráfico", config_override=cfg_antes_snap)
                            removidas_lbl = [f"Série {i + 1} ({series_at[i].get('coluna')})" for i in idxs_rem]
                            cfg["series"] = [s for i, s in enumerate(series_at) if i not in set(idxs_rem)]
                            st.session_state["config_grafico"] = cfg
                            st.session_state["_graf_painel_rem_serie"] = False
                            st.session_state["_sync_exp_eixo_y"] = True
                            _limpar_widgets_estado_estudio(apenas_grafico=True)
                            st.session_state["_graf_wseq"] = wseq + 1
                            registrar_changelog(f"Removeu série(s) {', '.join(removidas_lbl)} do gráfico")
                            st.rerun(scope="fragment")
                    if r_c3.button("✖️ Cancelar", use_container_width=True, key=f"btn_canc_rem_series_{gseq}"):
                        st.session_state["_graf_painel_rem_serie"] = False
                        st.session_state["_sync_exp_eixo_y"] = True
                        st.rerun(scope="fragment")

                tipos_disponiveis = [
                    "Barras Verticais",
                    "Barras Horizontais",
                    "Linhas",
                    "Área",
                    "Dispersão",
                    "Bolhas",
                    "Pizza",
                    "Rosca",
                    "Radar",
                    "Treemap",
                    "Funil",
                    "Boxplot",
                    "Histograma",
                    "Heatmap",
                ]
                op_ord_s = ["—", "↓ Decrescente", "↑ Crescente"]

                novas_series = []
                ord_alterada_idx = None
                ord_alterada_val = "—"
                for idx_s, s in enumerate(series_at):
                    if eh_painel_lateral:
                        sc1, sc2 = st.columns([1.9, 1.5], vertical_alignment="bottom")
                        sc3, sc4, sc5 = st.columns([1.3, 1.1, 0.7], vertical_alignment="bottom")
                    else:
                        sc1, sc2, sc3, sc4, sc5 = st.columns([2.0, 1.65, 1.25, 1.1, 0.7], vertical_alignment="bottom")
                    idx_c = col_keys.index(s["coluna"]) if s.get("coluna") in col_keys else 0
                    c_sel = sc1.selectbox(f"Série {idx_s + 1} (Y)", options=col_keys, index=idx_c, format_func=lambda k: col_map[k]["label"], key=f"ser_col_{idx_s}_{gseq}")
                    idx_t = tipos_disponiveis.index(s["tipo"]) if s.get("tipo") in tipos_disponiveis else 0
                    t_sel = sc2.selectbox(f"Tipo {idx_s + 1}", options=tipos_disponiveis, index=idx_t, key=f"ser_tipo_{idx_s}_{gseq}")

                    ord_s_ant = s.get("ordem") or "—"
                    if ord_s_ant == "—" and idx_s == 0 and (cfg.get("ordenacao_eixo_x") or "Ordem da tabela") == "Ordem da tabela":
                        if cfg.get("ordenacao_grafico") == "Decrescente (Maior → Menor)":
                            ord_s_ant = "↓ Decrescente"
                        elif cfg.get("ordenacao_grafico") == "Crescente (Menor → Maior)":
                            ord_s_ant = "↑ Crescente"
                    idx_os = op_ord_s.index(ord_s_ant) if ord_s_ant in op_ord_s else 0
                    o_sel = sc3.selectbox(f"Ordem {idx_s + 1}", options=op_ord_s, index=idx_os, key=f"ser_ord_{idx_s}_{gseq}")
                    if o_sel != (s.get("ordem") or "—") and o_sel != "—":
                        ord_alterada_idx = idx_s
                        ord_alterada_val = o_sel

                    e_sel = sc4.selectbox(f"Eixo {idx_s + 1}", options=["Esquerdo", "Direito"], index=0 if s.get("eixo_y") != "Direito" else 1, key=f"ser_eixo_{idx_s}_{gseq}")
                    cor_sel = sc5.color_picker(f"Cor {idx_s + 1}", value=s.get("cor") or "#38BDF8", key=f"ser_cor_{idx_s}_{gseq}")
                    cor_sinal_sel = False
                    if t_sel in ("Barras Verticais", "Barras Horizontais"):
                        tog_c1, tog_c2 = st.columns(2)
                        cor_sinal_sel = tog_c1.toggle(
                            f"🟢🔴 Série {idx_s + 1}: Verde ≥ 0 / Vermelho < 0",
                            value=bool(s.get("colorir_por_sinal")),
                            key=f"ser_sinal_{idx_s}_{gseq}",
                            help="Colore automaticamente barras positivas de verde (superávit/alta) e negativas de vermelho (déficit/queda).",
                        )
                        var_yoy_sel = tog_c2.toggle(
                            f"📈 Série {idx_s + 1}: Var. % ano anterior",
                            value=bool(s.get("mostrar_var_yoy")),
                            key=f"ser_yoy_{idx_s}_{gseq}",
                            help="Mostra quantos % o indicador subiu (verde ▲) ou desceu (vermelho ▼) em relação ao ano/período anterior, no gráfico e ao passar o mouse.",
                        )
                    else:
                        var_yoy_sel = st.toggle(
                            f"📈 Série {idx_s + 1}: Var. % ano anterior",
                            value=bool(s.get("mostrar_var_yoy")),
                            key=f"ser_yoy_{idx_s}_{gseq}",
                            help="Mostra quantos % o indicador subiu (verde ▲) ou desceu (vermelho ▼) em relação ao ano/período anterior, no gráfico e ao passar o mouse.",
                        )
                    novas_series.append({"coluna": c_sel, "tipo": t_sel, "ordem": o_sel, "eixo_y": e_sel, "cor": cor_sel, "colorir_por_sinal": cor_sinal_sel, "mostrar_var_yoy": var_yoy_sel})

                if ord_alterada_idx is not None:
                    salvar_snapshot_undo("Antes de ordenar série do gráfico", config_override=cfg_antes_snap)
                    for i_ns, s_ns in enumerate(novas_series):
                        s_ns["ordem"] = ord_alterada_val if i_ns == ord_alterada_idx else "—"
                    cfg["series"] = novas_series
                    cfg["ordenacao_eixo_x"] = "Ordem da tabela"
                    cfg["ordenacao_grafico"] = "Ordem da tabela"
                    st.session_state["config_grafico"] = cfg
                    st.session_state["_sync_exp_eixo_y"] = True
                    _limpar_widgets_estado_estudio(apenas_grafico=True)
                    st.session_state["_graf_wseq"] = wseq + 1
                    st.rerun(scope="fragment")

                cfg["series"] = novas_series

                yt1, yt2 = st.columns(2)
                cfg["mostrar_media"] = yt1.toggle("📏 Linha de Média", value=bool(cfg.get("mostrar_media")), key=f"graf_med_{gseq}")
                cfg["conectar_lacunas"] = yt2.toggle("🔗 Conectar lacunas", value=bool(cfg.get("conectar_lacunas", True)), key=f"graf_gaps_{gseq}")

            # ==================================================================
            # 🎨 BLOCO 3: TÍTULO, TOP N, DIMENSÕES & APARÊNCIA
            # ==================================================================
            with st.expander("🎨 Título, Top N, Dimensões & Aparência", expanded=False):
                if eh_painel_lateral:
                    a_c1 = st.container()
                    a_c_sub = st.container()
                    a_c2 = st.container()
                else:
                    a_c1, a_c_sub, a_c2 = st.columns([1.8, 1.8, 1.0], vertical_alignment="bottom")

                cfg["titulo_grafico"] = a_c1.text_input("Título do Gráfico", value=cfg.get("titulo_grafico", ""), key=f"graf_titulo_{gseq}")
                cfg["subtitulo_grafico"] = a_c_sub.text_input(
                    "Subtítulo (opcional)",
                    value=cfg.get("subtitulo_grafico", ""),
                    placeholder="Ex: Barras = Primário (% PIB) · Linha = Selic (% a.a.)",
                    key=f"graf_subtitulo_{gseq}",
                )
                cfg["top_n"] = a_c2.number_input("Top N (0 = todos)", min_value=0, max_value=5000, value=int(cfg.get("top_n") or 0), step=5, key=f"graf_top_n_{gseq}")

                auto_dim_novo = st.toggle(
                    "🪄 Ajustar Altura e Largura Automaticamente",
                    value=bool(cfg.get("auto_dimensoes")),
                    key=f"graf_auto_dim_{gseq}",
                    help="Ajusta automaticamente altura e largura ideais de acordo com o número de itens e o tipo de gráfico.",
                )
                cfg["auto_dimensoes"] = auto_dim_novo

                df_est_dim = df_fonte
                if cfg.get("filtro_categorias") and cfg["eixo_x"] in df_est_dim.columns:
                    df_est_dim = df_est_dim[df_est_dim[cfg["eixo_x"]].astype(str).isin([str(x) for x in cfg["filtro_categorias"]])]
                if (cfg.get("agregacao") or "Nenhum (bruto)") != "Nenhum (bruto)" and cfg["eixo_x"] in df_est_dim.columns:
                    qtd_est_pts = int(df_est_dim[cfg["eixo_x"]].nunique(dropna=False))
                else:
                    qtd_est_pts = len(df_est_dim)
                if int(cfg.get("top_n") or 0) > 0:
                    qtd_est_pts = min(qtd_est_pts, int(cfg["top_n"]))
                tipos_dim = [s.get("tipo", "Barras Verticais") for s in (cfg.get("series") or [])]
                tem_bh_dim = any(t == "Barras Horizontais" for t in tipos_dim)
                eh_cart_dim = (tipos_dim[0] if tipos_dim else "Barras Verticais") not in ("Pizza", "Rosca", "Treemap", "Funil", "Radar", "Boxplot", "Histograma")

                if auto_dim_novo:
                    alt_calc, larg_calc = calcular_dimensoes_ideais_grafico(qtd_est_pts, tem_bh_dim, eh_cart_dim)
                    cfg["altura"] = alt_calc
                    cfg["largura"] = larg_calc

                d_c1, d_c2 = st.columns(2, vertical_alignment="bottom")
                alt_val_slider = int(cfg.get("altura") or 480)
                larg_val_slider = int(cfg.get("largura") or 0)
                alt_sl = d_c1.slider(
                    "Altura (px)",
                    min_value=280,
                    max_value=4500,
                    value=max(280, min(4500, alt_val_slider)),
                    step=20,
                    disabled=auto_dim_novo,
                    key=f"graf_altura_{gseq}_{'auto_' + str(alt_val_slider) if auto_dim_novo else 'man'}",
                    help="Em Barras Horizontais com muitos itens, aumente a altura (ex.: 2500–3600 px) ou ative o ajuste automático.",
                )
                larg_sl = d_c2.slider(
                    "Largura (px) (0 = Auto 100%)",
                    min_value=0,
                    max_value=4500,
                    value=max(0, min(4500, larg_val_slider)),
                    step=50,
                    disabled=auto_dim_novo,
                    key=f"graf_largura_{gseq}_{'auto_' + str(larg_val_slider) if auto_dim_novo else 'man'}",
                    help="0 usa 100% da largura da tela. Valores maiores habilitam rolagem horizontal no gráfico (ótimo para 190+ países).",
                )
                if not auto_dim_novo:
                    cfg["altura"] = alt_sl
                    cfg["largura"] = larg_sl

                at1, at2 = st.columns(2)
                cfg["mostrar_rotulos"] = at1.toggle("🏷️ Rótulos nos dados", value=bool(cfg.get("mostrar_rotulos")), key=f"graf_rot_{gseq}")
                cfg["modo_rolagem_celular"] = at2.toggle("👆 Rolagem Celular", value=bool(cfg.get("modo_rolagem_celular")), key=f"graf_mobile_scroll_{gseq}")

            # Seletor rápido de País/Entidade abaixo de 'Título, Top N, Dimensões & Aparência'
            ent_col_at = cfg.get("entidade_coluna") or ""
            if not ent_col_at and len(df_fonte) > 45:
                cand_ent = next((c["key"] for c in colunas if c.get("type") == "text" and c["key"] != cfg.get("eixo_x") and df_fonte[c["key"]].nunique() > 1 and df_fonte[c["key"]].nunique() < len(df_fonte)), "")
                if cand_ent and cfg.get("eixo_x") in df_fonte.columns and df_fonte[cfg["eixo_x"]].nunique() < len(df_fonte):
                    ent_col_at = cand_ent
            if ent_col_at and ent_col_at in df_fonte.columns:
                import unicodedata as _ud_ent

                def _chave_alfa_ent(texto: str) -> Tuple[str, str]:
                    s_limpo = str(texto or "").strip()
                    sem_acento = "".join(
                        ch for ch in _ud_ent.normalize("NFKD", s_limpo) if not _ud_ent.combining(ch)
                    ).lower()
                    return (sem_acento, s_limpo.lower())

                op_ents = sorted(
                    {str(v).strip() for v in df_fonte[ent_col_at].dropna().tolist() if str(v).strip()},
                    key=_chave_alfa_ent,
                )
                ent_vals_raw = cfg.get("entidade_valores")
                if isinstance(ent_vals_raw, list):
                    ent_vals_default = [str(v).strip() for v in ent_vals_raw if str(v).strip() in op_ents]
                else:
                    ent_val_at = str(cfg.get("entidade_valor") or "").strip()
                    if ent_val_at and ent_val_at != "(Todos)" and ent_val_at in op_ents:
                        ent_vals_default = [ent_val_at]
                    elif ent_val_at == "" and "entidade_valores" not in cfg:
                        padrao_ini = "Brasil" if "Brasil" in op_ents else (op_ents[0] if op_ents else "")
                        ent_vals_default = [padrao_ini] if padrao_ini else []
                    else:
                        ent_vals_default = []
                lbl_ent_ui = col_map.get(ent_col_at, {}).get("label", ent_col_at)
                if eh_painel_lateral:
                    c_ent_ms = st.container()
                    c_ent_tg = st.container()
                else:
                    c_ent_ms, c_ent_tg = st.columns([4.1, 0.9], vertical_alignment="bottom")
                ents_sel_top = c_ent_ms.multiselect(
                    f"🌍 Selecionar {lbl_ent_ui} no gráfico (escolha 1 ou mais para comparar)",
                    options=op_ents,
                    default=ent_vals_default,
                    placeholder=f"Nenhum selecionado — escolha 1 ou mais itens para gerar o gráfico...",
                    key=f"graf_ent_vals_top_{gseq}",
                )
                mostrar_todos_ent = c_ent_tg.toggle(
                    "Todos",
                    value=bool(cfg.get("entidade_mostrar_todos", False)) and not bool(ents_sel_top),
                    disabled=bool(ents_sel_top),
                    help=f"Exibe todos os registros de {lbl_ent_ui} juntos (recomendado usar agrupamento como Média/Soma no Eixo X).",
                    key=f"graf_ent_todos_top_{gseq}",
                )
                cfg["entidade_coluna"] = ent_col_at
                cfg["entidade_valores"] = list(ents_sel_top)
                cfg["entidade_valor"] = ents_sel_top[0] if len(ents_sel_top) == 1 else ""
                cfg["entidade_mostrar_todos"] = bool(mostrar_todos_ent) if not ents_sel_top else False
                if len(ents_sel_top) >= 2:
                    st.caption(f"🔀 **Modo comparação ativo:** {len(ents_sel_top)} itens selecionados em **{lbl_ent_ui}**. Clique na legenda acima do gráfico para ligar/desligar indicadores.")

        def _renderizar_area_grafico() -> None:
            ent_col_chk = cfg.get("entidade_coluna") or ""
            ent_vals_chk = cfg.get("entidade_valores") if isinstance(cfg.get("entidade_valores"), list) else ([cfg["entidade_valor"]] if cfg.get("entidade_valor") else [])
            if (
                ent_col_chk
                and ent_col_chk in df_fonte.columns
                and not ent_vals_chk
                and not bool(cfg.get("entidade_mostrar_todos", False))
            ):
                lbl_chk = col_map.get(ent_col_chk, {}).get("label", ent_col_chk)
                st.caption(f"📊 **Registros no gráfico:** 0 de {len(est.get('dados') or [])} registros totais da tabela")
                st.info(f"🌍 Nenhum **{lbl_chk}** selecionado no momento. Escolha **1 ou mais** itens acima para gerar o gráfico (ou ative o botão **Todos** ao lado).")
                return

            fig, avisos, alerta_escala = construir_figura_plotly(df_fonte, est, cfg)
            fig_meta_top = fig.layout.meta if isinstance(fig.layout.meta, dict) else {}
            if fig_meta_top.get("cg_qtd_regs_plotados") is not None:
                qtd_pts = int(fig_meta_top["cg_qtd_regs_plotados"])
            else:
                qtd_pts = len(fig.data[0].x) if (fig.data and hasattr(fig.data[0], "x") and fig.data[0].x is not None) else (len(fig.data[0].y) if (fig.data and hasattr(fig.data[0], "y") and fig.data[0].y is not None) else len(df_fonte))
                try:
                    if fig.data and hasattr(fig.data[0], "labels") and fig.data[0].labels is not None:
                        qtd_pts = len(fig.data[0].labels)
                except Exception:
                    pass

            st.caption(f"📊 **Registros no gráfico:** {qtd_pts} de {len(est.get('dados') or [])} registros totais da tabela")
            tem_bh_ui = any(s.get("tipo") == "Barras Horizontais" for s in (cfg.get("series") or []))
            if tem_bh_ui and qtd_pts > 40 and int(cfg.get("altura") or 480) < qtd_pts * 16:
                st.caption(f"💡 Dica para **Barras Horizontais** ({qtd_pts} itens): aumente a **Altura (px)** para ~{min(4500, qtd_pts * 18)} px ou ative **📋 Mostrar todos os nomes** para listar cada país sem pular rótulos.")

            if alerta_escala:
                st.info("💡 As séries no mesmo eixo têm magnitudes muito diferentes (>12x), o que achata a série menor. Recomendamos usar **2 Eixos Y independentes** (cada um com sua cor e escala):")
                al1, al2 = st.columns(2)
                if al1.button("⚖️ Usar 2 Eixos Y (Esquerdo + Direito)", use_container_width=True, key=f"btn_fix_eixo_duplo_{gseq}"):
                    salvar_snapshot_undo("Antes de ativar 2 Eixos Y no gráfico", config_override=cfg_antes_snap)
                    cfg["escala"] = "Eixo Duplo"
                    if len(cfg["series"]) > 1:
                        cfg["series"][0]["eixo_y"] = "Esquerdo"
                        for s_rem in cfg["series"][1:]:
                            s_rem["eixo_y"] = "Direito"
                    st.session_state["config_grafico"] = cfg
                    _limpar_widgets_estado_estudio(apenas_grafico=True)
                    st.session_state["_graf_wseq"] = wseq + 1
                    registrar_changelog("Ativou 2 Eixos Y (Esquerdo/Direito) no gráfico")
                    st.rerun()
                if al2.button("📐 Normalizar Séries (0–100%)", use_container_width=True, key=f"btn_fix_norm_{gseq}"):
                    salvar_snapshot_undo("Antes de normalizar séries do gráfico", config_override=cfg_antes_snap)
                    cfg["escala"] = "Normalizado (0-100%)"
                    st.session_state["config_grafico"] = cfg
                    _limpar_widgets_estado_estudio(apenas_grafico=True)
                    st.session_state["_graf_wseq"] = wseq + 1
                    registrar_changelog("Ativou escala Normalizada (0-100%) no gráfico")
                    st.rerun()

            for av in avisos:
                st.info(av)

            raw_title_txt = str(getattr(fig.layout.title, "text", "") or "")
            if "<br>" in raw_title_txt:
                p_tit, p_sub = raw_title_txt.split("<br>", 1)
                p_sub = re.sub(r"<[^>]+>", "", p_sub).strip()
            else:
                p_tit = re.sub(r"<[^>]+>", "", raw_title_txt).strip()
                p_sub = ""
            esc_html = lambda s: str(s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

            hdr_c1, hdr_c2 = st.columns([2.15, 1.85], vertical_alignment="center")
            with hdr_c1:
                st.markdown(
                    f'<div style="line-height:1.25;margin:4px 0 6px 0;">'
                    f'<div style="font-size:1.08rem;font-weight:700;color:#F8FAFC;">{esc_html(p_tit)}</div>'
                    + (f'<div style="font-size:0.78rem;color:#94A3B8;margin-top:2px;">{esc_html(p_sub)}</div>' if p_sub else "")
                    + '</div>',
                    unsafe_allow_html=True,
                )
            with hdr_c2:
                if cfg.get("modo_expandido"):
                    ex1, ex2 = st.columns([1.05, 1.0], vertical_alignment="center")
                else:
                    ex1 = st.container()
                    ex2 = None
                modo_exp_novo = ex1.toggle(
                    "⛶ Expandir Gráfico + Controles (Tela Cheia)",
                    value=bool(cfg.get("modo_expandido")),
                    key=f"graf_exp_{gseq}",
                    help="Expande a área do gráfico para a largura total do monitor mantendo todos os controles abaixo/ao lado.",
                )
                if modo_exp_novo != bool(cfg.get("modo_expandido")):
                    cfg["modo_expandido"] = modo_exp_novo
                    st.session_state["config_grafico"] = cfg
                    st.rerun()
                if ex2 is not None:
                    pos_exp_novo = ex2.radio(
                        "Posição dos controles",
                        options=["Acima", "Ao lado"],
                        index=0 if cfg.get("posicao_controles_exp", "Acima") != "Ao lado" else 1,
                        horizontal=True,
                        key=f"graf_pos_exp_{gseq}",
                    )
                    if pos_exp_novo != cfg.get("posicao_controles_exp", "Acima"):
                        cfg["posicao_controles_exp"] = pos_exp_novo
                        st.session_state["config_grafico"] = cfg
                        st.rerun()

            saved_title_layout = fig.layout.title.to_plotly_json() if fig.layout.title else None
            saved_margin_t = fig.layout.margin.t if (fig.layout.margin and fig.layout.margin.t is not None) else 80
            saved_margin_b = fig.layout.margin.b if (fig.layout.margin and fig.layout.margin.b is not None) else 50
            saved_height_l = fig.layout.height
            saved_annotations = list(fig.layout.annotations or [])
            fig_meta = fig.layout.meta if isinstance(fig.layout.meta, dict) else {}
            fonte_rodape_ui = str(fig_meta.get("cg_fonte_rodape") or "").strip()
            extra_rod_ui = int(fig_meta.get("cg_extra_rodape_px") or 0)

            anns_sem_rodape = [a for a in saved_annotations if getattr(a, "name", None) != "cg_fonte_rodape"]
            ui_layout_upd: Dict[str, Any] = {
                "title": None,
                "annotations": anns_sem_rodape,
                "margin": dict(
                    t=max(46, int(saved_margin_t) - 44),
                    b=max(36, int(saved_margin_b) - extra_rod_ui),
                ),
            }
            if saved_height_l is not None and extra_rod_ui > 0:
                ui_layout_upd["height"] = max(280, int(saved_height_l) - extra_rod_ui)
            fig.update_layout(**ui_layout_upd)

            larg_px = int(cfg.get("largura") or 0)
            if bool(cfg.get("auto_dimensoes")) and getattr(fig.layout, "width", None):
                larg_px = int(fig.layout.width)
            if larg_px > 0:
                renderizar_grafico_largura_personalizada(fig, larg_px)
            else:
                st.plotly_chart(
                    fig,
                    use_container_width=True,
                    config={
                        "displaylogo": False,
                        "responsive": True,
                        "scrollZoom": False,
                    },
                )

            if fonte_rodape_ui:
                st.markdown(
                    f'<div style="font-size:0.78rem;color:#94A3B8;line-height:1.45;margin:4px 2px 12px 2px;white-space:normal;word-break:break-word;overflow-wrap:anywhere;">'
                    f'{esc_html(fonte_rodape_ui)}'
                    f'</div>',
                    unsafe_allow_html=True,
                )

            restore_kw: Dict[str, Any] = {
                "annotations": saved_annotations,
                "margin": dict(t=saved_margin_t, b=saved_margin_b),
            }
            if saved_title_layout is not None:
                restore_kw["title"] = saved_title_layout
            if saved_height_l is not None:
                restore_kw["height"] = saved_height_l
            fig.update_layout(**restore_kw)

            html_graf = fig.to_html(full_html=True, include_plotlyjs="cdn").encode("utf-8")
            st.download_button(
                "🌐 Baixar Gráfico Interativo (.html)",
                data=html_graf,
                file_name="grafico_interativo.html",
                mime="text/html",
                key=f"btn_dl_html_graf_{gseq}",
            )

        if eh_painel_lateral:
            col_ctrl_lat, col_graf_lat = st.columns([1.05, 2.35], gap="medium", vertical_alignment="top")
            with col_ctrl_lat:
                _renderizar_controles_grafico()
            if json.dumps(cfg_antes_snap, sort_keys=True) != json.dumps(cfg, sort_keys=True):
                salvar_snapshot_undo("Antes de alterar configuração do gráfico", config_override=cfg_antes_snap)
            st.session_state["config_grafico"] = cfg
            with col_graf_lat:
                _renderizar_area_grafico()
        else:
            _renderizar_controles_grafico()
            if json.dumps(cfg_antes_snap, sort_keys=True) != json.dumps(cfg, sort_keys=True):
                salvar_snapshot_undo("Antes de alterar configuração do gráfico", config_override=cfg_antes_snap)
            st.session_state["config_grafico"] = cfg
            _renderizar_area_grafico()

        hist_graf = st.session_state.get("historico_versoes") or []
        with ph_undo_graf:
            if st.button(
                f"↩ Desfazer ({len(hist_graf)})",
                use_container_width=True,
                disabled=len(hist_graf) == 0,
                key=f"btn_undo_graf_{gseq}",
            ):
                if desfazer_ultima_acao():
                    st.toast("Última alteração desfeita!", icon="↩️")
                    st.rerun(scope="app")


# ==============================================================================
# 9. TELA DE AUTENTICAÇÃO
# ==============================================================================
def renderizar_tela_login() -> None:
    sincronizar_cookie_browser_js()

    url, key, redirect_url = ler_secrets_supabase()
    supabase_configurado = bool(url and key and SUPABASE_DISPONIVEL)

    st.markdown(
        """
        <div class="cg-login-hero">
            <div class="cg-login-hero-icon">📊</div>
            <h1 class="cg-login-hero-title">Estúdio de Gráficos IA</h1>
            <p class="cg-login-hero-sub">
                Pesquise dados reais com IA, edite tabelas em nuvem e crie gráficos profissionais no PC ou celular.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_esq, col_centro, col_dir = st.columns([0.9, 1.45, 0.9])
    with col_centro:
        st.markdown("<span class='cg-login-card-host' style='display:none;'></span>", unsafe_allow_html=True)

        if st.session_state.get("auth_flash_error"):
            st.error(st.session_state.pop("auth_flash_error"))

        if not supabase_configurado:
            st.warning(
                "Secrets do Supabase ainda não configurados (`[supabase]` `url` e `key`). "
                "Configure em `.streamlit/secrets.toml` (local) ou em **Settings > Secrets** no Streamlit Cloud."
            )
            if st.button("🚀 Entrar em Modo Local Temporário (sem nuvem)", type="primary", use_container_width=True):
                st.session_state["auth_user"] = {
                    "id": "local-temp",
                    "email": "Modo Local (Sem Nuvem)",
                    "modo_local": True,
                }
                st.rerun()
            return

        pkce_store_at = obter_infra_supabase().get("pkce_store", {})
        url_cache_at = st.session_state.get("oauth_google_url_cache") or ""
        m_sid_cache = re.search(r"sid=([a-f0-9]+)", url_cache_at)
        if not url_cache_at or not m_sid_cache or m_sid_cache.group(1) not in pkce_store_at:
            st.session_state["oauth_google_url_cache"] = gerar_url_google_sso(url, key, redirect_url)

        oauth_url = st.session_state.get("oauth_google_url_cache")
        if oauth_url:
            st.markdown(
                f'<a class="cg-sso-btn" href="{oauth_url}" target="_blank" rel="noopener noreferrer">'
                f'<img src="https://www.gstatic.com/firebasejs/ui/2.0.0/images/auth/google.svg" width="20" height="20"/>'
                f'Entrar com Google (SSO)</a>',
                unsafe_allow_html=True,
            )
            st.write("")

        def _fixar_aba_login(nome_aba: str) -> None:
            st.session_state["cg_login_tabs"] = nome_aba

        aba_entrar, aba_criar, aba_recuperar = st.tabs(
            ["🔑 Entrar", "🆕 Criar Conta", "📧 Recuperar Senha"],
            key="cg_login_tabs",
            default="🔑 Entrar",
            on_change="rerun",
        )

        with aba_entrar:
            with st.form("form_login_email"):
                email_in = st.text_input("E-mail", placeholder="seu@email.com")
                senha_in = st.text_input("Senha", type="password", placeholder="Sua senha")
                enviar_login = st.form_submit_button("Entrar com E-mail e Senha", type="primary", use_container_width=True)
                if enviar_login:
                    if not email_in or not senha_in:
                        st.error("Preencha e-mail e senha.")
                    else:
                        try:
                            client = criar_cliente_supabase_sessao(url, key)
                            resp = client.auth.sign_in_with_password({"email": email_in.strip(), "password": senha_in})
                            if resp.session and resp.user:
                                registrar_sessao_ativa(resp.user, resp.session, client, recarregar_projetos=True)
                                st.rerun()
                        except Exception as exc:
                            st.error(f"Não foi possível entrar: {exc}")

        faltando_email = secrets_faltando_codigo_email()

        with aba_criar:
            if faltando_email:
                st.warning(
                    "📧 Para criar conta com confirmação por código no e-mail, adicione no **topo** dos **Secrets** "
                    "(antes de `[supabase]` / `[app]`): "
                    + ", ".join(f"`{k}`" for k in faltando_email)
                    + " *(e opcionalmente `SMTP_PORT` e `SMTP_FROM`)*."
                )
            else:
                with st.container(border=True):
                    novo_email = st.text_input(
                        "Seu melhor e-mail",
                        placeholder="seu@email.com",
                        key="cg_up_em",
                    ).strip().lower()
                    if st.button(
                        "Enviar código de confirmação",
                        key="cg_up_btn_env",
                        use_container_width=True,
                        on_click=_fixar_aba_login,
                        args=("🆕 Criar Conta",),
                    ):
                        if "@" not in novo_email or "." not in novo_email:
                            st.error("Informe um e-mail válido.")
                        else:
                            try:
                                admin_cli = _criar_cliente_admin_supabase()
                                usr_ex = _buscar_usuario_supabase_por_email(admin_cli, novo_email) if admin_cli else None
                                if usr_ex is not None:
                                    app_meta_ex = getattr(usr_ex, "app_metadata", None) or {}
                                    provs_ex = [str(p).lower() for p in (app_meta_ex.get("providers") or [])] if isinstance(app_meta_ex, dict) else []
                                    if provs_ex and "email" not in provs_ex:
                                        st.error("Esse e-mail já possui conta (Google). Use 'Entrar com Google' ou a aba 'Recuperar Senha' para definir uma senha.")
                                    else:
                                        st.error("Esse e-mail já possui conta cadastrada. Use Entrar ou Recuperar Senha.")
                                else:
                                    pt_ant = _obter_codigo_auth("cadastro", novo_email) or {}
                                    if time.time() - float(pt_ant.get("enviado_em", 0.0) or 0.0) < 60:
                                        st.warning("Aguarde 1 minuto antes de solicitar outro código.")
                                    else:
                                        codigo_6 = f"{secrets.randbelow(1_000_000):06d}"
                                        _armazenar_codigo_auth("cadastro", novo_email, codigo_6, ttl_seg=900)
                                        try:
                                            enviar_email_codigo_verificacao(novo_email, codigo_6, finalidade="cadastro", minutos=15)
                                        except Exception:
                                            _remover_codigo_auth("cadastro", novo_email)
                                            raise
                                        st.success("Código enviado! Confira sua caixa de entrada e o spam (válido por 15 min).")
                            except Exception:
                                st.error("Erro ao enviar o e-mail. Confira as configurações SMTP e SUPABASE_SERVICE_ROLE_KEY nos Secrets.")

                    with st.form("form_signup_email", border=False):
                        cod_up = st.text_input("Código (6 dígitos)", placeholder="000000", key="cg_up_cod").strip()
                        nova_senha = st.text_input("Crie uma senha (mín. 6 caracteres)", type="password", key="cg_up_sn")
                        conf_senha = st.text_input("Confirme a senha", type="password", key="cg_up_sc")
                        enviar_cad = st.form_submit_button("Confirmar e Criar Conta", type="primary", use_container_width=True)
                        if enviar_cad:
                            if "@" not in novo_email or "." not in novo_email:
                                st.error("Informe um e-mail válido acima.")
                            elif not cod_up:
                                st.error("Informe o código de 6 dígitos enviado para o seu e-mail.")
                            elif len(nova_senha) < 6:
                                st.error("A senha deve ter pelo menos 6 caracteres.")
                            elif nova_senha != conf_senha:
                                st.error("As senhas não coincidem.")
                            else:
                                try:
                                    pt = _obter_codigo_auth("cadastro", novo_email)
                                    if not pt or not pt.get("hash"):
                                        st.error("Código inválido ou expirado. Clique em Enviar código acima.")
                                    elif time.time() > float(pt.get("exp", 0.0) or 0.0):
                                        _remover_codigo_auth("cadastro", novo_email)
                                        st.error("Código expirado. Clique em Enviar código acima.")
                                    elif int(pt.get("tentativas", 0) or 0) >= 5:
                                        _remover_codigo_auth("cadastro", novo_email)
                                        st.error("Muitas tentativas inválidas. Clique em Enviar código acima.")
                                    elif not verificar_codigo_auth(cod_up, pt.get("salt", ""), pt.get("hash", "")):
                                        pt["tentativas"] = int(pt.get("tentativas", 0) or 0) + 1
                                        if pt["tentativas"] >= 5:
                                            _remover_codigo_auth("cadastro", novo_email)
                                        st.error("Código incorreto.")
                                    else:
                                        admin_cli = _criar_cliente_admin_supabase()
                                        if not admin_cli:
                                            st.error("SUPABASE_SERVICE_ROLE_KEY não configurada nos Secrets.")
                                        elif _buscar_usuario_supabase_por_email(admin_cli, novo_email) is not None:
                                            _remover_codigo_auth("cadastro", novo_email)
                                            st.error("Esse e-mail já possui conta cadastrada.")
                                        else:
                                            admin_cli.auth.admin.create_user(
                                                {
                                                    "email": novo_email,
                                                    "password": nova_senha,
                                                    "email_confirm": True,
                                                }
                                            )
                                            _remover_codigo_auth("cadastro", novo_email)
                                            client = criar_cliente_supabase_sessao(url, key)
                                            resp = client.auth.sign_in_with_password({"email": novo_email, "password": nova_senha})
                                            if resp.session and resp.user:
                                                registrar_sessao_ativa(resp.user, resp.session, client, recarregar_projetos=True)
                                            st.success("Conta criada e e-mail confirmado com sucesso!")
                                            st.rerun()
                                except Exception as exc:
                                    st.error(f"Erro ao criar conta: {exc}")

        with aba_recuperar:
            if faltando_email:
                st.warning(
                    "📧 Para recuperar senha por código no e-mail, adicione no **topo** dos **Secrets** "
                    "(antes de `[supabase]` / `[app]`): "
                    + ", ".join(f"`{k}`" for k in faltando_email)
                    + " *(e opcionalmente `SMTP_PORT` e `SMTP_FROM`)*."
                )
            else:
                with st.container(border=True):
                    email_rec = st.text_input(
                        "E-mail cadastrado",
                        placeholder="seu@email.com",
                        key="cg_rec_em",
                    ).strip().lower()
                    if st.button(
                        "Enviar código",
                        key="cg_rec_btn_env",
                        use_container_width=True,
                        on_click=_fixar_aba_login,
                        args=("📧 Recuperar Senha",),
                    ):
                        if not email_rec or "@" not in email_rec or "." not in email_rec:
                            st.error("Informe um e-mail válido.")
                        else:
                            try:
                                rt_ant = _obter_codigo_auth("recuperacao", email_rec) or {}
                                if time.time() - float(rt_ant.get("enviado_em", 0.0) or 0.0) < 60:
                                    st.warning("Aguarde 1 minuto antes de solicitar outro código.")
                                else:
                                    admin_cli = _criar_cliente_admin_supabase()
                                    usr_r = _buscar_usuario_supabase_por_email(admin_cli, email_rec) if admin_cli else None
                                    if usr_r is not None:
                                        codigo_6 = f"{secrets.randbelow(1_000_000):06d}"
                                        _armazenar_codigo_auth("recuperacao", email_rec, codigo_6, ttl_seg=900)
                                        try:
                                            enviar_email_codigo_verificacao(email_rec, codigo_6, finalidade="recuperacao", minutos=15)
                                        except Exception:
                                            _remover_codigo_auth("recuperacao", email_rec)
                                            raise
                                    st.success("Se o e-mail estiver cadastrado, enviamos um código de 6 dígitos (válido por 15 min).")
                            except Exception:
                                st.error("Erro ao enviar o e-mail. Confira as configurações SMTP e SUPABASE_SERVICE_ROLE_KEY nos Secrets.")

                    with st.form("form_reset_senha", border=False):
                        cod_rec = st.text_input("Código (6 dígitos)", placeholder="000000", key="cg_rec_cod").strip()
                        sn_r1 = st.text_input("Nova senha (mín. 6 caracteres)", type="password", key="cg_rec_sn1")
                        sn_r2 = st.text_input("Confirme a nova senha", type="password", key="cg_rec_sn2")
                        enviar_rec = st.form_submit_button(
                            "Redefinir Senha",
                            type="primary",
                            use_container_width=True,
                            on_click=_fixar_aba_login,
                            args=("📧 Recuperar Senha",),
                        )
                        if enviar_rec:
                            if not email_rec or "@" not in email_rec or "." not in email_rec:
                                st.error("Informe um e-mail válido acima.")
                            elif not cod_rec:
                                st.error("Informe o código recebido no e-mail.")
                            elif len(sn_r1) < 6:
                                st.error("A nova senha deve ter pelo menos 6 caracteres.")
                            elif sn_r1 != sn_r2:
                                st.error("As senhas não coincidem.")
                            else:
                                try:
                                    rt = _obter_codigo_auth("recuperacao", email_rec)
                                    if not rt or not rt.get("hash"):
                                        st.error("Código inválido ou expirado. Clique em Enviar código acima.")
                                    elif time.time() > float(rt.get("exp", 0.0) or 0.0):
                                        _remover_codigo_auth("recuperacao", email_rec)
                                        st.error("Código expirado. Clique em Enviar código acima.")
                                    elif int(rt.get("tentativas", 0) or 0) >= 5:
                                        _remover_codigo_auth("recuperacao", email_rec)
                                        st.error("Muitas tentativas inválidas. Clique em Enviar código acima.")
                                    elif not verificar_codigo_auth(cod_rec, rt.get("salt", ""), rt.get("hash", "")):
                                        rt["tentativas"] = int(rt.get("tentativas", 0) or 0) + 1
                                        if rt["tentativas"] >= 5:
                                            _remover_codigo_auth("recuperacao", email_rec)
                                        st.error("Código incorreto.")
                                    else:
                                        admin_cli = _criar_cliente_admin_supabase()
                                        usr_r = _buscar_usuario_supabase_por_email(admin_cli, email_rec) if admin_cli else None
                                        if not admin_cli or usr_r is None:
                                            _remover_codigo_auth("recuperacao", email_rec)
                                            st.error("Não foi possível localizar a conta para redefinir a senha.")
                                        else:
                                            admin_cli.auth.admin.update_user_by_id(
                                                str(usr_r.id),
                                                {"password": sn_r1, "email_confirm": True},
                                            )
                                            _remover_codigo_auth("recuperacao", email_rec)
                                            client = criar_cliente_supabase_sessao(url, key)
                                            resp = client.auth.sign_in_with_password({"email": email_rec, "password": sn_r1})
                                            if resp.session and resp.user:
                                                registrar_sessao_ativa(resp.user, resp.session, client, recarregar_projetos=True)
                                            st.success("Senha redefinida com sucesso!")
                                            st.rerun()
                                except Exception as exc:
                                    st.error(f"Erro ao redefinir a senha: {exc}")


@st.dialog("🔑 Trocar Senha")
def modal_trocar_senha() -> None:
    auth_user = st.session_state.get("auth_user") or {}
    email_raw = str(auth_user.get("email") or "").strip().lower()
    if not email_raw or auth_user.get("modo_local"):
        st.warning("Faça login com sua conta na nuvem para alterar a senha.")
        return

    url, key, _ = ler_secrets_supabase()
    client = obter_cliente_autenticado()
    if not url or not key or not client:
        st.error("Sessão expirada. Saia e entre novamente para trocar a senha.")
        return

    providers: List[str] = []
    try:
        u_resp = client.auth.get_user()
        u_obj = getattr(u_resp, "user", None)
        app_meta = getattr(u_obj, "app_metadata", None) or {}
        if isinstance(app_meta, dict):
            raw_prov = app_meta.get("providers") or []
            if isinstance(raw_prov, list):
                providers = [str(p).lower() for p in raw_prov]
            elif app_meta.get("provider"):
                providers = [str(app_meta["provider"]).lower()]
    except Exception:
        providers = []

    tem_senha_email = ("email" in providers) if providers else True
    st.caption(f"Conta: **{email_raw}**")
    if not tem_senha_email:
        st.info("Você entrou com **Google** e ainda não possui senha local. Defina uma abaixo se quiser também entrar com e-mail e senha.")

    with st.form("cg_modal_form_trocar_senha"):
        sn_atual = ""
        if tem_senha_email:
            sn_atual = st.text_input("Senha atual:", type="password", key="cg_mod_sn_atual")
        sn_nova = st.text_input("Nova senha (mín. 6 caracteres):", type="password", key="cg_mod_sn_nova")
        sn_conf = st.text_input("Confirme a nova senha:", type="password", key="cg_mod_sn_conf")
        ok_sn = st.form_submit_button("💾 Salvar nova senha", type="primary", use_container_width=True)
        if ok_sn:
            if tem_senha_email and not sn_atual:
                st.error("Informe sua senha atual.")
            elif len(sn_nova) < 6:
                st.error("A nova senha deve ter pelo menos 6 caracteres.")
            elif sn_nova != sn_conf:
                st.error("A confirmação não coincide com a nova senha.")
            elif tem_senha_email and sn_nova == sn_atual:
                st.error("A nova senha deve ser diferente da senha atual.")
            else:
                try:
                    if tem_senha_email:
                        chk_client = criar_cliente_supabase_sessao(url, key)
                        chk_client.auth.sign_in_with_password({"email": email_raw, "password": sn_atual})
                    client.auth.update_user({"password": sn_nova})
                    st.success("Senha atualizada com sucesso!")
                except Exception as exc:
                    msg_err = str(exc).lower()
                    if "invalid login" in msg_err or "invalid_credentials" in msg_err:
                        st.error("Senha atual incorreta.")
                    else:
                        st.error(f"Erro ao atualizar a senha: {exc}")


# ==============================================================================
# 10. APLICAÇÃO PRINCIPAL (USUÁRIO LOGADO)
# ==============================================================================
def renderizar_app_principal() -> None:
    sincronizar_cookie_browser_js()
    if restaurar_projeto_ao_recarregar():
        return

    auth_user = st.session_state["auth_user"]
    eh_local = bool(auth_user.get("modo_local"))

    h1, h2 = st.columns([4, 1.15], vertical_alignment="center")
    with h1:
        est_at = st.session_state.get("estudio_atual")
        titulo_top = est_at.get("titulo") if est_at else "Estúdio de Gráficos IA"
        st.markdown(
            f'<div class="cg-header-card">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;">'
            f'<div><h2 style="margin:0;font-size:1.55rem;font-weight:800;color:#F8FAFC;line-height:1.2;">📊 {titulo_top}</h2>'
            f'<div style="color:#94A3B8;font-size:0.92rem;margin-top:4px;">{(est_at or {}).get("resumo_contexto") or "Crie ou carregue uma tabela para começar."}</div></div>'
            f'<span class="cg-badge">👤 {auth_user.get("email")}</span>'
            f'</div></div>',
            unsafe_allow_html=True,
        )
    with h2:
        if not eh_local:
            st.markdown("<span class='cg-btn-pwd-host' style='display:none;'></span>", unsafe_allow_html=True)
            if st.button("🔑 Trocar Senha", use_container_width=True, key="btn_trocar_senha_top"):
                modal_trocar_senha()
        st.markdown("<span class='cg-btn-logout-host' style='display:none;'></span>", unsafe_allow_html=True)
        if st.button("🚪 Sair (Logout)", use_container_width=True):
            fazer_logout()
        if st.session_state.get("historico_versoes"):
            qtd_u = len(st.session_state["historico_versoes"])
            if st.button(f"↩ Desfazer ({qtd_u})", use_container_width=True):
                if desfazer_ultima_acao():
                    st.toast("Última alteração desfeita!", icon="↩️")
                    st.rerun()
        if st.session_state.get("estudio_atual"):
            if st.button("🆕 Novo Projeto", use_container_width=True, key="btn_novo_projeto_zero"):
                draft_np = st.session_state.get("_ed_draft")
                ed_tok_np = f"{st.session_state.get('bridge_seq', 1)}_{st.session_state.get('_ed_session_seq', 1)}"
                edicao_direta_suja = bool(
                    st.session_state.get("modo_edicao_tabela")
                    and isinstance(draft_np, dict)
                    and draft_np.get("token") == ed_tok_np
                    and draft_np.get("dirty")
                )
                nao_salvo_nuvem = bool(
                    not eh_local
                    and (
                        not st.session_state.get("projeto_atual_id")
                        or st.session_state.get("_projeto_alterado_nao_salvo")
                    )
                )
                if edicao_direta_suja or nao_salvo_nuvem or st.session_state.get("_projeto_alterado_nao_salvo"):
                    st.session_state["_confirmar_novo_projeto"] = True
                    st.rerun()
                else:
                    executar_novo_projeto_zero()
                    st.toast("Novo projeto iniciado do zero!", icon="🆕")
                    st.rerun()

    if st.session_state.get("_confirmar_novo_projeto") and st.session_state.get("estudio_atual"):
        st.warning("⚠️ Você iniciou alterações ou ainda não salvou este projeto. Deseja descartar as edições e iniciar um novo projeto?")
        np1, np2 = st.columns(2)
        if np1.button("🗑️ Sim, descartar edições", type="primary", use_container_width=True, key="btn_conf_novo_proj_zero"):
            executar_novo_projeto_zero()
            st.toast("Novo projeto iniciado do zero!", icon="🆕")
            st.rerun()
        if np2.button("✖️ Cancelar", use_container_width=True, key="btn_canc_novo_proj_zero"):
            st.session_state["_confirmar_novo_projeto"] = False
            st.rerun()

    if not eh_local:
        projetos = carregar_lista_projetos_usuario(forcar=False)
        with st.expander(f"💾 Meus Projetos Salvos na Nuvem ({len(projetos)})", expanded=False):
            p_c1, p_c2, p_c3 = st.columns([2.2, 1.2, 1.2], vertical_alignment="bottom")
            est_at = st.session_state.get("estudio_atual")
            nome_save = p_c1.text_input(
                "Nome para salvar",
                value=(est_at or {}).get("titulo") or "",
                placeholder="Ex: Ranking PIB Global 2025",
                key=f"inp_nome_salvar_nuvem_{st.session_state.get('bridge_seq', 1)}",
            )
            if p_c2.button("💾 Salvar / Atualizar", type="primary", use_container_width=True, disabled=not bool(est_at)):
                ok, msg = salvar_projeto_supabase(nome_save, criar_novo=False)
                st.toast(msg, icon="✅" if ok else "⚠️")
                if ok:
                    st.rerun()
            if p_c3.button("📑 Salvar como Novo", use_container_width=True, disabled=not bool(est_at)):
                ok, msg = salvar_projeto_supabase(nome_save, criar_novo=True)
                st.toast(msg, icon="✅" if ok else "⚠️")
                if ok:
                    st.rerun()

            st.divider()
            if not projetos:
                st.caption("Você ainda não tem projetos salvos na sua conta.")
            else:
                op_proj = {p["id"]: f"{p['titulo']} ({str(p.get('updated_at', ''))[:10]})" for p in projetos}
                l1, l2, l3, l4 = st.columns([2.6, 1, 1, 1], vertical_alignment="bottom")
                sel_id = l1.selectbox(
                    "Selecione um projeto salvo",
                    options=list(op_proj.keys()),
                    format_func=lambda pid: op_proj[pid],
                    key="sel_proj_nuvem",
                )
                if l2.button("📂 Abrir", use_container_width=True, key="btn_abrir_proj_nuvem"):
                    st.session_state["mostrar_renomear_proj"] = False
                    ok, msg = carregar_projeto_supabase(sel_id)
                    st.toast(msg, icon="📂" if ok else "⚠️")
                    if ok:
                        st.rerun()
                if l3.button("✏️ Renomear", use_container_width=True, key="btn_toggle_ren_proj"):
                    st.session_state["mostrar_renomear_proj"] = not st.session_state.get("mostrar_renomear_proj", False)
                    st.rerun()
                if l4.button("🗑️ Excluir", use_container_width=True, key="btn_excluir_proj_nuvem"):
                    st.session_state["mostrar_renomear_proj"] = False
                    ok, msg = excluir_projeto_supabase(sel_id)
                    st.toast(msg, icon="🗑️" if ok else "⚠️")
                    if ok:
                        st.rerun()

                if st.session_state.get("mostrar_renomear_proj"):
                    proj_sel_obj = next((p for p in projetos if p["id"] == sel_id), None)
                    titulo_atual_p = proj_sel_obj["titulo"] if proj_sel_obj else ""
                    rc1, rc2, rc3 = st.columns([2.8, 1.1, 1.1], vertical_alignment="bottom")
                    novo_nome_ren = rc1.text_input(
                        "Novo nome para o projeto",
                        value=titulo_atual_p,
                        placeholder="Digite o novo nome...",
                        key=f"inp_renomear_proj_{sel_id}",
                    )
                    if rc2.button("✅ Salvar Nome", type="primary", use_container_width=True, key="btn_conf_ren_proj"):
                        ok, msg = renomear_projeto_supabase(sel_id, novo_nome_ren)
                        st.toast(msg, icon="✏️" if ok else "⚠️")
                        if ok:
                            st.session_state["mostrar_renomear_proj"] = False
                            st.rerun()
                    if rc3.button("✖️ Cancelar", use_container_width=True, key="btn_canc_ren_proj"):
                        st.session_state["mostrar_renomear_proj"] = False
                        st.rerun()

    if "_sync_exp_ia_principal" in st.session_state:
        _val_sync_exp = bool(st.session_state.pop("_sync_exp_ia_principal"))
        st.session_state["_ia_expander_aberto"] = _val_sync_exp
        if _SUPORTA_KEY_EXPANDER_IA:
            st.session_state["exp_ia_principal"] = _val_sync_exp

    _exp_ia_default = st.session_state.get("_ia_expander_aberto")
    if _exp_ia_default is None:
        _exp_ia_default = not bool(st.session_state.get("estudio_atual"))
        st.session_state["_ia_expander_aberto"] = _exp_ia_default

    _exp_ia_kwargs: Dict[str, Any] = {}
    if _SUPORTA_KEY_EXPANDER_IA:
        def _ao_alternar_exp_ia() -> None:
            st.session_state["_ia_expander_aberto"] = bool(st.session_state.get("exp_ia_principal"))

        _exp_ia_kwargs["key"] = "exp_ia_principal"
        _exp_ia_kwargs["on_change"] = _ao_alternar_exp_ia
        if "exp_ia_principal" not in st.session_state:
            _exp_ia_kwargs["expanded"] = bool(_exp_ia_default)
    else:
        _exp_ia_kwargs["expanded"] = bool(_exp_ia_default)

    with st.expander("🤖 Criar com IA / Pedir Alterações (Google AI Studio + Tampermonkey)", **_exp_ia_kwargs):
        est_at = st.session_state.get("estudio_atual")
        if est_at:
            aba_alt, aba_novo, aba_bm, aba_import = st.tabs([
                "🔄 Pedir Alteração no Projeto Atual",
                "✨ Criar Novo Tema do Zero",
                "🏦 Banco Mundial (Oficial)",
                "📥 Importar Backup (.json)",
            ])
        else:
            aba_novo, aba_bm, aba_import = st.tabs([
                "✨ Criar Novo Tema com IA",
                "🏦 Banco Mundial (Oficial)",
                "📥 Importar Backup (.json)",
            ])
            aba_alt = None

        if aba_alt is not None:
            with aba_alt:
                st.markdown(
                    '<div class="cg-ai-note">'
                    '<span class="cg-ai-badge">Ai</span>'
                    '<span>A IA receberá o <strong>Estado Real Atual</strong> da tabela/gráfico e tudo o que você mudou manualmente (<code>changelog_usuario</code>).</span>'
                    '</div>',
                    unsafe_allow_html=True,
                )

                colunas_est_alt = est_at.get("colunas") or []
                dados_est_alt = est_at.get("dados") or []
                col_map_alt = {c["key"]: c for c in colunas_est_alt if c.get("key")}
                keys_todas_alt = [c["key"] for c in colunas_est_alt if c.get("key")]

                filtro_recorte_tupla: Optional[Tuple[str, str]] = None
                if keys_todas_alt and len(dados_est_alt) > 0:
                    # Por padrão usa a 1ª coluna da tabela; se o usuário já tiver uma coluna de entidade no gráfico usa ela
                    idx_col_def = 0
                    col_ent_cfg = (st.session_state.get("config_grafico") or {}).get("entidade_coluna")
                    if col_ent_cfg and col_ent_cfg in keys_todas_alt:
                        idx_col_def = keys_todas_alt.index(col_ent_cfg)

                    c_esc_col, c_esc_val = st.columns([1.6, 2.4], vertical_alignment="bottom")
                    col_escopo_sel = c_esc_col.selectbox(
                        "🎯 Filtrar escopo pela coluna:",
                        options=keys_todas_alt,
                        index=idx_col_def,
                        format_func=lambda k: col_map_alt.get(k, {}).get("label", k),
                        key="sel_col_escopo_alt_ia",
                        on_change=_manter_expander_ia_aberto,
                        help="Escolha a coluna base (geralmente a 1ª coluna, ex: País, Empresa, Produto ou Categoria) para enviar somente as linhas desejadas para a IA.",
                    )

                    valores_unicos_col = sorted({str(r.get(col_escopo_sel, "")).strip() for r in dados_est_alt if str(r.get(col_escopo_sel, "")).strip() != ""})
                    opcoes_recorte = ["(Tabela inteira)"] + valores_unicos_col

                    idx_val_def = 0
                    val_graf_at = (st.session_state.get("config_grafico") or {}).get("entidade_valor")
                    if val_graf_at and val_graf_at in opcoes_recorte:
                        idx_val_def = opcoes_recorte.index(val_graf_at)

                    sel_rec = c_esc_val.selectbox(
                        "Enviar para a IA apenas os dados de:",
                        options=opcoes_recorte,
                        index=idx_val_def,
                        key=f"sel_val_escopo_alt_{col_escopo_sel}",
                        on_change=_manter_expander_ia_aberto,
                        help="Escolha '(Tabela inteira)' para enviar todos os dados ou selecione um item/linha específica para enviar um prompt leve e focado. O Estúdio mescla os dados atualizados de volta na tabela sem mexer nas outras linhas!",
                    )

                    if sel_rec != "(Tabela inteira)":
                        filtro_recorte_tupla = (col_escopo_sel, sel_rec)
                        qtd_sub = len([r for r in dados_est_alt if str(r.get(col_escopo_sel, "")).strip().lower() == sel_rec.strip().lower()])
                        col_lbl_esc = html.escape(str(col_map_alt.get(col_escopo_sel, {}).get("label", col_escopo_sel)))
                        val_esc = html.escape(str(sel_rec))
                        st.markdown(
                            f'<div class="cg-compact-banner">'
                            f'<span>⚡ <strong>Prompt compacto ativo:</strong> A IA receberá apenas '
                            f'<span class="cg-compact-num">{qtd_sub}</span> registro(s) onde '
                            f'<span class="cg-compact-chip">{col_lbl_esc} = {val_esc}</span> '
                            f'(em vez de todos os <span class="cg-compact-num">{len(dados_est_alt)}</span> registros da tabela!).</span>'
                            f'</div>',
                            unsafe_allow_html=True,
                        )

                pedido_alt = st.text_area(
                    "Peça à IA para adicionar colunas, incluir novas informações ou ajustar tabela/gráfico...",
                    value=st.session_state.get("ultimo_pedido_ia", ""),
                    placeholder="Ex: Preencha os dados de resultado primário e nominal que faltam para os Estados Unidos.",
                    height=85,
                    key="ta_pedido_alteracao_ia",
                    on_change=_manter_expander_ia_aberto,
                )
                st.session_state["ultimo_pedido_ia"] = pedido_alt
                if "_sync_rad_modo_ia_alt" in st.session_state:
                    st.session_state["rad_modo_ia_alt"] = st.session_state.pop("_sync_rad_modo_ia_alt")
                _idx_modo_alt = 0 if st.session_state.get("modo_aplicacao_ia", "adicionar") != "substituir" else 1
                _rad_alt_kwargs: Dict[str, Any] = {
                    "options": _OPCOES_MODO_CARGA_IA,
                    "horizontal": True,
                    "key": "rad_modo_ia_alt",
                    "on_change": _ao_mudar_modo_ia_alt,
                    "help": "Por padrão ('Adicionar'), os novos registros retornados pela IA são mesclados sem apagar a tabela atual. Escolha 'Substituir toda a tabela atual' somente quando quiser trocar todos os dados.",
                }
                if "rad_modo_ia_alt" not in st.session_state:
                    _rad_alt_kwargs["index"] = _idx_modo_alt
                st.radio("📥 Como aplicar a resposta da IA na tabela:", **_rad_alt_kwargs)

                serie_hist_cfg_alt = _renderizar_controles_serie_historica("alt")
                metodologia_alt = _renderizar_seletor_metodologia_ia("alt")
                if st.session_state.get("changelog_usuario"):
                    with st.expander(f"📝 Alterações manuais rastreadas ({len(st.session_state['changelog_usuario'])})"):
                        for ch in st.session_state["changelog_usuario"]:
                            st.markdown(f"- {ch}")

                if _cg_image_paste_comp is not None:
                    res_img_alt = _cg_image_paste_comp(
                        reset_seq=st.session_state.get("_ia_img_reset_seq", 1),
                        key="cg_img_paste_alt",
                    )
                    if isinstance(res_img_alt, dict) and isinstance(res_img_alt.get("images"), list):
                        st.session_state["_ia_imgs_alt"] = res_img_alt["images"]
                imgs_alt = st.session_state.get("_ia_imgs_alt") or []

                pedido_fallback = (
                    "Analise a(s) imagem(ns) anexada(s) e aplique as atualizações necessárias no projeto atual."
                    if imgs_alt
                    else (
                        "Expanda ou atualize o projeto atual para o formato de série histórica conforme a configuração definida, preservando os indicadores existentes."
                        if serie_hist_cfg_alt
                        else "Revise e aprimore os dados atuais mantendo todas as colunas e registros."
                    )
                )
                prompt_alt = montar_prompt_alteracao(
                    pedido_alt.strip() or pedido_fallback,
                    tem_imagens=bool(imgs_alt),
                    filtro_entidade=filtro_recorte_tupla,
                    serie_historica_cfg=serie_hist_cfg_alt,
                    modo_aplicacao=st.session_state.get("modo_aplicacao_ia", "adicionar"),
                    fonte_metodologia=metodologia_alt,
                )
                qtd_est_env = len([r for r in dados_est_alt if str(r.get(filtro_recorte_tupla[0], "")).strip().lower() == filtro_recorte_tupla[1].strip().lower()]) if filtro_recorte_tupla else max(5, len(dados_est_alt))
                if serie_hist_cfg_alt:
                    qtd_est_env = max(25, qtd_est_env)
                tema_btn = f"Alteração: {filtro_recorte_tupla[1]}" if filtro_recorte_tupla else f"Alteração: {est_at.get('titulo', '')}"
                renderizar_ponte_tampermonkey(
                    prompt_texto=prompt_alt,
                    modo_envio="continuar",
                    tema_resumo=tema_btn,
                    qtd_estimada=max(5, qtd_est_env),
                    imagens=imgs_alt,
                    pedido_usuario=pedido_alt.strip(),
                )

        with aba_novo:
            c_t1, c_t2 = st.columns([3, 1])
            tema_novo = c_t1.text_input(
                "Qual tema / gráfico você deseja criar?",
                value=st.session_state.get("ultimo_tema_ia", ""),
                placeholder="Ex: Brasil: resultado fiscal primário (% PIB) e taxa Selic (% a.a.) ao longo do tempo (1995 a 2026)",
                key="inp_tema_novo_ia",
                on_change=_manter_expander_ia_aberto,
            )
            qtd_reg = c_t2.number_input(
                "Qtd. registros (0 = todos)",
                min_value=0,
                max_value=10000,
                value=0,
                step=1,
                key="inp_qtd_novo_ia",
                on_change=_manter_expander_ia_aberto,
                help="Digite a quantidade desejada ou deixe 0 para trazer todos os registros relevantes.",
            )
            st.session_state["ultimo_tema_ia"] = tema_novo

            serie_hist_cfg = _renderizar_controles_serie_historica("novo")
            metodologia_novo = _renderizar_seletor_metodologia_ia("novo")

            if _cg_image_paste_comp is not None:
                res_img_novo = _cg_image_paste_comp(
                    reset_seq=st.session_state.get("_ia_img_reset_seq", 1),
                    key="cg_img_paste_novo",
                )
                if isinstance(res_img_novo, dict) and isinstance(res_img_novo.get("images"), list):
                    st.session_state["_ia_imgs_novo"] = res_img_novo["images"]
            imgs_novo = st.session_state.get("_ia_imgs_novo") or []

            if tema_novo.strip() or imgs_novo:
                tema_para_prompt = tema_novo.strip() or "Extrair dados da(s) imagem(ns) anexada(s)"
                tema_exib = tema_para_prompt.replace("$", "\\$")
                st.caption(f"Tema pronto para envio: **{tema_exib}**")
                st.caption("📦 Se o volume de dados/colunas for grande, o AI Studio entregará automaticamente em etapas (lotes) e o Tampermonkey juntará tudo antes de carregar.")
                prompt_novo = montar_prompt_criacao(
                    tema_para_prompt,
                    int(qtd_reg),
                    tem_imagens=bool(imgs_novo),
                    serie_historica_cfg=serie_hist_cfg,
                    fonte_metodologia=metodologia_novo,
                )
                renderizar_ponte_tampermonkey(
                    prompt_texto=prompt_novo,
                    modo_envio="novo",
                    tema_resumo=tema_para_prompt,
                    qtd_estimada=max(10, int(qtd_reg) if int(qtd_reg) > 0 else 25),
                    imagens=imgs_novo,
                    pedido_usuario=tema_novo.strip(),
                )
            else:
                st.info("✍️ **Digite o tema desejado acima e aperte Enter** (ou cole uma imagem com **Ctrl+V**) para liberar o botão do Google AI Studio.")

        with aba_bm:
            st.caption(
                "🌐 Busca direta e gratuita na **API oficial do Banco Mundial (WDI)** — sem gastar tokens de IA. "
                "Traz os dados anuais fechados oficiais (mesma base usada nos gráficos de PIB do Google) e grava a fonte exata em cada coluna."
            )
            ano_corrente_bm = datetime.now().year
            bm_c1, bm_c2, bm_c3 = st.columns([1.0, 1.0, 2.2], vertical_alignment="bottom")
            bm_ini = bm_c1.number_input(
                "Ano inicial",
                min_value=1960,
                max_value=ano_corrente_bm,
                value=1995,
                step=1,
                key="inp_bm_ano_ini",
                on_change=_manter_expander_ia_aberto,
            )
            bm_fim = bm_c2.number_input(
                "Ano final",
                min_value=1960,
                max_value=ano_corrente_bm,
                value=max(1995, ano_corrente_bm - 1),
                step=1,
                key="inp_bm_ano_fim",
                on_change=_manter_expander_ia_aberto,
                help="O WDI do Banco Mundial publica anos fechados oficiais (anos ainda não fechados podem não ter dado).",
            )
            bm_inds_sel = bm_c3.multiselect(
                "Indicadores oficiais do Banco Mundial",
                options=list(_BANCO_MUNDIAL_INDICADORES.keys()),
                default=["NY.GDP.MKTP.CD"],
                format_func=lambda cid: _BANCO_MUNDIAL_INDICADORES[cid]["label"],
                key="ms_bm_indicadores",
                on_change=_manter_expander_ia_aberto,
            )

            bm_modo_apl = "novo"
            bm_col_pais_dest = ""
            bm_col_ano_dest = ""
            bm_col_pib_dest = "(Criar coluna nova)"
            bm_so_paises_exist = True
            if est_at:
                cols_est_bm = est_at.get("colunas") or []
                keys_est_bm = [c["key"] for c in cols_est_bm if c.get("key")]
                cmap_bm = {c["key"]: c for c in cols_est_bm if c.get("key")}
                col_ano_bm_def = detectar_coluna_ano(cols_est_bm, est_at.get("dados") or [])
                col_pais_bm_def = next(
                    (k for k in keys_est_bm if re.search(r"pais|country", f"{k} {cmap_bm[k].get('label', '')}", re.I)),
                    keys_est_bm[0] if keys_est_bm else "",
                )
                tem_chaves_bm = bool(col_pais_bm_def and col_ano_bm_def)
                op_apl_bm = (
                    ["🔄 Atualizar / preencher tabela atual (por País + Ano)", "✨ Criar nova tabela oficial do zero"]
                    if tem_chaves_bm
                    else ["✨ Criar nova tabela oficial do zero"]
                )
                bm_modo_lbl = st.radio(
                    "Como aplicar os dados do Banco Mundial:",
                    options=op_apl_bm,
                    horizontal=True,
                    key="rad_bm_modo_apl",
                    on_change=_manter_expander_ia_aberto,
                )
                if bm_modo_lbl.startswith("🔄") and tem_chaves_bm:
                    bm_modo_apl = "mesclar"
                    bm_col_pais_dest = col_pais_bm_def
                    bm_col_ano_dest = col_ano_bm_def
                    if "NY.GDP.MKTP.CD" in bm_inds_sel:
                        cand_pib = next(
                            (
                                c["key"] for c in cols_est_bm
                                if c.get("type") == "currency"
                                and re.search(r"pib|gdp", f"{c.get('key', '')} {c.get('label', '')}", re.I)
                                and not re.search(r"capita", f"{c.get('key', '')} {c.get('label', '')}", re.I)
                            ),
                            "(Criar coluna nova)",
                        )
                        op_pib_dest = ["(Criar coluna nova)"] + [c["key"] for c in cols_est_bm if c.get("type") in ("currency", "number")]
                        bm_col_pib_dest = st.selectbox(
                            "Coluna destino para PIB Nominal (US$)",
                            options=op_pib_dest,
                            index=op_pib_dest.index(cand_pib) if cand_pib in op_pib_dest else 0,
                            format_func=lambda k: "(Criar nova coluna 'PIB Nominal (US$)')" if k == "(Criar coluna nova)" else f"{cmap_bm[k]['label']} [{cmap_bm[k].get('unidade') or 'unid.'}]",
                            key="sel_bm_col_pib_dest",
                            on_change=_manter_expander_ia_aberto,
                        )
                    bm_so_paises_exist = st.checkbox(
                        "Atualizar apenas os países que já existem na tabela atual (não adicionar países extras)",
                        value=True,
                        key="chk_bm_so_existentes",
                        on_change=_manter_expander_ia_aberto,
                    )
                    bm_acao_sem_dado = st.radio(
                        "Anos sem dado publicado no Banco Mundial (ex.: 2026):",
                        options=[
                            "Manter valores atuais (já em US$)",
                            "Corrigir anos sem dado que ficaram em R$ (converter R$ → US$)",
                            "Deixar vazio (null) nos anos sem dado oficial",
                        ],
                        index=0,
                        key="rad_bm_sem_dado",
                        on_change=_manter_expander_ia_aberto,
                        help="Como o Banco Mundial (WDI) só publica anos fechados, escolha o que fazer com anos futuros/não publicados (ex.: 2026) na coluna de destino.",
                    )

            if st.button(
                "🏦 Buscar Dados Oficiais no Banco Mundial Agora",
                type="primary",
                use_container_width=True,
                disabled=not bool(bm_inds_sel) or int(bm_ini) > int(bm_fim),
                key="btn_exec_banco_mundial",
                on_click=_manter_expander_ia_aberto,
            ):
                with st.spinner("Consultando API oficial do Banco Mundial (WDI)..."):
                    paises_bm = obter_paises_banco_mundial()
                    if not paises_bm:
                        st.error("Não foi possível consultar a lista de países do Banco Mundial no momento. Tente novamente em instantes.")
                    else:
                        series_bm = {
                            cid: buscar_indicador_banco_mundial(cid, int(bm_ini), int(bm_fim))
                            for cid in bm_inds_sel
                        }
                        # Mapeia nomes normalizados (PT + EN + aliases) -> iso3
                        norm_to_iso: Dict[str, str] = {}
                        for iso3_c, nome_en_c in paises_bm.items():
                            norm_to_iso[_norm_txt_filtro(nome_en_c)] = iso3_c
                            if iso3_c in _PAISES_PT_POR_ISO3:
                                norm_to_iso[_norm_txt_filtro(_PAISES_PT_POR_ISO3[iso3_c])] = iso3_c
                        for al_k, al_iso in _ALIASES_PAIS_ISO3.items():
                            if al_iso in paises_bm:
                                norm_to_iso[al_k] = al_iso

                        if bm_modo_apl == "mesclar" and est_at:
                            salvar_snapshot_undo("Antes de atualizar dados oficiais do Banco Mundial")
                            est_bm = json.loads(json.dumps(est_at))
                            existentes_iso_nome: Dict[str, str] = {}
                            for r_ex in est_bm.get("dados") or []:
                                nm_ex = str(r_ex.get(bm_col_pais_dest) or "").strip()
                                if nm_ex:
                                    iso_match = norm_to_iso.get(_norm_txt_filtro(nm_ex))
                                    if iso_match and iso_match not in existentes_iso_nome:
                                        existentes_iso_nome[iso_match] = nm_ex

                            novas_cols_bm: List[Dict[str, Any]] = []
                            mapa_cid_key: Dict[str, str] = {}
                            fontes_bm_add: List[str] = []
                            cols_destino_atualizadas: List[str] = []
                            for cid in bm_inds_sel:
                                spec = _BANCO_MUNDIAL_INDICADORES[cid]
                                if cid == "NY.GDP.MKTP.CD" and bm_col_pib_dest != "(Criar coluna nova)":
                                    k_dest = bm_col_pib_dest
                                    cols_destino_atualizadas.append(k_dest)
                                    # Se a coluna estava convertida (ex.: R$), restaura o backup original em US$ antes de mesclar
                                    if _obter_backup_moeda_col(est_bm, k_dest) is not None:
                                        restaurar_moeda_original_coluna(est_bm, k_dest)
                                    for c_ex in est_bm.get("colunas") or []:
                                        if c_ex.get("key") == k_dest:
                                            m_ant_ex, suf_ant_ex = extrair_moeda_e_sufixo(str(c_ex.get("unidade") or ""))
                                            _, fat_ant_ex = extrair_escala_numerica(suf_ant_ex)
                                            if (m_ant_ex and m_ant_ex != "US$") or abs(fat_ant_ex - 1.0) > 1e-6:
                                                tx_ex_usd = float(obter_taxa_cambio_aprox(m_ant_ex, "US$")) if m_ant_ex != "US$" else 1.0
                                                aplicar_troca_moeda_coluna(
                                                    est_bm, k_dest, "US$", "", True, tx_ex_usd, fat_ant_ex
                                                )
                                            c_ex["type"] = "currency"
                                            c_ex["unidade"] = "US$"
                                            c_ex["fonte"] = spec["fonte"]
                                            if "R$" in str(c_ex.get("label") or ""):
                                                c_ex["label"] = str(c_ex["label"]).replace("R$", "US$")
                                else:
                                    k_dest = spec["key"]
                                    novas_cols_bm.append(dict(spec))
                                mapa_cid_key[cid] = k_dest
                                fontes_bm_add.append(f"{spec['label']} → {spec['fonte']}")

                            isos_alvo = (
                                list(existentes_iso_nome.keys())
                                if bm_so_paises_exist
                                else list(paises_bm.keys())
                            )
                            ano_como_str = any(
                                isinstance(r_ex.get(bm_col_ano_dest), str)
                                for r_ex in (est_bm.get("dados") or [])[:50]
                                if isinstance(r_ex, dict) and r_ex.get(bm_col_ano_dest) not in (None, "")
                            )
                            dados_lote_bm: List[Dict[str, Any]] = []
                            chaves_atualizadas_bm: Dict[str, set] = {k_c: set() for k_c in cols_destino_atualizadas}
                            for iso3_a in isos_alvo:
                                nome_pais_out = existentes_iso_nome.get(iso3_a) or _PAISES_PT_POR_ISO3.get(iso3_a) or paises_bm[iso3_a]
                                for yr_a in range(int(bm_ini), int(bm_fim) + 1):
                                    ano_val_out: Any = str(yr_a) if ano_como_str else yr_a
                                    linha_a: Dict[str, Any] = {bm_col_pais_dest: nome_pais_out, bm_col_ano_dest: ano_val_out}
                                    tem_val_a = False
                                    for cid in bm_inds_sel:
                                        v_bm = series_bm[cid].get((iso3_a, yr_a))
                                        if v_bm is not None:
                                            k_m = mapa_cid_key[cid]
                                            linha_a[k_m] = v_bm
                                            if k_m in chaves_atualizadas_bm:
                                                chaves_atualizadas_bm[k_m].add((_norm_txt_filtro(nome_pais_out), str(yr_a)))
                                            tem_val_a = True
                                    if tem_val_a:
                                        dados_lote_bm.append(linha_a)

                            est_merged_bm, qtd_bm = mesclar_lote_estudio(
                                est_bm,
                                {"colunas": novas_cols_bm, "dados": dados_lote_bm, "fontes": fontes_bm_add},
                            )

                            acao_sem_dado_sel = locals().get("bm_acao_sem_dado", "Manter valores atuais (já em US$)")
                            if cols_destino_atualizadas and not acao_sem_dado_sel.startswith("Manter"):
                                limpar_sem_dado = acao_sem_dado_sel.startswith("Deixar vazio")
                                taxa_brl_usd = 1.0 if limpar_sem_dado else float(obter_taxa_cambio_aprox("R$", "US$"))
                                for r_pos in est_merged_bm.get("dados") or []:
                                    if not isinstance(r_pos, dict):
                                        continue
                                    p_norm = _norm_txt_filtro(r_pos.get(bm_col_pais_dest))
                                    yr_pos = _extrair_ano_linha(r_pos.get(bm_col_ano_dest))
                                    if yr_pos is None:
                                        continue
                                    for k_dest_p in cols_destino_atualizadas:
                                        if (p_norm, str(yr_pos)) not in chaves_atualizadas_bm.get(k_dest_p, set()):
                                            if limpar_sem_dado:
                                                r_pos[k_dest_p] = None
                                            else:
                                                v_old_p = r_pos.get(k_dest_p)
                                                if isinstance(v_old_p, (int, float)) and not isinstance(v_old_p, bool):
                                                    r_pos[k_dest_p] = float(v_old_p) * taxa_brl_usd

                            aplicar_estrutura_estudio(
                                est_merged_bm,
                                config_grafico_override=st.session_state.get("config_grafico"),
                                limpar_changelog=False,
                                incrementar_seq=True,
                            )
                            registrar_changelog(f"Atualizou {qtd_bm} registro(s) com dados oficiais do Banco Mundial ({int(bm_ini)}–{int(bm_fim)})")
                            st.session_state["_ai_load_flash"] = f"✅ Banco Mundial aplicado com sucesso ({qtd_bm} registros atualizados/mesclados)!"
                            st.toast(f"Banco Mundial: {qtd_bm} registros atualizados!", icon="🏦")
                            st.rerun()
                        else:
                            salvar_snapshot_undo("Antes de carregar dados oficiais do Banco Mundial")
                            cols_novo_bm: List[Dict[str, Any]] = [
                                {"key": "pais", "label": "País", "type": "text", "unidade": "", "direcao_ideal": "neutro", "fonte": "Banco Mundial (WDI)"},
                                {"key": "ano", "label": "Ano", "type": "date", "unidade": "", "direcao_ideal": "neutro", "fonte": "Banco Mundial (WDI)"},
                            ]
                            for cid in bm_inds_sel:
                                cols_novo_bm.append(dict(_BANCO_MUNDIAL_INDICADORES[cid]))
                            dados_novo_bm: List[Dict[str, Any]] = []
                            for iso3_n, nome_en_n in paises_bm.items():
                                nome_pt_n = _PAISES_PT_POR_ISO3.get(iso3_n) or nome_en_n
                                for yr_n in range(int(bm_ini), int(bm_fim) + 1):
                                    row_n: Dict[str, Any] = {"pais": nome_pt_n, "ano": yr_n}
                                    tem_vn = False
                                    for cid in bm_inds_sel:
                                        v_n = series_bm[cid].get((iso3_n, yr_n))
                                        if v_n is not None:
                                            row_n[_BANCO_MUNDIAL_INDICADORES[cid]["key"]] = v_n
                                            tem_vn = True
                                    if tem_vn:
                                        dados_novo_bm.append(row_n)

                            dados_novo_bm.sort(key=lambda r: (_norm_txt_filtro(r["pais"]), int(r["ano"])))
                            c0_bm = _BANCO_MUNDIAL_INDICADORES[bm_inds_sel[0]]
                            payload_novo_bm = {
                                "titulo": f"Indicadores Econômicos Oficiais — Banco Mundial ({int(bm_ini)}–{int(bm_fim)})",
                                "resumo_contexto": "Série histórica oficial obtida diretamente da API do Banco Mundial (World Development Indicators).",
                                "data_referencia": f"{int(bm_ini)}–{int(bm_fim)} (Banco Mundial WDI)",
                                "fontes": [f"{_BANCO_MUNDIAL_INDICADORES[cid]['label']} → {_BANCO_MUNDIAL_INDICADORES[cid]['fonte']}" for cid in bm_inds_sel],
                                "colunas": cols_novo_bm,
                                "dados": dados_novo_bm,
                                "sugestoes": {
                                    "ordenacao_padrao": {"coluna": "ano", "direcao": "asc"},
                                    "grafico_padrao": {
                                        "titulo_grafico": f"{c0_bm['label']} ao Longo do Tempo ({int(bm_ini)}–{int(bm_fim)})",
                                        "eixo_x": "ano",
                                        "entidade_coluna": "pais",
                                        "entidade_valor": "Brasil",
                                        "series": [{"coluna": c0_bm["key"], "tipo": "Barras Verticais", "eixo_y": "Esquerdo", "cor": "#38BDF8", "colorir_por_sinal": False}],
                                        "escala": "Eixo Duplo" if len(bm_inds_sel) > 1 else "Bruto",
                                        "mostrar_todos_x": False,
                                        "top_n": 0,
                                    },
                                },
                            }
                            norm_bm = normalizar_payload_estudio(payload_novo_bm)
                            aplicar_estrutura_estudio(norm_bm, limpar_changelog=True, incrementar_seq=True)
                            st.session_state["_ai_load_flash"] = f"✅ Banco Mundial carregado com sucesso ({len(norm_bm['dados'])} registros oficiais)!"
                            st.toast(f"Banco Mundial: {len(norm_bm['dados'])} registros carregados!", icon="🏦")
                            st.rerun()

        with aba_import:
            arq_up = st.file_uploader("Subir arquivo .json exportado anteriormente", type=["json"], key="up_json_backup")
            if arq_up is None:
                st.session_state.pop("_ultimo_json_backup_sig", None)
            else:
                arq_bytes = arq_up.getvalue()
                sig_arq = getattr(arq_up, "file_id", None) or f"{arq_up.name}:{len(arq_bytes)}"
                if st.session_state.get("_ultimo_json_backup_sig") != sig_arq:
                    try:
                        raw_up = json.loads(arq_bytes.decode("utf-8-sig"))
                        salvar_snapshot_undo("Antes de importar arquivo JSON")
                        if isinstance(raw_up, dict) and isinstance(raw_up.get("estudio"), dict):
                            norm = normalizar_payload_estudio(raw_up["estudio"])
                            aplicar_estrutura_estudio(norm, config_grafico_override=raw_up.get("config_grafico"), limpar_changelog=True, incrementar_seq=True)
                        else:
                            norm = normalizar_payload_estudio(raw_up)
                            aplicar_estrutura_estudio(norm, limpar_changelog=True, incrementar_seq=True)
                        st.session_state["_ultimo_json_backup_sig"] = sig_arq
                        st.session_state["_ai_load_flash"] = f"✅ Backup JSON carregado com sucesso ({len(norm['dados'])} registros)!"
                        st.toast("Backup JSON carregado com sucesso!", icon="✅")
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Erro ao ler arquivo JSON: {exc}")
                else:
                    st.info("Backup JSON já aplicado nesta sessão. Remova o arquivo acima para importar outro.")

        st.markdown("---")
        if st.session_state.pop("_limpar_ta_estudio_json", False):
            st.session_state["ta_estudio_json"] = ""
        flash_ai_ok = st.session_state.pop("_ai_load_flash", "")
        if flash_ai_ok:
            st.success(flash_ai_ok)

        if est_at:
            if "_sync_rad_modo_ia_load" in st.session_state:
                st.session_state["rad_modo_ia_load"] = st.session_state.pop("_sync_rad_modo_ia_load")
            _idx_modo_load = 0 if st.session_state.get("modo_aplicacao_ia", "adicionar") != "substituir" else 1
            _rad_load_kwargs: Dict[str, Any] = {
                "options": _OPCOES_MODO_CARGA_IA,
                "horizontal": True,
                "key": "rad_modo_ia_load",
                "on_change": _ao_mudar_modo_ia_load,
                "help": "Escolha se ao clicar em 'Carregar no Estúdio de Gráficos' os dados do JSON serão adicionados/mesclados à tabela existente (padrão) ou se substituirão toda a tabela.",
            }
            if "rad_modo_ia_load" not in st.session_state:
                _rad_load_kwargs["index"] = _idx_modo_load
            st.radio("📥 Ação ao carregar JSON na tabela existente:", **_rad_load_kwargs)

        json_colado = st.text_area(
            "Cole aqui o JSON do Estúdio de Gráficos",
            placeholder="Estúdio de Gráficos: o Tampermonkey cola o JSON aqui automaticamente (ou cole manualmente no celular)...",
            height=105,
            key="ta_estudio_json",
            on_change=_manter_expander_ia_aberto,
        )
        if st.button("Carregar no Estúdio de Gráficos", type="primary", use_container_width=True, key="btn_carregar_estudio", on_click=_manter_expander_ia_aberto):
            obj_parsed, err_msg = reparar_e_parsear_json((json_colado or "").lstrip("\ufeff"))
            if err_msg or obj_parsed is None:
                st.error(err_msg or "JSON inválido.")
            else:
                try:
                    # Suporta colar diretamente o arquivo de backup {"estudio": {...}, "config_grafico": {...}}
                    cfg_backup_override = None
                    if isinstance(obj_parsed, dict) and isinstance(obj_parsed.get("estudio"), dict) and "dados" not in obj_parsed and "data" not in obj_parsed:
                        cfg_backup_override = obj_parsed.get("config_grafico")
                        obj_parsed = obj_parsed["estudio"]

                    pag = obj_parsed.get("paginacao") if isinstance(obj_parsed, dict) else None
                    etapa_p = int(pag.get("etapa_atual", 1)) if isinstance(pag, dict) else 1
                    est_existente = st.session_state.get("estudio_atual")
                    eh_lote_seq = bool(isinstance(obj_parsed, dict) and est_existente and etapa_p > 1 and not obj_parsed.get("colunas"))
                    modo_carga_sel = st.session_state.get("modo_aplicacao_ia", "adicionar")

                    salvar_snapshot_undo("Antes de carregar novos dados da IA")

                    deve_mesclar = bool(
                        est_existente and (
                            eh_lote_seq
                            or modo_carga_sel != "substituir"
                        )
                    )

                    if deve_mesclar:
                        est_merged, qtd_add = mesclar_lote_estudio(est_existente, obj_parsed)
                        aplicar_estrutura_estudio(
                            est_merged,
                            config_grafico_override=st.session_state.get("config_grafico"),
                            limpar_changelog=False,
                            incrementar_seq=True,
                        )
                        if qtd_add == 0:
                            msg_ok = f"Nenhum registro novo encontrado no JSON (total mantido: {len(est_merged['dados'])} registros)."
                            st.toast(msg_ok, icon="⚠️")
                        else:
                            msg_ok = f"Registros adicionados/mesclados com sucesso ({qtd_add} novos/atualizados; total {len(est_merged['dados'])} registros)!"
                            st.toast(msg_ok, icon="➕")
                    else:
                        est_norm = normalizar_payload_estudio(obj_parsed)
                        aplicar_estrutura_estudio(
                            est_norm,
                            config_grafico_override=cfg_backup_override,
                            limpar_changelog=True,
                            incrementar_seq=True,
                        )
                        msg_ok = f"Tabela substituída com sucesso ({len(est_norm['dados'])} registros)!" if est_existente else f"Dados carregados no Estúdio ({len(est_norm['dados'])} registros)!"
                        st.toast(msg_ok, icon="🎉")

                    if isinstance(pag, dict) and pag.get("tem_mais"):
                        st.session_state["_paginacao_pendente"] = pag
                    else:
                        st.session_state["_paginacao_pendente"] = None
                    st.session_state["_limpar_ta_estudio_json"] = True
                    st.session_state["_ai_load_flash"] = f"✅ {msg_ok}"
                    st.rerun()
                except Exception as exc:
                    st.error(f"Erro ao estruturar dados: {exc}")

        pag_pend = st.session_state.get("_paginacao_pendente")
        if isinstance(pag_pend, dict) and pag_pend.get("tem_mais"):
            prox_et = int(pag_pend.get("etapa_atual", 1)) + 1
            rec_txt = f" ({pag_pend['proximo_recorte']})" if pag_pend.get("proximo_recorte") else ""
            st.info(f"📦 Entrega parcial carregada — há mais etapas pendentes{rec_txt}. Para continuar manualmente, envie no AI Studio:")
            st.code(
                f"Envie agora EXCLUSIVAMENTE a Etapa {prox_et}: retorne apenas um bloco ```json ... ``` válido com \"dados\" (próximos registros inéditos, mesmas chaves de colunas) e \"paginacao\" atualizada.",
                language="text",
            )

    if not st.session_state.get("estudio_atual"):
        st.info("👆 Digite um tema acima e clique em **Abrir Google AI Studio e Gerar Dados ↗**, ou carregue um projeto de exemplo abaixo para explorar o estúdio agora.")
        if st.button("⚡ Carregar Exemplo Demonstrativo (Economias Globais)", use_container_width=False):
            exemplo = {
                "titulo": "Principais Economias Globais — PIB & Inflação",
                "resumo_contexto": "Comparativo demonstrativo de PIB nominal (US$ tri), crescimento anual e inflação.",
                "data_referencia": "Exemplo Demonstrativo",
                "fontes": ["FMI (World Economic Outlook — Exemplo)"],
                "colunas": [
                    {"key": "pais", "label": "País", "type": "text", "unidade": "", "direcao_ideal": "neutro"},
                    {"key": "regiao", "label": "Região", "type": "text", "unidade": "", "direcao_ideal": "neutro"},
                    {"key": "pib_tri", "label": "PIB (US$ Tri)", "type": "currency", "unidade": "US$", "direcao_ideal": "maior"},
                    {"key": "crescimento_pct", "label": "Crescimento (%)", "type": "percent", "unidade": "%", "direcao_ideal": "maior"},
                    {"key": "inflacao_pct", "label": "Inflação (%)", "type": "percent", "unidade": "%", "direcao_ideal": "menor"},
                ],
                "dados": [
                    {"pais": "Estados Unidos", "regiao": "América do Norte", "pib_tri": 29.1, "crescimento_pct": 2.6, "inflacao_pct": 2.9},
                    {"pais": "China", "regiao": "Ásia", "pib_tri": 18.5, "crescimento_pct": 4.8, "inflacao_pct": 0.6},
                    {"pais": "Alemanha", "regiao": "Europa", "pib_tri": 4.7, "crescimento_pct": 0.2, "inflacao_pct": 2.3},
                    {"pais": "Japão", "regiao": "Ásia", "pib_tri": 4.1, "crescimento_pct": 0.9, "inflacao_pct": 2.5},
                    {"pais": "Índia", "regiao": "Ásia", "pib_tri": 3.9, "crescimento_pct": 6.8, "inflacao_pct": 4.7},
                    {"pais": "Reino Unido", "regiao": "Europa", "pib_tri": 3.5, "crescimento_pct": 1.1, "inflacao_pct": 2.5},
                    {"pais": "França", "regiao": "Europa", "pib_tri": 3.2, "crescimento_pct": 1.1, "inflacao_pct": 2.1},
                    {"pais": "Brasil", "regiao": "América do Sul", "pib_tri": 2.3, "crescimento_pct": 2.9, "inflacao_pct": 4.4},
                ],
                "sugestoes": {
                    "ordenacao_padrao": {"coluna": "pib_tri", "direcao": "desc"},
                    "grafico_padrao": {
                        "titulo_grafico": "PIB (US$ Tri) vs Crescimento (%)",
                        "eixo_x": "pais",
                        "series": [
                            {"coluna": "pib_tri", "tipo": "Barras Verticais", "eixo_y": "Esquerdo", "cor": "#38BDF8"},
                            {"coluna": "crescimento_pct", "tipo": "Linhas", "eixo_y": "Direito", "cor": "#4ADE80"},
                        ],
                        "escala": "Eixo Duplo",
                        "top_n": 15,
                    },
                    "visoes_alternativas": [
                        {
                            "nome": "Crescimento vs Inflação",
                            "eixo_x": "pais",
                            "series": [
                                {"coluna": "crescimento_pct", "tipo": "Barras Verticais", "eixo_y": "Esquerdo", "cor": "#4ADE80"},
                                {"coluna": "inflacao_pct", "tipo": "Linhas", "eixo_y": "Esquerdo", "cor": "#FB7185"},
                            ],
                            "escala": "Bruto",
                        },
                        {
                            "nome": "Participação PIB (Rosca)",
                            "eixo_x": "pais",
                            "series": [{"coluna": "pib_tri", "tipo": "Rosca", "eixo_y": "Esquerdo", "cor": "#38BDF8"}],
                            "escala": "Bruto",
                        },
                    ],
                },
            }
            aplicar_estrutura_estudio(normalizar_payload_estudio(exemplo), limpar_changelog=True)
            st.rerun()
        return

    est = st.session_state["estudio_atual"]
    colunas = est.get("colunas") or []
    col_keys = [c["key"] for c in colunas]
    col_map = {c["key"]: c for c in colunas}
    cols_num = [c["key"] for c in colunas if c["type"] in ("number", "currency", "percent")]

    qtd_regs_tbl = len(est.get("dados") or [])
    with st.expander(f"📋 Tabela Interativa & Dados ({qtd_regs_tbl} registros) — clique para minimizar/maximizar", expanded=True):
        renderizar_secao_tabela_e_kpis()
    renderizar_estudio_grafico()


# ==============================================================================
# 11. PONTO DE ENTRADA
# ==============================================================================
def instalar_destravamento_scroll_expanders() -> None:
    """Garante que nenhum st.expander fique lento ou com altura/overflow travado após expandir/minimizar."""
    html_guard = """
    <script>
    (function () {
      try {
        var pWin = window.parent;
        var pDoc = pWin && pWin.document;
        if (!pWin || !pDoc) return;

        var SELETOR_EXP_ELS = 'div[data-testid="stExpander"], div[data-testid="stExpander"] details, div[data-testid="stExpander"] details > div, div[data-testid="stExpander"] [data-testid="stExpanderDetails"]';

        function ehElementoExpander(el) {
          if (!el || !el.matches) return false;
          try {
            return el.matches(SELETOR_EXP_ELS);
          } catch (_) {
            return false;
          }
        }

        function limparElemento(el) {
          if (!el) return false;
          var mudou = false;
          try {
            if (typeof el.getAnimations === "function") {
              var anims = el.getAnimations();
              if (anims && anims.length) {
                anims.forEach(function (anim) {
                  try {
                    if (anim && anim.playState === "running") {
                      anim.finish();
                      mudou = true;
                    }
                  } catch (_) {}
                });
              }
            }
          } catch (_) {}
          var detPai = el.tagName === "DETAILS" ? el : (el.closest ? el.closest("details") : null);
          if (el.style && (!detPai || detPai.open || el === detPai)) {
            ["height", "min-height", "max-height", "overflow", "overflow-y", "block-size", "max-block-size"].forEach(function (prop) {
              if (el.style.getPropertyValue(prop)) {
                try { el.style.removeProperty(prop); } catch (_) {}
                mudou = true;
              }
            });
          }
          return mudou;
        }

        function varrerTodosExpanders() {
          var mudou = false;
          var lista = pDoc.querySelectorAll(SELETOR_EXP_ELS);
          lista.forEach(function (el) {
            if (limparElemento(el)) mudou = true;
          });
          if (mudou) {
            try { pWin.dispatchEvent(new Event("resize")); } catch (_) {}
          }
        }

        if (!pWin.__cgExpanderScrollGuardV3) {
          pWin.__cgExpanderScrollGuardV3 = true;

          if (pWin.Element && pWin.Element.prototype && typeof pWin.Element.prototype.animate === "function") {
            var origAnimate = pWin.__cgAnimateOrig || pWin.Element.prototype.animate;
            pWin.__cgAnimateOrig = origAnimate;
            pWin.Element.prototype.animate = function () {
              var anim = origAnimate.apply(this, arguments);
              if (ehElementoExpander(this)) {
                var alvo = this;
                pWin.setTimeout(function () {
                  try {
                    if (anim && anim.playState === "running") anim.finish();
                  } catch (_) {}
                  pWin.requestAnimationFrame(function () {
                    limparElemento(alvo);
                  });
                }, 16);
              }
              return anim;
            };
          }

          pDoc.addEventListener("toggle", function (ev) {
            var t = ev && ev.target;
            if (t && t.tagName === "DETAILS") {
              pWin.setTimeout(function () {
                limparElemento(t);
                varrerTodosExpanders();
              }, 32);
            }
          }, true);

          pDoc.addEventListener("click", function (ev) {
            var tgt = ev && ev.target;
            if (tgt && tgt.closest && tgt.closest('div[data-testid="stExpander"] summary')) {
              pWin.setTimeout(varrerTodosExpanders, 50);
              pWin.setTimeout(varrerTodosExpanders, 180);
            }
          }, true);

          pWin.setInterval(varrerTodosExpanders, 900);
        }

        if (!pWin.__cgSelectCenterGuardV2) {
          pWin.__cgSelectCenterGuardV2 = true;

          function normTxtSelV2(txt) {
            try {
              return String(txt || "")
                .normalize("NFD")
                .replace(/[\u0300-\u036f]/g, "")
                .replace(/\s+/g, " ")
                .trim()
                .toLowerCase();
            } catch (_) {
              return String(txt || "").replace(/\s+/g, " ").trim().toLowerCase();
            }
          }

          function cmpAlfaV2(a, b) {
            if (a < b) return -1;
            if (a > b) return 1;
            return 0;
          }

          function definirScrollTopInstantaneo(el, topPx) {
            var alvo = Math.max(0, topPx);
            try {
              el.scrollTo({ top: alvo, behavior: "instant" });
            } catch (_) {
              el.scrollTop = alvo;
            }
          }

          function lerValorSelectV2(sbEl) {
            if (!sbEl) return "";
            var inp = sbEl.querySelector('input[role="combobox"], input');
            if (inp && typeof inp.value === "string" && inp.value.trim()) {
              return inp.value.trim();
            }
            var valNode = sbEl.querySelector("div[value]");
            if (valNode) {
              var vAttr = (valNode.getAttribute("value") || valNode.textContent || "").trim();
              if (vAttr) return vAttr;
            }
            var selRoot = sbEl.querySelector('div[data-baseweb="select"]');
            if (selRoot) {
              return (selRoot.innerText || selRoot.textContent || "").replace(/\s+/g, " ").trim();
            }
            return "";
          }

          function obterListboxAtivoV2(sbAlvo) {
            if (sbAlvo) {
              var cb = sbAlvo.querySelector('[aria-controls], [aria-owns], input[role="combobox"]');
              var idCtrl = cb ? (cb.getAttribute("aria-controls") || cb.getAttribute("aria-owns") || "") : "";
              if (idCtrl) {
                var elCtrl = pDoc.getElementById(idCtrl);
                if (elCtrl) {
                  var rCtrl = elCtrl.getBoundingClientRect();
                  if (rCtrl.width > 0 && rCtrl.height > 0) {
                    return elCtrl;
                  }
                }
              }
            }
            var lbs = pDoc.querySelectorAll('[role="listbox"]');
            for (var i = lbs.length - 1; i >= 0; i--) {
              var lb = lbs[i];
              var r = lb.getBoundingClientRect();
              if (r.width > 0 && r.height > 0) {
                return lb;
              }
            }
            return null;
          }

          function obterScrollElDoListboxV2(lb) {
            if (!lb) return null;
            if (lb.scrollHeight > lb.clientHeight + 2) return lb;
            var filhos = lb.querySelectorAll("div, ul");
            for (var j = 0; j < filhos.length && j < 10; j++) {
              var f = filhos[j];
              if (f.scrollHeight > f.clientHeight + 2) {
                var csf = pWin.getComputedStyle(f);
                if (csf && (csf.overflowY === "auto" || csf.overflowY === "scroll" || csf.overflow === "auto" || csf.overflow === "scroll")) {
                  return f;
                }
              }
            }
            var cur = lb.parentElement;
            for (var i = 0; i < 5 && cur; i++) {
              if (cur.scrollHeight > cur.clientHeight + 2) {
                var cs = pWin.getComputedStyle(cur);
                if (cs && (cs.overflowY === "auto" || cs.overflowY === "scroll" || cs.overflow === "auto" || cs.overflow === "scroll")) {
                  return cur;
                }
              }
              cur = cur.parentElement;
            }
            return null;
          }

          function centralizarOpcaoV2(scrollEl, optEl) {
            var rScroll = scrollEl.getBoundingClientRect();
            var rOpt = optEl.getBoundingClientRect();
            var delta = (rOpt.top - rScroll.top) - (rScroll.height - rOpt.height) / 2;
            definirScrollTopInstantaneo(scrollEl, scrollEl.scrollTop + delta);
          }

          function encontrarOpcaoAlvoV2(lb, targetNorm) {
            var opts = lb.querySelectorAll('[role="option"]');
            var fallbackSel = null;
            for (var i = 0; i < opts.length; i++) {
              var opt = opts[i];
              if (targetNorm && normTxtSelV2(opt.innerText || opt.textContent) === targetNorm) {
                return opt;
              }
              if (!fallbackSel && opt.getAttribute("aria-selected") === "true") {
                fallbackSel = opt;
              }
            }
            return fallbackSel;
          }

          var estadoBuscaV2 = { token: 0, cancelado: false };

          function iniciarCentralizacaoSelectV2(sbAlvo, targetRaw) {
            var targetNorm = normTxtSelV2(targetRaw);
            if (!targetNorm || targetNorm === "(todos)" || targetNorm === "(tabela inteira)") {
              return;
            }
            var meuToken = ++estadoBuscaV2.token;
            estadoBuscaV2.cancelado = false;
            var tentativas = 0;

            function aoInteragir(ev) {
              if (!ev) return;
              if (ev.type === "input") {
                var novoVal = ev.target && typeof ev.target.value === "string" ? normTxtSelV2(ev.target.value) : "";
                if (novoVal !== targetNorm) {
                  estadoBuscaV2.cancelado = true;
                }
                return;
              }
              if (ev.type === "wheel" || ev.type === "touchmove") {
                var lbAt = obterListboxAtivoV2(sbAlvo);
                var sAt = lbAt ? obterScrollElDoListboxV2(lbAt) : null;
                if ((lbAt && ev.target && lbAt.contains(ev.target)) || (sAt && ev.target && sAt.contains(ev.target))) {
                  estadoBuscaV2.cancelado = true;
                }
              }
            }

            pDoc.addEventListener("wheel", aoInteragir, { capture: true, passive: true });
            pDoc.addEventListener("touchmove", aoInteragir, { capture: true, passive: true });
            pDoc.addEventListener("input", aoInteragir, { capture: true });

            function limpar() {
              pDoc.removeEventListener("wheel", aoInteragir, { capture: true });
              pDoc.removeEventListener("touchmove", aoInteragir, { capture: true });
              pDoc.removeEventListener("input", aoInteragir, { capture: true });
            }

            function confirmarPosicao(delayMs, encerrarDepois) {
              pWin.setTimeout(function () {
                if (estadoBuscaV2.cancelado || estadoBuscaV2.token !== meuToken) {
                  if (encerrarDepois) limpar();
                  return;
                }
                var lb = obterListboxAtivoV2(sbAlvo);
                if (!lb) {
                  if (encerrarDepois) limpar();
                  return;
                }
                var sEl = obterScrollElDoListboxV2(lb);
                if (sEl) {
                  var opt = encontrarOpcaoAlvoV2(lb, targetNorm);
                  if (opt) {
                    centralizarOpcaoV2(sEl, opt);
                  }
                }
                if (encerrarDepois) limpar();
              }, delayMs);
            }

            function buscarBinaria(lb, scrollEl, lo, hi, iter, prevTop) {
              if (estadoBuscaV2.cancelado || estadoBuscaV2.token !== meuToken) {
                limpar();
                return;
              }
              var optAlvo = encontrarOpcaoAlvoV2(lb, targetNorm);
              if (optAlvo) {
                centralizarOpcaoV2(scrollEl, optAlvo);
                confirmarPosicao(60, false);
                confirmarPosicao(170, true);
                return;
              }
              if (iter >= 16 || lo > hi) {
                limpar();
                return;
              }
              var opts = lb.querySelectorAll('[role="option"]');
              var listaAlfa = [];
              for (var i = 0; i < opts.length; i++) {
                var txtN = normTxtSelV2(opts[i].innerText || opts[i].textContent);
                if (txtN && txtN.charAt(0) !== "(") {
                  listaAlfa.push(txtN);
                }
              }
              if (!listaAlfa.length) {
                limpar();
                return;
              }
              var primeiro = listaAlfa[0];
              var ultimo = listaAlfa[listaAlfa.length - 1];
              var curTop = Math.floor(scrollEl.scrollTop);
              var novoLo = lo;
              var novoHi = hi;

              if (cmpAlfaV2(ultimo, targetNorm) < 0) {
                novoLo = Math.max(lo, curTop + 1);
              } else if (cmpAlfaV2(primeiro, targetNorm) > 0) {
                novoHi = Math.min(hi, Math.max(0, curTop - 1));
              } else {
                limpar();
                return;
              }
              if (novoLo > novoHi) {
                limpar();
                return;
              }
              var mid = Math.floor((novoLo + novoHi) / 2);
              if (mid === prevTop && iter > 0) {
                limpar();
                return;
              }
              definirScrollTopInstantaneo(scrollEl, mid);

              pWin.requestAnimationFrame(function () {
                pWin.setTimeout(function () {
                  var lbNext = obterListboxAtivoV2(sbAlvo) || lb;
                  var sNext = obterScrollElDoListboxV2(lbNext) || scrollEl;
                  buscarBinaria(lbNext, sNext, novoLo, novoHi, iter + 1, mid);
                }, 16);
              });
            }

            function aguardarListbox() {
              if (estadoBuscaV2.cancelado || estadoBuscaV2.token !== meuToken) {
                limpar();
                return;
              }
              var lb = obterListboxAtivoV2(sbAlvo);
              if (!lb) {
                if (++tentativas <= 40) {
                  pWin.setTimeout(aguardarListbox, 25);
                } else {
                  limpar();
                }
                return;
              }
              var scrollEl = obterScrollElDoListboxV2(lb);
              if (!scrollEl) {
                if (++tentativas <= 40) {
                  pWin.setTimeout(aguardarListbox, 25);
                } else {
                  limpar();
                }
                return;
              }
              var optDir = encontrarOpcaoAlvoV2(lb, targetNorm);
              if (optDir) {
                centralizarOpcaoV2(scrollEl, optDir);
                confirmarPosicao(60, false);
                confirmarPosicao(170, true);
                return;
              }
              var maxScroll = Math.max(0, scrollEl.scrollHeight - scrollEl.clientHeight);
              if (maxScroll <= 0) {
                limpar();
                return;
              }
              buscarBinaria(lb, scrollEl, 0, maxScroll, 0, -1);
            }

            pWin.setTimeout(aguardarListbox, 25);
          }

          pDoc.addEventListener("pointerdown", function (ev) {
            var tgt = ev && ev.target;
            if (!tgt || !tgt.closest) return;
            if (tgt.closest('[role="listbox"]')) return;
            var sb = tgt.closest('div[data-testid="stSelectbox"]');
            if (!sb) return;
            var valAtual = lerValorSelectV2(sb);
            if (valAtual) {
              iniciarCentralizacaoSelectV2(sb, valAtual);
            }
          }, true);

          pDoc.addEventListener("keydown", function (ev) {
            if (!ev) return;
            if (ev.key !== "Enter" && ev.key !== " " && ev.key !== "ArrowDown" && ev.key !== "ArrowUp") return;
            var tgt = ev.target;
            if (!tgt || !tgt.closest) return;
            var sb = tgt.closest('div[data-testid="stSelectbox"]');
            if (!sb) return;
            var valAtual = lerValorSelectV2(sb);
            if (valAtual) {
              iniciarCentralizacaoSelectV2(sb, valAtual);
            }
          }, true);
        }

        varrerTodosExpanders();
        pWin.setTimeout(varrerTodosExpanders, 180);
      } catch (_) {}
    })();
    </script>
    """
    components.html(html_guard, height=0)


def main() -> None:
    inicializar_estado()
    processar_retorno_oauth()
    if not st.session_state.get("auth_user") and not st.session_state.get("_just_logged_out"):
        if restaurar_sessao_persistente():
            return

    if not st.session_state.get("auth_user"):
        renderizar_tela_login()
    else:
        renderizar_app_principal()

    instalar_destravamento_scroll_expanders()


if __name__ == "__main__":
    main()
