"""Browser tests for Index.html with a mocked google.script.run.
Usage: python3 -I browser_test.py /path/to/apps-script/Index.html"""
import sys, json
from playwright.sync_api import sync_playwright

import re
html = open(sys.argv[1], encoding='utf-8').read().replace('<?= userEmail ?>', 'm.elmahdy@sr.edu.sa')
VER = re.search(r"APP_VERSION = '(v[0-9.]+)'", html).group(1)

def dev(i, tag, typ, specs):
    return dict(id=f'{typ}-{i}', tag=tag, brand='Canon', model='iR-ADV C3530', serial=f'S{i}', supplier='ACME',
                specs=specs, location='B1', user='ICTD', status='active', date='2026-11-01', notes='',
                warranty='yes', warrantyExpiry='2027-11-01', addedBy='', photoUrl='')

DATA = {'LeasedPrinter': [dict(dev(1, 'LP-001', 'LeasedPrinter', {'ip': '10.1.1.5', 'leaseEnd': '2027-06-30'}), addedBy='عاطف النادي'),
                          dev(2, 'LP-002', 'LeasedPrinter', {'ip': '10.1.1.6', 'leaseEnd': '2027-09-30'})],
        'Printer': [dev(3, 'PR-001', 'Printer', {'ip': '10.1.2.1', 'toner': 'C-EXV'})]}

MOCK = """
window.__calls=[]; window.__xlsx=[];
window.google={script:{get run(){ let ok=()=>{},fail=()=>{}; const p=new Proxy({}, {get(_,k){
  if(k==='withSuccessHandler') return f=>{ok=f; return p;};
  if(k==='withFailureHandler') return f=>{fail=f; return p;};
  return (...a)=>{ window.__calls.push([k,a]); setTimeout(()=>{
    if(k==='inv_list') ok({success:true,data:%s,suppliers:[],config:[]});
    else ok({success:true,count:0,fixed:[]}); },10); };
}}); return p; }}};
window.XLSX={utils:{book_new:()=>({s:[]}),aoa_to_sheet:d=>({d}),book_append_sheet:(wb,ws,n)=>{wb.s.push([n,ws.d]);}},
  writeFile:(wb,fn)=>window.__xlsx.push({fn,sheets:wb.s.map(x=>x[0]),heads:wb.s.map(x=>x[1][0])})};
""" % json.dumps(DATA)

results = []
def check(name, cond, info=''):
    results.append(bool(cond)); print(('  ✓ ' if cond else '  ✗ ') + name + ('' if cond else f' — {info}'))

