from flask import Flask, request, session, redirect, url_for, render_template
import openai
import os

app = Flask(__name__)
app.secret_key = os.urandom(24) # Session ma'lumotlarini himoyalash uchun

@app.route('/', methods=['GET', 'POST'])
def index():
    chat_history = session.get('chat_history', [])
    error_message = None

    if request.method == 'POST':
        if 'api_key' in request.form:
            # API kalitini saqlash
            session['openai_api_key'] = request.form['api_key']
            session['chat_history'] = [] # Yangi API kaliti bilan suhbatni tozalash
            return redirect(url_for('index'))
        elif 'message' in request.form:
            # Suhbat xabarini qayta ishlash
            user_message = request.form['message']
            api_key = session.get('openai_api_key')

            if not api_key:
                error_message = "Iltimos, avval OpenAI API kalitingizni kiriting."
            else:
                try:
                    openai.api_key = api_key
                    # Eng oddiy chat modelini ishlatish
                    response = openai.Completion.create(
                        model="gpt-3.5-turbo-instruct", # Yoki "text-davinci-003"
                        prompt=user_message,
                        max_tokens=150
                    )
                    bot_response = response.choices[0].text.strip()
                    chat_history.append({"user": user_message, "bot": bot_response})
                    session['chat_history'] = chat_history
                    return redirect(url_for('index'))
                except openai.error.AuthenticationError:
                    error_message = "Noto'g'ri OpenAI API kaliti. Iltimos, tekshirib qayta kiriting."
                except Exception as e:
                    error_message = f"Xatolik yuz berdi: {e}"

    return render_template('index.html', chat_history=chat_history, api_key_set=session.get('openai_api_key'), error_message=error_message)

if __name__ == '__main__':
    app.run(debug=True)
