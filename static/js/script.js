async function api(url, method = 'GET', body = null) {
    const res = await fetch(url, {
        method,
        headers: { 'Content-Type': 'application/json' },
        body: body ? JSON.stringify(body) : null
    });
    return res.json();
}

/* ←←← ここに追加！！！ */
const tweet_text = document.getElementById("tweet-text");
const count = document.getElementById("count");
/* ←←← ここまで追加 */

/* ========= ページ読み込み時 ========= */
window.onload = async () => {
    const s = await api('/api/check_session');
    if (s.logged_in) {
        showTweetUI();
        loadTweets();
    }
};


/* ========= 認証 ========= */
async function login() {
    const r = await api('/api/login', 'POST', {
        username: username.value,
        password: password.value,
    });
    if (r.error) return alert(r.error);
    showTweetUI();
}

async function register() {
    const r = await api('/api/register', 'POST', {
        username: username.value,
        password: password.value,
        display_name: display.value
    });
    if (r.error) return alert(r.error);
    alert("登録完了！ログインしてください");
}

async function logout() {
    await api('/api/logout', 'POST');
    location.reload();
}

/* ========= UI 切り替え ========= */
function showTweetUI() {
    document.getElementById('auth-section').classList.add('hidden');
    document.getElementById('main-section').classList.remove('hidden');
    document.getElementById('login-btn').classList.remove('hidden');
}


/* ========= ツイート文字数カウンター ========= */
tweet_text.oninput = () => {
    count.textContent = `${tweet_text.value.length} / 280`;
};

/* ========= ツイート投稿 ========= */
async function postTweet() {
    const r = await api('/api/tweet', 'POST', { text: tweet_text.value });
    if (r.error) return alert(r.error);

    tweet_text.value = "";
    count.textContent = "0 / 280";
    await loadTweets();
}

/* ========= タイムライン読み込み ========= */
async function loadTweets() {
    const tl = document.getElementById('timeline');
    tl.innerHTML = "読み込み中...";

    const tweets = await api('/api/tweets');
    tl.innerHTML = "";

    tweets.forEach(t => {
        const div = document.createElement('div');
        div.className = 'tweet';

        div.innerHTML = `
            <div class="name">${t.display} (@${t.user})</div>
            <div class="text">${t.text}</div>
            <div class="time">${t.time}</div>

            <div class="actions">
                <button onclick="like(${t.id})">❤️ ${t.likes.length}</button>
                <button onclick="retweet(${t.id})">🔁 ${t.retweets.length}</button>
                <button onclick="toggleReplyBox(${t.id})">💬 Reply</button>
            </div>

            <div id="reply-box-${t.id}" class="reply-box hidden">
                <input id="reply-input-${t.id}" placeholder="返信を入力">
                <button onclick="sendReply(${t.id})">返信</button>
            </div>

            <div class="replies">
                ${t.replies.map(r => `
                    <div class="reply">
                        <b>${r.display}</b>: ${r.text}
                    </div>
                `).join('')}
            </div>
        `;

        tl.appendChild(div);
    });
}

/* ========= いいね ========= */
async function like(id) {
    await api(`/api/like/${id}`, 'POST');
    loadTweets();
}

/* ========= リツイート ========= */
async function retweet(id) {
    await api(`/api/retweet/${id}`, 'POST');
    loadTweets();
}

/* ========= リプライ ========= */
function toggleReplyBox(id) {
    const box = document.getElementById(`reply-box-${id}`);
    box.classList.toggle("hidden");
}

async function sendReply(id) {
    const input = document.getElementById(`reply-input-${id}`);
    const text = input.value;

    if (!text.trim()) return;

    await api(`/api/reply/${id}`, 'POST', { text });

    input.value = "";
    loadTweets();
}
