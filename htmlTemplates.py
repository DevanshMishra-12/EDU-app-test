css = """
<style>
.chat-message {
    padding: 1rem;
    border-radius: 0.75rem;
    margin-bottom: 1rem;
    display: flex;
    gap: 0.75rem;
    align-items: flex-start;
}

.chat-message.user {
    background-color: #e8f0fe;
}

.chat-message.bot {
    background-color: #f4f4f5;
}

.chat-message .avatar {
    width: 2.5rem;
    height: 2.5rem;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.2rem;
    flex-shrink: 0;
    background-color: #d1d5db;
}

.chat-message .message {
    color: #111827;
    line-height: 1.6;
}
</style>
"""

user_template = """
<div class="chat-message user">
    <div class="avatar">U</div>
    <div class="message">{{MSG}}</div>
</div>
"""

bot_template = """
<div class="chat-message bot">
    <div class="avatar">AI</div>
    <div class="message">{{MSG}}</div>
</div>
"""
