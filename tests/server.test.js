// Apps Script simulation tests for Code.gs (version read from the code)
// Usage: node server.test.js /path/to/apps-script
const fs = require('fs'), vm = require('vm'), path = require('path');
const dir = process.argv[2];
const SRC = fs.readFileSync(path.join(dir, 'Code.gs'), 'utf8');

function makeEnv(email, opts = {}) {
  const sheets = {};
  const mkSheet = name => {
    const s = { name, rows: [], frozen: 0 };
    const w = (r, c, nr, nc) => ({
      getValues: () => Array.from({ length: nr }, (_, i) => Array.from({ length: nc }, (_, j) => ((s.rows[r - 1 + i] || [])[c - 1 + j]) ?? '')),
      getValue: () => ((s.rows[r - 1] || [])[c - 1]) ?? '',
      setValues: v => { v.forEach((row, i) => { s.rows[r - 1 + i] = s.rows[r - 1 + i] || []; row.forEach((x, j) => s.rows[r - 1 + i][c - 1 + j] = x); }); return w(r, c, nr, nc); },
      setFontWeight() { return this; }, setFontColor() { return this; }, setBackground() { return this; },
      insertCheckboxes() { return this; }, setNote() { return this; }, clearContent() { return this; }, setNumberFormat() { return this; },
      setValue: x => { s.rows[r - 1] = s.rows[r - 1] || []; s.rows[r - 1][c - 1] = x; }
    });
    Object.assign(s, {
      getName: () => name,
      appendRow: r => s.rows.push(r.slice()),
      setFrozenRows: n => s.frozen = n,
      getLastRow: () => s.rows.length,
      getLastColumn: () => s.rows.reduce((m, r) => Math.max(m, r.length), 0),
      getRange: (r, c, nr = 1, nc = 1) => typeof r === 'string' ? w(1, 1, 1, 1) : w(r, c, nr, nc),
      getDataRange: () => w(1, 1, s.rows.length, s.getLastColumn()),
      deleteRow: i => s.rows.splice(i - 1, 1),
      setRightToLeft() {}, setColumnWidth() {}
    });
    sheets[name] = s; return s;
  };
  const ss = {
    getSheetByName: n => sheets[n] || null,
    insertSheet: n => mkSheet(n),
    getUrl: () => 'https://docs.google.com/x',
    toast() {}
  };
  (opts.preset || []).forEach(([n, rows]) => { const s = mkSheet(n); s.rows = rows.map(r => r.slice()); });
  const cache = {};
  const mails = [];
  const ctx = {
    console: { log() {}, error() {} },
    Session: { getActiveUser: () => ({ getEmail: () => email }), getScriptTimeZone: () => 'Asia/Riyadh' },
    SpreadsheetApp: { getActiveSpreadsheet: () => ss, getActive: () => ss, openById: () => ss, flush() {} },
    CacheService: { getScriptCache: () => ({ get: k => cache[k] || null, put: (k, v) => cache[k] = v, remove: k => delete cache[k] }) },
    LockService: { getScriptLock: () => ({ waitLock() {}, releaseLock() {} }) },
    Utilities: { getUuid: () => 'u' + Math.random().toString(16).slice(2), formatDate: (d, tz, p) => p === 'u' ? '3' : d.toISOString().slice(0, 10), base64Decode: () => [], newBlob: () => ({}) },
    MailApp: { sendEmail: m => mails.push(m) },
    ScriptApp: { getService: () => ({ getUrl: () => 'https://script.google.com/x/exec' }) },
    HtmlService: { createTemplateFromFile: f => ({ file: f, evaluate() { const t = this; return { setTitle() { return this; }, addMetaTag() { return this; }, setFaviconUrl() { return this; }, tpl: t }; } }) },
    DriveApp: {}
  };
  vm.createContext(ctx);
  vm.runInContext(SRC + '\n;this.__ = {TYPES, HEADERS, APP_VERSION};', ctx);
  return { ctx, sheets, mails };
}

