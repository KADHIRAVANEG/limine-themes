/* Native configuration drives every browser approximation. */
const $ = (selector, root = document) => root.querySelector(selector);
const state = {themes: [], query: '', filter: 'all', resolution: '1920x1080'};
const simulatorState = {theme: null, selected: 0, isBooted: false};
const heroRotation = {index: 0, timer: null, paused: matchMedia('(prefers-reduced-motion: reduce)').matches};
const escapeHtml = value => String(value).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function parseConfig(text) {
  return Object.fromEntries(text.split('\n').filter(line => /^\w+:/.test(line)).map(line => {
    const colon = line.indexOf(':'); return [line.slice(0, colon).toLowerCase(), line.slice(colon+1).trim()];
  }));
}
function actualPreviewHtml(theme, selected = theme.menu.selected, resolution = '1920x1080', lazy = false) {
  const [width,height] = resolution.split('x').map(Number);
  const c=width<1440?theme.compactConfig:theme.config;
  const margin = Number(c.term_margin), [sx,sy] = c.term_font_scale.split('x').map(Number);
  const cw = (8+Number(c.term_font_spacing))*sx, ch = 16*sy;
  const cols = Math.floor((width-2*margin)/cw), rows = Math.floor((height-2*margin)/ch);
  const capacity = Math.max(1,rows-8), entries = theme.menu.entries;
  const offset = Math.max(0,selected-capacity+1), visible = entries.slice(offset,offset+capacity);
  const maxLen = Math.max(...entries.map(e=>e.length));
  const x = margin+(Math.max(0,Math.floor(cols/2)-Math.ceil((maxLen+5)/2)-2)+3)*cw;
  const y = margin+(Math.floor(rows/2)-Math.floor(Math.min(entries.length,rows-10)/2))*ch;
  const fg = '#'+c.term_foreground, bg = '#'+c.term_background.slice(2), accent = '#'+c.term_palette.split(';')[6];
  const text = (x,y,value,fill=fg,extra='') => `<text x="${x}" y="${y}" fill="${fill}" ${extra}>${escapeHtml(value)}</text>`;
  const entryRows = visible.map((entry,i)=> {
    const index = i+offset, top = y+i*ch;
    return `<g data-entry-index="${index}" style="cursor:pointer">${index===selected?`<rect x="${x}" y="${top}" width="${(entry.length+2)*cw}" height="${ch}" fill="${fg}"/>`:''}${text(x+cw,top+ch*.82,entry,index===selected?bg:fg)}</g>`;
  }).join('');
  return `<div class="actual-screen" style="aspect-ratio:${width}/${height}"><img ${lazy?'loading="lazy"':''} src="./${theme.background}?v=${theme.backgroundSha256.slice(0,12)}" alt=""/><svg viewBox="0 0 ${width} ${height}" aria-hidden="true" xmlns="http://www.w3.org/2000/svg"><rect x="${margin}" y="${margin}" width="${width-2*margin}" height="${height-2*margin}" fill="${bg}" opacity="${1-parseInt(c.term_background.slice(0,2),16)/255}"/><g font-family="monospace" font-size="${ch}" letter-spacing="${cw-ch*.6}">${text((width-c.interface_branding.length*cw)/2,margin+ch*1.82,c.interface_branding,accent)}${text(margin+4*cw,margin+ch*3.82,'ARROWS Select   ENTER Boot   E Edit',accent)}${text(width-margin-17*cw,margin+ch*3.82,'B Blank Entry',accent)}${entryRows}${offset?text(width/2,margin+ch*4.8,'↑↑↑',accent):''}${offset+capacity<entries.length?text(width/2,height-margin-ch*2,'↓↓↓',accent):''}</g></svg></div>`;
}
function renderTags() {
  const tags = ['all',...new Set(state.themes.flatMap(t=>t.tags))];
  const primary=['all','minimal','dark','light','anime','retro','automotive','terminal'];
  const button=tag=>`<button class="tag${tag===state.filter?' active':''}" aria-pressed="${tag===state.filter}" data-tag="${escapeHtml(tag)}">${tag==='all'?'All styles':escapeHtml(tag)}</button>`;
  const extra=tags.filter(tag=>!primary.includes(tag));
  $('#tags').innerHTML=tags.filter(tag=>primary.includes(tag)).map(button).join('')+`<details class="more-styles"${extra.includes(state.filter)?' open':''}><summary>More styles</summary><div>${extra.map(button).join('')}</div></details>`;
}
function renderGrid() {
  const q = state.query.toLowerCase().trim();
  const themes = state.themes.filter(t=>(state.filter==='all'||t.tags.includes(state.filter)) && [t.title,t.tagline,...t.tags].join(' ').toLowerCase().includes(q));
  $('#result-count').textContent = `${themes.length} of ${state.themes.length} themes`;
  $('#theme-grid').innerHTML = themes.length ? themes.map(t=>`<article class="card" data-slug="${t.slug}"><button class="card-preview" aria-label="Preview ${escapeHtml(t.title)} theme">${actualPreviewHtml(t,t.menu.selected,'1920x1080',true)}<span class="card-preview-hint">Open preview</span></button><div class="card-head"><h3>${escapeHtml(t.title)}</h3><span class="engine-label">theme.conf</span></div><div class="card-meta">${t.layoutLabel}</div><p class="card-description">${escapeHtml(t.tagline.split(' Adapted from')[0])}</p><code class="card-command">sudo ./install.sh ${t.slug}</code></article>`).join('') : '<div class="empty-state">No themes match. <button class="btn" id="btn-clear-filters">Clear filters</button></div>';
}
function renderFeaturedTheme() {
  const theme = state.themes[heroRotation.index];
  $('#hero-theme-preview').innerHTML = actualPreviewHtml(theme);
  $('#hero-theme-preview').setAttribute('aria-label',`Open ${theme.title} preview`);
  $('.featured-name').textContent = theme.title;
  $('#featured-description').textContent = theme.tagline.split(' Adapted from')[0];
  $('#featured-position').textContent = `${heroRotation.index+1} / ${state.themes.length}`;
  const nextTheme=state.themes[(heroRotation.index+1)%state.themes.length];
  const next=new Image();next.src=`./${nextTheme.background}?v=${nextTheme.backgroundSha256.slice(0,12)}`;
}
function scheduleHeroRotation() {
  clearInterval(heroRotation.timer); heroRotation.timer = null;
  $('#hero-autoplay-toggle').textContent = heroRotation.paused?'Resume slideshow':'Pause slideshow';
  if (heroRotation.paused || document.hidden || $('#theme-modal').open) return;
  heroRotation.timer = setInterval(()=>{heroRotation.index=(heroRotation.index+1)%state.themes.length;renderFeaturedTheme();},10000);
}
function updateSimulatorScreen() {
  $('#sim-viewport').style.setProperty('--preview-ratio',String(Number(state.resolution.split('x')[0])/Number(state.resolution.split('x')[1])));
  $('#sim-screen-container').innerHTML = actualPreviewHtml(simulatorState.theme,simulatorState.selected,state.resolution);
  const menu=$('#sim-accessible-menu');
  if (menu.children.length!==simulatorState.theme.menu.entries.length) {
    menu.innerHTML=simulatorState.theme.menu.entries.map((entry,index)=>`<button type="button" data-select-entry="${index}">${escapeHtml(entry)}</button>`).join('');
  }
  Array.from(menu.children).forEach((button,index)=>button.setAttribute('aria-pressed',String(index===simulatorState.selected)));
  $('#sim-selection-status').textContent = `Selected: ${simulatorState.theme.menu.entries[simulatorState.selected]}`;
  $('#sim-boot-overlay').hidden = !simulatorState.isBooted;
}
function triggerSimulatorBoot() {
  simulatorState.isBooted = true;
  $('#boot-terminal-entry').textContent = `Simulated boot: ${simulatorState.theme.menu.entries[simulatorState.selected]}. No OS has been started.`;
  $('#sim-boot-overlay').hidden = false;
  $('#btn-reboot-sim').focus();
}
function updatePresetDetails() {
  const theme=simulatorState.theme;
  if (!theme) return;
  const compact=state.resolution==='1024x768';
  $('[data-field=cmd]').textContent=`sudo ./install.sh --resolution ${state.resolution} ${theme.slug}`;
  $('[data-field=config-title]').textContent=compact?'compact.conf':'theme.conf';
  $('[data-field=theme-txt]').textContent=compact?theme.compactConfigText:theme.configText;
}
function openModal(slug) {
  const theme = state.themes.find(t=>t.slug===slug);
  if (!theme) return;
  simulatorState.theme = theme; simulatorState.selected = theme.menu.selected; simulatorState.isBooted = false;
  const modal = $('#theme-modal');
  $('#btn-copy-cmd').textContent='Copy';
  $('[data-field=title]',modal).textContent = theme.title;
  $('[data-field=layout]',modal).textContent = theme.layoutLabel;
  $('[data-field=tagline]',modal).textContent = theme.tagline+' Adapted from grub-themes: native terminal menu replaces positioned widgets and custom GRUB fonts.';
  $('[data-field=cmd]',modal).textContent = `sudo ./install.sh ${theme.slug}`;
  updatePresetDetails();
  const runs = theme.testing.runs;
  $('#theme-evidence').textContent = runs.length ? `${runs.length} native QEMU capture pairs recorded. ${runs.filter(r=>r.visualReview).length} visually reviewed. Menu evidence does not certify an OS boot. See docs/qemu-results.json.` : 'No QEMU evidence recorded yet. Browser rendering is an approximation.';
  $('#theme-attribution').textContent = 'Original artwork: KADHIRAVANEG, owner-confirmed. No separate standard artwork license specified. '+(theme.attribution.adaptation?'Native composition: AI-assisted; original preserved unchanged. ':'')+'Native font: Limine built-in 8×16; license included in each package.';
  $('[data-field=preview]',modal).innerHTML = `<div id="sim-viewport" class="actual-preview-wrap simulator-wrap" tabindex="0" role="region" aria-label="Interactive Limine simulator"><button id="btn-exit-sim" class="sim-exit-fullscreen-btn">Exit fullscreen (Esc)</button><div id="sim-screen-container"></div><div id="sim-accessible-menu" class="sim-entry-controls" role="group" aria-label="Preview boot entries"></div><p class="sr-only" id="sim-selection-status" aria-live="polite"></p><div class="boot-screen-overlay" id="sim-boot-overlay" hidden><div class="boot-terminal"><p id="boot-terminal-entry" role="status"></p><button class="btn" id="btn-reboot-sim">Reset simulation</button></div></div></div>`;
  updateSimulatorScreen();
  if (!modal.open) modal.showModal();
  $('#preview-resolution').value = state.resolution;
  $('#sim-viewport').focus();
  scheduleHeroRotation();
}
async function exitFullscreenSimulator() {
  if (document.fullscreenElement) await document.exitFullscreen().catch(()=>{});
  $('#sim-viewport')?.classList.remove('is-fullscreen-sim');
  document.body.classList.remove('sim-fullscreen-active');
  $('#btn-fullscreen-drive').textContent = 'Fullscreen (F)';
}
async function toggleFullscreenSimulator() {
  const viewport = $('#sim-viewport');
  if (document.fullscreenElement || viewport.classList.contains('is-fullscreen-sim')) return exitFullscreenSimulator();
  try { await viewport.requestFullscreen(); } catch { viewport.classList.add('is-fullscreen-sim'); document.body.classList.add('sim-fullscreen-active'); }
  $('#btn-fullscreen-drive').textContent = 'Exit fullscreen (F)';
  viewport.focus();
}
function wireModal() {
  const modal = $('#theme-modal');
  $('[data-close]',modal).onclick = async()=>{await exitFullscreenSimulator();modal.close();};
  modal.addEventListener('close',()=>{exitFullscreenSimulator();simulatorState.isBooted=false;scheduleHeroRotation();});
  modal.addEventListener('cancel',event=>{
    if (document.fullscreenElement || $('#sim-viewport')?.classList.contains('is-fullscreen-sim')) {event.preventDefault();exitFullscreenSimulator();}
  });
  modal.addEventListener('click',event=>{
    const entry = event.target.closest('[data-entry-index],[data-select-entry]');
    if (entry && !simulatorState.isBooted) {simulatorState.selected=Number(entry.dataset.entryIndex??entry.dataset.selectEntry);updateSimulatorScreen();if(entry.hasAttribute('data-entry-index')) $('#sim-viewport').focus();}
    if (event.target.closest('#btn-exit-sim')) exitFullscreenSimulator();
    if (event.target.closest('#btn-reboot-sim')) {simulatorState.isBooted=false;simulatorState.selected=simulatorState.theme.menu.selected;updateSimulatorScreen();$('#sim-viewport').focus();}
  });
  modal.addEventListener('keydown',event=>{
    if (event.target.id !== 'sim-viewport') return;
    const n = simulatorState.theme.menu.entries.length;
    if (['ArrowDown','ArrowUp','Home','End','Enter','ArrowRight',' ','f','F','Escape'].includes(event.key) || /^[1-9]$/.test(event.key)) event.preventDefault(); else return;
    if (event.key === 'Escape') {if (document.fullscreenElement || $('#sim-viewport').classList.contains('is-fullscreen-sim')) exitFullscreenSimulator();else modal.close();return;}
    if (event.key.toLowerCase()==='f') {toggleFullscreenSimulator();return;}
    if (simulatorState.isBooted) return;
    if (['Enter','ArrowRight',' '].includes(event.key)) {triggerSimulatorBoot();return;}
    if (/^[1-9]$/.test(event.key)) {if (Number(event.key)<=n) {simulatorState.selected=Number(event.key)-1;triggerSimulatorBoot();}return;}
    if (event.key==='ArrowDown') simulatorState.selected=(simulatorState.selected+1)%n;
    if (event.key==='ArrowUp') simulatorState.selected=(simulatorState.selected+n-1)%n;
    if (event.key==='Home') simulatorState.selected=0;
    if (event.key==='End') simulatorState.selected=n-1;
    updateSimulatorScreen();
  });
  document.addEventListener('fullscreenchange',()=>{
    $('#btn-fullscreen-drive').textContent=document.fullscreenElement?'Exit fullscreen (F)':'Fullscreen (F)';
  });
  $('#btn-fullscreen-drive').onclick = toggleFullscreenSimulator;
  $('#preview-resolution').onchange = event=>{state.resolution=event.target.value;updateSimulatorScreen();updatePresetDetails();};
  $('#btn-copy-cmd').onclick = async event=>{
    const text = $('[data-field=cmd]').textContent;
    try {
      if (navigator.clipboard?.writeText) await navigator.clipboard.writeText(text);
      else {const area=document.createElement('textarea');area.value=text;modal.append(area);area.select();if (!document.execCommand('copy')) throw Error('copy');area.remove();}
      event.target.textContent='Copied';
    } catch {event.target.textContent='Select command to copy';}
  };
}
function wireColorMode() {
  const button=$('#color-mode-toggle'), system=matchMedia('(prefers-color-scheme: dark)');
  let explicit=null;
  try {explicit=localStorage.getItem('limine-color-mode');} catch {}
  if (!['light','dark'].includes(explicit)) explicit=null;
  const apply=mode=>{document.documentElement.dataset.colorMode=mode;button.textContent=mode==='dark'?'Light mode':'Dark mode';button.setAttribute('aria-label',`Switch to ${mode==='dark'?'light':'dark'} mode`);button.setAttribute('aria-pressed',String(mode==='dark'));};
  apply(explicit || (system.matches?'dark':'light'));
  button.onclick=()=>{explicit=document.documentElement.dataset.colorMode==='dark'?'light':'dark';try {localStorage.setItem('limine-color-mode',explicit);} catch {}apply(explicit);};
  system.addEventListener('change',e=>{if (!explicit) apply(e.matches?'dark':'light');});
}
(async()=>{
  wireColorMode();wireModal();
  try {
    if (!Array.isArray(window.LIMINE_THEME_CATALOG)) throw Error('Catalog unavailable. Run npm run catalog and reload.');
    state.themes=window.LIMINE_THEME_CATALOG;
    for (const theme of state.themes) {theme.config=parseConfig(theme.configText);theme.compactConfig=parseConfig(theme.compactConfigText);}
    heroRotation.index=Math.max(0,state.themes.findIndex(theme=>theme.slug==='blueprint'));
    renderTags();renderGrid();renderFeaturedTheme();scheduleHeroRotation();
    $('#cta-count').textContent=`Explore ${state.themes.length}`;
    $('#tags').onclick=e=>{const button=e.target.closest('[data-tag]');if(button){state.filter=button.dataset.tag;renderTags();renderGrid();}};
    $('#search').oninput=e=>{state.query=e.target.value;renderGrid();};
    $('#theme-grid').onclick=e=>{const card=e.target.closest('.card');if(card)openModal(card.dataset.slug);if(e.target.id==='btn-clear-filters'){state.query='';state.filter='all';$('#search').value='';renderTags();renderGrid();}};
    $('#hero-theme-preview').onclick=()=>openModal(state.themes[heroRotation.index].slug);
    $('#featured-open').onclick=()=>openModal(state.themes[heroRotation.index].slug);
    $('#hero-autoplay-toggle').onclick=()=>{heroRotation.paused=!heroRotation.paused;scheduleHeroRotation();};
    document.addEventListener('visibilitychange',scheduleHeroRotation);
    document.addEventListener('keydown',e=>{if(e.key==='/'&&!$('#theme-modal').open&&!['INPUT','TEXTAREA','SELECT'].includes(e.target.tagName)){e.preventDefault();$('#search').focus();}});
  } catch(error) {$('#theme-grid').textContent=`Unable to load themes: ${error.message}`;}
})();
