// ======================================================
// КОНСТАНТЫ
// ======================================================

const API = {
  clients: '/clients',
  avatar: (clientId, chatId) =>
    `/clients/${encodeURIComponent(clientId)}/download/avatar/${encodeURIComponent(chatId)}`,
};

const ESCAPE_MAP = {
  '&': '&amp;',
  '<': '&lt;',
  '>': '&gt;',
  '"': '&quot;',
  "'": '&#39;',
};

// Прозрачная 1×1 картинка (data URI).
// Если у клиента нет авы — подставляем её: круг остаётся, фон прозрачный.
const TRANSPARENT_PX =
  'data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7';


// ======================================================
// ХЕЛПЕРЫ
// ======================================================

function escapeHtml(value) {
  const text = String(value ?? '');
  return text.replace(/[&<>"']/g, (ch) => ESCAPE_MAP[ch]);
}

function orDash(value) {
  if (value === null || value === undefined || value === '') {
    return '<span class="muted">—</span>';
  }
  return escapeHtml(value);
}

async function getJson(url) {
  const response = await fetch(url);
  if (!response.ok) {
    throw new Error(`HTTP ${response.status}`);
  }
  return response.json();
}

function grabElements() {
  return {
    status: document.getElementById('status'),
    list:   document.getElementById('list'),
    detail: document.getElementById('detail'),
  };
}

function setStatus(elements, text, isError = false) {
  elements.status.textContent = text;
  elements.status.classList.toggle('error', isError);
}


// ======================================================
// РЕНДЕР
// ======================================================

/**
 * Одна строка-кнопка клиента.
 * client: { username, firstname, lastname, phone, chat_id }
 *   - phone   → clientId для /clients/{client_id}/download/avatar/{chat_id}
 *   - chat_id → chatId
 */
function renderClientRow(client) {
  const clientId = client.phone;
  const chatId   = client.id;
  const avatarSrc = chatId != null
    ? API.avatar(clientId, chatId)
    : TRANSPARENT_PX;

  return `
    <button class="item" type="button" data-phone="${escapeHtml(client.phone)}">
      <img
        class="item__avatar"
        src="${avatarSrc}"
        alt=""
        loading="lazy"
        onerror="this.onerror=null; this.src='${TRANSPARENT_PX}';"
      >
      <span class="item__info">
        <span class="item__line item__line--main">${orDash(client.username)}</span>
        <span class="item__line item__line--sub">${orDash(client.firstname)}</span>
        <span class="item__line item__line--sub">${orDash(client.lastname)}</span>
      </span>
    </button>
  `;
}

function renderClients(elements, clients) {
  elements.list.innerHTML = clients.map(renderClientRow).join('');
}

function markActive(elements, item) {
  elements.list
    .querySelectorAll('.item')
    .forEach((el) => el.classList.remove('active'));
  item.classList.add('active');
}

function showDetail(elements, text) {
  elements.detail.hidden = false;
  elements.detail.textContent = text;
}


// ======================================================
// СЦЕНАРИИ
// ======================================================

async function loadClients(elements) {
  setStatus(elements, 'Загрузка…');
  try {
    const clients = await getJson(API.clients);
    setStatus(elements, `Всего: ${clients.length}`);
    renderClients(elements, clients);
  } catch (err) {
    setStatus(elements, `Ошибка загрузки: ${err.message}`, true);
  }
}

async function loadClientDetail(elements, phone) {
  showDetail(elements, 'Загрузка…');
  try {
    const client = await getJson(`/clients/${encodeURIComponent(phone)}`);
    showDetail(elements, JSON.stringify(client, null, 2));
  } catch (err) {
    showDetail(elements, `Ошибка: ${err.message}`);
  }
}

function onListClick(elements, event) {
  const item = event.target.closest('.item');
  if (!item) return;

  markActive(elements, item);
  loadClientDetail(elements, item.dataset.phone);
}


// ======================================================
// ТОЧКА ВХОДА
// ======================================================

function main() {
  const elements = grabElements();

  elements.list.addEventListener('click', (event) =>
    onListClick(elements, event)
  );

  loadClients(elements);
}

main();
