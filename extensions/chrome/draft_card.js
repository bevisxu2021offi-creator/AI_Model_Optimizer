// W5: the one card a conversation may get, when the suggestion differs from the model that is open. It says what,
// why (one sentence), how to switch on this site, and offers "useful / not useful / don't show for this kind".
(() => {
  const msg = (key, values) => chrome.i18n.getMessage(key, values);
  const tiers = globalThis.optimizerSharedData.plan_tiers;

  // Why, in one sentence: cheaper inside the same plan saves allowance; otherwise it fits the task better.
  function reason(pick, result, current) {
    const data = tiers.plans[pick.plan]?.[result.category];
    const [a, b] = [data?.[pick.model], data?.[current]];
    if (a && b && a.price < b.price) return "cardWhyLighter";
    return result.demand === "high" ? "cardWhyHarder" : "cardWhyFits";
  }

  // floating: the card shown on send stands alone, so it repeats the headline and has its own close button.
  function render(parent, result, current, actions, floating) {
    const pick = result.recommendation;
    const name = pick.family || pick.label;
    const box = document.createElement("section");
    box.className = "card";
    box.setAttribute("role", "status");
    box.setAttribute("aria-live", "polite");
    for (const [key, values] of [...(floating ? [["draftSwitchSuggested", [name]]] : []), [reason(pick, result, current)],
                                 ...(pick.host === location.hostname ? [["cardHowSwitch", [name]]] : [])]) {
      const p = document.createElement("p");
      p.textContent = msg(key, values);
      box.append(p);
    }
    for (const [key, action] of [["draftUseful", "useful"], ["draftNotUseful", "not_useful"], ["cardMute", "mute"],
                                 ...(floating ? [["draftDismiss", "close"]] : [])]) {
      const control = document.createElement("button");
      control.type = "button";
      control.textContent = msg(key);
      control.addEventListener("click", () => actions(action, control));
      box.append(control);
    }
    parent.append(box);
    return box;
  }

  globalThis.optimizerDraftCard = {render};
})();
