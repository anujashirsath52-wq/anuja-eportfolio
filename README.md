# Anuja Shirsath — Live E-Portfolio

A Flask + SQLite portfolio website with a private Admin Dashboard. Projects, certificates, profile details, skills and education can be managed from the website after logging in.

## 1. Run on your Windows laptop first

1. Download and extract this ZIP.
2. Open the extracted `anuja-live-eportfolio` folder in VS Code.
3. Open **Terminal → New Terminal**.
4. Create a virtual environment:
   ```bash
   python -m venv venv
   ```
5. Activate it (Windows PowerShell):
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```
   If PowerShell blocks activation, use Command Prompt and run `venv\Scripts\activate.bat`.
6. Install packages:
   ```bash
   pip install -r requirements.txt
   ```
7. Copy `.env.example` and rename the copy to `.env`. Open `.env` and set your own strong `PORTFOLIO_SECRET` and `ADMIN_PASSWORD`.
8. Start the website:
   ```bash
   python app.py
   ```
9. Open `http://127.0.0.1:5000`.

Admin login: `http://127.0.0.1:5000/login` — use the username and password you put in `.env`.

## 2. What you can manage from the website

- **Projects:** add, edit and delete project cards; upload a project image; add technology names, GitHub link and live demo link.
- **Certificates:** add, edit and delete certificates; upload an image or PDF.
- **Profile:** change your name, headline, About Me, email, GitHub, LinkedIn, profile photo and resume PDF.
- **Skills and Education:** add and delete entries.

After login, use the Admin link in the navigation bar. Changes are saved in the database and displayed on the public portfolio.

## 3. Upload this project to GitHub

1. Sign in at https://github.com/ and click **New repository**.
2. Repository name: `anuja-live-eportfolio`.
3. Choose **Private** if you do not want the source code visible to everyone (the deployed website itself can still be public). Do not upload your `.env` file or personal documents.
4. Create the repository.
5. In the repository page, choose **Add file → Upload files**.
6. Open the extracted project folder on your computer and drag the project files and folders into GitHub. Make sure you include `app.py`, `templates`, `static`, `requirements.txt`, `Procfile`, `runtime.txt`, `.gitignore`, and `render.yaml`.
7. Do not upload the `venv` folder, `.env`, database file, or your private uploads.
8. Click **Commit changes**.

## 4. Deploy on Render with persistent uploads

The included `render.yaml` is configured for a **paid Render Starter web service and a 1 GB persistent disk**. This is intentional: Render's free web services have an ephemeral filesystem, so uploaded project images, certificate files and SQLite data can disappear after a restart or deploy. A persistent disk preserves these files.

1. Open https://render.com/ and sign up / sign in.
2. Choose **New → Blueprint** and connect your GitHub account.
3. Select your `anuja-live-eportfolio` repository and apply the Blueprint.
4. Render will ask for `ADMIN_USERNAME` and `ADMIN_PASSWORD`. Enter your own username and a long, unique password. Keep them private.
5. Review the paid Starter service and persistent-disk charges shown by Render before confirming. Do not continue if you do not want a paid service.
6. After deployment succeeds, open the `onrender.com` URL shown in the Render dashboard. The public portfolio is at `/` and your private admin login is at `/login`.

Render pricing can change. Check the current plan and disk charges before confirming: https://render.com/pricing. Official docs: https://render.com/docs/disks and https://render.com/docs/deploy-flask.

## Important security and backup notes

- Never commit `.env`, passwords, database files, uploaded certificates, or private documents to GitHub.
- Use a unique strong admin password. Do not share the `/login` credentials.
- Back up the database and uploads periodically. On Render, both are stored under `/var/data` when the included Blueprint is used.
- The site is a student portfolio starter. Before using it for sensitive/private records or a high-traffic production service, add stronger protections such as CSRF protection, login rate limiting, and a tested backup/restore process.
