# Update your existing live PharmaIQ360 application

This is a new copy of your existing source, not a separate software project. Your screenshots and all 11 active modules have been retained.

1. Keep your existing GitHub repository and Render service.
2. Extract this ZIP. The repository files must be at the same level as your existing app.py.
3. Open https://github.com/pritampanda071-sudo/-PharmaIQ360 on your signed-in GitHub account.
4. Select **Add file → Upload files**. Upload the extracted files/folders into the repository root (NOT the ZIP or an enclosing project folder). Ensure app.py, design.py, database.py, qms.py, v2_core.py, v2_ui.py, demo_workspace.py, requirements.txt, assets/favicon.png, tests/ and .streamlit/config.toml are present. On macOS, Command+Shift+. shows hidden files such as .streamlit. If uploading a hidden folder fails, create .streamlit/config.toml using GitHub's Add file → Create new file and copy its content. No secrets or credentials should be uploaded.
5. Confirm you are updating your intended repository and branch. Commit changes with message "Release PharmaIQ360 portfolio edition 2.1".
6. In your existing Render dashboard, confirm the commit triggered a deployment. If Auto-Deploy is off, use **Manual Deploy → Deploy latest commit** on the existing service. Keep the existing free instance. Do not create another paid service.
7. Wait for the deployment to turn Live, then visit https://pharmaiq360.onrender.com/ and refresh. The first screen should display Explore a pharmaceutical quality workspace and three demo role buttons, plus Developed by Pritam Panda. No public first-time password setup.
8. Select QA Reviewer → Validation Centre → Execute functional tests. Inspect the pass/fail results. Open Reports to verify PDF and Excel downloads, then switch to QC Analyst to test data entry.
9. Open the live link in an incognito window to verify it starts with separate sample data. Avoid any confidential/real company data.

The public workspace intentionally uses temporary per-session sample data, not a production account system. Prior local-mode data is not moved into the public portfolio. Browser refresh or service restart may reset user changes. If needed, retain a private local backup of previous data. Do not expose local mode publicly.

No GitHub or Render password is necessary to share with ChatGPT.
