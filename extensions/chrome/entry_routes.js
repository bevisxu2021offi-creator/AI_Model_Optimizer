// Rules-only web entry routing. The app uses the same sources and reason codes.
(() => {
  const {web_entries: catalog, subscriptions, task_rules: rules, plan_tiers: tiers} = globalThis.optimizerSharedData;

  // Same rule as web_ratings.evidence: the person's own ratings from the last year, newer ones counting more.
  // The person's own calendar day (YYYY-MM-DD), as the app's date.today() sees it; toISOString would give UTC's.
  const localDay = (when = new Date()) =>
    [when.getFullYear(), when.getMonth() + 1, when.getDate()].map(n => String(n).padStart(2, "0")).join("-");
  function personalFrom(ratings, today = localDay()) {
    const out = {};
    for (const {day, model, category, good} of ratings) {
      const age = Math.round((Date.parse(today) - Date.parse(day)) / 86400000);
      if (!model || !(age >= 0 && age <= 365)) continue;
      const weight = 0.5 ** (age / tiers.half_life_days);
      const item = (out[category] ??= {})[model] ??= {good:0, total:0, count:0};
      Object.assign(item, {good:item.good + weight * Number(good), total:item.total + weight, count:item.count + 1});
    }
    return out;
  }
  // Same rule as web_routes.scores: the public-benchmark prior moved toward the person's own ratings.
  function scores(plan, category, personal) {
    const data = tiers.plans[plan]?.[category];
    if (!data) return null;
    const weight = tiers.prior_weight;
    return Object.fromEntries(Object.entries(data).map(([model, row]) => {
      const own = personal?.[category]?.[model] ?? {good:0, total:0, count:0};
      return [model, {...row, prior:(weight * row.prior + own.good) / (weight + own.total),
        half_width:row.half_width * Math.sqrt(weight / (weight + own.total)), ratings:own.count}];
    }));
  }

  // Same rule as web_routes.tier_order: strongest prior for hard tasks, otherwise the lightest model whose
  // prior clears the floor. null when any model lacks a public-benchmark prior for this category.
  // U19: with spare, a hard task takes the second strongest when its range overlaps the strongest's.
  function tierOrder(plan, profile, models, spare = false, personal = null) {
    const data = scores(plan, profile.category, personal);
    if (!data || !models.length || models.some(model => !(model in data))) return null;
    const index = models.map((_, i) => i);
    if (profile.demand === "high") {
      const best = index.sort((a, b) => data[models[b]].prior - data[models[a]].prior || a - b);
      return spare && best.length > 1 && close(data, models[best[0]], models[best[1]])
        ? [best[1], best[0], ...best.slice(2)] : best;
    }
    const floor = tiers.floors[profile.demand];
    const key = i => data[models[i]].prior >= floor ? [0, data[models[i]].price] : [1, -data[models[i]].prior];
    return index.sort((a, b) => { const [x, y] = [key(a), key(b)]; return x[0] - y[0] || x[1] - y[1] || a - b; });
  }
  // Same rule as web_routes._tier: the note on a plan's first usable row, null when that row is its strongest model.
  function tierOf(plan, profile, models, order, model, personal) {
    const data = scores(plan, profile.category, personal);
    if (!order || !model || data[model].prior >= Math.max(...models.map(item => data[item].prior))) return null;
    return profile.demand === "high" ? "spared" : "lighter";
  }
  const classifier = globalThis.optimizerClassify;
  const names = Object.fromEntries(globalThis.optimizerSharedData.api_catalog.models.map(m => [m.model_id, m.display_name]));
  const freePlans = Object.values(catalog.sites).map(site => site.free);
  const visual = new RegExp(rules.attachment_visual, "i");

  function exclusion(site, plan, profile) {
    if (profile.attachments.length > ((plan === site.free && site.max_files_free) || site.max_files || 1))
      return "attachment_limit";
    for (const [index, item] of profile.attachments.entries()) {
      const kind = profile.attachment_needs[index];
      if (kind === "unknown") return "attachment_unknown";
      const rule = site.formats[kind];
      if (!rule) return "attachment_unsupported";
      const required = {size:rule.max_bytes};
      if (rule.max_pages) required.pages = rule.max_pages;
      if (rule.max_dimension) required.width = required.height = rule.max_dimension;
      if (Object.keys(required).some(key => item[key] == null)) return "attachment_unknown";
      if (Object.entries(required).some(([key, limit]) => item[key] > limit)) return "attachment_limit";
    }
    return null;
  }

  // Same as web_routes.vs_current (U10): ranking ignores the current model; it is only compared afterwards.
  // Clearly better: the two public-benchmark ranges do not overlap (same rule as web_routes._beats).
  const beats = (row, pick) => row.prior !== null && pick.prior !== null
    && row.prior - row.prior_width > pick.prior + pick.prior_width;

  // U16, same rule as web_routes.arrange: on a site, its rows first, then another site only when clearly better or
  // able to search the web where this site is not confirmed to. Off any site, each plan's first row leads.
  function arrange(rows, host) {
    const home = rows.filter(row => row.host === host);
    if (!home.length) {
      const lead = rows.filter((row, i) => rows.slice(0, i).every(other => other.plan !== row.plan));
      return [...lead, ...rows.filter(row => !lead.includes(row))];
    }
    const away = rows.filter(row => row.host !== host).map(row => ({...row, elsewhere:beats(row, home[0]) ? "better"
      : home[0].tools_unverified.length && !row.tools_unverified.length ? "web" : null})).filter(row => row.elsewhere);
    return [...home, ...away];
  }

  function close(data, a, b) {
    return Math.abs(data[a].prior - data[b].prior) <= data[a].half_width + data[b].half_width;
  }

  function vsCurrent(pick, rows, profile, host, current) {
    const match = row => [String(row.model).toLowerCase(), String(row.family).toLowerCase()].includes(current.toLowerCase());
    if (!pick || !current || pick.host !== host) return "unknown";
    if (match(pick)) return "same";
    const open = rows.find(row => row.host === host && match(row));
    if (!open) return "unknown";
    // The rows carry their own priors: Claude rows name a family, not a model ID.
    const fits = profile.demand === "high" && open.plan === pick.plan && pick.prior !== null && open.prior !== null
      && Math.abs(pick.prior - open.prior) <= pick.prior_width + open.prior_width;
    return fits ? "fits" : "switch";
  }

  function route(input, snapshot) {
    const {task, host, attachments = [], level, intent, current_model, limit_hits = []} = input;
    const config = snapshot?.access_config ?? {configured:false, free_entries:[]};
    const [category, , method] = classifier.classifyRules(task);
    const needs = attachments.map(item => item.kind === "pdf"
      ? item.text_layer === true && !visual.test(task) && intent !== "explain" ? "pdf_text" : "pdf_visual"
      : item.kind);
    const pages = attachments.reduce((sum, item) => sum + (item.pages ?? 0), 0);
    const profile = {category, category_uncertain:method !== "rules", tools:classifier.requiredTools(task),
      attachments, attachment_needs:needs,
      demand:level || (needs.includes("pdf_visual") && pages >= rules.long_visual_pages ? "high" : classifier.demand(task, category))};
    const current = catalog.sites[host];
    const chosen = config.configured
      ? [...config.free_entries, ...(snapshot.subscriptions || []).filter(plan => !freePlans.includes(plan))]
      : current ? [current.free] : [];
    // U1, U2: no answers yet, or nothing at all chosen (not even pay-per-use), means every free version
    const permitted = new Set(chosen.length || config.allow_api ? chosen : freePlans);
    const region = config.region || (config.configured ? null : "US");   // U4: labelled, never excluded
    const personal = personalFrom(snapshot?.ratings || []);   // the person's own data, beside the benchmarks
    const blocked = new Set([...(snapshot?.blocked || []), ...limit_hits]);   // U19: limit_hits seen on a site
    const excluded = {};
    const reject = code => excluded[code] = (excluded[code] || 0) + 1;
    let rows = [];
    for (const [hostname, site] of Object.entries(catalog.sites)) {
      for (const plan of site.plans.filter(plan => permitted.has(plan))) {
        const issue = exclusion(site, plan, profile);
        if (issue) {
          reject(issue);
          continue;
        }
        // U12: a tool no official page confirms for this plan is unknown: kept, with a note on the card
        const unverified = profile.tools.filter(tool => !(site.tools[tool]?.plans || []).includes(plan));
        const info = subscriptions[plan] || {models:[], source:site.free_source};
        let models = hostname === "chatgpt.com" && plan === site.free ? [] : info.models;
        const ids = models.map(mapping => mapping.model);
        const order = tierOrder(plan, profile, ids, (snapshot?.strongest || "spare") === "spare", personal);
        if (order) models = order.map(i => models[i]);
        let first = true;
        for (const mapping of models.length ? models : [null]) {
          if (blocked.has(mapping?.model)) {
            reject("quota_exhausted");
            continue;
          }
          const data = scores(plan, profile.category, personal) ?? {};
          const evidence = data[mapping?.model] || {};
          const family = mapping?.quote.match(/\b(Opus|Sonnet|Haiku|Fable)\b/)?.[0] ?? null;
          const key = family || mapping?.model || site.site;
          const label = family || names[mapping?.model] || mapping?.model || site.site;   // U18: catalog name
          rows.push({entry_id:`${hostname}:${plan}:${key}`, model:family ? null : mapping?.model ?? null,
            family, label, plan, host:hostname, provider:site.provider, site:site.site, destination:site.url,
            kind:plan === site.free ? "free" : "subscription", environment:`${site.site} web`,
            confidence:"low", cost:0, cost_upper:0, quota:"unknown", source:info.source,
            tier:first ? tierOf(plan, profile, ids, order, mapping?.model, personal) : null,
            region_verified:site.regions.includes(region), model_on_page:!mapping, tools_unverified:unverified,   // U17, U12
            prior:evidence.prior ?? null, prior_width:evidence.half_width ?? null, ratings:"prior" in evidence ? Object.values(data).reduce((sum, item) => sum + item.ratings, 0) : 0});
          first = false;
        }
      }
    }
    const rank = row => [row.host !== host, row.tools_unverified.length > 0, row.kind !== "subscription"].map(Number);
    rows.sort((a, b) => rank(a)[0] - rank(b)[0] || rank(a)[1] - rank(b)[1] || rank(a)[2] - rank(b)[2]);
    rows = arrange(rows, host);
    if (attachments.some(item => item.kind === "unknown")) reject("attachment_unknown");
    const recommendation = rows[0] ?? null;
    const failed = Object.keys(excluded).sort((a, b) => excluded[b] - excluded[a])[0];
    const reason = failed || (config.allow_api ? "api_budget_unknown" : "no_candidates");
    const here = rows.filter(row => row.host === host);
    return {...profile, recommendation, vs_current:vsCurrent(recommendation, here.length ? here : rows, profile, host, current_model),
      alternatives:rows.slice(1, 4).map(row => ({...row, quality_change:"unknown", cost_ratio:null})),
      quota_blocked:limit_hits.map(model => ({model, source:"page"})),
      excluded, reason_code:recommendation ? null : reason, mode:"offline", configured:config.configured,
      catalog_date:catalog.checked_on, catalog_version:catalog.version,
      catalog_stale:Date.now() - Date.parse(catalog.checked_on) > catalog.review_after_days * 86400000};
  }

  globalThis.optimizerEntryRoutes = {route, localDay};
})();
