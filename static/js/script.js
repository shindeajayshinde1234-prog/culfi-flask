$(function () {
  // Increase/decrease quantity on product grid
  $('.btn-increment').click(function () {
    let id = $(this).data('id');
    let input = $('.qty-input[data-id="' + id + '"]');
    let val = parseInt(input.val() || 0) + 1;
    input.val(val);
  });

  $('.btn-decrement').click(function () {
    let id = $(this).data('id');
    let input = $('.qty-input[data-id="' + id + '"]');
    let val = parseInt(input.val() || 0) - 1;
    if (val < 0) val = 0;
    input.val(val);
  });

  // Add item to cart
  $('.add-to-cart').click(function () {
    let id = $(this).data('id');
    let qty = parseInt($('.qty-input[data-id="' + id + '"]').val() || 0);
    if (qty <= 0) {
      alert('Please select quantity!');
      return;
    }
    $.ajax({
      url: '/cart/set',
      method: 'POST',
      contentType: 'application/json',
      data: JSON.stringify({ product_id: id, qty: qty }),
      success: function () {
        refreshCartDisplay();
        alert('Item added to cart!');
      }
    });
  });

  // Show cart modal
  $('#cartModal').on('show.bs.modal', function () {
    refreshCartDisplay();
  });

  // Clear cart
  $('#clearCartBtn').click(function () {
    if (!confirm('Clear all items?')) return;
    $.post('/cart/clear', {}, function () {
      refreshCartDisplay();
    });
  });
});

// Refresh cart table
function refreshCartDisplay() {
  $.getJSON('/_cartdata', function (data) {
    let tbody = $('#cartTable tbody');
    tbody.empty();
    let grand = 0;

    data.items.forEach(it => {
      grand += it.total;
      tbody.append(`
        <tr>
          <td>${it.name}</td>
          <td>
            <div class="input-group input-group-sm">
              <button class="btn btn-outline-secondary cart-dec" data-id="${it.id}">-</button>
              <input type="text" readonly class="form-control text-center cart-qty" value="${it.qty}" data-id="${it.id}" style="width:50px;">
              <button class="btn btn-outline-secondary cart-inc" data-id="${it.id}">+</button>
            </div>
          </td>
          <td>₹${it.price.toFixed(2)}</td>
          <td>₹${it.total.toFixed(2)}</td>
          <td><button class="btn btn-sm btn-danger remove-item" data-id="${it.id}">X</button></td>
        </tr>
      `);
    });

    $('#grandTotal').text('Grand Total: ₹' + grand.toFixed(2));
    $('#cartCount').text(data.count);
    attachCartHandlers();
  });
}

// Handle +/- buttons inside modal
function attachCartHandlers() {
  $('.cart-inc').off('click').on('click', function () {
    let id = $(this).data('id');
    let input = $('.cart-qty[data-id="' + id + '"]');
    let newQty = parseInt(input.val()) + 1;
    setCartQty(id, newQty);
  });

  $('.cart-dec').off('click').on('click', function () {
    let id = $(this).data('id');
    let input = $('.cart-qty[data-id="' + id + '"]');
    let newQty = parseInt(input.val()) - 1;
    if (newQty < 0) newQty = 0;
    setCartQty(id, newQty);
  });

  $('.remove-item').off('click').on('click', function () {
    let id = $(this).data('id');
    setCartQty(id, 0);
  });
}

function setCartQty(product_id, qty) {
  $.ajax({
    url: '/cart/set',
    method: 'POST',
    contentType: 'application/json',
    data: JSON.stringify({ product_id: product_id, qty: qty }),
    success: function () {
      refreshCartDisplay();
    }
  });
}
