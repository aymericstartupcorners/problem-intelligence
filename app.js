// ===== STATE =====
var allIdeas = [];
var filteredIdeas = [];
var charts = {};
var likedIdeas = new Set(JSON.parse(localStorage.getItem('likedIdeas') || '[]'));
var dislikedIdeas = new Set(JSON.parse(localStorage.getItem('dislikedIdeas') || '[]'));
var currentPage = 1;
var itemsPerPage = 9;
var currentTab = 'all';
var compareMode = false;
var compareSet = new Set();
var hoverTimer = null;

var INDUSTRY_COLORS = {
    'FinTech':'#2563eb','Fintech':'#2563eb','Health':'#059669','Healthcare':'#059669','HealthTech':'#059669',
    'Education':'#7c3aed','EdTech':'#7c3aed','E-commerce':'#db2777','Ecommerce':'#db2777','SaaS':'#0891b2',
    'Food':'#d97706','Food & Beverage':'#d97706','FoodTech':'#d97706','Real Estate':'#65a30d','PropTech':'#65a30d',
    'Logistics':'#6366f1','Travel':'#0d9488','Legal':'#7c3aed','Agriculture':'#65a30d'
};

function getIndustryColor(industry) {
    for (var key in INDUSTRY_COLORS) { if (industry && industry.toLowerCase().includes(key.toLowerCase())) return INDUSTRY_COLORS[key]; }
    return '#e8552e';
}

async function fetchBusinessIdeas() {
    try { var r = await fetch('tables/business_ideas?limit=100'); var j = await r.json(); return j.data || []; }
    catch(e) { console.error('Error:', e); return []; }
}

async function init() {
    showLoading(true);
    allIdeas = await fetchBusinessIdeas();
    filteredIdeas = allIdeas.slice();
    updateStatistics(); populateFilters(); displayIdeas(filteredIdeas);
    initializeCharts(); setupEventListeners(); setupScrollReveal();
    showLoading(false); updateShortlistCount();
}

function updateStatistics() {
    var countries = new Set(allIdeas.map(function(i){return i.country}));
    var industries = new Set(allIdeas.map(function(i){return i.industry}));
    animateCounter('totalIdeas', allIdeas.length);
    animateCounter('totalCountries', countries.size);
    animateCounter('totalIndustries', industries.size);
}

function animateCounter(id, target) {
    var el = document.getElementById(id); if(!el) return;
    var dur=900, steps=40, inc=target/steps, cur=0;
    var t = setInterval(function(){ cur+=inc; if(cur>=target){el.textContent=target;clearInterval(t);}else el.textContent=Math.floor(cur); }, dur/steps);
}

function populateFilters() {
    var regions = Array.from(new Set(allIdeas.map(function(i){return i.region}))).sort();
    var industries = Array.from(new Set(allIdeas.map(function(i){return i.industry}))).sort();
    var rF = document.getElementById('regionFilter');
    regions.forEach(function(r){var o=document.createElement('option');o.value=r;o.textContent=r;rF.appendChild(o);});
    var iF = document.getElementById('industryFilter');
    industries.forEach(function(i){var o=document.createElement('option');o.value=i;o.textContent=i;iF.appendChild(o);});
}

function getFilteredIdeas() {
    var search = document.getElementById('searchInput').value.toLowerCase();
    var region = document.getElementById('regionFilter').value;
    var industry = document.getElementById('industryFilter').value;
    var cost = document.getElementById('costFilter').value;
    var noCode = document.getElementById('noCodeFilter').value;
    var ideas = allIdeas.filter(function(idea){
        var s = !search || idea.title.toLowerCase().includes(search) || idea.problem.toLowerCase().includes(search) || idea.country.toLowerCase().includes(search) || idea.description.toLowerCase().includes(search);
        var r = !region || idea.region===region;
        var i = !industry || idea.industry===industry;
        var c = !cost || idea.estimated_cost <= parseInt(cost);
        var n = !noCode || (noCode==='true' && idea.no_code_feasible) || (noCode==='false' && !idea.no_code_feasible);
        return s && r && i && c && n;
    });
    if (currentTab==='shortlist') ideas = ideas.filter(function(i){return likedIdeas.has(i.id);});
    return ideas;
}