let pass = 0, fail = 0;
const t = (name, fn) => { try { fn(); pass++; console.log('  ✓ ' + name); } catch (e) { fail++; console.log('  ✗ ' + name + ' — ' + e.message); } };
const eq = (a, b, m) => { if (JSON.stringify(a) !== JSON.stringify(b)) throw new Error((m || '') + ' expected ' + JSON.stringify(b) + ' got ' + JSON.stringify(a)); };
const ok = (c, m) => { if (!c) throw new Error(m || 'assertion failed'); };

const OWNER = 'm.elmahdy@sr.edu.sa';
const rec = (o = {}) => Object.assign({ id: 'id1', tag: 'LP-001', brand: 'Canon', model: 'iR-ADV', serial: 'S1', supplier: 'ACME', specs: { ip: '10.0.0.5', leaseEnd: '2027-06-30' }, location: 'B1', user: 'ICTD', status: 'active', date: '2026-12-01', notes: '', warranty: 'yes', warrantyExpiry: '2027-12-01', addedBy: 'X' }, o);

console.log('Code.gs — version & types');
const LANDING_VER = (fs.readFileSync(path.join(dir, '..', 'index.html'), 'utf8').match(/<meta name="version" content="([0-9.]+)"/) || [])[1];
t('APP_VERSION matches landing page (' + LANDING_VER + ')', () => eq(makeEnv(OWNER).ctx.__.APP_VERSION, LANDING_VER));
t('TYPES contains LeasedPrinter', () => ok(makeEnv(OWNER).ctx.__.TYPES.includes('LeasedPrinter')));
t('existing Printer type unchanged', () => ok(makeEnv(OWNER).ctx.__.TYPES.includes('Printer')));
t('TYPES has no duplicates', () => { const T = makeEnv(OWNER).ctx.__.TYPES; eq(new Set(T).size, T.length); });
t('TYPES count = 27', () => eq(makeEnv(OWNER).ctx.__.TYPES.length, 27));
t('Scanner & Accessories removed', () => { const T = makeEnv(OWNER).ctx.__.TYPES; ok(!T.includes('Scanner') && !T.includes('Accessories')); });

console.log('Access control');
t('owner granted Index', () => eq(makeEnv(OWNER).ctx.doGet().tpl.file, 'Index'));
t('external account gets Denied', () => eq(makeEnv('x@gmail.com').ctx.doGet().tpl.file, 'Denied'));
t('unlisted SRU account gets Denied (list)', () => { const r = makeEnv('a@sr.edu.sa').ctx.doGet().tpl; eq([r.file, r.reason], ['Denied', 'list']); });
t('inv_list throws for unlisted user', () => { let th = false; try { makeEnv('a@sr.edu.sa').ctx.inv_list(); } catch (e) { th = true; } ok(th); });
t('inv_write throws for external user', () => { let th = false; try { makeEnv('x@gmail.com').ctx.inv_write('add', 'LeasedPrinter', rec()); } catch (e) { th = true; } ok(th); });
t('listed user allowed via AllowedUsers', () => {
  const e = makeEnv('b@sr.edu.sa', { preset: [['AllowedUsers', [['email', 'name', 'role', 'active', 'notes'], ['b@sr.edu.sa', 'B', 'user', true, '']]]] });
  eq(e.ctx.doGet().tpl.file, 'Index');
});
t('deactivated user denied', () => {
  const e = makeEnv('b@sr.edu.sa', { preset: [['AllowedUsers', [['email', 'name', 'role', 'active', 'notes'], ['b@sr.edu.sa', 'B', 'user', false, '']]]] });
  eq(e.ctx.doGet().tpl.file, 'Denied');
});
t('sign-in logged to AccessLog with app version', () => {
  const e = makeEnv(OWNER); e.ctx.doGet();
  const log = e.sheets.AccessLog; ok(log, 'no AccessLog'); const last = log.rows[log.rows.length - 1];
  ok(last.includes(OWNER) && last.includes('دخول') && last.map(String).includes(e.ctx.__.APP_VERSION), JSON.stringify(last));
});
t('requestAccess sends one mail, throttled', () => {
  const e = makeEnv('c@sr.edu.sa'); e.ctx.requestAccess(); const r2 = e.ctx.requestAccess();
  eq(e.mails.length, 1); ok(r2.duplicate);
});
t('requestAccess refused for external domain', () => eq(makeEnv('x@gmail.com').ctx.requestAccess().error, 'domain'));

