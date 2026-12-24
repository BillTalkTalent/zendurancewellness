// Close button for the app announcement bar; remembered across the whole site.
(function(){
  var bar=document.getElementById('appbar'),x=document.getElementById('appbar-x');
  if(bar&&x)x.addEventListener('click',function(){
    bar.hidden=true;
    try{localStorage.setItem('zw-appbar-closed','1');}catch(e){}
  });
})();

// Email choice window for the blog pages (same behaviour as index.html).
(function(){
  var ADDR='zendurancewellnessllc@gmail.com';
  var dlg=document.createElement('dialog');
  if(typeof dlg.showModal!=='function')return;
  dlg.id='mailpick';dlg.className='mailpick';dlg.setAttribute('aria-labelledby','mailpick-title');
  dlg.innerHTML='<form method="dialog"><button class="mailpick-x" aria-label="Close">&times;</button></form>'+
    '<h2 id="mailpick-title">Email Meghan</h2>'+
    '<p>Send your message to <span class="mailpick-addr" id="mailpick-addr">'+ADDR+'</span></p>'+
    '<div class="mailpick-actions">'+
    '<a id="mailpick-app" class="mp-btn mp-primary" href="mailto:'+ADDR+'">Open my email app</a>'+
    '<a id="mailpick-gmail" class="mp-btn" href="https://mail.google.com/mail/?view=cm&amp;fs=1&amp;to='+ADDR+'" target="_blank" rel="noopener">Write it in Gmail</a>'+
    '<button type="button" id="mailpick-copy" class="mp-btn">Copy email address</button>'+
    '</div><p class="mp-status" id="mailpick-status" role="status"></p>';
  document.body.appendChild(dlg);
  var app=document.getElementById('mailpick-app'),gmail=document.getElementById('mailpick-gmail');
  var status=document.getElementById('mailpick-status');
  document.addEventListener('click',function(e){
    var a=e.target.closest&&e.target.closest('a[href^="mailto:"]');
    if(!a||dlg.contains(a))return;
    e.preventDefault();
    var m=a.getAttribute('href').match(/[?&]subject=([^&]*)/);
    var subject=m?decodeURIComponent(m[1]):'';
    app.href='mailto:'+ADDR+(subject?'?subject='+encodeURIComponent(subject):'');
    gmail.href='https://mail.google.com/mail/?view=cm&fs=1&to='+ADDR+(subject?'&su='+encodeURIComponent(subject):'');
    status.textContent='';
    dlg.showModal();
  });
  dlg.addEventListener('click',function(e){
    if(e.target!==dlg)return;
    var r=dlg.getBoundingClientRect();
    if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dlg.close();
  });
  gmail.addEventListener('click',function(){setTimeout(function(){dlg.close();},0);});
  document.getElementById('mailpick-copy').addEventListener('click',function(){
    function done(){status.textContent='Email address copied.';}
    function manual(){
      var r=document.createRange();r.selectNodeContents(document.getElementById('mailpick-addr'));
      var s=window.getSelection();s.removeAllRanges();s.addRange(r);
      status.textContent='Address selected. Press Ctrl+C (or \u2318C on a Mac) to copy it.';
    }
    if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(ADDR).then(done,manual);}else{manual();}
  });
})();