function applySorting(ideas) {
    var sort = document.getElementById('sortSelect').value;
    var sorted = ideas.slice();
    switch(sort){
        case 'tam-desc': sorted.sort(function(a,b){return (b.tam_value||0)-(a.tam_value||0);}); break;
        case 'tam-asc': sorted.sort(function(a,b){return (a.tam_value||0)-(b.tam_value||0);}); break;
        case 'confidence-desc': sorted.sort(function(a,b){return b.confidence_score-a.confidence_score;}); break;
        case 'confidence-asc': sorted.sort(function(a,b){return a.confidence_score-b.confidence_score;}); break;
        case 'cost-asc': sorted.sort(function(a,b){return a.estimated_cost-b.estimated_cost;}); break;
        case 'cost-desc': sorted.sort(function(a,b){return b.estimated_cost-a.estimated_cost;}); break;
        case 'mentions-desc': sorted.sort(function(a,b){return (b.mention_count||0)-(a.mention_count||0);}); break;
    }
    return sorted;
}

function applyFilters(){ currentPage=1; filteredIdeas=applySorting(getFilteredIdeas()); displayIdeas(filteredIdeas); }

function resetFilters(){
    document.getElementById('searchInput').value='';
    document.getElementById('regionFilter').value='';
    document.getElementById('industryFilter').value='';
    document.getElementById('costFilter').value='';
    document.getElementById('noCodeFilter').value='';
    document.getElementById('sortSelect').value='default';
    currentPage=1; filteredIdeas=allIdeas.slice();
    if(currentTab==='shortlist') filteredIdeas=filteredIdeas.filter(function(i){return likedIdeas.has(i.id);});
    displayIdeas(filteredIdeas);
}

function displayIdeas(ideas){
    var grid=document.getElementById('ideasGrid'), noResults=document.getElementById('noResults'), countEl=document.getElementById('resultsCount');
    countEl.textContent=ideas.length+' result'+(ideas.length!==1?'s':'');
    if(ideas.length===0){grid.innerHTML='';noResults.style.display='block';hidePagination();return;}
    noResults.style.display='none';
    var totalPages=Math.ceil(ideas.length/itemsPerPage), start=(currentPage-1)*itemsPerPage;
    var page=ideas.slice(start,start+itemsPerPage);
    grid.innerHTML=page.map(function(idea,idx){return createIdeaCard(idea,idx);}).join('');
    updatePaginationControls(totalPages,ideas.length);
    grid.querySelectorAll('.action-btn').forEach(function(btn){btn.addEventListener('click',function(e){e.stopPropagation();handleLikeDislike(btn.dataset.action,btn.dataset.id,btn);});});
    grid.querySelectorAll('[data-card-click]').forEach(function(el){el.addEventListener('click',function(){if(compareMode){toggleCompare(el.dataset.cardClick);return;}var idea=allIdeas.find(function(i){return i.id===el.dataset.cardClick;});if(idea)openModal(idea);});});
    grid.querySelectorAll('.card-share').forEach(function(btn){btn.addEventListener('click',function(e){e.stopPropagation();shareIdea(btn.dataset.id);});});
    grid.querySelectorAll('.compare-check').forEach(function(el){el.addEventListener('click',function(e){e.stopPropagation();if(compareMode)toggleCompare(el.dataset.id);});});
    if(window.innerWidth>900)setupHoverPreviews();
    requestAnimationFrame(function(){grid.querySelectorAll('.idea-card').forEach(function(card,i){setTimeout(function(){card.classList.add('revealed');},i*60);});});
}

function updatePaginationControls(totalPages,totalItems){
    var pc=document.getElementById('paginationControls');
    if(totalPages<=1){pc.style.display='none';return;}
    pc.style.display='flex';
    var s=((currentPage-1)*itemsPerPage)+1, e=Math.min(currentPage*itemsPerPage,totalItems);
    pc.innerHTML='<button class="pg-btn" id="prevPage" '+(currentPage===1?'disabled':'')+'><i class="fas fa-chevron-left"></i> Prev</button><div class="pg-info"><span class="page">Page '+currentPage+' / '+totalPages+'</span><span class="items">'+s+'–'+e+' of '+totalItems+'</span></div><button class="pg-btn" id="nextPage" '+(currentPage===totalPages?'disabled':'')+'> Next <i class="fas fa-chevron-right"></i></button>';
    document.getElementById('prevPage').addEventListener('click',function(){if(currentPage>1){currentPage--;displayIdeas(filteredIdeas);scrollToResults();}});
    document.getElementById('nextPage').addEventListener('click',function(){if(currentPage<totalPages){currentPage++;displayIdeas(filteredIdeas);scrollToResults();}});
}

