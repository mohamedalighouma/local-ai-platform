'use strict';
const {catalog,order}=require('./compile.cjs');
const esc=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const steps={awaiting:'بانتظار اكتمال النسخة الإنجليزية',integrity:'فحص ملفات الموسم الإنجليزي',voices:'توليد أصوات الشخصيات',timing:'مزامنة حركات الفم',subtitles:'إعداد النص العربي',audio:'مزج الصوت',bundle:'إعداد المشغّل',quiz:'اختبار الأسئلة',render:'تحريك المشاهد',assembly:'تجميع الحلقة',verify:'فحص الحلقة كاملة',verified:'تم التحقق',halted:'توقّف الإنتاج',waiting:'انتظار الموارد',models:'تجهيز الأصوات',complete:'اكتمل الموسم',prepare:'تجهيز المشاهد',check:'التحقق من الملفات'};
module.exports=function panel(q){
 const count=q.completed.length;
 let cards=order.map(id=>{
  let ready=q.completed.includes(id),d='Module-'+id,rel=d+'/'+d+'-AR';
  let links=ready?'<nav><a href="'+d+'/player.html">شاهد وأجب</a><a href="'+rel+'.mp4">MP4</a><a href="'+rel+'.ar.srt">النص العربي</a><a href="'+d+'/Review.jpg">المشاهد</a><a href="'+d+'/QA-PASS.json">QA</a></nav>':'';
  return '<article><b>'+id+'</b><section><strong>'+esc(catalog[id].episode)+'</strong><p dir="ltr">'+esc(catalog[id].subject)+'</p>'+links+'</section><small>'+(ready?'✓ 30:00':id===q.id?esc(steps[q.stage]||q.stage):'في الانتظار')+'</small></article>';
 }).join('');
 let refresh=q.stage==='complete'||q.stage==='halted'?'':'<meta http-equiv="refresh" content="45">';
 return '<!doctype html><html dir="rtl" lang="ar"><meta charset="utf-8">'+refresh+'<meta name="viewport" content="width=device-width,initial-scale=1"><title>مغامرات Kubernetes · الموسم العربي</title><style>body{background:#071529;color:#ecf8ff;font:17px/1.6 "Segoe UI",Tahoma,sans-serif;max-width:950px;margin:36px auto;padding:0 20px}a,b{color:#74efda}article{display:flex;gap:22px;border-top:1px solid #224760;padding:17px 0;align-items:flex-start}section{flex:1}strong,b{font-size:21px}p{margin:0;text-align:right;font-size:15px;color:#b7c8da}span,small,nav a:first-child{color:#ffd583}nav{display:flex;gap:18px;flex-wrap:wrap;margin-top:8px}article small{max-width:25%}progress{width:100%;accent-color:#58d4bd}header{background:#112b43;padding:18px;border-radius:16px;margin:20px auto}</style><a href="../Season-01/Watch.html">English · الموسم الإنجليزي</a><h1>مغامرات Kubernetes</h1><p>من إبداع Mohamed Ali Ghouma · أصوات مولّدة بالذكاء الاصطناعي · شارة البداية بالإنجليزية</p><header><span>'+esc(steps[q.stage]||q.stage)+'</span> · '+count+' من 15 حلقة عربية اجتازت الفحص<progress value="'+count+'" max="15"></progress><p dir="ltr">'+esc(q.message)+'</p><p dir="ltr">'+esc(new Date(q.when).toLocaleString('en-GB',{timeZone:'Europe/Paris'}))+' · Paris</p></header>'+cards+'</html>';
};
