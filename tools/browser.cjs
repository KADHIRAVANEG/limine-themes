const path = require('node:path');
const fs = require('node:fs');
async function launch() {
  const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
  const executable = process.env.BROWSER_EXECUTABLE || (!fs.existsSync(chromium.executablePath()) && ['/usr/bin/chromium','/usr/bin/google-chrome','/opt/brave-bin/brave'].find(p=>fs.existsSync(p)));
  return chromium.launch({headless:true,...(executable?{executablePath:executable}:{}),args:process.env.BROWSER_NO_SANDBOX==='1'?['--no-sandbox']:[]});
}
module.exports = {launch,repo:path.resolve(__dirname,'..')};