function hidePagination(){var pc=document.getElementById('paginationControls');if(pc)pc.style.display='none';}
function scrollToResults(){document.querySelector('.results-section').scrollIntoView({behavior:'smooth',block:'start'});}

function createIdeaCard(idea,idx){
    var tam=idea.tam_value?'$'+(idea.tam_value/1000000).toFixed(0)+'M':'TBD';
    var isLiked=likedIdeas.has(idea.id), isDisliked=dislikedIdeas.has(idea.id), isCompared=compareSet.has(idea.id);
    var color=getIndustryColor(idea.industry);
    var circ=2*Math.PI*15, offset=circ-(idea.confidence_score/100)*circ;
    var tags=idea.tags.slice(0,3).map(function(t){return '<span class="card-tag">'+t+'</span>';}).join('');
    return '<div class="idea-card '+(isCompared?'compare-selected':'')+'" data-idea-id="'+idea.id+'" style="--accent-color:'+color+'"><div class="industry-accent"></div><div class="compare-check" data-id="'+idea.id+'"><i class="fas fa-check"></i></div><div class="card-body" data-card-click="'+idea.id+'"><div class="card-meta"><span class="card-location"><i class="fas fa-map-marker-alt"></i> '+idea.country+'</span><span class="card-tam">'+tam+' TAM</span></div><h3 class="card-title">'+idea.title+'</h3><div class="card-ai"><div class="card-ai-label"><i class="fas fa-sparkles"></i> AI Summary</div><p class="card-ai-text">'+(idea.ai_summary||'AI analysis in progress…')+'</p></div><div class="card-tags">'+tags+'</div><div class="card-footer"><div class="confidence-ring"><svg width="38" height="38" viewBox="0 0 38 38"><circle class="confidence-ring-bg" cx="19" cy="19" r="15"/><circle class="confidence-ring-fill" cx="19" cy="19" r="15" stroke-dasharray="'+circ+'" stroke-dashoffset="'+offset+'" style="stroke:'+color+'"/></svg><span class="confidence-ring-text">'+idea.confidence_score+'</span></div><div class="card-stats"><span class="card-stat"><i class="fas fa-comments"></i> '+(idea.mention_count||0)+'</span><span class="card-stat"><i class="fas fa-dollar-sign"></i> '+(idea.estimated_cost/1000).toFixed(0)+'k</span></div><button class="card-share" data-id="'+idea.id+'" title="Share"><i class="fas fa-share-alt"></i></button></div></div><div class="card-actions"><button class="action-btn like-btn '+(isLiked?'active':'')+'" data-action="like" data-id="'+idea.id+'"><i class="fas fa-thumbs-up"></i></button><button class="action-btn dislike-btn '+(isDisliked?'active':'')+'" data-action="dislike" data-id="'+idea.id+'"><i class="fas fa-thumbs-down"></i></button></div></div>';
}

function handleLikeDislike(action,ideaId,btn){
    var card=btn.closest('.idea-card');
    if(action==='like'){if(likedIdeas.has(ideaId)){likedIdeas.delete(ideaId);btn.classList.remove('active');}else{likedIdeas.add(ideaId);dislikedIdeas.delete(ideaId);btn.classList.add('active');var db=card.querySelector('.dislike-btn');if(db)db.classList.remove('active');showToast('Added to shortlist');}}
    else{if(dislikedIdeas.has(ideaId)){dislikedIdeas.delete(ideaId);btn.classList.remove('active');}else{dislikedIdeas.add(ideaId);likedIdeas.delete(ideaId);btn.classList.add('active');var lb=card.querySelector('.like-btn');if(lb)lb.classList.remove('active');}}
    localStorage.setItem('likedIdeas',JSON.stringify(Array.from(likedIdeas)));
    localStorage.setItem('dislikedIdeas',JSON.stringify(Array.from(dislikedIdeas)));
    updateShortlistCount(); if(currentTab==='shortlist')applyFilters();
}
function updateShortlistCount(){var el=document.getElementById('shortlistCount');if(el)el.textContent=likedIdeas.size;}
function switchTab(tab){currentTab=tab;document.querySelectorAll('.view-tab').forEach(function(t){t.classList.toggle('active',t.dataset.tab===tab);});currentPage=1;applyFilters();}

