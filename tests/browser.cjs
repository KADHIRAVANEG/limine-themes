const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
const {launch,repo}=require('../tools/browser.cjs');
(async()=>{
 const browser=await launch();let checks=0;
 const check=(actual,expected,label)=>{assert.deepEqual(actual,expected,label);checks++;};
 try {
  const page=await browser.newPage({viewport:{width:1440,height:1000},colorScheme:'light'});
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.clock.install();
  const url=process.env.PREVIEW_URL||pathToFileURL(path.join(repo,'index.html')).href;
  await page.goto(url);await page.waitForFunction(()=>state.themes.length===21);
  check(await page.locator('.card').count(),21,'all cards');
  check(await page.evaluate(()=>state.themes.every(t=>t.config.term_font_scale==='2x2'&&t.compactConfig.term_font_scale==='1x1')),true,'large and compact native fonts');
  check(await page.evaluate(()=>state.themes.every(t=>t.config.term_background===(['gas_station','bmw','motorcycle','bmw_gtr','yorha'].includes(t.slug)?'d9000000':t.config.term_background.startsWith('ff')?t.config.term_background:''))),true,'native tint matches owner choices');
  check(await page.locator('.card .actual-screen svg > rect').evaluateAll(rects=>rects.filter(rect=>Number(rect.getAttribute('opacity'))>0).length),5,'only five previews have subtle tint');
  await page.getByLabel('Find a theme').fill('no-such-theme');
  check(await page.locator('.card').count(),0,'empty state');
  await page.getByRole('button',{name:'Clear filters'}).click();
  await page.locator('[data-tag="anime"]').click();
  check(await page.locator('.card').count(),await page.evaluate(()=>state.themes.filter(t=>t.tags.includes('anime')).length),'style filter');
  await page.locator('[data-tag="all"]').click();
  await page.getByLabel('Find a theme').fill('miku');check(await page.locator('.card').count(),1,'search');
  await page.getByLabel('Find a theme').fill('');
  // Virtual time verifies the actual 10-second interval across the entire collection.
  await page.clock.pauseAt(new Date('2030-01-01T00:00:00Z'));
  await page.evaluate(()=>{heroRotation.index=0;heroRotation.paused=false;renderFeaturedTheme();scheduleHeroRotation();});
  const seen=[];
  for(let i=0;i<21;i++){
   seen.push(await page.locator('.featured-name').textContent());
   const before=await page.locator('#featured-position').textContent();
   await page.clock.runFor(9999);check(await page.locator('#featured-position').textContent(),before,'no early rotation');
   await page.clock.runFor(1);
  }
  check(new Set(seen).size,21,'all themes visited');
  check(await page.locator('.featured-name').textContent(),seen[0],'full loop');
  await page.getByRole('button',{name:'Pause slideshow'}).click();
  const paused=await page.locator('.featured-name').textContent();
  await page.clock.runFor(30000);check(await page.locator('.featured-name').textContent(),paused,'pause');
  await page.getByRole('button',{name:'Resume slideshow'}).click();await page.clock.runFor(10000);
  assert.notEqual(await page.locator('.featured-name').textContent(),paused);checks++;
  // Hidden tab path must stop scheduling, then resume a fresh interval.
  await page.evaluate(()=>{Object.defineProperty(document,'hidden',{configurable:true,value:true});document.dispatchEvent(new Event('visibilitychange'));});
  const hidden=await page.locator('.featured-name').textContent();await page.clock.runFor(20000);
  check(await page.locator('.featured-name').textContent(),hidden,'hidden tab paused');
  await page.evaluate(()=>{Object.defineProperty(document,'hidden',{configurable:true,value:false});document.dispatchEvent(new Event('visibilitychange'));});
  const current=await page.locator('.featured-name').textContent();
  await page.getByRole('button',{name:'Explore this theme',exact:true}).click();
  check(await page.locator('#theme-modal-title').textContent(),current,'sidebar opens current theme');
  await page.getByRole('button',{name:'Close',exact:true}).click();
  await page.locator('#hero-theme-preview').focus();await page.keyboard.press('Enter');
  check(await page.locator('#theme-modal-title').textContent(),current,'monitor opens current theme');
  check(await page.evaluate(()=>document.activeElement.id),'sim-viewport','focus immediately');
  await page.keyboard.press('ArrowDown');check(await page.evaluate(()=>simulatorState.selected),1,'immediate arrows');
  await page.keyboard.press('End');check(await page.evaluate(()=>simulatorState.selected),4,'end');
  await page.keyboard.press('ArrowDown');check(await page.evaluate(()=>simulatorState.selected),0,'wrap');
  await page.locator('#btn-copy-cmd').focus();await page.keyboard.press('Enter');
  check(await page.evaluate(()=>simulatorState.isBooted),false,'copy Enter scoped');
  check(await page.locator('#sim-screen-container svg g[font-size]').first().getAttribute('font-size'),'32','full-HD 32-pixel menu text');
  await page.getByLabel('Limine preview resolution').selectOption('1024x768');
  check(await page.locator('#sim-screen-container svg g[font-size]').first().getAttribute('font-size'),'16','compact 16-pixel menu text');
  assert.match(await page.locator('[data-field=cmd]').textContent(),/--resolution 1024x768/);checks++;
  check(await page.locator('#sim-screen-container svg').getAttribute('viewBox'),'0 0 1024 768','resolution');
  await page.getByRole('group',{name:'Preview boot entries'}).getByRole('button').nth(2).click();
  check(await page.getByRole('group',{name:'Preview boot entries'}).getByRole('button').nth(2).getAttribute('aria-pressed'),'true','accessible selection');
  await page.locator('#sim-viewport').focus();await page.keyboard.press('Enter');
  check(await page.evaluate(()=>simulatorState.isBooted),true,'simulated boot');
  assert.match(await page.locator('#boot-terminal-entry').textContent(),/No OS has been started/);checks++;
  await page.getByRole('button',{name:'Reset simulation'}).click();check(await page.evaluate(()=>simulatorState.isBooted),false,'reset');
  await page.locator('#btn-fullscreen-drive').click();
  check(await page.evaluate(()=>!!document.fullscreenElement||document.querySelector('#sim-viewport').classList.contains('is-fullscreen-sim')),true,'fullscreen');
  await page.getByRole('button',{name:'Exit fullscreen (Esc)',exact:true}).click();
  check(await page.evaluate(()=>!!document.fullscreenElement||document.querySelector('#sim-viewport').classList.contains('is-fullscreen-sim')),false,'exit fullscreen');
  await page.evaluate(()=>{document.querySelector('#sim-viewport').requestFullscreen=()=>Promise.reject(Error('blocked'));});
  await page.locator('#btn-fullscreen-drive').click();
  check(await page.locator('#sim-viewport').evaluate(el=>el.classList.contains('is-fullscreen-sim')),true,'fullscreen fallback');
  await page.keyboard.press('Escape');
  check(await page.locator('#sim-viewport').evaluate(el=>el.classList.contains('is-fullscreen-sim')),false,'fallback Escape');
  check(await page.locator('#theme-modal').evaluate(el=>el.open),true,'fullscreen Escape retains dialog');
  await page.getByRole('button',{name:'Close',exact:true}).focus();await page.keyboard.press('Enter');
  check(await page.locator('#theme-modal').evaluate(el=>el.open),false,'Close Enter retains behavior');
  const slugs=await page.evaluate(()=>state.themes.map(t=>t.slug));
  for(const slug of slugs){
   await page.evaluate(slug=>openModal(slug),slug);
   await page.locator('#sim-screen-container img').evaluate(img=>img.decode());
   check(await page.locator('#sim-screen-container svg text').count()>5,true,slug+' complete menu');
   await page.keyboard.press('ArrowDown');check(await page.evaluate(()=>simulatorState.selected),1,slug+' navigation');
   await page.getByRole('button',{name:'Close',exact:true}).click();
  }
  // Browser scrolling with a long representative list.
  await page.evaluate(()=>{openModal('miku');simulatorState.theme=structuredClone(simulatorState.theme);simulatorState.theme.menu.entries=Array.from({length:70},(_,i)=>`Recovery snapshot ${i}`);updateSimulatorScreen();});
  await page.keyboard.press('End');check(await page.evaluate(()=>simulatorState.selected),69,'long list End');
  assert.match(await page.locator('#sim-screen-container').textContent(),/Recovery snapshot 69/);checks++;
  await page.getByRole('button',{name:'Close',exact:true}).click();
  // Theme pixels must remain identical across website color modes.
  await page.evaluate(()=>{heroRotation.paused=true;scheduleHeroRotation();});
  await page.locator('#hero-theme-preview img').evaluate(img=>img.decode());
  await page.evaluate(()=>document.fonts.ready);
  const captureArt=async()=>{
   await page.evaluate(()=>window.scrollTo({left:0,top:0,behavior:'instant'}));
   const box=await page.locator('#hero-theme-preview .actual-screen').boundingBox();
   return page.screenshot({clip:{x:box.x+3,y:box.y+3,width:box.width-6,height:box.height-6}});
  };
  const artLight=await captureArt();
  await page.getByRole('button',{name:'Switch to dark mode'}).click();
  check(await page.evaluate(()=>getComputedStyle(document.body).backgroundColor),'rgb(36, 36, 36)','neutral dark');
  const artDark=await captureArt();
  if(Buffer.compare(artLight,artDark)!==0){fs.writeFileSync(path.join(repo,'artifacts/mode-light-debug.png'),artLight);fs.writeFileSync(path.join(repo,'artifacts/mode-dark-debug.png'),artDark);}
  check(Buffer.compare(artLight,artDark),0,'artwork unchanged');
  await page.reload();check(await page.locator('html').getAttribute('data-color-mode'),'dark','mode persisted');
  for(const width of [1440,768,390,320]){
   await page.setViewportSize({width,height:900});
   check(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true,'no overflow '+width);
   await page.evaluate(()=>openModal('miku'));
   check(await page.evaluate(()=>document.querySelector('dialog').scrollWidth<=document.querySelector('dialog').clientWidth),true,'dialog overflow '+width);
   await page.getByRole('button',{name:'Close',exact:true}).click();
  }
  await page.setViewportSize({width:1440,height:1000});
  await page.locator('.card img').evaluateAll(async images=>{for(const img of images)img.loading='eager';await Promise.all(images.map(img=>img.decode()));});
  await page.screenshot({path:path.join(repo,'artifacts/website-desktop.png'),fullPage:true});
  await page.setViewportSize({width:390,height:844});
  await page.screenshot({path:path.join(repo,'artifacts/website-mobile.png'),fullPage:true});
  check(errors,[],'no page errors');
  const storage=await browser.newContext({colorScheme:'dark',reducedMotion:'reduce'});
  await storage.addInitScript(()=>{Object.defineProperty(window,'localStorage',{get(){throw Error('blocked');}});});
  const offline=await storage.newPage();await offline.goto(pathToFileURL(path.join(repo,'index.html')).href);
  check(await offline.locator('.card').count(),21,'file offline catalog');
  check(await offline.locator('html').getAttribute('data-color-mode'),'dark','system mode without storage');
  check(await offline.evaluate(()=>heroRotation.paused),true,'reduced motion pauses autoplay');
  await offline.getByRole('button',{name:'Switch to light mode'}).click();
  check(await offline.locator('html').getAttribute('data-color-mode'),'light','toggle without storage');
  await storage.close();
  console.log(`VERDICT: PASS — ${checks} browser assertions; 21 themes, slideshow, simulator, modes, mobile and file://`);
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
