"""Journal section "Changes and notes": markers (something changed) with a before/after look, and the notes reader
(suggests topics for older notes, finds the words and names that keep coming back, one tap each, with undo).
Everything runs on the visitor's device. Usage: imported by journal_build.py (HTML + JS + CSS)."""

MARK_KINDS = [("med", "A new medicine or pill"), ("move", "A move"), ("job", "A new job or study"), ("loss", "A loss"),
              ("rel", "A change in a relationship"), ("trip", "A trip or a break"), ("body", "A change in my body or health"), ("other", "Something else")]

CSS = '''<style>
.lf-grid{display:grid;grid-template-columns:1fr 1fr;gap:22px;align-items:start}@media(max-width:860px){.lf-grid{grid-template-columns:1fr}}
.lf-card{background:#FFFDF8;border:1px solid #E6DCC6;border-radius:22px;padding:20px;min-width:0}.lf-card h3{margin:0 0 6px;font-size:1.2rem}
.lf-card .s{margin:0 0 12px;color:#6B6350;font-size:.92rem}
.lf-row{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:8px 0}
.lf-row select,.lf-row input{font:inherit;border:1.5px solid #DCD2BA;border-radius:12px;padding:8px 10px;background:#fff;color:#2E2A22;min-width:0;max-width:100%}
.lf-row input[type=text]{flex:1 1 160px}
.lf-btn{font:inherit;font-weight:700;cursor:pointer;border:1.5px solid #2E2A22;background:#fff;color:#2E2A22;border-radius:999px;padding:8px 16px}
.lf-btn.go{background:#2E2A22;color:#fff}.lf-btn.ghost{border-color:#C9BEA2;font-weight:600}
.lf-btn:focus-visible,.lf-row select:focus-visible,.lf-row input:focus-visible,.lf-chip:focus-visible{outline:3px solid #C79A3B;outline-offset:2px}
.lf-list{list-style:none;margin:12px 0 0;padding:0;display:grid;gap:10px}
.lf-it{border:1px solid #E6DCC6;border-radius:14px;padding:12px 14px;background:#fff}.lf-it b{display:block}.lf-it small{color:#6B6350}
.lf-ba{display:flex;gap:10px;margin:10px 0 6px;flex-wrap:wrap}.lf-ba div{flex:1 1 120px;border-radius:12px;background:#F6EFDC;padding:10px 12px;text-align:center}
.lf-ba div b{font-size:1.25rem;display:block}.lf-ba div span{font-size:.8rem;color:#6B6350}
.lf-it p{margin:6px 0 0;font-size:.9rem}.lf-x{font:inherit;font-size:.82rem;cursor:pointer;border:0;background:none;color:#8C3A2E;text-decoration:underline;padding:4px 0}
.lf-chips{display:flex;flex-wrap:wrap;gap:7px;margin:8px 0 0}
.lf-chip{font:inherit;font-size:.86rem;font-weight:600;cursor:pointer;border:1.5px dashed #C79A3B;background:#FFF9E8;color:#2E2A22;border-radius:999px;padding:6px 12px}
.lf-chip:hover{background:#FBF0CB}.lf-chip i{font-style:normal;font-weight:400;color:#6B6350;margin-left:4px}
.lf-h{font-size:.74rem;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:#6B6350;margin:16px 0 0}
.lf-msg{font-size:.9rem;min-height:1.3em;margin:10px 0 0}.lf-lim{font-size:.84rem;color:#6B6350;margin:10px 0 0}
.lf-care{border-left:4px solid #C79A3B;background:#FFF9E8;border-radius:0 12px 12px 0;padding:10px 14px;font-size:.88rem;margin:12px 0 0}
</style>'''


def html():
    opts = "".join(f'<option value="{k}">{t}</option>' for k, t in MARK_KINDS)
    return (
        '<div class="lf-grid">'
        '<div class="lf-card rv" id="lf-marks"><h3>Something changed</h3><p class="s">A new medicine, a move, a job, a loss: mark the day, and the journal shows how your moments looked before and after. Optional, and only on this device.</p>'
        f'<div class="lf-row"><select id="lf-k" aria-label="What changed">{opts}</select><input type="date" id="lf-d" aria-label="The day it changed"></div>'
        '<div class="lf-row"><input type="text" id="lf-w" maxlength="60" placeholder="A few words, if you like" aria-label="A few words about it"><button type="button" class="lf-btn go" id="lf-add">Mark it</button></div>'
        '<p class="lf-msg" id="lf-m" role="status"></p><ul class="lf-list" id="lf-list"></ul>'
        '<p class="lf-lim">Before and after is not cause and effect: other things change around a change, and weeks of ordinary ups and downs fit inside any two weeks. It needs at least four check-ins on each side. Never start, stop or change a medicine because of this page: that is a conversation with your doctor or pharmacist.</p></div>'
        '<div class="lf-card rv" id="lf-read"><h3>Read my notes</h3><p class="s">A word list in English, Romanian and Spanish reads your older notes and offers topics you did not tag, and shows the words and names that keep coming back. Nothing is added until you tap, and every change can be undone. It does not understand sentences, and it never guesses a mood.</p>'
        '<div id="lf-rb"></div><p class="lf-msg" id="lf-rm" role="status"></p></div></div>')


