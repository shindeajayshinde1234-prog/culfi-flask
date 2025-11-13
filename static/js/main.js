$(function(){
  // local update qty inputs
  $('.btn-increment').on('click', function(){
    let id = $(this).data('id');
    let input = $('.qty-input[data-id="'+id+'"]');
    let val = parseInt(input.val()||0) + 1;
    input.val(val);
  });
  $('.btn-decrement').on('click', function(){
    let id = $(this).data('id');
    let input = $('.qty-input[data-id="'+id+'"]');
    let val = parseInt(input.val()||0) - 1;
    if(val<0) val = 0;
    input.val(val);
  });

  // Add to cart (set qty)
  $('.add-to-cart').on('click', function(){
    let id = $(this).data('id');
    let qty = parseInt($('.qty-input[data-id="'+id+'"]').val()||0);
    if(qty <= 0) { alert('Choose quantity'); return; }
    $.ajax({
      url: '/cart/set',
      method: 'POST',
      contentType: 'application/json',
      data: JSON.stringify({product_id:id, qty:qty}),
      success: function(resp){ refreshCartDisplay(); }
    });
  });

  // On opening cart modal, refresh
  $('#cartModal').on('show.bs.modal', function(){
    refreshCartDisplay();
  });

  // Clear cart
  $('#clearCartBtn').on('click', function(){
    if(!confirm('Clear cart?')) return;
    $.post('/cart/clear', {}, function(){ refreshCartDisplay(); });
  });

  // Save order form handled by normal POST (redirects to receipt)
  // But we still want to build cart items into table
});

function refreshCartDisplay(){
  // fetch current cart from server by rendering index with session,
  // but we don't have API for getting cart items. Workaround: render via endpoint by requesting index data as JSON?
  // Simpler: create an endpoint to return cart details — but to keep one-file change we can build cart from page by making a simple request to '/'
  $.get('/', function(html){
    // parse returned html to get cart table rendered server-side (we didn't include cart details server-side except initial page)
    // Instead we call a small endpoint. For simplicity, call /_cartdata. We'll implement that later in app.py
    $.getJSON('/_cartdata', function(data){
      let tbody = $('#cartTable tbody');
      tbody.empty();
      let grand = 0;
      for(let it of data.items){
        grand += it.total;
        let tr = $('<tr>');
        tr.append($('<td>').text(it.name));
        tr.append($('<td>').append(
          $('<div class="input-group input-group-sm">')
            .append($('<button class="btn btn-outline-secondary cart-dec">-</button>').data('id', it.id))
            .append($('<input type="text" readonly class="form-control text-center cart-qty">').val(it.qty).data('id', it.id).css('width','50px'))
            .append($('<button class="btn btn-outline-secondary cart-inc">+</button>').data('id', it.id))
        ));
        tr.append($('<td>').text('₹'+it.price.toFixed(2)));
        tr.append($('<td>').text('₹'+it.total.toFixed(2)));
        tr.append($('<td>').append($('<button class="btn btn-sm btn-danger remove-item">X</button>').data('id', it.id)));
        tbody.append(tr);
      }
      $('#grandTotal').text('Grand Total: ₹' + grand.toFixed(2));
      $('#cartCount').text(data.count);
      attachCartHandlers();
    });
  });
}

function attachCartHandlers(){
  $('.cart-inc').off('click').on('click', function(){
    let id = $(this).data('id');
    let input = $('.cart-qty').filter(function(){return $(this).data('id')==id});
    let newQty = parseInt(input.val()) + 1;
    setCartQty(id, newQty);
  });
  $('.cart-dec').off('click').on('click', function(){
    let id = $(this).data('id');
    let input = $('.cart-qty').filter(function(){return $(this).data('id')==id});
    let newQty = parseInt(input.val()) - 1;
    if(newQty < 0) newQty = 0;
    setCartQty(id, newQty);
  });
  $('.remove-item').off('click').on('click', function(){
    let id = $(this).data('id');
    setCartQty(id, 0);
  });
}

function setCartQty(product_id, qty){
  $.ajax({
    url: '/cart/set',
    method: 'POST',
    contentType: 'application/json',
    data: JSON.stringify({product_id:product_id, qty:qty}),
    success: function(){ refreshCartDisplay(); }
  });
}
