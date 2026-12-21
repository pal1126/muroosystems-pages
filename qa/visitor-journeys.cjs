const assert = require('node:assert/strict');
const { chromium } = require('playwright');
(async () => {
  const browser = await chromium.launch({channel: 'chrome'});
  try {
    const fs = require("node:fs");
    const violations = [];
    const routes = fs.readdirSync("public", {recursive:true}).filter(p => /^(en|ja)\/.*index\.html$/.test(p) && !/http-equiv="refresh"/i.test(fs.readFileSync("public/"+p,"utf8")));
    const overflows = [], count = routes.length;
    const widths = [360,768,1440];
    await Promise.all(Array.from({length:3},async()=>{
      const page = await browser.newPage();
      page.on('console',msg=>{
        if(msg.type()==='error' && /content security policy|integrity attribute|valid digest/i.test(msg.text()))
          violations.push([page.url(),msg.text().slice(0,250)]);
      });
      await page.route('**/*', r => r.request().url().startsWith('http://localhost:8123/') ? r.continue() : r.abort());
      while(routes.length) {
        const path = routes.pop().replace(/index\.html$/,'');
        await page.goto('http://localhost:8123/muroosystems-pages/'+path,{waitUntil:'domcontentloaded'});
        assert.equal(await page.locator('meta[http-equiv="Content-Security-Policy"]').count(),1);
        assert.equal(await page.locator('script[src]:not([integrity])').count(),0);
        if(path.endsWith('/archive/jrc-ispra/')){
          const images = page.locator('figure.editorial img');
          assert.equal(await images.count(),2);
          for(const img of await images.all()){
            await img.scrollIntoViewIfNeeded();
            await img.evaluate(i=>i.decode());
            assert.ok(await img.evaluate(i=>i.naturalWidth>0 && i.alt.length>0));
          }
          assert.ok((await page.locator('meta[property="og:image"]').getAttribute('content')).endsWith('ispra-campus.webp'));
        }
        for (const width of widths) {
          await page.setViewportSize({width,height:900});
          const result=await page.evaluate(()=>({extra:document.documentElement.scrollWidth-innerWidth,
            headings:document.querySelectorAll('main h1').length,
            missing:document.querySelectorAll('main img:not([alt])').length}));
          assert.equal(result.headings,1,path);
          assert.equal(result.missing,0,path);
          if(result.extra>1)overflows.push([path,width,result.extra]);
        }
      }
      await page.close();
    }));
    console.log('Layout audit',count,widths,'overflow count',overflows.length,JSON.stringify(overflows.slice(0,30)));
    console.log('CSP and script integrity errors',violations.length,violations.slice(0,3));
    assert.equal(violations.length,0);
    assert.equal(overflows.length,0);
    for (const width of [390, 768, 1440]) {
      const plain = await browser.newPage({javaScriptEnabled: false, viewport: {width, height: 900}});
      await plain.goto('http://localhost:8123/muroosystems-pages/');
      assert.equal(await plain.locator('.hf-hero-actions a[hreflang]').count(), 0);
      const english = plain.locator('footer a[hreflang="en"]');
      assert.ok(await english.isVisible());
      await english.focus();
      await plain.keyboard.press('Enter');
      await plain.waitForURL('http://localhost:8123/muroosystems-pages/en/');
      assert.equal(await plain.locator('html').getAttribute('lang'), 'en');
      for (const lang of ['ja', 'en']) {
        const base = 'http://localhost:8123/muroosystems-pages/';
        const other = lang === 'ja' ? 'en' : 'ja';
        await plain.goto(base + lang + '/group/');
        await plain.waitForURL(base + lang + '/company/#group');
        assert.equal(await plain.locator(':target').getAttribute('id'), 'group');
        const alternate = plain.locator('a[hreflang="' + other + '"]:visible').last();
        if (lang === 'ja') {
          const point = await alternate.evaluate(link => {
            link.scrollIntoView({block: 'center', behavior: 'instant'});
            const box = link.getBoundingClientRect();
            const x = box.left + box.width / 2;
            const y = box.top + box.height / 2;
            if (!link.contains(document.elementFromPoint(x, y))) throw Error('Language link is obscured');
            return {x, y};
          });
          await plain.mouse.click(point.x, point.y);
        } else {
          await alternate.focus();
          await plain.keyboard.press('Enter');
        }
        await plain.waitForURL(base + other + '/company/');
        const contact = plain.locator('a[href="/muroosystems-pages/' + other + '/contact/"]:visible').last();
        await contact.focus();
        await plain.keyboard.press('Enter');
        await plain.waitForURL(base + other + '/contact/');
        const phone = plain.locator('.unified-contact a[href^="tel:"]');
        assert.ok(await phone.isVisible());
        assert.equal(await phone.getAttribute('href'), 'tel:+81368920550');
        const root = base + lang + '/';
        await plain.goto(base + '404.html');
        const searchPath = new URL('search/', root).pathname;
        await plain.locator('section[lang="' + lang + '"] a[href="' + searchPath + '"]').click();
        await plain.waitForURL(root + 'search/');
        for (const selector of ['#site-search-form', '.search-suggestions', '#site-search-status']) {
          assert.ok(await plain.locator(selector).isHidden(), selector);
        }
        for (const route of ['company/', 'projects/', 'contact/']) {
          const path = new URL(route, root).pathname;
          const link = plain.locator('.search-directory a[href="' + path + '"]');
          assert.ok(await link.isVisible());
          await link.focus();
          await plain.keyboard.press('Enter');
          await plain.waitForURL(root + route);
          assert.equal(await plain.locator('html').getAttribute('lang'), lang);
          assert.ok(await plain.locator('h1').first().isVisible());
          await plain.goBack();
        }
        console.log('No-script visitor journey passed', lang, width);
      }
      await plain.close();
      const page = await browser.newPage({viewport: {width, height: 900}});
      page.setDefaultTimeout(10000);
      const errors = [];
      page.on('pageerror', error => errors.push(error.message));
      const missing = 'http://localhost:8123/muroosystems-pages/old/nested/article/';
      await page.route(missing, async route => {
        const response = await page.request.get('http://localhost:8123/muroosystems-pages/404.html');
        assert.equal(response.status(), 200);
        await route.fulfill({status: 404, contentType: 'text/html', body: await response.body()});
      });
      for (const locale of ['ja', 'en']) {
        for (const suffix of ['', 'search/', 'contact/']) {
          assert.equal((await page.goto(missing)).status(), 404);
          const target = '/muroosystems-pages/' + locale + '/' + suffix;
          const link = page.locator('section[lang="' + locale + '"] a[href="' + target + '"]');
          assert.ok(await link.isVisible());
          assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
          await link.focus();
          await page.keyboard.press('Enter');
          await page.waitForURL('http://localhost:8123' + target);
          assert.equal(await page.locator('html').getAttribute('lang'), locale);
          assert.ok(await page.locator(suffix === 'search/' ? '#site-query' : 'h1').first().isVisible());
        }
      }
      for (const lang of ['ja', 'en']) {
        const home = 'http://localhost:8123/muroosystems-pages/' + lang + '/';
        await page.goto(home);
        const country = page.locator('.project-editorial-list a[href$="/projects/#uzbekistan"]');
        assert.match(await country.innerText(), /Uz-Nukem Engineering/);
        await country.click();
        await page.waitForURL(home + 'projects/#uzbekistan');
        const uz = page.locator('#uzbekistan');
        assert.match(await uz.innerText(), /Uz-Nukem Engineering/);
        assert.match(await uz.innerText(), /50 MW/);
        assert.equal(await uz.locator('#uzbekistan-computing').count(), 1);
        await uz.locator('a[href*="/news/?q="]').click();
        await page.waitForURL(/\/news\/\?q=/);
        assert.equal(await page.locator('#source-query').inputValue(), lang==='ja'?'ウズベキスタン':'Uzbekistan');
        await page.locator('.source-catalog a[href$="/archive/uz-nukem-engineering/"]').click();
        await page.waitForURL(home + 'archive/uz-nukem-engineering/');
        await page.locator('.original-prose a[href$="/projects/#uzbekistan"]').click();
        await page.waitForURL(home + 'projects/#uzbekistan');
        await page.goto(home + 'group/?source=bookmark');
        await page.waitForURL(home + 'company/?source=bookmark#group');
        assert.equal(await page.locator(':target').getAttribute('id'), 'group');
        for (const [route, section] of [['company/', 'nukem-technologies'], ['projects/', 'italy'], ['projects/', 'kazakhstan'], ['fremes/', 'function-development']]) {
          await page.goto(home + route + '#' + section);
          const other = lang === 'ja' ? 'en' : 'ja';
          const switcher = page.locator('a[hreflang="' + other + '"]:visible').last();
          await page.waitForFunction(({lang, section}) => [...document.querySelectorAll('a[hreflang="' + lang + '"]')].some(link => link.hash === '#' + section), {lang: other, section});
          await switcher.focus();
          await switcher.press('Enter');
          await page.waitForURL(home.replace('/' + lang + '/', '/' + other + '/') + route + '#' + section);
          assert.equal(await page.locator(':target').getAttribute('id'), section);
          const back = page.locator('a[hreflang="' + lang + '"]:visible').last();
          await page.evaluate(() => { location.hash = 'unmapped-section'; });
          await page.waitForFunction(lang => [...document.querySelectorAll('a[hreflang="' + lang + '"]')].every(a => !a.hash), lang);
          await back.click();
          await page.waitForURL(home + route);
        }
        for (const route of ['business/', 'projects/', 'company/', 'contact/', 'news/', 'archive/jrc-ispra/', 'archive/uz-nukem-engineering/', 'nuclear/', 'nuclear/cases/']) {
          console.log('Checking', lang, route, width);
          await page.goto(route === 'nuclear/cases/' ? home + 'nuclear/' : home);
          const path = new URL(route, home).pathname;
          const entry = page.locator('a[href="' + path + '"]:visible').last();
          await entry.click();
          await page.waitForURL(home + route);
          assert.equal(await page.locator('html').getAttribute('lang'), lang);
          assert.ok(await page.locator('h1').first().isVisible());
          await page.goto(home + route);
          await page.keyboard.press('Tab');
          assert.equal(await page.locator(':focus').getAttribute('href'), '#main');
          await page.keyboard.press('Enter');
          assert.equal(await page.locator(':focus').getAttribute('id'), 'main');
          const overflow = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
          assert.ok(overflow <= 1, lang + route + ' width=' + width + ' overflow=' + overflow);
          if (route === 'contact/') {
            const contact = page.locator('.unified-contact');
            const call = contact.getByRole('link');
            assert.equal(await call.getAttribute('href'), 'tel:+81368920550');
            assert.match(await call.innerText(), lang === 'en' ? /\+81 3 6892 0550/ : /03-6892-0550/);
            assert.match(await contact.innerText(), lang === 'en' ? /UTC\+9/ : /日本時間/);
            await call.focus();
            assert.ok(await call.evaluate(el => document.activeElement === el));
          }
          const other = lang === 'ja' ? 'en' : 'ja';
          const alternate = page.locator('a[hreflang="' + other + '"]:visible').last();
          await alternate.click();
          await page.waitForURL(home.replace('/' + lang + '/', '/' + other + '/') + route);
        }
        console.log('Visitor journeys passed', lang, width);
      }
      assert.deepEqual(errors, []);
      await page.close();
    }
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
