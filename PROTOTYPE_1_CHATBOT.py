# ================= IMPORTS =================
import tkinter as tk
import os
from openai import OpenAI

# ================= OPENROUTER SETUP =================
# API key environment variable se aayegi
client = OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)

# ================= MEMORY =================
memory = {}

# ================= AI RESPONSE FUNCTION =================
def ai_response(user_input):
    try:
        response = client.chat.completions.create(
            model="openrouter/auto",  # safest model
            messages=[
                {"role": "system", "content": "You are a helpful chatbot. Keep answers short."},
                {"role": "user", "content": user_input}
            ]
        )
        return response.choices[0].message.content

    except Exception as e:
        return "AI Error: " + str(e)


# ================= CHATBOT LOGIC =================
def smart_chatbot(user_input):
    user_input = user_input.lower()

    # ---- MEMORY SAVE ----
    if "my name is" in user_input:
        name = user_input.replace("my name is", "").strip()
        memory["name"] = name
        return f"Nice to meet you, {name}!"

    if "what is my name" in user_input:
        return memory.get("name", "I don't know your name yet.")

    # ---- SIMPLE RESPONSES ----
    if user_input in ["hi", "hello", "hey"]:
        return "Hello! 😊"

    if "joke" in user_input:
        return "Why don't scientists trust atoms? Because they make up everything! 😄"

    if "bye" in user_input:
        return "Goodbye! 👋"

    # ---- AI FALLBACK ----
    return ai_response(user_input)


# ================= GUI SETUP =================
root = tk.Tk()
root.title("Telegram Style Chatbot")
root.geometry("400x550")
root.configure(bg="#0f172a")

# ================= CHAT AREA (SCROLLABLE) =================
chat_frame = tk.Frame(root, bg="#0f172a")
chat_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

canvas = tk.Canvas(chat_frame, bg="#0f172a", highlightthickness=0)
scrollbar = tk.Scrollbar(chat_frame, command=canvas.yview)

scrollable_frame = tk.Frame(canvas, bg="#0f172a")

scrollable_frame.bind(
    "<Configure>",
    lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
)

canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
canvas.configure(yscrollcommand=scrollbar.set)

canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)


# ================= ADD MESSAGE (BUBBLES) =================
def add_message(message, sender="bot"):
    bubble = tk.Label(
        scrollable_frame,
        text=message,
        wraplength=250,
        justify="left",
        padx=10,
        pady=6,
        font=("Segoe UI", 10)
    )

    # ---- USER MESSAGE ----
    if sender == "user":
        bubble.config(bg="#2563eb", fg="white")
        bubble.pack(anchor="e", pady=5, padx=10)

    # ---- BOT MESSAGE ----
    else:
        bubble.config(bg="#bae6fd", fg="black")
        bubble.pack(anchor="w", pady=5, padx=10)

    canvas.update_idletasks()
    canvas.yview_moveto(1.0)


# ================= TYPING ANIMATION =================
def show_typing():
    label = tk.Label(
        scrollable_frame,
        text="...",
        bg="#bae6fd",
        padx=10,
        pady=6
    )
    label.pack(anchor="w", pady=5, padx=10)
    canvas.update_idletasks()
    canvas.yview_moveto(1.0)
    return label


# ================= PROCESS RESPONSE =================
def process_response(user_input, typing_label):
    typing_label.destroy()  # remove typing

    response = smart_chatbot(user_input)
    add_message(response, "bot")


# ================= SEND MESSAGE =================
def send_message():
    user_input = entry_box.get()

    if user_input.strip() == "":
        return

    add_message(user_input, "user")
    entry_box.delete(0, tk.END)

    # show typing
    typing_label = show_typing()

    # delay (1 sec)
    root.after(1000, lambda: process_response(user_input, typing_label))


# ================= INPUT AREA =================
bottom_frame = tk.Frame(root, bg="#0f172a")
bottom_frame.pack(fill=tk.X, padx=10, pady=10)

entry_box = tk.Entry(bottom_frame, font=("Segoe UI", 12))
entry_box.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))

send_button = tk.Button(bottom_frame, text="Send", command=send_message)
send_button.pack(side=tk.RIGHT)

entry_box.bind("<Return>", lambda event: send_message())


# ================= START MESSAGE =================
add_message("Hello! I'm your chatbot 🤖", "bot")

# ================= RUN =================
root.mainloop()