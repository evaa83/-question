'use strict';
const form=document.querySelector('#login-form'),submit=document.querySelector('#login-submit'),error=document.querySelector('#login-error');
// Relative to this script, so both / and the GitHub Pages /-question/ prefix work.
const siteRoot=new URL('../',document.currentScript.src);
let available=false;
function setAvailable(value){available=value;for(const field of form.querySelectorAll('input'))field.disabled=!value;submit.disabled=!value;submit.textContent=value?'登入':'登入服務尚未開放'}
setAvailable(false);submit.textContent='確認登入服務…';
async function checkService(){try{const r=await fetch(new URL('api/v1/auth/status',siteRoot),{headers:{Accept:'application/json'},cache:'no-store'});if(!r.ok||!r.headers.get('content-type')?.includes('application/json'))throw new Error();const state=await r.json();if(typeof state.authenticated!=='boolean')throw new Error();if(state.authenticated){location.reload();return}setAvailable(true)}catch{setAvailable(false);error.textContent='線上登入服務準備中，暫時無法登入。'}}
document.querySelector('#toggle-password').onclick=()=>{const p=document.querySelector('#password'),b=document.querySelector('#toggle-password'),show=p.type==='password';p.type=show?'text':'password';b.textContent=show?'隱藏':'顯示';b.setAttribute('aria-label',show?'隱藏密碼':'顯示密碼');b.setAttribute('aria-pressed',String(show))};
form.onsubmit=async e=>{e.preventDefault();if(!available)return;submit.disabled=true;submit.textContent='登入中…';error.textContent='';try{const values=Object.fromEntries(new FormData(form));const r=await fetch(new URL('api/v1/auth/login',siteRoot),{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(values)});const data=await r.json();if(!r.ok){error.textContent=data.message||'無法登入，請稍後再試。';document.querySelector('#password').value='';document.querySelector('#code').value='';return}form.reset();location.reload()}catch{error.textContent='暫時無法連線，請稍後再試。'}finally{submit.disabled=!available;submit.textContent=available?'登入':'登入服務尚未開放'}};
checkService();
