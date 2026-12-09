// Task type and token estimate, the same rules and formula as the app (src/classifier.py classify_rules and
// src/tokens.py estimate_tokens). The data comes from shared_data.js, generated from shared/*.json.
(() => {
  if (globalThis.optimizerClassify) return;
  const {category_rules: spec, token_estimate: tokens} = globalThis.optimizerSharedData;
  // Python compiles these with re.ASCII | re.MULTILINE (| re.IGNORECASE unless case_sensitive); JavaScript's
  // \b \w \d are ASCII already, so "m" / "im" match the same text.
  const compiled = Object.entries(spec.rules).map(([name, rules]) =>
    [name, rules.map(rule => [new RegExp(rule.pattern, rule.case_sensitive ? "m" : "im"), rule.weight])]);

  function classifyRules(text) {
    text = String(text ?? "").trim();
    const scores = {};
    for (const [name, rules] of compiled)
      scores[name] = rules.reduce((sum, [pattern, weight]) => sum + (pattern.test(text) ? weight : 0), 0);
    const ranked = Object.keys(scores).sort((a, b) =>
      scores[b] - scores[a] || spec.priority.indexOf(a) - spec.priority.indexOf(b));
    const [top, runnerUp] = [scores[ranked[0]], scores[ranked[1]]];
    if (top >= 2) {
      const confidence = Math.min(0.97, spec.rule_confidence_floor + 0.06 * (top - runnerUp) + 0.02 * top);
      return [ranked[0], Math.round(confidence * 100) / 100, "rules"];
    }
    if (top === 1) return [ranked[0], 0.45, "hint"];
    return ["general", 0.3, "none"];
  }

  const cjk = new RegExp(tokens.cjk_pattern, "gu");
  const ORDER = ["cjk_char", "word", "long_word_extra", "digit", "symbol"];
  function tokenFeatures(text) {
    const rest = text.replace(cjk, " ");
    const words = rest.match(/[A-Za-z]+/g) ?? [];
    return {
      cjk_char: (text.match(cjk) ?? []).length, word: words.length,
      long_word_extra: words.filter(word => word.length >= tokens.long_word_letters).length,
      digit: (rest.match(/[0-9]/g) ?? []).length, symbol: (rest.match(/[^\sA-Za-z0-9]/gu) ?? []).length
    };
  }
  function estimateTokens(text) {
    text = String(text ?? "");
    if (!text.trim()) return 0;
    const counts = tokenFeatures(text);
    let total = 0;
    for (const name of ORDER) total += counts[name] * tokens.weights[name];
    return Math.max(1, Math.ceil(total));
  }

  const rules = globalThis.optimizerSharedData.task_rules;
  const toolPatterns = Object.entries(rules.tools).map(([name, pattern]) => [name, new RegExp(pattern, "i")]);
  const taskPatterns = Object.fromEntries(Object.entries(rules).filter(([, value]) => typeof value === "string")
    .map(([name, pattern]) => [name, new RegExp(pattern, "im")]));

  function demand(text, category) {
    const matches = (name) => text.match(new RegExp(taskPatterns[name].source, "gim"))?.length ?? 0;
    const size = (text.trim().match(/\S+/g)?.length ?? 0) + (text.match(/[一-鿿]/g)?.length ?? 0) / 2;
    if (matches("high_demand") || matches("formula") >= 5 || matches("step") >= 5 ||
        category === "code" && text.trimEnd().split(/\r?\n/).length >= 25) return "high";
    if (matches("proof")) return matches("classic_proof") && size <= rules.classic_proof_max_size &&
      !matches("custom_conditions") ? "normal" : "high";
    if (matches("short_verse") && size <= 20) return "low";
    if (matches("short_rewrite") && !matches("rich_rewrite") && size <= 30) return "low";
    if (category === "knowledge" && size <= 16) return "low";
    if (category === "math" && size <= 20 && /[0-9]/.test(text)) return "low";
    return "normal";
  }

  // Same as src/task_analyzer.instruction and required_tools (U11).
  function instruction(text) {
    const kept = text.replace(new RegExp(rules.quoted, "g"), " ");
    const split = kept.search(/[:：\n]/);
    const head = split < 0 ? null : kept.slice(0, split);
    return head !== null && taskPatterns.material_action.test(head) ? head : kept;
  }

  function requiredTools(text) {
    const request = instruction(text);
    const found = new Set(toolPatterns.filter(([, pattern]) => pattern.test(request)).map(([name]) => name));
    if (taskPatterns.web_implied.test(request) && !taskPatterns.transform_action.test(request)) found.add("web");
    return [...found].sort();
  }

  globalThis.optimizerClassify = {classifyRules, estimateTokens, demand, requiredTools, tokenMethod: tokens.method};
})();
