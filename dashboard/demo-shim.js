// Demo shim: stands in for the claude.ai artifact runtime (window.claude) so the
// dashboard runs as a plain web page. Data comes from sample-data.json (public posting
// fields only) and edits live in memory until you reload.
(function () {
  const store = { roles: new Map(), alumni: new Map(), meta: new Map() };
  const listeners = { roles: [], alumni: [] };
  const snap = name => ({ docs: [...store[name].entries()].map(([id, data]) => ({ id, exists: true, data: () => ({ ...data }) })) });
  const emit = name => listeners[name].forEach(fn => fn(snap(name)));
  const ready = fetch("sample-data.json").then(r => r.json()).then(rows => {
    for (const r of rows) store.roles.set(r.id, r);
    store.meta.set("search", { lastRun: new Date().toISOString(), summary: "Demo data: " + rows.length + " sample roles" });
  });
  const db = {
    collection: name => ({
      limit: () => ({
        onSnapshot: fn => { (listeners[name] = listeners[name] || []).push(fn); ready.then(() => fn(snap(name))); return () => {}; }
      })
    }),
    doc: path => {
      const [col, id] = path.split("/");
      return {
        get: async () => { await ready; const v = (store[col] || new Map()).get(id); return { exists: !!v, data: () => v }; },
        update: async patch => { const m = store[col] || (store[col] = new Map()); m.set(id, Object.assign({}, m.get(id), patch)); if (listeners[col]) emit(col); },
        onSnapshot: fn => { ready.then(() => { const v = (store[col] || new Map()).get(id); fn({ exists: !!v, data: () => v }); }); return () => {}; }
      };
    }
  };
  window.claude = { use: async name => (name === "db" ? db : null) };
})();