function toggleCompareMode(){compareMode=!compareMode;document.getElementById('compareToggle').classList.toggle('active',compareMode);document.getElementById('ideasGrid').classList.toggle('compare-mode',compareMode);if(!compareMode){compareSet.clear();updateCompareUI();displayIdeas(filteredIdeas);}}
function toggleCompare(ideaId){if(!compareMode)return;if(compareSet.has(ideaId))compareSet.delete(ideaId);else if(compareSet.size<3)compareSet.add(ideaId);else{showToast('Max 3 items');return;}updateCompareUI();document.querySelectorAll('.idea-card').forEach(function(c){c.classList.toggle('compare-selected',compareSet.has(c.dataset.ideaId));});}
function updateCompareUI(){document.getElementById('compareCount').textContent=compareSet.size;document.getElementById('compareGo').classList.toggle('visible',compareSet.size>=2);}

function openComparison(){
    if(compareSet.size<2)return;
    var ideas=Array.from(compareSet).map(function(id){return allIdeas.find(function(i){return i.id===id;});}).filter(Boolean);
    var cols=ideas.length, body=document.getElementById('compareBody');
    var rows=[{l:'Country',k:function(i){return i.country+' ('+i.region+')';}},{l:'Industry',k:function(i){return i.industry;}},{l:'TAM',k:function(i){return i.tam_value?'$'+(i.tam_value/1000000).toFixed(0)+'M':'TBD';}},{l:'Validation',k:function(i){return i.confidence_score+'%';}},{l:'Mentions',k:function(i){return ''+(i.mention_count||0);}},{l:'MVP Cost',k:function(i){return '$'+i.estimated_cost.toLocaleString();}},{l:'Build Time',k:function(i){return i.development_time;}},{l:'Team',k:function(i){return i.team_size+' people';}},{l:'No-Code',k:function(i){return i.no_code_feasible?'Yes ✅':'No ❌';}},{l:'Complexity',k:function(i){return (i.technical_complexity||5)+'/10';}}];
    var html='<div class="compare-grid cols-'+cols+'"><div class="compare-cell label header"></div>';
    ideas.forEach(function(i){html+='<div class="compare-cell header">'+i.title+'</div>';});
    rows.forEach(function(row){html+='<div class="compare-cell label">'+row.l+'</div>';ideas.forEach(function(i){html+='<div class="compare-cell">'+row.k(i)+'</div>';});});
    html+='</div>'; body.innerHTML=html;
    document.getElementById('compareModal').classList.add('active');document.body.style.overflow='hidden';
}
function closeComparison(){document.getElementById('compareModal').classList.remove('active');document.body.style.overflow='auto';}

function shareIdea(ideaId){
    var idea=allIdeas.find(function(i){return i.id===ideaId;});if(!idea)return;
    var text=idea.title+' — '+(idea.ai_summary||idea.problem).substring(0,100)+'...';
    if(navigator.share){navigator.share({title:'Problem Intelligence: '+idea.title,text:text,url:window.location.href}).catch(function(){});}
    else if(navigator.clipboard){navigator.clipboard.writeText(idea.title+'\n'+(idea.ai_summary||idea.problem)+'\n\nTAM: '+(idea.tam_value?'$'+(idea.tam_value/1000000).toFixed(0)+'M':'TBD')+' | Validation: '+idea.confidence_score+'%');showToast('Copied to clipboard!');}
}

function showToast(msg){var t=document.getElementById('toast');document.getElementById('toastMsg').textContent=msg;t.classList.add('show');setTimeout(function(){t.classList.remove('show');},2500);}

