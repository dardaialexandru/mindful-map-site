(function(){var b=document.querySelector('.nav2 .nmenu'),p=document.getElementById('mpanel');if(!b||!p)return;
function set(o){b.setAttribute('aria-expanded',o);p.hidden=!o;if(o){var a=p.querySelector('a');a&&a.focus()}}
b.addEventListener('click',function(e){e.stopPropagation();set(p.hidden)});
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&!p.hidden){set(false);b.focus()}});
document.addEventListener('click',function(e){if(!p.hidden&&!p.contains(e.target)&&e.target!==b)set(false)});
p.addEventListener('click',function(e){var a=e.target.closest('a');if(a&&a.getAttribute('href').indexOf('#')>=0)set(false)})})();