console.log('LeasedPrinter CRUD');
t('inv_list on fresh sheet returns [] for LeasedPrinter', () => { const r = makeEnv(OWNER).ctx.inv_list(); ok(r.success); eq(r.data.LeasedPrinter, []); });
t('add LeasedPrinter creates sheet with headers', () => {
  const e = makeEnv(OWNER); const r = e.ctx.inv_write('add', 'LeasedPrinter', rec());
  ok(r.success, r.error); ok(e.sheets.LeasedPrinter); eq(e.sheets.LeasedPrinter.rows[0], e.ctx.__.HEADERS);
});
t('added record round-trips with IP & lease end', () => {
  const e = makeEnv(OWNER); e.ctx.inv_write('add', 'LeasedPrinter', rec());
  const d = e.ctx.inv_list().data.LeasedPrinter; eq(d.length, 1); eq(d[0].tag, 'LP-001'); eq(d[0].specs, { ip: '10.0.0.5', leaseEnd: '2027-06-30' });
});
t('update LeasedPrinter in place', () => {
  const e = makeEnv(OWNER); e.ctx.inv_write('add', 'LeasedPrinter', rec());
  ok(e.ctx.inv_write('update', 'LeasedPrinter', rec({ location: 'B2', specs: { ip: '10.0.0.6', leaseEnd: '2028-01-01' } })).success);
  const d = e.ctx.inv_list().data.LeasedPrinter; eq(d.length, 1); eq(d[0].location, 'B2'); eq(d[0].specs.leaseEnd, '2028-01-01');
});
t('delete LeasedPrinter', () => {
  const e = makeEnv(OWNER); e.ctx.inv_write('add', 'LeasedPrinter', rec());
  ok(e.ctx.inv_write('delete', 'LeasedPrinter', null, 'id1').success); eq(e.ctx.inv_list().data.LeasedPrinter, []);
});
t('validation: missing tag rejected', () => ok(!makeEnv(OWNER).ctx.inv_write('add', 'LeasedPrinter', rec({ tag: '' })).success));
t('unknown type rejected', () => ok(!makeEnv(OWNER).ctx.inv_write('add', 'NoSuchType', rec()).success));
t('unknown action rejected', () => ok(!makeEnv(OWNER).ctx.inv_write('frob', 'LeasedPrinter', rec()).success));

console.log('Existing data safety');
t('existing Printer sheet untouched by LeasedPrinter writes', () => {
  const H = makeEnv(OWNER).ctx.__.HEADERS;
  const row = ['p1', 'PR-001', 'HP', 'M1', 'S', 'ACME', '{}', 'B1', 'U', 'active', '2025-01-01', '', 'no', '', 'x', 'Y', ''];
  const e = makeEnv(OWNER, { preset: [['Printer', [H, row]]] });
  e.ctx.inv_write('add', 'LeasedPrinter', rec());
  eq(e.sheets.Printer.rows, [H, row]); eq(e.ctx.inv_list().data.Printer.length, 1);
});
t('old sheet missing AddedBy/PhotoUrl gets columns appended, not shifted', () => {
  const H = makeEnv(OWNER).ctx.__.HEADERS.slice(0, 15);
  const row = ['p1', 'PR-001', 'HP', 'M1', 'S', 'ACME', '{}', 'B1', 'U', 'active', '2025-01-01', '', 'no', '', 'x'];
  const e = makeEnv(OWNER, { preset: [['Printer', [H, row]]] });
  e.ctx.inv_write('add', 'Printer', rec({ id: 'p2', tag: 'PR-002' }));
  eq(e.sheets.Printer.rows[0].slice(15), ['AddedBy', 'PhotoUrl']); eq(e.sheets.Printer.rows[1].slice(0, 15), row);
});
t('duplicate-ID repair across Printer and LeasedPrinter', () => {
  const e = makeEnv(OWNER); e.ctx.inv_write('add', 'Printer', rec({ tag: 'PR-1' })); e.ctx.inv_write('add', 'LeasedPrinter', rec());
  const r = e.ctx.inv_repairDuplicateIds(); eq(r.count, 1);
  const d = e.ctx.inv_list().data; ok(String(d.Printer[0].id) !== String(d.LeasedPrinter[0].id));
});