function setupHoverPreviews(){
    var preview=document.getElementById('hoverPreview');
    document.querySelectorAll('[data-card-click]').forEach(function(el){
        el.addEventListener('mouseenter',function(){if(compareMode)return;hoverTimer=setTimeout(function(){var idea=allIdeas.find(function(i){return i.id===el.dataset.cardClick;});if(!idea)return;document.getElementById('hpTitle').textContent=idea.title;document.getElementById('hpText').textContent=(idea.ai_summary||idea.problem).substring(0,150)+'...';document.getElementById('hpMeta').textContent=(idea.tam_value?'$'+(idea.tam_value/1000000).toFixed(0)+'M TAM':'')+' · '+idea.confidence_score+'% validated';var rect=el.getBoundingClientRect();preview.style.left=Math.min(rect.left,window.innerWidth-320)+'px';preview.style.top=(rect.top<200?(rect.bottom+10):(rect.top-10-preview.offsetHeight))+'px';preview.classList.add('visible');},600);});
        el.addEventListener('mouseleave',function(){clearTimeout(hoverTimer);preview.classList.remove('visible');});
    });
}

function setupScrollReveal(){
    if(!('IntersectionObserver' in window))return;
    var observer=new IntersectionObserver(function(entries){entries.forEach(function(e){if(e.isIntersecting){e.target.classList.add('revealed');observer.unobserve(e.target);}});},{threshold:0.08,rootMargin:'0px 0px -40px 0px'});
    var grid=document.getElementById('ideasGrid');
    new MutationObserver(function(){grid.querySelectorAll('.idea-card:not(.revealed)').forEach(function(c){observer.observe(c);});}).observe(grid,{childList:true});
}

function openModal(idea){document.getElementById('modalBody').innerHTML=createModalContent(idea);document.getElementById('ideaModal').classList.add('active');document.body.style.overflow='hidden';}
function closeModal(){document.getElementById('ideaModal').classList.remove('active');document.body.style.overflow='auto';}