JS = r'''<script>(function(){
var T=window.TMM,$=function(i){return document.getElementById(i)};if(!T||!$("lf-marks"))return;var S=T.store,esc=T.esc;
var KINDS=__KINDS__,KN={};KINDS.forEach(function(k){KN[k[0]]=k[1]});
var DAY=864e5;
function dstr(t){var d=new Date(t);return d.getFullYear()+"-"+("0"+(d.getMonth()+1)).slice(-2)+"-"+("0"+d.getDate()).slice(-2)}
function fmt(t){return new Date(t).toLocaleDateString(undefined,{day:"numeric",month:"short",year:"numeric"})}
$("lf-d").value=dstr(Date.now());$("lf-d").max=dstr(Date.now());
/* mean pleasantness of check-ins in a window; needs at least 4 on each side to say anything */
function side(a,b){var l=S.all().filter(function(x){return x.v!=null&&x.t>=a&&x.t<b});if(!l.length)return{n:0};var m=l.reduce(function(s,x){return s+x.v},0)/l.length;return{n:l.length,m:m}}
function look(m){var W=14*DAY,b=side(m.t-W,m.t),a=side(m.t,m.t+W);
 if(m.t+7*DAY>Date.now()&&a.n<4)return'<p>It is still early: after this day, check in a few more times and this fills in.</p>';
 if(b.n<4||a.n<4)return'<p>Not enough check-ins yet to compare: '+b.n+' in the two weeks before, '+a.n+' in the two weeks after. Four on each side are needed.</p>';
 var d=a.m-b.m,words=Math.abs(d)<.1?"about the same":d>0?"a little more pleasant":"a little less pleasant";if(Math.abs(d)>=.35)words=d>0?"more pleasant":"less pleasant";
 function sc(x){return Math.round((x+1)/2*100)}
 return'<div class="lf-ba"><div><b>'+sc(b.m)+'</b><span>before · '+b.n+' check-ins</span></div><div><b>'+sc(a.m)+'</b><span>after · '+a.n+' check-ins</span></div></div><p>Your moments were '+words+' in the two weeks after. This says what came with the change, not what caused it.</p>'}
function marks(){var l=S.marks().slice().sort(function(a,b){return b.t-a.t}),box=$("lf-list");
 box.innerHTML=l.length?l.map(function(m){return'<li class="lf-it"><b>'+esc(KN[m.k]||"A change")+'</b><small>'+fmt(m.t)+(m.w?" · "+esc(m.w):"")+'</small>'+look(m)+'<button type="button" class="lf-x" data-dm="'+m.id+'">Delete this mark</button></li>'}).join(""):"";
 box.querySelectorAll("[data-dm]").forEach(function(b){b.addEventListener("click",function(){if(b.dataset.sure!=="1"){b.dataset.sure="1";b.textContent="Tap again to delete";return}S.removeMark(b.dataset.dm);marks()})})}
$("lf-add").addEventListener("click",function(){var p=String($("lf-d").value||"").split("-");if(p.length<3){$("lf-m").textContent="Pick the day it changed.";return}
 var t=new Date(+p[0],+p[1]-1,+p[2],12,0,0).getTime();if(!(t>0)||t>Date.now()+DAY){$("lf-m").textContent="That day is in the future.";return}
 var m=S.addMark({k:$("lf-k").value,w:$("lf-w").value.trim(),t:t});$("lf-m").textContent=m?"Marked. It also shows in your entries.":"This browser is not keeping data, so it could not be saved.";if(m)$("lf-w").value="";marks()});
document.addEventListener("tmm-change",function(){clearTimeout(marks.t);marks.t=setTimeout(function(){marks();reader()},60)});
marks();
/* ---------- the notes reader ---------- */
var undo=null;
function reader(){var box=$("lf-rb");if(!box)return;
 var notes=S.all().filter(function(x){return x.note&&x.note.length>3});
 if(!notes.length){box.innerHTML='<p class="lf-lim">No notes yet. When you write a note in a check-in, this page reads it and offers topics and words here.</p>';return}
 if(!window.TMM_READ){box.innerHTML='<p class="lf-lim">Reading…</p>';T.reader(reader);return}
 var R=window.TMM_READ,top={},wc={},nc={},wi={},ni={};
 notes.forEach(function(x){var tg=x.tags||[];R.topics(x.note).forEach(function(id){if(tg.indexOf(id)<0&&T.tag[id])(top[id]=top[id]||[]).push(x.id)});
  var own=x.ct||[];R.words(x.note).forEach(function(w){if(own.indexOf(w)<0){wc[w]=(wc[w]||0)+1;(wi[w]=wi[w]||[]).push(x.id)}});R.names(x.note).forEach(function(w){if(own.indexOf(w)<0){nc[w]=(nc[w]||0)+1;(ni[w]=ni[w]||[]).push(x.id)}})});
 var h="",tk=Object.keys(top).sort(function(a,b){return top[b].length-top[a].length}),
  wk=Object.keys(wc).filter(function(w){return wc[w]>=3}).sort(function(a,b){return wc[b]-wc[a]}).slice(0,10),
  nk=Object.keys(nc).filter(function(w){return nc[w]>=2&&wk.indexOf(w)<0}).sort(function(a,b){return nc[b]-nc[a]}).slice(0,8);
 if(tk.length)h+='<p class="lf-h">Topics in notes you did not tag</p><div class="lf-chips">'+tk.map(function(id){return'<button type="button" class="lf-chip" data-ta="'+id+'">'+esc(T.tag[id].n)+'<i>'+top[id].length+' note'+(top[id].length===1?"":"s")+' · tag them</i></button>'}).join("")+'</div>';
 if(wk.length)h+='<p class="lf-h">Words that keep coming back</p><div class="lf-chips">'+wk.map(function(w){return'<button type="button" class="lf-chip" data-wa="'+esc(w)+'">'+esc(T.cap(w))+'<i>'+wc[w]+' notes · make it my tag</i></button>'}).join("")+'</div>';
 if(nk.length)h+='<p class="lf-h">Names and places</p><div class="lf-chips">'+nk.map(function(w){return'<button type="button" class="lf-chip" data-na="'+esc(w)+'">'+esc(T.cap(w))+'<i>'+nc[w]+' notes · make it my tag</i></button>'}).join("")+'</div><p class="lf-lim">A name becomes a tag only if you tap it. It stays on this device.</p>';
 if(!h)h='<p class="lf-lim">Nothing to suggest right now: your notes are tagged, and no word comes back often enough yet.</p>';
 if(undo)h+='<p style="margin:14px 0 0"><button type="button" class="lf-btn ghost" id="lf-undo">Undo the last change</button></p>';
 box.innerHTML=h;
 function apply(ids,add,field){undo=ids.map(function(id){var e=S.all().filter(function(x){return x.id===id})[0]||{};return{id:id,tags:(e.tags||[]).slice(),ct:(e.ct||[]).slice()}});
  ids.forEach(function(id){var e=S.all().filter(function(x){return x.id===id})[0];if(!e)return;var cur=(e[field]||[]).slice();if(cur.indexOf(add)<0)cur.push(add);var p={};p[field]=cur.slice(0,field==="ct"?4:30);S.update(id,p)});
  $("lf-rm").textContent="Added to "+ids.length+" note"+(ids.length===1?"":"s")+".";reader()}
 box.querySelectorAll("[data-ta]").forEach(function(b){b.addEventListener("click",function(){var id=b.dataset.ta;apply(top[id],id,"tags")})});
 box.querySelectorAll("[data-wa]").forEach(function(b){b.addEventListener("click",function(){var w=b.dataset.wa;apply(wi[w],w,"ct")})});
 box.querySelectorAll("[data-na]").forEach(function(b){b.addEventListener("click",function(){var w=b.dataset.na;apply(ni[w],w,"ct")})});
 var u=$("lf-undo");if(u)u.addEventListener("click",function(){var l=undo;undo=null;l.forEach(function(o){S.update(o.id,{tags:o.tags,ct:o.ct.length?o.ct:null})});$("lf-rm").textContent="Undone.";reader()})}
reader();
})();</script>'''.replace("__KINDS__", str(MARK_KINDS).replace("(", "[").replace(")", "]").replace("'", '"'))
