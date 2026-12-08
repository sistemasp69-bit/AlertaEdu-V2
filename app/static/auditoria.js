function auditInit(){
 const admin=CURRENT_USER?.role==='Administrador';
 const nav=document.querySelector('[data-page="auditoria"]');
 if(!nav)return;
 nav.hidden=!admin;
 if(!admin)return;
 let offset=0;
 const load=async()=>{
  const out=$('audit-list');out.textContent='Consultando...';
  try{const d=await api('/api/auditoria/eventos?limit=100&offset='+offset);
   out.replaceChildren();
   for(const a of d.items){const div=document.createElement('div');div.className='note-entry';
    const title=document.createElement('strong');title.textContent=a.actor+' · '+a.role+' · '+a.method+' '+a.route;
    const meta=document.createElement('p');meta.textContent=new Date(a.occurred_at).toLocaleString()+' · '+a.phase+(a.status===null?'':' · HTTP '+a.status);
    div.append(title,meta);out.append(div);}
   if(!d.items.length)out.textContent='Sin eventos en esta página.';
   $('audit-prev').disabled=offset===0;$('audit-next').disabled=d.items.length<100;
   $('audit-page').textContent='Página '+(offset/100+1);
  }catch(err){out.textContent=err.message;}
 };
 nav.addEventListener('click',()=>{offset=0;load()});
 $('audit-refresh').onclick=()=>{offset=0;load()};
 $('audit-prev').onclick=()=>{offset=Math.max(0,offset-100);load()};
 $('audit-next').onclick=()=>{offset+=100;load()};
}
