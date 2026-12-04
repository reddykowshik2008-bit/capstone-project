# BudgetPlanner AI

A stylish Streamlit personal budget planner and expense tracker
<img width="724" height="392" alt="Screenshot 2026-12-04 134721" src="https://github.com/user-attachments/assets/16efde8b-f3ca-4f74-b4a3-551d9caf7730" />



## Features
- Monthly income and savings goal setup
- Expense entry and transaction history
- Category budget limits with near-limit and over-budget alerts
- Spending and income allocation charts
- Rule-based smart insights plus optional Gemini AI Budget Coach
- CSV export
- Indian Rupee display (₹)

The app starts with sample transactions. Entries are held in Streamlit session state and are not permanently saved; download CSV to keep a copy.
<img width="957" height="398" alt="Screenshot 2026-12-04 134438" src="https://github.com/user-attachments/assets/f1ce024e-0702-4f95-bd95-b15394f3c07b" />


## Run on Windows / VS Code
1. Extract this ZIP and open the `BudgetPlanne
2. <img width="927" height="416" alt="Screenshot 2026-12-04 134657" src="https://github.com/user-attachments/assets/bc7c55b7-36da-40d2-b9d2-c7c73407ec09" />
r_AI` folder in VS Code.
3. Terminal → New Terminal.
4. Run:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m streamlit run app.py
```
If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned` then activate again.

Or double-click `START_BUDGETPLANNER.bat` after Python is installed. The app opens at the local URL printed by Streamlit, usually http://localhost:8501.

## Enable the AI Budget Coach
1. Create a Gemini API key at https://aistudio.google.com/app/apikey.
2. For local use, create `.streamlit/secrets.toml`:
   ```toml
   GEMINI_API_KEY = "PASTE_YOUR_GEMINI_API_KEY_HERE"
   ```
   Or set the `GEMINI_API_KEY` environment variable.
3. Restart the app and open **AI Budget Coach**.
Never commit your API key to GitHub. AI responses may be inaccurate; review suggestions before acting.
