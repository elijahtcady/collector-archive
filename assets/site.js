const toggle = document.querySelector('.toggle');
const menu = document.querySelector('#main-nav');
toggle.addEventListener('click', () => {const open=menu.classList.toggle('open');toggle.setAttribute('aria-expanded', String(open));});
document.addEventListener('keydown', event => {
  if(event.key !== 'Escape') return;
  const drop=document.querySelector('details.drop[open]');
  if(drop){drop.open=false;drop.querySelector('summary').focus();}
  else if(menu.classList.contains('open')){toggle.click();toggle.focus();}
});
const form = document.querySelector('#inquiry');
if(form) form.addEventListener('submit',event=>{
  event.preventDefault();
  const message=form.elements.message.value.trim();
  if(!message){form.elements.message.focus();return;}
  const url=URL.createObjectURL(new Blob([form.elements.topic.value+'\n\n'+message],{type:'text/plain;charset=utf-8'}));
  const link=document.createElement('a');link.href=url;link.download='collector-inquiry.txt';link.click();
  setTimeout(()=>URL.revokeObjectURL(url),1000);
  form.querySelector('output').textContent='Draft saved to your device.';
});
