const $ = s => document.querySelector(s);

// Har user ka alag cart
const key = 'cart:' + (window.userId ?? 'guest');
const read = k => { try { return JSON.parse(localStorage.getItem(k)) || {}; } catch { return {}; } };
let cart = read(key);

if (window.userId) { // login se pehle wala cart is user ko do
  for (const [id, item] of Object.entries(read('cart:guest'))) {
    cart[id] = {...item, qty: Math.min(20, (cart[id]?.qty || 0) + item.qty)};
  }
  localStorage.removeItem('cart:guest');
}
localStorage.removeItem('cart'); // purana shared cart hatao

function render() {
  localStorage.setItem(key, JSON.stringify(cart));
  const items = Object.entries(cart);
  if ($('#count')) $('#count').textContent = items.reduce((n, [, i]) => n + i.qty, 0);
  if ($('#cartData')) $('#cartData').value = JSON.stringify(Object.fromEntries(items.map(([k, i]) => [k, i.qty])));

  const box = $('#lines');
  if (!box) return;
  box.replaceChildren(...items.map(([id, i]) => {
    const row = document.createElement('div');
    row.className = 'd-flex gap-2 align-items-center border-bottom py-2';
    const label = document.createElement('span');
    label.className = 'me-auto';
    label.textContent = `${i.name}: ₹${i.price} × ${i.qty} = ₹${i.price * i.qty}`;
    row.append(label);
    for (const [text, change] of [['−', -1], ['+', 1], ['Remove', -99]]) {
      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'btn btn-sm btn-outline-danger';
      b.textContent = text;
      b.onclick = () => {
        i.qty = Math.min(20, i.qty + change);
        if (i.qty < 1) delete cart[id];
        render();
      };
      row.append(b);
    }
    return row;
  }));
  $('#total').textContent = items.length
    ? `Total: ₹${items.reduce((n, [, i]) => n + i.qty * i.price, 0)}`
    : 'Your cart is empty.';
}

// Add to cart
document.querySelectorAll('.add').forEach(b => b.onclick = () => {
  const {id, name, price} = b.dataset;
  cart[id] = {name, price: +price, qty: Math.min(20, (cart[id]?.qty || 0) + 1)};
  render();
  b.textContent = 'Added';
});

// Menu search aur category filter
function filter() {
  let shown = 0;
  document.querySelectorAll('.dish').forEach(d => {
    d.hidden = !(d.dataset.name.includes($('#search').value.toLowerCase())
      && (!$('#cat').value || d.dataset.cat === $('#cat').value));
    shown += !d.hidden;
  });
  $('#none').hidden = shown > 0;
}
if ($('#search')) $('#search').oninput = $('#cat').onchange = filter;

// Order place hone ke baad cart khaali
if ($('#placed')) cart = {};

// Double submit roko
document.querySelectorAll('form[method=POST]').forEach(f => f.addEventListener('submit', e => {
  if (f.dataset.sent) e.preventDefault();
  f.dataset.sent = 1;
}));

// Image load na ho to fallback
document.querySelectorAll('img').forEach(img => img.onerror = () => {
  img.onerror = null;
  img.src = '/static/images/fallback.svg';
});

render();