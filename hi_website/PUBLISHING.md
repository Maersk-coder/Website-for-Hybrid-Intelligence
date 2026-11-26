# Publishing the website on PythonAnywhere

The website runs on PythonAnywhere's computers, day and night: your own computer can be off.
The address becomes **https://USERNAME.pythonanywhere.com** (USERNAME = the name you sign up with).
The chatbot is not online: Page 3 shows "The chatbot runs locally" instead.

Everywhere below, replace **USERNAME** with your PythonAnywhere username.

## What gets uploaded

`upload_to_pythonanywhere.zip` (in the Hybrid Intelligence folder, not on GitHub) holds everything the website needs:
the Django project with its database (`db.sqlite3`) and pictures (`media/`), the Manifesto PDF that is emailed to
people who sign, and the chat panel's folder (`Chatbot/widget`). It does **not** hold `.env` (the password file),
the chatbot, or the test emails. Inside, everything is in one folder: `hybrid_intelligence/`.

## Steps (one time)

1. **Make an account.** On https://www.pythonanywhere.com click *Pricing & signup* → *Create a Beginner account*
   (free). Your username becomes the website's address.

2. **Upload the zip.** Tab *Files* → *Upload a file* → choose `upload_to_pythonanywhere.zip`.

3. **Unpack it.** Tab *Consoles* → *Bash*. In the black window, type:

   ```
   unzip upload_to_pythonanywhere.zip
   ```

4. **Check the Python versions.** Django 6.1 needs Python 3.12 or newer. Type:

   ```
   ls /usr/bin/python3.1*
   ```

   Pick the newest one shown (e.g. `python3.13`) and use it in step 5 and step 8.

5. **Install Django and the other packages** in a "virtual environment" (a private box of packages for this site):

   ```
   mkvirtualenv hi --python=/usr/bin/python3.13
   cd ~/hybrid_intelligence/hi_website
   pip install -r requirements.txt
   ```

6. **Make the private settings file (.env).** First make a secret key and copy the long line it prints:

   ```
   python -c "import secrets; print(secrets.token_urlsafe(50))"
   ```

   Then open a new file with `nano .env` and type (paste the key; use your own Gmail App password):

   ```
   SECRET_KEY=the-long-line-from-above
   DEBUG=False
   ALLOWED_HOSTS=USERNAME.pythonanywhere.com
   SITE_URL=https://USERNAME.pythonanywhere.com
   CHATBOT_URL=
   EMAIL_ADDRESS=hybridintelligence.site@gmail.com
   EMAIL_APP_PASSWORD=the-16-letter-app-password
   ```

   Save with **Ctrl+O**, **Enter**, then close with **Ctrl+X**.

7. **Collect the CSS, JavaScript and images into one folder** (`staticfiles/`), and let Django check everything:

   ```
   python manage.py collectstatic
   python manage.py check
   ```

8. **Make the web app.** Tab *Web* → *Add a new web app* → *Next* → **Manual configuration** (not "Django") →
   the same Python version as in step 4 → *Next*.

9. **Fill in the Web tab** (on the same page, further down):
   - *Source code:* `/home/USERNAME/hybrid_intelligence/hi_website`
   - *Virtualenv:* `/home/USERNAME/.virtualenvs/hi`
   - *Static files* (two lines; click *Enter URL* / *Enter path*):

     | URL | Directory |
     |---|---|
     | `/static/` | `/home/USERNAME/hybrid_intelligence/hi_website/staticfiles` |
     | `/media/` | `/home/USERNAME/hybrid_intelligence/hi_website/media` |

   - *Force HTTPS:* turn it on.

10. **Tell PythonAnywhere how to start Django.** On the Web tab, click the link next to *WSGI configuration file*,
    delete everything in it, and paste:

    ```python
    import os
    import sys

    path = '/home/USERNAME/hybrid_intelligence/hi_website'
    if path not in sys.path:
        sys.path.insert(0, path)

    os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'

    from django.core.wsgi import get_wsgi_application
    application = get_wsgi_application()
    ```

    Click *Save*.

11. **Start it.** Back on the Web tab, click the big green **Reload** button, then open
    https://USERNAME.pythonanywhere.com.

## Afterwards

- **Every month:** log in, tab *Web*, click *Run until 1 month from today* (PythonAnywhere emails a reminder a week
  before). Otherwise the site is switched off on the date shown under *Best before date*.
- **The admin site** is at https://USERNAME.pythonanywhere.com/admin/, with the same login as on your computer.
  Signatures and subscribers made online are saved online, not on your computer.
- **Something wrong?** Tab *Web* → *Error log* (the newest lines are at the bottom).
- **A change on your computer** does not appear online by itself: upload the changed file (tab *Files*), run
  `python manage.py collectstatic` again if it was CSS/JS, and click **Reload**.
