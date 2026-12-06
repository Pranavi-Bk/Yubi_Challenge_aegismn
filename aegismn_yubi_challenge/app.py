from __future__ import annotations
import sys
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'src'))
from simulator import run_simulation
from market_maker import AegisMarketMaker, AgentConfig, MarketState

st.set_page_config(page_title='AegisMM | Market Intelligence',page_icon='🛡️',layout='wide')
st.markdown('''<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}.stApp{background:radial-gradient(circle at 85% 0%,#172b49 0,#0a1220 38%,#080e18 80%);color:#edf4ff}.block-container{padding-top:1.35rem;padding-bottom:3rem;max-width:1450px}h1,h2,h3{font-family:'Space Grotesk',sans-serif;color:#f4f8ff}[data-testid="stMetric"]{background:linear-gradient(145deg,rgba(24,43,68,.96),rgba(13,25,42,.96));border:1px solid rgba(115,161,210,.25);padding:17px 19px;border-radius:13px;box-shadow:0 8px 22px rgba(0,0,0,.12)}[data-testid="stMetricLabel"]{color:#9fb5d0}[data-testid="stMetricValue"]{color:#f2f7ff}section[data-testid="stSidebar"]{background:#0d1929}.stButton>button{background:linear-gradient(90deg,#2dd4bf,#60a5fa);color:#061421;border:0;border-radius:10px;font-weight:700}.panel{background:linear-gradient(135deg,rgba(19,38,61,.92),rgba(12,25,42,.9));border:1px solid rgba(116,160,207,.22);padding:19px 21px;border-radius:14px;margin-bottom:14px;box-shadow:0 8px 24px rgba(0,0,0,.10)}.muted{color:#9db1c9}.stPlotlyChart{border:1px solid rgba(116,160,207,.16);border-radius:14px;padding:5px;background:rgba(12,24,40,.35)}.stDataFrame{border:1px solid rgba(116,160,207,.18);border-radius:12px;overflow:hidden}.stButton>button:hover{filter:brightness(1.12);transform:translateY(-1px)}.pill{display:inline-block;padding:5px 10px;border-radius:99px;background:rgba(45,212,191,.13);color:#5eead4;font-size:12px;font-weight:700}
</style>''',unsafe_allow_html=True)
st.markdown('<div style="display:flex;align-items:center;gap:12px;margin-bottom:5px"><span style="font-size:31px">🛡️</span><div><div style="font-family:Space Grotesk;font-size:30px;font-weight:700;color:#f4f8ff;line-height:1.15">AegisMM</div><div style="font-size:11px;letter-spacing:1.6px;color:#7dd3c7;font-weight:700">YUBI ENGINEERING CAMPUS CHALLENGE · PROBLEM 03</div></div></div>',unsafe_allow_html=True)
st.markdown('### Adaptive adversarial market-making intelligence')
st.markdown('<div style="height:1px;background:linear-gradient(90deg,rgba(45,212,191,.65),rgba(96,165,250,.18),transparent);margin:12px 0 17px 0"></div>',unsafe_allow_html=True)
st.markdown('<p class="muted">A simulation and risk-observability workbench for inventory-aware quoting, volatility adaptation and toxic order-flow protection.</p>',unsafe_allow_html=True)
with st.sidebar:
 st.header('Simulation controls');steps=st.slider('Market events',500,15000,5000,500);seed=st.number_input('Random seed',1,999999,17);st.caption('A fixed seed makes each run reproducible.');run=st.button('▶ Run market simulation',use_container_width=True);st.divider();st.header('Evaluation scope');st.caption('Baseline market · Adversarial flow · Inventory constraints · P&L and drawdown');st.info('Synthetic simulation only. No live orders or real capital are used.')
if 'results' not in st.session_state or run:
 with st.spinner('Simulating market regimes and evaluating the agent...'):
  st.session_state.results=(run_simulation(int(steps),int(seed),False),run_simulation(int(steps),int(seed),True),int(steps),int(seed))