with sync_playwright() as pw:
    b = pw.chromium.launch()
    for width, label in [(1366, 'desktop'), (390, 'mobile')]:
        pg = b.new_page(viewport={'width': width, 'height': 900})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.route('**/*', lambda r: r.fulfill(status=200, body='', content_type='text/plain')
                 if not r.request.url.startswith('http://local/') else r.continue_())
        pg.route('http://local/', lambda r: r.fulfill(status=200, body=html, content_type='text/html'))
        pg.add_init_script(MOCK)
        pg.goto('http://local/'); pg.wait_for_timeout(1200)
        print(f'[{label} {width}px]')
        if label == 'mobile':
            sw = pg.evaluate('document.documentElement.scrollWidth')
            check('no horizontal scroll on mobile', sw <= width + 1, f'scrollWidth={sw}')
            check('no JS errors (mobile)', not errs, errs); pg.close(); continue

        check('no JS errors on load', not errs, errs)
        check(f'version badge shows {VER}', VER in pg.inner_text('#verBadge'), pg.inner_text('#verBadge'))
        check('inv_list called', any(c[0] == 'inv_list' for c in pg.evaluate('__calls')))
        opts = pg.eval_on_selector_all('#f_type option', 'o=>o.map(x=>[x.value,x.textContent.trim()])')
        check('type select has LeasedPrinter (AR label)', ['LeasedPrinter', 'طابعات مركزية مؤجرة'] in opts, opts[:6])
        check('type select still has Printer', any(o[0] == 'Printer' for o in opts))
        fopts = pg.eval_on_selector_all('#filterType option', 'o=>o.map(x=>x.value)')
        check('filter has LeasedPrinter', 'LeasedPrinter' in fopts, fopts[:6])
        check('dashboard shows leased printer card', 'طابعات مركزية مؤجرة' in pg.inner_text('#dashTypeStats'))
        check('total = 3', pg.inner_text('#totalNum').strip() in ('3', '٣'), pg.inner_text('#totalNum'))

        pg.select_option('#filterType', 'LeasedPrinter'); pg.wait_for_timeout(300)
        check('table header = installation date when filtered', pg.inner_text('#th_date')=='تاريخ التركيب', pg.inner_text('#th_date'))
        rows = pg.eval_on_selector_all('#tbody tr', 'r=>r.map(x=>x.innerText)')
        check('filter → 2 leased rows', len(rows) == 2 and all('LP-' in r for r in rows), rows)
        check('result count reflects filter', '2' in pg.inner_text('#resultCount'), pg.inner_text('#resultCount'))
        pg.select_option('#filterType', '')

        pg.select_option('#f_type', 'LeasedPrinter'); pg.wait_for_timeout(300)
        grid = pg.inner_text('#formGrid')
        check('form shows IP field', 'عنوان IP' in grid)
        check('form shows lease end field', 'تاريخ انتهاء عقد الإيجار' in grid)
        check('form shows device name field', 'اسم الجهاز' in grid)
        check('form shows MAC address field', 'عنوان MAC Address' in grid)
        check('lease end is a date input', pg.evaluate("[...document.querySelectorAll('[id^=f_extra][id$=_wrap]')].find(w=>w.dataset.key==='leaseEnd').querySelector('input').type") == 'date')
        check('date label = installation date', pg.inner_text('#f_date_label') == 'تاريخ التركيب', pg.inner_text('#f_date_label'))
        pg.select_option('#f_type', 'Printer'); pg.wait_for_timeout(200)
        check('central Printer keeps purchase date', pg.inner_text('#f_date_label') == 'تاريخ الشراء')
        check('central Printer has no MAC field', 'MAC' not in pg.inner_text('#formGrid'))
        check('hidden slots reset to text', pg.evaluate("document.getElementById('f_extra4').type") == 'text')
        pg.select_option('#f_type', 'LeasedPrinter'); pg.wait_for_timeout(200)
        def slot(key): return pg.evaluate(f"'#f_extra'+[1,2,3,4].find(n=>document.getElementById('f_extra'+n+'_wrap').dataset.key==='{key}')")
        pg.fill('#f_location', 'B1'); pg.fill(slot('deviceName'), 'PRN-ADMIN-01'); pg.fill(slot('mac'), 'zz-11')
        msgs = []; pg.once('dialog', lambda d: (msgs.append(d.message), d.accept()))
        pg.click('#saveBtn'); pg.wait_for_timeout(300)
        check('invalid MAC blocked', msgs and 'MAC' in msgs[0] and not any(c[0]=='inv_write' for c in pg.evaluate('__calls')), msgs)
        pg.fill(slot('mac'), 'aa-bb-cc-11-22-33'); pg.fill(slot('leaseEnd'), '2027-06-30'); pg.fill('#f_date', '2026-11-15')
        pg.click('#saveBtn'); pg.wait_for_timeout(400)
        w = [c for c in pg.evaluate('__calls') if c[0]=='inv_write']
        sp = w[-1][1][2]['specs'] if w else {}
        check('saved specs incl. name/MAC normalised', sp.get('deviceName')=='PRN-ADMIN-01' and sp.get('mac')=='AA:BB:CC:11:22:33' and sp.get('leaseEnd')=='2027-06-30', sp)
        check('install date saved in Date field', w and w[-1][1][2]['date']=='2026-11-15')
        pg.evaluate("editDevice('LeasedPrinter-1')"); pg.wait_for_timeout(300)
        check('removed name keeps attribution when editing old record', pg.input_value('#f_added_by')=='عاطف النادي')
        pg.evaluate("clearForm()"); pg.wait_for_timeout(100)
        check('removed name not offered for new devices', 'عاطف النادي' not in pg.eval_on_selector_all('#f_added_by option', 'o=>o.map(x=>x.value)'))
        pg.evaluate("editDevice('LeasedPrinter-1')"); pg.wait_for_timeout(200)
        check('old record edits keep IP & lease end', pg.input_value(slot('ip'))=='10.1.1.5' and pg.input_value(slot('leaseEnd'))=='2027-06-30')
        pg.evaluate("clearForm()"); pg.select_option('#f_type', 'LeasedPrinter'); pg.wait_for_timeout(200)
        tag = pg.input_value('#f_tag')
        check('asset tag prefix LP-', tag.startswith('LP-'), tag)
        check('next tag avoids existing LP-001/002', tag not in ('LP-001', 'LP-002'), tag)

        pg.evaluate("document.querySelector('#exportToggle').click()"); pg.wait_for_timeout(200)
        btns = pg.eval_on_selector_all('#exportDropdown button, #exportDropdown a, #exportDropdown [data-mode]', 'b=>b.length')
        pg.evaluate("[...document.querySelectorAll('#exportDropdown button,#exportDropdown a,#exportDropdown [onclick]')].forEach(b=>b.click())")
        pg.wait_for_timeout(300)
        xl = pg.evaluate('__xlsx')
        sheets = sorted({s for x in xl for s in x['sheets']})
        check('Excel export includes leased-printer sheet', 'طابعات مركزية مؤجرة' in sheets, sheets)
        lp = [h for x in xl for n,h in zip(x['sheets'], x['heads']) if n=='طابعات مركزية مؤجرة']
        check('leased sheet header uses installation date', lp and 'تاريخ التركيب' in lp[0] and 'تاريخ الشراء' not in lp[0])
        check(f'Excel file name carries {VER}', xl and all(VER in x['fn'] for x in xl), [x['fn'] for x in xl])

        pg.click('#langToggle'); pg.wait_for_timeout(400)
        check('EN switches to LTR', pg.evaluate('document.documentElement.dir') == 'ltr')
        en_opts = pg.eval_on_selector_all('#f_type option', 'o=>o.map(x=>x.textContent.trim())')
        check('EN label "Leased Central Printers"', 'Leased Central Printers' in en_opts, en_opts[:6])
        check('EN form shows "Lease end date"', 'Lease end date' in pg.inner_text('#formGrid'), pg.inner_text('#formGrid')[:200])
        g = pg.inner_text('#formGrid')
        check('EN: Device name / MAC address / Installation date', all(x in g for x in ['Device name','MAC address','Installation date']), g[:300])
        check('EN dashboard card', 'Leased Central Printers' in pg.inner_text('#dashTypeStats'))
        check('no JS errors after interactions', not errs, errs)
        pg.close()
    b.close()

print(f'\nBrowser: {sum(results)}/{len(results)} passed')
sys.exit(0 if all(results) else 1)