function createModalContent(idea){
    var ev=idea.evidence_snippets||[], wtp=idea.willingness_to_pay||[];
    var tamV=idea.tam_value?'$'+(idea.tam_value/1000000).toFixed(0)+'M':'Not calculated';
    var h='<div class="modal-header"><h2 class="modal-title">'+idea.title+'</h2><div class="modal-subtitle"><i class="fas fa-map-marker-alt"></i> '+idea.country+' ('+idea.region+') · '+idea.industry+'</div><div class="modal-badges"><span class="modal-badge confidence"><i class="fas fa-shield-alt"></i> '+idea.confidence_score+'% Validated</span><span class="modal-badge mentions"><i class="fas fa-comments"></i> '+(idea.mention_count||0)+' Mentions</span><span class="modal-badge frequency"><i class="fas fa-chart-line"></i> '+(idea.problem_frequency||'Regular')+'</span></div></div>';
    if(idea.ai_summary) h+='<div class="modal-section ai-summary-section"><h3 class="modal-section-title"><i class="fas fa-sparkles"></i> AI Executive Summary</h3><div class="modal-ai-summary">'+idea.ai_summary+'</div></div>';
    h+='<div class="modal-section"><h3 class="modal-section-title"><i class="fas fa-exclamation-triangle"></i> Problem Statement</h3><p>'+idea.problem+'</p><div class="data-source-note"><i class="fas fa-database"></i> <strong>Sources:</strong> '+idea.data_source+'</div></div>';
    if(ev.length>0){h+='<div class="modal-section evidence-section"><h3 class="modal-section-title"><i class="fas fa-quote-left"></i> Evidence Snippets</h3><div class="evidence-list">';ev.forEach(function(s){h+='<div class="evidence-item"><i class="fas fa-user-circle"></i><p>"'+s+'"</p></div>';});h+='</div></div>';}
    h+='<div class="modal-section"><h3 class="modal-section-title"><i class="fas fa-chart-pie"></i> TAM Analysis</h3><div class="tam-highlight"><div class="tam-value">'+tamV+'</div><div class="tam-label">Rough TAM Calculation</div></div><p class="tam-description">'+(idea.tam_analysis||'Market analysis pending.')+'</p></div>';
    if(wtp.length>0){h+='<div class="modal-section"><h3 class="modal-section-title"><i class="fas fa-hand-holding-usd"></i> Willingness-to-Pay</h3><div class="wtp-signals">';wtp.forEach(function(s){h+='<div class="wtp-item"><i class="fas fa-check-circle"></i><p>'+s+'</p></div>';});h+='</div>';if(idea.price_point)h+='<div class="price-point-box"><i class="fas fa-tag"></i> <strong>Price Point:</strong> '+idea.price_point+'</div>';h+='</div>';}
    h+='<div class="modal-section"><h3 class="modal-section-title"><i class="fas fa-rocket"></i> MVP Feasibility</h3><div class="feasibility-score"><div class="complexity-bar"><div class="complexity-label">Technical Complexity</div><div class="complexity-meter"><div class="complexity-fill" style="width:'+((idea.technical_complexity||5)*10)+'%"></div></div><div class="complexity-value">'+(idea.technical_complexity||5)+'/10</div></div></div><p class="feasibility-description">'+(idea.mvp_feasibility||'Pending.')+'</p><div class="feasibility-meta"><div class="feasibility-item"><i class="fas fa-clock"></i> <strong>Build:</strong> '+idea.development_time+'</div><div class="feasibility-item"><i class="fas fa-users"></i> <strong>Team:</strong> '+idea.team_size+'</div><div class="feasibility-item"><i class="fas fa-code"></i> <strong>No-Code:</strong> '+(idea.no_code_feasible?'Yes ✅':'No ❌')+'</div></div></div>';
    h+='<div class="modal-section"><h3 class="modal-section-title"><i class="fas fa-lightbulb"></i> Solution</h3><p>'+idea.description+'</p></div>';
    h+='<div class="modal-section"><h3 class="modal-section-title"><i class="fas fa-code"></i> Tech Stack</h3><ul class="tech-list">';idea.tech_stack.forEach(function(t){h+='<li class="tech-item">'+t+'</li>';});h+='</ul></div>';
    h+='<div class="modal-section"><h3 class="modal-section-title"><i class="fas fa-robot"></i> AI Tools</h3><ul>';idea.ai_tools.forEach(function(t){h+='<li>'+t+'</li>';});h+='</ul></div>';
    h+='<div class="modal-section"><h3 class="modal-section-title"><i class="fas fa-chart-bar"></i> Business Metrics</h3><div class="details-grid"><div class="detail-item"><div class="detail-label">MVP Cost</div><div class="detail-value">$'+idea.estimated_cost.toLocaleString()+'</div></div><div class="detail-item"><div class="detail-label">TAM</div><div class="detail-value">'+tamV+'</div></div><div class="detail-item"><div class="detail-label">Market Size</div><div class="detail-value">'+idea.market_size+'</div></div><div class="detail-item"><div class="detail-label">Frequency</div><div class="detail-value">'+(idea.problem_frequency||'N/A')+'</div></div><div class="detail-item"><div class="detail-label">Validation</div><div class="detail-value">'+idea.confidence_score+'%</div></div><div class="detail-item"><div class="detail-label">Complexity</div><div class="detail-value">'+(idea.technical_complexity||5)+'/10</div></div></div></div>';
    h+='<div class="modal-section"><h3 class="modal-section-title"><i class="fas fa-tags"></i> Tags</h3><div class="idea-tags">';idea.tags.forEach(function(t){h+='<span class="tag">'+t+'</span>';});h+='</div></div>';
    return h;
}

// ===== CHARTS =====
Chart.defaults.color='#6b6560'; Chart.defaults.borderColor='rgba(26,23,20,0.06)';
var chartColors=['#e8552e','#ff6b35','#ff8c5a','#ffb088','#cc4e22','#ffd4b8'];

function initializeCharts(){createRegionChart();createIndustryChart();createBudgetChart();createNoCodeChart();}

