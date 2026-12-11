/* Razorpay Checkout (TEST MODE). The server creates the order and checks the
   signature; this file only opens Razorpay's window and reports the outcome. */
(function () {
  var btn = document.getElementById('pay-btn');
  if (!btn) return;
  var errBox = document.getElementById('pay-error');
  var label = btn.textContent;

  function post(url, body) {
    return fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-CSRFToken': btn.dataset.csrf },
      credentials: 'same-origin',
      body: JSON.stringify(body || {})
    }).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (data) { data._status = r.status; return data; });
    });
  }
  function busy(on, text) { btn.disabled = on; btn.textContent = on ? (text || 'Please wait…') : label; }
  function showError(msg) { errBox.textContent = msg; errBox.hidden = false; busy(false); }

  btn.addEventListener('click', function () {
    errBox.hidden = true;
    if (typeof Razorpay === 'undefined') { showError('The payment window could not load. Please check your internet connection and refresh the page.'); return; }
    busy(true, 'Opening secure payment…');
    post(btn.dataset.orderUrl).then(function (o) {
      if (!o.order_id) { showError(o.error || 'Could not start the payment. Please try again.'); return; }
      var rzp = new Razorpay({
        key: o.key, order_id: o.order_id, amount: o.amount, currency: o.currency,
        name: o.name, description: o.description, prefill: o.prefill,
        theme: { color: btn.dataset.color },
        handler: function (resp) {
          busy(true, 'Confirming payment…');
          post(btn.dataset.verifyUrl, resp).then(function (v) { window.location = v.redirect || window.location.href; })
            .catch(function () { showError('We could not confirm the payment. Please do not pay again; contact us with the time of payment.'); });
        },
        modal: { ondismiss: function () { busy(false); } }
      });
      rzp.on('payment.failed', function (resp) {
        var e = resp.error || {};
        post(btn.dataset.failedUrl, { code: e.code, description: e.description, reason: e.reason })
          .then(function (f) { window.location = f.redirect || window.location.href; });
      });
      rzp.open();
    }).catch(function () { showError('Could not reach the server. Please check your internet connection and try again.'); });
  });
})();