baseline,adversarial,used_steps,used_seed=st.session_state.results
st.markdown('<div class="panel"><b>ENGINE STATUS</b>　<span class="pill">SIMULATION COMPLETE</span><br><span class="muted">Deterministic replay · two market regimes · seeded event stream</span></div>',unsafe_allow_html=True)
c1,c2,c3,c4=st.columns(4);c1.metric('Adversarial P&L',f'{adversarial.final_pnl:,.2f}');c2.metric('Adversarial Sharpe-like',f'{adversarial.sharpe:.3f}');c3.metric('Maximum drawdown',f'{adversarial.max_drawdown:,.2f}');c4.metric('Executed fills',f'{adversarial.fills:,}')
left,right=st.columns([1.55,1])
with left:
 st.subheader('01 · Equity trajectory');fig=go.Figure();fig.add_trace(go.Scatter(y=baseline.equity_curve,mode='lines',name='Baseline',line=dict(color='#60a5fa',width=2)));fig.add_trace(go.Scatter(y=adversarial.equity_curve,mode='lines',name='Adversarial',line=dict(color='#2dd4bf',width=2)));fig.update_layout(template='plotly_dark',paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(9,18,31,.65)',height=390,margin=dict(l=10,r=10,t=25,b=10),xaxis_title='Market event',yaxis_title='Marked-to-market P&L',legend=dict(orientation='h',y=1.12),hovermode='x unified');st.plotly_chart(fig,use_container_width=True)
with right:
 st.subheader('02 · Regime comparison');df=pd.DataFrame({'Metric':['P&L','Sharpe-like','Max drawdown','Fills','Fill rate (%)'],'Baseline':[baseline.final_pnl,baseline.sharpe,baseline.max_drawdown,baseline.fills,baseline.fill_rate*100],'Adversarial':[adversarial.final_pnl,adversarial.sharpe,adversarial.max_drawdown,adversarial.fills,adversarial.fill_rate*100]});st.dataframe(df,hide_index=True,use_container_width=True);st.caption('Sharpe-like is per simulation step and is not annualized.')
st.divider();st.subheader('03 · Risk & execution observability');a,b,c=st.columns(3);a.metric('Final inventory',f'{adversarial.final_inventory:+d} units');b.metric('Fill rate',f'{adversarial.fill_rate*100:.2f}%');c.metric('Events simulated',f'{used_steps:,}')
st.markdown('''<div class="panel"><b>Protection mechanisms</b><br><br>🧭 <b>Inventory skew</b> — reservation price shifts to encourage inventory reduction.<br>🌊 <b>Toxic-flow filter</b> — pauses quoting when the blended toxicity score crosses its threshold.<br>📉 <b>Volatility-aware spread</b> — widens quotes as EWMA volatility rises.<br>⛔ <b>Hard position ceiling</b> — disables risk-increasing quotes at the inventory boundary.<br>🔒 <b>Quote integrity</b> — tick alignment and non-crossing quote constraints.</div>''',unsafe_allow_html=True)
st.subheader('04 · Indicative quote laboratory');st.caption('Evaluate one illustrative market snapshot. This is a diagnostic, not an exchange connection.')
x,y,z=st.columns(3);mid=x.number_input('Mid price',min_value=1.0,value=100.0,step=.5);width=y.number_input('Market spread',min_value=.01,value=.04,step=.01);flow=z.slider('Aggressive trade imbalance',-1.0,1.0,.25,.05)
u,v=st.columns(2);inventory=u.slider('Current inventory',-20,20,4);depth=v.slider('Displayed depth per side',1,100,20)
if st.button('Calculate indicative quote'):
 agent=AegisMarketMaker(AgentConfig());agent.inventory=inventory;quote=agent.make_quote(MarketState(1,mid-width/2,mid+width/2,depth,depth,flow));p,q,r=st.columns(3);p.metric('Bid quote','PAUSED' if quote.bid is None else f'{quote.bid:.2f}');q.metric('Ask quote','PAUSED' if quote.ask is None else f'{quote.ask:.2f}');r.metric('Toxicity score',f'{quote.toxicity:.3f}');st.caption(f'Decision: {quote.reason} · Reservation: {quote.reservation_price:.4f} · Half-spread: {quote.half_spread:.4f}')
st.divider();st.subheader('05 · Engineering notes');n1,n2,n3=st.columns(3);n1.markdown('**Deterministic core**\n\nSame seed and parameters reproduce the same event path.');n2.markdown('**Invariant-driven**\n\nPosition limits and quote validation are enforced in the strategy layer.');n3.markdown('**Honest scope**\n\nNot yet connected to Yubi private tournament protocol.');st.caption(f'Replay: {used_steps:,} events · seed {used_seed} · AegisMM research prototype')
