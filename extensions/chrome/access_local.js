// "What can I use" (W2): three answers kept in the extension, so it works without the app. When the app is paired,
// whichever side changed most recently is used, and the popup says which side that was.
(() => {
  const {web_entries: catalog, subscriptions} = globalThis.optimizerSharedData;
  const SPEND = ["none", "api", "upgrade"];
  const free = new Set(Object.values(catalog.sites).map(site => site.free));
  const paid = new Set(Object.values(catalog.sites).flatMap(site => site.plans).filter(plan => !free.has(plan)));

  function planName(plan, language) {
    const site = Object.values(catalog.sites).find(item => item.free === plan);
    return subscriptions[plan]?.name?.[language] ?? site?.name?.[language] ?? site?.site ?? plan;
  }

  // Unknown plans and values are dropped, so a stored answer can never widen what the router may pick.
  function clean(answers) {
    const list = (value, allowed) => Array.isArray(value) ? [...new Set(value.filter(plan => allowed.has(plan)))] : [];
    return {subscriptions:list(answers?.subscriptions, paid), free_entries:list(answers?.free_entries, free),
      spend:SPEND.includes(answers?.spend) ? answers.spend : "none"};
  }

  function snapshotFromAnswers(answers) {
    const {subscriptions: plans, free_entries, spend} = clean(answers);
    return {access_config:{version:1, configured:true, region:"US", free_entries, allow_api:spend === "api",
      consider_subscription:spend === "upgrade"}, subscriptions:plans, blocked:[]};
  }

  function choose({accessAnswers, appSnapshot, appChangedAt}) {
    const local = accessAnswers && {snapshot:snapshotFromAnswers(accessAnswers), at:accessAnswers.updated_at || "",
      source:"extension"};
    const app = appSnapshot?.access_config?.configured ? {snapshot:appSnapshot, at:appChangedAt || "", source:"app"} : null;
    if (local && app) return app.at > local.at ? app : local;
    return local || app;
  }

  globalThis.optimizerAccess = {SPEND, free:[...free], paid:[...paid], planName, clean, snapshotFromAnswers, choose};
})();
