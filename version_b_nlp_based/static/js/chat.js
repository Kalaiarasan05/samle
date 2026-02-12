const messagesEl = document.getElementById('messages');
const formEl = document.getElementById('chat-form');
const inputEl = document.getElementById('message-input');
const resetEl = document.getElementById('reset-chat');
const messageTemplate = document.getElementById('message-template');
const chipButtons = document.querySelectorAll('.chip');

function formatLocalTime(date = new Date()) {
  return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

function scrollToBottom() {
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

function createMessage(role, text, timeText = formatLocalTime()) {
  const fragment = messageTemplate.content.cloneNode(true);
  const message = fragment.querySelector('.message');
  const bubble = fragment.querySelector('.bubble');
  const stamp = fragment.querySelector('.stamp');

  message.classList.add(role);
  bubble.textContent = text;
  stamp.textContent = timeText;

  messagesEl.appendChild(fragment);
  scrollToBottom();
}

function createTypingIndicator() {
  const fragment = messageTemplate.content.cloneNode(true);
  const message = fragment.querySelector('.message');
  const bubble = fragment.querySelector('.bubble');
  const stamp = fragment.querySelector('.stamp');

  message.classList.add('bot', 'typing');
  bubble.innerHTML = '<span class="typing-dots"><span></span><span></span><span></span></span>';
  stamp.textContent = 'typing';

  messagesEl.appendChild(fragment);
  scrollToBottom();

  return messagesEl.lastElementChild;
}

function showErrorToast(text) {
  const toast = document.createElement('div');
  toast.className = 'toast';
  toast.textContent = text;
  document.body.appendChild(toast);
  setTimeout(() => toast.remove(), 2500);
}

async function sendMessage(messageText) {
  createMessage('user', messageText);

  const typingNode = createTypingIndicator();

  try {
    const response = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: messageText }),
    });

    const data = await response.json();

    typingNode.remove();

    if (!response.ok) {
      const errorText = data.error || 'Something went wrong while contacting the chatbot.';
      createMessage('bot', 'I could not process that right now. Please try again.');
      showErrorToast(errorText);
      return;
    }

    const timeText = data.timestamp ? formatLocalTime(new Date(data.timestamp)) : formatLocalTime();
    createMessage('bot', data.reply, timeText);
  } catch (_error) {
    typingNode.remove();
    createMessage('bot', 'Network issue detected. Please check the server and retry.');
    showErrorToast('Unable to reach /api/chat');
  }
}

formEl.addEventListener('submit', async (event) => {
  event.preventDefault();

  const text = inputEl.value.trim();
  if (!text) {
    return;
  }

  inputEl.value = '';
  inputEl.style.height = 'auto';
  await sendMessage(text);
});

inputEl.addEventListener('input', () => {
  inputEl.style.height = 'auto';
  inputEl.style.height = `${Math.min(inputEl.scrollHeight, 144)}px`;
});

inputEl.addEventListener('keydown', (event) => {
  if (event.key === 'Enter' && !event.shiftKey) {
    event.preventDefault();
    formEl.requestSubmit();
  }
});

chipButtons.forEach((chip) => {
  chip.addEventListener('click', async () => {
    const text = chip.dataset.message;
    if (!text) {
      return;
    }
    await sendMessage(text);
  });
});

resetEl.addEventListener('click', async () => {
  try {
    const response = await fetch('/api/reset', { method: 'POST' });
    const data = await response.json();

    if (!response.ok) {
      showErrorToast(data.error || 'Could not reset chat history.');
      return;
    }

    messagesEl.innerHTML = '';
    createMessage('bot', 'Session reset complete. What can I help you with now?');
  } catch (_error) {
    showErrorToast('Unable to reach /api/reset');
  }
});

createMessage('bot', 'Hi, I am your ShopEase assistant. Ask about orders, refunds, shipping, or payments.');
