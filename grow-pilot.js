// Opt-in enhancement. Never overwrite existing copy or execute remote markup.
(async function () {
  const script = document.currentScript;
  if (!script || !script.dataset.site) return;
  const res = await fetch(
    new URL(
      "/api/pilot?site=" + encodeURIComponent(script.dataset.site),
      "https://growth-engine-platform.onrender.com",
    ),
    { credentials: "omit" },
  );
  if (!res.ok) return;
  const data = await res.json();
  if (
    !data ||
    new URL(data.site).hostname.replace(/^www\./, "") !==
      location.hostname.replace(/^www\./, "")
  )
    return;
  const change = data.changes.find((item) => item.path === location.pathname);
  if (!change) return;
  if (change.title && !document.title.trim()) document.title = change.title;
  if (change.description) {
    const meta =
      document.querySelector('meta[name="description" i]') ||
      document.createElement("meta");
    if (!meta.content?.trim()) {
      meta.name = "description";
      meta.content = change.description;
      if (!meta.isConnected) document.head.appendChild(meta);
    }
  }
})().catch(() => {});
