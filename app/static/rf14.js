async function rf14Init(){
 const role=CURRENT_USER.role;
 const navs=[...document.querySelectorAll('.nav')];
 const portal=navs.find(x=>x.dataset.page==='rf14portal');
 const assign=navs.find(x=>x.dataset.page==='rf14assign');
 if(role==='Administrador'){
   assign.hidden=false; assign.addEventListener('click',rf14Assignments);
   $('rf14-form').onsubmit=async e=>{e.preventDefault();try{await api('/api/rf14/assignments',{method:'POST',body:JSON.stringify(Object.fromEntries(new FormData(e.target)))});$('rf14-msg').textContent='Asignación guardada';await rf14Assignments()}catch(err){$('rf14-msg').textContent=err.message}};
   return false;
 }
 if(role==='Tutor') return false;
 navs.forEach(n=>n.hidden=!['rf14portal','account'].includes(n.dataset.page));
 portal.hidden=false;portal.textContent=role==='Directivo'?'Panel institucional':role==='Docente'?'Mis estudiantes':'Mi panel académico';
 // Remove access to old panels even through client-side navigation.
 // Existing DOM stays mounted for legacy scripts; navigation is restricted by showPage.
 portal.addEventListener('click',rf14Load);showPage('rf14portal');await rf14Load();return true;
}
async function rf14Load(){
 const out=$('rf14-result');if(!out)return;
 try{const d=await api('/api/rf14/portal');$('rf14-title').textContent=d.role==='Directivo'?'Indicadores institucionales':d.role==='Docente'?'Mis estudiantes asignados':'Mi información académica';
 const e=escapeHTML;
 if(!d.items.length){out.textContent='No hay información asignada o disponible.';return;}
 if(d.role==='Estudiante'){const s=d.items[0];out.innerHTML=`<h2>${e(s.nombre)}</h2><p>${e(s.id)} · ${e(s.carrera)} · Semestre ${e(s.semestre)}</p><p>Promedio: <strong>${e(s.promedio)}/10</strong> · Asistencia: <strong>${e(s.asistencia)}%</strong></p><h3>Materias reprobadas registradas</h3>${s.materias.length?s.materias.map(m=>`<p>${e(m.nombre)} — ${e(m.nota)}/10</p>`).join(''):'<p>Ninguna registrada.</p>'}<p>Recomendación: revisa tus resultados y consulta al tutor si necesitas apoyo.</p>`;}
 else if(d.role==='Docente'){out.innerHTML=d.items.map(s=>`<div class="note-entry"><strong>${e(s.nombre)} · ${e(s.id)}</strong><p>${e(s.carrera)} · Semestre ${e(s.semestre)} · ${e(s.materia)}</p><p>${s.nota_reprobada===null?'Sin nota reprobada registrada para esta materia':'Nota reprobada: '+e(s.nota_reprobada)+'/10'}</p></div>`).join('');}
 else {out.innerHTML='<p>Distribución de riesgo por reglas, no tasas de retención. Se omiten grupos pequeños para proteger la privacidad.</p>'+d.items.map(s=>`<div class="note-entry"><strong>${e(s.carrera)} · ${e(s.total)} estudiantes</strong><p>${s.riesgos?Object.entries(s.riesgos).map(([k,v])=>e(k)+': '+e(v)).join(' · '):'Desglose reservado por privacidad'}</p></div>`).join('');}
 }catch(err){out.textContent=err.message}
}
async function rf14Assignments(){
 const out=$('rf14-list');try{const d=await api('/api/rf14/assignments');out.replaceChildren();for(const a of [...d.students,...d.teachers]){const line=document.createElement('div');line.className='note-entry';line.textContent=a.username+' · '+a.student_id+(a.materia?' · '+a.materia:'');const b=document.createElement('button');b.className='secondary';b.textContent='Desvincular';b.onclick=async()=>{if(!confirm('¿Retirar esta asignación?'))return;try{await api('/api/rf14/assignments',{method:'DELETE',body:JSON.stringify(a)});await rf14Assignments()}catch(err){$('rf14-msg').textContent=err.message}};line.append(' ',b);out.append(line)}if(!out.children.length)out.textContent='Sin asignaciones.';}catch(err){out.textContent=err.message}
}
