// W3: details of a file the person attaches on a chat site, read on this computer: type, size, image size, PDF page
// count. Same limits and page rule as src/attachments.py (shared/task_rules.json "local_files"). The bytes are only
// scanned for page markers or decoded for width and height; no text is extracted, kept or sent.
(() => {
  const limits = globalThis.optimizerSharedData.task_rules.local_files;
  const pattern = key => new RegExp(limits[key], "g");

  async function pdf(file) {
    const raw = new TextDecoder("latin1").decode(await file.arrayBuffer());
    const result = {pages:null, text_layer:null};
    if (pattern("pdf_object_stream").test(raw) || (raw.match(pattern("pdf_end")) || []).length !== 1) return result;
    const pages = (raw.match(pattern("pdf_page")) || []).length;
    // Fonts in plain page resources mean typed text. Their absence suggests a scan but is not proof, so it is
    // reported only as "not found" (null), never as "no text".
    return {pages:pages > 0 && pages <= limits.max_pages ? pages : null, text_layer:pattern("pdf_font").test(raw) || null};
  }

  async function image(file) {
    const bitmap = await createImageBitmap(file);
    const {width, height} = bitmap;
    bitmap.close();
    return width * height <= limits.max_pixels ? {width, height} : {};
  }

  async function describe(file) {
    const kind = /^image\/(png|jpeg)$/i.test(file.type) ? "image" : file.type === "application/pdf" ? "pdf" : "unknown";
    const item = {kind, size:file.size || null, state:"read"};
    if (kind === "unknown" || !(file.size > 0 && file.size <= limits.max_bytes)) return item;
    try {
      return {...item, ...(kind === "pdf" ? await pdf(file) : await image(file))};
    } catch {
      return item;   // unreadable: the person can fill in what is missing
    }
  }

  globalThis.optimizerFileMeta = {
    describe: files => Promise.all([...files].slice(0, limits.max_files + 1).map(describe)),
  };
})();