function createRegionChart(){var d={};allIdeas.forEach(function(i){d[i.region]=(d[i.region]||0)+1;});charts.region=new Chart(document.getElementById('regionChart'),{type:'doughnut',data:{labels:Object.keys(d),datasets:[{data:Object.values(d),backgroundColor:chartColors}]},options:{responsive:true,plugins:{legend:{position:'bottom',labels:{padding:16,usePointStyle:true,pointStyle:'circle'}}}}});}
function createIndustryChart(){var d={};allIdeas.forEach(function(i){d[i.industry]=(d[i.industry]||0)+1;});charts.industry=new Chart(document.getElementById('industryChart'),{type:'bar',data:{labels:Object.keys(d),datasets:[{label:'Problems',data:Object.values(d),backgroundColor:'#e8552e',borderRadius:6}]},options:{responsive:true,plugins:{legend:{display:false}},scales:{y:{beginAtZero:true,ticks:{stepSize:1}},x:{ticks:{maxRotation:45}}}}});}
function createBudgetChart(){var r={'Under $35k':allIdeas.filter(function(i){return i.estimated_cost<35000;}).length,'$35k–$45k':allIdeas.filter(function(i){return i.estimated_cost>=35000&&i.estimated_cost<45000;}).length,'$45k–$55k':allIdeas.filter(function(i){return i.estimated_cost>=45000&&i.estimated_cost<55000;}).length,'Over $55k':allIdeas.filter(function(i){return i.estimated_cost>=55000;}).length};charts.budget=new Chart(document.getElementById('budgetChart'),{type:'pie',data:{labels:Object.keys(r),datasets:[{data:Object.values(r),backgroundColor:chartColors.slice(0,4)}]},options:{responsive:true,plugins:{legend:{position:'bottom',labels:{padding:16,usePointStyle:true,pointStyle:'circle'}}}}});}
function createNoCodeChart(){var d={'No-Code Feasible':allIdeas.filter(function(i){return i.no_code_feasible;}).length,'Requires Coding':allIdeas.filter(function(i){return !i.no_code_feasible;}).length};charts.noCode=new Chart(document.getElementById('noCodeChart'),{type:'doughnut',data:{labels:Object.keys(d),datasets:[{data:Object.values(d),backgroundColor:['#e8552e','#d4cfc8']}]},options:{responsive:true,plugins:{legend:{position:'bottom',labels:{padding:16,usePointStyle:true,pointStyle:'circle'}}}}});}

function setupEventListeners(){
    document.getElementById('searchInput').addEventListener('input',applyFilters);
    document.getElementById('regionFilter').addEventListener('change',applyFilters);
    document.getElementById('industryFilter').addEventListener('change',applyFilters);
    document.getElementById('costFilter').addEventListener('change',applyFilters);
    document.getElementById('noCodeFilter').addEventListener('change',applyFilters);
    document.getElementById('resetFilters').addEventListener('click',resetFilters);
    document.getElementById('clearFiltersBtn').addEventListener('click',resetFilters);
    document.getElementById('sortSelect').addEventListener('change',applyFilters);
    document.querySelectorAll('.view-tab').forEach(function(tab){tab.addEventListener('click',function(){switchTab(tab.dataset.tab);});});
    document.getElementById('compareToggle').addEventListener('click',toggleCompareMode);
    document.getElementById('compareGo').addEventListener('click',openComparison);
    document.getElementById('compareClose').addEventListener('click',closeComparison);
    document.getElementById('compareModal').addEventListener('click',function(e){if(e.target.id==='compareModal')closeComparison();});
    document.getElementById('modalClose').addEventListener('click',closeModal);
    document.getElementById('ideaModal').addEventListener('click',function(e){if(e.target.id==='ideaModal')closeModal();});
    document.querySelectorAll('.nav-link,.bottom-nav-item').forEach(function(link){link.addEventListener('click',function(e){e.preventDefault();var href=link.getAttribute('href');var target=document.getElementById(href.substring(1));if(target){target.scrollIntoView({behavior:'smooth'});document.querySelectorAll('.nav-link').forEach(function(l){l.classList.remove('active');});document.querySelectorAll('.bottom-nav-item').forEach(function(l){l.classList.remove('active');});document.querySelectorAll('[href="'+href+'"]').forEach(function(l){l.classList.add('active');});}});});
    document.addEventListener('keydown',function(e){if(e.key==='Escape'){closeModal();closeComparison();}});
}

function showLoading(show){document.getElementById('loadingSpinner').style.display=show?'block':'none';document.getElementById('ideasGrid').style.display=show?'none':'grid';}
document.addEventListener('DOMContentLoaded',init);