console.log('BGInfo import (inv_importApply)');
const pcRec = (o = {}) => Object.assign({ id: 'n1', tag: 'P01-0001-BC1', brand: 'Dell Inc.', model: 'OptiPlex 7010', serial: 'SN1', specs: { ip: '10.0.0.1', ram: '16' }, location: 'B1', user: 'dom\\u1', status: 'Active', notes: 'Windows 11' }, o);
t('adds new PCs', () => {
  const e = makeEnv(OWNER); const r = e.ctx.inv_importApply({ adds: [{ type: 'PC', record: pcRec() }, { type: 'PC', record: pcRec({ id: 'n2', tag: 'P01-0002-BC1', serial: 'SN2' }) }] });
  ok(r.success, r.error); eq(r.added, 2); eq(e.ctx.inv_list().data.PC.length, 2);
});
t('same file twice adds nothing (idempotent)', () => {
  const e = makeEnv(OWNER); const ops = { adds: [{ type: 'PC', record: pcRec() }] };
  e.ctx.inv_importApply(ops); const r = e.ctx.inv_importApply(JSON.parse(JSON.stringify(ops)));
  eq([r.added, r.skipped.length], [0, 1]); eq(e.ctx.inv_list().data.PC.length, 1);
});
t('duplicate serial inside one batch added once', () => {
  const e = makeEnv(OWNER); const r = e.ctx.inv_importApply({ adds: [{ type: 'PC', record: pcRec() }, { type: 'PC', record: pcRec({ id: 'n9', tag: 'OTHER' }) }] });
  eq(r.added, 1);
});
t('existing serial (added by hand) not re-added', () => {
  const e = makeEnv(OWNER); e.ctx.inv_write('add', 'PC', rec({ id: 'h1', tag: 'PC-001', serial: 'sn1' }));
  eq(e.ctx.inv_importApply({ adds: [{ type: 'PC', record: pcRec() }] }).added, 0);
});
t('delete only when serial still matches', () => {
  const e = makeEnv(OWNER); e.ctx.inv_importApply({ adds: [{ type: 'PC', record: pcRec() }] });
  eq(e.ctx.inv_importApply({ deletes: [{ type: 'PC', id: 'n1', serial: 'WRONG' }] }).deleted, 0);
  eq(e.ctx.inv_importApply({ deletes: [{ type: 'PC', id: 'n1', serial: 'SN1' }] }).deleted, 1);
  eq(e.ctx.inv_list().data.PC.length, 0);
});
t('update changes only given fields, keeps location/status', () => {
  const e = makeEnv(OWNER); e.ctx.inv_importApply({ adds: [{ type: 'PC', record: pcRec({ location: 'Room 5', status: 'Repair' }) }] });
  const r = e.ctx.inv_importApply({ updates: [{ type: 'PC', id: 'n1', fields: { User: 'dom\\u2', Specs: '{"ip":"10.0.0.9","ram":"16"}', ID: 'hack' } }] });
  eq(r.updated, 1); const d = e.ctx.inv_list().data.PC[0];
  eq([d.id, d.user, d.specs.ip, d.location, d.status], ['n1', 'dom\\u2', '10.0.0.9', 'Room 5', 'Repair']);
});
t('add without location rejected', () => eq(makeEnv(OWNER).ctx.inv_importApply({ adds: [{ type: 'PC', record: pcRec({ location: '' }) }] }).added, 0));
t('import blocked for unlisted user', () => { let th = false; try { makeEnv('a@sr.edu.sa').ctx.inv_importApply({}); } catch (x) { th = true; } ok(th); });

console.log(`\nServer: ${pass}/${pass + fail} passed`);
process.exit(fail ? 1 : 0);
