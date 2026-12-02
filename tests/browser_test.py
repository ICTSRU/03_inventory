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
# synthetic PCs/laptops for the BGInfo import test (no real data in this public repo)
def pc(i, tag, serial, ip='10.9.0.1', ram='8', model='OptiPlex 7050', user='dom\\u'):
    return dict(dev(i, tag, 'PC', {'ip': ip, 'ram': ram}), brand='Dell Inc.', model=model, serial=serial, user=user, notes='Windows 10')
DATA['PC'] = [pc(10, 'H-A', 'S-A'), pc(11, 'H-B', 'S-B'), pc(12, 'H-B2', 'S-B'), pc(13, 'H-UPD', 'S-U'), pc(14, 'H-LAP', 'L1', model='Inspiron 3542')]
DATA['Laptop'] = [dict(dev(20, 'LT-001', 'Laptop', {'ip': '', 'ram': '8'}), serial='L1')]
DATA['Screen'] = [dict(dev(30, 'X-OLD', 'Screen', {'size': '24', 'res': '', 'pcName': 'H-A', 'port': '1'}), brand='Dell', model='S2421HN', serial='MA1'),
                  dict(dev(31, 'X-DUP', 'Screen', {'size': '24'}), brand='Dell', model='S2421HN', serial='MA1'),
                  dict(dev(32, 'X-LAP', 'Screen', {}), brand='Dell', model='Latitude', serial='L1')]
DATA['DesktopPrinter'] = [dict(dev(40, 'H-A-P1', 'DesktopPrinter', {'toner': '85A', 'pcName': 'H-A', 'port': 'USB009'}), brand='HP', model='LaserJet Professional P1102', serial=''),
                          dict(dev(41, 'H-A-P2', 'DesktopPrinter', {'pcName': 'H-A', 'port': 'USB001'}), brand='HP', model='LaserJet Professional P1102', serial=''),
                          dict(dev(42, 'X-PL', 'DesktopPrinter', {}), brand='HP', model='?', serial='L1')]
BG_H = ['Host Name', 'OS Name', 'System Manufacturer', 'System Model', 'Total Physical Memory', 'Current User', 'IPv4 Address', 'Serial Number', 'Original Install Date', 'Monitor 1 Model', 'Monitor 1 Serial', 'Monitor 2 Model', 'Monitor 2 Serial', 'Printer 1 Name', 'Printer 1 Model / Driver', 'Printer 1 Port', 'Printer 2 Name', 'Printer 2 Model / Driver', 'Printer 2 Port', 'Printer 3 Name', 'Printer 3 Model / Driver', 'Printer 3 Port']
BG = [BG_H,
      ['H-A', 'Windows 10', 'Dell Inc.', 'OptiPlex 7050', '8,076 MB', 'dom\\u', '10.9.0.1', 'S-A', '1/1/2024, 1:00:00 PM', 'DELL S2421HN', 'MA1', 'SAMSUNG', '16780800', 'HP LaserJet Professional P1102', 'HP LaserJet Professional P1102', 'USB001', 'HP LaserJet Professional P1102 (Copy 1)', 'HP LaserJet Professional P1102', 'USB002', '\\\\H-UPD\\HP X', 'HP Universal Printing PCL 6', 'USB001'],
      ['H-B', 'Windows 10', 'Dell Inc.', 'OptiPlex 7050', '8,076 MB', 'dom\\u', '10.9.0.1', 'S-B', '1/1/2020, 1:00:00 PM', 'DELL E2418HN', 'MB1', '_x0000_', '0', 'HP LaserJet M1', 'HP LaserJet M1', 'USB001', '', '', '', '', '', ''],
      ['H-B2', 'Windows 10', 'Dell Inc.', 'OptiPlex 7050', '8,076 MB', 'dom\\u', '10.9.0.1', 'S-B', '10/19/2026, 10:03:52 AM', 'DELL E2418HN', 'MB1', '', '', 'HPHP ColorLaserJet MFP M282-M285 UPD PCL 6', 'HP Universal Printing PCL 6', 'USB001', '', '', '', '', '', ''],
      ['H-UPD', 'Windows 11 Enterprise', 'Dell Inc.', 'OptiPlex 7050', '16,073 MB', 'dom\\u2', '10.9.0.77', 'S-U', '1/1/2025, 1:00:00 PM', 'SAMSUNG', '16780800', '', '', 'HP Universal Printing PCL 6', 'HP Universal Printing PCL 6', 'USB001', 'HPACPullPrint', 'HP Universal Printing PCL 6', 'HP_ACJA:HPACPullPrint01', '', '', ''],
      ['H-NEW', 'Windows 11 Enterprise', 'Dell Inc.', 'OptiPlex 7490 AIO', '16,073 MB', 'dom\\n', '10.9.0.88', 'S-N', '1/1/2026, 1:00:00 PM', 'OptiPlex 7490', '', '', '', 'Microsoft Print to PDF', 'Microsoft Print To PDF', 'PORTPROMPT:', '', '', '', '', '', ''],
      ['H-LT9', 'Windows 11', 'HP', 'HP ProBook 460 16 inch G11 Notebook PC', '16,000 MB', 'dom\\x', '10.9.0.99', 'L9', '1/1/2026, 1:00:00 PM', 'NE173QHM-NZ2', '0', 'DELL S2425H', 'ML9', 'HP Neverstop Laser MFP 120x', 'HP Neverstop Laser MFP 120x PCLm-S', 'USB001', '', '', '', '', '', '']]

