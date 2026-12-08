/* 모아몰 공통 스크립트 (프레임워크 없이 순수 자바스크립트) */
const CTX = document.body.dataset.ctx;          // 예: /myapp/moamall
const LOGIN = document.body.dataset.login === "Y";

/* 숫자 → "12,345" */
function won(n) { return Number(n).toLocaleString("ko-KR"); }

/* 화면 아래 토스트 메시지 (3초) */
function toast(html) {
  const t = document.getElementById("toast");
  t.innerHTML = html;
  t.classList.add("on");
  clearTimeout(t._timer);
  t._timer = setTimeout(() => t.classList.remove("on"), 3000);
}

/* alert/confirm 대신 쓰는 확인 레이어 */
function ask(message, onOk) {
  const layer = document.createElement("div");
  layer.className = "layer";
  layer.innerHTML = `<div class="box"><p style="font-size:15px;font-weight:700">${message}</p>
    <button class="btn g" data-no>취소</button> <button class="btn p" data-yes>확인</button></div>`;
  document.body.appendChild(layer);
  layer.querySelector("[data-no]").onclick = () => layer.remove();
  layer.querySelector("[data-yes]").onclick = () => { onOk(); layer.remove(); };   // 레이어 안의 입력값을 먼저 읽도록 onOk를 먼저 실행
}

/* POST 요청 후 JSON 받기 (cartProc.jsp 등) */
async function postJson(url, data) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8" },
    body: new URLSearchParams(data)
  });
  return res.json();
}

/* 장바구니 담기 (상품 카드의 ＋, 상세의 [장바구니]) */
async function addCart(no, qty = 1) {
  if (!LOGIN) { location.href = `${CTX}/member/login.jsp?returnUrl=${encodeURIComponent(location.pathname + location.search)}`; return; }
  const r = await postJson(`${CTX}/order/cartProc.jsp`, { mode: "add", no, qty, ajax: 1 });
  if (r.login) { location.href = `${CTX}/member/login.jsp`; return; }
  if (r.ok) {
    document.querySelectorAll("[data-cart-count]").forEach(el => el.textContent = r.count);
    toast(`장바구니에 담았어요.<a href="${CTX}/order/cart.jsp">장바구니 보기</a>`);
  } else {
    toast(r.msg);
  }
}
document.addEventListener("click", e => {
  const b = e.target.closest("[data-add-cart]");
  if (b) { e.preventDefault(); addCart(b.dataset.addCart, 1); }
});

/* 수량 버튼: <span class="qty" data-max="99"><button>−</button><input><button>＋</button></span> */
document.querySelectorAll(".qty").forEach(q => {
  const input = q.querySelector("input");
  const max = Number(q.dataset.max || 99);
  const set = v => {
    v = Math.max(1, Math.min(max, Number(v) || 1));
    input.value = v;
    input.dispatchEvent(new Event("change", { bubbles: true }));
  };
  q.querySelector("[data-minus]").onclick = () => set(Number(input.value) - 1);
  q.querySelector("[data-plus]").onclick = () => set(Number(input.value) + 1);
  input.addEventListener("blur", () => set(input.value));
});

/* 폼 중복 제출 막기: <form data-once> */
document.querySelectorAll("form[data-once]").forEach(f => {
  f.addEventListener("submit", e => {
    if (f.dataset.sent) { e.preventDefault(); return; }
    f.dataset.sent = "1";
    f.querySelectorAll("button[type=submit]").forEach(b => { b.disabled = true; b.dataset.label = b.textContent; b.textContent = "처리 중…"; });
  });
});
