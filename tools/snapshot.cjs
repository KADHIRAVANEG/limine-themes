const fs=require('node:fs');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
const {launch,repo}=require('./browser.cjs');
(async()=>{
 const slug=process.argv[2],resolution=process.argv[3]||'1920x1080';
 const themes=JSON.parse(fs.readFileSync(path.join(repo,'themes.json')));
 if(!themes.some(t=>t.slug===slug)||!['1920x1080','1280x720','1024x768'].includes(resolution))throw Error('Usage: snapshot <theme> [resolution]');
 const browser=await launch();
 try{
  const [width,height]=resolution.split('x').map(Number);
  const page=await browser.newPage({viewport:{width,height},reducedMotion:'reduce'});
  await page.goto(pathToFileURL(path.join(repo,'index.html')).href);
  await page.evaluate(({slug,resolution})=>{state.resolution=resolution;openModal(slug);},{slug,resolution});
  await page.locator('#sim-screen-container img').evaluate(image=>image.decode());
  await page.evaluate(()=>document.fonts.ready);
  await page.evaluate(({width,height})=>{
   const screen=document.querySelector('#sim-screen-container .actual-screen').cloneNode(true);
   document.querySelector('dialog').close();document.body.replaceChildren(screen);
   screen.style.width=`${width}px`;screen.style.height=`${height}px`;
   document.body.style.margin='0';window.scrollTo(0,0);
  },{width,height});
  const output=path.join(repo,'artifacts/snapshots',`${slug}-${resolution}.png`);
  fs.mkdirSync(path.dirname(output),{recursive:true});
  await page.screenshot({path:output,clip:{x:0,y:0,width,height}});
  console.log(output);
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