MOCK = """
window.__calls=[]; window.__xlsx=[];
window.google={script:{get run(){ let ok=()=>{},fail=()=>{}; const p=new Proxy({}, {get(_,k){
  if(k==='withSuccessHandler') return f=>{ok=f; return p;};
  if(k==='withFailureHandler') return f=>{fail=f; return p;};
  return (...a)=>{ window.__calls.push([k,a]); setTimeout(()=>{
    if(k==='inv_list') ok({success:true,data:%s,suppliers:[],config:[]});
    else if(k==='inv_importApply') ok({success:true,added:1,updated:1,deleted:2,skipped:[]}); else ok({success:true,count:0,fixed:[]}); },10); };
}}); return p; }}};
window.__aoa=%s;
window.XLSX={read:()=>({SheetNames:['BGINFO'],Sheets:{BGINFO:{}}}),utils:{sheet_to_json:()=>window.__aoa,book_new:()=>({s:[]}),aoa_to_sheet:d=>({d}),book_append_sheet:(wb,ws,n)=>{wb.s.push([n,ws.d]);}},
  writeFile:(wb,fn)=>window.__xlsx.push({fn,sheets:wb.s.map(x=>x[0]),heads:wb.s.map(x=>x[1][0])})};
""" % (json.dumps(DATA), json.dumps(BG))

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
        check('Scanner & Accessories removed (form, filter, dashboard)', not any(o[0] in ('Scanner','Accessories') for o in opts) and not set(pg.eval_on_selector_all('#filterType option','o=>o.map(x=>x.value)')) & {'Scanner','Accessories'} and 'ماسح ضوئي' not in pg.inner_text('#dashTypeStats') and 'ملحقات' not in pg.inner_text('#dashTypeStats'))
        fopts = pg.eval_on_selector_all('#filterType option', 'o=>o.map(x=>x.value)')
        check('filter has LeasedPrinter', 'LeasedPrinter' in fopts, fopts[:6])
        check('dashboard shows leased printer card', 'طابعات مركزية مؤجرة' in pg.inner_text('#dashTypeStats'))
        n_all = sum(len(v) for v in DATA.values())
        check(f'total = {n_all}', pg.inner_text('#totalNum').strip() == str(n_all), pg.inner_text('#totalNum'))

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

        # ---- BGInfo import ----
        pg.set_input_files('#importFile', files=[{'name': 'bg.xlsx', 'mimeType': 'application/octet-stream', 'buffer': b'x'}]); pg.wait_for_timeout(300)
        check('import preview opens', pg.is_visible('#importModal'))
        nums = [pg.inner_text(f'#imp{k}N') for k in ('Add', 'Upd', 'Same', 'Del')]
        check('preview counts add1/upd1/same2/del2', nums == ['1', '1', '2', '2'], nums)
        body = pg.inner_text('#importBody')
        check('preview lists stale H-B and laptop H-LAP', 'H-B ·' in body and 'H-LAP' in body, body[:400])
        check('preview flags laptop not in Laptop sheet', 'H-LT9' in pg.text_content('#importBody'))
        pg.once('dialog', lambda d: d.accept())
        pg.click('#importApply'); pg.wait_for_timeout(500)
        call = [c for c in pg.evaluate('__calls') if c[0] == 'inv_importApply']
        ops = call[-1][1][0] if call else {}
        check('apply sends 1 add (H-NEW, RAM 16, location set)', len(ops.get('adds', [])) == 1 and ops['adds'][0]['record']['tag'] == 'H-NEW' and ops['adds'][0]['record']['specs']['ram'] == '16' and ops['adds'][0]['record']['location'], ops.get('adds'))
        upd = ops.get('updates', [{}])[0].get('fields', {})
        check('update carries only changed fields', set(upd) == {'User', 'Notes', 'Specs'} and json.loads(upd['Specs']) == {'ip': '10.9.0.77', 'ram': '16'}, upd)
        check('deletes = stale H-B + laptop H-LAP with serial guard', sorted((d['id'], d['serial']) for d in ops.get('deletes', [])) == [('PC-11', 'S-B'), ('PC-14', 'L1')], ops.get('deletes'))
        check('modal closed after apply', not pg.is_visible('#importModal'))
        # ---- BGInfo import -> Screen ----
        pg.set_input_files('#importFile', files=[{'name': 'bg.xlsx', 'mimeType': 'application/octet-stream', 'buffer': b'x'}]); pg.wait_for_timeout(300)
        pg.select_option('#importTarget', 'Screen'); pg.wait_for_timeout(300)
        check('screen mode title', 'شاشة' in pg.inner_text('#importTitle'))
        nums = [pg.inner_text(f'#imp{k}N') for k in ('Add', 'Upd', 'Same', 'Del')]
        check('screen counts add4/upd0/same1/del2', nums == ['4', '0', '1', '2'], nums)
        txt = pg.text_content('#importBody')
        check('AIO built-in display excluded', 'H-NEW — OptiPlex 7490' in txt)
        check('laptop built-in panel excluded, external kept', 'NE173QHM-NZ2' in txt and 'H-LT9-M2' in txt)
        check('placeholder serial flagged', 'H-A-M2' in txt and '16780800' in txt)
        pg.once('dialog', lambda d: d.accept()); pg.click('#importApply'); pg.wait_for_timeout(500)
        sops = [c for c in pg.evaluate('__calls') if c[0] == 'inv_importApply'][-1][1][0]
        sa = {a['record']['tag']: a['record'] for a in sops['adds']}
        check('screen adds tagged host-Mn', sorted(sa) == ['H-A-M2', 'H-B2-M1', 'H-LT9-M2', 'H-UPD-M1'], sorted(sa))
        check('placeholder serial not stored, noted instead', sa.get('H-A-M2', {}).get('serial') == '' and '16780800' in sa.get('H-A-M2', {}).get('notes', ''))
        b2 = sa.get('H-B2-M1', {})
        check('Dell size + brand split', b2.get('brand') == 'Dell' and b2.get('model') == 'E2418HN' and b2.get('specs', {}).get('size') == '24' and b2.get('specs', {}).get('pcName') == 'H-B2', b2)
        check('screen deletes = duplicate + laptop record', sorted(d['id'] for d in sops['deletes']) == ['Screen-31', 'Screen-32'], sops['deletes'])
        # ---- BGInfo import -> Desktop printer (USB only) ----
        pg.set_input_files('#importFile', files=[{'name': 'bg.xlsx', 'mimeType': 'application/octet-stream', 'buffer': b'x'}]); pg.wait_for_timeout(300)
        pg.select_option('#importTarget', 'DesktopPrinter'); pg.wait_for_timeout(300)
        nums = [pg.inner_text(f'#imp{k}N') for k in ('Add', 'Upd', 'Same', 'Del')]
        check('printer counts add3/upd1/same0/del2', nums == ['3', '1', '0', '2'], nums)
        txt = pg.text_content('#importBody')
        check('shared, copy and stale-PC printers reported', '\\\\H-UPD' in txt and '(Copy 1)' in txt and 'H-B — HP LaserJet M1' in txt)
        check('non-USB queues (pull print, PDF) ignored', 'HPACPullPrint' not in txt and 'Print to PDF' not in txt)
        pg.once('dialog', lambda d: d.accept()); pg.click('#importApply'); pg.wait_for_timeout(500)
        pops = [c for c in pg.evaluate('__calls') if c[0] == 'inv_importApply'][-1][1][0]
        pa = {a['record']['tag']: a['record'] for a in pops['adds']}
        check('printer adds', sorted(pa) == ['H-B2-P1', 'H-LT9-P1', 'H-UPD-P1'], sorted(pa))
        check('HPHP / UPD PCL 6 cleaned', pa.get('H-B2-P1', {}).get('brand') == 'HP' and pa.get('H-B2-P1', {}).get('model') == 'ColorLaserJet MFP M282-M285')
        check('generic driver flagged', pa.get('H-UPD-P1', {}).get('model') == '' and 'HP Universal' in pa.get('H-UPD-P1', {}).get('notes', ''))
        pu = pops['updates'][0] if pops['updates'] else {}
        check('update = port only, toner kept', pu.get('id') == 'DesktopPrinter-40' and set(pu.get('fields', {})) == {'Specs'} and json.loads(pu['fields']['Specs']) == {'toner': '85A', 'pcName': 'H-A', 'port': 'USB001'}, pu)
        check('printer deletes = duplicate + laptop serial', sorted(d['id'] for d in pops['deletes']) == ['DesktopPrinter-41', 'DesktopPrinter-42'], pops['deletes'])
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
