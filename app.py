import streamlit as st
from google import genai
import pandas as pd
import plotly.express as px
from datetime import date

st.set_page_config(page_title="BudgetPlanner AI", page_icon="💸", layout="wide")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Space+Grotesk:wght@500;600;700&display=swap');
.stApp{background:radial-gradient(ellipse at 10% 0%,#25204c 0%,transparent 34%),radial-gradient(ellipse at 95% 8%,#103c3b 0%,transparent 30%),linear-gradient(180deg,#080d19,#0b1221 60%,#080c15);color:#f5f7ff;font-family:'DM Sans',sans-serif}
.block-container{max-width:1450px;padding-top:1.5rem} h1,h2,h3{font-family:'Space Grotesk',sans-serif}
[data-testid="stSidebar"]{background:#0b1120;border-right:1px solid #252c42}
.hero{border:1px solid #46416e;border-radius:25px;padding:2rem;background:linear-gradient(115deg,#29234e,#111d36 60%,#103b3b);margin-bottom:1.2rem}
.eyebrow{color:#b5adff;font-size:.75rem;font-weight:800;letter-spacing:.2em}.hero h1{font-size:clamp(2.5rem,5vw,4rem);margin:.3rem 0}.hero p{color:#c5cbe0;max-width:760px}
.kpi{border:1px solid #293149;background:#ffffff08;padding:1.1rem;border-radius:18px;min-height:115px}.label{color:#aeb8d0;font-size:.8rem;font-weight:700}.value{font-size:1.8rem;font-weight:700;margin:.25rem 0}.note{color:#8f9bb7;font-size:.78rem}
div.stButton>button{border-radius:12px;font-weight:700;min-height:2.6rem}div.stButton>button[kind="primary"]{background:linear-gradient(100deg,#7564ed,#4d8be8);border:0}
</style>
""",unsafe_allow_html=True)
# Simple session-based login/profile (demo only; not secure account authentication)
if "logged_in" not in st.session_state: st.session_state.logged_in = False
if "profile_name" not in st.session_state: st.session_state.profile_name = ""
if "profile_email" not in st.session_state: st.session_state.profile_email = ""

if not st.session_state.logged_in:
    st.markdown('<div class="hero"><div class="eyebrow">WELCOME BACK</div><h1>BudgetPlanner <span style="color:#b5adff">AI</span></h1><p>Sign in to open your personal budget dashboard.</p></div>', unsafe_allow_html=True)
    left, center, right = st.columns([1, 1.2, 1])
    with center:
        mode = st.radio("", ["Login", "Create profile"], horizontal=True)
        with st.form("login_form"):
            name = st.text_input("Full name", value=st.session_state.profile_name, placeholder="Your name") if mode == "Create profile" else ""
            email = st.text_input("Email", value=st.session_state.profile_email, placeholder="you@example.com")
            password = st.text_input("Password", type="password", placeholder="Enter a password")
            submit = st.form_submit_button("Continue", type="primary", use_container_width=True)
        if submit:
            if not email.strip() or not password:
                st.error("Enter your email and password to continue.")
            elif mode == "Create profile" and not name.strip():
                st.error("Enter your name to create your profile.")
            else:
                if mode == "Create profile": st.session_state.profile_name = name.strip()
                st.session_state.profile_email = email.strip()
                st.session_state.logged_in = True
                st.rerun()
        st.caption("Demo login: this screen does not verify or securely store passwords. Use it only as a local project demo.")
    st.stop()

CATS=["Housing","Food & groceries","Transport","Utilities","Health","Shopping","Entertainment","Education","Subscriptions","Travel","Other"]
DEFAULT={"Housing":12000,"Food & groceries":6000,"Transport":2500,"Utilities":1800,"Health":1500,"Shopping":2500,"Entertainment":1800,"Education":2000,"Subscriptions":800,"Travel":1500,"Other":1500}
def money(x): return f"₹{x:,.0f}"
if "transactions" not in st.session_state:
    st.session_state.transactions=[
      {"date":date.today(),"description":"Monthly rent","category":"Housing","amount":10000.},
      {"date":date.today(),"description":"Groceries","category":"Food & groceries","amount":1850.},
      {"date":date.today(),"description":"Commute","category":"Transport","amount":420.},
      {"date":date.today(),"description":"Streaming","category":"Subscriptions","amount":299.}]
if "limits" not in st.session_state: st.session_state.limits=DEFAULT.copy()
if "income" not in st.session_state: st.session_state.income=45000.
if "goal" not in st.session_state: st.session_state.goal=100000.
if "months" not in st.session_state: st.session_state.months=12
with st.sidebar:
    st.markdown("## 💸 BudgetPlanner AI")
    st.caption("Your money, made more intentional.")
    st.session_state.income=st.number_input("Monthly take-home income (₹)",min_value=0.,step=1000.,value=float(st.session_state.income))
    st.session_state.goal=st.number_input("Savings goal (₹)",min_value=0.,step=5000.,value=float(st.session_state.goal))
    st.session_state.months=st.number_input("Goal timeline (months)",min_value=1,value=int(st.session_state.months))
    st.caption(f"Signed in: {st.session_state.profile_name or st.session_state.profile_email}")
    if st.button("Log out", use_container_width=True):
        st.session_state.logged_in = False
        st.rerun()
    if st.button("Reset demo data",use_container_width=True):
        for k in ["transactions","limits","income","goal","months"]: st.session_state.pop(k,None)
        st.rerun()
    st.caption("Sample entries are provided. Add your own transactions.")
st.markdown('<div class="hero"><div class="eyebrow">PLAN · TRACK · GROW</div><h1>BudgetPlanner <span style="color:#b5adff">AI</span></h1><p>A clear, calm view of your money. Build a monthly plan, track spending, and get practical insights for your savings goals.</p></div>',unsafe_allow_html=True)
df=pd.DataFrame(st.session_state.transactions)
if df.empty: df=pd.DataFrame(columns=["date","description","category","amount"])
spent=float(df.amount.sum()) if len(df) else 0
income=float(st.session_state.income); leftover=income-spent
rate=max(0,leftover)/income*100 if income else 0
goalmonthly=float(st.session_state.goal)/max(1,int(st.session_state.months))
cols=st.columns(4)
for c,l,v,n in zip(cols,["MONTHLY INCOME","TOTAL SPENT","AVAILABLE","SAVINGS RATE"],[money(income),money(spent),money(leftover),f"{rate:.1f}%"],["Take-home plan",f"{spent/income*100:.1f}% of income" if income else "Income not set","Income minus recorded spend","Based on current entries"]):
 c.markdown(f'<div class="kpi"><div class="label">{l}</div><div class="value">{v}</div><div class="note">{n}</div></div>',unsafe_allow_html=True)
tabs=st.tabs(["📊 Overview","➕ Add expense","🎯 Budget limits","🧠 Smart insights","🤖 AI Budget Coach","📄 Transactions","👤 Profile"])
with tabs[0]:
 a,b=st.columns([1.3,1])
 with a:
  st.subheader("Spending by category")
  if len(df):
   cat=df.groupby("category",as_index=False).amount.sum().sort_values("amount",ascending=False)
   fig=px.bar(cat,x="category",y="amount",color="amount",color_continuous_scale=["#5967d9","#50d2b8"])
   fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",height=340,margin=dict(l=5,r=5,t=10,b=5),coloraxis_showscale=False,xaxis_tickangle=-25)
   st.plotly_chart(fig,use_container_width=True)
  else: st.info("Add expenses to see your breakdown.")
 with b:
  st.subheader("Income allocation")
  pie=pd.DataFrame({"State":["Spent","Available"],"Amount":[max(0,spent),max(0,leftover)]})
  fig=px.pie(pie,names="State",values="Amount",hole=.68,color="State",color_discrete_map={"Spent":"#7869ef","Available":"#28c8b3"})
  fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",height=340,margin=dict(l=5,r=5,t=10,b=10))
  st.plotly_chart(fig,use_container_width=True)
  st.caption(f"Monthly amount needed for your goal: **{money(goalmonthly)}**")
 st.subheader("Budget pulse")
 st.progress(min(100,max(0,int(spent/income*100))) if income else 0,text=f"{spent/income*100:.1f}% of income spent" if income else "Set income to calculate")
 if leftover<0: st.warning(f"Recorded spending is {money(-leftover)} above income.")
 elif income and leftover<income*.15: st.warning("Less than 15% of income remains. Review flexible categories.")
 else: st.success("Your current entries leave room in your plan.")
with tabs[1]:
 st.subheader("Add a transaction")
 with st.form("add_tx",clear_on_submit=True):
  x,y=st.columns(2)
  with x: d=st.date_input("Date",date.today()); desc=st.text_input("Description",placeholder="e.g. Lunch, electricity bill")
  with y: cat=st.selectbox("Category",CATS); amt=st.number_input("Amount (₹)",min_value=0.,step=50.)
  if st.form_submit_button("Add expense",type="primary",use_container_width=True):
   if not desc.strip() or amt<=0: st.error("Enter a description and amount above zero.")
   else: st.session_state.transactions.append({"date":d,"description":desc.strip(),"category":cat,"amount":float(amt)}); st.success("Expense added."); st.rerun()
with tabs[2]:
 st.subheader("Monthly category limits")
 sums=df.groupby("category").amount.sum().to_dict() if len(df) else {}
 for cat in CATS:
  c1,c2,c3=st.columns([1.5,1,2])
  value=float(st.session_state.limits.get(cat,0)); actual=float(sums.get(cat,0))
  with c1: st.markdown(f"**{cat}**"); st.caption(f"Spent {money(actual)}")
  with c2: st.session_state.limits[cat]=st.number_input(f"Limit (₹) · {cat}",min_value=0.,step=500.,value=value,key="lim_"+cat)
  with c3:
   limit=float(st.session_state.limits[cat]); ratio=actual/limit if limit else 0
   st.progress(min(100,int(ratio*100)),text=f"{ratio*100:.0f}% used" if limit else "No limit set")
   if limit and actual>limit: st.error(f"Over by {money(actual-limit)}")
   elif limit and actual>limit*.8: st.warning("Near limit")
 st.markdown(f"**Total category limits:** {money(sum(st.session_state.limits.values()))}")
with tabs[3]:
 st.subheader("Smart money insights")
 st.caption("Rule-based guidance based on your entries; no bank connection or external AI service.")
 tips=[]
 if not income: tips.append(("Set your income","Enter monthly take-home income to create a useful plan."))
 elif leftover<0: tips.append(("Spending exceeds income",f"Recorded spending is over income by {money(-leftover)}. Review the largest flexible categories."))
 elif rate<10: tips.append(("Build a savings buffer",f"Your current leftover is {money(leftover)} ({rate:.1f}%). Try saving a small amount on payday."))
 else: tips.append(("You have savings capacity",f"Your current estimated leftover is {money(leftover)}. Consider moving part of it to savings first."))
 if goalmonthly>max(0,leftover): tips.append(("Adjust your savings timeline",f"Your goal needs about {money(goalmonthly)} per month, more than your current leftover. Extend the timeline or adjust the goal."))
 else: tips.append(("Goal is within your current estimate",f"Your goal needs {money(goalmonthly)} per month, within your current estimated leftover."))
 if len(df):
  by=df.groupby("category").amount.sum().sort_values(ascending=False); tips.append(("Largest spending category",f"{by.index[0]} is your largest recorded category at {money(float(by.iloc[0]))}."))
  over=[(c,v-st.session_state.limits.get(c,0)) for c,v in by.items() if st.session_state.limits.get(c,0)>0 and v>st.session_state.limits[c]]
  if over:
   c,v=max(over,key=lambda z:z[1]); tips.append(("Budget limit exceeded",f"{c} is over its limit by {money(v)}."))
 for title,body in tips:
  st.markdown(f'<div style="border:1px solid #293149;background:#ffffff08;border-radius:16px;padding:1rem"><b>✦ {title}</b><p style="color:#9eabc5;margin:.4rem 0 0">{body}</p></div>',unsafe_allow_html=True); st.write("")
with tabs[4]:
 st.subheader("AI Budget Coach")
 st.caption("Ask Gemini for practical budgeting guidance based on your current entries. Avoid sharing sensitive account details.")
 api_key = st.secrets.get("GEMINI_API_KEY", "") if hasattr(st, "secrets") else ""
 if not api_key or api_key == "PASTE_YOUR_GEMINI_API_KEY_HERE":
  st.info("Add your Gemini API key to .streamlit/secrets.toml, then restart the app to enable the coach.")
 else:
  question = st.text_area("What would you like help with?", placeholder="e.g. How can I save more next month?", key="coach_question")
  if st.button("Ask AI Coach", type="primary", disabled=not question.strip()):
   with st.spinner("Thinking through your budget…"):
    try:
     client = genai.Client(api_key=api_key)
     context = (
      f"Monthly income: ₹{income:.0f}. Recorded spending: ₹{spent:.0f}. "
      f"Estimated amount remaining: ₹{leftover:.0f}. Savings goal: ₹{float(st.session_state.goal):.0f} "
      f"over {int(st.session_state.months)} months. Category totals: "
      + (df.groupby("category").amount.sum().to_dict().__str__() if len(df) else "none")
     )
     prompt = (
      "You are a practical, cautious personal budgeting coach. Use the budget context below "
      "to answer the user's question with clear, realistic suggestions. Do not claim to be a "
      "financial adviser and do not ask for passwords, bank details, or other sensitive data. "
      f"Budget context: {context}\nUser question: {question.strip()}"
     )
     response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
     st.markdown(response.text or "The AI coach returned an empty response.")
    except Exception as e:
     st.error("Could not reach Gemini. Check your API key and internet connection, then try again.")
     st.caption(f"Technical detail: {e}")
 st.divider()
 st.caption("AI-generated suggestions can be inaccurate. Review them before making financial decisions.")

with tabs[5]:
 st.subheader("Transaction history")
 if len(df):
  view=df.copy(); view["date"]=view.date.astype(str)
  st.dataframe(view.sort_values("date",ascending=False),use_container_width=True,hide_index=True)
  st.download_button("⬇ Download transactions CSV",view.to_csv(index=False).encode("utf-8"),"budgetplanner_transactions.csv","text/csv")
  options=[f"{i+1}. {r.description} — {money(float(r.amount))}" for i,r in df.iterrows()]
  chosen=st.selectbox("Select transaction to remove",options,index=None,placeholder="Choose an entry…")
  if chosen and st.button("Remove selected transaction"):
   st.session_state.transactions.pop(int(chosen.split(".",1)[0])-1); st.rerun()
 else: st.info("No transactions yet.")
with tabs[6]:
 st.subheader("Your profile")
 st.caption("Update the name and email shown in your app. This demo profile is kept in the current session.")
 with st.form("profile_form"):
  profile_name = st.text_input("Full name", value=st.session_state.profile_name)
  profile_email = st.text_input("Email", value=st.session_state.profile_email)
  if st.form_submit_button("Save profile", type="primary"):
   if not profile_name.strip() or not profile_email.strip(): st.error("Please enter both name and email.")
   else:
    st.session_state.profile_name = profile_name.strip()
    st.session_state.profile_email = profile_email.strip()
    st.success("Profile updated.")

st.divider()
st.markdown('<p style="text-align:center;color:#8491ad;font-size:.8rem">BudgetPlanner AI · Personal budgeting helper · Data remains in this app session</p>',unsafe_allow_html=True)
