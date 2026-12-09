# Select Model

> Alibaba Cloud Model Studio provides Qwen and third-party model services, covering text, image, audio, video, and other modalities.

<meta property="og:title" content="Select Model" />

<style>/\* Native RKB assistant entry; keep surrounding document spacing in the theme. \*/ .rkb-ask-ai \{   --rkb-ask-ai-ink: var(--adoc-color-text, #24272e);   --rkb-ask-ai-muted: var(--adoc-color-text-secondary, #616672);   --rkb-ask-ai-accent: var(--adoc-entry-brand, var(--adoc-color-primary, #4b73ff));   --rkb-ask-ai-surface: var(--adoc-color-bg, #fff);   --rkb-ask-ai-gradient: linear-gradient(115deg, color-mix(in srgb, var(--rkb-ask-ai-accent) 3%, var(--rkb-ask-ai-surface)), color-mix(in srgb, var(--rkb-ask-ai-accent) 5%, var(--rkb-ask-ai-surface)) 54%, color-mix(in srgb, var(--rkb-ask-ai-accent) 10%, var(--rkb-ask-ai-surface)));   --rkb-ask-ai-ring: linear-gradient(120deg, #897cff, var(--rkb-ask-ai-accent) 50%, #259ce4);   --rkb-ask-ai-ring-background: var(--rkb-ask-ai-gradient) padding-box, var(--rkb-ask-ai-ring) border-box;   --rkb-ask-ai-ring-shadow: 0 0 0 2px color-mix(in srgb, var(--rkb-ask-ai-accent) 20%, transparent);   --rkb-ask-ai-item: var(--adoc-color-bg, #fff);   --rkb-ask-ai-label-ink: color-mix(in srgb, var(--rkb-ask-ai-accent) 30%, var(--rkb-ask-ai-ink));   --rkb-ask-ai-label-surface: transparent;   --rkb-ask-ai-hover-surface: color-mix(in srgb, var(--rkb-ask-ai-accent) 8%, var(--rkb-ask-ai-item));   color: var(--rkb-ask-ai-ink);   margin: 20px 0;   font-size: 16px;   line-height: 1.5;   min-width: 0; } .rkb-ask-ai, .rkb-ask-ai \* \{ box-sizing: border-box; } .rkb-ask-ai-single \{ container: rkb-ask-ai / inline-size; } .dark .rkb-ask-ai \{   --rkb-ask-ai-accent: var(--adoc-entry-brand, var(--adoc-color-primary, #8ba9ff));   --rkb-ask-ai-ink: #eeeff1;   --rkb-ask-ai-muted: #b2b5bd;   --rkb-ask-ai-surface: #202126;   --rkb-ask-ai-item: #292b31; } .rkb-ask-ai .rkb-ask-ai-questions \{ display: grid; gap: 8px; margin: 0; min-width: 0; } .rkb-ask-ai .rkb-ask-ai-question \{   appearance: none; display: flex; align-items: center; gap: 14px;   width: 100%; min-width: 0; min-height: 52px; margin: 0;   padding: var(--rkb-ask-ai-padding, 10px 16px);   border: 1px solid transparent; border-radius: var(--rkb-ask-ai-radius, 10px);   color: inherit;   font: inherit; text-align: start; cursor: pointer;   transition: border-color .15s, background-color .15s; } .rkb-ask-ai-single .rkb-ask-ai-question, .rkb-ask-ai-group \{   background: var(--rkb-ask-ai-gradient) border-box; } .rkb-ask-ai .rkb-ask-ai-question:focus \{ outline: none; } @media (hover: hover) \{   .rkb-ask-ai .rkb-ask-ai-question:hover \{     --rkb-ask-ai-arrow-ink: var(--rkb-ask-ai-accent);     background: var(--rkb-ask-ai-ring-background);     border-color: transparent;     box-shadow: var(--rkb-ask-ai-ring-shadow);   } } .rkb-ask-ai-single .rkb-ask-ai-question \{ gap: 12px; } .rkb-ask-ai .rkb-ask-ai-label \{   display: inline-flex; align-items: center; gap: var(--rkb-ask-ai-label-gap, 4px); flex: 0 0 auto;   width: max-content; max-width: 100%; padding: var(--rkb-ask-ai-label-padding, 2px 0); border-radius: 999px;   background: var(--rkb-ask-ai-label-surface); color: var(--rkb-ask-ai-label-ink);   font-size: inherit; line-height: inherit; font-weight: 500; } .rkb-ask-ai .rkb-ask-ai-icon, .rkb-ask-ai .rkb-ask-ai-arrow \{ flex: 0 0 auto; display: block; margin: 0; } .rkb-ask-ai .rkb-ask-ai-icon \{   width: 20px; height: 20px; max-width: none; object-fit: contain; padding: 0; border: 0; box-shadow: none; } .rkb-ask-ai .rkb-ask-ai-label:has(img) \{ padding-inline-start: var(--rkb-ask-ai-label-icon-inset, 2px); } .rkb-ask-ai .rkb-ask-ai-robot \{   width: 24px; height: 24px;   /\* Outer contours of the preset's antenna and body in the 24px image box. \*/   clip-path: path("M5.45 4.7a1.02 1.02 0 1 1 0 2.04a1.02 1.02 0 1 1 0-2.04Z M4.5 10.4Q4.5 9.45 5.2 8.92L8.15 6.72Q8.58 6.36 9.15 6.52L18.02 8.88Q19.55 9.28 19.55 10.8V17.45Q19.55 19.24 17.1 19.24H6.9Q4.5 19.24 4.5 17.45Z"); } .rkb-ask-ai .rkb-ask-ai-text \{ flex: 1; min-width: 0; font-weight: 400; overflow-wrap: anywhere; } .rkb-ask-ai .rkb-ask-ai-arrow \{ color: var(--rkb-ask-ai-arrow-ink, var(--rkb-ask-ai-muted)); } .rkb-ask-ai-group \{   --rkb-ask-ai-ring-background: linear-gradient(var(--rkb-ask-ai-hover-surface) 0 0) padding-box, var(--rkb-ask-ai-ring) border-box;   padding: var(--rkb-ask-ai-padding, 14px 16px); border: 1px solid transparent; border-radius: var(--rkb-ask-ai-radius, 10px); } .rkb-ask-ai .rkb-ask-ai-header \{ margin: 0 0 10px; } .rkb-ask-ai-group .rkb-ask-ai-question \{ background: var(--rkb-ask-ai-item); border-color: var(--rkb-ask-ai-border, transparent); min-height: 48px; padding: 10px 14px; } @media (forced-colors: active) and (hover: hover) \{   .rkb-ask-ai .rkb-ask-ai-question:hover \{ outline: 2px solid Highlight; } } .rkb-ask-ai-group\[data-layout="grid"] .rkb-ask-ai-questions \{ grid-template-columns: repeat(auto-fit, minmax(min(100%, max(260px, calc((100% - 8px) / 2))), 1fr)); } .rkb-ask-ai .rkb-ask-ai-status \{ margin: 0; color: var(--rkb-ask-ai-muted); font-size: 13px; line-height: 1.6; } .rkb-ask-ai .rkb-ask-ai-status:not(:empty) \{ margin-top: 10px; } @container rkb-ask-ai (width > 560px) \{   .rkb-ask-ai-single .rkb-ask-ai-label::after \{     content: ""; width: 1px; height: 18px; margin-inline-start: 8px;     background: color-mix(in srgb, var(--rkb-ask-ai-accent) 34%, var(--rkb-ask-ai-surface));   } } @container rkb-ask-ai (max-width: 560px) \{   .rkb-ask-ai-single .rkb-ask-ai-question \{ display: grid; grid-template-columns: minmax(0, 1fr) 18px; gap: 8px 12px; }   .rkb-ask-ai-single .rkb-ask-ai-label \{ grid-column: 1; grid-row: 1; }   .rkb-ask-ai-single .rkb-ask-ai-text \{ grid-column: 1; grid-row: 2; }   .rkb-ask-ai-single .rkb-ask-ai-arrow \{ grid-column: 2; grid-row: 1 / 3; align-self: center; } } @media (max-width: 640px) \{   .rkb-ask-ai-group \{ padding: var(--rkb-ask-ai-padding, 14px); } } @media (prefers-reduced-motion: reduce) \{ .rkb-ask-ai .rkb-ask-ai-question \{ transition: none; } }</style>

export function rkbCreateAskAIController(doc) {
  // Adapter for the current RKB native assistant. No messages are submitted.
  const win = doc.defaultView;
  const drafts = new WeakMap();
  const listeners = new Set();
  const resets = new Set();
  const iconListeners = new Set();
  let lastEntry, siteIcon = '';
  let observer, pending, available = false, opening = false;
  const visibleEntry = selector => Array.from(doc.querySelectorAll(selector))
    .find(node => !node.disabled && !node.hidden && node.getAttribute('aria-hidden') !== 'true' && node.getClientRects().length);
  const entry = () => visibleEntry('#navbar button.ai-assistant-button')
    || visibleEntry('#navbar button:is([aria-label="Open AI assistant"], [aria-label="Open AI assistant"], [aria-label="Open AI agent"])');
  const panel = () => doc.querySelector('.ai-assistant-panel[data-open="true"]:not([aria-hidden="true"])');
  const readIcon = trigger => {
    const artwork = trigger?.querySelector('.ai-assistant-entry-icon, img, svg');
    if (artwork?.localName === 'img') return artwork.currentSrc || artwork.src;
    if (artwork?.localName !== 'svg') return '';
    // Render the native drawing as an isolated image. Its CSS variables and
    // currentColor are scoped to the navbar, so resolve paint before copying.
    const copy = artwork.cloneNode(true);
    const original = [artwork, ...artwork.querySelectorAll('*')];
    [copy, ...copy.querySelectorAll('*')].forEach((node, index) => {
      if (!node.style) return;
      const style = win.getComputedStyle(original[index]);
      for (const prop of ['color', 'fill', 'stroke', 'stroke-width', 'stroke-linecap', 'stroke-linejoin', 'opacity', 'fill-opacity', 'stroke-opacity', 'stop-color']) {
        node.style.setProperty(prop, style.getPropertyValue(prop));
      }
    });
    return 'data:image/svg+xml,' + encodeURIComponent(new win.XMLSerializer().serializeToString(copy));
  };
  const refresh = records => {
    const trigger = entry();
    const next = Boolean(trigger);
    if (next !== available) {
      available = next;
      listeners.forEach(fn => fn(available));
    }
    if (iconListeners.size && (trigger !== lastEntry || !Array.isArray(records) ||
      records.some(({target}) => trigger && (trigger.contains(target) || target.contains(trigger))))) {
      const source = readIcon(trigger);
      if (source !== siteIcon) {
        siteIcon = source;
        iconListeners.forEach(fn => fn(source));
      }
    }
    lastEntry = trigger;
  };
  const onImageLoad = event => {
    if (iconListeners.size && lastEntry?.contains(event.target)) refresh();
  };
  const pause = (ms, signal) => new Promise(resolve => {
    if (signal.aborted) { resolve(); return; }
    const finish = () => { win.clearTimeout(timer); signal.removeEventListener('abort', finish); resolve(); };
    const timer = win.setTimeout(finish, ms);
    signal.addEventListener('abort', finish, {once: true});
  });
  const draftFor = input => {
    if (!drafts.has(input)) {
      const draft = {value: null, writing: false, composing: false};
      input.addEventListener('input', () => { if (!draft.writing) { draft.value = null; resets.forEach(fn => fn()); } });
      // Native change may arrive on blur after an older edit. Input tracks the
      // actual edit; treating delayed change as a new edit revokes fresh drafts.
      input.addEventListener('compositionstart', () => { draft.composing = true; draft.value = null; });
      input.addEventListener('compositionend', () => { draft.composing = false; });
      drafts.set(input, draft);
    }
    return drafts.get(input);
  };
  return {
    subscribe(fn, reset = () => {}, onIcon) {
      if (!observer) {
        observer = new win.MutationObserver(refresh);
        observer.observe(doc.documentElement || doc.body, {childList: true, subtree: true, attributes: true,
          attributeFilter: ['disabled', 'hidden', 'aria-hidden', 'aria-label', 'class', 'style', 'src', 'srcset', 'data-theme', 'd', 'fill', 'stroke', 'viewBox']});
        win.addEventListener('resize', refresh);
        doc.addEventListener?.('load', onImageLoad, true);
      }
      refresh();
      listeners.add(fn);
      resets.add(reset);
      fn(available);
      if (onIcon) {
        if (!iconListeners.size) siteIcon = readIcon(lastEntry);
        iconListeners.add(onIcon);
        onIcon(siteIcon);
      }
      return () => {
        listeners.delete(fn);
        resets.delete(reset);
        iconListeners.delete(onIcon);
        if (!listeners.size) {
          observer.disconnect(); observer = null;
          lastEntry = null;
          siteIcon = '';
          win.removeEventListener('resize', refresh);
          doc.removeEventListener?.('load', onImageLoad, true);
          pending?.abort();
        }
      };
    },
    async fill(query, {replacePrevious = true, signal: callerSignal} = {}) {
      if (callerSignal?.aborted) return 'cancelled';
      resets.forEach(fn => fn());
      pending?.abort();
      const controller = new win.AbortController();
      const {signal} = controller;
      pending = controller;
      const abort = () => controller.abort();
      callerSignal?.addEventListener('abort', abort, {once: true});
      try {
        if (!panel() && !opening) {
          const trigger = entry();
          if (!trigger) return 'unavailable';
          opening = true;
          trigger.click();
        }
        let currentPanel, input;
        for (let attempt = 0; attempt < 50 && !signal.aborted; attempt += 1) {
          currentPanel = panel();
          input = currentPanel?.querySelector('form.ai-assistant-input textarea');
          if (input) break;
          await pause(50, signal);
        }
        if (signal.aborted) return 'cancelled';
        if (!input) return 'unavailable';
        if (input.disabled || input.readOnly) return 'busy';
        const draft = draftFor(input);
        if (draft.composing || currentPanel.querySelector('.ai-assistant-image-preview-item')) {
          input.focus(); return 'draft';
        }
        if (input.value === query) { input.focus(); return 'filled'; }
        const ownsDraft = draft.value !== null && input.value === draft.value;
        if (input.value.trim() && !(replacePrevious && ownsDraft)) {
          input.focus(); return 'draft';
        }
        const setter = Object.getOwnPropertyDescriptor(win.HTMLTextAreaElement.prototype, 'value')?.set;
        if (!setter) return 'failed';
        draft.writing = true;
        try {
          setter.call(input, query);
          input.dispatchEvent(new win.Event('input', {bubbles: true}));
          draft.value = query;
        } finally { draft.writing = false; }
        // Wait for React's controlled input to commit. Never click Send or submit a form.
        await pause(0, signal);
        if (signal.aborted) return 'cancelled';
        if (panel() !== currentPanel || !input.isConnected || input.value !== query) {
          draft.value = null; return 'failed';
        }
        if (!input.disabled) input.focus();
        return 'filled';
      } catch {
        return signal.aborted ? 'cancelled' : 'failed';
      } finally {
        callerSignal?.removeEventListener('abort', abort);
        if (pending === controller) { pending = null; opening = false; }
      }
    }
  };
}

export function RkbAskAI({question, questions, label = 'Ask AI assistant', icon, layout = 'list', replacePrevious = true, messages = {}}) {
  const [available, setAvailable] = useState(false);
  const [siteIcon, setSiteIcon] = useState('');
  const [status, setStatus] = useState('');
  const [working, setWorking] = useState(false);
  const adapter = useRef(null);
  const request = useRef(null);
  useEffect(() => {
    const key = Symbol.for('rkb.ask-ai.controller.v5');
    if (!window[key]) window[key] = rkbCreateAskAIController(document);
    adapter.current = window[key];
    const unsubscribe = adapter.current.subscribe(setAvailable, () => setStatus(''), icon === 'site' ? setSiteIcon : undefined);
    return () => { request.current?.abort(); unsubscribe(); };
  }, [icon]);
  const items = question ? [question] : questions || [];
  const single = items.length === 1;
  const labels = {
    filled: '',
    draft: 'The assistant already has pending content or attachments. Resolve them before selecting a question.',
    busy: 'The assistant is answering. Wait until it finishes before selecting a question.',
    unavailable: 'The assistant is not ready yet. Try again later.',
    failed: 'Cannot insert the question right now. Enter it in the assistant instead.',
    ...messages
  };
  const choose = async value => {
    request.current?.abort();
    const current = new AbortController();
    request.current = current;
    setWorking(true); setStatus('');
    const result = await adapter.current.fill(value, {replacePrevious, signal: current.signal});
    if (current.signal.aborted || request.current !== current) return;
    setWorking(false); setStatus(result === 'cancelled' ? '' : labels[result]?.trim() || '');
  };
  if (!available || !items.length) return null;
  const source = icon === 'site' ? siteIcon : icon;
  const badge = (
    <span className="rkb-ask-ai-label">
      {icon === undefined
        ? <img className="rkb-ask-ai-icon rkb-ask-ai-robot" src="https://g-adoc.alcasset.com/web-widget/fab-logo/__preset__/logo-robot-20261027.svg" width="24" height="24" alt="" aria-hidden="true" />
        : source && <img className="rkb-ask-ai-icon" src={source} width="20" height="20" alt="" aria-hidden="true" />}
      {label}
    </span>
  );
  return (
    <div className={`rkb-ask-ai ${single ? 'rkb-ask-ai-single' : 'rkb-ask-ai-group'}`} data-layout={layout}>
      {!single && <div className="rkb-ask-ai-header">{badge}</div>}
      <div className="rkb-ask-ai-questions" role="group" aria-label={label} aria-busy={working}>
        {items.map(value => <button className="rkb-ask-ai-question" type="button" tabIndex={-1} key={value} onClick={() => choose(value)}>
          {single && badge}<span className="rkb-ask-ai-text">{value}</span>
          <svg className="rkb-ask-ai-arrow" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M5 12h14m-6-6 6 6-6 6" /></svg>
        </button>)}
      </div>
      <div className="rkb-ask-ai-status" role="status" aria-live="polite">{status}</div>
    </div>
  );
}

<div className="help-center-hidden">
  <RkbAskAI icon="site" question={"模型列表中找不到原来的模型，怎样确认是否已下线？"} />
</div>

## Text <span id="models-text-group" />

### Text generation <span id="intl-text-h2" />

<CardGroup cols={3}>
  <Card title="qwen4-max" icon="https://img.alicdn.com/imgextra/i3/O1CN01Kmx9dR1wcHOaMMXAk_!!6000000006328-55-tps-28-28.svg" href="/help/en/model-studio/qwen4-max">
    Complex reasoning and coding
  </Card>

  <Card title="qwen3.7-plus" icon="https://img.alicdn.com/imgextra/i3/O1CN01Kmx9dR1wcHOaMMXAk_!!6000000006328-55-tps-28-28.svg" href="https://modelstudio.console.alibabacloud.com/ap-southeast-1/model/market/detail/qwen3.7-plus">
    Balanced performance, speed, and cost
  </Card>

  <Card title="qwen3.8-flash" icon="https://img.alicdn.com/imgextra/i3/O1CN01Kmx9dR1wcHOaMMXAk_!!6000000006328-55-tps-28-28.svg" href="https://modelstudio.console.alibabacloud.com/ap-southeast-1/model/market/detail/qwen3.8-flash">
    Fast and cost-effective
  </Card>

  <Card title="deepseek-v4-pro-0813" icon="https://img.alicdn.com/imgextra/i3/O1CN01z34PDh1p053HKpLoW_!!6000000005297-55-tps-28-28.svg" href="https://modelstudio.console.alibabacloud.com/ap-southeast-1/model/market/detail/deepseek-v4-pro-0813">
    Text generation
  </Card>

  <Card title="deepseek-v4.1-flash-1017" icon="https://img.alicdn.com/imgextra/i3/O1CN01z34PDh1p053HKpLoW_!!6000000005297-55-tps-28-28.svg" href="https://modelstudio.console.alibabacloud.com/ap-southeast-1/model/market/detail/deepseek-v4.1-flash-1017">
    Text generation
  </Card>

  <Card title="glm-5.4" icon="https://img.alicdn.com/imgextra/i3/O1CN01z34PDh1p053HKpLoW_!!6000000005297-55-tps-28-28.svg" href="https://modelstudio.console.alibabacloud.com/ap-southeast-1/model/market/detail/glm-5.4">
    Text generation
  </Card>

  <Card title="ZHIPU/GLM-5.3" icon="https://img.alicdn.com/imgextra/i3/O1CN01z34PDh1p053HKpLoW_!!6000000005297-55-tps-28-28.svg" href="https://modelstudio.console.alibabacloud.com/ap-southeast-1/model/market/detail/ZHIPU%2FGLM-5.3">
    Text generation
  </Card>

  <Card title="kimi-k3.1-pro" icon="https://img.alicdn.com/imgextra/i4/O1CN01KzHLBW1LISVEUaotl_!!6000000001276-2-tps-56-56.png" href="https://modelstudio.console.alibabacloud.com/ap-southeast-1/model/market/detail/kimi-k3.1-pro">
    Text generation
  </Card>

  <Card title="MiniMax-M2.5" icon="https://img.alicdn.com/imgextra/i1/O1CN01EFGi131NqT95FPDqc_!!6000000001621-2-tps-56-56.png" href="https://modelstudio.console.alibabacloud.com/cn-beijing/model/market/detail/MiniMax-M2.5">
    Text generation
  </Card>
</CardGroup>

[View more](/help/en/model-studio/text-generation-model)

### Visual understanding <span id="intl-vis-under-h3" />

Analyze image and video content and return text descriptions or structured results

<CardGroup cols={3}>
  <Card title="qwen4-max" icon="https://img.alicdn.com/imgextra/i3/O1CN01Kmx9dR1wcHOaMMXAk_!!6000000006328-55-tps-28-28.svg" href="/help/en/model-studio/qwen4-max">
    Visual understanding
  </Card>

  <Card title="qwen3.7-plus" icon="https://img.alicdn.com/imgextra/i3/O1CN01Kmx9dR1wcHOaMMXAk_!!6000000006328-55-tps-28-28.svg" href="https://modelstudio.console.alibabacloud.com/ap-southeast-1/model/market/detail/qwen3.7-plus">
    Visual understanding
  </Card>

  <Card title="qwen3.8-omni-flash" icon="https://img.alicdn.com/imgextra/i3/O1CN01Kmx9dR1wcHOaMMXAk_!!6000000006328-55-tps-28-28.svg" href="/help/en/model-studio/qwen3-8-omni-flash">
    Visual understanding
  </Card>

  <Card title="kimi-k3.1-pro" icon="https://img.alicdn.com/imgextra/i4/O1CN01KzHLBW1LISVEUaotl_!!6000000001276-2-tps-56-56.png" href="https://modelstudio.console.alibabacloud.com/ap-southeast-1/model/market/detail/kimi-k3.1-pro">
    Visual understanding
  </Card>
</CardGroup>

[View more](/help/en/model-studio/text-generation-model)

### Decision models <span id="dm-models-h2" />

Structured decision models for high-frequency business judgments: they complete classification, binary judgments, and scoring in a single forward pass, and return probability distributions with confidence scores.

<CardGroup cols={3}>
  <Card title="decision-model" icon="https://img.alicdn.com/imgextra/i3/O1CN01Kmx9dR1wcHOaMMXAk_!!6000000006328-55-tps-28-28.svg" href="https://modelstudio.console.alibabacloud.com/ap-southeast-1/model/market/detail/decision-model">
    Structured decisions
  </Card>
</CardGroup>

[View more](/help/en/model-studio/decision-model-stable)

## Vision <span id="intl-vis-h2" />

### Image and video generation <span id="intl-gen-h3" />

Generate images and videos from text or images, with support for editing, reference-based generation, and high-resolution output

<CardGroup cols={3}>
  <Card title="qwen-image-3.0-pro" icon="https://img.alicdn.com/imgextra/i3/O1CN01Kmx9dR1wcHOaMMXAk_!!6000000006328-55-tps-28-28.svg" href="https://modelstudio.console.alibabacloud.com/ap-southeast-1/model/market/detail/qwen-image-3.0-pro">
    Image Generation
  </Card>

  <Card title="wan2.7-image-pro" icon="https://img.alicdn.com/imgextra/i3/O1CN01Kmx9dR1wcHOaMMXAk_!!6000000006328-55-tps-28-28.svg" href="https://modelstudio.console.alibabacloud.com/ap-southeast-1/model/market/detail/wan2.7-image-pro">
    Image Generation
  </Card>

  <Card title="happywan" icon="https://img.alicdn.com/imgextra/i4/O1CN01y6Kujw1GMVzU0af90_!!6000000000608-55-tps-40-40.svg" href="https://modelstudio.console.alibabacloud.com/ap-southeast-1/model/market/detail/happywan">
    Video Generation
  </Card>

  <Card title="happywan-prime" icon="https://img.alicdn.com/imgextra/i4/O1CN01y6Kujw1GMVzU0af90_!!6000000000608-55-tps-40-40.svg" href="https://modelstudio.console.alibabacloud.com/ap-southeast-1/model/market/detail/happywan-prime">
    Video Generation
  </Card>
</CardGroup>

[View more](/help/en/model-studio/image-model)

### World models <span id="intl-world-model-h2" />

Open-ended world models with real-time interaction, covering three modes: world exploration, real-time directing, and role-playing

<style>#models-world-cards .card:not(a) > \[data-component-part="card-content-container"] \{ padding: 20px 24px; } #models-world-cards .card:not(a) \[data-component-part="card-icon"] \{ position: static; } #models-world-cards .card:not(a) \[data-component-part="card-title"] \{ margin-top: 16px; padding-right: 0; } #models-world-cards .card:not(a) \[data-component-part="card-content"] \{ padding-right: 0; }</style>

<div id="models-world-cards">
  <CardGroup cols={3}>
    <Card title="happyoyster-1.0-adventure" icon="https://g-adoc.alcasset.com/media/maas_docs/sfm/common/images/6a4b3c2d1e0f939a.png" href="https://modelstudio.console.alibabacloud.com/ap-southeast-1?tab=model#/model-market/detail/happyoyster-1.0-adventure">
      World exploration
    </Card>

    <Card title="happyoyster-1.0-directing" icon="https://g-adoc.alcasset.com/media/maas_docs/sfm/common/images/6a4b3c2d1e0f939a.png" href="https://modelstudio.console.alibabacloud.com/ap-southeast-1?tab=model#/model-market/detail/happyoyster-1.0-directing">
      Real-time director
    </Card>

    <Card title="happyoyster-1.0-acting" icon="https://g-adoc.alcasset.com/media/maas_docs/sfm/common/images/6a4b3c2d1e0f939a.png">
      Character roleplay
    </Card>
  </CardGroup>
</div>

[View more](/help/en/model-studio/happyoyster-overview)

## Speech <span id="intl-audio-h2" />

### Speech recognition <span id="intl-asr-h3" />

Converts speech to text, covering scenarios such as real-time speech input, continuous transcription, and audio file recognition

<CardGroup cols={3}>
  <Card title="qwen-audio-3.1-asr-flash-message" icon="https://img.alicdn.com/imgextra/i3/O1CN01Kmx9dR1wcHOaMMXAk_!!6000000006328-55-tps-28-28.svg" href="https://modelstudio.console.alibabacloud.com/ap-southeast-1/model/market/detail/qwen-audio-3.1-asr-flash-message">
    Real-time speech recognition
  </Card>

  <Card title="qwen-audio-3.1-asr-flash-streaming" icon="https://img.alicdn.com/imgextra/i3/O1CN01Kmx9dR1wcHOaMMXAk_!!6000000006328-55-tps-28-28.svg" href="https://modelstudio.console.alibabacloud.com/ap-southeast-1/model/market/detail/qwen-audio-3.1-asr-flash-streaming">
    Real-time speech recognition
  </Card>

  <Card title="qwen-audio-3.1-asr-flash" icon="https://img.alicdn.com/imgextra/i3/O1CN01Kmx9dR1wcHOaMMXAk_!!6000000006328-55-tps-28-28.svg" href="https://modelstudio.console.alibabacloud.com/ap-southeast-1/model/market/detail/qwen-audio-3.1-asr-flash">
    Non-real-time speech recognition
  </Card>

  <Card title="qwen-audio-3.1-asr-flash-filetrans" icon="https://img.alicdn.com/imgextra/i3/O1CN01Kmx9dR1wcHOaMMXAk_!!6000000006328-55-tps-28-28.svg" href="https://modelstudio.console.alibabacloud.com/ap-southeast-1/model/market/detail/qwen-audio-3.1-asr-flash-filetrans">
    Non-real-time speech recognition
  </Card>
</CardGroup>

[View more](/help/en/model-studio/asr-model)

### Speech synthesis <span id="intl-tts-h3" />

Suitable for scenarios such as audiobooks, voice broadcasting, and virtual humans

<CardGroup cols={3}>
  <Card title="qwen-audio-3.1-tts-plus" icon="https://img.alicdn.com/imgextra/i3/O1CN01Kmx9dR1wcHOaMMXAk_!!6000000006328-55-tps-28-28.svg" href="https://modelstudio.console.alibabacloud.com/ap-southeast-1/model/market/detail/qwen-audio-3.1-tts-plus">
    Real-time and non-real-time
  </Card>

  <Card title="qwen-audio-3.1-tts-flash" icon="https://img.alicdn.com/imgextra/i3/O1CN01Kmx9dR1wcHOaMMXAk_!!6000000006328-55-tps-28-28.svg" href="https://modelstudio.console.alibabacloud.com/ap-southeast-1/model/market/detail/qwen-audio-3.1-tts-flash">
    Real-time and non-real-time
  </Card>
</CardGroup>

[View more](/help/en/model-studio/tts-model)

### Speech-to-speech <span id="intl-s2s-h3" />

End-to-end voice conversation without separately calling ASR and TTS

<CardGroup cols={3}>
  <Card title="qwen-audio-3.1-live" href="/help/en/model-studio/qwen-audio-3-1-live">
    Real-time duplex voice conversation with support for delegating background tasks
  </Card>

  <Card title="qwen-audio-3.1-realtime-plus" icon="https://img.alicdn.com/imgextra/i3/O1CN01Kmx9dR1wcHOaMMXAk_!!6000000006328-55-tps-28-28.svg" href="https://modelstudio.console.alibabacloud.com/ap-southeast-1/model/market/detail/qwen-audio-3.1-realtime-plus">
    Speech-to-speech
  </Card>

  <Card title="qwen3.5-omni-plus" icon="https://img.alicdn.com/imgextra/i3/O1CN01Kmx9dR1wcHOaMMXAk_!!6000000006328-55-tps-28-28.svg" href="https://modelstudio.console.alibabacloud.com/ap-southeast-1/model/market/detail/qwen3.5-omni-plus">
    Speech-to-speech
  </Card>

  <Card title="qwen3.8-omni-flash-realtime" icon="https://img.alicdn.com/imgextra/i3/O1CN01Kmx9dR1wcHOaMMXAk_!!6000000006328-55-tps-28-28.svg" href="/help/en/model-studio/qwen3-8-omni-flash-realtime">
    Speech-to-speech
  </Card>

  <Card title="qwen-audio-3.1-realtime-flash" href="/help/en/model-studio/qwen-audio-3-1-realtime-flash">
    Speech-to-speech
  </Card>
</CardGroup>

[View more](/help/en/model-studio/s2s-model)

### Audio understanding <span id="audio-understanding-h3" />

Analyze speech, ambient sounds, and music content through prompts.

<CardGroup cols={3}>
  <Card title="qwen-audio-3.1-understanding" icon="https://img.alicdn.com/imgextra/i3/O1CN01Kmx9dR1wcHOaMMXAk_!!6000000006328-55-tps-28-28.svg" href="https://modelstudio.console.alibabacloud.com/ap-southeast-1/model/market/detail/qwen-audio-3.1-understanding">
    Audio transcription, description, and Q\&A
  </Card>
</CardGroup>

[View more](/help/en/model-studio/audio-understanding)

### Audio Generation <span id="audio-generation-h3" />

Generate audio content such as human voices, sound effects, and ambient sounds

<CardGroup cols={3}>
  <Card title="qwen-audio-3.1-tts-next" icon="https://img.alicdn.com/imgextra/i3/O1CN01Kmx9dR1wcHOaMMXAk_!!6000000006328-55-tps-28-28.svg" href="https://modelstudio.console.alibabacloud.com/ap-southeast-1/model/market/detail/qwen-audio-3.1-tts-next">
    Full-scene sound generation
  </Card>
</CardGroup>

[View more](/help/en/model-studio/audio-generation)

## Embeddings <span id="models-embedding-group" />

### Embeddings and reranking <span id="intl-emb-h2" />

Embed text or text-and-image content, combined with reranking to improve retrieval accuracy

<CardGroup cols={3}>
  <Card title="text-embedding-v4" icon="https://img.alicdn.com/imgextra/i3/O1CN01Kmx9dR1wcHOaMMXAk_!!6000000006328-55-tps-28-28.svg" href="https://modelstudio.console.alibabacloud.com/ap-southeast-1/model/market/detail/text-embedding-v4">
    Text embedding
  </Card>

  <Card title="qwen3.7-text-embedding" icon="https://img.alicdn.com/imgextra/i3/O1CN01Kmx9dR1wcHOaMMXAk_!!6000000006328-55-tps-28-28.svg" href="https://modelstudio.console.alibabacloud.com/ap-southeast-1/model/market/detail/qwen3.7-text-embedding">
    Text embedding
  </Card>

  <Card title="tongyi-embedding-vision-plus" icon="https://img.alicdn.com/imgextra/i3/O1CN01Kmx9dR1wcHOaMMXAk_!!6000000006328-55-tps-28-28.svg" href="https://modelstudio.console.alibabacloud.com/ap-southeast-1/model/market/detail/tongyi-embedding-vision-plus">
    Image-text embedding
  </Card>

  <Card title="qwen3-rerank" icon="https://img.alicdn.com/imgextra/i3/O1CN01Kmx9dR1wcHOaMMXAk_!!6000000006328-55-tps-28-28.svg" href="https://modelstudio.console.alibabacloud.com/ap-southeast-1/model/market/detail/qwen3-rerank">
    Rerank
  </Card>
</CardGroup>

[View more](/help/en/model-studio/embedding-rerank-model)

## Omni-modal <span id="intl-omni-h2" />

Integrates understanding and generation capabilities across multiple modalities such as text, image, audio, and video. For audio-video analysis and text generation, select [qwen3.8-omni-flash](/help/en/model-studio/qwen-omni#qwen38-offline) and call it via Chat Completions or Responses; for real-time audio-video conversation, select [qwen3.8-omni-flash-realtime](/help/en/model-studio/realtime#qwen38-realtime).

<Note>
  For offline speech output, use [qwen3.5-omni-plus](/help/en/model-studio/qwen3-5-omni-plus).
</Note>

<CardGroup cols={3}>
  <Card title="qwen3.8-omni-flash-realtime" icon="https://img.alicdn.com/imgextra/i3/O1CN01Kmx9dR1wcHOaMMXAk_!!6000000006328-55-tps-28-28.svg" href="/help/en/model-studio/qwen3-8-omni-flash-realtime">
    Omni-modal
  </Card>

  <Card title="qwen3.8-omni-flash" icon="https://img.alicdn.com/imgextra/i3/O1CN01Kmx9dR1wcHOaMMXAk_!!6000000006328-55-tps-28-28.svg" href="/help/en/model-studio/qwen3-8-omni-flash">
    Omni-modal
  </Card>
</CardGroup>

[View more](/help/en/model-studio/omni)

## View all models <span id="intl-all-h2" />

Go to [Models](https://modelstudio.console.alibabacloud.com/ap-southeast-1/model/market) to view all Qwen, third-party, domain-specific, and earlier-version models.